"""Market facts from the cutoff snapshot and source-linked Korean reading notes."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Literal

import httpx
from pydantic import BaseModel, ConfigDict, Field

from research_automation.collectors.market_snapshot import MARKET_YIELD, WTI
from research_automation.llm.audit import write_json
from research_automation.llm.llama_cpp import LlamaCppClient

MARKETS = ("^GSPC", "^IXIC", "^DJI", "^SOX")
RATES = ("DFEDTARU", "DGS2", "DGS3", "DGS5", "DGS10", "DGS30")
RATE_RISE = re.compile(r"(?:금리|수익률|할인율).{0,12}?(?:상승|인상|오르|오른|올라|높아지|높은 수준)")
RATE_SENSITIVE_ASSET = re.compile(r"기술주|성장주|소비재|내구재|나스닥|테크주")
POSITIVE_EFFECT = re.compile(r"긍정적|수혜|호재|유리|(?:주가|수요|수익성).{0,10}(?:개선|상승|증가)")
CLAUSE_BOUNDARY = re.compile(r"(?<=[.!?。])\s+|[;\n]|(?:지만|으나|반면|다만|그러나)[,\s]+")


def unsupported_ppi_component_claim(reading: str, facts: str) -> bool:
    """Aggregate producer-price readings do not establish which input component moved."""
    return bool(re.search(r"PPI|생산자물가", facts, re.I)
                and not re.search(r"원자재|원재료|에너지 가격|상품 가격", facts)
                and re.search(r"(?:원자재|원재료|에너지)\s*가격.{0,12}(?:상승|하락).{0,18}(?:지속|나타내|보여|확인|반영|이어)", reading))


INFLATION_SERIES = re.compile(r"(?P<core>근원\s*)?(?P<series>CPI|PPI|소비자물가|생산자물가)", re.I)
FORECAST_COMPARISON = re.compile(r"예상(?:치)?(?:과|와|에)\s*(?:동일|일치|부합)|예상(?:치)?보다\s*(?:높|낮)|예상(?:치)?를?\s*(?:상회|하회)")


def unsupported_inflation_comparison(text: str, observations: list[dict]) -> bool:
    """Compare asserted inflation surprises with the specific cited headline or core series."""
    values = {}
    for row in observations:
        match = INFLATION_SERIES.search(row.get("label", ""))
        actual = re.search(r"실제\s*([+-]?\d+(?:\.\d+)?)%", row["fact"])
        forecast = re.search(r"예상\s*([+-]?\d+(?:\.\d+)?)%", row["fact"])
        if match and actual and forecast:
            series = "CPI" if match["series"].upper() in {"CPI", "소비자물가"} else "PPI"
            difference = float(actual[1]) - float(forecast[1])
            values.setdefault((bool(match["core"]), series), set()).add((difference > 0) - (difference < 0))
    for clause in CLAUSE_BOUNDARY.split(text):
        for comparison in FORECAST_COMPARISON.finditer(clause):
            if re.search(r"(?:라면|다면|경우|가능성)", clause[comparison.end():]):
                continue
            mentions = list(INFLATION_SERIES.finditer(clause[:comparison.start()]))
            if not mentions:
                continue
            # A conjunction makes the comparison apply to both named series.
            if len(mentions) > 1 and not re.search(r"과|와|및", clause[mentions[-2].end():mentions[-1].start()]):
                mentions = mentions[-1:]
            direction = 1 if re.search(r"높|상회", comparison[0]) else -1 if re.search(r"낮|하회", comparison[0]) else 0
            for mention in mentions:
                series = "CPI" if mention["series"].upper() in {"CPI", "소비자물가"} else "PPI"
                if direction not in values.get((bool(mention["core"]), series), set()):
                    return True
    return False


def unsupported_rate_tailwind(text: str) -> bool:
    """Flag a rise in rates presented as the direct source of a sector benefit."""
    for clause in CLAUSE_BOUNDARY.split(text):
        rate = RATE_RISE.search(clause)
        if not rate:
            continue
        consequence = clause[rate.end():]
        benefit = POSITIVE_EFFECT.search(consequence)
        asset = RATE_SENSITIVE_ASSET.search(consequence)
        if not benefit or not asset or asset.start() > benefit.end():
            continue
        condition = consequence[:asset.start()]
        if re.search(r"별개|무관|상관없이|에도\s*불구|음에도|(?:가능성|우려|압력|폭|속도|세).{0,10}"
                     r"(?:낮아지|줄|완화|둔화|약해지|감소|진정|멈추)", condition):
            continue
        if re.search(r"(?:아니|없|어렵|제한|상쇄)", consequence[benefit.end():benefit.end() + 28]):
            continue
        if re.search(r"(?:실적|이익|수요|소비|성장).{0,8}(?:개선|증가|강세|회복).{0,4}(?:하면|할 경우|이어지면)",
                     consequence[:benefit.start()]):
            continue
        return True
    return False


class MacroReading(BaseModel):
    model_config = ConfigDict(extra="forbid")
    evidence_ids: list[str] = Field(min_length=1, max_length=3)
    reading: str = Field(min_length=12, max_length=200)
    watch: str = Field(min_length=12, max_length=200)


class MacroReadings(BaseModel):
    model_config = ConfigDict(extra="forbid")
    items: list[MacroReading] = Field(max_length=2)


class MacroVerdict(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: int
    verdict: Literal["supported", "unsupported"]
    watch_verdict: Literal["supported", "unsupported"]


class MacroReview(BaseModel):
    model_config = ConfigDict(extra="forbid")
    items: list[MacroVerdict] = Field(max_length=2)


def macro_snapshot(market: dict, session_date: str) -> dict:
    rows = {row["symbol"]: row for row in market["series"]
            if row["status"] == "ok"
            and not str(row.get("availability", "")).startswith("reference_only")}
    stocks = [rows[symbol] for symbol in MARKETS if symbol in rows]
    dates = [row["date"] for row in stocks]
    stock_date = max(dates, default=None)
    rates = [rows[symbol] for symbol in RATES if symbol in rows]
    spread = None
    if {"DGS3", "DGS10"} <= rows.keys() and rows["DGS3"]["date"] == rows["DGS10"]["date"]:
        spread = {"date": rows["DGS10"]["date"],
                  "bp": round((rows["DGS10"]["close"] - rows["DGS3"]["close"]) * 100, 1)}
    return {"session_date": session_date, "stock_date": stock_date,
            "stocks": [row for row in stocks if row["date"] == stock_date], "rates": rates,
            "cross_assets": [rows[symbol] for symbol in (MARKET_YIELD, WTI) if symbol in rows],
            "spread": spread, "available_symbols": sorted(rows)}


def macro_observations(snapshot: dict) -> dict[str, str]:
    day = snapshot["session_date"]
    rates = {row["symbol"]: row for row in snapshot["rates"] if row["date"] == day}
    notes = {}
    short, long = rates.get("DGS3"), rates.get("DGS10")
    if short and long and short.get("previous_date") and short["previous_date"] == long.get("previous_date"):
        short_bp, long_bp = short.get("change_bp"), long.get("change_bp")
        if short_bp is not None and long_bp is not None:
            shift = round(long_bp - short_bp, 1)
            if abs(shift) >= 1 and snapshot["spread"] is not None:
                current = snapshot["spread"]["bp"]
                previous = round(current - shift, 1)
                sources = f"[관측값]({long['url']})" if long["url"] == short["url"] else (
                    f"[10년물]({long['url']}) · [3년물]({short['url']})"
                )
                notes["term_spread"] = (
                    f"**장단기 금리차** 10년물−3년물 금리차는 {short['previous_date']}의 {previous:+g}bp에서 "
                    f"{day} {current:+g}bp로 {abs(shift):g}bp {'확대' if shift > 0 else '축소'}됐습니다. "
                    f"같은 기간 10년물은 {long_bp:+g}bp, 3년물은 {short_bp:+g}bp 움직였습니다. {sources}"
                )
    policy = rates.get("DFEDTARU")
    if policy and policy.get("change_bp") and policy.get("previous_date"):
        previous = policy["close"] - policy["change_bp"] / 100
        notes["policy_target"] = (
            f"**연방기금 목표 범위 상단** {policy['previous_date']} {previous:.2f}%에서 "
            f"{day} {policy['close']:.2f}%로 {policy['change_bp']:+g}bp 변했습니다. "
            f"[관측값]({policy['url']})"
        )
    return notes


def bea_news_observations(articles: list[dict]) -> list[dict]:
    """Use the published BEA release text when the economic-calendar provider has no values."""
    measurements = {}
    for article in articles:
        url = article["url"]
        if article.get("source_kind") != "official" or not url.startswith("https://www.bea.gov/news/"):
            continue
        body = article.get("article_body") or ""
        if "/personal-income-and-outlays-" in url:
            match = re.search(
                r"From the same month one year ago,[^.]+(?:\d+\.\d+)[^.]+percent\s*\.\s*"
                r"Excluding food and energy,[^.]+(?:\d+\.\d+)[^.]+percent[^.]*\.", body, re.I)
            label = "미국 PCE·근원 PCE (전년 대비)"
        elif "/gdp-" in url or "/gross-domestic-product-" in url:
            match = re.search(r"Real gross domestic product \(GDP\) (?:increased|decreased) at an annual rate of "
                              r"\d+(?:\.\d+)? percent[^.]{0,210}?(?=, according to|\.)", body, re.I)
            label = "미국 GDP 성장률 (전기 대비 연율)"
        else:
            continue
        if match:
            fact = match[0]
            if label.startswith("미국 GDP"):
                previous = re.search(r"In the \w+ quarter, real GDP (?:increased|decreased) \d+(?:\.\d+)? percent\.",
                                     body[match.end():match.end() + 300])
                if previous:
                    fact += ". " + previous[0]
            measurements.setdefault(label, {"label": label, "url": url,
                                            "fact": f"{label}: {fact}"})
    return list(measurements.values())


def analyze_macro(client: LlamaCppClient, snapshot: dict, directory: Path, releases: list[dict],
                  *, recent_sources: list[dict] | None = None) -> dict:
    day = snapshot["session_date"]
    evidence = {}
    for row in [*snapshot["stocks"], *snapshot["rates"], *snapshot["cross_assets"]]:
        if row["date"] != day:
            continue
        unit = "%" if row["symbol"] in (*RATES, MARKET_YIELD) else " USD/bbl" if row["symbol"] == WTI else "p"
        value = f"{row['name']} {row['close']:g}{unit}"
        if row.get("change_bp") is not None:
            value += f", 직전 관측 대비 {row['change_bp']:+g}bp"
        elif row.get("change_pct") is not None:
            change = row["change_pct"]
            direction = "상승" if change > 0 else "하락" if change < 0 else "보합"
            value += f", 직전 관측 대비 {direction} ({change:+.2f}%)"
        evidence[row["symbol"]] = {"fact": f"{day} {value}", "url": row.get("url"), "label": row["name"],
                                   "symbol": row["symbol"],
                                   "mention": re.sub(r"^미국\s+", "", row["name"]), "direction": row.get("change_pct")}
    for key, note in macro_observations(snapshot).items():
        url = evidence["DGS10" if key == "term_spread" else "DFEDTARU"]["url"]
        evidence[key] = {"fact": note.split(" [", 1)[0].replace("**", ""), "url": url, "symbol": key,
                         "label": "금리 변화", "mention": "금리차" if key == "term_spread" else "연방기금 목표 범위"}
    releases = [row for row in releases if row.get("country") in {"미국", "United States", "US"}
                and row.get("importance", 0) >= 2 and row.get("actual") is not None]
    current_sources = (recent_sources or [])[:2]
    for index, row in enumerate(current_sources, 1):
        evidence[f"current_news{index}"] = {"fact": row["fact"], "url": row["url"], "label": row["label"],
                                           "release": True, "current_news": True}
    for index, row in enumerate(releases[:4 - len(current_sources)], 1):
        fact = f"{row['name']} 실제 {row['actual']}"
        for key, label in (("forecast", "예상"), ("previous", "이전")):
            if row.get(key) is not None:
                fact += f", {label} {row[key]}"
        if row.get("scheduled_at"):
            fact += f" ({row['scheduled_at'][:10]} 발표, 한국시간)"
        evidence[f"release{index}"] = {"fact": fact, "url": row.get("url"), "label": row["name"],
                                        "release": True}
    evidence = {str(index): row for index, row in enumerate(evidence.values(), 1)}
    growth = next((key for key, row in evidence.items() if row.get("release") and "GDP 성장률" in row["label"]), None)
    inflation = next((key for key, row in evidence.items() if row.get("release") and "근원 PCE" in row["label"]), None)
    focus = {growth, inflation} if growth and inflation else set()
    result = {"status": "no_eligible_observations", "analysis": [], "rejected": []}
    if evidence:
        try:
            if focus:
                keep = {"DGS2", "DGS3", "DGS10", "term_spread"}
                evidence = {key: row for key, row in evidence.items()
                            if row.get("release") or row.get("symbol") in keep}
            focus_prompt = (
                f"첫 해석에서는 성장률({growth})과 근원 물가({inflation})의 실제 수치를 함께 보고, 이전 값이 있을 때 비교한 뒤 "
                "금리 판단에 어떤 의미인지 조건부로 쓰세요. evidence_ids에 이 두 근거 번호를 포함하세요. "
            ) if focus else ""
            draft = client.generate_json(
                "당일 미국시장을 해석하는 한국어 매크로 애널리스트입니다. 입력은 관측된 자료입니다. "
                "오늘 발표된 지표·당일 자산 변동의 조합에서 실제로 눈에 띄는 점을 우선 작성하세요. "
                "이전 발표를 인용할 때는 당시 발표와 오늘 시장 움직임을 구분하고, 오늘 새로운 발표가 있는 경우 이를 우선 고려하세요. "
                "지수 수치만 보고 기업 실적 개선이나 경기 회복을 상승 원인으로 해석하지 마세요. "
                "reading에는 관측치를 함께 보면 무엇이 두드러지는지 쓰세요. 관측치와 해석을 구분하고 "
                "일반적인 금리 개념 설명이나 표의 단순 반복을 피하세요. watch에는 해당 흐름이 이어질 경우 "
                "영향을 받을 자산·업종과 그 판단을 확인하려면 어떤 구체적인 지표를 봐야 하는지 조건부로 쓰세요. "
                f"{focus_prompt}"
                "최근 발표 지표를 인용해 조건부 해석을 쓸 수 있습니다. 당일 금리 변동의 원인이나 실제 시장 기대가 "
                "바뀌었다고 단정하지 마세요. 물가의 헤드라인과 근원, 전월비와 전년비, 예상치와 이전치를 각각 구분하세요. "
                "예상보다 높다거나 예상과 같다는 표현은 해당 지표의 실제와 예상 숫자를 비교한 뒤 정확한 지표명을 명시하세요. "
                "watch의 관측 사실도 evidence_ids에 포함하세요. 가격지수 수준이 높아도 이전보다 낮으면 둔화로 설명하세요. "
                "금리 상승을 기술주나 소비재의 직접 호재로 해석하지 마세요. 실적 개선이나 소비 수요처럼 다른 경로를 "
                "함께 언급할 때는 금리 자체의 부담과 구분하세요. 방향 근거가 부족하면 확인할 지표만 적으세요. "
                "reading과 watch는 각각 문장부호로 끝나는 완전한 문장으로 작성하세요. "
                "evidence_ids에는 입력에서 실제 사용한 숫자 문자열 키만 그대로 넣으세요. "
                "금리차를 설명하면 금리차 변화를 직접 적은 항목의 키를 포함하세요. 숫자를 쓰면 해당 근거의 수치와 비교 기준을 "
                "그대로 보존하세요. 자료가 부족하면 항목을 쓰지 마세요.",
                json.dumps({key: row["fact"] for key, row in sorted(evidence.items(), key=lambda item: not item[1].get("release"))},
                           ensure_ascii=False),
                MacroReadings, "macro_analysis", "macro-analysis-v7", max_output_tokens=650,
            )
            result["audit_path"] = str(client.last_audit_path)
            candidates = []
            for item in draft.parsed.items:
                mentioned = [key for key, row in evidence.items() if row.get("mention") and row["mention"] in item.reading]
                ids = list(dict.fromkeys([*item.evidence_ids, *mentioned]))
                text = f"{item.reading} {item.watch}"
                facts = " ".join(evidence[key]["fact"] for key in ids if key in evidence)
                numbers = r"\d+(?:[.,]\d+)*"
                reason = None
                if not item.reading.rstrip().endswith((".", "!", "?", "。")):
                    reason = "incomplete_reading"
                elif not all(key in evidence for key in ids):
                    reason = "unknown_evidence_id"
                elif not set(re.findall(numbers, text)) <= set(re.findall(numbers, facts)):
                    reason = "number_not_in_evidence"
                elif (re.search(r"[\[\]<>\n]", text)
                      or not re.search(r"면|경우|가능성|확인|점검|살펴|주목", item.watch)):
                    reason = "unsupported_framing"
                elif focus and not focus.intersection(ids):
                    reason = "recent_macro_data_not_cited"
                elif unsupported_inflation_comparison(item.reading, [evidence[key] for key in ids]):
                    reason = "inflation_forecast_comparison_mismatch"
                elif unsupported_ppi_component_claim(item.reading, facts):
                    reason = "aggregate_ppi_does_not_identify_component"
                elif unsupported_rate_tailwind(item.reading):
                    reason = "unsupported_rate_tailwind"
                elif group_move := re.search(r"(?:모두|동반)\s*(상승|하락)", item.reading):
                    changes = [evidence[key]["direction"] for key in ids if evidence[key].get("direction") is not None]
                    if changes and any((change > 0 if group_move[1] == "하락" else change < 0) for change in changes):
                        reason = "contradicted_market_direction"
                if reason:
                    result["rejected"].append({**item.model_dump(), "reason": reason})
                    continue
                refs = list({evidence[key]["url"]: evidence[key]["label"] for key in ids
                             if evidence[key]["url"] and evidence[key]["url"].startswith("https://")}.items())
                watch = item.watch
                if unsupported_inflation_comparison(watch, [evidence[key] for key in ids]):
                    result["rejected"].append({**item.model_dump(), "reason": "inflation_forecast_comparison_mismatch_in_watch"})
                    watch = ""
                elif unsupported_rate_tailwind(watch):
                    result["rejected"].append({**item.model_dump(), "reason": "unsupported_rate_tailwind_in_watch"})
                    watch = ""
                elif not watch.rstrip().endswith((".", "!", "?", "。")):
                    result["rejected"].append({**item.model_dump(), "reason": "incomplete_watch"})
                    watch = ""
                candidates.append({**item.model_dump(), "evidence_ids": ids, "sources": refs, "watch": watch})
            if candidates:
                previous = client.use_base_model()
                try:
                    review = client.generate_json(
                        "Judge the reading and watch point separately. Allow a plausible conditional policy "
                        "or yield interpretation supported by cited growth and inflation data. Reject incorrect directions, "
                        "a proven cause or actual investor expectations claimed without evidence. Compare each CPI/PPI series separately: "
                        "headline and core, monthly and annual, actual versus forecast and previous. Do not accept a joint "
                        "inflation comparison if one indicator was not cited or disagrees. Reject unsupported explanations "
                        "presented even tentatively when the corresponding indicator is absent. Mark watch_verdict unsupported "
                        "if it claims an asset effect without a plausible channel or reverses the effect of higher discount rates "
                        "on long-duration assets without explaining an offset. A metric to check may pass without a forecast. "
                        "If a watch point is empty, mark only watch_verdict unsupported and still review the reading. "
                        "Return verdict for the reading and watch_verdict for its watch point per id.",
                        json.dumps([{"id": index, "reading": item["reading"], "watch": item["watch"],
                                     "observations": [evidence[key]["fact"] for key in item["evidence_ids"]]}
                                    for index, item in enumerate(candidates, 1)], ensure_ascii=False),
                        MacroReview, "macro_review", "macro-review-v5", max_output_tokens=260,
                    )
                    result["review_audit_path"] = str(client.last_audit_path)
                    for index, item in enumerate(candidates, 1):
                        verdicts = [row for row in review.parsed.items if row.id == index]
                        if len(verdicts) == 1 and verdicts[0].verdict == "supported":
                            watch = item["watch"] if verdicts[0].watch_verdict == "supported" else ""
                            result["analysis"].append({**item, "watch": watch})
                            if item["watch"] and not watch:
                                result["rejected"].append({**item, "reason": "watch_not_supported"})
                        else:
                            result["rejected"].append({**item, "reason": "not_supported_in_source_review"})
                finally:
                    client.restore_adapters(previous)
            result["status"] = "selected" if result["analysis"] else "no_supported_analysis"
        except (httpx.HTTPError, ValueError, KeyError, RuntimeError, TypeError) as error:
            result.update(status="model_unavailable", error=type(error).__name__)
    result["observations"] = evidence
    write_json(directory / "macro_topics.json", result)
    return result


def render_macro(snapshot: dict, analysis: dict) -> list[str]:
    lines = ["## 미국 시장 한눈에 보기", ""]
    stock_date = snapshot["stock_date"]
    if stock_date:
        changes = ", ".join(f"{row['name']} {row['change_pct']:+.2f}%"
                            for row in snapshot["stocks"] if row.get("change_pct") is not None)
        if changes:
            label = "세션 등락률" if stock_date == snapshot["session_date"] else "직전 확인 세션 등락률"
            lines.append(f"- **{label} ({stock_date})** {changes}")
    for row in snapshot.get("cross_assets", []):
        if row["symbol"] == MARKET_YIELD:
            change = f", 직전 관측 대비 {row['change_bp']:+g}bp" if row.get("change_bp") is not None else ""
            level = f"{row['close']:.3f}%"
        else:
            change = f", 직전 관측 대비 {row['change_pct']:+.2f}%" if row.get("change_pct") is not None else ""
            level = f"{row['close']:.2f} USD/bbl"
        lines.append(f"- **{row['name']}** {level} ({row['date']}{change}). [{row['provider']}]({row['url']})")
    for row in snapshot["rates"]:
        change = (f", {row['previous_date']} 대비 {row['change_bp']:+g}bp"
                  if row.get("change_bp") is not None and row.get("previous_date") else "")
        lines.append(f"- **{row['name']}** {row['close']:.2f}% ({row['date']}{change}). [{row.get('provider', 'FRED')}]({row['url']})")
    if snapshot["spread"] is not None:
        spread = snapshot["spread"]
        lines.append(f"- **10년물 − 3년물** {spread['bp']:+g}bp ({spread['date']} 동일 관측일).")
    if len(lines) == 2:
        lines.append("정보 마감 전에 확인할 수 있는 지수 등락률과 금리 관측값이 부족합니다.")
    lines.extend(f"- {note}" for note in macro_observations(snapshot).values())
    if analysis.get("analysis"):
        lines += ["", "### 시장 해석과 확인할 점", ""]
        for item in analysis["analysis"]:
            refs = " ".join(f"[{label}]({url})" for url, label in item["sources"])
            lines.append(f"- **해석** {item['reading']} {refs}".rstrip())
            if item["watch"]:
                lines.append(f"  **확인할 점** {item['watch']}")
    return lines + [""]
