from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import httpx
from bs4 import BeautifulSoup

from research_automation.collectors.monetary_policy import (
    SourceCache, parse_ecb_rates, parse_fed_dots, parse_fed_statement,
    render_monetary_context, rss_items, collect_credit,
)


def test_fed_range_and_effective_date_are_distinct():
    published = datetime(2026, 12, 9, 14, tzinfo=ZoneInfo("America/New_York"))
    text = "The Committee decided to raise the target range for the federal funds rate by 1/4 percentage point to 4 to 4-1/4 percent."
    row = parse_fed_statement(text, published, "https://example.com/fed", published + timedelta(hours=3))
    assert (row["lower"], row["rate"]) == (3.75, 4.0)
    assert (row["decision_lower"], row["decision_rate"]) == (4.0, 4.25)
    assert row["pending_effective"] is True
    later = parse_fed_statement(text, published, "https://example.com/fed", published + timedelta(days=1))
    assert (later["lower"], later["rate"], later["change_bp"]) == (4.0, 4.25, 25)


def test_ecb_future_effective_rate_does_not_replace_current_overnight():
    soup = BeautifulSoup("""<table><tr><th>Date</th><th>Deposit facility</th></tr>
     <tr><td>2026</td><td>23 Dec.</td><td>2.75</td></tr>
     <tr><td>2026</td><td>16 Sep.</td><td>2.50</td></tr></table>""", "html.parser")
    before = datetime(2026, 12, 22, 16, tzinfo=ZoneInfo("Asia/Seoul"))
    assert parse_ecb_rates(soup, before) == (2.50, "2026-09-16")
    assert parse_ecb_rates(soup, before + timedelta(days=1)) == (2.75, "2026-12-23")


def test_fed_dot_median_uses_distribution_not_rounded_projection():
    soup = BeautifulSoup("""<table><tr><th>Midpoint of target range or target level (Percent)</th><th>2027</th></tr>
       <tr><td>4.875</td><td>8</td></tr><tr><td>4.625</td><td>9</td></tr><tr><td>3.625</td><td>1</td></tr></table>
       <table><tr><td>Federal funds rate</td><td>4.6</td></tr>
       <tr><td>September projection</td><td>4.1</td></tr></table>""", "html.parser")
    result = parse_fed_dots(soup, datetime(2026, 12, 9, tzinfo=timezone.utc), "https://example.com/sep")
    assert result["medians"]["2027"] == 4.625
    assert result["previous_rounded_medians"]["2027"] == 4.1
    assert result["distribution"]["2027"] == {"3.625": 1, "4.625": 9, "4.875": 8}


def test_rss_cutoff_and_shared_compressed_cache(tmp_path: Path):
    cutoff = datetime(2026, 12, 22, 7, tzinfo=ZoneInfo("Asia/Seoul"))
    feed = b'''<rss><channel><item><title>Actual decision</title><link>https://example.com/old</link><pubDate>Mon, 21 Dec 2026 21:50:00 GMT</pubDate></item>
      <item><title>New decision</title><link>https://example.com/new</link><pubDate>Mon, 21 Dec 2026 22:05:00 GMT</pubDate></item></channel></rss>'''
    calls = []
    def handler(request):
        calls.append(request.url)
        return httpx.Response(200, content=feed)
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        raw, _ = SourceCache(tmp_path, client, cutoff).get("https://example.com/rss")
        assert rss_items(raw, cutoff, lambda _: True)[0][1] == "https://example.com/old"
        raw2, receipt = SourceCache(tmp_path, client, cutoff + timedelta(minutes=1)).get("https://example.com/rss")
    assert feed == raw2 and receipt["cache"] == "hit" and len(calls) == 1
    assert len(list((tmp_path / "objects").glob("*.gz"))) == 1


def test_credit_spreads_keep_observation_date_and_basis_points(tmp_path: Path):
    cutoff = datetime(2026, 12, 22, 7, tzinfo=ZoneInfo("Asia/Seoul"))
    page = b"<html><p>2026-12-18: 0.97</p><p>2026-12-17: 0.99</p><p>Updated: Dec 21, 2026 9:06 AM CST</p></html>"
    with httpx.Client(transport=httpx.MockTransport(lambda _: httpx.Response(200, content=page))) as client:
        row = collect_credit(SourceCache(tmp_path, client, cutoff), cutoff, "BAMLC0A0CM")
    assert (row["date"], row["spread_bp"], row["change_bp"]) == ("2026-12-18", 97.0, -2.0)
    lines = render_monetary_context({"policy": {}, "credit": {"BAMLC0A0CM": row}})
    assert any("97bp" in line and "-2bp" in line for line in lines)
