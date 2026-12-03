from datetime import date, datetime
import json

import pytest

from research_automation.collectors.rates import parse_rate_page
from research_automation.macro_brief import macro_snapshot, render_macro
from scripts.daily_brief import require_publishable_inputs
from scripts.publish_briefs import CALENDAR_PUBLICATIONS, refresh_preview, stage_calendar
from scripts.weekly_calendar import PUBLIC_CALENDAR, earnings_entries


def test_scheduled_brief_rejects_missing_news_and_equity_indices():
    news = {"articles": []}
    market = {"series": [{"symbol": "^KS11", "status": "missing"},
                         {"symbol": "DGS10", "status": "ok"}]}
    with pytest.raises(ValueError, match="No news or equity-index observations"):
        require_publishable_inputs(news, market)

    market["series"][0]["status"] = "ok"
    require_publishable_inputs(news, market)

    market["series"][0]["status"] = "missing"
    require_publishable_inputs({"articles": [{"title": "Market news"}]}, market)


def test_calendar_publication_keeps_the_newer_snapshot(tmp_path):
    older = b'{"updated_at": "2026-12-01T16:00:00+09:00", "events": []}'
    newer = b'{"updated_at": "2026-12-02T07:00:00+09:00", "events": []}'
    assert stage_calendar(tmp_path, older) == [PUBLIC_CALENDAR.as_posix()]
    assert stage_calendar(tmp_path, newer) == [PUBLIC_CALENDAR.as_posix()]
    assert stage_calendar(tmp_path, older) == []
    assert stage_calendar(tmp_path, newer) == []
    assert (tmp_path / PUBLIC_CALENDAR).read_bytes() == newer


def test_earnings_lane_keeps_source_date_and_moves_us_after_close_to_next_kst_day():
    row = {"provider": "Nasdaq", "date": "2026-12-01", "symbol": "MRVL", "name": "Marvell",
           "timezone": "ET", "confirmation": "provider_estimate",
           "url": "https://www.nasdaq.com/market-activity/earnings", "session": "장 마감 후"}
    sources = [{"events": [row, {**row, "symbol": "OPEN", "session": "장 시작 전"}]}]
    before, after = earnings_entries(sources, date(2026, 12, 1), date(2026, 12, 2))
    assert before["date"] == "2026-12-01"
    assert after["date"] == "2026-12-02" and after["local_date"] == "2026-12-01"
    assert "when" not in after


