import io
import zipfile
from datetime import date, datetime

import httpx
import pytest

from research_automation.brief_context import render_context
from research_automation.collectors.earnings_calendar import (
    collect_earnings,
    parse_nasdaq,
    parse_notice_date,
)
from scripts.weekly_calendar import earnings_entries


def test_nasdaq_requires_the_requested_date_and_keeps_estimates_separate():
    report_day = date(2026, 12, 1)
    payload = {"status": {"rCode": 200}, "data": {
        "asOf": "Tue, Dec 1, 2026", "rows": [{
            "symbol": "MRVL", "name": "Marvell", "time": "time-after-hours",
            "marketCap": "$100,000,000", "epsForecast": "$0.79", "fiscalQuarterEnding": "Oct/2026",
        }],
    }}
    result = parse_nasdaq(payload, report_day)
    lines = render_context({"earnings": {"region": "us", "status": "collected", "events": result}})
    assert result[0]["confirmation"] == "provider_estimate"
    assert "| 2026-12-01 | Marvell (MRVL) | 장 마감 후 | $0.79 |" in "\n".join(lines)
    with pytest.raises(ValueError, match="different calendar date"):
        parse_nasdaq(payload, date(2026, 12, 2))


def test_dart_uses_amended_notice_date_from_source_table(tmp_path):
    cutoff = datetime.fromisoformat("2026-11-29T16:00:00+09:00")
    old, new = "20261125800001", "20261127800001"
    notice = {
        "corp_cls": "Y", "corp_name": "예시기업", "stock_code": "123456",
        "report_nm": "결산실적공시예고(안내공시)",
    }
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w") as zipped:
        zipped.writestr("notice.xml", """<table>
          <tr><td>결산대상기간 종료일</td><td>2026-09-30</td></tr>
          <tr><td>3. 결산실적 공시예정일</td><td>2026-12-02</td><td>2026-12-04</td></tr>
          <tr><td>3. 결산실적 공시예정일</td><td>2026-12-04</td></tr>
        </table>""")

    def handler(request):
        if request.url.path == "/api/list.json":
            return httpx.Response(200, json={"status": "000", "total_page": 1, "list": [
                {**notice, "rcept_no": old},
                {**notice, "rcept_no": new, "report_nm": "[기재정정]" + notice["report_nm"]},
            ]})
        assert request.url.path == "/api/document.xml"
        assert request.url.params["rcept_no"] == new
        return httpx.Response(200, content=archive.getvalue())

    result = collect_earnings(
        "kr", cutoff, tmp_path, dart_key="dummy", transport=httpx.MockTransport(handler),
    )
    assert result["status"] == "collected"
    assert [(x["date"], x["confirmation"]) for x in result["events"]] == [
        ("2026-12-04", "issuer_notice"),
    ]
    assert "dummy" not in (tmp_path / "earnings.json").read_text()
    assert parse_notice_date([{"cells": ["결산대상기간 종료일", "2026-09-30"]}]) is None


def test_korean_earnings_calendar_keeps_released_disclosure_separate_from_notice(tmp_path):
    company = {"corp_cls": "Y", "corp_name": "예시기업", "stock_code": "123456", "rcept_dt": "20261201"}

    def handler(request):
        assert request.url.path == "/api/list.json"
        return httpx.Response(200, json={"status": "000", "total_page": 1, "list": [
            {**company, "rcept_no": "20261201800869", "report_nm": "연결재무제표기준 영업(잠정)실적(공정공시)"},
            {**company, "rcept_no": "20261201800868", "report_nm": "연결재무제표기준 영업(잠정)실적(공정공시)"},
            {**company, "rcept_no": "20261201800867", "report_nm": "증권발행실적보고서(합병등)"},
        ]})

    cutoff = datetime.fromisoformat("2026-12-02T16:00:00+09:00")
    result = collect_earnings("kr", cutoff, tmp_path, dart_key="dummy", transport=httpx.MockTransport(handler))
    assert result["events"] == []
    release, = result["published"]
    assert release["url"].endswith("20261201800869")
    notice = {**release, "confirmation": "issuer_notice"}
    entry, = earnings_entries([{"events": [notice], "published": [release]}], date(2026, 11, 29), date(2026, 12, 5))
    assert entry["confirmation"] == "issuer_released"
    assert entry["report_title"].startswith("연결재무제표")


def test_korean_brief_lists_only_receipt_verified_earnings_releases():
    release = {"corp_name": "예시기업", "stock_code": "123456", "report_nm": "영업(잠정)실적(공정공시)",
               "url": "https://example.com/release", "received_at": "2026-12-01T16:02:00+09:00"}
    notice = {**release, "report_nm": "결산실적공시 예고(안내공시)"}
    unverified = {**release, "corp_name": "시각미확인", "received_at": None}
    lines = render_context({"dart": {"status": "collected", "filings": [release, notice],
                                    "reference_filings": [unverified], "coverage_truncated": False, "errors": []}})
    section = "\n".join(lines).split("## DART 공시 점검")[0]
    assert "| 12-01 16:02 | 예시기업 |" in section
    assert "시각미확인" not in section
    assert "예고" not in section


def test_weekly_calendar_refreshes_dart_even_with_an_existing_daily_snapshot(tmp_path, monkeypatch):
    from scripts import weekly_calendar

    now = datetime.now(weekly_calendar.KST)
    archived = tmp_path / "data" / "daily_briefs" / now.date().isoformat() / "01" / "kr" / "context" / "earnings"
    archived.mkdir(parents=True)
    (archived / "earnings.json").write_text('{"status":"collected","events":[],"published":[]}')
    read_regions = []

    def collect(region, *_args, **_kwargs):
        read_regions.append(region)
        result = {"status": "collected", "events": [], "errors": []}
        if region == "kr":
            result["published"] = [
                {"date": now.date().isoformat(), "symbol": "123456", "name": "새로 공시한 기업",
                 "timezone": "KST", "confirmation": "issuer_released", "provider": "DART",
                 "url": "https://example.com/disclosure"},
            ]
        return result

    monkeypatch.setattr(weekly_calendar, "collect_earnings", collect)
    monkeypatch.setattr(weekly_calendar, "brief_credentials", lambda *_: {"DART_API_KEY": "dummy"})
    monkeypatch.setattr(weekly_calendar, "collect_calendar", lambda *_a, **_k: {
        "timezone_verified": True, "coverage_truncated": False, "errors": [], "releases": [],
        "events": [{"scheduled_at": now.isoformat(), "importance": 2, "id": "test",
                    "country": "한국", "name": "지표", "provider": "Investing.com",
                    "url": "https://example.com/indicator"}],
    })
    snapshot = weekly_calendar.refresh_calendar(tmp_path)
    assert read_regions == ["us", "kr"]
    assert [row["title"] for row in snapshot["earnings"]] == ["새로 공시한 기업"]
