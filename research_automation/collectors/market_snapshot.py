"""Public supplementary daily series, never substitute ETFs or invent missing levels."""
from __future__ import annotations

import json
import math
import xml.etree.ElementTree as ET
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from urllib.parse import quote
from zoneinfo import ZoneInfo

import httpx

from research_automation.collectors.rates import collect_rates
from research_automation.llm.audit import write_json

EQUITY_INDICES = {"^GSPC", "^IXIC", "^DJI", "^SOX", "^KS11", "^KQ11"}
MARKET_YIELD = "^TNX"
WTI = "CL=F"
SYMBOLS = {
    "us": [("S&P 500", "^GSPC", "points"), ("나스닥 종합", "^IXIC", "points"),
           ("다우존스", "^DJI", "points"), ("필라델피아 반도체", "^SOX", "points"),
           ("달러인덱스", "DX-Y.NYB", "points"), ("원/달러", "KRW=X", "KRW/USD"),
           ("미국 10년물 시장 시세", MARKET_YIELD, "%"), ("WTI 근월 연속선물", WTI, "USD/bbl")],
    "kr": [("코스피", "^KS11", "points"), ("코스닥", "^KQ11", "points"),
           ("원/달러", "KRW=X", "KRW/USD")],
}


# KRX and NYSE 2026 holiday schedules. NYSE also publishes the 2027 observed date.
CHRISTMAS_CLOSURES = {"kr": {date(2026, 12, 25)},
                     "us": {date(2026, 12, 25), date(2027, 12, 24), date(2028, 12, 25)}}


def session_closure(region: str, day: date) -> str | None:
    if day == date(2027, 1, 1):
        return "신정 휴장"
    # KRX year-end operating notice for 2026.
    if region == "kr" and day == date(2026, 12, 31):
        return "연말 휴장"
    if day in CHRISTMAS_CLOSURES[region]:
        return "성탄절 휴장"
    if day.weekday() >= 5:
        return "주말 휴장"
    return None


def us_close(day: date) -> datetime:
    thanksgiving = date(day.year, 11, 1)
    thanksgiving += timedelta(days=(3 - thanksgiving.weekday()) % 7 + 21)
    # NYSE 2026 holiday calendar: Christmas Eve is a 13:00 equity close.
    early = day in {thanksgiving + timedelta(days=1), date(2026, 12, 24)}
    return datetime.combine(day, time(13 if early else 16), ZoneInfo("America/New_York"))


def completed_rows(data: dict, symbol: str, cutoff: datetime, *, include_missing: bool = False) -> list[dict]:
    quote_data = data["indicators"]["quote"][0]
    rows = []
    for stamp, value in zip(data.get("timestamp", []), quote_data.get("close", [])):
        if value is None or not math.isfinite(value):
            if not include_missing:
                continue
            value = None
        observed = datetime.fromtimestamp(stamp, timezone.utc)
        if observed > cutoff:
            continue
        if symbol in {"^KS11", "^KQ11"}:
            day = observed.astimezone(ZoneInfo("Asia/Seoul")).date()
            available = datetime.combine(day, time(15, 30), ZoneInfo("Asia/Seoul"))
        elif symbol in {MARKET_YIELD, WTI}:
            eastern = ZoneInfo("America/New_York")
            day = observed.astimezone(eastern).date()
            available = datetime.combine(day, time(16 if symbol == MARKET_YIELD else 17), eastern)
        elif symbol in EQUITY_INDICES:
            day = observed.astimezone(ZoneInfo("America/New_York")).date()
            available = us_close(day)
        else:
            # FX/ICE daily bars can include quotes after a KRX cutoff. Use completed UTC days only.
            day = observed.date()
            available = datetime.combine(day + timedelta(days=1), time(), timezone.utc)
        if available <= cutoff:
            rows.append({"date": day.isoformat(), "close": float(value) if value is not None else None,
                         "estimated_available_at": available.isoformat()})
    return sorted(rows, key=lambda x: x["date"])


NAVER_INDEX_CODES = {"^KS11": "KOSPI", "^KQ11": "KOSDAQ"}
NAVER_INDEX_CHART = "https://fchart.stock.naver.com/sise.nhn"


def naver_index_rows(payload: str, symbol: str, cutoff: datetime) -> list[dict]:
    chart = ET.fromstring(payload).find(".//chartdata")
    if chart is None or chart.get("symbol") != NAVER_INDEX_CODES[symbol]:
        raise ValueError("Unexpected Naver index chart")
    rows = []
    for item in chart.findall("item"):
        parts = item.attrib["data"].split("|")
        day = datetime.strptime(parts[0], "%Y%m%d").date()
        available = datetime.combine(day, time(15, 30), ZoneInfo("Asia/Seoul"))
        value = float(parts[4])
        if available <= cutoff and math.isfinite(value) and value > 0:
            rows.append({"date": day.isoformat(), "close": value, "estimated_available_at": available.isoformat()})
    return sorted(rows, key=lambda row: row["date"])


