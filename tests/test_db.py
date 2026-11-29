from pathlib import Path

from research_automation import db
from research_automation.models import CausalClaim


def sample_document() -> dict:
    return {
        "source": "sec_edgar",
        "source_document_id": "0000000000-26-000001",
        "url": "https://example.test/filing",
        "title": "Example 10-Q",
        "published_at": "2026-01-01",
        "company_id": "0000000000",
        "filing_type": "10-Q",
        "period_end": "2025-12-31",
        "content_hash": "abc123",
        "raw_text": "Higher input costs reduced operating margin.",
    }


def test_document_upsert_and_claim_deduplication(tmp_path: Path) -> None:
    database_path = tmp_path / "research.db"
    db.init_db(database_path)
    first_id = db.upsert_document(database_path, sample_document())
    second_id = db.upsert_document(database_path, sample_document())
    assert first_id == second_id

    claim = CausalClaim(
        cause_variable="input costs",
        effect_variable="operating margin",
        direction="decrease",
        transmission_channel="cost pressure",
        horizon="short",
        modality="observed",
        confidence=0.95,
        evidence_text="Higher input costs reduced operating margin.",
    )
    assert db.insert_claims(database_path, first_id, [claim], "test-model", "v1") == 1
    assert db.insert_claims(database_path, first_id, [claim], "test-model", "v1") == 0


def test_shared_node_records_two_separately_evidenced_edges(tmp_path: Path) -> None:
    database_path = tmp_path / "research.db"
    db.init_db(database_path)
    document_id = db.upsert_document(database_path, sample_document())
    first = CausalClaim(cause_variable="금리 상승", effect_variable="이자비용 증가", direction="increase",
                        evidence_text="금리 상승으로 이자비용이 늘었다.", transmission_channel="비용 증가",
                        horizon="unknown", modality="observed", confidence=.9)
    second = first.model_copy(update={"cause_variable": "이자비용 증가", "effect_variable": "순이익 감소",
                                     "direction": "decrease", "evidence_text": "이자비용이 늘어 순이익이 줄었다."})
    assert db.insert_claims(database_path, document_id, [first, second], "test", "test") == 2
    graph = db.read_claim_graph(database_path, document_id)
    assert len(graph["nodes"]) == 3
    assert graph["edges"][0]["effect_node_id"] == graph["edges"][1]["cause_node_id"]
    assert all(edge["verification_status"] == "reported_claim" for edge in graph["edges"])
    assert [edge["evidence_text"] for edge in graph["edges"]] == [first.evidence_text, second.evidence_text]
