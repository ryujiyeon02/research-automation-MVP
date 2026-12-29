from datetime import date, datetime, timedelta, timezone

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


@pytest.mark.parametrize("body_candidates", [True, False])
def test_us_brief_keeps_current_close_and_prior_company_news(body_candidates):
    entries = [
        ("prior_close", "뉴욕증시, AI 자금 불안에 긴축 우려까지…3% 안팎 급락(종합)", "2026-12-10T22:24:20+00:00"),
        ("current_close", "뉴욕증시, 유가급락 속 기술주 반발매수 유입…나스닥 1.1%↑(종합)", "2026-12-11T21:56:49+00:00"),
        ("company", "엔비디아, 분기보고서 제출 지연…SEC에 신고", "2026-12-10T23:10:00+00:00"),
    ]
    news = {"articles": [
        {"id": key, "title": title, "text": title, "published_at": published_at,
         "url": f"https://example.com/{key}", "publisher": "Example", "content_level": "headline_only"}
        for key, title, published_at in entries
    ]}
    audit = []
    selected = select_news(news, "us", lead_only=True, session_date=date(2026, 12, 11),
                           body_candidates=body_candidates, audit=audit)
    assert {article["id"] for article in selected} == {"current_close", "company"}
    assert next(entry["reason"] for entry in audit if entry["id"] == "prior_close") == "prior_session_market_wrap"


@pytest.mark.parametrize("body_candidates", [True, False])
def test_korean_weekend_shortlist_retains_us_close_and_excludes_university_petition(body_candidates):
    entries = [
        ("close", "뉴욕증시, 기술주 반발 매수 속 혼조…나스닥 1.1%↑", "2026-12-11T21:45:00+00:00"),
        ("open", "뉴욕증시, 국제유가 급락 속 기술주 강세 출발", "2026-12-11T15:00:00+00:00"),
        ("petition", "전북대, 사업 추가 선정 촉구 서명운동 나선다", "2026-12-12T06:22:59+00:00"),
    ]
    news = {"articles": [
        {"id": key, "title": title, "text": title, "published_at": published_at,
         "url": f"https://example.com/{key}", "publisher": "Example",
         "source_kind": "publisher", "content_level": "headline_only"}
        for key, title, published_at in entries
    ]}
    audit = []
    selected = select_news(news, "kr", lead_only=True, session_date=date(2026, 12, 12),
                           body_candidates=body_candidates, audit=audit)
    assert [article["id"] for article in selected] == ["close"]
    assert next(entry["reason"] for entry in audit if entry["id"] == "petition") == "university_petition"


def test_us_funding_vote_gets_body_slot_over_passport_breach():
    rows = [
        ("budget", "美 정부 셧다운 위기 모면…임시 예산안 막판 통과(종합)"),
        ("passport", "Border cybersecurity flaws exposed passport data of Sam Altman"),
        ("preview", "US government shutdown looms as Congress debates funding bill"),
    ]
    articles = [
        {"id": key, "title": title, "text": title, "url": f"https://example.com/{key}",
         "content_level": "headline_only", "published_at": "2026-12-12T12:00:00+00:00",
         "publisher": "Example"} for key, title in rows
    ]
    audit = []
    picked = select_news({"articles": articles}, "us", 1, body_candidates=True, lead_only=True, audit=audit)
    assert [article["id"] for article in picked] == ["budget"]
    assert next(row["reason"] for row in audit if row["id"] == "passport") == "passport_breach_without_market_development"


def test_korean_early_budget_execution_renders_as_macro():
    from research_automation.briefing import render_issue_opening

    title = "임광현 “내년 예산 상반기 중 조기 집행…내수 활성화 마중물”"
    selected = [{"id": "budget", "title": title, "publisher": "Example", "url": "https://example.com/budget"}]
    summary = {
        "accepted": [{"source_id": "budget", "summary_ko": "가능한 한 상반기 중 집행할 계획이라고 밝혔습니다."}],
        "editorial": {"main": [{"topic": None, "sources": [{"source_id": "budget", "stage": None}]}], "brief": []},
    }
    output = "\n".join(render_issue_opening("kr", "2026-12-13", {"series": []}, {}, selected, summary))
    assert f"### 매크로 이슈\n\n#### 1. {title}" in output


def test_korean_large_move_keeps_post_close_context_and_filters_promotions():
    titles = {
        "close": "코스피, 1.3% 반등하며 5130선 마감…코스닥은 3%대↑",
        "early": "[오후시황] 코스피 1%대 상승…코스닥 3%대 급등",
        "ad": "[MK시그널] 한라캐스트, 로봇 부품 수주 확대에 주가 상승세",
        "hire": "화우, '국제 원전 전문가' 남기돈 선임외국변호사 영입",
    }
    articles = [{"id": key, "title": title, "text": title, "url": f"https://example.com/{key}",
                 "publisher": "Example", "content_level": "headline_only",
                 "published_at": f"2026-12-14T{('06:10' if key == 'early' else '06:45')}:00+00:00"}
                for key, title in titles.items()]
    market = {"series": [{"symbol": "^KQ11", "status": "ok", "date": "2026-12-14", "change_pct": 3.71}]}
    audit = []
    selected = select_news({"articles": articles}, "kr", lead_only=True, body_candidates=True,
                           audit=audit, session_date=date(2026, 12, 14), market=market)
    assert [row["id"] for row in selected] == ["close"]
    assert {row["id"]: row["reason"] for row in audit} == {
        "close": "lead_candidate", "early": "market_snapshot", "ad": "stock_signal_promotion",
        "hire": "law_firm_personnel_notice",
    }


def test_earnings_evidence_accepts_named_midpoint_topping_singular_estimate():
    from research_automation.briefing import editorial_sentences, has_earnings_comparison

    headline = "Cloud company posts quarterly results"
    comparison = "The company sees next-quarter sales of $12 billion, topping the $11 billion analyst estimate."
    other = "Revenue increased 38% from a year earlier."
    article = {"title": headline, "article_body": other + " " + comparison}
    assert has_earnings_comparison(comparison)
    assert not has_earnings_comparison(other)
    assert comparison in editorial_sentences(article, earnings=True).values()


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


def test_local_publisher_feed_clocks_and_archive_match_original_link():
    from research_automation.collectors.news import YONHAP_ARCHIVE

    now = datetime.fromisoformat("2026-12-02T16:00:00+09:00")
    item = """<rss><item><title>코스피 마감</title>
      <link>https://example.com/news</link><pubDate>{}</pubDate></item></rss>"""
    for feed, stamp in (
        ("https://www.mk.co.kr/rss/50200011/", "Tue, 01 Dec 2026 15:37:00 +09:00"),
        ("https://www.thelec.kr/rss/allArticle.xml", "2026-12-01 15:37:00"),
    ):
        row, = parse_feed(item.format(stamp).encode(), feed, now)
        assert row["published_at"] == "2026-12-01T06:37:00+00:00"

    archive = """<div class="news-con"><a href="https://www.yna.co.kr/view/AKR20261201144000008?section=economy"
      class="tit-news">코스피 마감</a><span class="txt-time">12-01 15:37</span></div>"""
    row, = parse_feed(archive.encode(), YONHAP_ARCHIVE + "8", now)
    assert row["url"] == "https://www.yna.co.kr/view/AKR20261201144000008"
    assert row["published_at"] == "2026-12-01T06:37:00+00:00"


def test_lead_policy_prioritizes_official_release_and_drops_routine_dividend():
    def candidate(title, index, **fields):
        return {"id": str(index), "title": title, "text": title, "url": f"https://example.com/{index}",
                "published_at": "2026-12-01T03:00:00+00:00", "publisher": "Source",
                "content_level": "rss_excerpt", **fields}

    dividend = candidate("한글과컴퓨터, 주당 600원 결산 현금배당 공시", 1)
    original = candidate("2026년 11월 수출입 동향", 2, source_kind="official")
    article = candidate("11월 수출 1천216억달러 사상 최대", 3, source_kind="publisher")
    audit = []
    picked = select_news({"articles": [dividend, original, article]}, "kr", require_evidence=True, audit=audit)
    assert [row["id"] for row in picked] == ["2"]
    assert picked[0]["related_sources"] == [{"publisher": "Source", "url": article["url"]}]
    assert {row["id"]: row["reason"] for row in audit} == {
        "1": "routine_dividend_without_comparison", "2": "lead_candidate", "3": "same_event",
    }
    larger = {**dividend, "text": "결산배당금은 전년 대비 50% 증가했습니다."}
    unchanged = {**dividend, "text": "결산배당금은 전년 대비 1.5% 증가했습니다."}
    assert select_news({"articles": [larger]}, "kr", require_evidence=True)
    assert not select_news({"articles": [unchanged]}, "kr", require_evidence=True)


