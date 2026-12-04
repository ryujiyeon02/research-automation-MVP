import io
import json
import zipfile
from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo

import httpx

from research_automation.brief_context import render_context
from research_automation.briefing import render_economic_releases
from research_automation.collectors.calendar import (
    parse_bea_ics,
    parse_investing,
    release_rows,
    timezone_verified,
)
from research_automation.collectors.dart import collect_disclosures, parse_receipt_times
from research_automation.collectors.flows import collect_flows
from research_automation.collectors.release_news import dart_news
from research_automation.credentials import brief_credentials
from research_automation.issues import scan_issues


def test_calendar_does_not_import_released_values_and_checks_timezone():
    template = '''<table><tr id="eventRowId_1" data-event-datetime="2026/12/04 {clock}">
      <td class="flagCur"><span title="미국"></span></td>
      <td class="event"><a href="/economic-calendar/jobs">Employment</a></td>
      <td class="sentiment" title="높은 변동성 예상됨"></td>
      <td class="actual">99999</td><td class="forecast">88888</td></tr></table>'''
    korea = parse_investing(template.format(clock="22:30:00"))
    utc = parse_investing(template.format(clock="13:30:00"), timezone.utc)
    assert timezone_verified(korea, utc)
    assert not timezone_verified(korea, parse_investing(template.format(clock="22:30:00"), timezone.utc))
    assert not timezone_verified([], [])
    assert "99999" not in json.dumps(korea) and "88888" not in json.dumps(korea)
    assert korea[0]["importance"] == 3


def test_recent_releases_include_values_and_exclude_future_and_old_calendar_rows():
    template = '''<tr id="eventRowId_{id}" data-event-datetime="{when}">
      <td class="flagCur"><span title="미국"></span></td>
      <td class="event"><a href="/economic-calendar/example">{name}</a></td>
      <td class="sentiment" title="높은 변동성 예상됨"></td>
      <td class="act">{actual}</td><td class="fore">55.0</td><td class="prev">55.5</td></tr>'''
    before = datetime.fromisoformat("2026-12-01T07:00:00+09:00")
    cutoff = datetime.fromisoformat("2026-12-02T07:00:00+09:00")
    events = parse_investing("".join(
        template.format(id=index, when=when, name=name, actual=actual)
        for index, (when, name, actual) in enumerate([
            ("2026/12/01 07:00:00", "Old", "54.1"),
            ("2026/12/02 00:00:00", "ISM 제조업 PMI", "55.4"),
            ("2026/12/02 07:00:00", "Pending", "—"),
            ("2026/12/02 07:00:01", "Future", "99.9"),
        ])
    ), release_window=(before, cutoff))
    releases = release_rows(events + [events[1]])
    assert [row["name"] for row in releases] == ["ISM 제조업 PMI", "Pending"]
    assert releases[0]["actual"] == "55.4"
    assert releases[1]["actual"] is None
    assert "actual" not in events[0] and "actual" not in events[3]

    rendered = "\n".join(render_economic_releases({"releases": releases, "timezone_verified": True}))
    assert "| ISM 제조업 PMI | 55.4 | 55.0 | 55.5 |" in rendered
    assert "| Pending | 미확보 |" in rendered
    assert "Future" not in rendered and "99.9" not in rendered


def test_bea_dst_conversion_and_floating_dates_are_not_guessed():
    text = '''BEGIN:VCALENDAR
BEGIN:VEVENT
DTSTART;TZID=America/New_York:20261208T083000
SUMMARY:International Trade\\, October
UID:trade
END:VEVENT
BEGIN:VEVENT
DTSTART:20261209T083000
SUMMARY:Floating, do not guess
END:VEVENT
END:VCALENDAR'''
    events = parse_bea_ics(text)
    assert len(events) == 1
    assert events[0]["scheduled_at"] == "2026-12-08T22:30:00+09:00"


def test_dart_receipt_clock_requires_matching_day():
    html = '''<table><tr><td>16:01</td><td><a href="/dsaf001/main.do?rcpNo=20261127000001">Report</a></td>
    <td>2026.11.27</td></tr></table>'''
    clocks = parse_receipt_times(html, date(2026, 11, 27))
    assert datetime.fromisoformat(clocks["20261127000001"]) > datetime(2026, 11, 27, 16, tzinfo=ZoneInfo("Asia/Seoul"))
    assert not parse_receipt_times(html, date(2026, 11, 26))


