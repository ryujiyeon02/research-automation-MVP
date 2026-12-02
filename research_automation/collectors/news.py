"""Bounded RSS discovery with explicit publication/collection times and raw snapshots."""
from __future__ import annotations

import hashlib
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlencode, urlparse
from zoneinfo import ZoneInfo

import httpx
from bs4 import BeautifulSoup

from research_automation.llm.audit import write_json


def clean_html(value: str) -> str:
    return " ".join(BeautifulSoup(value, "html.parser").get_text(" ").split())


def parse_feed(data: bytes, feed_url: str, collected_at: datetime) -> list[dict]:
    root = ET.fromstring(data)
    result = []
    for item in root.findall(".//item"):
        title = clean_html(item.findtext("title") or "")
        url = (item.findtext("link") or "").strip()
        if not title or urlparse(url).scheme not in {"http", "https"}:
            continue
        try:
            published = parsedate_to_datetime(item.findtext("pubDate") or "")
            if published.tzinfo is None:
                continue
        except (ValueError, TypeError):
            continue
        publisher = item.find("source")
        publisher_name = (publisher.text if publisher is not None else None) or urlparse(url).hostname
        description = clean_html(item.findtext("description") or "")
        is_google = urlparse(url).hostname == "news.google.com"
        # Google descriptions usually repeat the linked headline; they are NOT article bodies.
        has_excerpt = bool(description and description.casefold() != title.casefold() and not is_google)
        content_level = "rss_excerpt" if has_excerpt else "headline_only"
        text = title + "\n" + description if has_excerpt else title
        key_title = title.removesuffix(" - " + str(publisher_name)) if is_google else title
        key = re.sub(r"\W+", "", key_title.casefold())
        result.append({"id": hashlib.sha256(key.encode()).hexdigest()[:16], "title": title,
                       "url": url, "publisher": publisher_name, "feed_url": feed_url,
                       "published_at": published.astimezone(timezone.utc).isoformat(),
                       "collected_at": collected_at.astimezone(timezone.utc).isoformat(),
                       "content_level": content_level, "text": text,
                       "content_sha256": hashlib.sha256(text.encode()).hexdigest()})
    return result


def replay_news(directory: Path) -> dict:
    """Reparse previously saved feeds without fetching newer articles."""
    import json

    receipt = json.loads((directory / "news.json").read_text(encoding="utf-8"))
    snapshot_directory = Path(receipt.get("snapshot_directory", receipt.get("replayed_from", directory)))
    collected = datetime.fromisoformat(receipt["collected_at"])
    start = datetime.fromisoformat(receipt["window_start"])
    cutoff = datetime.fromisoformat(receipt["cutoff"])
    receipt["articles"] = []
    receipt["replayed_from"] = str(directory)
    receipt["snapshot_directory"] = str(snapshot_directory)
    seen = set()
    for feed in receipt["feeds"]:
        if not feed.get("raw_file"):
            continue
        items = parse_feed((snapshot_directory / feed["raw_file"]).read_bytes(), feed["url"], collected)
        feed["accepted"] = 0
        for item in items:
            if in_window(item, start, cutoff) and item["id"] not in seen:
                receipt["articles"].append(item)
                seen.add(item["id"])
                feed["accepted"] += 1
    return receipt


def in_window(item: dict, start: datetime, cutoff: datetime) -> bool:
    published = datetime.fromisoformat(item["published_at"])
    return start < published <= cutoff


def news_window_start(region: str, cutoff: datetime) -> datetime:
    # The Monday US edition is the first brief prepared after the full weekend.
    hours = 72 if region == "us" and cutoff.astimezone(ZoneInfo("Asia/Seoul")).weekday() == 0 else 24
    return cutoff - timedelta(hours=hours)


