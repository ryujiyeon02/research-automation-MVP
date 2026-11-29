"""Independent deterministic briefing sections, with explicit coverage and cutoff limits."""
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from research_automation.collectors.calendar import collect_calendar
from research_automation.collectors.dart import collect_disclosures
from research_automation.collectors.flows import collect_flows
from research_automation.collectors.sector_board import collect_sector_board
from research_automation.credentials import brief_credentials
from research_automation.issues import scan_issues
from research_automation.llm.audit import write_json

KST = ZoneInfo("Asia/Seoul")


def collect_context(root: Path, region: str, cutoff: datetime, news: dict, market: dict, directory: Path) -> dict:
    config = json.loads((root / "config" / "brief_watchlist.json").read_text())
    watchlist = config["securities"]
    credentials = brief_credentials(root)
    context = {"region": region, "issues": scan_issues(news, market),
               "calendar": collect_calendar(cutoff, directory / "calendar")}
    if region == "kr":
        context["sector_board"] = collect_sector_board(credentials, config, cutoff, news, directory / "sectors")
        watchlist = watchlist + context["sector_board"]["dynamic_securities"]
        context["flows"] = collect_flows(credentials, watchlist, cutoff.date(), directory / "flows")
        context["dart"] = collect_disclosures(credentials["DART_API_KEY"], watchlist, cutoff, directory / "dart")
    write_json(directory / "context.json", context)
    return context


def safe_cell(value) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


def render_context(context: dict) -> list[str]:
    lines = []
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
            lines.append(f"| {safe_cell(stock['name'])} | {flows['date']} | " + " | ".join(values) + f" | {stock['status']} |")
        lines += ["", f"수집 상태: {flows['status']}. 빈 응답은 순매수 0으로 바꾸지 않습니다.", ""]
    if "dart" in context:
        dart = context["dart"]
        lines += ["## DART 공시 점검", "", "5개 관심 업종의 대표 종목·뉴스 언급·상승률 상위 후보와 주요사항·증자·실적·계약 등의 제목을 선별했습니다.",
                  "접수 시각을 확인한 공시만 24시간 정보창에 포함합니다. 공시 제목은 자동 매매 판단이 아닙니다.", ""]
        for row in dart.get("filings", [])[:15]:
            when = datetime.fromisoformat(row["received_at"]).astimezone(KST)
            original = " · 원문 내려받음" if row.get("original_status") == "downloaded" else " · 원문 미수집"
            lines.append(f"- {when:%m-%d %H:%M} [{safe_cell(row['corp_name'])} — {safe_cell(row['report_nm'])}]({row['url']}){original}")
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
    issues = context.get("issues", {})
    lines += ["## 그밖의 주요 이슈 탐색", "", "시간창 안의 RSS 제목을 주제별로 최대 2건씩 표시합니다. 제목 분류이며 본문 검증·인과 판단은 아닙니다.", ""]
    for topic, articles in issues.get("topics", {}).items():
        lines.append(f"**{topic}**")
        if not articles:
            lines.append("- 해당 키워드로 확보한 기사가 없습니다.")
        for x in articles:
            when = datetime.fromisoformat(x["published_at"]).astimezone(KST)
            lines.append(f"- {when:%m-%d %H:%M} [{safe_cell(x['title'])}]({x['url']}) ({x['publisher']})")
        lines.append("")
    for x in issues.get("market_alerts", []):
        lines.append(f"- 변동 점검: [{x['name']}]({x['url']}) {x['date']} {x['change_pct']:+.2f}% (초기 알림 기준 ±{x['threshold_pct']}%). 원인 설명을 자동으로 붙이지 않았습니다.")
    return lines + [""]