def naver_index_record(client, symbol: str, cutoff: datetime, directory: Path) -> dict:
    response = client.get(NAVER_INDEX_CHART, params={"symbol": NAVER_INDEX_CODES[symbol],
                          "timeframe": "day", "count": 60, "requestType": 0})
    response.raise_for_status()
    (directory / f"{symbol[1:]}-naver.xml").write_bytes(response.content)
    rows = naver_index_rows(response.text, symbol, cutoff)
    if not rows:
        raise ValueError("No completed Naver index bars before cutoff")
    previous = rows[-2]["close"] if len(rows) > 1 else None
    return {"provider": "Naver Finance", "url": str(response.url), "status": "ok", **rows[-1],
            "change_pct": (rows[-1]["close"] / previous - 1) * 100 if previous else None,
            "status_note": "Yahoo 당일 종가 미제공 시 보조 출처 · 과거 시점의 원본 스냅샷 아님"}


def saved_yahoo_close(snapshots: Path, region: str, symbol: str, day: str,
                     cutoff: datetime) -> tuple[float, str] | None:
    for path in sorted((snapshots / day).glob(f"*/{region}/market/market.json"), reverse=True):
        try:
            saved = json.loads(path.read_text())
            if not datetime.fromisoformat(saved["cutoff"]) < cutoff:
                continue
            for row in saved["series"]:
                close = row.get("close")
                if (row.get("symbol") == symbol and row.get("date") == day
                        and row.get("provider") == "Yahoo Finance" and row.get("status") == "ok"
                        and isinstance(close, (int, float)) and math.isfinite(close) and close > 0):
                    return close, saved["cutoff"]
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return None


def collect_market(region: str, cutoff: datetime, directory: Path,
                   *, snapshots: Path | None = None) -> dict:
    directory.mkdir(parents=True, exist_ok=True)
    result = {"collected_at": datetime.now(timezone.utc).isoformat(), "cutoff": cutoff.isoformat(),
              "point_in_time_archive": False, "series": []}
    start = int((cutoff - timedelta(days=12)).timestamp())
    end = int((cutoff + timedelta(days=1)).timestamp())
    params = {"period1": start, "period2": end, "interval": "1d"}
    with httpx.Client(timeout=12, follow_redirects=True,
                      headers={"User-Agent": "ResearchClient/1.0"}) as client:
        for name, symbol, unit in SYMBOLS[region]:
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(symbol, safe='')}"
            record = {"name": name, "symbol": symbol, "unit": unit, "provider": "Yahoo Finance",
                      "url": f"https://finance.yahoo.com/quote/{quote(symbol, safe='')}/history/"}
            try:
                try:
                    response = client.get(url, params=params)
                except (httpx.ConnectError, httpx.ConnectTimeout):
                    response = client.get(url, params=params)
                response.raise_for_status()
                raw = response.json()
                write_json(directory / (symbol.replace("^", "") + ".json"), raw)
                rows = completed_rows(raw["chart"]["result"][0], symbol, cutoff, include_missing=True)
                last_index = next((index for index in range(len(rows) - 1, -1, -1)
                                   if rows[index]["close"] is not None), None)
                if last_index is None:
                    raise ValueError("No completed daily bars available before cutoff")
                last = rows[last_index]
                previous_row = rows[last_index - 1] if last_index > 0 else {}
                previous = previous_row.get("close")
                record.update(status="ok", **last,
                              change_pct=(last["close"] / previous - 1) * 100 if previous else None,
                              status_note="보조 데이터, 과거 시점의 원본 스냅샷 아님")
                if previous_row and previous is None:
                    day = previous_row["date"]
                    saved = (saved_yahoo_close(snapshots, region, symbol, day, cutoff)
                             if snapshots is not None and symbol in EQUITY_INDICES | {MARKET_YIELD} else None)
                    if saved:
                        previous, saved_cutoff = saved
                        record.update(change_pct=(last["close"] / previous - 1) * 100,
                                      previous_date=day, previous_close=previous,
                                      previous_close_snapshot_cutoff=saved_cutoff)
                        record["status_note"] += f" · {day} 종가는 이전 실행의 Yahoo 저장값"
                    else:
                        record["status_note"] += f" · {day} 종가 누락으로 직전 거래일 대비 미표시"
                if symbol == MARKET_YIELD and previous is not None:
                    record.update(change_pct=None, change_bp=round((last["close"] - previous) * 100, 1),
                                  previous_date=previous_row["date"])
            except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError) as exc:
                record.update(status="missing", error_type=type(exc).__name__)
            if (symbol in NAVER_INDEX_CODES and cutoff.astimezone(ZoneInfo("Asia/Seoul")).weekday() < 5
                    and record.get("date", "") < cutoff.astimezone(ZoneInfo("Asia/Seoul")).date().isoformat()):
                try:
                    alternative = naver_index_record(client, symbol, cutoff, directory)
                    if alternative["date"] > record.get("date", ""):
                        record.update(alternative)
                        record.pop("error_type", None)
                except (httpx.HTTPError, ValueError, IndexError, KeyError, ET.ParseError) as exc:
                    record["fallback_error_type"] = type(exc).__name__
            result["series"].append(record)
    result["series"].extend(collect_rates(cutoff, directory / "rates"))
    write_json(directory / "market.json", result)
    return result
