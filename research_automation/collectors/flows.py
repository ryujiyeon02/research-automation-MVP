"""One-day watchlist flows through the existing read-only Meritz client."""
from datetime import date, datetime, timezone
from pathlib import Path

import httpx

from research_automation.collectors.meritz import MeritzClient, parse_investors
from research_automation.llm.audit import write_json


def collect_flows(secrets: dict, watchlist: list[dict], day: date, directory: Path) -> dict:
    result = {"scope": "watchlist_only_not_market_total", "date": day.isoformat(),
              "collected_at": datetime.now(timezone.utc).isoformat(),
              "unit": "KRW mn", "status": "missing_credentials", "securities": []}
    if not secrets.get("MERITZ_APP_KEY") or not secrets.get("MERITZ_APP_SECRET"):
        write_json(directory / "flows.json", result)
        return result
    try:
        with MeritzClient(secrets["MERITZ_APP_KEY"], secrets["MERITZ_APP_SECRET"],
                          min_interval_seconds=0.25, timeout_seconds=12) as client:
            for security in watchlist:
                record = dict(security)
                try:
                    raw = client.domestic_investor_day(security["code"], day)
                    observations = parse_investors(raw, security["code"])
                    write_json(directory / (security["code"] + ".json"), raw)
                    record.update(status="ok" if raw else "not_yet_available", observations=observations)
                except (httpx.HTTPError, ValueError, RuntimeError) as exc:
                    record.update(status="failed", error_type=type(exc).__name__)
                result["securities"].append(record)
                write_json(directory / "flows.json", result)
        result["status"] = "collected"
    except (httpx.HTTPError, ValueError, RuntimeError) as exc:
        result.update(status="failed", error_type=type(exc).__name__)
    write_json(directory / "flows.json", result)
    return result
