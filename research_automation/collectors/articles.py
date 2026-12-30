"""Fetch public article bodies without paywall workarounds; keep version metadata."""
from __future__ import annotations

import hashlib
import json
import re
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

from research_automation.llm.audit import write_json

SELECTORS = ("#articletxt", ".story-news.article", ".ArticleBody-articleBody", "#articleBody", "#newsct_article",
             "#article_body", ".news_cnt_detail_wrap", ".main_text", ".wd_news_body",
             ".evergreen-news-body", ".dal-main-content", "article")


def parse_datetime(value) -> Optional[datetime]:
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed if parsed.tzinfo else None
    except ValueError:
        return None


def parse_article(html: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    metadata = {}
    for node in soup.find_all("meta"):
        key = node.get("property") or node.get("name")
        if key:
            metadata[key] = node.get("content")
    published = parse_datetime(metadata.get("article:published_time"))
    modified = parse_datetime(metadata.get("article:modified_time") or metadata.get("og:updated_time"))
    article_body = None
    paywall = False

    def inspect(value):
        nonlocal published, modified, article_body, paywall
        if isinstance(value, list):
            for child in value:
                inspect(child)
        elif isinstance(value, dict):
            kind = value.get("@type", "")
            if any(x in str(kind) for x in ("Article", "NewsArticle", "Reportage")):
                published = published or parse_datetime(value.get("datePublished"))
                modified = modified or parse_datetime(value.get("dateModified"))
                article_body = value.get("articleBody") or article_body
                if value.get("isAccessibleForFree") in (False, "False", "false"):
                    paywall = True
            if "@graph" in value:
                inspect(value["@graph"])

    for script in soup.select('script[type="application/ld+json"]'):
        try:
            inspect(json.loads(script.string or script.get_text()))
        except (ValueError, TypeError):
            continue
    body = None
    for selector in SELECTORS:
        body = soup.select_one(selector)
        if body is not None:
            break
    if body is None and (minutes_link := soup.find("a", href=re.compile(r"^/monetarypolicy/fomcminutes\d{8}\.htm$"))):
        body = minutes_link.find_parent("div", class_="col-sm-8")
    if body:
        for node in body.select("script, style, aside, figure, figcaption, nav, footer, header, form, button, iframe, .img_desc, [class*='imageEmbedCaption'], [class*='imageEmbedCredit']"):
            node.decompose()
        paragraphs = [p.get_text(" ", strip=True) for p in body.find_all("p") if p.get_text(strip=True)]
        paragraphs = [p for p in paragraphs if not (len(p) < 250 and re.match(
            r"(?:In this article|This report is from .*newsletter|Like what you see|You can subscribe here|Sign up)", p,
            re.IGNORECASE))]
        article_body = " ".join(paragraphs) if len(paragraphs) >= 2 else body.get_text(" ", strip=True)
    text = re.sub(r"\s+", " ", str(article_body or "")).strip()
    text = re.sub(r"<(?:앵커|기자)>\s*", "", text)
    if paywall:
        raise ValueError("Article declares a paywall; public preview not treated as full text")
    if len(text) < 150:
        raise ValueError("No substantial article body found")
    return {"body": text, "article_published_at": published.isoformat() if published else None,
            "article_modified_at": modified.isoformat() if modified else None}


def article_time_status(parsed: dict, cutoff: datetime, window_start: datetime | None = None) -> str:
    start = window_start or cutoff - timedelta(hours=24)
    published = parse_datetime(parsed.get("article_published_at"))
    modified = parse_datetime(parsed.get("article_modified_at"))
    if published and published > cutoff or modified and modified > cutoff:
        return "excluded_after_cutoff"
    if (published and published <= start
            and not (modified and start < modified <= cutoff)):
        return "excluded_outside_window"
    return "body_available"


def attach_body(record: dict, parsed: dict, cutoff: datetime, window_start: datetime | None = None) -> None:
    start = window_start or cutoff - timedelta(hours=24)
    record.pop("body", None)
    record["status"] = article_time_status(parsed, cutoff, start)
    record.update({k: v for k, v in parsed.items() if k != "body"})
    if record["status"] == "body_available":
        published = parse_datetime(parsed.get("article_published_at"))
        record.update(body=parsed["body"],
                      time_basis="updated_in_window" if published and published <= start else "published_in_window",
                      version_status="updated_before_cutoff" if parsed.get("article_modified_at") else "modification_time_unknown")


def fed_minutes_policy_text(html: str) -> str:
    paragraphs = BeautifulSoup(html, "html.parser").find_all("p")
    policy = ("In their consideration of monetary policy at this meeting",
              "With regard to the outlook for monetary policy beyond the current meeting",
              "Some participants noted that a 25 basis point")
    sentences = []
    for node in paragraphs:
        text = " ".join(node.get_text(" ", strip=True).split())
        if text.startswith(policy):
            sentences.append(text)
    return "\n".join(sentences)


def fed_minutes_url(url: str, html: str) -> str | None:
    page = urlparse(url)
    if page.hostname != "www.federalreserve.gov" or not page.path.startswith("/newsevents/pressreleases/"):
        return None
    for a in BeautifulSoup(html, "html.parser").find_all("a", href=True):
        if re.fullmatch(r"/monetarypolicy/fomcminutes\d{8}\.htm", a["href"]):
            return urljoin(url, a["href"])
    return None


def replay_articles(directory: Path, cutoff: datetime, window_start: datetime | None = None) -> dict[str, dict]:
    records = json.loads((directory / "articles.json").read_text(encoding="utf-8"))
    for record in records.values():
        if not record.get("raw_file"):
            continue
        raw = Path(record["raw_file"]).read_bytes()
        if hashlib.sha256(raw).hexdigest() != record["raw_sha256"]:
            raise ValueError("Saved article snapshot hash mismatch")
        try:
            parsed = parse_article(raw.decode("utf-8"))
            if record.get("minutes_raw_file"):
                parsed["article_published_at"] = parsed.get("article_published_at") or record["article_published_at"]
                minutes = Path(record["minutes_raw_file"]).read_bytes()
                if hashlib.sha256(minutes).hexdigest() != record["minutes_sha256"]:
                    raise ValueError("Saved minutes snapshot hash mismatch")
                if policy := fed_minutes_policy_text(minutes.decode("utf-8")):
                    parsed["body"] = policy
            attach_body(record, parsed, cutoff, window_start)
        except ValueError as exc:
            record.pop("body", None)
            record.update(status="body_unavailable", reason=str(exc))
    return records


def enrich_articles(candidates: list[dict], cutoff: datetime, directory: Path,
                    max_requests: int = 8,
                    transport: Optional[httpx.BaseTransport] = None,
                    *, window_start: datetime | None = None) -> dict[str, dict]:
    directory.mkdir(parents=True, exist_ok=True)
    result = {}
    count = 0
    obtained_release_bodies = set()
    with httpx.Client(timeout=12, follow_redirects=True, transport=transport,
                      headers={"User-Agent": "ResearchNewsReader/1.0"}) as client:
        for article in candidates:
            url = article["url"]
            if urlparse(url).hostname == "news.google.com":
                continue
            if count >= max_requests:
                break
            release = article.get("body_alternate_event")
            if release in obtained_release_bodies:
                result[article["id"]] = {"id": article["id"], "url": url, "status": "alternate_not_needed"}
                write_json(directory / "articles.json", result)
                continue
            count += 1
            record = {"id": article["id"], "url": url,
                      "collected_at": datetime.now(timezone.utc).isoformat()}
            try:
                response = client.get(url)
                record["http_status"] = response.status_code
                response.raise_for_status()
                if len(response.content) > 3_000_000:
                    raise ValueError("Article exceeds download budget")
                path = directory / (article["id"] + ".html")
                path.write_bytes(response.content)
                record.update(raw_file=str(path), raw_sha256=hashlib.sha256(response.content).hexdigest())
                parsed = parse_article(response.text)
                is_minutes = article.get("title", "").startswith("Minutes of the Federal Open Market Committee")
                if is_minutes and not parsed["article_published_at"]:
                    parsed["article_published_at"] = article.get("published_at")
                if (is_minutes and parsed["article_published_at"]
                        and (minutes_url := fed_minutes_url(url, response.text))
                        and article_time_status(parsed, cutoff, window_start) == "body_available"):
                    try:
                        minutes = client.get(minutes_url)
                        minutes.raise_for_status()
                        if len(minutes.content) > 3_000_000:
                            raise ValueError("Minutes exceed download budget")
                        if policy := fed_minutes_policy_text(minutes.text):
                            minutes_path = directory / (article["id"] + "-minutes.html")
                            minutes_path.write_bytes(minutes.content)
                            record.update(minutes_raw_file=str(minutes_path),
                                          minutes_sha256=hashlib.sha256(minutes.content).hexdigest(),
                                          minutes_url=minutes_url)
                            parsed["body"] = policy
                    except (httpx.HTTPError, ValueError) as error:
                        record["minutes_error"] = type(error).__name__
                attach_body(record, parsed, cutoff, window_start)
            except (httpx.HTTPError, ValueError) as exc:
                record.update(status="body_unavailable", error_type=type(exc).__name__)
                if isinstance(exc, ValueError):
                    record["reason"] = str(exc)
            if release and record["status"] == "body_available":
                obtained_release_bodies.add(release)
            result[article["id"]] = record
            write_json(directory / "articles.json", result)
            time.sleep(0.15)
    return result


def source_excerpt(title: str, body: str, budget: int = 440) -> str:
    """Keep complete sentences; fall back to a title rather than inventing a sentence ending."""
    protected = re.sub(
        r"\b(?:Mr|Mrs|Ms|Dr|Prof|Sen|Rep|Gov|Jr|Sr|vs|etc|U\.S|U\.K|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec|Inc|Corp)\.",
        lambda match: match[0].replace(".", "\ue000"), body)
    parts = [part.replace("\ue000", ".") for part in re.split(r"(?<=[.!?。])\s+", protected)]
    text = title
    for part in parts:
        if re.fullmatch(r"(?:[\w.·-]+\s+){0,5}(?:기자|특파원)(?:\s+[\w.+-]+@[\w.-]+)?", part.strip()):
            continue
        if len(text) + len(part) + 1 > budget:
            continue
        text += "\n" + part
    return text
