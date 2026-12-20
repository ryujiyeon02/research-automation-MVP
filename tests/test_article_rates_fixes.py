import json
from datetime import datetime

import httpx

from research_automation.briefing import canonicalize_translation, render_report, sentence_catalog, summarize, translation_problem
from research_automation.collectors.articles import enrich_articles, parse_article, source_excerpt
from research_automation.collectors.rates import parse_rate_page
from research_automation.llm.llama_cpp import LlamaCppClient
from scripts.install_brief_schedule import make_plist


def article_html(modified="2026-11-27T15:40:00+09:00"):
    return f'''<meta property="article:published_time" content="2026-11-27T15:35:00+09:00">
    <meta property="article:modified_time" content="{modified}">
    <div id="articletxt">코스피가 전 거래일보다 상승하며 거래를 마쳤습니다.
    외국인 투자자의 매수세가 이어졌고 시장의 거래량도 전날보다 늘었습니다.
    다만 원문은 이 흐름이 내일도 이어진다고 단정하지 않았습니다.
    이번 수치는 종가 기준으로 집계한 자료이며 다른 거래 세션의 값과 혼동해서는 안 됩니다.</div>'''


def test_body_modified_after_cutoff_is_not_given_to_model(tmp_path):
    transport = httpx.MockTransport(lambda request: httpx.Response(
        200, text=article_html("2026-11-27T16:05:00+09:00")))
    result = enrich_articles([{"id": "one", "url": "https://example.com/news"}],
                             datetime.fromisoformat("2026-11-27T16:00:00+09:00"),
                             tmp_path, transport=transport)
    assert result["one"]["status"] == "excluded_after_cutoff"
    assert "body" not in result["one"]


def test_public_body_retains_metadata_and_not_scripts():
    parsed = parse_article(article_html().replace("</div>", "<script>invented</script></div>"))
    assert "invented" not in parsed["body"]
    assert parsed["article_modified_at"] == "2026-11-27T15:40:00+09:00"


def test_excerpt_never_sends_a_cut_sentence():
    text = source_excerpt("시장 마감", "지수가 올랐습니다. " + "아직 끝나지 않은 문장" * 100, budget=70)
    assert text == "시장 마감\n지수가 올랐습니다."


def test_english_month_abbreviation_does_not_cut_off_the_date():
    text = source_excerpt("Market update", "Stocks fell on Nov. 20. They rebounded on Friday.")
    assert "Stocks fell on Nov. 20." in text.split("\n")


def test_long_opening_does_not_discard_later_complete_sentences():
    body = "A very long opening " * 40 + ". A later complete sentence is available."
    text = source_excerpt("Market update", body, budget=100)
    assert "A later complete sentence is available." in text


def test_equivalent_date_translation_is_allowed_but_changed_date_is_not():
    source = "The index fell on Nov. 20."
    assert translation_problem(source, "지수는 11월 20일에 하락했습니다.") is None
    assert translation_problem(source, "지수는 11월 21일에 하락했습니다.") == "new_numeric_expression"
    assert translation_problem(source, "지수는 11% 하락했습니다.") == "new_numeric_expression"


def test_company_name_cannot_be_swapped_in_translation():
    assert translation_problem("The Nvidia saga continued.", "Intel의 사건이 이어졌습니다.") == "entity_omitted_or_changed"


def test_news_translation_preserves_place_bank_and_event_names():
    headline = "Evansville's United Fidelity Bank seized in biggest U.S. bank failure since 2024"
    assert translation_problem(headline, "이브닝의 유나이티드 필리티 은행이 폐쇄됐다.") == "entity_omitted_or_changed"
    assert translation_problem(headline, "에번즈빌의 유나이티드 피델리티은행이 폐쇄됐다.") is None
    assert translation_problem("Cyber Monday spending held up.", "사이버머니데이 소비가 견조했다.") == "entity_omitted_or_changed"


def test_long_numeric_body_sentence_is_available_for_translation():
    body_sentence = ("And on Cyber Monday, Adobe said shoppers spent $15.6 billion this year, making it the "
                     "first single online shopping day to eclipse $15 billion in U.S. spending.")
    assert len(body_sentence.split()) > 25
    catalog = sentence_catalog({"input_text": "Spending stays strong\n" + body_sentence})
    assert catalog[1] == body_sentence