def test_readme_follows_latest_issue_per_market(tmp_path):
    path = tmp_path / "README.md"
    path.write_text(
        "keep this title\n\n<!-- brief-preview:ko:start -->\nold\n<!-- brief-preview:ko:end -->\n"
        "\n<!-- brief-preview:en:start -->\nold\n<!-- brief-preview:en:end -->\n",
        encoding="utf-8",
    )
    calendar = tmp_path / CALENDAR_PUBLICATIONS
    reports = tmp_path / "reports"
    reports.mkdir()
    for filename, cutoff, line in (
        ("2026-11-27_kr_brief.md", "2026-11-27 16:00", "코스피 | 2026-11-27 | 4915 | +4.34%"),
        ("2026-11-26_us_brief.md", "2026-11-27 07:00", "S&P 500 | 2026-11-26 | 7100 | +1.01%"),
        ("2026-11-28_us_auto_brief.md", "2026-11-29 07:00", "S&P 500 | 2026-11-27 | 7297 | +1.60%"),
        ("2026-11-29_us_auto_brief_test.md", "2026-11-30 07:00", "S&P 500 | 2026-11-29 | 7500 | +2.0%"),
    ):
        (reports / filename).write_text(
            f"# {filename[:10]} report\n"
            f"- 정보 마감: **{cutoff} KST**\n- 실제 수집·생성: {cutoff} KST\n"
            f"\n## 시장 데이터\n\n| {line} | Provider |\n",
            encoding="utf-8",
        )
    refresh_preview(tmp_path, ["reports/2026-11-27_daily.pdf", "reports/2026-11-29_quant.pdf"])
    first = path.read_text(encoding="utf-8")
    assert first.startswith("keep this title")
    assert first.count("reports/2026-11-27_kr_brief.md") == 2
    assert first.count("reports/2026-11-28_us_auto_brief.md") == 2
    assert "auto_brief_test" not in first and "+1.01%" not in first
    assert "**+1.60%** (2026-11-27)" in first
    assert "\n[미국 브리핑 자세히 보기](reports/2026-11-28_us_auto_brief.md)\n" in first
    assert "\n[Read the Korea briefing (Korean)](reports/2026-11-27_kr_brief.md)\n" in first
    assert "| 시장 |" not in first
    links = json.loads(calendar.read_text(encoding="utf-8"))
    assert links["2026-11-29"]["us"].endswith("reports/2026-11-28_us_auto_brief.md")
    assert links["2026-11-27"]["kr"].endswith("reports/2026-11-27_kr_brief.md")
    assert links["2026-11-27"]["miffy"].endswith("reports/2026-11-27_daily.pdf")
    assert "miffy" not in links["2026-11-29"] and "2026-11-30" not in links
    refresh_preview(tmp_path)
    assert path.read_text(encoding="utf-8") == first
    assert json.loads(calendar.read_text(encoding="utf-8")) == links

    (reports / "2026-11-30_kr_auto_brief.md").write_text(
        "# 2026-11-30 report\n- 정보 마감: **2026-11-30 16:00 KST**\n"
        "- 실제 수집·생성: 2026-11-30 16:01 KST\n", encoding="utf-8",
    )
    refresh_preview(tmp_path)
    after = json.loads(calendar.read_text(encoding="utf-8"))
    assert after.pop("2026-11-30")["kr"].endswith("reports/2026-11-30_kr_auto_brief.md")
    assert after == links


def test_macro_keeps_rate_observation_dates_and_uses_basis_points():
    cutoff = datetime.fromisoformat("2026-11-28T07:00:00+09:00")
    observation = parse_rate_page(
        "2026-11-25: 4.85 2026-11-24: 4.80 Updated: Nov 27, 2026 3:16 PM CST", cutoff,
    )
    observation.update(symbol="DGS10", status="ok", name="미국 10년물", url="https://fred.test/10")
    shorter = {**observation, "symbol": "DGS3", "date": "2026-11-24", "close": 4.5}
    late = {**observation, "symbol": "DFEDTARU", "availability": "reference_only_late"}
    snapshot = macro_snapshot({"series": [observation, shorter, late]}, "2026-11-27")
    assert snapshot["spread"] is None
    assert snapshot["available_symbols"] == ["DGS10", "DGS3"]
    text = "\n".join(render_macro(snapshot, {"topic_ids": []}))
    assert "2026-11-24 대비 +5bp" in text
    assert "10년물 − 3년물" not in text

    shorter["date"] = "2026-11-25"
    same_date = macro_snapshot({"series": [observation, shorter]}, "2026-11-27")
    assert same_date["spread"] == {"date": "2026-11-25", "bp": 35.0}


def test_macro_commentary_uses_same_session_and_prior_date_for_both_rates():
    day, previous = "2026-12-02", "2026-12-01"
    rows = [{"symbol": symbol, "name": symbol, "date": day, "previous_date": previous,
             "close": close, "change_bp": change, "url": "https://fred.stlouisfed.org/", "status": "ok"}
            for symbol, close, change in [("DGS3", 4.8, 0), ("DGS10", 5.1, 2), ("DFEDTARU", 4.0, 0)]]
    chosen = {"topic_ids": ["term_spread", "policy_target"]}
    text = "\n".join(render_macro(macro_snapshot({"series": rows}, day), chosen))
    assert "+28bp" in text and "+30bp로 2bp 확대" in text
    assert "### 오늘의 금리 변화" in text and "금융 어댑터가" not in text
    rows[0]["previous_date"] = "2026-11-30"
    text = "\n".join(render_macro(macro_snapshot({"series": rows}, day), chosen))
    assert "### 오늘의 금리 변화" not in text