def test_trade_release_uses_embargo_clock_and_original_summary():
    import io
    import zipfile

    from research_automation.collectors.release_news import trade_release

    raw = io.BytesIO()
    with zipfile.ZipFile(raw, "w") as archive:
        archive.writestr("Contents/section0.xml", """<section>
           <p><run><t>보도시점</t></run></p>
           <p><run><t>2026. 12. 1.(화) 11:00</t></run></p>
           <p><run><t>【총괄】 11월 수출은 전년 동월 대비 늘었습니다.</t></run></p>
        </section>""")
    stamp, evidence = trade_release(raw.getvalue())
    assert stamp.isoformat() == "2026-12-01T11:00:00+09:00"
    assert evidence == "【총괄】 11월 수출은 전년 동월 대비 늘었습니다."


def test_issue_opening_keeps_market_snapshot_out_of_lead_slots():
    from research_automation.briefing import render_issue_opening

    topics = ["코스피, 상승 마감", "11월 소비자물가 상승률 2.7%",
              "금융위, 100조 시장안정프로그램 연장",
              "오텍, 구미 데이터센터 냉동기 공급 본계약"]
    articles = [{"id": str(i), "title": title, "text": title, "publisher": "원문",
                 "content_level": "article_excerpt", "url": f"https://example.com/{i}",
                 "published_at": "2026-12-02T06:30:00+00:00"} for i, title in enumerate(topics)]
    decisions = []
    selected = select_news({"articles": articles}, "kr", lead_only=True, audit=decisions)
    assert {a["id"] for a in selected} == {"2", "3"}
    assert sum(x["reason"] == "market_snapshot" for x in decisions) == 2
    market = {"series": [{"name": "코스피", "symbol": "^KS11", "status": "ok", "date": "2026-12-02",
                         "close": 5348.86, "change_pct": 1.22}]}
    summary = {"accepted": [{"source_id": "2", "summary_ko": "프로그램을 연장했습니다. 올해는 회사채를 매입했습니다."}]}
    text = "\n".join(render_issue_opening("kr", "2026-12-02", market, {}, selected, summary))
    assert text.index("5,348.86") < text.index("## 주요 이슈")
    assert "### 1. 금융위, " in text
    assert "원문으로 확인할 이슈" in text and "### 2." not in text


def test_unclassified_articles_can_fill_vacant_editorial_slots_without_duplicates():
    titles = ["건설사, 서울 정비사업 수주", "정년 연장 법안 추진", "방산 업체, 신규 공급 계약 체결",
              "증안펀드 약정사 회동 예정", "증안펀드 후속 기사"]
    articles = [{"id": str(index), "title": title, "text": title, "publisher": str(index),
                 "article_body": f"{title}. 원문에서 확인된 사업의 규모와 일정입니다.",
                 "content_level": "article_excerpt", "url": f"https://example.com/{index}",
                 "published_at": "2026-12-03T06:30:00+00:00"} for index, title in enumerate(titles)]
    audit = []
    shortlist = select_news({"articles": articles}, "kr", limit=5, require_evidence=True, lead_only=True, audit=audit)
    assert {item["id"] for item in shortlist} >= {"0", "1", "2"}
    assert sum("증안펀드" in item["title"] for item in shortlist) == 1
    assert sum(row["reason"] == "filled_unused_editorial_slot" for row in audit) == 1


def test_korean_news_keeps_confirmed_sidecar_and_diversifies_contracts():
    titles = ["코스피 5% 급락 마감", "코스닥 매도 사이드카 발동 가능성에 4% 급락",
              "코스닥 이어 코스피도 급락장에 매도 사이드카 발동",
              "방산주, 연말 수주확대 기대감", "가사, 신규 선박 1조원 수주",
              "나사, 신규 터빈 3000억원 수주", "다사, 신규 장비 공급 계약 체결",
              "보로노이, ‘VRN11’ 국내 1b/2상 승인", "보로노이 VRN11 국내 임상 1b/2상 승인",
              "금융위, 국민성장펀드 결성"]
    articles = [{"id": str(i), "title": title, "text": title, "publisher": str(i),
                 "content_level": "article_excerpt", "url": f"https://example.com/{i}",
                 "published_at": "2026-12-04T06:30:00+00:00"} for i, title in enumerate(titles)]
    decisions = []
    selected = select_news({"articles": articles}, "kr", 8, require_evidence=True, lead_only=True, audit=decisions)
    assert [a["id"] for a in selected] == ["2", "9", "7", "4", "5"]
    reasons = {row["id"]: row["reason"] for row in decisions}
    assert reasons["0"] == reasons["1"] == "market_snapshot"
    assert reasons["3"] == "contract_speculation"
    assert reasons["6"] == "contract_candidate_limit"
    assert reasons["8"] == "same_event"


def test_us_leads_exclude_domestic_korean_orders_and_keep_us_links():
    articles = [{"id": str(i), "title": title, "text": title, "publisher": "원문", "source_kind": "publisher",
                 "content_level": "article_excerpt", "article_body": body, "url": f"https://example.com/{i}",
                 "published_at": "2026-12-04T06:30:00+00:00"}
                for i, (title, body) in enumerate([
                    ("한화시스템, SAR 위성 개발 본계약", "국방과학연구소와 본계약을 체결했다."),
                    ("한화시스템, SAR 위성 미국 공급 본계약", "한국 공공기관과 미국 공급을 위한 본계약을 체결했다."),
                ])]
    decisions = []
    selected = select_news({"articles": articles}, "us", lead_only=True, require_evidence=True, audit=decisions)
    assert [a["id"] for a in selected] == ["1"]
    assert decisions[0]["reason"] == "korean_domestic_contract"


def test_us_body_shortlist_keeps_payrolls_ai_revenue_and_filing_before_contracts():
    titles = ["U.S. supplier signs a new supply contract", "美 11월 고용, 예상 밖 6천명 감소",
              "WSJ 오픈AI 성장 정체…4분기 매출 내부 목표 20% 미달",
              "엔비디아, 분기보고서 제출 연기", "코스피, 7거래일째 상승", "What to expect from the November jobs report"]
    articles = [{"id": str(i), "title": title, "text": title, "publisher": "원문", "source_kind": "publisher",
                 "content_level": "headline_only", "url": f"https://example.com/{i}",
                 "published_at": "2026-12-04T14:30:00+00:00"} for i, title in enumerate(titles)]
    audit = []
    selected = select_news({"articles": articles}, "us", limit=3, diversify=False, body_candidates=True,
                           lead_only=True, audit=audit)
    assert {a["id"] for a in selected} == {"1", "2", "3"}
    contract = next(row for row in audit if row["id"] == "0")
    assert contract["score"] < 18


def test_korean_policy_rewrites_share_events_and_weekend_is_labelled():
    from research_automation.briefing import render_issue_opening
    from research_automation.issues import news_event

    railway = [{"title": "수도권 지하철 2·6·8호선 연장", "article_body": "국토교통부는 제5차 국가철도망 구축계획안을 공개했다."},
               {"title": "GTX 6개 노선 구축과 지하철 연장", "article_body": "제5차 철도망 구축계획 공청회가 열렸다."}]
    retirement = [{"title": "청년 반발에 與 정년연장 공식입장 아냐"}, {"title": "정년연장 추진 속 청년 달래기 나선 민주당"}]
    assert [news_event(a, "kr") for a in railway] == ["kr_rail_network_plan:5"] * 2
    assert [news_event(a, "kr") for a in retirement] == ["kr_retirement_age_ruling_party"] * 2
    lines = render_issue_opening("kr", "2026-12-05", {"series": []}, {}, [], {"accepted": []})
    assert "주말 휴장" in "\n".join(lines)


