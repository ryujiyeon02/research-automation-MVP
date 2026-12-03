"""Local llama.cpp transport, reusing extraction, grounding and audit policies."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Optional
from urllib.parse import urlparse

import httpx
from pydantic import BaseModel

from research_automation.llm.audit import Audit
from research_automation.llm.ollama import JsonResult, OllamaClient, parse_json_content


class LlamaCppOutputLimitError(ValueError):
    def __init__(self, operation: str) -> None:
        super().__init__("Model reached the output token limit; raw response retained")
        self.operation = operation


class LlamaCppClient(OllamaClient):
    def __init__(self, model: str = "krx-finance-4b",
                 base_url: str = "http://127.0.0.1:8080", timeout_seconds: float = 180,
                 transport: Optional[httpx.BaseTransport] = None,
                 audit_dir: Optional[Path] = None) -> None:
        url = urlparse(base_url)
        if (url.scheme != "http" or url.hostname not in {"127.0.0.1", "localhost", "::1"}
                or url.username or url.password or url.path not in {"", "/"}
                or url.query or url.fragment):
            raise ValueError("llama.cpp endpoint must be a loopback HTTP origin")
        super().__init__(model, base_url, timeout_seconds, transport, audit_dir, trust_env=False)
        self.adapter_state = None

    def use_base_model(self):
        response = self._client.get("/lora-adapters")
        response.raise_for_status()
        previous = [{"id": x["id"], "scale": x["scale"]} for x in response.json()]
        disabled = [{**x, "scale": 0.0} for x in previous]
        self._client.post("/lora-adapters", json=disabled).raise_for_status()
        self.adapter_state = disabled
        return previous

    def restore_adapters(self, previous):
        self._client.post("/lora-adapters", json=previous).raise_for_status()
        self.adapter_state = previous

    def generate_json(
        self, system: str, text: str, schema: type[BaseModel], operation: str, version: str,
        context_size: int = 4096, max_output_tokens: int = 1536, thinking: bool = False,
        sampling_options: Optional[Dict[str, Any]] = None,
    ) -> JsonResult:
        del context_size  # Context/memory is bounded by the server, not per-request reallocation.
        if thinking:
            raise ValueError("This local client only supports non-thinking generation")
        if max_output_tokens < 1:
            raise ValueError("max_output_tokens must be positive")
        payload: Dict[str, Any] = {
            "model": self.model,
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": text}],
            "stream": False, "temperature": 0,
            "max_tokens": min(max_output_tokens, 1536),
            "response_format": {"type": "json_schema", "json_schema": {
                "name": schema.__name__, "strict": True, "schema": schema.model_json_schema(),
            }},
        }
        allowed = {"temperature", "top_p", "top_k", "min_p", "presence_penalty",
                   "repeat_penalty", "seed"}
        if sampling_options:
            if not set(sampling_options) <= allowed:
                raise ValueError("Unsupported sampling option")
            payload.update(sampling_options)
        audit = Audit(self.audit_dir, operation, self.model, version, text)
        self.last_audit_path = audit.path
        attempt = {"request": payload}
        audit.record["attempts"].append(attempt)
        audit.save(base_url=self.base_url, provider="llama_cpp", adapter_state=self.adapter_state)
        try:
            response = self._client.post("/v1/chat/completions", json=payload)
            attempt.update(status_code=response.status_code, response_body=response.text)
            audit.save(status="received")
            response.raise_for_status()
            data = response.json()
            choice = data["choices"][0]
            finish_reason = choice.get("finish_reason")
            if finish_reason == "length":
                raise LlamaCppOutputLimitError(operation)
            if finish_reason != "stop":
                raise ValueError("Incomplete model generation; raw response retained")
            parsed = parse_json_content(choice["message"]["content"], schema)
            audit.save(status="validated", parsed=parsed.model_dump())
        except Exception as exc:
            audit.save(status="error", error_type=type(exc).__name__)
            raise
        usage = data.get("usage", {})
        return JsonResult(parsed=parsed, input_tokens=usage.get("prompt_tokens"),
                          output_tokens=usage.get("completion_tokens"),
                          output_mode="json_schema", audit=audit)
