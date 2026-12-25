"""Independent deterministic briefing sections, with explicit coverage and cutoff limits."""
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from research_automation.collectors.calendar import collect_calendar
from research_automation.collectors.dart import collect_disclosures, is_earnings_release
from research_automation.collectors.earnings_calendar import collect_earnings
from research_automation.collectors.flows import collect_flows
from research_automation.collectors.market_snapshot import session_closure
from research_automation.collectors.sector_board import collect_sector_board
from research_automation.credentials import brief_credentials
from research_automation.issues import scan_issues
from research_automation.llm.audit import write_json
from research_automation.sector_render import news_stock_label

KST = ZoneInfo("Asia/Seoul")


def collect_context(root: Path, region: str, cutoff: datetime, news: dict, market: dict, directory: Path) -> dict:
    config = json.loads((root / "config" / "brief_watchlist.json").read_text())
    watchlist = config["securities"]
    credentials = brief_credentials(root)
    context = {"region": region, "issues": scan_issues(news, market),
               "calendar": collect_calendar(cutoff, directory / "calendar")}
    context["earnings"] = collect_earnings(region, cutoff, directory / "earnings",
                                           dart_key=credentials["DART_API_KEY"])
    if region == "kr":
        if session_closure(region, cutoff.date()) is None:
            context["sector_board"] = collect_sector_board(credentials, config, cutoff, news, directory / "sectors")
            watchlist = watchlist + context["sector_board"]["dynamic_securities"]
            context["flows"] = collect_flows(credentials, watchlist, cutoff.date(), directory / "flows")
        context["dart"] = collect_disclosures(credentials["DART_API_KEY"], watchlist, cutoff, directory / "dart")
    write_json(directory / "context.json", context)
    return context


def safe_cell(value) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


def render_earnings(earnings: dict) -> list[str]:
    korean = earnings["region"] == "kr"
    lines = ["### 기업 실적 발표 예정 (Upcoming Earnings)", ""]
    if korean:
        lines += [("최근 14일의 DART 결산실적공시 예고 원문에서 오늘부터 14일 뒤까지의 날짜를 찾습니다. "
                   "기업 공시 일정은 변경될 수 있습니다."), ""]
        header = ["| 예정일(KST) | 종목 | 확인 수준 | 출처 |", "|---|---|---|---|"]
    else:
        lines += [("Nasdaq의 추정 일정입니다. 오늘부터 14일 뒤까지 미국 동부시간(ET) 기준입니다. "
                   "하루 최대 2개 종목을 시가총액 순으로 표시합니다. EPS는 발표 전 시장 예상치입니다."), ""]
        header = ["| 예정일(ET) | 종목 | 발표 구분(ET) | 예상 EPS | 출처 |", "|---|---|---|---:|---|"]
    events = earnings["events"]
    if events:
        lines += header
        selected = events[:25]
        if not korean:
            each_day = {}
            for event in events:
                each_day.setdefault(event["date"], []).append(event)
            selected = [item for rows in each_day.values() for item in rows[:2]]
        for event in selected:
            ticker = f" ({event['symbol']})" if event["symbol"] else ""
            name = safe_cell(event["name"] + ticker)
            source = f"[{event['provider']}]({event['url']})"
            if korean:
                lines.append(f"| {event['date']} | {name} | 기업 공시 예고 | {source} |")
            else:
                eps = event["eps_forecast"] or "—"
                lines.append(f"| {event['date']} | {name} | {event['session']} | {eps} | {source} |")
        lines += ["", f"일정 {len(events)}건 확보 · 표에 {len(selected)}건 표시."]
    else:
        message = ("조회 범위에서 확인된 실적 발표 예정이 없습니다." if earnings["status"] == "collected"
                   else "조회가 불완전해 실적 발표 일정을 확인하지 못했습니다.")
        lines.append(message)
    if earnings["status"] == "partial":
        lines.append(f"일부 자료만 수집했습니다. 실패 {len(earnings['errors'])}건 · 수집 제한 도달 {earnings['coverage_truncated']}.")
    if earnings.get("collected_at"):
        stamp = datetime.fromisoformat(earnings["collected_at"]).astimezone(KST)
        lines += ["", f"일정 조회 시각 {stamp:%Y-%m-%d %H:%M} KST. 당일 일정은 이미 발표됐을 수 있습니다."]
    return lines + [""]


