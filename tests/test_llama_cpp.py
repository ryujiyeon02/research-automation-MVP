import json

import httpx
import pytest

from research_automation.config import load_settings
from research_automation.llm.client import create_client
from research_automation.llm.llama_cpp import LlamaCppClient, LlamaCppOutputLimitError
from research_automation.models import ClaimsEnvelope


def response(content, reason="stop"):
    return httpx.Response(200, json={
        "choices": [{"finish_reason": reason, "message": {"content": content}}],
        "usage": {"prompt_tokens": 12, "completion_tokens": 8},
    })


def test_extraction_uses_local_schema_and_keeps_grounding(tmp_path):
    source = "Higher costs reduced operating profit."
    claims = [{"cause_variable": "Higher costs", "effect_variable": "operating profit",
               "direction": "decrease", "transmission_channel": "cost pressure",
               "horizon": "unknown", "modality": "observed", "confidence": 0.8,
               "evidence_text": source},
              {"cause_variable": "rates", "effect_variable": "profit", "direction": "decrease",
               "transmission_channel": "rates", "horizon": "unknown", "modality": "observed",
               "confidence": 0.9, "evidence_text": "Invented quotation absent from the source."}]

    def handler(request):
        assert request.url.path == "/v1/chat/completions"
        payload = json.loads(request.content)
        assert payload["response_format"]["json_schema"]["strict"] is True
        assert payload["max_tokens"] == 1536
        return response(json.dumps({"claims": claims}))

    with LlamaCppClient(transport=httpx.MockTransport(handler), audit_dir=tmp_path) as client:
        result = client.extract_claims(source)
    assert len(result.envelope.claims) == 1
    assert result.rejected_claims == 1
    assert result.input_tokens == 12
    audit = json.loads(result.audit_path.read_text())
    assert len(audit["parsed"]["claims"]) == 2
    assert len(audit["grounding_decisions"]) == 2
    assert "Invented quotation" in audit["attempts"][0]["response_body"]


@pytest.mark.parametrize("content,reason", [('{"claims": []}', "length"),
                                          ("not json", "stop"),
                                          ('{"claims": [], "extra": 1}', "stop")])
def test_failed_generation_is_retained_and_never_retried(tmp_path, content, reason):
    calls = []

    def handler(request):
        calls.append(request)
        return response(content, reason)

    with LlamaCppClient(transport=httpx.MockTransport(handler), audit_dir=tmp_path) as client:
        error_type = LlamaCppOutputLimitError if reason == "length" else ValueError
        with pytest.raises(error_type) as failure:
            client.generate_json("system", "source", ClaimsEnvelope, "test", "v1")
        if reason == "length":
            assert failure.value.operation == "test"
        audit = json.loads(client.last_audit_path.read_text())
    assert len(calls) == 1
    assert audit["status"] == "error"
    assert content in json.loads(audit["attempts"][0]["response_body"])["choices"][0]["message"]["content"]


@pytest.mark.parametrize("url", ["https://api.example.com", "http://example.com",
                                "http://localhost@evil.example", "http://localhost/v1",
                                "http://localhost?secret=x"])
def test_nonlocal_endpoints_are_rejected(url):
    with pytest.raises(ValueError, match="loopback"):
        LlamaCppClient(base_url=url)


def test_default_factory_uses_llama_not_ollama(tmp_path, monkeypatch):
    monkeypatch.delenv("LLM_BACKEND", raising=False)
    with create_client(load_settings(tmp_path)) as client:
        assert isinstance(client, LlamaCppClient)
