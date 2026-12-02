"""Collect company earnings dates with their source and confirmation level."""
from __future__ import annotations

import json
import re
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import httpx

from research_automation.collectors.dart import enrich_original, is_earnings_release
from research_automation.llm.audit import write_json

KST = ZoneInfo("Asia/Seoul")
ET = ZoneInfo("America/New_York")
HORIZON_DAYS = 14
NOTICE_LOOKBACK_DAYS = 14
NOTICE_PAGE_LIMIT = 20
NOTICE_DOCUMENT_LIMIT = 40
NASDAQ_API = "https://api.nasdaq.com/api/calendar/earnings"
NASDAQ_CALENDAR = "https://www.nasdaq.com/market-activity/earnings"
DART_LIST = "https://opendart.fss.or.kr/api/list.json"
SESSION_LABELS = {"time-pre-market": "장 시작 전", "time-after-hours": "장 마감 후"}
NOTICE_DATE = re.compile(r"(\d{4})\s*(?:[-./]|년)\s*(\d{1,2})\s*(?:[-./]|월)\s*(\d{1,2})(?!\d)")


def parse_nasdaq(payload: dict, report_day: date) -> list[dict]:
    if payload["status"]["rCode"] != 200:
        raise ValueError("Nasdaq returned an unsuccessful calendar status")
    data = payload["data"]
    if data is None:
        return []
    rows = data["rows"] or []
    if rows and datetime.strptime(data["asOf"], "%a, %b %d, %Y").date() != report_day:
        raise ValueError("Nasdaq returned a different calendar date")
    events = []
    for row in rows:
        symbol, name = row["symbol"].strip(), row["name"].strip()
        if not re.fullmatch(r"[A-Z0-9.\-]{1,12}", symbol) or not name:
            continue
        cap = re.sub(r"[\s,$]", "", str(row.get("marketCap") or ""))
        eps = str(row.get("epsForecast") or "").strip()
        events.append({
            "symbol": symbol, "name": name, "date": report_day.isoformat(),
            "timezone": "ET", "session": SESSION_LABELS.get(row.get("time"), "미정"),
            "eps_forecast": eps if re.fullmatch(r"\(?[-+]?\$?\d+(?:\.\d+)?\)?", eps) else None,
            "market_cap": int(cap) if cap.isdecimal() else 0,
            "quarter": str(row.get("fiscalQuarterEnding") or "—"),
            "confirmation": "provider_estimate", "provider": "Nasdaq", "url": NASDAQ_CALENDAR,
        })
    return events


def parse_notice_date(rows: list[dict]) -> date | None:
    dates = set()
    for row in rows:
        cells = row["cells"]
        if len(cells) < 2 or not re.search(r"실적(?:공시|발표)?예정일", re.sub(r"\s+", "", cells[0])):
            continue
        matches = NOTICE_DATE.findall(" ".join(cells[1:]))
        # A correction table may show both dates. Use the single date in the notice's main table.
        if len(matches) != 1:
            continue
        try:
            dates.add(date(*map(int, matches[0])))
        except ValueError:
            continue
    return next(iter(dates)) if len(dates) == 1 else None


def _collect_us(client, start: date, end: date, directory: Path, result: dict) -> None:
    def fetch(report_day):
        try:
            response = client.get(NASDAQ_API, params={"date": report_day.isoformat()})
            response.raise_for_status()
            payload = response.json()
            write_json(directory / f"nasdaq-{report_day}.json", payload)
            return parse_nasdaq(payload, report_day), None
        except (httpx.HTTPError, ValueError, KeyError, AttributeError, TypeError) as error:
            return [], {"date": report_day.isoformat(), "error_type": type(error).__name__}

    days = [start + timedelta(days=offset) for offset in range((end - start).days + 1)]
    with ThreadPoolExecutor(max_workers=3) as pool:
        for events, error in pool.map(fetch, days):
            if error:
                result["errors"].append(error)
            else:
                result["successful_requests"] += 1
                result["events"].extend(events)
    result["events"] = list({(x["date"], x["symbol"]): x for x in result["events"]}.values())


