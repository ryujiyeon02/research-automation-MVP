"""One-day watchlist flows through the existing read-only Meritz client."""
from datetime import date, datetime, timezone
from pathlib import Path

import httpx

from research_automation.collectors.meritz import TRANSIENT_CONNECTION_ERRORS, MeritzClient, parse_investors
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
            consecutive_failures = 0
            for index, security in enumerate(watchlist):
                record = dict(security)
                try:
                    raw = client.domestic_investor_day(security["code"], day)
                    observations = parse_investors(raw, security["code"])
                    write_json(directory / (security["code"] + ".json"), raw)
                    fields = {row["variable_id"] for row in observations if row["observation_date"] == result["date"]
                              and row["unit"] == "KRW mn" and row["value"] is not None}
                    status = "ok" if len(fields) == 3 else "partial" if fields else "not_yet_available"
                    record.update(status=status, observations=observations)
                    consecutive_failures = 0
                except (httpx.HTTPError, ValueError, RuntimeError) as exc:
                    record.update(status="failed", error_type=type(exc).__name__)
                    consecutive_failures = consecutive_failures + 1 if isinstance(exc, TRANSIENT_CONNECTION_ERRORS) else 0
                result["securities"].append(record)
                write_json(directory / "flows.json", result)
                if consecutive_failures >= 3:
                    result["securities"].extend(dict(row, status="not_requested", error_type="RepeatedConnectionFailure")
                                                for row in watchlist[index + 1:])
                    break
        statuses = {row["status"] for row in result["securities"]}
        if statuses == {"ok"}:
            result["status"] = "collected"
        elif statuses & {"ok", "partial"}:
            result["status"] = "partial"
        else:
            result["status"] = "failed" if "failed" in statuses else "no_observations"
    except (httpx.HTTPError, ValueError, RuntimeError) as exc:
        result.update(status="failed", error_type=type(exc).__name__)
    write_json(directory / "flows.json", result)
    return result