def test_korea_shortlist_prioritizes_market_developments_over_routine_policy_discussion():
    topics = ["수도권 지하철 연장안 공청회 개최", "청년 반발에 與 정년연장 공식 입장 아냐",
              "OECD, 한국 성장률 전망 올해 3.8%로 상향", "美 11월 고용, 예상 밖 6천명 감소",
              "뉴욕증시, 엔비디아·오픈AI 겹악재에 하락…나스닥 2.4%↓",
              "한-메르코수르 무역협정 협상 5년만에 재개 결정"]
    articles = [{"id": str(i), "title": title, "text": title, "source_kind": "publisher", "publisher": "원문",
                 "content_level": "headline_only", "url": f"https://example.com/{i}",
                 "published_at": "2026-12-05T06:30:00+00:00"} for i, title in enumerate(topics)]
    selected = select_news({"articles": articles}, "kr", 4, body_candidates=True, lead_only=True)
    assert {a["id"] for a in selected} == {"2", "3", "4", "5"}


def test_korean_editorial_scope_checks_new_developments_before_fetch():
    from research_automation.brief_context import render_context
    from research_automation.collectors.news import KR_ECONOMY_FEEDS

    headlines = [
        "오세훈, 선전서 로봇 기술 살펴…서울 적용점 모색",
        "미군, 군기지 난사 범인 총살형 집행",
        "[연합뉴스 이 시각 헤드라인] - 15:00",
        "하나은행 ‘외국환 골든벨’ 개최",
        "당국, 증안펀드 출자사 규제 완화 검토",
        "거래소, 의무공개매수 제도 보완 논의",
        "삼성전자 로봇 공장 현장 견학…신규 투자 승인",
    ]
    articles = [{"id": str(i), "title": title, "text": title + "\n언론사 기사 요약입니다.",
                 "source_kind": "publisher", "publisher": "원문", "content_level": "rss_excerpt",
                 "feed_url": KR_ECONOMY_FEEDS[0], "url": f"https://example.com/{i}",
                 "published_at": "2026-12-06T06:30:00+00:00"} for i, title in enumerate(headlines)]
    audit = []
    select_news({"articles": articles}, "kr", limit=12, diversify=False, body_candidates=True,
                lead_only=True, discovery_slots=4, audit=audit)
    by_id = {row["id"]: row for row in audit}
    assert [by_id[str(i)]["reason"] for i in range(4)] == [
        "visit_or_routine_event", "crime_without_market_link", "headline_digest", "visit_or_routine_event",
    ]
    assert all(by_id[str(i)]["decision"] == "selected" for i in (4, 5, 6))
    context = {"issues": {"topics": {"로봇": [articles[0]]}}}
    assert headlines[0] not in "\n".join(render_context(context, show_discovery=False))


def test_korean_editor_keeps_hearing_and_weekly_prices_as_background(tmp_path):
    from types import SimpleNamespace

    from research_automation.briefing import rank_news
    from research_automation.db import connect, init_db, save_news_editorial_decisions

    articles = [{"id": "rail", "title": "수도권 지하철 연장",
                 "article_body": "국토교통부는 공청회에서 제5차 국가철도망 구축계획을 공개했습니다."},
                {"id": "growth", "title": "OECD 한국 성장률 전망 상향",
                 "article_body": "OECD는 한국 성장률 전망을 3.8%로 높였습니다."},
                {"id": "recap", "title": "보안주, 일주일 새 134% 폭등",
                 "article_body": "네트워크 보안 업체 주가가 지난 일주일 동안 크게 올랐습니다."},
                {"id": "opinion", "title": "증시 상승 가능성",
                 "article_body": "전문가는 다음주 주가가 오를 수 있다고 말했습니다."}]

    class Client:
        last_audit_path = tmp_path / "audit.json"

        def use_base_model(self): return []
        def restore_adapters(self, adapters): pass

        def generate_json(self, prompt, payload, schema, operation, *args, **kwargs):
            if operation == "news_editorial_decision_retry":
                import json

                assert [row["id"] for row in json.loads(payload)] == [4]
                return SimpleNamespace(parsed=schema.model_validate({"items": [
                    {"id": 4, "decision": "exclude", "evidence": "A", "reason": "전망만 제시함"}
                ]}))
            return SimpleNamespace(parsed=schema.model_validate({"items": [
                {"id": i, "decision": "main", "evidence": "A", "reason": "새로 공개된 소식"} for i in (1, 3, 2)
            ]}))

    selection = rank_news(Client(), articles, 1, tmp_path, region="kr")
    assert [row["sources"][0]["source_id"] for row in selection["main"]] == ["growth"]
    assert [row["sources"][0]["source_id"] for row in selection["brief"]] == ["rail", "recap"]
    path = tmp_path / "research.db"
    init_db(path)
    for _ in range(2):
        save_news_editorial_decisions(path, "run-1", "kr", "2026-12-05T16:00:00+09:00", selection)
    with connect(path) as connection:
        rows = connection.execute("""
            SELECT source_id, model_decision, model_reason, final_decision, final_reason
            FROM news_editorial_decisions ORDER BY source_id
        """).fetchall()
    assert [tuple(row) for row in rows] == [
        ("growth", "main", "새로 공개된 소식", "main", "as_ranked"),
        ("opinion", "exclude", "전망만 제시함", "exclude", "model_excluded"),
        ("rail", "main", "새로 공개된 소식", "brief", "policy_background_only"),
        ("recap", "main", "새로 공개된 소식", "brief", "weekly_price_recap_without_new_development"),
    ]


def test_korean_news_can_reach_editor_without_matching_a_topic():
    from research_automation.collectors.news import KR_ECONOMY_FEEDS

    feed = KR_ECONOMY_FEEDS[0]
    base = {"published_at": "2026-12-05T06:30:00+00:00", "source_kind": "publisher",
            "publisher": "Economy desk", "content_level": "headline_only", "feed_url": feed}
    titles = {
        "untagged": "세계식량가격지수 두 달 연속 하락",
        "known": "OECD, 한국 성장률 전망 올해 3.8%로 상향",
        "rail": "GTX 6개 노선 구축·지하철 연장",
        "general_feed": "파나마운하 하루 통항 한도 급감",
    }
    articles = [{**base, "id": key, "title": title, "text": title, "url": f"https://example.com/{key}"}
                for key, title in titles.items()]
    articles[-1] = {**articles[-1], "feed_url": "https://example.com/general"}
    news = {"articles": articles}
    audit = []
    selected = select_news(news, "kr", 2, False, body_candidates=True, lead_only=True,
                           discovery_slots=1, audit=audit)
    assert [row["id"] for row in selected] == ["untagged", "known"]
    assert next(row for row in audit if row["id"] == "untagged")["reason"] == "source_discovery"
    assert next(row for row in audit if row["id"] == "rail")["score"] == 0

    with_bodies = [{**row, "content_level": "article_excerpt", "article_body": body}
                   for row, body in zip(selected, (
                       "유엔 식량농업기구의 세계식량가격지수는 한 달 전보다 2.1% 낮아졌습니다.",
                       "OECD는 한국 성장률 전망을 3.8%로 올렸습니다.",
                   ))]
    qualified = select_news({"articles": with_bodies}, "kr", 2, require_evidence=True, lead_only=True,
                            discovery_slots=1)
    assert [row["id"] for row in qualified] == ["known", "untagged"]
    with_bodies[0]["body_status"] = "excluded_after_cutoff"
    assert [row["id"] for row in select_news({"articles": with_bodies}, "kr", 2, require_evidence=True,
                                            lead_only=True, discovery_slots=1)] == ["known"]


def test_issuer_notice_and_media_forecast_keep_distinct_stages():
    from research_automation.briefing import editorial_ref

    forecast = {"id": "report", "title": "엔비디아, 분기보고서 제출 마감시한 넘길듯"}
    sentences = {"A": "현지 언론은 엔비디아가 보고서 제출을 연기할 가능성이 있다고 보도했다."}
    assert editorial_ref(forecast, sentences, "A")["stage"] == "reported_forecast"
    filing = {"id": "filing", "source_kind": "filing", "title": "NVIDIA 보고서 제출 지연 공시 (NT 10-Q)"}
    assert editorial_ref(filing, {"A": "NVIDIA intends to file within the extension period."}, "A")["stage"] is None