def test_word_numbers_and_month_names_do_not_cause_false_rejection():
    assert translation_problem("It was the seventh decline since October 2025.", "2025년 10월 이후 7번째 하락입니다.") is None
    assert translation_problem("Third-quarter GDP rose.", "3분기 GDP가 늘었습니다.") is None
    assert translation_problem("It was the seventh decline.", "8번째 하락입니다.") == "new_numeric_expression"


def test_index_name_normalization_does_not_rewrite_wrong_companies():
    assert canonicalize_translation("The S&P 500 fell.", "스탠다드 앤드 페어 500 지수가 하락했다.") == "S&P 500 지수가 하락했다."
    assert canonicalize_translation("Nvidia fell.", "Intel이 하락했다.") == "Intel이 하락했다."


def test_failed_model_can_keep_a_short_source_sentence_without_long_quote(tmp_path):
    def handler(request):
        return httpx.Response(200, json={"choices": [{"finish_reason": "stop", "message": {"content": "invalid json"}}]})

    long = " ".join(["information"] * 35) + "."
    short = "The market closed higher on Friday."
    with LlamaCppClient(transport=httpx.MockTransport(handler), audit_dir=tmp_path / "audit") as client:
        result = summarize(client, [{"id": "one", "content_level": "article_excerpt",
                                    "input_text": "A long enough title here.\n" + long + "\n" + short}], tmp_path)
    assert result["accepted"][0]["evidence_text"] == short


def test_fred_observation_is_not_mistaken_for_publication_time():
    html = "2026-11-25: 4.64 Updated: Nov 27, 2026 3:16 PM CST"
    korean = parse_rate_page(html, datetime.fromisoformat("2026-11-27T16:00:00+09:00"))
    american = parse_rate_page(html, datetime.fromisoformat("2026-11-28T07:00:00+09:00"))
    assert korean["close"] == american["close"] == 4.64
    assert korean["availability"].startswith("reference_only")
    assert american["availability"] == "page_updated_before_cutoff"


def test_sentence_selection_publishes_exact_korean_source_not_model_rewrite(tmp_path):
    source = "지수는 전 거래일보다 4% 상승했지만 추가 상승을 장담하기는 어렵습니다."

    def handler(request):
        payload = json.loads(request.content)
        assert "evidence_text" not in payload["response_format"]["json_schema"]["schema"]["$defs"]["SentenceSelection"]["properties"]
        return httpx.Response(200, json={"choices": [{"finish_reason": "stop", "message": {
            "content": json.dumps({"items": [{"source_id": "one", "sentence_id": 1,
                                               "translation_ko": "지수는 내일도 40% 오릅니다."}]}, ensure_ascii=False)}}]})

    with LlamaCppClient(transport=httpx.MockTransport(handler), audit_dir=tmp_path / "audit") as client:
        result = summarize(client, [{"id": "one", "input_text": "지수 마감 뉴스 제목입니다.\n" + source}], tmp_path)
    assert result["accepted"][0]["summary_ko"] == source
    assert result["accepted"][0]["rendering_mode"] == "verbatim_source_sentence"


def test_news_keeps_distinct_source_context_on_the_same_article(tmp_path):
    main = "코스피는 전 거래일보다 1.2% 상승하며 거래를 마쳤습니다."
    detail = "외국인은 유가증권시장에서 3천억원을 순매수했습니다."
    output = {"items": [
        {"source_id": "one", "sentence_id": 1, "context_sentence_id": 2},
        {"source_id": "two", "sentence_id": 1, "context_sentence_id": 1},
    ]}

    def handler(request):
        return httpx.Response(200, json={"choices": [
            {"finish_reason": "stop", "message": {"content": json.dumps(output)}}
        ]})

    title = "국내 증시 마감 현황을 전합니다."
    published = "2026-11-27T15:40:00+09:00"
    selected = [{"id": source_id, "content_level": "article_excerpt", "title": title,
                 "url": f"https://example.com/{source_id}", "publisher": "Example", "published_at": published,
                 "input_text": f"{title}\n{main}\n{detail}"}
                for source_id in ("one", "two")]
    with LlamaCppClient(transport=httpx.MockTransport(handler), audit_dir=tmp_path / "audit") as client:
        result = summarize(client, selected, tmp_path)

    first, second = result["accepted"]
    assert first["summary_ko"] == main
    assert first["context"]["summary_ko"] == first["context"]["evidence_text"] == detail
    assert "context" not in second
    cutoff = datetime.fromisoformat("2026-11-27T16:00:00+09:00")
    report = render_report("kr", "2026-11-27", cutoff, {"feeds": [], "articles": selected},
                           {"series": []}, selected, result, cutoff)
    assert report.count(f"**추가 맥락(원문):** {detail}") == 1


