from datetime import datetime, timezone

import httpx
import pytest

from research_automation.briefing import BriefDraft, select_news, validate_draft
from research_automation.collectors import market_snapshot
from research_automation.collectors.market_snapshot import completed_rows, us_close
from research_automation.collectors.news import in_window, parse_feed


def test_rss_time_window_excludes_later_news_and_undated_items():
    payload = b'''<rss><channel>
    <item><title>Before</title><link>https://example.com/before</link>
      <pubDate>Fri, 27 Nov 2026 06:59:00 GMT</pubDate></item>
    <item><title>After</title><link>https://example.com/after</link>
      <pubDate>Fri, 27 Nov 2026 07:01:00 GMT</pubDate></item>
    <item><title>Undated</title><link>https://example.com/undated</link></item>
    </channel></rss>'''
    cutoff = datetime(2026, 11, 27, 7, tzinfo=timezone.utc)  # 16:00 KST
    start = datetime(2026, 11, 26, 7, tzinfo=timezone.utc)
    articles = parse_feed(payload, "https://example.com/rss", cutoff)
    assert len(articles) == 2
    assert [x["title"] for x in articles if in_window(x, start, cutoff)] == ["Before"]


def test_google_rss_is_headline_only_and_deduplicates_publisher_suffix():
    collected = datetime(2026, 11, 28, tzinfo=timezone.utc)
    google = b'''<rss><channel><item><title>Market news - Publisher</title>
      <link>https://news.google.com/rss/articles/opaque</link>
      <source url="https://example.com">Publisher</source>
      <description>&lt;a&gt;Market news&lt;/a&gt;</description>
      <pubDate>Fri, 27 Nov 2026 06:00:00 GMT</pubDate></item></channel></rss>'''
    direct = google.replace(b"Market news - Publisher", b"Market news").replace(
        b"https://news.google.com/rss/articles/opaque", b"https://example.com/article")
    a = parse_feed(google, "https://news.google.com/rss", collected)[0]
    b = parse_feed(direct, "https://example.com/rss", collected)[0]
    assert a["content_level"] == "headline_only"
    assert a["text"] == "Market news - Publisher"
    assert a["id"] == b["id"]


def test_direct_rss_without_description_is_not_article_excerpt():
    payload = b'''<rss><channel><item><title>Market news</title>
      <link>https://example.com/news</link>
      <pubDate>Fri, 27 Nov 2026 06:00:00 GMT</pubDate></item></channel></rss>'''
    article = parse_feed(payload, "https://example.com/rss", datetime.now(timezone.utc))[0]
    assert article["content_level"] == "headline_only"


def test_us_selection_excludes_parade_and_prioritizes_market_close():
    titles = ["Photos: Thanksgiving parade", "Wall Street stocks jump to close out week",
              "Fed interest rate outlook"]
    articles = [{"title": title, "text": title, "content_level": "headline_only",
                 "published_at": "2026-11-27T18:00:00+00:00"} for title in titles]
    selected = select_news({"articles": articles}, "us")
    assert len(selected) == 2
    assert selected[0]["title"] == titles[1]


def test_us_leads_prefer_closing_and_new_data_over_headline_only_bank_followup():
    headlines = [
        ("Evansville's United Fidelity Bank seized in biggest U.S. bank failure since 2024", 17),
        ("U.S. Stocks Rise on Continued AI Strength", 21),
        ("Job openings rose in October to highest level in more than two years", 17),
        ("Marvell's stock falls despite upbeat earnings", 21),
    ]
    news = {"articles": [
        {"title": title, "text": title, "content_level": "headline_only",
         "published_at": f"2026-12-01T{hour}:30:00+00:00"}
        for title, hour in headlines
    ]}
    selected = select_news(news, "us", limit=3)
    assert selected[0]["title"] == headlines[1][0]
    assert {x["title"] for x in selected} == {title for title, _ in headlines[1:]}


def test_korean_close_bar_cannot_enter_before_1530_kst():
    stamp = int(datetime(2026, 11, 27, tzinfo=timezone.utc).timestamp())
    raw = {"timestamp": [stamp], "indicators": {"quote": [{"close": [4915.68]}]}}
    assert not completed_rows(raw, "^KS11", datetime(2026, 11, 27, 6, tzinfo=timezone.utc))
    assert completed_rows(raw, "^KS11", datetime(2026, 11, 27, 7, tzinfo=timezone.utc))


def test_us_black_friday_bar_is_available_after_early_close():
    stamp = int(datetime(2026, 11, 27, 14, 30, tzinfo=timezone.utc).timestamp())
    raw = {"timestamp": [stamp], "indicators": {"quote": [{"close": [7000.0]}]}}
    assert us_close(datetime(2026, 11, 27).date()).hour == 13
    assert not completed_rows(raw, "^GSPC", datetime(2026, 11, 27, 17, tzinfo=timezone.utc))
    assert completed_rows(raw, "^GSPC", datetime(2026, 11, 27, 19, tzinfo=timezone.utc))


