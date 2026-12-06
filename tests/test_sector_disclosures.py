import hashlib
import io
import json
import zipfile
from datetime import datetime
from zoneinfo import ZoneInfo

import httpx

from research_automation.collectors.dart import enrich_original
from research_automation.collectors.sector_board import return_record
from research_automation.collectors.stock_discovery import count_mentions, parse_master
from research_automation.disclosure_facts import filing_priority, parse_disclosure_zip
from research_automation.sector_render import render_sector_board


def zipped(markup):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("report.xml", markup)
    return buffer.getvalue()


def test_disclosure_rows_preserve_amount_unit_period_and_do_not_invent_conclusion():
    raw = zipped('''<?xml version="1.0" encoding="utf-8"?><DOCUMENT><P>(단위 : 백만원)</P>
      <TABLE><TR><TD>2. 계약금액</TD><TD>12,345</TD></TR>
      <TR><TD>계약기간</TD><TD>2026.11.27 ~ 2028.12.31</TD></TR>
      <TR><TD>3. 계약상대방</TD><TD>공시유보</TD></TR></TABLE></DOCUMENT>''')
    result = parse_disclosure_zip(raw, "receipt")
    assert len(result["facts"]) == 3
    assert result["facts"][0]["cells"] == ["2. 계약금액", "12,345"]
    assert result["facts"][0]["row_id"] == "receipt:report.xml:T1:R1"
    assert result["units_as_reported"] == ["(단위 : 백만원)"]
    assert "공시유보" in result["facts"][2]["evidence_text"]
    assert result["no_investment_impact_inference"] is True


def test_disclosure_headers_preserve_actual_forecast_or_correction_scope():
    raw = zipped('''<DOCUMENT><TABLE>
      <TR><TD>구분</TD><TD>당해(잠정)</TD><TD>전년동기</TD></TR>
      <TR><TD>영업이익</TD><TD>1,000</TD><TD>-500</TD></TR>
      </TABLE></DOCUMENT>''')
    result = parse_disclosure_zip(raw, "receipt")
    row = result["facts"][0]
    assert row["column_context"] == ["구분 | 당해(잠정) | 전년동기"]
    assert row["cells"] == ["영업이익", "1,000", "-500"]


def test_disclosure_accepts_html_named_xml_without_losing_evidence():
    result = parse_disclosure_zip(zipped('<html><table><tr><td>운영자금</td><td>100 & 200</td></tr></table></html>'), "r")
    assert result["facts"][0]["evidence_text"] == "운영자금 | 100 & 200"


def test_overlong_disclosure_row_is_held_instead_of_truncating_critical_amount():
    result = parse_disclosure_zip(zipped('<table><tr><td>계약금액</td><td>' + 'x'*1300 + '100원</td></tr></table>'), "r")
    assert not result["facts"]
    assert result["all_rows"][0]["evidence_text"].endswith("100원")


def test_news_counts_unique_articles_and_longest_company_alias():
    stocks = [{"code": "1", "name": "에코프로"}, {"code": "2", "name": "에코프로비엠"},
              {"code": "3", "name": "LG에너지솔루션", "aliases": ["LG엔솔"]}]
    articles = [{"id": "a", "title": "에코프로비엠과 LG엔솔·LG에너지솔루션", "publisher": "P", "url": "https://a", "published_at": "2026-11-27T01:00:00+00:00"}]
    digest = {**articles[0], "id": "b", "title": "연합뉴스 이 시각 헤드라인",
              "article_body": "에코프로가 본문의 다른 기사 제목에 등장했습니다."}
    result = count_mentions({"articles": [*articles, *articles, digest]}, stocks)
    assert {x["code"]: x["article_count"] for x in result} == {"2": 1, "3": 1}


def test_publisher_credit_is_not_a_company_mention():
    article = {"id": "a", "title": "반도체 상승 - YTN", "publisher": "YTN", "url": "https://a", "published_at": "2026-11-27T01:00:00+00:00"}
    assert not count_mentions({"articles": [article]}, [{"code": "040300", "name": "YTN"}])


def test_body_only_mention_gets_bold_even_outside_top_news_list():
    article = {"id": "a", "title": "시황 설명", "article_body": "외국인은 삼성 전자를 한 차례 언급했습니다.",
               "publisher": "P", "url": "https://example.com", "published_at": "2026-12-01T06:00:00+00:00"}
    stocks = [{"code": "005930", "name": "삼성전자", "group": "반도체"},
              {"code": "000660", "name": "SK하이닉스", "group": "반도체"}]
    mentioned = count_mentions({"articles": [article]}, stocks)
    board = {"prices": stocks, "sectors": [], "mentions": [], "mentioned_securities": mentioned,
             "surges": [], "surge_threshold_pct": 10, "status": "collected", "master_count": 2,
             "master_errors": [], "ranking": {"collected_at": article["published_at"], "status": "collected", "securities": []}}
    rendered = "\n".join(render_sector_board(board))
    assert "[**삼성전자**](" in rendered
    assert "[SK하이닉스](" in rendered


