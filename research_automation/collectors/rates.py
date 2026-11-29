"""Official rate-page fallback with observation dates and page update timestamps."""
from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import httpx
from bs4 import BeautifulSoup

from research_automation.llm.audit import write_json

SERIES = (("미국 10년물", "DGS10"), ("미국 3년물", "DGS3"),
          ("연방기금 목표금리 상단", "DFEDTARU"))


def parse_rate_page(html: str, cutoff: datetime) -> dict:
    text = BeautifulSoup(html, "html.parser").get_text(" ", strip=True)
    observations = {day: float(value) for day, value in
                    re.findall(r"(20\d\d-\d\d-\d\d):\s*([+\-]?\d+(?:\.\d+)?)", text)}
    target = cutoff.astimezone(ZoneInfo("America/New_York")).date().isoformat()
    eligible = sorted((day, value) for day, value in observations.items() if day <= target)
    if not eligible:
        raise ValueError("No dated observations before cutoff")
    update = re.search(r"Updated:\s*([A-Za-z]{3}\s+\d{1,2},\s*\d{4}\s+\d{1,2}:\d{2}\s*[AP]M)\s+(?:CST|CDT)", text)
    updated = (datetime.strptime(update[1], "%b %d, %Y %I:%M %p")
               .replace(tzinfo=ZoneInfo("America/Chicago"))) if update else None
    day, value = eligible[-1]
    previous = eligible[-2] if len(eligible) > 1 else None
    return {"date": day, "close": value, "change_pct": None,
            "previous_date": previous[0] if previous else None,
            "change_bp": round((value - previous[1]) * 100, 1) if previous else None,
            "source_updated_at": updated.isoformat() if updated else None,
            "availability": "page_updated_before_cutoff" if updated and updated <= cutoff
                            else "reference_only_update_time_not_before_cutoff"}


def collect_rates(cutoff: datetime, directory: Path) -> list[dict]:
    directory.mkdir(parents=True, exist_ok=True)
    records = []
    # Use the library's normal HTTP identification for this host; news-site headers are not shared.
    with httpx.Client(timeout=12, follow_redirects=True) as client:
        for name, series in SERIES:
            url = "https://fred.stlouisfed.org/series/" + series
            record = {"name": name, "symbol": series, "unit": "%", "provider": "FRED",
                      "url": url, "transport": "official_series_html",
                      "collected_at": datetime.now(timezone.utc).isoformat()}
            try:
                response = client.get(url)
                response.raise_for_status()
                (directory / (series + ".html")).write_text(response.text, encoding="utf-8")
                record.update(parse_rate_page(response.text, cutoff), status="ok",
                              raw_sha256=hashlib.sha256(response.content).hexdigest())
                record["status_note"] = ("최신 페이지 갱신 시각이 마감 이전" if
                    record["availability"] == "page_updated_before_cutoff" else
                    "참고값: 페이지 갱신이 마감 이후여서 당시 이용 가능 여부 미확인")
            except (httpx.HTTPError, ValueError) as exc:
                record.update(status="missing", error_type=type(exc).__name__)
            records.append(record)
    write_json(directory / "rates.json", {"series": records, "cutoff": cutoff.isoformat()})
    return records