@pytest.mark.parametrize("retry_succeeds", [True, False])
def test_market_retries_connection_error_once(tmp_path, monkeypatch, retry_succeeds):
    requests = []
    stamp = int(datetime(2026, 12, 1, 14, 30, tzinfo=timezone.utc).timestamp())
    raw = {"chart": {"result": [{"timestamp": [stamp], "indicators": {"quote": [{"close": [7400.0]}]}}]}}

    def respond(request):
        symbol = request.url.path.rsplit("/", 1)[-1]
        requests.append(symbol)
        if symbol == "^GSPC" and (requests.count(symbol) == 1 or not retry_succeeds):
            raise httpx.ConnectError("connection unavailable", request=request)
        return httpx.Response(200, json=raw)

    client = httpx.Client(transport=httpx.MockTransport(respond))
    monkeypatch.setattr(market_snapshot.httpx, "Client", lambda **kwargs: client)
    monkeypatch.setattr(market_snapshot, "collect_rates", lambda *args: [])
    cutoff = datetime(2026, 12, 1, 22, tzinfo=timezone.utc)

    market = market_snapshot.collect_market("us", cutoff, tmp_path)

    assert requests[:3] == ["^GSPC", "^GSPC", "^IXIC"]
    assert requests.count("^GSPC") == 2
    assert market["series"][0]["status"] == ("ok" if retry_succeeds else "missing")
    assert market["series"][1]["status"] == "ok"


def test_fx_current_utc_daily_bar_is_excluded_at_korean_close():
    stamp = int(datetime(2026, 11, 27, tzinfo=timezone.utc).timestamp())
    raw = {"timestamp": [stamp], "indicators": {"quote": [{"close": [1400.0]}]}}
    assert not completed_rows(raw, "KRW=X", datetime(2026, 11, 27, 7, tzinfo=timezone.utc))


def test_wti_excludes_later_quote_on_same_us_calendar_day():
    cutoff = datetime.fromisoformat("2026-12-02T07:00:00+09:00")
    stamps = [int(datetime.fromisoformat(value).timestamp()) for value in (
        "2026-12-01T00:00:00-05:00", "2026-12-01T21:30:00-05:00",
    )]
    raw = {"timestamp": stamps, "indicators": {"quote": [{"close": [86.41, 86.64]}]}}
    assert [row["close"] for row in completed_rows(raw, "CL=F", cutoff)] == [86.41]


def test_brief_drops_unknown_sources_invented_quotes_and_new_numbers():
    source = {"id": "known", "input_text": "Sales rose 7% because demand grew."}
    draft = BriefDraft.model_validate({"items": [
        {"source_id": "unknown", "summary_ko": "매출이 증가했습니다.", "evidence_text": "Sales rose 7%"},
        {"source_id": "known", "summary_ko": "매출이 증가했습니다.", "evidence_text": "Rates caused growth."},
        {"source_id": "known", "summary_ko": "매출이 17% 증가했습니다.", "evidence_text": "Sales rose 7%"},
        {"source_id": "known", "summary_ko": "매출이 7% 증가했습니다.", "evidence_text": "Sales rose 7%"},
    ]})
    accepted, rejected = validate_draft(draft, [source])
    assert len(accepted) == 1
    assert [x["reason"] for x in rejected] == ["unknown_or_duplicate_source",
                                            "evidence_not_in_actual_input", "new_numeric_expression"]


def test_summary_cannot_flip_a_numeric_sign():
    source = {"id": "known", "input_text": "Return was -5%."}
    draft = BriefDraft.model_validate({"items": [
        {"source_id": "known", "summary_ko": "수익률은 +5%였습니다.", "evidence_text": "Return was -5%."},
    ]})
    accepted, rejected = validate_draft(draft, [source])
    assert not accepted
    assert rejected[0]["reason"] == "new_numeric_expression"


def test_best_in_more_than_a_year_cannot_become_unqualified_best():
    source = {"id": "known", "input_text": "Wall Street's best week in more than a year."}
    draft = BriefDraft.model_validate({"items": [
        {"source_id": "known", "summary_ko": "월가가 최고 성과를 냈습니다.",
         "evidence_text": source["input_text"]},
    ]})
    accepted, rejected = validate_draft(draft, [source])
    assert not accepted
    assert rejected[0]["reason"] == "comparison_period_omitted"


def test_monday_window_retains_weekend_news_and_still_excludes_after_cutoff():
    from research_automation.collectors.articles import article_time_status
    from research_automation.collectors.news import news_window_start

    cutoff = datetime.fromisoformat("2026-11-30T07:00:00+09:00")
    start = news_window_start("us", cutoff)
    assert start.isoformat() == "2026-11-27T07:00:00+09:00"
    assert news_window_start("kr", cutoff).date().isoformat() == "2026-11-29"
    release = {"article_published_at": "2026-11-28T08:00:00+09:00"}
    assert article_time_status(release, cutoff, start) == "body_available"
    release["article_modified_at"] = "2026-11-30T07:01:00+09:00"
    assert article_time_status(release, cutoff, start) == "excluded_after_cutoff"


def test_lead_selection_deduplicates_event_and_keeps_relevant_headlines():
    titles = [
        ("10조 원대 증안펀드 가동 채비", "article_excerpt"),
        ("증안펀드 약정사 회동 예정", "article_excerpt"),
        ("삼성전자 첫 휴머노이드 CES 공개", "headline_only"),
        ("시총 미달해도 관리종목 지정 제외 검토…상장폐지 요건 완화", "headline_only"),
        ("국민성장펀드 4.3조원 지원 승인", "headline_only"),
    ]
    articles = [{"title": title, "text": title + "\n기사 본문." if level == "article_excerpt" else title,
                 "content_level": level, "published_at": "2026-11-29T05:00:00+00:00"}
                for title, level in titles]
    selection = select_news({"articles": articles}, "kr", limit=4)
    assert len(selection) == 4
    assert sum("증안펀드" in item["title"] for item in selection) == 1
    assert all(any(subject in item["title"] for item in selection)
               for subject in ("휴머노이드", "상장폐지", "국민성장펀드"))
