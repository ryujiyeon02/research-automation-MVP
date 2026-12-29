"""Bounded RSS discovery with explicit publication/collection times and raw snapshots."""
from __future__ import annotations

import hashlib
import re
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlencode, urlparse, urlsplit, urlunsplit
from zoneinfo import ZoneInfo

import httpx
from bs4 import BeautifulSoup

from research_automation.llm.audit import write_json

KST = ZoneInfo("Asia/Seoul")
YONHAP_ARCHIVE = "https://www.yna.co.kr/economy/all/"
YONHAP_WORLD_ARCHIVE = "https://www.yna.co.kr/international/all/"
HANKYUNG_SITEMAP = "https://www.hankyung.com/sitemap/latest-article.xml"
CUSTOMS_FEED = "https://www.customs.go.kr/kcs/selectBoardRss.do?mi=15265&bbsId=1362"
KR_OFFICIAL_FEEDS = {CUSTOMS_FEED: "관세청"}
KR_ECONOMY_FEEDS = (
    "https://www.mk.co.kr/rss/50200011/", "https://www.mk.co.kr/rss/30100041/",
    "https://www.hankyung.com/feed/finance", "https://www.hankyung.com/feed/economy",
    "https://www.yna.co.kr/rss/economy.xml", "https://www.yna.co.kr/rss/market.xml",
    "https://www.thelec.kr/rss/allArticle.xml",
    "https://news.sbs.co.kr/news/SectionRssFeed.do?sectionId=02&plink=RSSREADER",
)
BLOOMBERG_FEEDS = (
    "https://www.bloomberg.com/feeds/markets/news.rss",
    "https://www.bloomberg.com/feeds/economics/news.rss",
    "https://www.bloomberg.com/feeds/technology/news.rss",
)
CNBC_TOP_NEWS = "https://www.cnbc.com/id/100003114/device/rss/rss.html"
US_MAJOR_NEWS_FEEDS = {*BLOOMBERG_FEEDS, CNBC_TOP_NEWS}

DALLAS_FED_FEED = "https://www.dallasfed.org/rss/dallasfed.aspx"
OFFICIAL_FEEDS = {
    DALLAS_FED_FEED: "Dallas Fed",
    "https://apps.bea.gov/rss/rss.xml": "BEA",
    "https://www.federalreserve.gov/feeds/press_monetary.xml": "Federal Reserve",
    "https://mediacenter.adp.com/press-releases?pagetemplate=rss": "ADP",
}
ISSUER_FEEDS = {
    "https://investor.vistracorp.com/news-events/news-releases/rss": "Vistra IR",
    "https://investors.terawulf.com/news-events/press-releases/rss": "TeraWulf IR",
    "https://investor.marvell.com/news-events/press-releases/rss": "Marvell IR",
    "https://nvidianews.nvidia.com/cats/corporate.xml": "NVIDIA Newsroom",
    "https://investor.salesforce.com/rss/PressRelease.aspx": "Salesforce IR",
    "https://investors.snowflake.com/rss/PressRelease.aspx": "Snowflake IR",
}


def clean_html(value: str) -> str:
    return " ".join(BeautifulSoup(value, "html.parser").get_text(" ").split())


def news_record(title, url, publisher, published, collected_at, feed_url, description="") -> dict:
    is_google = urlparse(url).hostname == "news.google.com"
    feed_source = OFFICIAL_FEEDS.get(feed_url) or KR_OFFICIAL_FEEDS.get(feed_url) or ISSUER_FEEDS.get(feed_url)
    has_excerpt = bool(description and description.casefold() != title.casefold() and not is_google)
    text = title + "\n" + description if has_excerpt else title
    key_title = title.removesuffix(" - " + publisher) if is_google else title
    key = re.sub(r"\W+", "", key_title.casefold())
    return {"id": hashlib.sha256(key.encode()).hexdigest()[:16], "title": title, "url": url,
            "publisher": feed_source or publisher, "feed_url": feed_url,
            "source_kind": ("official" if feed_url in OFFICIAL_FEEDS or feed_url in KR_OFFICIAL_FEEDS else "issuer" if feed_url in ISSUER_FEEDS
                            else "discovery" if is_google else "publisher"),
            "published_at": published.astimezone(timezone.utc).isoformat(),
            "collected_at": collected_at.astimezone(timezone.utc).isoformat(),
            "content_level": "rss_excerpt" if has_excerpt else "headline_only", "text": text,
            "content_sha256": hashlib.sha256(text.encode()).hexdigest()}


