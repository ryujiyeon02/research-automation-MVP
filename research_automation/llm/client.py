"""Select the local backend without changing source-evidence policies."""
from research_automation.config import Settings
from research_automation.llm.llama_cpp import LlamaCppClient
from research_automation.llm.ollama import OllamaClient


def create_client(settings: Settings, timeout_seconds: float = 180) -> OllamaClient:
    options = {"timeout_seconds": timeout_seconds,
               "audit_dir": settings.project_root / "data" / "llm_runs"}
    if settings.llm_backend == "llama_cpp":
        return LlamaCppClient(settings.local_model, settings.local_base_url, **options)
    if settings.llm_backend == "ollama":
        return OllamaClient(settings.ollama_model, settings.ollama_base_url, **options)
    raise ValueError("LLM_BACKEND must be llama_cpp or ollama")


def model_name(settings: Settings) -> str:
    return settings.local_model if settings.llm_backend == "llama_cpp" else settings.ollama_model
