"""Build the public weekly calendar from time-verified economic releases and schedules."""
from __future__ import annotations

import json
from datetime import date, datetime, time, timedelta
from pathlib import Path

from research_automation.collectors.calendar import KST, collect_calendar
from research_automation.collectors.earnings_calendar import collect_earnings
from research_automation.credentials import brief_credentials
from research_automation.llm.audit import write_json

PUBLIC_CALENDAR = Path("docs/research-calendar/calendar.json")
US_EARNINGS_PER_DAY = 3


def korean_earnings(root: Path, today: date) -> dict:
    daily = root / "data" / "daily_briefs"
    for offset in range(3):
        day = today - timedelta(days=offset)
        paths = sorted((daily / day.isoformat()).glob("*/kr/context/earnings/earnings.json"), reverse=True)
        for path in paths:
            result = json.loads(path.read_text())
            if result.get("status") in {"collected", "partial"} and "published" in result:
                return result
    return {"status": "unavailable", "events": []}


def earnings_entries(sources: list[dict], start: date, end: date) -> list[dict]:
    entries = {}
    us_counts: dict[str, int] = {}
    for source in sources:
        for row in source["events"] + source.get("published", []):
            day = date.fromisoformat(row["date"])
            region = "미국" if row["timezone"] == "ET" else "한국"
            session = row.get("session", "미정")
            # In Korea, the U.S. after-close session starts on the next calendar day.
            if region == "미국" and session == "장 마감 후":
                day += timedelta(days=1)
            if not start <= day <= end:
                continue
            if region == "미국":
                count = us_counts.get(row["date"], 0)
                if count >= US_EARNINGS_PER_DAY:
                    continue
                us_counts[row["date"]] = count + 1
            identity = f"{row['provider']}:{row['date']}:{row['symbol']}"
            entries[identity] = {
                "id": identity,
                "title": row["name"], "symbol": row["symbol"], "date": day.isoformat(),
                "local_date": row["date"], "timezone": row["timezone"], "session": session,
                "country": region, "source": row["provider"], "url": row["url"],
                "confirmation": row["confirmation"], "eps_forecast": row.get("eps_forecast"),
                **({"report_title": row["report_title"]} if row.get("report_title") else {}),
            }
    return sorted(entries.values(), key=lambda entry: entry["date"])


def refresh_calendar(root: Path) -> dict:
    now = datetime.now(KST)
    sunday = now.date() - timedelta(days=(now.weekday() + 1) % 7)
    start = sunday - timedelta(days=7)
    end = sunday + timedelta(days=13)
    archive = root / "data" / "weekly_calendar" / now.strftime("%Y-%m-%d_%H%M%S")
    calendar = collect_calendar(now, archive, release_start=datetime.combine(start, time(), KST))
    if not calendar["timezone_verified"] or not any(
        row["provider"] == "Investing.com" for row in calendar["events"]
    ):
        raise RuntimeError("Economic calendar unavailable; retaining the published data")

    events = []
    for row in calendar["releases"] + calendar["events"]:
        when = datetime.fromisoformat(row["scheduled_at"]).astimezone(KST)
        if row["importance"] < 2 or not start <= when.date() <= end:
            continue
        events.append({
            "id": row["id"], "title": " ".join(row["name"].split()),
            "when": when.isoformat(), "country": row["country"],
            "importance": row["importance"], "source": row["provider"], "url": row["url"],
            **{key: row[key] for key in ("actual", "forecast", "previous") if row.get(key) is not None},
        })
    us = collect_earnings("us", now, archive / "earnings",
                          first_day=start - timedelta(days=1), last_day=end)
    kr = collect_earnings("kr", now, archive / "dart-earnings",
                          dart_key=brief_credentials(root)["DART_API_KEY"], last_day=end)
    if kr["status"] in {"failed", "missing_credentials"}:
        cached = korean_earnings(root, now.date())
        kr.update(events=cached["events"], published=cached.get("published", []))
    earnings = earnings_entries([us, kr], start, end)
    snapshot_path = root / PUBLIC_CALENDAR
    if snapshot_path.is_file():
        previous = json.loads(snapshot_path.read_text())
        failed_days = {row["date"] for row in us["errors"] if "date" in row}
        existing_ids = {row["id"] for row in earnings}
        earnings.extend(row for row in previous.get("earnings", [])
                        if start.isoformat() <= row["date"] <= end.isoformat()
                        and row["id"] not in existing_ids
                        and ((row["country"] == "미국" and row["local_date"] in failed_days)
                             or (row["country"] == "한국" and kr["status"] in
                                 {"failed", "missing_credentials", "unavailable", "partial"})))
    snapshot = {"updated_at": now.isoformat(), "start": start.isoformat(), "end": end.isoformat(),
                "partial": bool(calendar["errors"] or calendar["coverage_truncated"]),
                "events": sorted(events, key=lambda row: row["when"]),
                "earnings": sorted(earnings, key=lambda row: row["date"]),
                "earnings_status": {"미국": us["status"], "한국": kr["status"]}}
    write_json(snapshot_path, snapshot)
    print(f"Weekly calendar updated: {len(events)} economic events and {len(earnings)} earnings entries", flush=True)
    return snapshot


if __name__ == "__main__":
    refresh_calendar(Path(__file__).resolve().parents[1])
