"""Collect upcoming schedules and recently published economic indicator values."""
from __future__ import annotations

import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import httpx
from bs4 import BeautifulSoup

from research_automation.llm.audit import write_json

KST = ZoneInfo("Asia/Seoul")
INVESTING = "https://kr.investing.com/economic-calendar/Service/getCalendarFilteredData"
BEA = "https://www.bea.gov/news/schedule/ics/online-calendar-subscription.ics"
RELEASE_FIELDS = {"actual": "act", "forecast": "fore", "previous": "prev"}
EMPTY_VALUES = {"", "-", "--", "—", "–", "n/a"}
RELEASE_LOOKBACK = timedelta(hours=24)


def parse_investing(html: str, zone=KST, *,
                    release_window: tuple[datetime, datetime] | None = None) -> list[dict]:
    events = []
    for row in BeautifulSoup(html, "html.parser").select("tr[data-event-datetime]"):
        try:
            when = datetime.strptime(row["data-event-datetime"], "%Y/%m/%d %H:%M:%S").replace(tzinfo=zone)
        except ValueError:
            continue  # All-day, tentative or malformed times are not invented.
        name = row.select_one("td.event")
        country = row.select_one("td.flagCur span[title]")
        link = row.select_one("td.event a[href]")
        sentiment = row.select_one("td.sentiment")
        if not name or not country:
            continue
        importance = len(sentiment.select(".grayFullBullishIcon")) if sentiment else 0
        if not importance and sentiment:
            label = sentiment.get("title", "") + " " + sentiment.get_text(" ", strip=True)
            importance = 3 if "높은" in label else 2 if "보통" in label else 1
        href = link.get("href", "") if link else "/economic-calendar"
        url = href if href.startswith("https://") else "https://kr.investing.com" + href
        event = {"id": row.get("id", ""), "name": name.get_text(" ", strip=True),
                 "country": country["title"], "scheduled_at": when.isoformat(),
                 "importance": importance, "url": url, "provider": "Investing.com"}
        if release_window and release_window[0] < when <= release_window[1]:
            for field, css_class in RELEASE_FIELDS.items():
                cell = row.select_one(f"td.{css_class}")
                value = cell.get_text(" ", strip=True) if cell else ""
                event[field] = None if value.casefold() in EMPTY_VALUES else value
        events.append(event)
    return events


def parse_bea_ics(text: str) -> list[dict]:
    # RFC5545 continuation lines; DTSTART without timezone is intentionally skipped.
    text = re.sub(r"\r?\n[ \t]", "", text)
    result = []
    for block in text.split("BEGIN:VEVENT")[1:]:
        fields = {}
        for line in block.split("END:VEVENT", 1)[0].splitlines():
            if ":" in line:
                key, value = line.split(":", 1)
                fields[key] = value.strip()
        start = next((k for k in fields if k.startswith("DTSTART")), None)
        if not start:
            continue
        try:
            raw = fields[start]
            when = datetime.strptime(raw.rstrip("Z"), "%Y%m%dT%H%M%S")
            if raw.endswith("Z"):
                when = when.replace(tzinfo=timezone.utc)
            elif "TZID=" in start:
                when = when.replace(tzinfo=ZoneInfo(start.split("TZID=", 1)[1]))
            else:
                continue
        except (ValueError, KeyError):
            continue
        result.append({"id": fields.get("UID", ""), "name": fields.get("SUMMARY", "BEA release").replace("\\,", ","),
                       "country": "미국", "scheduled_at": when.astimezone(KST).isoformat(),
                       "importance": 3, "provider": "BEA 공식 일정", "url": "https://www.bea.gov/news/schedule"})
    return result


def timezone_verified(korean: list[dict], utc: list[dict]) -> bool:
    other = {x["id"]: x for x in utc}
    pairs = [(x, other[x["id"]]) for x in korean if x["id"] in other]
    return bool(pairs) and all(datetime.fromisoformat(a["scheduled_at"]) ==
                               datetime.fromisoformat(b["scheduled_at"]) for a, b in pairs)


def release_rows(events: list[dict]) -> list[dict]:
    unique = {event["id"] or (event["url"], event["scheduled_at"]): event
              for event in events if "actual" in event}
    return sorted(unique.values(), key=lambda x: x["scheduled_at"])


MACRO_RELEASES = {
    "미국 실질 GDP 성장률 (전분기 대비 연율)": re.compile(r"^GDP\s*\(QoQ\)", re.I),
    "미국 근원 PCE 물가 (전년 동월 대비)": re.compile(r"^근원.*(?:소비지출|소비지출물가).*\(YoY\)", re.I),
    "미국 ISM 제조업 가격지수": re.compile(r"^ISM\s*제조업\s*물가", re.I),
    "미국 PPI (전월 대비)": re.compile(r"^(?:생산자물가지수|PPI)\s*\(MoM\)", re.I),
    "미국 근원 PPI (전월 대비)": re.compile(r"^근원\s*(?:생산자물가지수|PPI)\s*\(MoM\)", re.I),
    "미국 CPI (전년 동월 대비)": re.compile(r"^소비자물가지수\s*\(YoY\)", re.I),
}


