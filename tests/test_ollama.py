import json

import httpx
import pytest
from pydantic import ValidationError

from research_automation.llm.ollama import (
    OllamaClient,
    filter_grounded_claims,
    select_relevant_text,
)
from research_automation.models import CausalClaim, ClaimsEnvelope


def make_claim(evidence_text: str) -> CausalClaim:
    return CausalClaim(
        cause_variable="input costs",
        effect_variable="operating margin",
        direction="decrease",
        transmission_channel="cost pressure",
        horizon="short",
        modality="observed",
        confidence=0.95,
        evidence_text=evidence_text,
    )


def test_select_relevant_text_keeps_causal_paragraph_and_context() -> None:
    text = "Introduction\nNeutral paragraph\nMargin fell because input costs rose.\nOutlook"
    selected = select_relevant_text(text, max_chars=1_000)
    assert "Neutral paragraph" in selected
    assert "Margin fell because input costs rose." in selected
    assert "Outlook" in selected


def test_filter_grounded_claims_rejects_invented_evidence() -> None:
    source = "Higher input costs reduced operating margin."
    envelope = ClaimsEnvelope(
        claims=[
            make_claim("Higher input costs reduced operating margin."),
            make_claim("Interest rates reduced operating margin."),
        ]
    )
    filtered = filter_grounded_claims(envelope, source)
    assert len(filtered.claims) == 1
    assert filtered.claims[0].evidence_text.startswith("Higher input costs")


@pytest.mark.parametrize("source,evidence", [
    # Actual typography-only rejections retained in the 2026-11-05 AMD response.
    ("we expect growth to accelerate further in the fourth quarter as we scale Helios and ‘Venice’ production.",
     "we expect growth to accelerate further in the fourth quarter as we scale Helios and 'Venice' production"),
    ("Client business revenue was $2.9 billion, up 7% year-over-year, driven by sales of AMD Ryzen™ mobile processors.",
     "Client business revenue was $2.9 billion, up 7% year-over-year, driven by sales of AMD Ryzen mobile processors."),
    # A separate synthetic control for double quotes and a registered trademark.
    ('Sales of “Product®” increased.', 'Sales of "Product" increased.'),
])
def test_grounding_accepts_typography_without_rewriting_evidence(source, evidence):
    candidate = make_claim(evidence)
    result = filter_grounded_claims(ClaimsEnvelope(claims=[candidate]), source)
    assert result.claims == [candidate]
    assert result.claims[0].evidence_text == evidence


@pytest.mark.parametrize("source,evidence", [
    ("Revenue rose 7% because demand grew.", "Revenue rose 17% because demand grew."),
    ("Revenue rose 7% because demand grew.", "Revenue rose 7 because demand grew."),
    ("Revenue was $2.9 billion.", "Revenue was $29 billion."),
    ("Revenue was $2.9 billion.", "Revenue was $2.9 million."),
    ("Revenue was $2.9 billion.", "Revenue was €2.9 billion."),
    ("The change was -2.9%.", "The change was 2.9%."),
    ("Costs did not reduce margin.", "Costs did reduce margin."),
])
def test_grounding_still_rejects_changed_numbers_units_signs_and_negation(source, evidence):
    result = filter_grounded_claims(ClaimsEnvelope(claims=[make_claim(evidence)]), source)
    assert result.claims == []


def test_typography_only_evidence_cannot_match_empty_text():
    result = filter_grounded_claims(
        ClaimsEnvelope(claims=[make_claim("™™™™™")]), "Any original source text.",
    )
    assert result.claims == []


def test_grounding_does_not_judge_claim_roles_when_the_quote_is_real():
    source = "Higher input costs reduced operating margin."
    wrong_role = make_claim(source).model_copy(update={"cause_variable": "Interest rates"})
    result = filter_grounded_claims(ClaimsEnvelope(claims=[wrong_role]), source)
    # A faithful quote is insufficient: semantic review must check the claimed cause.
    assert result.claims == [wrong_role]


def test_ollama_client_uses_json_schema_and_records_usage() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api/chat"
        payload = json.loads(request.content)
        assert payload["model"] == "qwen3.5:9b"
        assert payload["stream"] is False
        assert payload["think"] is False
        assert payload["format"]["type"] == "object"
        assert payload["options"]["temperature"] == 0
        assert payload["options"]["num_ctx"] == 8_192
        assert payload["options"]["num_predict"] == 3_000
        content = ClaimsEnvelope(
            claims=[make_claim("Higher input costs reduced operating margin.")]
        ).model_dump_json()
        return httpx.Response(
            200,
            json={
                "message": {"role": "assistant", "content": content},
                "prompt_eval_count": 120,
                "eval_count": 45,
            },
        )

    transport = httpx.MockTransport(handler)
    with OllamaClient(
        model="qwen3.5:9b",
        base_url="http://ollama.test",
        transport=transport,
    ) as client:
        result = client.extract_claims("Higher input costs reduced operating margin.")

    assert len(result.envelope.claims) == 1
    assert result.input_tokens == 120
    assert result.output_tokens == 45
    assert result.rejected_claims == 0


def test_mlx_without_xgrammar_falls_back_and_keeps_grounding():
    calls = []

    def handler(request):
        payload = json.loads(request.content)
        calls.append(payload)
        if "format" in payload:
            return httpx.Response(501, json={"error": "structured output is unavailable"})
        assert "JSON Schema:" in payload["messages"][0]["content"]
        content = ClaimsEnvelope(claims=[
            make_claim("Higher input costs reduced operating margin."),
            make_claim("Invented evidence not in the source."),
        ]).model_dump_json()
        return httpx.Response(200, json={"message": {"content": content}})

    with OllamaClient("qwen3.5:9b", transport=httpx.MockTransport(handler)) as client:
        result = client.extract_claims("Higher input costs reduced operating margin.")
        client.extract_claims("Higher input costs reduced operating margin.")
    assert len(calls) == 3
    assert result.output_mode == "validated_json"
    assert len(result.envelope.claims) == 1
    assert result.rejected_claims == 1


def test_schema_fallback_still_rejects_invalid_json():
    def handler(request):
        if "format" in json.loads(request.content):
            return httpx.Response(501, json={"error": "structured output is unavailable"})
        return httpx.Response(200, json={"message": {"content": "not JSON"}})

    with (
        OllamaClient("qwen3.5:9b", transport=httpx.MockTransport(handler)) as client,
        pytest.raises(ValidationError),
    ):
        client.extract_claims("Higher input costs reduced operating margin.")


def test_other_server_errors_do_not_trigger_schema_fallback():
    calls = []

    def handler(request):
        calls.append(request)
        return httpx.Response(500, json={"error": "model failed"})

    with (
        OllamaClient("qwen3.5:9b", transport=httpx.MockTransport(handler)) as client,
        pytest.raises(RuntimeError, match="model failed"),
    ):
        client.extract_claims("Higher input costs reduced operating margin.")
    assert len(calls) == 1


def test_single_json_code_fence_is_parsed_without_bypassing_schema():
    from research_automation.llm.ollama import parse_claim_content

    content = ClaimsEnvelope(claims=[make_claim("Costs reduced margins.")]).model_dump_json()
    assert len(parse_claim_content("```json\n" + content + "\n```").claims) == 1
    with pytest.raises(ValidationError):
        parse_claim_content('```json\n{"claims": [{"cause_variable": "costs"}]}\n```')


def test_prose_around_json_code_fence_is_rejected():
    from research_automation.llm.ollama import parse_claim_content

    with pytest.raises(ValidationError):
        parse_claim_content('Here is my answer:\n```json\n{"claims": []}\n```')
