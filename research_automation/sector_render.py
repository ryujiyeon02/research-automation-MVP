"""Compact sector board rendering with visible selection/coverage definitions."""
from datetime import datetime
from zoneinfo import ZoneInfo

KST = ZoneInfo("Asia/Seoul")


def cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ")


def pct(value):
    return f"{value:+.2f}%" if value is not None else "미확보"


def news_stock_label(name: str, code: str, mentioned_codes: set[str]) -> str:
    label = cell(name)
    return f"**{label}**" if code in mentioned_codes else label


def render_sector_commentary(audit: dict) -> list[str]:
    lines = ["## 오늘의 업종 흐름", "",
             "요청 거래일 종가와 대표 종목 수급을 비교했습니다. 기사와 공시는 함께 볼 출처이며 가격 변동 원인은 판단을 보류합니다.", ""]
    if not audit["notes"]:
        return lines + ["- 요청 거래일 ETF 종가를 확보하지 못해 해설을 보류했습니다.", ""]
    for note in audit["notes"]:
        group, stock, peer = note["sector"], note["stock"], note["peer"]
        changes = [row["change_pct"] for row in group["stocks"]]
        etf = f"{group['etf']} {pct(group['etf_change_pct'])}"
        if group.get("etf_url"):
            etf = f"[{etf}]({group['etf_url']})"
        breadth = (f" 대표주 {len(changes)}개 중 {sum(v > 0 for v in changes)}개 상승, "
                   f"{sum(v < 0 for v in changes)}개 하락, {sum(v == 0 for v in changes)}개 보합.") if changes else ""
        mode = "" if note["selection_mode"] == "local_model" else " · 규칙으로 선택"
        parts = [f"**{group['name']}{mode}** — {etf}.{breadth}"]
        if stock:
            focus = f"{stock['name']} {pct(stock['change_pct'])}"
            if stock.get("url"):
                focus = f"[{focus}]({stock['url']})"
            flow = ", ".join(f"{label} {abs(value):,.2f}억원 "
                             f"{'순매수' if value > 0 else '순매도' if value < 0 else '순매수·순매도 없음'}"
                             for label, value in stock["flows_eok"].items())
            comparison = f" 비교주 {peer['name']} {pct(peer['change_pct'])}." if peer else ""
            parts.append(f"주목 종목 {focus}. {flow + '.' if flow else '외국인·기관 수급 미확보.'}{comparison}")
        if note.get("news_reason"):
            parts.append(f"보도는 ‘{cell(note['news_reason'])}’라고 설명했습니다.")
        if fact := (note.get("filing") or {}).get("fact"):
            units = note["filing"].get("units", [])
            unit_note = f" {' / '.join(map(cell, units))}" if units and any(c.isdigit() for c in fact['cells'][-1]) else ""
            parts.append(f"공시 원문 표의 기재 내용은 ‘{cell(fact['evidence_text'])}’입니다.{unit_note}")
        if note.get("shared_phrase"):
            parts.append(f"두 자료의 공통 표현 후보는 ‘{cell(note['shared_phrase'])}’입니다. 가격에 미친 영향은 보류합니다.")
        elif note.get("news") or note.get("filing"):
            parts.append("기사와 공시를 같은 사건으로 연결할 근거가 부족해 가격 변동 원인은 판단을 보류합니다.")
        lines.append(" ".join(parts))
        for key, label, time_key in (("news", "업종 관련 보도 제목", "published_at"),
                                     ("filing", "해당 기업 공시 제목", "received_at")):
            if record := note[key]:
                title = cell(record["title"]).replace("[", "\\[").replace("]", "\\]")
                stamp = datetime.fromisoformat(record[time_key]).astimezone(KST)
                lines.append(f"- {label} ({stamp:%m-%d %H:%M} KST) [{title}]({record['url']})")
        lines.append("")
    return lines