def test_us_employment_release_uses_official_timestamp_and_archived_link(tmp_path):
    from research_automation.collectors.release_news import collect_us_employment

    html = """<pre>Transmission of material is embargoed until        USDL-26-1747
8:30 a.m. (ET) Friday, December 4, 2026

Total nonfarm payroll employment was essentially unchanged in November (-6,000), and the
unemployment rate changed little at 4.0 percent.

The change in total nonfarm payroll employment for September was revised down.
</pre>"""
    transport = httpx.MockTransport(lambda request: httpx.Response(200, text=html))
    cutoff = datetime.fromisoformat("2026-12-05T07:00:00+09:00")
    result = collect_us_employment(cutoff - timedelta(days=1), cutoff, tmp_path, transport=transport)
    article, = result["articles"]
    assert article["source_kind"] == "official" and article["url"].endswith("empsit_12042026.htm")
    assert article["published_at"] == "2026-12-04T13:30:00+00:00"
    assert "(-6,000)" in article["article_body"]
    early = datetime.fromisoformat("2026-12-04T13:29:00+00:00")
    assert collect_us_employment(early - timedelta(days=1), early, tmp_path, transport=transport)["status"] == "outside_window"


def test_sec_late_filing_can_enter_us_editorial_pool_with_body(tmp_path, monkeypatch):
    from research_automation.collectors import release_news

    monkeypatch.setattr(release_news, "SEC_ISSUERS", {"1045810": "NVIDIA"})
    table = {"form": ["NT 10-Q"], "accessionNumber": ["0001045810-26-000095"],
             "primaryDocument": ["notice.htm"], "filingDate": ["2026-12-04"],
             "reportDate": ["2026-12-04"], "acceptanceDateTime": ["2026-12-04T21:45:13Z"]}

    def response(request):
        if request.url.path.startswith("/submissions/"):
            return httpx.Response(200, json={"cik": 1045810, "name": "NVIDIA", "filings": {"recent": table}})
        return httpx.Response(200, text="<p>NVIDIA identified material weaknesses in its internal control over financial reporting.</p>")

    cutoff = datetime.fromisoformat("2026-12-05T07:00:00+09:00")
    data = release_news.collect_sec(cutoff - timedelta(days=1), cutoff, tmp_path, "Research reader data@example.org",
                                    transport=httpx.MockTransport(response))
    notice, = data["articles"]
    selected, = select_news(data, "us", lead_only=True, require_evidence=True)
    assert selected["id"] == notice["id"]
    assert notice["event_key"] == "filing_delay:nvidia" and "material weaknesses" in notice["article_body"]


def test_stake_filing_without_control_evidence_stays_in_short_news(tmp_path):
    from types import SimpleNamespace
    from research_automation.briefing import rank_news

    class Client:
        last_audit_path = tmp_path / "model.json"

        def use_base_model(self): return []
        def restore_adapters(self, state): assert state == []

        def generate_json(self, prompt, payload, schema, *args, **kwargs):
            return SimpleNamespace(parsed=schema.model_validate({"items": [{
                "id": 1, "decision": "main", "evidence": "A", "reason": "업종 전반으로 파급 가능성"
            }]}))

    filing = {"id": "stake", "title": "기업 타법인주식및출자증권취득결정", "source_kind": "filing",
              "article_body": "회사는 전환사채 전환청구로 다른 상장사 지분 6.91%를 취득했습니다."}
    selected = rank_news(Client(), [filing], 4, tmp_path, region="kr")
    assert selected["main"] == [] and selected["brief"][0]["sources"][0]["source_id"] == "stake"


def test_issue_editor_holds_invented_causality_and_preserves_qualified_facts(tmp_path):
    from types import SimpleNamespace

    from research_automation.briefing import summarize_issues

    selected = [{"id": "fund", "title": "금융위, 정책성 펀드 결성",
                 "article_body": "금융위는 정책성 펀드를 약 7조원 규모로 결성했습니다. "
                                 "펀드는 중소·중견기업에 투자할 예정입니다. "
                                 "정책성 펀드는 총 17개입니다."},
                {"id": "stock", "title": "데이터센터 부품 공급",
                 "article_body": "기업이 데이터센터 부품을 공급하기로 했습니다. "
                                 "이 기업의 주가는 전날보다 5% 상승했습니다."}]

    class Client:
        last_audit_path = tmp_path / "audit.json"

        def use_base_model(self):
            return []

        def restore_adapters(self, adapters):
            assert adapters == []

        def generate_json(self, prompt, payload, schema, operation, version, **kwargs):
            if operation == "issue_draft":
                return SimpleNamespace(parsed=schema.model_validate({"items": [
                    {"source_id": "fund", "facts": [
                        {"evidence_id": 1, "text_ko": "정책성 펀드 약 7조원이 결성됐습니다."},
                        {"evidence_id": 2, "text_ko": "중소·중견기업에 투자할 예정입니다."},
                        {"evidence_id": 3, "text_ko": "총 99개의 정책성 펀드가 있습니다."},
                    ]},
                    {"source_id": "stock", "facts": [
                        {"evidence_id": 1, "text_ko": "기업은 데이터센터 부품을 공급하기로 했습니다."},
                        {"evidence_id": 2, "text_ko": "공급 계약 때문에 주가가 5% 올랐습니다."},
                    ]},
                ]}))
            assert "99개" not in payload and "때문에" not in payload
            return SimpleNamespace(parsed=schema.model_validate({"items": [
                {"source_id": source, "verdict": "supported"}
                for source in ("fund:1", "fund:2", "stock:1")
            ]}))

    draft = summarize_issues(Client(), selected, tmp_path)
    accepted, stock = draft["accepted"]
    assert accepted["source_id"] == "fund" and len(accepted["facts"]) == 3
    assert all(text in accepted["summary_ko"] for text in ("약 7조원", "예정", "17개"))
    assert len(draft["rejected"]) == 2
    assert stock["source_id"] == "stock"
    assert "때문에" not in stock["summary_ko"]
    quote, = [fact for fact in stock["facts"] if fact.get("mode") == "quote"]
    assert quote["evidence_text"] == "이 기업의 주가는 전날보다 5% 상승했습니다."


@pytest.mark.parametrize("failed_operation", ["issue_draft", "issue_review"])
def test_issue_token_limit_retries_each_article_once(tmp_path, failed_operation):
    import json
    from types import SimpleNamespace

    from research_automation.briefing import summarize_issues
    from research_automation.llm.llama_cpp import LlamaCppOutputLimitError

    class Client:
        last_audit_path = tmp_path / "audit.json"
        drafts = []

        def use_base_model(self):
            return []

        def restore_adapters(self, adapters):
            assert adapters == []

        def generate_json(self, prompt, payload, schema, operation, version, **options):
            rows = json.loads(payload)
            if operation == "issue_draft":
                facts = [
                    {"evidence_id": 1, "text_ko": "회사는 공급 계약을 체결했다고 발표했습니다."},
                    {"evidence_id": 2, "text_ko": "회사는 계약 기간도 공개했습니다."},
                ]
                if isinstance(rows, dict):
                    name = rows["lead_evidence"].split()[0].lower()
                    self.drafts.append([name])
                    if name == "first":
                        raise LlamaCppOutputLimitError(operation)
                    assert rows["sentence_limit"] == 3 and options["max_output_tokens"] == 960
                    return SimpleNamespace(parsed=schema.model_validate({"lead_ko": facts[0]["text_ko"], "facts": facts[1:]}))
                ids = [row["source_id"] for row in rows]
                self.drafts.append(ids)
                if failed_operation == operation:
                    raise LlamaCppOutputLimitError(operation)
                return SimpleNamespace(parsed=schema.model_validate({"items": [{
                    "source_id": row["source_id"], "facts": facts,
                } for row in rows]}))
            if len(rows) > 2 and failed_operation == operation:
                raise LlamaCppOutputLimitError(operation)
            return SimpleNamespace(parsed=schema.model_validate({"items": [
                {"source_id": row["id"], "verdict": "supported"} for row in rows
            ]}))

    client = Client()
    articles = [{"id": name, "title": "Supplier announcement",
                 "article_body": f"{name.title()} Supplier announced it had signed a supply contract. It disclosed the contract term."}
                for name in ("first", "second")]
    result = summarize_issues(client, articles, tmp_path)
    assert client.drafts == [["first", "second"], ["first"], ["second"]]
    assert [item["source_id"] for item in result["accepted"]] == ["second"]
    assert result["length_retries"][0]["operation"] == failed_operation
    assert result["status"] == "partial_draft"