def test_missing_dart_zip_falls_back_to_same_receipt_public_html_with_real_hash(tmp_path):
    receipt = "20261127000001"
    html = '<html><table><tr><td>계약금액(원)</td><td>100,000</td></tr></table></html>'.encode()
    def handler(request):
        if request.url.path.endswith("document.xml"):
            return httpx.Response(200, text='<result><status>014</status></result>')
        if request.url.path.endswith("main.do"):
            return httpx.Response(200, text=f'viewDoc("{receipt}", "5", "0", "0", "0", "dart4.xsd", "");')
        assert request.url.params["rcpNo"] == receipt
        assert request.url.params["dcmNo"] == "5"
        return httpx.Response(200, content=html)
    row = {"rcept_no": receipt}
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        enrich_original(client, "private-key", row, tmp_path)
    assert row["original_status"] == "downloaded"
    assert row["disclosure_facts"]["source_format"] == "public_dart_html"
    assert row["raw_sha256"] == hashlib.sha256(html).hexdigest()
    assert row["disclosure_facts"]["facts"][0]["cells"] == ["계약금액(원)", "100,000"]


def test_master_uses_fixed_width_cp949_and_excludes_fund_kind():
    line = "244580".ljust(9) + "KR7244580004" + "KODEX 바이오".ljust(40) + "EF" + "0"*225 + "\n"
    result = parse_master(line.encode("cp949"), "kospi")
    assert result == [{"code": "244580", "name": "KODEX 바이오", "market": "kospi", "kind": "etf"}]


def test_sector_return_uses_five_trading_days_and_ignores_after_requested_day():
    prices = [{"observed_at": f"2026-11-{day}", "close": close} for day, close in
              [(20, 100), (23, 101), (24, 102), (25, 103), (26, 105), (27, 110), (30, 999)]]
    result = return_record({"code": "005930", "name": "삼성전자"}, prices,
                           datetime(2026, 11, 27, 16, tzinfo=ZoneInfo("Asia/Seoul")))
    assert result["close"] == 110
    assert round(result["change_pct"], 4) == round((110 / 105 - 1)*100, 4)
    assert round(result["return_5d_pct"], 4) == 10


def test_watchlist_has_five_user_sectors_and_twenty_named_representatives():
    from pathlib import Path
    config = json.loads((Path(__file__).resolve().parents[1] / "config/brief_watchlist.json").read_text())
    assert {x["name"] for x in config["sectors"]} == {"반도체", "바이오", "로봇", "화장품", "이차전지"}
    assert len(config["securities"]) == 20
    assert len({x["code"] for x in config["securities"]}) == 20
    assert filing_priority({"report_nm": "주요사항보고서(전환사채발행결정)", "watchlist": True}) > filing_priority({"report_nm": "대규모기업집단현황공시", "watchlist": True})


def test_broker_opinion_counts_the_subject_but_acquisition_counts_both_parties():
    securities = [
        {"code": "030210", "name": "다올투자증권"},
        {"code": "001200", "name": "유진증권"},
        {"code": "005380", "name": "현대차"},
    ]
    rows = [
        {"title": '다올투자증권 "현대차 판매 부진 지속…주가에 상당 부분 반영"',
         "article_body": "다올투자증권[030210] 연구원은 현대차의 판매 흐름을 전망했다."},
        {"title": "유진투자증권, 다올투자증권 경영권 인수 결정"},
        {"title": "현대차, 실적 반등은 언제", "article_body": "다올투자증권 유지웅 연구원은 판매를 분석했다."},
        {"title": '유진증권 "다올투자증권 경영권 인수 계약 체결"'},
    ]
    articles = [{**row, "id": str(i), "url": f"https://example.com/{i}", "publisher": "P",
                 "published_at": "2026-12-01T23:50:00+00:00"} for i, row in enumerate(rows)]
    result = {x["code"]: x for x in count_mentions({"articles": articles}, securities)}
    assert {key: row["article_count"] for key, row in result.items()} == {"001200": 2, "030210": 2, "005380": 2}
    assert all("인수" in a["title"] for a in result["030210"]["articles"])