def macro_release_context(root: Path, cutoff: datetime, releases: list[dict]) -> list[dict]:
    """Keep recent macro context separate from the report's 24-hour publication window."""
    start = cutoff - timedelta(days=14)
    matched = {}

    def include(rows: list[dict], available: datetime) -> None:
        for row in rows:
            if row.get("country") not in {"미국", "United States", "US"} or row.get("actual") is None:
                continue
            name = row["name"]
            when = datetime.fromisoformat(row["scheduled_at"])
            if not start < when <= available:
                continue
            for label, pattern in MACRO_RELEASES.items():
                if pattern.search(name) and (label not in matched or when > matched[label][0]):
                    period = re.search(r"\((\d+월|\d+분기)\)", name)
                    matched[label] = (when, {**row, "name": f"{label} ({period[1]})" if period else label})

    include(releases, cutoff)
    archive = root / "data" / "weekly_calendar"
    for path in sorted(archive.glob("*/calendar.json"), reverse=True):
        if not start.date().isoformat() <= path.parent.name[:10] <= cutoff.date().isoformat():
            continue
        try:
            snapshot = json.loads(path.read_text(encoding="utf-8"))
            available = datetime.fromisoformat(snapshot["collected_at"])
            if available <= cutoff and snapshot.get("timezone_verified"):
                include(snapshot["releases"], available)
        except (OSError, ValueError, KeyError, TypeError):
            continue
        if len(matched) == len(MACRO_RELEASES):
            break
    selected = [row for _, row in matched.values()]
    return selected + [row for row in releases if not any(pattern.search(row["name"]) for pattern in MACRO_RELEASES.values())]


def collect_calendar(cutoff: datetime, directory: Path, *, release_start: datetime | None = None) -> dict:
    start = release_start if release_start is not None else cutoff - RELEASE_LOOKBACK
    result = {"collected_at": datetime.now(timezone.utc).isoformat(), "cutoff": cutoff.isoformat(),
              "point_in_time_archive": False, "events": [], "errors": [], "timezone_verified": False,
              "coverage_truncated": False, "horizon_days": 14,
              "release_window_start": start.isoformat(), "releases": []}
    end = cutoff + timedelta(days=14)
    directory.mkdir(parents=True, exist_ok=True)
    with httpx.Client(timeout=15, follow_redirects=True,
                      headers={"User-Agent": "ResearchCalendarReader/1.0"}) as client:
        def request(zone: int, offset: int = 0):
            zone_info = KST if zone == 88 else timezone.utc
            response = client.post(INVESTING, headers={"X-Requested-With": "XMLHttpRequest"}, data={
                "dateFrom": start.astimezone(zone_info).date().isoformat(),
                "dateTo": end.astimezone(zone_info).date().isoformat(),
                "timeZone": str(zone), "timeFilter": "timeRemain", "currentTab": "custom",
                "limit_from": str(offset), "country[]": ["5", "11"]})
            response.raise_for_status()
            payload = response.json()
            write_json(directory / f"investing-{zone}-{offset}.json", payload)
            return parse_investing(payload["data"], zone_info,
                                   release_window=(start, cutoff) if zone == 88 else None)
        try:
            first = request(88)
            utc = request(15)
            result["timezone_verified"] = timezone_verified(first, utc)
            if not result["timezone_verified"]:
                result["errors"].append({"source": "Investing.com", "reason": "timezone_unverified"})
            else:
                result["events"].extend(first)
                if len(first) >= 200:
                    second = request(88, 200)
                    result["events"].extend(second)
                    result["coverage_truncated"] = len(second) >= 200
        except (httpx.HTTPError, ValueError, KeyError) as exc:
            result["errors"].append({"source": "Investing.com", "error_type": type(exc).__name__})
        try:
            response = client.get(BEA)
            response.raise_for_status()
            (directory / "bea.ics").write_text(response.text, encoding="utf-8")
            result["events"].extend(parse_bea_ics(response.text))
        except (httpx.HTTPError, ValueError) as exc:
            result["errors"].append({"source": "BEA", "error_type": type(exc).__name__})
    result["releases"] = release_rows(result["events"])
    unique = {(x["provider"], x["id"]): x for x in result["events"]
              if cutoff < datetime.fromisoformat(x["scheduled_at"]) <= end}
    result["events"] = sorted(unique.values(), key=lambda x: x["scheduled_at"])
    result["status"] = "collected" if unique else "no_events_or_failed"
    write_json(directory / "calendar.json", result)
    return result