@pytest.mark.parametrize("missing_draft", [True, False])
def test_issue_retries_a_story_with_no_summary_and_skips_bylines(tmp_path, missing_draft):
    import json
    from types import SimpleNamespace

    from research_automation.briefing import summarize_issues

    class Client:
        last_audit_path = tmp_path / "audit.json"

        def use_base_model(self): return []
        def restore_adapters(self, adapters): assert adapters == []

        def generate_json(self, prompt, payload, schema, operation, *args, **kwargs):
            rows = json.loads(payload)
            assert "case@hankyung.com" not in payload
            if operation == "issue_review":
                data = {"items": [{"source_id": row["id"], "verdict": "supported"} for row in rows]}
            elif isinstance(rows, dict):
                assert rows["lead_evidence"] == "The board announced its decision."
                data = {"lead_ko": "이사회가 결정을 발표했습니다.", "facts": [
                    {"evidence_id": 2, "text_ko": "이사회는 세부 사항도 공개했습니다."},
                ]}
            elif missing_draft:
                data = {"items": []}
            else:
                data = {"items": [{"source_id": "omitted", "facts": [
                    {"evidence_id": 2, "text_ko": "이사회는 세부 사항도 공개했습니다."},
                ]}]}
            return SimpleNamespace(parsed=schema.model_validate(data))

    article = {"id": "omitted", "title": "Board announcement", "editorial_evidence": "The board announced its decision.",
               "article_body": "The board announced its decision. It disclosed the details. 한경우 한경닷컴 기자 case@hankyung.com"}
    result = summarize_issues(Client(), [article], tmp_path)
    retry_key = "missing_draft_retries" if missing_draft else "unverified_summary_retries"
    assert result[retry_key] == ["omitted"]
    accepted, = result["accepted"]
    assert len(accepted["facts"]) == 2


def test_editorial_selection_groups_two_contracts_and_keeps_a_deal_brief(tmp_path):
    from types import SimpleNamespace

    from research_automation.briefing import rank_news, render_issue_opening

    stories = [
        ("냉각", "오텍, 데이터센터 냉동기 공급 본계약", "오텍은 냉동기 160대를 공급하는 계약을 체결했다."),
        ("배전", "가온전선, 데이터센터 배전케이블 수주", "가온전선은 배전케이블 540억원어치를 공급한다고 밝혔다."),
        ("인수", "유진투자증권, 다올 경영권 인수 결정", "유진투자증권은 다올투자증권 지분 취득을 결정했다."),
        ("규정", "코스닥 시총 상장폐지 기준 조정", "거래소가 예고한 개정안에는 관리종목 지정 예외가 담겼다."),
    ]
    candidates = [{"id": key, "title": title, "article_body": body,
                   "publisher": "원문", "url": f"https://example.com/{i}"}
                  for i, (key, title, body) in enumerate(stories)]

    class Client:
        last_audit_path = tmp_path / "audit.json"

        def use_base_model(self):
            return []

        def restore_adapters(self, adapters):
            assert adapters == []

        def generate_json(self, prompt, payload, schema, operation, version, **kwargs):
            return SimpleNamespace(parsed=schema.model_validate({"items": [
                {"id": 1, "decision": "main", "evidence": "A", "reason": "냉각 장비 공급 계약"},
                {"id": 2, "decision": "main", "evidence": "A", "reason": "배전 장비 공급 계약"},
                {"id": 3, "decision": "main", "evidence": "C", "reason": "근거 오류"},
                {"id": 4, "decision": "brief", "evidence": "A", "reason": "아직 개정안 단계"},
            ]}))

    editorial = rank_news(Client(), candidates, 4, tmp_path)
    assert len(editorial["main"]) == 1
    assert editorial["brief"][1]["sources"][0]["stage"] == "proposal"
    assert editorial["rejected"][0]["reason"] == "invalid_or_reused_evidence"
    summary = {"accepted": [{"source_id": key, "summary_ko": body} for key, _, body in stories[:2]],
               "editorial": editorial}
    text = "\n".join(render_issue_opening("kr", "2026-12-02", {"series": []}, {}, candidates, summary))
    main, brief = text.split("### 짧게 볼 소식")
    assert "### 1. AI 데이터센터 공급 계약" in main
    assert "냉동기 160대" in main and "배전케이블 540억원" in main
    assert "경영권 인수 결정" in brief and "개정·입법안 단계" in brief


def test_korean_editorial_limits_transaction_stories_in_both_sections(tmp_path):
    from types import SimpleNamespace

    from research_automation.briefing import rank_news, render_editorial_issues

    stories = ["한화시스템, 위성 개발 본계약", "조선사, LNG선 3척 수주",
               "센트로이드, 테일러메이드 매각 계약 체결", "오픈AI 충격에…코스피·코스닥 매도 사이드카 발동"]
    candidates = [{"id": str(i), "title": title, "publisher": "원문", "url": f"https://example.com/{i}",
                   "article_body": f"{title} 사실을 회사와 거래소가 확인했다."}
                  for i, title in enumerate(stories, 1)]

    class Client:
        last_audit_path = tmp_path / "audit.json"

        def use_base_model(self): return []

        def restore_adapters(self, adapters): pass

        def generate_json(self, prompt, payload, schema, *args, **kwargs):
            return SimpleNamespace(parsed=schema.model_validate({"items": [
                {"id": i, "decision": "brief" if i == 3 else "main", "evidence": "A",
                 "reason": "본문에 확인된 사건"} for i in (1, 2, 4, 3)
            ]}))

    editorial = rank_news(Client(), candidates, 4, tmp_path, region="kr")
    assert [item["sources"][0]["source_id"] for item in editorial["main"]] == ["1", "4"]
    assert [item["sources"][0]["source_id"] for item in editorial["brief"]] == ["2"]
    assert editorial["rejected"] == [{"id": 2, "reason": "contract_main_limit"}]
    summary = {"editorial": editorial, "accepted": [{"source_id": "4", "summary_ko": "매도 사이드카가 발동됐다."}]}
    rendered = "\n".join(render_editorial_issues(candidates, summary, [], region="kr"))
    assert "국내 증시 장중 시장 안정 조치 발동" in rendered
    assert "오픈AI 충격" not in rendered


def test_official_acquisition_candidate_requires_a_timed_filing_with_source_rows(tmp_path, monkeypatch):
    from research_automation.collectors import release_news

    monkeypatch.setattr(release_news, "collect_motir", lambda *args: {"articles": []})
    cutoff = datetime.fromisoformat("2026-12-02T16:00:00+09:00")
    filing = {"corp_name": "테스트기업", "report_nm": "타법인주식및출자증권취득결정",
              "url": "https://example.com/acquisition", "received_at": "2026-12-02T09:00:00+09:00",
              "watchlist": False, "disclosure_facts": {"facts": [{"evidence_text": "취득금액(원) | 30억원"}]}}
    late = {**filing, "received_at": "2026-12-02T16:01:00+09:00"}
    no_body = {**filing, "disclosure_facts": None}
    result = release_news.official_news("kr", cutoff - timedelta(hours=24), cutoff, tmp_path,
                                        {"dart": {"filings": [filing, late, no_body]}}, "")
    candidate, = result["articles"]
    assert candidate["source_kind"] == "filing" and candidate["article_body"] == "취득금액(원) | 30억원"