def render_context(context: dict, *, show_discovery: bool = True) -> list[str]:
    lines = []
    board = context.get("sector_board", {})
    mentioned_codes = {x["code"] for x in board.get("mentioned_securities", board.get("mentions", []))}
    if "sector_commentary" in context:
        from research_automation.sector_render import render_sector_commentary
        lines += render_sector_commentary(context["sector_commentary"])
    if "sector_board" in context:
        from research_automation.sector_render import render_sector_board
        lines += render_sector_board(context["sector_board"])
    if "flows" in context:
        flows = context["flows"]
        lines += ["## 관심 종목 수급", "", f"메리츠 API 일별 순매수. 지정 업종 대표 종목과 동적으로 발견한 종목 {len(flows.get('securities', []))}개입니다. 시장 전체 수급이 아닙니다.",
                  "원자료 백만원을 100으로 나누어 억원으로 표시합니다. +는 순매수, -는 순매도입니다.",
                  "수집 시점의 일별 자료이며 오후 4시 당시 공개되었던 값인지 보증하지 않습니다.", "",
                  "| 종목 | 기준일 | 개인(억원) | 외국인(억원) | 기관(억원) | 상태 |",
                  "|---|---|---:|---:|---:|---|"]
        for stock in flows.get("securities", []):
            obs = {x["variable_id"].rsplit(":", 1)[-1]: x for x in stock.get("observations", [])
                   if x["observation_date"] == flows["date"]}
            values = []
            for field in ("prsn_ntby_tr_pbmn", "frgn_ntby_tr_pbmn", "orgn_ntby_tr_pbmn"):
                observation = obs.get(field)
                values.append(f"{observation['value'] / 100:+,.2f}" if observation and observation["value"] is not None else "미확보")
            label = news_stock_label(stock["name"], stock.get("code", ""), mentioned_codes)
            lines.append(f"| {label} | {flows['date']} | " + " | ".join(values) + f" | {stock['status']} |")
        lines += ["", f"수집 상태: {flows['status']}. 빈 응답은 순매수 0으로 바꾸지 않습니다.", ""]
    if "dart" in context:
        dart = context["dart"]
        releases = [row for row in dart.get("filings", []) if is_earnings_release(row["report_nm"])]
        lines += ["## 발표된 한국 기업 실적", "",
                  "브리핑 정보창 안에 접수 시각을 확인한 코스피·코스닥 영업실적 공시입니다.", ""]
        if releases:
            lines += ["| 접수 시각(KST) | 종목 | 공시 원문 |", "|---|---|---|"]
            for row in sorted(releases, key=lambda x: x["received_at"], reverse=True):
                stamp = datetime.fromisoformat(row["received_at"]).astimezone(KST)
                label = news_stock_label(row["corp_name"], row.get("stock_code", ""), mentioned_codes)
                lines.append(f"| {stamp:%m-%d %H:%M} | {label} | [{safe_cell(row['report_nm'])}]({row['url']}) |")
        else:
            lines.append("정보창 안에 접수 시각까지 확인된 실적 공시가 없습니다."
                         if dart["status"] == "collected" else "DART 수집에서 실적 공시를 확인하지 못했습니다.")
        lines.append("")
        lines += ["## DART 공시 점검", "", "5개 관심 업종의 대표 종목·뉴스 언급·상승률 상위 후보와 주요사항·증자·실적·계약 등의 제목을 선별했습니다.",
                  "접수 시각을 확인한 공시만 24시간 정보창에 포함합니다. 공시 제목은 자동 매매 판단이 아닙니다.", ""]
        for row in dart.get("filings", [])[:15]:
            when = datetime.fromisoformat(row["received_at"]).astimezone(KST)
            original = {"downloaded": "원문 내려받음", "failed": "원문 조회 실패"}.get(
                row.get("original_status"), "제목·접수 시각 확인")
            lines.append(f"- {when:%m-%d %H:%M} [{safe_cell(row['corp_name'])} — {safe_cell(row['report_nm'])}]({row['url']}) · {original}")
        if not dart.get("filings"):
            lines.append("- 접수 시각까지 확인해 정보창에 포함한 공시가 없습니다. 공시가 없다는 뜻은 아닙니다.")
        refs = dart.get("reference_filings", [])
        lines += ["", f"상태 {dart['status']}. 접수 시각 미확인 참고 {len(refs)}건 · 수집 제한 도달 {dart['coverage_truncated']} · 오류 {len(dart['errors'])}건."]
        if refs:
            lines += ["시간 미확인 공시(마감 전 자료로 사용하지 않음):"]
            lines += [f"- [{safe_cell(x['corp_name'])} — {safe_cell(x['report_nm'])}]({x['url']})" for x in refs[:5]]
        lines += ["", "### 공시 본문 핵심 항목", "", "중요·관심 공시 최대 5건에서 원문 표의 항목을 그대로 추출합니다. 원·백만원·비율·비교기간을 임의 변환하지 않습니다. 행 ID와 원문을 보존하며 주가 영향은 추론하지 않습니다.", ""]
        extracted = 0
        for row in dart.get("filings", []):
            facts = row.get("disclosure_facts")
            if not facts:
                continue
            extracted += 1
            lines += [f"**[{safe_cell(row['corp_name'])} — {safe_cell(row['report_nm'])}]({row['url']})**"]
            if "정정" in row["report_nm"]:
                lines += ["- 정정 공시입니다. 아래 항목만으로 정정 전후의 차이가 모두 확인됐다고 판단하지 않습니다."]
            if facts["units_as_reported"]:
                lines += ["- 문서 내 단위 표기(각 항목에 적힌 단위가 우선): " + safe_cell(" / ".join(facts["units_as_reported"]))]
            short_facts = [x for x in facts["facts"] if len(x["evidence_text"]) <= 450
                           and not any(w in x["cells"][0] for w in ("정정대상", "최초제출일", "관련공시"))]
            for fact in short_facts[:6]:
                lines += [f"- {safe_cell(fact['evidence_text'])} (`{safe_cell(fact['row_id'])}`)"]
                if fact.get("column_context"):
                    lines += ["  열·비교 기준: " + safe_cell(" / ".join(fact["column_context"]))]
            if not short_facts:
                lines += ["- 본문은 확보했지만 지정 항목의 표 행을 추출하지 못했습니다. 원문 확인이 필요합니다."]
            if any(len(x["evidence_text"]) > 450 for x in facts["facts"]):
                lines += ["- 긴 항목은 숫자·조건이 잘리지 않도록 본문 표시에 넣지 않고 원본 기록에 보존했습니다."]
            lines.append("")
        if not extracted:
            lines += ["- 이번 실행에서 본문 핵심 항목을 확보하지 못했습니다."]
        lines.append("")
    calendar = context.get("calendar", {})
    lines += ["## 앞으로의 경제 발표 일정", "", "향후 14일 미국·한국 일정입니다. 모두 한국 시간(KST)이며 발표된 실제 수치는 이 표에 사용하지 않습니다.",
              "Investing.com 일정과 BEA 공식 일정을 함께 확인합니다. 별점 2~3 일정 및 BEA를 우선 표시합니다.",
              "현재 조회한 일정이므로 과거 정보 마감 당시의 예정일과 일치한다고 보증할 수 없습니다.", "",
              "| 예정 시각(KST) | 국가 | 발표 | 출처 |", "|---|---|---|---|"]
    events = calendar.get("events", [])
    # Reserve room for high-impact announcements farther into the 14-day window.
    high = [x for x in events if x["importance"] >= 3][:26]
    medium = [x for x in events if x["importance"] == 2][:max(0, 30 - len(high))]
    shown = sorted(high + medium, key=lambda x: x["scheduled_at"]) or events[:20]
    for x in shown:
        when = datetime.fromisoformat(x["scheduled_at"]).astimezone(KST)
        lines.append(f"| {when:%m-%d %H:%M} | {x['country']} | {safe_cell(x['name'])} | [{x['provider']}]({x['url']}) |")
    lines += ["", f"총 {len(events)}건 확보 · 시간대 교차검사 {calendar.get('timezone_verified', False)} · 실패 출처 {len(calendar.get('errors', []))}개 · 수집 제한 도달 {calendar.get('coverage_truncated', False)}.",
              "일정은 변경될 수 있으며 공식기관 전체 일정을 모두 수집한 것은 아닙니다.", ""]
    if calendar.get("collected_at"):
        stamp = datetime.fromisoformat(calendar["collected_at"]).astimezone(KST)
        lines += [f"일정 조회 시각: {stamp:%Y-%m-%d %H:%M} KST. 표에는 최대 30건을 표시하고 전체 응답은 별도로 보존합니다.", ""]
    if "earnings" in context:
        lines += render_earnings(context["earnings"])
    issues = context.get("issues", {})
    if show_discovery:
        lines += ["## 그밖의 주요 이슈 탐색", "", "시간창 안의 RSS 제목을 주제별로 최대 2건씩 표시합니다. 제목 분류이며 본문 검증·인과 판단은 아닙니다.", ""]
        for topic, articles in issues.get("topics", {}).items():
            lines.append(f"**{topic}**")
            if not articles:
                lines.append("- 해당 키워드로 확보한 기사가 없습니다.")
            for x in articles:
                when = datetime.fromisoformat(x["published_at"]).astimezone(KST)
                lines.append(f"- {when:%m-%d %H:%M} [{safe_cell(x['title'])}]({x['url']}) ({x['publisher']})")
            lines.append("")
    elif issues.get("market_alerts"):
        lines += ["## 직전 거래일 지수 변동", ""]
    for x in issues.get("market_alerts", []):
        lines.append(f"- 변동 점검: [{x['name']}]({x['url']}) {x['date']} {x['change_pct']:+.2f}% (초기 알림 기준 ±{x['threshold_pct']}%). 원인 설명을 자동으로 붙이지 않았습니다.")
    return lines + [""]