def render_sector_board(board: dict) -> list[str]:
    prices = {x["code"]: x for x in board["prices"]}
    mentioned_codes = {x["code"] for x in board.get("mentioned_securities", board["mentions"])}
    lines = ["## 관심 업종 비교", "", "반도체·바이오·로봇·화장품·이차전지의 비교용 ETF입니다. ETF 수익률은 업종 지수 자체의 수익률과 다릅니다.",
             "전일 대비와 5거래일 대비는 정규장 수정종가로 계산합니다. 대표 종목은 업종별 4개의 지정 표본이며 시가총액 순위가 아닙니다.", "",
             "| 업종 | 비교 ETF | 관측일 | 종가(원) | 전일 대비 | 5거래일 대비 |", "|---|---|---|---:|---:|---:|"]
    for sector in board["sectors"]:
        etf = sector["etf"]
        row = prices.get(etf["code"], {})
        close = f"{row['close']:,.0f}" if row.get("close") is not None else "미확보"
        lines.append(f"| {sector['name']} | [{etf['name']}]({etf['official_url']}) | {row.get('date', '—')} | {close} | {pct(row.get('change_pct'))} | {pct(row.get('return_5d_pct'))} |")
    lines += ["", "### 업종 대표 종목", "", "종목명이 굵으면 수집한 기사 제목이나 확보한 본문에 한 번 이상 등장했습니다.", "",
              "| 업종 | 종목 | 관측일 | 종가(원) | 전일 대비 | 5거래일 대비 |", "|---|---|---|---:|---:|---:|"]
    for row in board["prices"]:
        if row.get("kind") == "etf" or row["group"] == "동적 발견":
            continue
        close = f"{row['close']:,.0f}" if row.get("close") is not None else "미확보"
        link = row.get("url", "https://finance.naver.com/item/main.naver?code=" + row["code"])
        label = news_stock_label(row["name"], row["code"], mentioned_codes)
        lines.append(f"| {row['group']} | [{label}]({link}) | {row.get('date', '—')} | {close} | {pct(row.get('change_pct'))} | {pct(row.get('return_5d_pct'))} |")
    lines += ["", "### 급등 종목 점검", "",
              f"초기 기준은 전일 정규장 종가 대비 +{board['surge_threshold_pct']}% 이상입니다. 지정 종목과 이번에 발견한 후보에서 요청 거래일 종가로 확인했습니다. 과거 시장 전체 급등 순위를 복원한 결과가 아닙니다.", ""]
    for row in board["surges"][:10]:
        label = news_stock_label(row["name"], row["code"], mentioned_codes)
        lines.append(f"- [{label}]({row['url']}) {row['date']} {pct(row['change_pct'])}")
    if not board["surges"]:
        lines += ["- 이번에 가격을 확보한 후보 중 기준에 해당하는 종목이 없습니다."]
    ranking = board["ranking"]
    stamp = datetime.fromisoformat(ranking["collected_at"]).astimezone(KST)
    lines += ["", f"**조회 시점 상승률 상위 목록** — 한투 API 조회 {stamp:%m-%d %H:%M} KST. 최소 거래량 10만 주 조건의 현재 응답이며 과거 정보 마감 시점의 순위로 사용하지 않습니다.", ""]
    for row in ranking["securities"][:10]:
        label = news_stock_label(row["name"], row["code"], mentioned_codes)
        lines.append(f"- {label}({row['code']}) {pct(row['current_change_pct'])}")
    if ranking["status"] != "collected":
        lines += [f"- 수집 실패 또는 키 미설정: {ranking['status']}. 지정 종목의 순위를 시장 전체 순위로 대체하지 않았습니다."]
    lines += ["", "### 수집 뉴스의 주요 종목", "", "정보창 안의 기사 제목과 확보한 본문에서 종목명을 찾았습니다. 제목이나 본문에 의견 출처로 표시된 증권사는 집계에서 제외하며, 같은 기사에서는 한 번만 셉니다.", "",
              "| 종목 | 기사 수 | 매체 수 | 예시 기사 |", "|---|---:|---:|---|"]
    for row in board["mentions"]:
        example = row["articles"][0]
        label = news_stock_label(row["name"], row["code"], mentioned_codes)
        lines.append(f"| {label} | {row['article_count']} | {row['publisher_count']} | [{cell(example['title'])}]({example['url']}) |")
    lines += ["", f"가격 수집 상태: {board['status']}. 종목명 탐색 대상 {board['master_count']}개 · 종목 목록 실패 {len(board['master_errors'])}건.", ""]
    return lines
