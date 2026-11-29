from datetime import datetime

from research_automation.sector_commentary import SectorDraft, collect_facts, compose_selection
from research_automation.sector_render import render_sector_commentary


def test_commentary_uses_session_prices_and_rejects_mismatched_sources():
    cutoff = datetime.fromisoformat("2026-11-27T16:00:00+09:00")
    context = {
        "sector_board": {
            "sectors": [{"name": "로봇", "etf": {"code": "etf"}}],
            "prices": [
                {"code": code, "name": name, "kind": kind, "group": "로봇", "status": "ok",
                 "date": day, "change_pct": change}
                for code, name, kind, day, change in (
                    ("etf", "로봇 ETF", "etf", "2026-11-27", 6.21),
                    ("a", "대표주 A", "stock", "2026-11-27", 13.92),
                    ("b", "대표주 B", "stock", "2026-11-27", -2.1),
                    ("c", "전날 종목", "stock", "2026-11-26", 100),
                )
            ],
            "ranking": {"securities": [{"code": "c", "current_change_pct": 100}]},
        },
        "flows": {"securities": [{"code": "a", "status": "ok", "observations": [
            {"variable_id": "KRX:a:frgn_ntby_tr_pbmn", "value": -1234,
             "unit": "KRW mn", "observation_date": "2026-11-27"},
            {"variable_id": "KRX:a:orgn_ntby_tr_pbmn", "value": 9999,
             "unit": "KRW mn", "observation_date": "2026-11-26"},
        ]}]},
        "issues": {"topics": {"로봇": [
            {"title": "업종 관련 기사", "url": "https://example.test/news", "published_at": "2026-11-27T15:00:00+09:00"},
            {"title": "마감 이후 기사", "url": "https://example.test/late", "published_at": "2026-11-27T16:01:00+09:00"},
        ]}},
        "dart": {"filings": [
            {"stock_code": "b", "report_nm": "비교주 공시", "url": "https://dart.fss.or.kr/report-b",
             "received_at": "2026-11-27T14:00:00+09:00"},
            {"stock_code": "a", "report_nm": "시각 미확인 공시", "url": "https://dart.fss.or.kr/report-a",
             "received_at": None},
        ]},
    }
    facts = collect_facts(context, cutoff)
    assert [row["id"] for row in facts[0]["stocks"]] == ["a", "b"]
    assert [row["title"] for row in facts[0]["news"]] == ["업종 관련 기사"]
    assert [row["title"] for row in facts[0]["filings"]] == ["비교주 공시"]

    selection = {"sector": "로봇", "stock": "a", "peer": "b", "news": "1N1", "filing": "1D1"}
    notes, rejected = compose_selection(facts, SectorDraft(items=[selection]))
    assert rejected[0]["reason"] == "mismatched_filing"
    assert notes[0]["selection_mode"] == "local_model"
    assert notes[0]["filing"] is None

    notes, rejected = compose_selection(facts, SectorDraft(items=[{**selection, "filing": None}]))
    assert not rejected
    report = "\n".join(render_sector_commentary({"notes": notes}))
    assert "외국인 12.34억원 순매도" in report
    assert "대표주 B -2.10%" in report
    assert "[업종 관련 기사](https://example.test/news)" in report
    assert "비교주 공시" not in report and "기관 99.99억원" not in report
    notes, rejected = compose_selection(facts, SectorDraft(items=[{**selection, "stock": "c"}]))
    assert rejected[0]["reason"] == "invalid_focus_stock"
    assert notes[0]["selection_mode"] == "python_fallback"


def test_comparison_requires_a_verbatim_shared_phrase_and_a_matching_filing():
    news = {"id": "1N1", "title": "로봇 기업 계약 보도", "excerpt": "A기업이 산업용 로봇 공급계약을 공시했다."}
    filing = {"id": "1D1", "stock": "a", "fact": {"evidence_text": "계약명 | 산업용 로봇 공급계약"}}
    group = {"name": "로봇", "stocks": [{"id": "a", "name": "A기업"}], "news": [news], "filings": [filing]}
    picked = {"sector": "로봇", "stock": "a", "peer": None, "news": "1N1", "filing": "1D1",
              "news_reason": "산업용 로봇 공급계약", "shared_phrase": "산업용 로봇 공급계약"}
    notes, rejected = compose_selection([group], SectorDraft(items=[picked]))
    assert not rejected and notes[0]["shared_phrase"] == "산업용 로봇 공급계약"

    news["excerpt"] = ""
    notes, rejected = compose_selection([group], SectorDraft(items=[picked]))
    assert notes[0]["shared_phrase"] is None and notes[0]["news_reason"] is None
    assert {item["reason"] for item in rejected} == {"shared_phrase_not_anchored", "news_quote_not_found"}
