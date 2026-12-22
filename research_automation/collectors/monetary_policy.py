"""Dated central-bank decisions, policy guidance, Fed projections and credit OAS.

All extraction is deterministic. Small, shared compressed source snapshots are refreshed
only when their TTL expires; each briefing records the sources and their retrieval times.
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import io
import json
import math
import re
import statistics
import os
import tempfile
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, time, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urljoin, urlsplit, urlunsplit, parse_qsl, urlencode
from zoneinfo import ZoneInfo

import httpx
from bs4 import BeautifulSoup
from pypdf import PdfReader
from pypdf.errors import PdfReadError

from research_automation.collectors.rates import parse_rate_page
from research_automation.llm.audit import write_json

FED_CALENDAR = "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm"
ECB_RSS = "https://www.ecb.europa.eu/rss/press.html"
ECB_RATES = "https://www.ecb.europa.eu/stats/policy_and_exchange_rates/key_ecb_interest_rates/html/index.en.html"
BOE_HOME = "https://www.bankofengland.co.uk/monetary-policy/the-interest-rate-bank-rate"
RBA_DECISIONS = "https://www.rba.gov.au/monetary-policy/int-rate-decisions/{year}/"
BOJ_DECISIONS = "https://www.boj.or.jp/en/mopo/mpmdeci/mpr_{year}/index.htm"
BOK_RSS = "https://www.bok.or.kr/portal/bbs/P0000559/news.rss"
BIS_RATES = "https://stats.bis.org/api/v2/data/dataflow/BIS/WS_CBPOL/1.0/D.US+XM+GB+AU+JP+KR"
BIS_LINK = "https://data.bis.org/topics/CBPOL/data"
FRED = "https://fred.stlouisfed.org/series/"
BANKS = {"US": ("미국 연준", "연방기금 목표 범위"), "XM": ("유로존 ECB", "예금금리"),
         "GB": ("영란은행", "Bank Rate"), "AU": ("호주 RBA", "Cash Rate"),
         "JP": ("일본은행", "무담보 익일물 콜금리 목표"), "KR": ("한국은행", "기준금리")}
CREDIT = {"BAMLC0A0CM": "미국 투자등급(IG) 회사채 OAS", "BAMLH0A0HYM2": "미국 하이일드(HY) 회사채 OAS"}
KST = ZoneInfo("Asia/Seoul")
ET_ZONE = ZoneInfo("America/New_York")
NUM = r"\d+(?:[ -]\d+/\d+|\.\d+)?"
DATE_EN = r"[A-Za-z]+\s+\d{1,2},\s+\d{4}"


class SourceCache:
    """A shared content-addressed gzip cache; changed source pages alone retain new bytes."""

    def __init__(self, root: Path, client: httpx.Client, now: datetime):
        self.root, self.client, self.now = root, client, now
        self.receipts = {}
        (root / "objects").mkdir(parents=True, exist_ok=True)
        (root / "urls").mkdir(parents=True, exist_ok=True)

    def get(self, url: str, *, hours: int = 4, headers: dict | None = None) -> tuple[bytes, dict]:
        key = hashlib.sha256(url.encode()).hexdigest()
        path = self.root / "urls" / f"{key}.json"
        old, raw = None, None
        try:
            old = json.loads(path.read_text(encoding="utf-8"))
            raw = gzip.decompress((self.root / "objects" / (old["sha256"] + ".gz")).read_bytes())
            if hashlib.sha256(raw).hexdigest() != old["sha256"]:
                raise ValueError("Source cache hash mismatch")
        except (OSError, EOFError, ValueError, KeyError, TypeError):
            old, raw = None, None
        if old and raw is not None and timedelta(0) <= self.now - datetime.fromisoformat(old["fetched_at"]) < timedelta(hours=hours):
            receipt = {**old, "cache": "hit"}
        else:
            try:
                response = self.client.get(url, headers=headers)
                response.raise_for_status()
                if len(response.content) > 3_000_000:
                    raise ValueError("Source response exceeds size budget")
                raw = response.content
                digest = hashlib.sha256(raw).hexdigest()
                obj = self.root / "objects" / (digest + ".gz")
                if not obj.exists():
                    with tempfile.NamedTemporaryFile(dir=obj.parent, delete=False) as pending:
                        pending.write(gzip.compress(raw, compresslevel=3))
                    os.replace(pending.name, obj)
                receipt = {"url": url, "fetched_at": self.now.isoformat(), "sha256": digest,
                           "last_modified": response.headers.get("Last-Modified"), "cache": "refreshed"}
                write_json(path, receipt)
            except (httpx.HTTPError, ValueError) as exc:
                if old is None or raw is None:
                    self.receipts[url] = {"url": url, "error_type": type(exc).__name__}
                    raise
                receipt = {**old, "cache": "stale", "error_type": type(exc).__name__}
        self.receipts[url] = receipt
        return raw, receipt

    def html(self, url: str, *, hours: int = 4) -> BeautifulSoup:
        return BeautifulSoup(self.get(url, hours=hours)[0], "html.parser")


def text_of(soup: BeautifulSoup) -> str:
    return " ".join(soup.get_text(" ", strip=True).replace("\u2212", "-").replace("\u2010", "-").split())


def stamp(day: date, clock: time, zone: str) -> datetime:
    return datetime.combine(day, clock, ZoneInfo(zone))


def local_day(cutoff: datetime, zone: str) -> date:
    return cutoff.astimezone(ZoneInfo(zone)).date()


def percent(value: str) -> float:
    if "/" not in value:
        return float(value)
    whole, fraction = re.split(r"[ -]", value, maxsplit=1)
    numerator, denominator = fraction.split("/")
    return float(whole) + int(numerator) / int(denominator)


def direction(word: str) -> str:
    if word in {"raise", "increase", "raised", "increased"}:
        return "인상"
    if word in {"reduce", "lower", "cut", "decrease", "reduced", "lowered", "decreased"}:
        return "인하"
    return "동결"


def basis_points(text: str, action: str) -> float | None:
    if action == "동결":
        return 0
    match = re.search(r"\bby\s+(\d+(?:\.\d+)?)\s+basis points?", text, re.I)
    if match:
        value = float(match[1])
    else:
        match = re.search(r"\bby\s+(\d+/\d+|\d+(?:\.\d+)?)\s*percentage points?", text, re.I)
        if not match:
            return None
        if "/" in match[1]:
            a, b = match[1].split("/")
            value = int(a) / int(b) * 100
        else:
            value = float(match[1]) * 100
    return value if action == "인상" else -value


def decision(code: str, published: datetime, url: str, rate: float, action: str,
             change_bp: float | None, *, effective: date | None = None, outlook: str = "",
             outlook_url: str | None = None, evidence: str = "", lower: float | None = None) -> dict:
    return {"code": code, "rate": rate, "lower": lower, "decision_rate": rate, "decision_lower": lower,
            "decision_date": published.date().isoformat(), "published_at": published.isoformat(),
            "effective_date": (effective or published.date()).isoformat(), "action": action,
            "change_bp": change_bp, "url": url, "outlook": outlook, "outlook_url": outlook_url or url,
            "evidence": evidence, "status": "ok"}


def apply_effective_date(row: dict, cutoff: datetime, zone: str) -> dict:
    if row["effective_date"] <= local_day(cutoff, zone).isoformat() or row["change_bp"] == 0:
        return row
    change = row.get("change_bp")
    if change is None:
        row.update(rate=None, lower=None, status="pending_effective_rate_unknown")
    else:
        row["rate"] = round(row["rate"] - change / 100, 5)
        if row["lower"] is not None:
            row["lower"] = round(row["lower"] - change / 100, 5)
    row["pending_effective"] = True
    return row


def rss_items(raw: bytes, cutoff: datetime, predicate) -> list[tuple[datetime, str]]:
    result = []
    for item in ET.fromstring(raw).findall(".//item"):
        title, url = item.findtext("title", "").strip(), item.findtext("link", "").strip()
        if not url.startswith("https://") or not predicate(title):
            continue
        try:
            published = parsedate_to_datetime(item.findtext("pubDate", ""))
        except (ValueError, TypeError):
            continue
        if published.tzinfo and published <= cutoff:
            result.append((published, url))
    return sorted(result, reverse=True)


def fed_links(soup: BeautifulSoup, cutoff: datetime, pattern: str) -> list[tuple[datetime, str]]:
    found = set()
    for a in soup.select("a[href]"):
        match = re.search(pattern, a["href"])
        if match:
            published = stamp(datetime.strptime(match[1], "%Y%m%d").date(), time(14), "America/New_York")
            if published <= cutoff:
                found.add((published, urljoin(FED_CALENDAR, a["href"])))
    return sorted(found, reverse=True)


def parse_fed_statement(text: str, published: datetime, url: str, cutoff: datetime) -> dict:
    match = re.search(rf"(raise|lower|reduce|maintain|keep)\s+the target range for the federal funds rate"
                      rf".{{0,90}}?\b(?:to|at)\s+({NUM})\s*(?:to|–|—)\s*({NUM})\s*percent", text, re.I)
    if not match:
        raise ValueError("Fed target range missing")
    action = direction(match[1].lower())
    change = basis_points(match[0], action)
    lower, upper = percent(match[2]), percent(match[3])
    row = decision("US", published, url, upper, action, change, lower=lower,
                   effective=published.date() + timedelta(days=1) if action != "동결" else published.date(),
                   evidence=match[0])
    return apply_effective_date(row, cutoff, "America/New_York")


def table_rows(table) -> list[list[str]]:
    return [[cell.get_text(" ", strip=True) for cell in tr.find_all(["th", "td"])]
            for tr in table.select("tr")]


def parse_fed_dots(soup: BeautifulSoup, published: datetime, url: str) -> dict:
    table = next((t for t in soup.find_all("table") if "Midpoint of target range or target level (Percent)" in t.get_text(" ", strip=True)), None)
    if table is None:
        raise ValueError("Fed dot distribution missing")
    rows = table_rows(table)
    header = next(i for i, row in enumerate(rows) if row and row[0].startswith("Midpoint of target range or target level (Percent)"))
    years = rows[header][1:]
    distribution = {year: [] for year in years}
    for row in rows[header + 1:]:
        if len(row) != len(years) + 1 or not re.fullmatch(r"\d+(?:\.\d+)?", row[0]):
            continue
        rate = float(row[0])
        for year, value in zip(years, row[1:]):
            if value.strip().isdigit():
                distribution[year].extend([rate] * int(value))
    if any(not values for values in distribution.values()):
        raise ValueError("Incomplete Fed dot distribution")
    medians = {year: statistics.median(values) for year, values in distribution.items()}
    counts = {year: {str(level): values.count(level) for level in sorted(set(values))} for year, values in distribution.items()}
    prior = {}
    for table in soup.find_all("table"):
        rows = table_rows(table)
        for index, row in enumerate(rows[:-1]):
            if row and row[0].strip() == "Federal funds rate" and "projection" in rows[index + 1][0].lower():
                prior = {year: float(val) for year, val in zip(years, rows[index + 1][1:]) if re.fullmatch(r"\d+(?:\.\d+)?", val)}
                break
        if prior:
            break
    return {"date": published.date().isoformat(), "published_at": published.isoformat(), "url": url,
            "medians": medians, "previous_rounded_medians": prior, "distribution": counts}


def collect_fed(cache: SourceCache, cutoff: datetime) -> dict:
    calendar = cache.html(FED_CALENDAR)
    published, url = fed_links(calendar, cutoff, r"/monetary(\d{8})a\.htm$")[0]
    row = parse_fed_statement(text_of(cache.html(url, hours=168)), published, url, cutoff)
    try:
        sep_date, sep_url = fed_links(calendar, cutoff, r"/fomcprojtabl(\d{8})\.htm$")[0]
        dots = parse_fed_dots(cache.html(sep_url, hours=168), sep_date, sep_url)
        row["dots"] = dots
        horizon = str(published.year + 1 if published.month == 12 else published.year)
        if horizon in dots["medians"]:
            median = dots["medians"][horizon]
            midpoint = (row["rate"] + row["lower"]) / 2 if row.get("lower") is not None and row.get("rate") is not None else None
            delta = f", 현 중간값 대비 {(median - midpoint) * 100:+g}bp" if midpoint is not None else ""
            row.update(outlook=f"{horizon}년 말 중간값 {median:g}% (점도표{delta})", outlook_url=sep_url)
    except (ValueError, IndexError, httpx.HTTPError) as error:
        row["dots_error"] = type(error).__name__
    return row


def parse_ecb_rates(soup: BeautifulSoup, cutoff: datetime) -> tuple[float, str]:
    for table in soup.find_all("table"):
        if "Deposit facility" not in table.get_text(" ", strip=True):
            continue
        year = None
        dated = []
        for cells in table_rows(table):
            if cells and re.fullmatch(r"\d{4}", cells[0]):
                year = cells.pop(0)
            if not year or len(cells) < 2:
                continue
            try:
                day = datetime.strptime(f"{year} {cells[0].replace('.', '').replace('Sept', 'Sep')}", "%Y %d %b").date()
                value = float(cells[1])
            except ValueError:
                continue
            if day <= local_day(cutoff, "Europe/Berlin"):
                dated.append((day, value))
        if dated:
            day, value = max(dated)
            return value, day.isoformat()
    raise ValueError("ECB effective rate table missing")


def collect_ecb(cache: SourceCache, cutoff: datetime) -> dict:
    current, since = parse_ecb_rates(cache.html(ECB_RATES), cutoff)
    try:
        published, url = rss_items(cache.get(ECB_RSS)[0], cutoff, lambda x: x == "Monetary policy decisions")[0]
    except (httpx.HTTPError, ValueError, ET.ParseError, IndexError):
        # The press RSS is short-lived. The official table still supplies the effective rate.
        for path in sorted((cache.root / "decisions").glob("XM-*.json"), reverse=True):
            saved = json.loads(path.read_text(encoding="utf-8"))
            if datetime.fromisoformat(saved["published_at"]) <= cutoff:
                saved.update(status="last_verified_decision", rate=current, rate_since=since, rate_url=ECB_RATES,
                             pending_effective=saved["effective_date"] > local_day(cutoff, "Europe/Berlin").isoformat())
                return saved
        published = stamp(date.fromisoformat(since), time(), "Europe/Berlin")
        row = decision("XM", published, ECB_RATES, current, "적용 시작일", None)
        row.update(status="effective_rate_only", rate_since=since, rate_url=ECB_RATES)
        return row
    text = text_of(cache.html(url, hours=168))
    match = re.search(r"interest rates on the deposit facility, the main refinancing operations and the marginal lending facility"
                      r"\s+will be\s+(increased|reduced|lowered|decreased|maintained|kept)\s+(?:at|to)\s+(\d+(?:\.\d+)?)%", text, re.I)
    if not match:
        match = re.search(r"(?:interest rate on the deposit facility|deposit facility rate)\s+(?:will (?:remain|be)|remains)\s+(?:at\s+)?(\d+(?:\.\d+)?)%", text, re.I)
        if not match:
            raise ValueError("ECB decision rate missing")
        action, new = "동결", float(match[1])
    else:
        action, new = direction(match[1].lower()), float(match[2])
    effective_match = re.search(r"with effect from\s+(\d{1,2}\s+[A-Za-z]+\s+\d{4})", text, re.I)
    effective = datetime.strptime(effective_match[1], "%d %B %Y").date() if effective_match else published.date()
    note = "회의별 데이터 의존, 특정 금리 경로 사전 확약 없음" if "not pre-committing to a particular rate path" in text else ""
    row = decision("XM", published, url, new, action, basis_points(text, action), effective=effective,
                   outlook=note, evidence=match[0])
    row.update(rate=current, rate_since=since, rate_url=ECB_RATES)
    if effective > local_day(cutoff, "Europe/Berlin"):
        row["pending_effective"] = True
    return row


def collect_boe(cache: SourceCache, cutoff: datetime) -> dict:
    soup = cache.html(BOE_HOME)
    links = [urljoin(BOE_HOME, a["href"]) for a in soup.select("a[href]") if
             "Read the latest Monetary Policy Summary and Minutes" in a.get_text(" ", strip=True)]
    url = links[0]
    article = cache.html(url, hours=168)
    text = text_of(article)
    release = re.search(r"Published on\s+(\d{1,2}\s+[A-Za-z]+\s+\d{4})", text, re.I)
    if not release:
        raise ValueError("BoE release date missing")
    published = stamp(datetime.strptime(release[1], "%d %B %Y").date(), time(12), "Europe/London")
    if published > cutoff:
        raise ValueError("BoE decision is after cutoff")
    match = re.search(r"\b(maintain|increase|reduce|lower|raise|cut) Bank Rate(?: by .{0,65}?)?\s+(?:at|to)\s+(\d+(?:\.\d+)?)%", text, re.I)
    if not match:
        raise ValueError("BoE Bank Rate missing")
    action = direction(match[1].lower())
    row = decision("GB", published, url, float(match[2]), action, basis_points(match[0], action), evidence=match[0])
    votes = re.search(r"voted by a majority of (\d+-\d+) to", text, re.I)
    if votes:
        row["vote"] = votes[1]
    if re.search(r"a further increase as soon as February is possible", text, re.I):
        row["outlook"] = "2월 추가 인상 가능성 명시"
    elif re.search(r"further (?:increase|increases).{0,70}(?:possible|may be|could be|necessary|required)", text, re.I):
        row["outlook"] = "추가 인상 가능성 언급"
    elif re.search(r"further (?:cut|reduction|cuts).{0,70}(?:possible|may be|could be|necessary|required)", text, re.I):
        row["outlook"] = "추가 인하 가능성 언급"
    elif "adjust Bank Rate as necessary" in text:
        row["outlook"] = "물가 목표 복귀를 위해 필요에 따라 금리 조정"
    survey_url = (f"https://www.bankofengland.co.uk/markets/market-intelligence/survey-results/"
                  f"{published.year}/market-participants-survey-results-{published:%B-%Y}".lower())
    if local_day(cutoff, "Europe/London") > published.date():
        try:
            survey = cache.html(survey_url, hours=168)
            release = re.search(r"Published on\s+(\d{1,2}\s+[A-Za-z]+\s+\d{4})", text_of(survey), re.I)
            if release:
                survey_day = datetime.strptime(release[1], "%d %B %Y").date()
                available = stamp(survey_day + timedelta(days=1), time(), "Europe/London")
                if available <= cutoff:
                    for table in survey.find_all("table"):
                        rows = table_rows(table)
                        if not rows or "50th percentile" not in rows[0]:
                            continue
                        column = rows[0].index("50th percentile")
                        projection = next((r for r in rows if r and r[0].startswith("One year ahead") and len(r) > column), None)
                        if projection:
                            value = float(projection[column])
                            row["survey"] = {"date": survey_day.isoformat(), "available_at": available.isoformat(),
                                             "rate": value, "horizon": "1년 후", "url": survey_url}
                            break
        except (httpx.HTTPError, ValueError, IndexError):
            pass
    return row


def collect_rba(cache: SourceCache, cutoff: datetime) -> dict:
    choices = []
    for year in (cutoff.year, cutoff.year - 1):
        url = RBA_DECISIONS.format(year=year)
        for a in cache.html(url).select("a[href]"):
            if not re.fullmatch(r"/media-releases/\d{4}/mr-\d{2}-\d+\.html", a["href"]):
                continue
            try:
                published = stamp(datetime.strptime(a.get_text(" ", strip=True), "%d %B %Y").date(), time(14, 30), "Australia/Sydney")
            except ValueError:
                continue
            if published <= cutoff:
                choices.append((published, urljoin(url, a["href"])))
        if choices:
            break
    published, url = max(choices)
    text = text_of(cache.html(url, hours=168))
    match = re.search(r"\b(leave|increase|raise|reduce|lower|decrease|cut) the cash rate target(?: unchanged)?"
                      r"(?: by .{0,65}?)?\s+(?:at|to)\s+(\d+(?:\.\d+)?)\s*(?:per cent|%)", text, re.I)
    if not match:
        raise ValueError("RBA cash rate missing")
    action = direction(match[1].lower())
    row = decision("AU", published, url, float(match[2]), action, basis_points(match[0], action),
                   effective=published.date() + timedelta(days=1) if action != "동결" else published.date(), evidence=match[0])
    row = apply_effective_date(row, cutoff, "Australia/Sydney")
    if re.search(r"(?:guided by|assess|monitor).{0,100}(?:incoming data|evolving assessment|outlook|risks)", text, re.I):
        row["outlook"] = "경기·물가·위험 흐름에 따라 추가 조정 판단"
    if local_day(cutoff, "Australia/Sydney") >= published.date() + timedelta(days=14):
        minutes_url = f"https://www.rba.gov.au/monetary-policy/rba-board-minutes/{published.year}/{published.date()}.html"
        try:
            minutes = cache.html(minutes_url, hours=168)
            meta = minutes.find("meta", attrs={"name": "dc.date"})
            if meta is None:
                raise ValueError("RBA minutes release date missing")
            released = stamp(date.fromisoformat(meta["content"]), time(11, 30), "Australia/Sydney")
            if released <= cutoff:
                mt = text_of(minutes)
                outlook = re.search(r"market pricing now implied.{0,170}?((?:almost|around|about|approximately)\s+)?(\d+)\s+basis points? of (cuts|increases|hikes) over (\d{4})", mt, re.I)
                if outlook:
                    row.update(outlook=f"시장가격: {outlook[4]}년 {'약 ' if outlook[1] else ''}{outlook[2]}bp {'인하' if outlook[3].lower() == 'cuts' else '인상'} 반영 (의사록)",
                               outlook_url=minutes_url, outlook_date=released.date().isoformat(), outlook_published_at=released.isoformat(), outlook_evidence=outlook[0])
        except (httpx.HTTPError, ValueError, KeyError):
            pass
    return row


def boj_statement(cache: SourceCache, url: str, meeting: date, cutoff: datetime) -> tuple[datetime, str] | None:
    raw, receipt = cache.get(url, hours=168)
    # The archive supplies only a decision date. A dated PDF modification before the
    # cutoff establishes a conservative availability time; otherwise wait until next day.
    published = stamp(meeting + timedelta(days=1), time(), "Asia/Tokyo")
    if receipt.get("last_modified"):
        updated = parsedate_to_datetime(receipt["last_modified"])
        if updated.tzinfo and updated.astimezone(ZoneInfo("Asia/Tokyo")).date() == meeting:
            published = updated.astimezone(ZoneInfo("Asia/Tokyo"))
    if published > cutoff:
        return None
    if url.endswith(".pdf"):
        text = " ".join(" ".join((page.extract_text() or "").split()) for page in PdfReader(io.BytesIO(raw)).pages[:4])
    else:
        text = text_of(BeautifulSoup(raw, "html.parser"))
    return published, text


def boj_rate(text: str) -> float:
    match = re.search(r"uncollateralized overnight call rate\s+to remain at around\s+(\d+(?:\.\d+)?)\s+percent", text, re.I)
    if not match:
        raise ValueError("BOJ overnight target missing")
    return float(match[1])


def collect_boj(cache: SourceCache, cutoff: datetime) -> dict:
    choices = set()
    for year in (cutoff.year, cutoff.year - 1):
        archive = BOJ_DECISIONS.format(year=year)
        for a in cache.html(archive).select("a[href]"):
            match = re.search(r"/k(\d{6})a\.(?:pdf|htm)$", a["href"])
            if match:
                meeting = datetime.strptime(match[1], "%y%m%d").date()
                if meeting <= local_day(cutoff, "Asia/Tokyo"):
                    choices.add((meeting, urljoin(archive, a["href"])))
        if len(choices) >= 2:
            break
    decisions = []
    for meeting, url in sorted(choices, reverse=True)[:3]:
        source = boj_statement(cache, url, meeting, cutoff)
        if source:
            published, text = source
            decisions.append((meeting, url, published, text, boj_rate(text)))
        if len(decisions) == 2:
            break
    meeting, url, published, text, value = decisions[0]
    previous = decisions[1][4] if len(decisions) > 1 else None
    change = round((value - previous) * 100, 1) if previous is not None else None
    action = "인상" if change and change > 0 else "인하" if change and change < 0 else "동결" if change == 0 else "결정"
    match = re.search(r"new guideline for money market operations will be effective from\s+(" + DATE_EN + ")", text, re.I)
    effective = datetime.strptime(match[1], "%B %d, %Y").date() if match else meeting
    note = "경기·물가·금융 여건에 따라 추가 정책금리 인상 방침" if "continue to raise the policy interest rate" in text.lower() else ""
    row = decision("JP", published, url, value, action, change, effective=effective, outlook=note,
                   evidence="uncollateralized overnight call rate: " + str(value))
    row["decision_date"] = meeting.isoformat()
    return apply_effective_date(row, cutoff, "Asia/Tokyo")


def collect_bok(cache: SourceCache, cutoff: datetime) -> dict:
    published, url = rss_items(cache.get(BOK_RSS)[0], cutoff, lambda title: title.startswith("통화정책방향("))[0]
    # The Bank of Korea RSS leaves menuNo empty; the official policy archive uses 200690.
    parts = urlsplit(url)
    query = dict(parse_qsl(parts.query, keep_blank_values=True))
    query["menuNo"] = "200690"
    url = urlunsplit(parts._replace(query=urlencode(query)))
    text = text_of(cache.html(url, hours=168))
    match = re.search(r"한국은행 기준금리를 현재의\s*(\d+(?:\.\d+)?)\s*%\s*(?:수준)?에서\s*(?:(\d+(?:\.\d+)?)\s*%\s*(?:로|수준으로)\s*)?(상향|하향|유지)", text)
    if not match:
        raise ValueError("BOK base rate missing")
    previous, value = float(match[1]), float(match[2] or match[1])
    action = {"상향": "인상", "하향": "인하", "유지": "동결"}[match[3]]
    if (action != "동결" and match[2] is None) or (action == "인상" and value <= previous) or (action == "인하" and value >= previous):
        raise ValueError("BOK decision direction mismatch")
    note = "물가·경기·금융안정 점검 후 추가 인상 시기 판단" if re.search(r"추가\s*인상의\s*시기", text) else "추가 인하 시기 조건부 판단" if re.search(r"추가\s*인하의\s*시기", text) else ""
    return decision("KR", published, url, value, action, round((value - previous) * 100, 1), outlook=note, evidence=match[0])


def collect_credit(cache: SourceCache, cutoff: datetime, symbol: str) -> dict:
    url = FRED + symbol
    raw, receipt = cache.get(url)
    observation = parse_rate_page(raw.decode("utf-8", errors="replace"), cutoff)
    return {"symbol": symbol, "name": CREDIT[symbol], "url": url, "status": "ok", **observation,
            "spread_bp": round(observation["close"] * 100, 1), "fetched_at": receipt["fetched_at"]}


def bis_fallback(cache: SourceCache, cutoff: datetime) -> dict:
    start = (cutoff.date() - timedelta(days=60)).isoformat()
    end = (cutoff.date() - timedelta(days=1)).isoformat()
    url = f"{BIS_RATES}?startPeriod={start}&endPeriod={end}"
    raw, _ = cache.get(url, hours=24, headers={"Accept": "application/vnd.sdmx.data+csv;version=1.0.0"})
    rows = {}
    for item in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))):
        code, day = item["REF_AREA"], item["TIME_PERIOD"]
        if code not in BANKS or day > end or not item["OBS_VALUE"]:
            continue
        value = float(item["OBS_VALUE"])
        if math.isfinite(value) and (code not in rows or rows[code]["rate_since"] < day):
            rows[code] = {"code": code, "rate": value, "rate_since": day, "url": BIS_LINK, "status": "fallback_bis",
                          "outlook": "최신 공식 결정·전망 미확보", "instrument": "BIS 정책금리 (미국은 목표 범위 중간값)"}
    return rows


COLLECTORS = {"US": collect_fed, "XM": collect_ecb, "GB": collect_boe,
              "AU": collect_rba, "JP": collect_boj, "KR": collect_bok}


def collect_monetary_context(cutoff: datetime, directory: Path, cache_dir: Path, *, transport=None,
                              now: datetime | None = None) -> dict:
    now = now or datetime.now(timezone.utc)
    errors = {}
    with httpx.Client(timeout=9, follow_redirects=True, transport=transport,
                      headers={"User-Agent": "ResearchNewsReader/1.0"}) as client:
        cache = SourceCache(cache_dir, client, now)
        def safe(key, collect):
            try:
                return collect()
            except (OSError, httpx.HTTPError, ValueError, TypeError, KeyError, IndexError, ET.ParseError, RuntimeError, PdfReadError) as error:
                errors[key] = type(error).__name__
                return None
        with ThreadPoolExecutor(max_workers=4) as executor:
            policy_futures = {key: executor.submit(safe, key, lambda func=func: func(cache, cutoff)) for key, func in COLLECTORS.items()}
            credit_futures = {key: executor.submit(safe, key, lambda key=key: collect_credit(cache, cutoff, key)) for key in CREDIT}
            policy = {key: future.result() for key, future in policy_futures.items()}
            credit = {key: future.result() for key, future in credit_futures.items()}
        # Keep the last verified decision when an archive feed drops older items or is temporarily down.
        history_dir = cache_dir / "decisions"
        history_dir.mkdir(exist_ok=True)
        for key, row in policy.items():
            if row and row.get("status") == "ok":
                history_path = history_dir / f"{key}-{row['decision_date']}.json"
                if not history_path.exists() or cutoff >= now - timedelta(hours=12):
                    write_json(history_path, row)
            elif row is None:
                for path in sorted(history_dir.glob(f"{key}-*.json"), reverse=True):
                    saved = json.loads(path.read_text(encoding="utf-8"))
                    if datetime.fromisoformat(saved["published_at"]) <= cutoff:
                        saved.update(status="last_verified_decision", rate=saved["decision_rate"],
                                     lower=saved.get("decision_lower"), pending_effective=False)
                        zone = {"US": "America/New_York", "XM": "Europe/Berlin", "GB": "Europe/London",
                                "AU": "Australia/Sydney", "JP": "Asia/Tokyo", "KR": "Asia/Seoul"}[key]
                        apply_effective_date(saved, cutoff, zone)
                        if saved.get("outlook_published_at") and datetime.fromisoformat(saved["outlook_published_at"]) > cutoff:
                            saved.update(outlook="", outlook_date=None, outlook_published_at=None)
                        if saved.get("survey") and datetime.fromisoformat(saved["survey"]["available_at"]) > cutoff:
                            saved.pop("survey")
                        policy[key] = saved
                        break
        if any(row is None for row in policy.values()):
            fallback = safe("BIS", lambda: bis_fallback(cache, cutoff)) or {}
            for key, row in policy.items():
                if row is None:
                    policy[key] = fallback.get(key)
        result = {"cutoff": cutoff.isoformat(), "collected_at": now.isoformat(), "policy": policy,
                  "credit": credit, "errors": errors, "sources": list(cache.receipts.values())}
    write_json(directory / "monetary_policy.json", result)
    return result


def rate_text(value: float | None, lower: float | None = None) -> str:
    if value is None:
        return "미확보"
    return f"{lower:.2f}~{value:.2f}%" if lower is not None else f"{value:.2f}%"


def render_monetary_context(result: dict | None) -> list[str]:
    if not result:
        return []
    lines = ["## 주요국 통화정책과 신용스프레드", "",
             "정책결정의 발표일과 적용일을 구분합니다. 전망은 중앙은행이 발표한 조건부 정책 경로 또는 공개 자료에 명시된 시장 기대입니다.", "",
             "| 중앙은행 | 적용 금리 | 최근 결정 | 전망·정책 방향 |", "|---|---:|---|---|"]
    for code, (name, instrument) in BANKS.items():
        row = result.get("policy", {}).get(code)
        if row is None:
            lines.append(f"| {name} | 미확보 | — | — |")
            continue
        rate = rate_text(row.get("rate"), row.get("lower"))
        if row.get("status") == "fallback_bis":
            lines.append(f"| {name} | {rate} ([BIS {row['rate_since']}]({row['url']}), 참고) | 최신 결정 미확인 | — |")
            continue
        action = row["action"]
        if row.get("change_bp") is not None and row["change_bp"] != 0:
            action += f" {row['change_bp']:+g}bp"
        if row.get("vote"):
            action += f" ({row['vote']})"
        if row.get("effective_date") != row.get("decision_date") and not row.get("pending_effective"):
            action += f" · {row['effective_date']} 적용"
        if row.get("pending_effective"):
            action += f" → {rate_text(row['decision_rate'], row.get('decision_lower'))}, {row['effective_date']} 적용 예정"
        if row.get("status") == "last_verified_decision":
            action += " · 마지막 확인본"
        outlook = row.get("outlook") or "수치 경로 미확인"
        if row.get("outlook_date"):
            outlook += f" ({row['outlook_date']})"
        if row.get("outlook"):
            outlook += f" [출처]({row['outlook_url']})"
        if row.get("survey"):
            survey = row["survey"]
            outlook += f" · 설문 1년 후 중간값 {survey['rate']:g}% ({survey['date']}) [설문]({survey['url']})"
        rate_source = row.get("rate_url")
        if rate_source:
            rate = f"[{rate}]({rate_source})"
        lines.append(f"| {name} ({instrument}) | {rate} | [{row['decision_date']} {action}]({row['url']}) | {outlook} |")
    dots = (result.get("policy", {}).get("US") or {}).get("dots")
    if dots:
        lines += ["", f"**연준 점도표 ({dots['date']})** — 연말 목표금리 범위의 중간값 기준. [SEP 원문]({dots['url']})", "",
                  "| 시점 | 중간값 | 직전 SEP (공식 반올림) |", "|---|---:|---:|"]
        for year, median in dots["medians"].items():
            previous = dots["previous_rounded_medians"].get(year)
            lines.append(f"| {'장기' if year == 'Longer run' else year + '년 말'} | {median:g}% | {'—' if previous is None else f'{previous:g}%'} |")
        future = next((year for year in dots["distribution"] if year.isdigit() and int(year) > int(dots["date"][:4])), None)
        if future:
            counts = ", ".join(f"{float(level):g}% {count}명" for level, count in dots["distribution"][future].items())
            lines += ["", f"- {future}년 말 점 분포 — {counts}."]
    else:
        lines += ["", "- 연준 점도표: 공식 자료 미확보."]
    lines += ["", "**미국 회사채 신용스프레드 (OAS)**", "",
              "| 지표 | 관측일 | 스프레드 | 직전 관측 대비 |", "|---|---|---:|---:|"]
    for symbol, name in CREDIT.items():
        row = result.get("credit", {}).get(symbol)
        if row is None:
            lines.append(f"| {name} | — | 미확보 | — |")
            continue
        label = name + (" (참고값)" if row["availability"].startswith("reference_only") else "")
        ch = row.get("change_bp")
        change = "—" if ch is None else f"{ch:+g}bp ({row['previous_date']})"
        lines.append(f"| [{label}]({row['url']}) | {row['date']} | {row['spread_bp']:g}bp | {change} |")
    lines += ["", "OAS는 옵션 영향을 조정한 국채 대비 신용스프레드입니다. FRED의 마감 이전 갱신이 확인되지 않은 값은 참고용으로 표시합니다.", ""]
    spreads = list(result.get("credit", {}).values())
    if len(spreads) == 2 and all(row and row.get("change_bp") is not None and row["availability"] == "page_updated_before_cutoff" for row in spreads) and spreads[0]["date"] == spreads[1]["date"]:
        changes = [row["change_bp"] for row in spreads]
        if all(change > 0 for change in changes):
            lines += [f"- {spreads[0]['date']} 관측에서 IG·HY 스프레드가 모두 확대되어 신용위험 프리미엄이 높아졌습니다.", ""]
        elif all(change < 0 for change in changes):
            lines += [f"- {spreads[0]['date']} 관측에서 IG·HY 스프레드가 모두 축소되어 신용위험 프리미엄이 낮아졌습니다.", ""]
    stale = sum(source.get("cache") == "stale" for source in result.get("sources", []))
    if stale:
        lines += [f"- {stale}개 공식 자료는 연결 실패로 마지막 수집본을 활용했습니다.", ""]
    return lines
