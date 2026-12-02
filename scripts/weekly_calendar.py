"""Build the public weekly calendar from time-verified economic releases and schedules."""
from __future__ import annotations

from datetime import datetime, time, timedelta
from pathlib import Path

from research_automation.collectors.calendar import KST, collect_calendar
from research_automation.llm.audit import write_json

PUBLIC_CALENDAR = Path("docs/research-calendar/calendar.json")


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
    snapshot = {"updated_at": now.isoformat(), "start": start.isoformat(), "end": end.isoformat(),
                "partial": bool(calendar["errors"] or calendar["coverage_truncated"]),
                "events": sorted(events, key=lambda row: row["when"])}
    write_json(root / PUBLIC_CALENDAR, snapshot)
    print(f"Weekly economic calendar updated: {len(events)} events", flush=True)
    return snapshot


if __name__ == "__main__":
    refresh_calendar(Path(__file__).resolve().parents[1])