def feed_urls(region: str, cutoff: datetime) -> list[str]:
    after = (news_window_start(region, cutoff) - timedelta(days=1)).date().isoformat()
    before = (cutoff + timedelta(days=1)).date().isoformat()
    if region == "kr":
        query = f"(코스피 OR 코스닥 OR 한국은행 OR 원달러 OR 증시 OR 관세 OR 반도체 OR 바이오 OR 로봇 OR 화장품 OR 이차전지 OR 물가 OR 고용) after:{after} before:{before}"
        return ["https://www.mk.co.kr/rss/50200011/", "https://www.mk.co.kr/rss/30100041/",
                "https://www.hankyung.com/feed/finance",
                "https://news.sbs.co.kr/news/SectionRssFeed.do?sectionId=02&plink=RSSREADER",
                "https://news.google.com/rss/search?" + urlencode({
                    "q": query, "hl": "ko", "gl": "KR", "ceid": "KR:ko"}),
                "https://news.google.com/rss/search?" + urlencode({
                    "q": f"(반도체 OR 바이오 OR 로봇 OR 화장품 OR 이차전지) (주가 OR 종목 OR 실적) after:{after} before:{before}",
                    "hl": "ko", "gl": "KR", "ceid": "KR:ko"}),
                "https://news.google.com/rss/search?" + urlencode({
                    "q": f'(데이터센터 OR "데이터 센터" OR 네오클라우드 OR 코어위브 OR 네비우스 OR 아이렌) (전력 OR 냉각 OR 투자 OR 계약 OR 수주 OR GPU OR 주가 OR 실적) after:{after} before:{before}',
                    "hl": "ko", "gl": "KR", "ceid": "KR:ko"}),
                "https://news.google.com/rss/search?" + urlencode({
                    "q": f'(국민성장펀드 OR 증안펀드 OR "상장규정 개정" OR 상장폐지 OR "시장안정 점검회의") after:{after} before:{before}',
                    "hl": "ko", "gl": "KR", "ceid": "KR:ko"}),
                "https://news.google.com/rss/search?" + urlencode({
                    "q": f'(휴머노이드 OR 광통신 OR 통신장비 OR 위성통신) (투자 OR 공개 OR 수주 OR 공급 OR 삼성전자) after:{after} before:{before}',
                    "hl": "ko", "gl": "KR", "ceid": "KR:ko"}),
                "https://news.google.com/rss/search?" + urlencode({
                    "q": f'국민성장펀드 (승인 OR 지원 OR 투자 OR 의결) after:{after} before:{before}',
                    "hl": "ko", "gl": "KR", "ceid": "KR:ko"})]
    if region != "us":
        raise ValueError("region must be kr or us")
    query = f"(stocks OR \"Wall Street\" OR \"Federal Reserve\" OR economy OR tariffs OR inflation OR payrolls OR oil OR earnings) after:{after} before:{before}"
    return ["https://feeds.bbci.co.uk/news/business/rss.xml",
            "https://rss.nytimes.com/services/xml/rss/nyt/Business.xml",
            "https://www.cnbc.com/id/100003114/device/rss/rss.html",
            "https://www.hankyung.com/feed/finance",
            "https://www.hankyung.com/feed/international",
            "https://news.sbs.co.kr/news/SectionRssFeed.do?sectionId=07&plink=RSSREADER",
            "https://news.google.com/rss/search?" + urlencode({
                "q": query, "hl": "en-US", "gl": "US", "ceid": "US:en"}),
            "https://news.google.com/rss/search?" + urlencode({
                "q": f'(neocloud OR CoreWeave OR Nebius OR IREN OR "Applied Digital" OR "data center" OR Vertiv) (contract OR earnings OR financing OR power OR cooling OR capacity OR shares) after:{after} before:{before}',
                "hl": "en-US", "gl": "US", "ceid": "US:en"}),
            "https://news.google.com/rss/search?" + urlencode({
                "q": f'("Black Friday" OR "Cyber Monday" OR "retail sales" OR countersues OR "trade secrets") (sales OR spending OR technology OR Apple OR OpenAI) after:{after} before:{before}',
                "hl": "en-US", "gl": "US", "ceid": "US:en"}),
            "https://news.google.com/rss/search?" + urlencode({
                "q": f'("bank failure" OR "bank closure" OR "FDIC as receiver" OR "treasury yields") after:{after} before:{before}',
                "hl": "en-US", "gl": "US", "ceid": "US:en"}),
            "https://news.google.com/rss/search?" + urlencode({
                "q": f'(NVIDIA OR "chip security act" OR "MATCH Act" OR semiconductor) ("export control" OR "chief compliance officer" OR NDAA OR 국방수권법 OR 수출통제) after:{after} before:{before}',
                "hl": "en-US", "gl": "US", "ceid": "US:en"}),
            "https://news.google.com/rss/search?" + urlencode({
                "q": f'(earnings OR results OR "credit risk" OR "free cash flow") ("after hours" OR "extended trading" OR acquisition OR "AI spending") after:{after} before:{before}',
                "hl": "en-US", "gl": "US", "ceid": "US:en"}),
            "https://news.google.com/rss/search?" + urlencode({
                "q": f'("미국채" OR "미 국채" OR "국제유가" OR WTI OR 국방수권법 OR "최고준법감시인") (마감 OR 급등 OR 반도체 OR 청문회 OR 국채금리 OR 뉴욕채권) after:{after} before:{before}',
                "hl": "ko", "gl": "KR", "ceid": "KR:ko"}),
            ]


def collect_news(region: str, cutoff: datetime, directory: Path) -> dict:
    now = datetime.now(timezone.utc)
    start = news_window_start(region, cutoff)
    receipt = {"region": region, "window_start": start.isoformat(), "cutoff": cutoff.isoformat(),
               "collected_at": now.isoformat(), "availability_basis": "publisher_reported_time",
               "point_in_time_archive": False, "feeds": [], "articles": []}
    seen = set()
    directory.mkdir(parents=True, exist_ok=True)
    with httpx.Client(timeout=15, follow_redirects=True,
                      headers={"User-Agent": "ResearchNewsReader/1.0"}) as client:
        for index, url in enumerate(feed_urls(region, cutoff)):
            feed = {"url": url}
            try:
                response = client.get(url)
                feed["http_status"] = response.status_code
                response.raise_for_status()
                if len(response.content) > 4_000_000:
                    raise ValueError("RSS response exceeds size budget")
                snapshot = directory / f"feed-{index}.xml"
                snapshot.write_bytes(response.content)
                items = parse_feed(response.content, url, now)
                feed.update(raw_file=snapshot.name, parsed=len(items),
                            raw_sha256=hashlib.sha256(response.content).hexdigest(),
                            excluded_outside_window=sum(not in_window(x, start, cutoff) for x in items))
                accepted = 0
                for item in items:
                    if in_window(item, start, cutoff) and item["id"] not in seen:
                        receipt["articles"].append(item)
                        seen.add(item["id"])
                        accepted += 1
                feed["accepted"] = accepted
            except (httpx.HTTPError, ValueError, ET.ParseError) as exc:
                feed["error_type"] = type(exc).__name__
            receipt["feeds"].append(feed)
            write_json(directory / "news.json", receipt)
    receipt["articles"].sort(key=lambda x: (x["content_level"] != "rss_excerpt",
                                           -datetime.fromisoformat(x["published_at"]).timestamp()))
    write_json(directory / "news.json", receipt)
    return receipt