def test_treasury_observation_and_publication_both_respect_cutoff():
    from research_automation.collectors.rates import parse_treasury_curve

    xml = b"""<feed xmlns="http://www.w3.org/2005/Atom" xmlns:m="urn:metadata" xmlns:d="urn:data">
      <entry><updated>2026-11-28T01:00:00Z</updated><content><m:properties>
        <d:NEW_DATE>2026-11-25T00:00:00</d:NEW_DATE><d:BC_10YEAR>4.85</d:BC_10YEAR>
      </m:properties></content></entry>
      <entry><updated>2026-11-29T01:01:10Z</updated><content><m:properties>
        <d:NEW_DATE>2026-11-27T00:00:00</d:NEW_DATE><d:BC_2YEAR>4.69</d:BC_2YEAR>
        <d:BC_10YEAR>4.94</d:BC_10YEAR><d:BC_30YEAR>5.33</d:BC_30YEAR>
      </m:properties></content></entry>
    </feed>"""
    cutoff = datetime.fromisoformat("2026-11-30T07:00:00+09:00")
    available = parse_treasury_curve(xml, cutoff)
    assert {key: row["close"] for key, row in available.items()} == {
        "DGS2": 4.69, "DGS10": 4.94, "DGS30": 5.33,
    }
    assert available["DGS10"]["change_bp"] == 9
    earlier = parse_treasury_curve(xml, datetime.fromisoformat("2026-11-29T07:00:00+09:00"))
    assert earlier["DGS10"]["date"] == "2026-11-25"


def test_treasury_archive_keeps_previous_month_and_checks_official_publish_time(tmp_path):
    import httpx

    from research_automation.collectors.rates import collect_rates

    xml = b"""<feed xmlns="http://www.w3.org/2005/Atom" xmlns:m="urn:metadata" xmlns:d="urn:data">
      <entry><updated>2026-11-30T21:08:19Z</updated><content><m:properties>
        <d:NEW_DATE>2026-11-30T00:00:00</d:NEW_DATE><d:BC_10YEAR>4.93</d:BC_10YEAR>
      </m:properties></content></entry>
      <entry><updated>2026-12-01T20:44:54Z</updated><content><m:properties>
        <d:NEW_DATE>2026-12-01T00:00:00</d:NEW_DATE><d:BC_10YEAR>5.06</d:BC_10YEAR>
      </m:properties></content></entry>
    </feed>"""

    def respond(request):
        if request.url.path.endswith("/current.json"):
            return httpx.Response(200, json={"effective_date": "2026-12-01", "published_at": "2026-12-01T20:46:43.083Z",
                                             "legacy_type": "daily_treasury_yield_curve", "complete": True,
                                             "current": {"Date": "12/01/2026", "10 Yr": "5.06", "2 Yr": "4.84"}})
        if request.url.host == "home.treasury.gov":
            assert request.url.path.endswith("/daily-treasury-rate-archives/par-yield-curve-rates-2026.xml")
            return httpx.Response(200, content=xml)
        return httpx.Response(404)

    before, after = (
        next(r for r in collect_rates(datetime.fromisoformat(f"2026-12-02T{time}:00+09:00"),
                                      tmp_path / time.replace(":", ""), transport=httpx.MockTransport(respond))
             if r["symbol"] == "DGS10")
        for time in ("05:45", "07:00")
    )
    assert before["date"] == "2026-11-30"
    assert after["date"] == "2026-12-01" and after["previous_date"] == "2026-11-30"
    assert after["close"] == 5.06 and after["change_bp"] == 13
    fallback = collect_rates(datetime.fromisoformat("2026-12-02T07:00:00+09:00"), tmp_path / "current_only",
                             transport=httpx.MockTransport(respond))
    two_year = next(row for row in fallback if row["symbol"] == "DGS2")
    assert two_year["transport"] == "official_treasury_current_json" and two_year["close"] == 4.84
    assert two_year["change_bp"] is None
