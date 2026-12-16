"""Official rate-page fallback with observation dates and page update timestamps."""
from __future__ import annotations

import hashlib
import re
import xml.etree.ElementTree as ET
from datetime import datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import httpx
from bs4 import BeautifulSoup

from research_automation.llm.audit import write_json

TREASURY_FIELDS = {"DGS2": "BC_2YEAR", "DGS3": "BC_3YEAR",
                   "DGS5": "BC_5YEAR", "DGS10": "BC_10YEAR", "DGS30": "BC_30YEAR"}
TREASURY_JSON_FIELDS = {"DGS2": "2 Yr", "DGS3": "3 Yr", "DGS5": "5 Yr", "DGS10": "10 Yr", "DGS30": "30 Yr"}
SERIES = (("미국 10년물", "DGS10"), ("미국 3년물", "DGS3"),
          ("미국 2년물", "DGS2"), ("미국 5년물", "DGS5"), ("미국 30년물", "DGS30"),
          ("연방기금 목표금리 상단", "DFEDTARU"))
RATE_SYMBOLS = frozenset(symbol for _, symbol in SERIES)
TREASURY_BASE = "https://home.treasury.gov/resource-center/data-chart-center/interest-rates"
TREASURY_CURRENT = "https://home.treasury.gov/api/rates/daily_treasury_yield_curve/current.json"
TREASURY_ARCHIVE = TREASURY_BASE + "/daily-treasury-rate-archives/par-yield-curve-rates-{year}.xml"
EASTERN = ZoneInfo("America/New_York")


def parse_treasury_curve(xml: bytes, cutoff: datetime, *, previous_xml: bytes | None = None,
                         current_publication: tuple[str, datetime] | None = None) -> dict[str, dict]:
    roots = [ET.fromstring(body) for body in (previous_xml, xml) if body is not None]
    by_symbol = {symbol: {} for symbol in TREASURY_FIELDS}
    entries = [(entry, root.findtext("{*}updated")) for root in roots for entry in root.findall("{*}entry")]
    for entry, feed_update in entries:
        properties = entry.find(".//{*}properties")
        if properties is None or not (raw_day := properties.findtext("{*}NEW_DATE")):
            continue
        day = datetime.fromisoformat(raw_day).date()
        if datetime.combine(day, time(15, 30), EASTERN) > cutoff:
            continue
        update = entry.findtext("{*}updated") or feed_update
        updated = datetime.fromisoformat(update.replace("Z", "+00:00")) if update else None
        if updated and updated.tzinfo and current_publication and current_publication[0] == day.isoformat():
            updated = max(updated, current_publication[1])
        if updated is None or updated.tzinfo is None or updated > cutoff:
            continue
        for symbol, field in TREASURY_FIELDS.items():
            value = properties.findtext("{*}" + field)
            if value and re.fullmatch(r"[+-]?\d+(?:\.\d+)?", value):
                by_symbol[symbol][day.isoformat()] = (float(value), updated.isoformat())
    result = {}
    for symbol, values in by_symbol.items():
        days = sorted(values)
        if days:
            latest = days[-1]
            prior = days[-2] if len(days) > 1 else None
            value, updated = values[latest]
            result[symbol] = {"date": latest, "close": value, "change_pct": None,
                              "previous_date": prior,
                              "change_bp": round((value - values[prior][0]) * 100, 1) if prior else None,
                              "source_updated_at": updated, "availability": "page_updated_before_cutoff"}
    return result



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


def collect_rates(cutoff: datetime, directory: Path, *, transport=None) -> list[dict]:
    directory.mkdir(parents=True, exist_ok=True)
    records = []
    # Use the library's normal HTTP identification for this host; news-site headers are not shared.
    attempts = []
    with httpx.Client(timeout=12, follow_redirects=True, transport=transport) as client:
        now = datetime.now(timezone.utc).isoformat()
        day = cutoff.astimezone(EASTERN).date()
        current_publication = None
        current_values = {}
        current_hash = None
        try:
            current = client.get(TREASURY_CURRENT)
            current.raise_for_status()
            metadata = current.json()
            stamp = datetime.fromisoformat(metadata["published_at"].replace("Z", "+00:00"))
            row = metadata["current"]
            observed = datetime.strptime(row["Date"], "%m/%d/%Y").date()
            if (metadata["complete"] is not True or metadata["legacy_type"] != "daily_treasury_yield_curve"
                    or not stamp.tzinfo or observed.isoformat() != metadata["effective_date"]):
                raise ValueError("Treasury current publication metadata mismatch")
            current_publication = (observed.isoformat(), stamp)
            current_hash = hashlib.sha256(current.content).hexdigest()
            (directory / "treasury_current.json").write_bytes(current.content)
            if stamp <= cutoff and datetime.combine(observed, time(15, 30), EASTERN) <= cutoff:
                for series, field in TREASURY_JSON_FIELDS.items():
                    if re.fullmatch(r"[+-]?\d+(?:\.\d+)?", str(row.get(field, ""))):
                        current_values[series] = float(row[field])
        except (httpx.HTTPError, KeyError, TypeError, ValueError) as error:
            attempts.append({"source": "Treasury current JSON", "error_type": type(error).__name__,
                             "http_status": error.response.status_code if isinstance(error, httpx.HTTPStatusError) else None})

        payloads = {}
        for year in sorted({day.year, (day - timedelta(days=7)).year}):
            url = TREASURY_ARCHIVE.format(year=year)
            try:
                response = client.get(url)
                response.raise_for_status()
                ET.fromstring(response.content)
                payloads[year] = response.content
                (directory / f"treasury_curve_{year}.xml").write_bytes(response.content)
            except (httpx.HTTPError, ET.ParseError) as error:
                attempts.append({"source": url, "error_type": type(error).__name__,
                                 "http_status": error.response.status_code if isinstance(error, httpx.HTTPStatusError) else None})
        treasury = {}
        if payloads:
            last_year = max(payloads)
            try:
                treasury = parse_treasury_curve(payloads[last_year], cutoff, previous_xml=payloads.get(last_year - 1),
                                                current_publication=current_publication)
            except ValueError as error:
                attempts.append({"source": "Treasury archive", "error_type": type(error).__name__})
        hashes = {str(year): hashlib.sha256(body).hexdigest() for year, body in payloads.items()}
        for name, series in SERIES:
            archived = treasury.get(series)
            if series in current_values and (not archived or current_publication[0] > archived["date"]):
                value = current_values[series]
                records.append(dict(name=name, symbol=series, unit="%", provider="미 재무부",
                                    url=TREASURY_CURRENT, status="ok", collected_at=now, raw_sha256=current_hash,
                                    archive_sha256=hashes, transport="official_treasury_current_json",
                                    date=current_publication[0], close=value, change_pct=None,
                                    previous_date=archived["date"] if archived else None,
                                    change_bp=round((value - archived["close"]) * 100, 1) if archived else None,
                                    source_updated_at=current_publication[1].isoformat(),
                                    availability="page_updated_before_cutoff"))
                continue
            if archived:
                year = int(archived["date"][:4])
                view = TREASURY_ARCHIVE.format(year=year).replace(".xml", ".csv")
                records.append(dict(name=name, symbol=series, unit="%", provider="미 재무부",
                                    url=view, status="ok", collected_at=now, raw_sha256=hashes[str(year)],
                                    archive_sha256=hashes, transport="official_treasury_annual_atom", **archived))
                continue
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
    write_json(directory / "rates.json", {"series": records, "cutoff": cutoff.isoformat(),
                                         "treasury_errors": attempts})
    return records