def test_korean_finance_policy_and_watchlist_query_reply_reach_editorial_pool(tmp_path):
    import io
    import zipfile
    from types import SimpleNamespace

    from research_automation.briefing import editorial_ref, editorial_sentences, rank_news
    from research_automation.collectors.dart import enrich_original
    from research_automation.collectors.release_news import dart_news
    from research_automation.disclosure_facts import filing_priority

    cutoff = datetime.fromisoformat("2026-12-07T16:00:00+09:00")
    title = "금융위, 신산업·정책펀드 투융자 면책 확대…대상 442조원"
    policy = {"id": "policy", "title": title, "text": title, "source_kind": "publisher",
              "publisher": "연합뉴스", "url": "https://example.com/policy",
              "content_level": "headline_only", "published_at": "2026-12-07T03:00:00+00:00"}
    shortlist = select_news({"articles": [policy]}, "kr", lead_only=True, body_candidates=True)
    assert [row["id"] for row in shortlist] == ["policy"]

    filing = {"corp_name": "삼성전자", "rcept_no": "20261207800533", "watchlist": True,
              "report_nm": "조회공시요구(풍문또는보도)에대한답변(미확정)",
              "url": "https://example.com/reply", "received_at": "2026-12-07T15:42:00+09:00"}
    ordinary = {**filing, "report_nm": "단일판매ㆍ공급계약체결"}
    assert filing_priority(filing) > filing_priority(ordinary)
    source = io.BytesIO()
    with zipfile.ZipFile(source, "w") as archive:
        archive.writestr("reply.xml", """<table>
            <tr><td>1. 제목</td><td>데이터센터 냉각업체 인수 보도에 대한 조회공시 답변</td></tr>
            <tr><td>2. 내용</td><td>아직 확정된 사항은 없습니다. 한 달 이내 다시 공시하겠습니다.</td></tr>
            <tr><td>3. 재공시예정일</td><td>2027-01-06</td></tr>
        </table>""")
    (tmp_path / "20261207800533.zip").write_bytes(source.getvalue())
    enrich_original(None, "", filing, tmp_path)
    late = {**filing, "received_at": "2026-12-07T16:01:00+09:00"}
    reply, = dart_news(cutoff - timedelta(hours=24), cutoff, {"dart": {"filings": [filing, late]}})
    assert "아직 확정된 사항은 없습니다" in reply["article_body"]
    assert reply["disclosure_stage"] == "unconfirmed"
    selected, = select_news({"articles": [reply]}, "kr", lead_only=True, require_evidence=True)
    sentences = editorial_sentences(selected)
    assert editorial_ref(selected, sentences, next(iter(sentences)))["stage"] == "unconfirmed"

    class Client:
        last_audit_path = tmp_path / "audit.json"

        def use_base_model(self): return []
        def restore_adapters(self, adapters): pass

        def generate_json(self, prompt, payload, schema, operation, *args, **kwargs):
            index = 2 if operation == "news_editorial_decision_retry" else 1
            return SimpleNamespace(parsed=schema.model_validate({"items": [{
                "id": index, "decision": "main", "evidence": "A", "reason": "당일 새로 확인된 내용",
            }]}))

    ipo = {"id": "ipo", "title": "전력 업체 코스닥 IPO 간담회",
           "article_body": "회사는 미국 데이터센터용 장비를 공급할 계획이라고 밝혔습니다."}
    result = rank_news(Client(), [ipo, selected], 1, tmp_path, region="kr")
    assert result["main"][0]["sources"][0]["source_id"] == selected["id"]
    assert result["rejected"] == [{"id": 1, "reason": "main_slot_limit"}]


def test_grouped_issue_keeps_contract_stage_and_drops_price_attribution(tmp_path):
    from types import SimpleNamespace

    from research_automation.briefing import summarize_issues

    contract = "오텍캐리어는 데이터센터에 냉동기 160대를 공급하는 본계약을 체결했다."
    stock = "오텍 주가는 거래 중 29% 상승했다."
    story = {"id": "cooling", "title": "데이터센터 냉동기 공급 본계약",
             "article_body": f"{contract} {stock}", "editorial_evidence": contract,
             "editorial_grouped": True}

    class Client:
        last_audit_path = tmp_path / "audit.json"

        def use_base_model(self):
            return []

        def restore_adapters(self, adapters):
            assert adapters == []

        def generate_json(self, prompt, payload, schema, operation, version, **kwargs):
            assert stock not in payload
            assert operation == "issue_draft"
            return SimpleNamespace(parsed=schema.model_validate({"items": [{
                "source_id": "cooling", "facts": [
                    {"evidence_id": 1, "text_ko": "오텍캐리어는 데이터센터에 냉동기 160대를 공급했다."}
                ]
            }]}))

    result = summarize_issues(Client(), [story], tmp_path)
    accepted, = result["accepted"]
    assert accepted["summary_ko"] == f"“{contract}”"
    assert result["rejected"][0]["reason"] == "unsupported_framing_or_qualifier"


def test_issue_does_not_turn_an_unendorsed_bill_into_a_withdrawal(tmp_path):
    from types import SimpleNamespace

    from research_automation.briefing import summarize_issues

    evidence = "당정은 전날 발의된 정년 연장 법안이 당과 정부의 공식 입장은 아니라고 밝혔다."
    story = {"id": "bill", "title": "정년 연장 법안 당정 공식 입장 아냐", "article_body": evidence,
             "editorial_evidence": evidence, "editorial_grouped": True}

    class Client:
        last_audit_path = tmp_path / "audit.json"

        def use_base_model(self): return []
        def restore_adapters(self, adapters): pass

        def generate_json(self, prompt, payload, schema, operation, *args, **kwargs):
            assert operation == "issue_draft"
            return SimpleNamespace(parsed=schema.model_validate({"items": [{"source_id": "bill", "facts": [
                {"evidence_id": 1, "text_ko": "당정은 정년 연장 법안 발의를 취소했다."}
            ]}]}))

    result = summarize_issues(Client(), [story], tmp_path)
    assert result["rejected"] == [{"id": "bill:1", "reason": "unsupported_framing_or_qualifier"}]
    assert result["accepted"][0]["summary_ko"] == f"“{evidence}”"


def test_issue_numbers_compares_equivalent_usd_units():
    from research_automation.briefing import issue_numbers

    assert issue_numbers("131억 달러, 전년 대비 11.1%") == issue_numbers("$13.1 billion, up 11.1%")
    assert issue_numbers("156억 달러") != issue_numbers("$15.6 million")
    assert issue_numbers("156억 원") != issue_numbers("$15.6 billion")
    assert issue_numbers("천억 달러") == issue_numbers("$100 billion")
    assert not issue_numbers("두 천억 달러 규모") <= issue_numbers("the trillion-dollar companies")


def test_us_body_fetch_keeps_distinct_earnings_and_an_independent_source():
    rows = [
        ("Salesforce stock sinks on weak earnings and revenue forecast", "CNBC"),
        ("Salesforce earnings miss Wall Street", "Reuters"),
        ("Snowflake pops on Q3 revenue beat, strong forecast", "CNBC"),
        ("Salesforce sees weak earnings in Q3", "CNBC"),
    ]
    articles = [{"id": str(i), "title": title, "text": title, "publisher": publisher,
                 "content_level": "rss_excerpt", "url": f"https://example.com/{i}",
                 "published_at": "2026-12-02T21:45:00+00:00"}
                for i, (title, publisher) in enumerate(rows)]
    fetched = select_news({"articles": articles}, "us", limit=12, diversify=False,
                          body_candidates=True, lead_only=True)
    assert {a["id"] for a in fetched} == {"0", "1", "2"}
    final = select_news({"articles": fetched}, "us", lead_only=True)
    assert len(final) == 2


def test_hearing_preview_is_not_a_result_at_the_next_cutoff():
    from research_automation.issues import lead_exclusion, mark_hearing_coverage

    event = {"id": "senate-ai", "name": "상원 공개 청문회", "subject": ["젠슨 황"],
             "known_by": "2026-12-02T07:00:00+09:00", "scheduled_at": "2026-12-03T10:00:00-05:00",
             "url": "https://example.com/schedule"}
    preview = {"title": "젠슨 황 상원 청문회 증언", "published_at": "2026-12-03T23:50:00+09:00",
               "article_body": "젠슨 황은 상원 청문회에서 증언했다."}
    house = {"title": "젠슨 황 미 하원 청문회 증언", "published_at": "2026-12-03T22:00:00+09:00"}
    report = {"window_start": "2026-12-03T07:00:00+09:00", "articles": [preview, house]}
    cutoff = datetime.fromisoformat("2026-12-04T07:00:00+09:00")
    mark_hearing_coverage(report, [event], cutoff)
    assert lead_exclusion(preview) == "scheduled_event_preview"
    assert lead_exclusion(house) is None
    assert report["pending_hearings"][0]["status"] == "결과 원문 미확인"
    result = {**preview, "published_at": "2026-12-04T00:15:00+09:00"}
    report["articles"].append(result)
    mark_hearing_coverage(report, [event], cutoff)
    assert result["event_key"] == "senate-ai" and not report["pending_hearings"]