def parse_feed(data: bytes, feed_url: str, collected_at: datetime) -> list[dict]:
    if feed_url.startswith((YONHAP_ARCHIVE, YONHAP_WORLD_ARCHIVE)):
        return parse_yonhap_archive(data, feed_url, collected_at)
    root = ET.fromstring(data)
    if feed_url == HANKYUNG_SITEMAP:
        return parse_hankyung_sitemap(root, feed_url, collected_at)
    result = []
    for item in root.findall(".//item"):
        title = clean_html(item.findtext("title") or "")
        url = (item.findtext("link") or "").strip()
        if not title or urlparse(url).scheme not in {"http", "https"}:
            continue
        if feed_url == DALLAS_FED_FEED and not re.fullmatch(
                r"https://www\.dallasfed\.org/research/surveys/tmos/\d{4}/\d{4}/?", url):
            continue
        if feed_url == CUSTOMS_FEED and not re.search(r"^\d{4}년\s*\d{1,2}월.{0,40}수출입\s*현황", title):
            continue
        try:
            stamp = item.findtext("pubDate") or ""
            if feed_url == CUSTOMS_FEED:
                published = datetime.strptime(stamp, "%Y-%m-%d %H:%M:%S.%f").replace(tzinfo=KST)
                if urlparse(url).hostname != "www.customs.go.kr":
                    continue
                url = urlunsplit(urlsplit(url)._replace(scheme="https"))
            elif urlparse(feed_url).hostname == "www.thelec.kr":
                published = datetime.strptime(stamp, "%Y-%m-%d %H:%M:%S").replace(tzinfo=KST)
            else:
                stamp = re.sub(r"([+-]\d{2}):(\d{2})$", r"\1\2", stamp)
                published = parsedate_to_datetime(stamp)
            if published.tzinfo is None:
                continue
        except (ValueError, TypeError):
            continue
        publisher = item.find("source")
        publisher_name = (publisher.text if publisher is not None else None) or urlparse(url).hostname
        description = clean_html(item.findtext("description") or "")
        record = news_record(title, url, str(publisher_name or ""), published, collected_at, feed_url, description)
        if feed_url == DALLAS_FED_FEED:
            record.update(macro_release=True)
        if feed_url == CUSTOMS_FEED and description:
            # The agency publishes the actual release summary in its timestamped RSS item.
            summary = re.split(r"\s+1\s*\.\s*총\s*괄", description, maxsplit=1)[0]
            record.update(macro_release=True, article_body=summary, content_level="article_excerpt",
                          article_published_at=record["published_at"], article_time_basis="rss_release_timestamp")
        result.append(record)
    return result


def parse_yonhap_archive(data: bytes, feed_url: str, collected_at: datetime) -> list[dict]:
    rows = []
    for entry in BeautifulSoup(data, "html.parser").select(".news-con"):
        link, stamp = entry.select_one("a.tit-news[href]"), entry.select_one(".txt-time")
        if not link or not stamp:
            continue
        url = urlsplit(link["href"])
        receipt = re.fullmatch(r"/view/AKR(\d{8})\d+", url.path)
        if not receipt or url.hostname != "www.yna.co.kr" or url.scheme != "https":
            continue
        try:
            day = datetime.strptime(receipt[1], "%Y%m%d")
            published = datetime.strptime(f"{day.year}-{stamp.get_text(strip=True)}", "%Y-%m-%d %H:%M").replace(tzinfo=KST)
        except ValueError:
            continue
        if published.date() == day.date():
            rows.append(news_record(link.get_text(" ", strip=True), urlunsplit(url._replace(query="", fragment="")),
                                    "연합뉴스", published, collected_at, feed_url))
    return rows


