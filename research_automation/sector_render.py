"""Compact sector board rendering with visible selection/coverage definitions."""
from datetime import datetime
from zoneinfo import ZoneInfo


def cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ")


def pct(value):
    return f"{value:+.2f}%" if value is not None else "미확보"


def render_sector_board(board: dict) -> list[str]:
    prices = {x["code"]: x for x in board["prices"]}
    lines = ["## 관심 업종 비교", "", "반도체·바이오·로봇·화장품·이차전지의 비교용 ETF입니다. ETF 수익률은 업종 지수 자체의 수익률과 다릅니다.",
             "전일 대비와 5거래일 대비는 정규장 수정종가로 계산합니다. 대표 종목은 업종별 4개의 지정 표본이며 시가총액 순위가 아닙니다.", "",
             "| 업종 | 비교 ETF | 관측일 | 종가(원) | 전일 대비 | 5거래일 대비 |", "|---|---|---|---:|---:|---:|"]
    for sector in board["sectors"]:
        etf = sector["etf"]
        row = prices.get(etf["code"], {})
        close = f"{row['close']:,.0f}" if row.get("close") is not None else "미확보"
        lines.append(f"| {sector['name']} | [{etf['name']}]({etf['official_url']}) | {row.get('date', '—')} | {close} | {pct(row.get('change_pct'))} | {pct(row.get('return_5d_pct'))} |")
    lines += ["", "### 업종 대표 종목", "", "| 업종 | 종목 | 관측일 | 종가(원) | 전일 대비 | 5거래일 대비 |", "|---|---|---|---:|---:|---:|"]
    for row in board["prices"]:
        if row.get("kind") == "etf" or row["group"] == "동적 발견":
            continue
        close = f"{row['close']:,.0f}" if row.get("close") is not None else "미확보"
        link = row.get("url", "https://finance.naver.com/item/main.naver?code=" + row["code"])
        lines.append(f"| {row['group']} | [{row['name']}]({link}) | {row.get('date', '—')} | {close} | {pct(row.get('change_pct'))} | {pct(row.get('return_5d_pct'))} |")
    lines += ["", "### 급등 종목 점검", "",
              f"초기 기준은 전일 정규장 종가 대비 +{board['surge_threshold_pct']}% 이상입니다. 지정 종목과 이번에 발견한 후보에서 요청 거래일 종가로 확인했습니다. 과거 시장 전체 급등 순위를 복원한 결과가 아닙니다.", ""]
    for row in board["surges"][:10]:
        lines.append(f"- [{row['name']}]({row['url']}) {row['date']} {pct(row['change_pct'])}")
    if not board["surges"]:
        lines += ["- 이번에 가격을 확보한 후보 중 기준에 해당하는 종목이 없습니다."]
    ranking = board["ranking"]
    stamp = datetime.fromisoformat(ranking["collected_at"]).astimezone(ZoneInfo("Asia/Seoul"))
    lines += ["", f"**조회 시점 상승률 상위 목록** — 한투 API 조회 {stamp:%m-%d %H:%M} KST. 최소 거래량 10만 주 조건의 현재 응답이며 과거 정보 마감 시점의 순위로 사용하지 않습니다.", ""]
    for row in ranking["securities"][:10]:
        lines.append(f"- {row['name']}({row['code']}) {pct(row['current_change_pct'])}")
    if ranking["status"] != "collected":
        lines += [f"- 수집 실패 또는 키 미설정: {ranking['status']}. 지정 종목의 순위를 시장 전체 순위로 대체하지 않았습니다."]
    lines += ["", "### 수집 뉴스에서 많이 언급된 종목", "", "정보창 내 수집된 기사 제목에서 회사명·지정 별칭이 나온 기사 수입니다. 같은 기사에서는 한 번만 셉니다. 전체 언론·SNS 언급량이 아니며 긍정·부정 반응을 뜻하지 않습니다.", "",
              "| 종목 | 기사 수 | 매체 수 | 예시 기사 |", "|---|---:|---:|---|"]
    for row in board["mentions"]:
        example = row["articles"][0]
        lines.append(f"| {cell(row['name'])} | {row['article_count']} | {row['publisher_count']} | [{cell(example['title'])}]({example['url']}) |")
    lines += ["", f"가격 수집 상태: {board['status']}. 종목명 탐색 대상 {board['master_count']}개 · 종목 목록 실패 {len(board['master_errors'])}건.", ""]
    return lines