def test_large_dart_contract_outside_watchlist_is_eligible_but_late_and_small_are_not():
    cutoff = datetime.fromisoformat("2026-12-03T16:00:00+09:00")
    start = datetime.fromisoformat("2026-12-02T16:00:00+09:00")

    def filing(company, ratio, when):
        facts = [["계약금액(원)", "989,200,000,000"], ["매출액대비(%)", ratio]]
        return {"corp_name": company, "received_at": when, "watchlist": False,
                "url": f"https://dart.fss.or.kr/{company}", "report_nm": "단일판매ㆍ공급계약체결",
                "disclosure_facts": {"facts": [{"cells": cells, "evidence_text": " | ".join(cells)} for cells in facts]}}

    context = {"dart": {"filings": [filing("large", "12.26", "2026-12-03T15:55:00+09:00"),
                                     filing("small", "1.26", "2026-12-03T15:55:00+09:00"),
                                     filing("late", "12.26", "2026-12-03T16:01:00+09:00")]}}
    lead, = dart_news(start, cutoff, context)
    assert lead["title"].startswith("large") and "12.26" in lead["article_body"]


def test_flow_money_conversion_preserves_missing_values():
    stock = {"name": "Example", "status": "ok", "observations": [
        {"variable_id": "KRX:123456:prsn_ntby_tr_pbmn", "observation_date": "2026-11-27", "value": -12345},
        {"variable_id": "KRX:123456:frgn_ntby_tr_pbmn", "observation_date": "2026-11-27", "value": 23456}]}
    context = {"flows": {"status": "collected", "date": "2026-11-27", "securities": [stock]}}
    text = "\n".join(render_context(context))
    assert "-123.45 | +234.56 | 미확보" in text
    assert "시장 전체 수급이 아닙니다" in text


def test_flows_stop_after_repeated_connection_failure(tmp_path, monkeypatch):
    calls = []

    class FailingClient:
        def __init__(self, *args, **kwargs): pass
        def __enter__(self): return self
        def __exit__(self, *_args): pass

        def domestic_investor_day(self, code, day):
            calls.append(code)
            raise httpx.ConnectError("transient test failure")

    monkeypatch.setattr("research_automation.collectors.flows.MeritzClient", FailingClient)
    watchlist = [{"code": f"{i:06d}", "name": str(i)} for i in range(1, 6)]
    result = collect_flows({"MERITZ_APP_KEY": "key", "MERITZ_APP_SECRET": "secret"},
                           watchlist, date(2026, 12, 3), tmp_path)
    assert len(calls) == 3 and result["status"] == "failed"
    assert [row["status"] for row in result["securities"]] == ["failed"] * 3 + ["not_requested"] * 2


def test_secret_allowlist_does_not_load_accounts(tmp_path, monkeypatch):
    for name in ("DART_API_KEY", "MERITZ_APP_KEY", "MERITZ_APP_SECRET"):
        monkeypatch.delenv(name, raising=False)
    (tmp_path / ".env").write_text("DART_API_KEY='test-key'\nKIS_ACCOUNT='private-account'\n")
    values = brief_credentials(tmp_path)
    assert values["DART_API_KEY"] == "test-key"
    assert "KIS_ACCOUNT" not in values


def test_topic_scan_keeps_battery_and_policy_headlines_without_model():
    articles = [{"title": title, "publisher": "Test", "published_at": "2026-11-27T06:00:00+00:00", "url": "https://example.com"}
                for title in ("ESS 배터리 수요 확대", "관세 정책 발표")]
    scan = scan_issues({"articles": articles}, {"series": []})
    assert len(scan["topics"]["이차전지"]) == 1
    assert len(scan["topics"]["정책·관세"]) == 1
    articles[0]["title"] = "Business press assessment"
    assert not scan_issues({"articles": articles}, {"series": []})["topics"]["이차전지"]


def test_dart_late_receipt_excluded_unknown_time_is_reference_and_key_not_saved(tmp_path):
    rows = [{"rcept_no": f"2026112700000{n}", "stock_code": "123456", "report_nm": "주요사항보고서", "corp_name": "Test"}
            for n in (1, 2, 3)]
    xml_zip = io.BytesIO()
    with zipfile.ZipFile(xml_zip, "w") as archive:
        archive.writestr("report.xml", "<doc>Original disclosure</doc>")
    html = "<table>" + "".join(f'<tr><td>{clock}</td><td><a href="/?rcpNo=2026112700000{n}">Report</a></td><td>2026.11.27</td></tr>'
                                for n, clock in ((1, "15:59"), (2, "16:01"))) + "</table>"
    def handler(request):
        if request.url.path.endswith("list.json"):
            return httpx.Response(200, json={"status": "000", "list": rows, "total_page": 1})
        if request.url.path.endswith("document.xml"):
            return httpx.Response(200, content=xml_zip.getvalue())
        return httpx.Response(200, text=html)
    result = collect_disclosures("private-test-key", [{"code": "123456"}],
                                 datetime(2026, 11, 27, 16, tzinfo=ZoneInfo("Asia/Seoul")),
                                 tmp_path, transport=httpx.MockTransport(handler))
    assert [x["rcept_no"] for x in result["filings"]] == ["20261127000001"]
    assert [x["rcept_no"] for x in result["reference_filings"]] == ["20261127000003"]
    assert result["filings"][0]["original_status"] == "downloaded"
    assert "private-test-key" not in (tmp_path / "dart.json").read_text()