def test_editorial_context_requires_same_event_and_cutoff_checked_body():
    from research_automation.briefing import add_editorial_context

    lead = {"id": "lead", "url": "https://example.com/lead", "event_key": "house-hearing"}
    baseline = {"title": "젠슨 황 AI 칩 중국 우회 반출 답변", "event_key": "house-hearing",
                "published_at": "2026-12-03T00:30:00+09:00",
                "article_body": "믹스 의원은 젠슨 황이 AI 칩 중국 우회 반출을 인정했다고 전했다."}
    articles = {"lead": lead}
    lead["related_sources"] = []
    for key, changes in {
        "late": {"article_modified_at": "2026-12-03T07:01:00+09:00"},
        "preview": {"hearing_status": "preview"},
        "another": {"event_key": "senate-hearing"},
        "title_only": {"article_body": ""},
        "peer": {},
    }.items():
        url = f"https://example.com/{key}"
        articles[key] = {**baseline, **changes, "url": url, "id": key}
        lead["related_sources"].append({"url": url})
    editorial = {"main": [{"sources": [{"source_id": "lead", "stage": None,
                                       "evidence": "하원은 젠슨 황을 비공개로 불러 질의했다."}]}]}
    add_editorial_context(editorial, articles, datetime.fromisoformat("2026-12-03T07:00:00+09:00"))
    primary, extra = editorial["main"][0]["sources"]
    assert primary["source_id"] == "lead"
    assert extra["source_id"] == "peer" and extra["context_source"]
    assert extra["evidence"] == baseline["article_body"]


def test_body_fetch_can_use_rss_description_before_excluding_a_generic_title():
    title = "Where the market stands this morning"
    direct = {"id": "publisher", "title": title, "url": "https://example.com/publisher",
              "source_kind": "publisher", "publisher": "publisher",
              "text": title + "\nUS stock market investors read the latest industry report.",
              "content_level": "rss_excerpt", "published_at": "2026-12-02T20:00:00+00:00"}
    google = {**direct, "id": "search", "source_kind": "discovery",
              "url": "https://news.google.com/rss/articles/example"}
    noise = {**direct, "id": "sports", "title": "Baseball roundup",
             "text": "Baseball roundup\nThree players joined the team."}
    discovered = select_news({"articles": [direct, google, noise]}, "us", lead_only=True, body_candidates=True)
    assert [article["id"] for article in discovered] == ["publisher"]
    # The same vague RSS item still needs a concrete issue in the retrieved body.
    assert not select_news({"articles": [direct]}, "us", lead_only=True)
    researched = {**direct, "article_body": "Salesforce reports quarterly financial results and updated outlook.",
                  "content_level": "article_excerpt"}
    assert select_news({"articles": [researched]}, "us", lead_only=True)[0]["id"] == "publisher"


def test_routine_earnings_fall_back_to_brief_even_if_model_promotes_them(tmp_path):
    from types import SimpleNamespace

    from research_automation.briefing import rank_news

    class Client:
        last_audit_path = tmp_path / "audit.json"

        def use_base_model(self):
            return []

        def restore_adapters(self, adapters):
            assert adapters == []

        def generate_json(self, prompt, payload, schema, operation, version, **kwargs):
            return SimpleNamespace(parsed=schema.model_validate({"items": [
                {"id": 1, "decision": "main", "evidence": "A", "reason": "분기 매출 증가"},
                {"id": 2, "decision": "main", "evidence": "A", "reason": "반도체 업체가 수요 둔화를 반영했다"},
            ]}))

    candidates = [
        {"id": "routine", "title": "기업 실적 발표", "article_body": "회사의 이번 분기 매출은 전년 동기 대비 12% 증가했다."},
        {"id": "material", "title": "반도체 기업 실적 발표", "article_body": "회사는 반도체 수요 둔화로 연간 매출 전망을 하향했다."},
    ]
    result = rank_news(Client(), candidates, 4, tmp_path)
    assert [row["sources"][0]["source_id"] for row in result["main"]] == ["material"]
    assert [row["sources"][0]["source_id"] for row in result["brief"]] == ["routine"]
    assert result["rejected"] == [{"id": 1, "reason": "earnings_impact_not_in_evidence"}]


def test_earnings_retries_with_only_relevant_original_sentences(tmp_path):
    import json
    from types import SimpleNamespace

    from research_automation.briefing import rank_news

    class Client:
        last_audit_path = tmp_path / "audit.json"
        calls = []

        def use_base_model(self):
            return []

        def restore_adapters(self, adapters):
            assert adapters == []

        def generate_json(self, prompt, payload, schema, operation, version, **kwargs):
            self.calls.append(operation)
            if operation == "news_earnings_evidence_retry":
                assert json.loads(payload)[0]["sentences"] == {"B": "회사의 매출 가이던스가 시장 예상치를 웃돌았습니다."}
                return SimpleNamespace(parsed=schema.model_validate({"items": [{"id": 1, "evidence": "B"}]}))
            return SimpleNamespace(parsed=schema.model_validate({"items": [{
                "id": 1, "decision": "main", "evidence": "A", "reason": "매출 가이던스가 예상치를 웃돌았습니다."
            }]}))

    client = Client()
    result = rank_news(client, [{"id": "earnings", "title": "데이터 플랫폼 기업 실적 발표",
                                "article_body": "분기 잔여 계약액은 90억달러입니다. "
                                                "회사의 매출 가이던스가 시장 예상치를 웃돌았습니다."}], 4, tmp_path)
    assert client.calls == ["news_editorial_selection", "news_earnings_evidence_retry"]
    assert result["main"][0]["sources"][0]["evidence_id"] == "B"
    assert result["evidence_retry"]["accepted_ids"] == [1]


def test_customs_rss_preserves_timestamp_and_official_trade_release():
    from research_automation.collectors.news import CUSTOMS_FEED, feed_urls
    payload = """<rss><channel><item><title>2026년 12월 1일 ~ 12월 20일 수출입 현황 [잠정치]</title>
        <link>http://www.customs.go.kr/kcs/report</link><pubDate>2026-12-21 09:25:30.0</pubDate>
        <description>수출은 789억 달러로 83.5% 증가했다. 1.총 괄 세부 표</description></item>
        <item><title>관세청 역사 세미나</title><link>https://www.customs.go.kr/kcs/event</link>
        <pubDate>2026-12-21 15:51:07.0</pubDate></item></channel></rss>""".encode()
    now = datetime(2026, 12, 21, 8, tzinfo=timezone.utc)
    release, = parse_feed(payload, CUSTOMS_FEED, now)
    assert release["source_kind"] == "official"
    assert release["published_at"] == "2026-12-21T00:25:30+00:00"
    assert release["url"] == "https://www.customs.go.kr/kcs/report"
    assert release["article_body"] == "수출은 789억 달러로 83.5% 증가했다."
    assert CUSTOMS_FEED in feed_urls("kr", now)
    assert CUSTOMS_FEED not in feed_urls("us", now)


def test_market_wide_move_flags_net_buying_as_relevant_market_context():
    from research_automation.briefing import mark_market_driver_news
    article = {"title": "코스피, 기관 1.4조 순매수에 2.72% 상승…현대차 15%대 급등", "published_at": "2026-12-21T06:59:41+00:00"}
    news = {"articles": [article]}
    market = {"series": [{"symbol": "^KS11", "status": "ok", "date": "2026-12-21", "change_pct": 2.72}]}
    mark_market_driver_news(news, market, "kr", "2026-12-21")
    assert article["market_driver_report"] is True


def test_current_macro_headlines_and_oil_driver():
    from research_automation.briefing import mark_market_driver_news
    from research_automation.issues import macro_issue_title
    for title, region in [('美 12월 소비자신뢰지수 92.2로 급락', 'us'),
                          ('ADP National Employment Report Preliminary Estimate for December 5, 2026', 'us'),
                          ('국제유가, 중동 무력충돌 격화에 3%대 상승', 'us'),
                          ('정부 내년 성장률 3.9% 전망', 'kr')]:
        assert macro_issue_title(title, region)
    article = {'title': '국제유가, 중동 무력충돌 격화에 3%대 상승', 'published_at': '2026-12-22T22:00:00+00:00'}
    market = {'series': [{'symbol': 'CL=F', 'status': 'ok', 'date': '2026-12-22', 'change_pct': 3.11}]}
    mark_market_driver_news({'articles': [article]}, market, 'us', '2026-12-22')
    assert article['market_driver_report']
    assert article['event_key'] == 'us_oil_drivers:2026-12-22'