def test_english_context_translation_is_reviewed_separately(tmp_path):
    main = "The index rose 1% on Friday."
    detail = "Trading volume was above Thursday's level."
    responses = iter([
        {"items": [{"source_id": "one", "sentence_id": 1, "context_sentence_id": 2}]},
        {"items": [{"source_id": "one", "text_ko": "금요일 지수가 1% 상승했습니다."},
                   {"source_id": "one:context", "text_ko": "거래량은 목요일보다 낮았습니다."}]},
        {"items": [{"source_id": "one", "verdict": "supported", "reason": "Faithful."},
                   {"source_id": "one:context", "verdict": "contradicted", "reason": "Wrong direction."}]},
    ])

    def handler(request):
        if request.url.path == "/lora-adapters":
            return httpx.Response(200, json=[{"id": 0, "scale": 1}])
        payload = json.loads(request.content)
        output = next(responses)
        if "verdict" in output["items"][0]:
            assert detail in payload["messages"][1]["content"]
        return httpx.Response(200, json={"choices": [
            {"finish_reason": "stop", "message": {"content": json.dumps(output)}}
        ]})

    with LlamaCppClient(transport=httpx.MockTransport(handler), audit_dir=tmp_path / "audit") as client:
        result = summarize(client, [{"id": "one", "content_level": "article_excerpt",
                                    "input_text": f"Wall Street market close\n{main}\n{detail}"}], tmp_path)

    assert len(result["accepted"]) == 1
    assert result["accepted"][0]["rendering_mode"] == "reviewed_model_translation"
    assert "context" not in result["accepted"][0]
    assert result["rejected"][0]["item"]["source_sentence"] == detail
    assert result["rejected"][0]["reason"] == "translation_not_supported"


def test_english_review_rejection_does_not_publish_bad_translation(tmp_path):
    count = 0

    def handler(request):
        nonlocal count
        if request.url.path == "/lora-adapters":
            return httpx.Response(200, json=[{"id": 0, "scale": 1}])
        count += 1
        output = ({"items": [{"source_id": "one", "sentence_id": 1}]}
                  if count == 1 else {"items": [{"source_id": "one", "text_ko": "금리 상승이 매출을 늘렸습니다."}]}
                  if count == 2 else {"items": [{"source_id": "one", "verdict": "contradicted", "reason": "Wrong effect direction."}]})
        return httpx.Response(200, json={"choices": [{"finish_reason": "stop", "message": {"content": json.dumps(output)}}]})

    with LlamaCppClient(transport=httpx.MockTransport(handler), audit_dir=tmp_path / "audit") as client:
        result = summarize(client, [{"id": "one", "input_text": "A sufficiently long title.\nHigher rates reduced sales."}], tmp_path)
    assert result["accepted"][0]["rendering_mode"] == "english_source_translation_held"
    assert result["accepted"][0]["summary_ko"] == "Higher rates reduced sales."
    assert result["rejected"][0]["reason"] == "translation_not_supported"


def test_translation_retains_negation_possibility_and_comparison():
    assert translation_problem("Corrections don't always cause recessions.", "조정은 침체를 일으킵니다.")
    assert translation_problem("Demand may fall.", "수요가 감소했습니다.") == "possibility_omitted"
    assert translation_problem("Sales rose year-over-year.", "매출이 늘었습니다.") == "comparison_period_omitted"
    assert translation_problem("Sales rose year-over-year.", "매출이 전년 대비 늘었습니다.") is None


def test_schedules_run_local_python_twice_daily_without_codex(tmp_path):
    for region, hour in (("us", 7), ("kr", 16)):
        spec = make_plist(region, tmp_path / "python", tmp_path, tmp_path)
        assert spec["StartCalendarInterval"] == {"Hour": hour, "Minute": 0}
        assert spec["ProgramArguments"][1:3] == ["-m", "scripts.scheduled_brief"]
        assert spec["KeepAlive"] == {"SuccessfulExit": False}
        assert spec["ThrottleInterval"] == 900