def _collect_kr(client, start: date, end: date, directory: Path, key: str, result: dict) -> None:
    notices = {}
    published = {}
    for page in range(1, NOTICE_PAGE_LIMIT + 1):
        try:
            response = client.get(DART_LIST, params={
                "crtfc_key": key, "bgn_de": (start - timedelta(days=NOTICE_LOOKBACK_DAYS)).strftime("%Y%m%d"),
                "end_de": start.strftime("%Y%m%d"), "pblntf_ty": "I", "last_reprt_at": "Y",
                "sort": "date", "sort_mth": "desc", "page_count": 100, "page_no": page,
            })
            response.raise_for_status()
            payload = response.json()
            write_json(directory / f"dart-notices-{page}.json", payload)
            if payload["status"] not in {"000", "013"}:
                result["errors"].append({"page": page, "api_status": payload["status"]})
                break
            result["successful_requests"] += 1
            for row in payload.get("list", []):
                title = re.sub(r"\s+", "", row["report_nm"])
                receipt = row["rcept_no"]
                if row.get("corp_cls") not in {"Y", "K"} or not re.fullmatch(r"\d{14}", receipt):
                    continue
                if "결산실적공시예고" in title:
                    notices[receipt] = row
                elif is_earnings_release(title) and row.get("stock_code"):
                    reported = datetime.strptime(row["rcept_dt"], "%Y%m%d").date().isoformat()
                    identity = (reported, row["stock_code"])
                    if receipt > published.get(identity, ("", None))[0]:
                        published[identity] = (receipt, row)
            if page >= int(payload.get("total_page", 0)):
                break
            if page == NOTICE_PAGE_LIMIT:
                result["coverage_truncated"] = True
        except (httpx.HTTPError, ValueError, KeyError, TypeError) as error:
            result["errors"].append({"page": page, "error_type": type(error).__name__})
            break

    # Prefer the latest notice for a company, including amendments.
    seen = set()
    for receipt, row in sorted(notices.items(), reverse=True)[:NOTICE_DOCUMENT_LIMIT]:
        try:
            symbol, name = row.get("stock_code", ""), row["corp_name"]
            company = symbol or row["corp_code"]
            if company in seen:
                continue
            seen.add(company)
            enrich_original(client, key, row, directory)
            facts = json.loads((directory / f"{receipt}-facts.json").read_text(encoding="utf-8"))
            scheduled = parse_notice_date(facts["all_rows"])
            if scheduled is None:
                raise ValueError("Unclear earnings date in notice")
            if start <= scheduled <= end:
                result["events"].append({
                    "symbol": symbol, "name": name, "date": scheduled.isoformat(), "timezone": "KST",
                    "confirmation": "issuer_notice", "provider": "DART",
                    "url": f"https://dart.fss.or.kr/dsaf001/main.do?rcpNo={receipt}",
                })
        except (httpx.HTTPError, ValueError, KeyError, OSError, zipfile.BadZipFile) as error:
            result["errors"].append({"receipt": receipt, "error_type": type(error).__name__})
    result["coverage_truncated"] |= len(notices) > NOTICE_DOCUMENT_LIMIT
    result["published"] = [
        {"date": day, "symbol": symbol, "name": row["corp_name"], "timezone": "KST",
         "confirmation": "issuer_released", "provider": "DART", "report_title": " ".join(row["report_nm"].split()),
         "url": f"https://dart.fss.or.kr/dsaf001/main.do?rcpNo={receipt}"}
        for (day, symbol), (receipt, row) in sorted(published.items())
    ]


def collect_earnings(region: str, cutoff: datetime, directory: Path, dart_key: str = "",
                     transport=None, *, first_day: date | None = None, last_day: date | None = None) -> dict:
    if region not in {"kr", "us"}:
        raise ValueError("Earnings calendar region must be kr or us")
    start = first_day or cutoff.astimezone(KST if region == "kr" else ET).date()
    end = last_day or start + timedelta(days=HORIZON_DAYS)
    if end < start:
        raise ValueError("Earnings calendar end precedes its start")
    result = {
        "region": region, "cutoff": cutoff.isoformat(),
        "collected_at": datetime.now(timezone.utc).isoformat(), "horizon_days": (end - start).days,
        "events": [], "errors": [], "coverage_truncated": False, "successful_requests": 0,
    }
    directory.mkdir(parents=True, exist_ok=True)
    if region == "kr" and not dart_key:
        result["status"] = "missing_credentials"
    else:
        with httpx.Client(timeout=8, follow_redirects=True, transport=transport,
                          headers={"User-Agent": "ResearchCalendarReader/1.0"}) as client:
            if region == "kr":
                _collect_kr(client, start, end, directory, dart_key, result)
            else:
                _collect_us(client, start, end, directory, result)
        result["status"] = ("failed" if not result["successful_requests"] else
                            "partial" if result["errors"] or result["coverage_truncated"] else
                            "collected")
    result["events"].sort(key=lambda x: (x["date"], -x.get("market_cap", 0), x["symbol"]))
    write_json(directory / "earnings.json", result)
    return result