def parse_hankyung_sitemap(root: ET.Element, feed_url: str, collected_at: datetime) -> list[dict]:
    rows = []
    for entry in root.findall("{*}url"):
        url = entry.findtext("{*}loc", "")
        title = entry.findtext("{*}news/{*}title", "")
        stamp = entry.findtext("{*}news/{*}publication_date", "")
        try:
            published = datetime.fromisoformat(stamp)
        except ValueError:
            continue
        if title and published.tzinfo and urlparse(url).hostname == "www.hankyung.com" and url.startswith("https://"):
            rows.append(news_record(title, url, "한국경제", published, collected_at, feed_url))
    return rows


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
        feed["parsed"] = len(items)
        feed["excluded_outside_window"] = sum(not in_window(item, start, cutoff) for item in items)
        for item in items:
            if in_window(item, start, cutoff) and item["id"] not in seen:
                receipt["articles"].append(item)
                seen.add(item["id"])
                feed["accepted"] += 1
    receipt["articles"].sort(key=lambda x: (x["content_level"] != "rss_excerpt",
                                           -datetime.fromisoformat(x["published_at"]).timestamp()))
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
        late = datetime.now(timezone.utc) - cutoff > timedelta(hours=12)
        archive_pages = range(1, 21 if late else 10)
        return [*KR_OFFICIAL_FEEDS, *KR_ECONOMY_FEEDS, HANKYUNG_SITEMAP,
                *(YONHAP_ARCHIVE + str(page) for page in archive_pages),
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
    archive_pages = range(1, 9) if datetime.now(timezone.utc) - cutoff > timedelta(hours=4) else range(1, 3)
    return [*OFFICIAL_FEEDS, *ISSUER_FEEDS, "https://feeds.bbci.co.uk/news/business/rss.xml",
            "https://rss.nytimes.com/services/xml/rss/nyt/Business.xml",
            CNBC_TOP_NEWS,
            *BLOOMBERG_FEEDS,
            "https://www.yna.co.kr/rss/international.xml", "https://www.yna.co.kr/rss/market.xml",
            *(YONHAP_WORLD_ARCHIVE + str(page) for page in archive_pages),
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
                "q": f'("nonfarm payrolls" OR "employment situation" OR "filing delay" OR "NT 10-Q" OR (OpenAI revenue) OR (Anthropic revenue)) after:{after} before:{before}',
                "hl": "en-US", "gl": "US", "ceid": "US:en"}),
            "https://news.google.com/rss/search?" + urlencode({
                "q": f'("미국채" OR "미 국채" OR "국제유가" OR WTI OR 국방수권법 OR "최고준법감시인") (마감 OR 급등 OR 반도체 OR 청문회 OR 국채금리 OR 뉴욕채권) after:{after} before:{before}',
                "hl": "ko", "gl": "KR", "ceid": "KR:ko"}),
            ]


def collect_news(region: str, cutoff: datetime, directory: Path, *, transport=None,
                 covered_through: datetime | None = None) -> dict:
    now = datetime.now(timezone.utc)
    start = max(news_window_start(region, cutoff), covered_through) if covered_through else news_window_start(region, cutoff)
    if start >= cutoff:
        raise ValueError("Prior coverage must precede the information cutoff")
    receipt = {"region": region, "window_start": start.isoformat(), "cutoff": cutoff.isoformat(),
               "collected_at": now.isoformat(), "availability_basis": "publisher_reported_time",
               "point_in_time_archive": False, "feeds": [], "articles": []}
    seen = set()
    directory.mkdir(parents=True, exist_ok=True)
    with httpx.Client(timeout=10, follow_redirects=True, transport=transport,
                      headers={"User-Agent": "ResearchNewsReader/1.0"}) as client:
        def fetch(source):
            index, url = source
            feed = {"url": url}
            items = []
            try:
                response = client.get(url)
                feed["http_status"] = response.status_code
                response.raise_for_status()
                if len(response.content) > 4_000_000:
                    raise ValueError("News source exceeds size budget")
                snapshot = directory / f"feed-{index}.xml"
                snapshot.write_bytes(response.content)
                items = parse_feed(response.content, url, now)
                feed.update(raw_file=snapshot.name, parsed=len(items),
                            raw_sha256=hashlib.sha256(response.content).hexdigest(),
                            excluded_outside_window=sum(not in_window(x, start, cutoff) for x in items))
            except (httpx.HTTPError, ValueError, ET.ParseError) as exc:
                feed["error_type"] = type(exc).__name__
            return feed, items

        # Consume bounded concurrent fetches in source order so direct links win exact-title duplicates.
        with ThreadPoolExecutor(max_workers=4) as pool:
            for feed, items in pool.map(fetch, enumerate(feed_urls(region, cutoff))):
                feed["accepted"] = 0
                for item in items:
                    if in_window(item, start, cutoff) and item["id"] not in seen:
                        receipt["articles"].append(item)
                        seen.add(item["id"])
                        feed["accepted"] += 1
                receipt["feeds"].append(feed)
    receipt["articles"].sort(key=lambda x: (x["content_level"] != "rss_excerpt",
                                           -datetime.fromisoformat(x["published_at"]).timestamp()))
    write_json(directory / "news.json", receipt)
    return receipt