def test_saved_close_matches_date_provider_and_cutoff(tmp_path):
    import json
    from research_automation.collectors.market_snapshot import saved_yahoo_close

    cutoff = datetime.fromisoformat("2026-12-24T07:00:00+09:00")
    snapshots = tmp_path / "2026-12-22"
    row = {"date": "2026-12-22", "symbol": "^IXIC", "provider": "Yahoo Finance",
           "status": "ok", "close": 24745.98}
    for run, saved_cutoff, saved_row in (
        ("1", "2026-12-23T07:00:00+09:00", row),
        ("2", "2026-12-24T07:00:00+09:00", {**row, "close": 25028.96}),
        ("3", "2026-12-23T07:00:00+09:00", {**row, "provider": "Other"}),
    ):
        dest = snapshots / run / "us/market/market.json"
        dest.parent.mkdir(parents=True)
        dest.write_text(json.dumps({"cutoff": saved_cutoff, "series": [saved_row]}))
    assert saved_yahoo_close(tmp_path, "us", "^IXIC", "2026-12-22", cutoff) == (
        24745.98, "2026-12-23T07:00:00+09:00")
    assert saved_yahoo_close(tmp_path, "us", "^IXIC", "2026-12-23", cutoff) is None


def test_bea_pce_and_gdp_are_direct_macro_evidence():
    from research_automation.issues import macro_issue_title, news_event
    from research_automation.macro_brief import bea_news_observations

    pce = {"title": "Personal Income and Outlays, November 2026", "source_kind": "official",
           "url": "https://www.bea.gov/news/2026/personal-income-and-outlays-november-2026",
           "article_body": "From the same month one year ago, the PCE price index for November increased 3.8 percent . "
                           "Excluding food and energy, the PCE price index increased 3.4 percent from one year ago."}
    gdp = {"title": "GDP (Third Estimate), 3rd Quarter 2026", "source_kind": "official",
           "url": "https://www.bea.gov/news/2026/gdp-third-estimate",
           "article_body": "Real gross domestic product (GDP) increased at an annual rate of 4.3 percent in the third "
                           "quarter of 2026, according to the BEA. In the second quarter, real GDP increased 2.2 percent."}
    assert all(macro_issue_title(a["title"], "us") for a in (pce, gdp))
    assert news_event(pce, "us") == news_event({"title": "미국 11월 PCE 물가 전년 대비 3.8% 상승"}, "us")
    a, b = bea_news_observations([pce, gdp])
    assert "3.4 percent" in a["fact"]
    assert "4.3 percent" in b["fact"] and "2.2 percent" in b["fact"]


def test_reserve_current_close_not_an_opening_wrap_on_christmas_eve():
    from research_automation.briefing import mark_market_driver_news
    from research_automation.llm.news_priority import reserve_source_review

    market = {"series": [{"symbol": "^GSPC", "date": "2026-12-24", "status": "ok", "change_pct": 0.71}]}
    opening = {"id": "open", "title": "뉴욕증시, 미·중 무역휴전 연장에 상승 출발",
               "published_at": "2026-12-24T14:45:00+00:00"}
    previous = {"id": "old", "title": "뉴욕증시 전거래일 상승 마감",
                "published_at": "2026-12-23T21:30:00+00:00"}
    closing = {"id": "close", "title": "뉴욕증시, 일제히 상승 마감",
               "published_at": "2026-12-24T18:30:00+00:00"}
    items = {0: opening, 1: previous, 2: closing}
    mark_market_driver_news({"articles": list(items.values())}, market, "us", "2026-12-24")
    assert closing["session_close_report"]
    assert previous["prior_session_market_wrap"]
    assert not opening.get("session_close_report")
    assert reserve_source_review(items, {"open": 4, "old": 4, "close": 3}) == [2]


def test_bok_consumer_confidence_official_release_stays_eligible(tmp_path):
    import httpx
    from research_automation.collectors.release_news import collect_bok_macro
    from research_automation.issues import macro_issue_title

    payload = """<rss><channel><item><title>2026년 12월 소비자동향조사 결과</title>
    <link>https://www.bok.or.kr/portal/stats</link><pubDate>Thu, 24 Dec 2026 06:00:00 +0900</pubDate>
    <description>소비자심리지수는 102.0으로 전월 대비 1.1p 하락했습니다.</description>
    </item></channel></rss>"""
    transport = httpx.MockTransport(lambda request: httpx.Response(200, text=payload))
    result = collect_bok_macro(datetime.fromisoformat("2026-12-23T16:00:00+09:00"),
                               datetime.fromisoformat("2026-12-24T16:00:00+09:00"), tmp_path, transport=transport)
    release, = result["articles"]
    assert release["macro_release"] and "102.0" in release["article_body"]
    assert macro_issue_title(release["title"], "kr")


def test_christmas_brief_marks_closure_and_excludes_prior_domestic_wrap():
    from research_automation.briefing import mark_market_driver_news, render_issue_opening
    from research_automation.collectors.market_snapshot import session_closure

    day = date(2026, 12, 25)
    assert session_closure("kr", day) == session_closure("us", day) == "성탄절 휴장"
    assert session_closure("kr", date(2026, 12, 24)) is None
    previous_close = {"title": "미중 무역휴전 연장 소식에…코스피 이틀 연속 상승",
                      "published_at": "2026-12-24T06:50:00+00:00"}
    new_policy = {"title": "국민연금, 내년 국내주식 비중 상한 24.8%…환헤지 1년 연장",
                  "published_at": "2026-12-24T12:10:00+00:00"}
    market = {"series": [{"symbol": "^KS11", "date": "2026-12-24", "status": "ok", "change_pct": 0.44}]}
    mark_market_driver_news({"articles": [previous_close, new_policy]}, market, "kr", day.isoformat())
    assert previous_close["prior_session_market_wrap"]
    assert not new_policy.get("prior_session_market_wrap")
    lines = render_issue_opening("kr", day.isoformat(), market, {}, [], {"accepted": []})
    assert any("성탄절 휴장" in line for line in lines)
    assert all("당일 종가와 주요 경제지표를 확인하지 못했습니다" not in line for line in lines)


def test_large_korean_close_promotes_grounded_market_wrap_and_keeps_model_decision(tmp_path):
    from types import SimpleNamespace

    from research_automation.briefing import mark_market_driver_news, rank_news

    market = {"series": [{"symbol": "^KS11", "date": "2026-12-28", "status": "ok", "change_pct": -2.05}]}
    close = {"id": "close", "title": "코스피 5200선 내줘…반도체 수출통제 우려",
             "published_at": "2026-12-28T06:44:00+00:00",
             "article_body": "코스피는 전장보다 2.05% 하락한 5139.09에 장을 마쳤습니다."}
    korea_in_us = {**close, "title": "미중 반도체 전운에 코스피 2%↓…美수출통제 강화"}
    mark_market_driver_news({"articles": [close]}, market, "kr", "2026-12-28")

    class Client:
        last_audit_path = tmp_path / "audit.json"

        def __init__(self, decision):
            self.decision = decision

        def use_base_model(self):
            return []

        def restore_adapters(self, adapters):
            pass

        def generate_json(self, prompt, payload, schema, operation, *args, **kwargs):
            return SimpleNamespace(parsed=schema.model_validate({"items": [{
                "id": 1, "decision": self.decision, "evidence": "A", "reason": "당일 종가",
            }]}))

    korean = rank_news(Client("brief"), [close], 3, tmp_path, region="kr")
    assert korean["main"][0]["sources"][0]["source_id"] == "close"
    assert not korean["brief"]
    assert korean["promoted_session_close_id"] == 1

    foreign = rank_news(Client("main"), [korea_in_us], 3, tmp_path, region="us")
    assert not foreign["main"]
    assert foreign["rejected"] == [{"id": 1, "reason": "foreign_market_close"}]
