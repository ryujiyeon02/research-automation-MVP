import json

import httpx
import pytest

from research_automation.llm.feedback import review_with_feedback
from research_automation.llm.llama_cpp import LlamaCppClient
from research_automation.models import CausalClaim, ClaimsEnvelope

SOURCE = "Higher costs reduced operating profit."


@pytest.mark.parametrize(
    "mode", ["repaired", "rejected_again", "unanchored", "disjoint", "bad_review_id",
             "inconsistent_review", "contradictory_feedback"],
)
def test_revision_requires_a_grounded_llm_recheck(tmp_path, mode):
    corrected = CausalClaim(
        cause_variable="Higher costs", effect_variable="operating profit",
        direction="decrease", transmission_channel="Higher costs reduced operating profit",
        horizon="unknown", modality="observed", confidence=0.8, evidence_text=SOURCE,
    )
    original = corrected.model_copy(update={"direction": "increase"})
    proposal = corrected if mode != "unanchored" else corrected.model_copy(
        update={"evidence_text": "Higher costs increased operating profit."},
    )
    source = SOURCE
    if mode == "disjoint":
        unrelated = "Fuel prices reduced trucking margins."
        source += " " + unrelated
        proposal = corrected.model_copy(update={"evidence_text": unrelated})
    checked = mode not in ("unanchored", "disjoint", "bad_review_id")
    payloads = [
        {"relations": [{"statement": SOURCE, "quote": SOURCE, "sentence_ids": [0]}]},
        {"status": "rejected", "sentence_ids": [99] if mode == "bad_review_id" else [0],
         "source_modality": "observed", "reason": "The direction was reversed.",
         "feedback": "Change direction to decrease."},
    ]
    if mode != "bad_review_id":
        payloads.append({"claims": [proposal.model_dump()]})
    if checked:
        payloads.append({
            "status": "rejected" if mode == "rejected_again" else "supported",
            "source_modality": "forecast" if mode == "inconsistent_review" else "observed",
            "sentence_ids": [0], "reason": "Rechecked.",
            "feedback": "Revise again." if mode in ("rejected_again", "contradictory_feedback") else "",
        })
    received = []

    def handler(request):
        messages = json.loads(request.content)["messages"]
        received.append(json.loads(messages[-1]["content"]))
        return httpx.Response(200, json={
            "choices": [{
                "finish_reason": "stop",
                "message": {"content": json.dumps(payloads[len(received) - 1])},
            }],
            "usage": {"prompt_tokens": 12, "completion_tokens": 8},
        })

    with LlamaCppClient(transport=httpx.MockTransport(handler), audit_dir=tmp_path) as client:
        result = review_with_feedback(client, ClaimsEnvelope(claims=[original]), source)

    assert len(received) == len(payloads) == len(result.review_audits)
    assert set(received[0]) == {"source"}
    assert received[1]["candidate"]["direction"] == "increase"
    assert result.envelope.claims == ([corrected] if mode == "repaired" else [])
    record = json.loads(result.audit_path.read_text())
    assert record["candidates"] == [original.model_dump()]
    assert len(record["stage_timings"]) == len(received)
    if checked:
        assert received[3]["candidate"]["direction"] == "decrease"
        assert "review" not in received[3]
        revised = record["decisions"][0]["revision_status"]
        inconsistent = mode in ("inconsistent_review", "contradictory_feedback")
        assert revised["status"] == ("held" if inconsistent else payloads[-1]["status"])
    if mode == "disjoint":
        assert record["decisions"][0]["revision_status"]["reason"] == "revision_evidence_disjoint"
