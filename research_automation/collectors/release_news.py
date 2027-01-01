"""Official news candidates with an explicit release or filing timestamp."""

from __future__ import annotations

import io
import json
import re
import xml.etree.ElementTree as ET
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from zoneinfo import ZoneInfo

import httpx
from bs4 import BeautifulSoup

from research_automation.collectors.news import KST, news_record, parse_feed
from research_automation.collectors.sec_edgar import SECEdgarClient, parse_recent_filings
from research_automation.disclosure_facts import is_query_disclosure_reply
from research_automation.llm.audit import write_json

MOTIR_LIST = "https://www.motir.go.kr/kor/article/ATCL3f49a5a8c/"
BOK_STATISTICS = "https://www.bok.or.kr/portal/bbs/B0000501/news.rss"
BOK_MACRO_TITLE = re.compile(r"^\d{4}년.{0,30}(?:국민소득|국내총생산|국제수지|수출입물가|생산자물가|소비자동향조사|금융시장 동향|금융기관 가중평균금리|기업경기조사)")
TRADE_TITLE = re.compile(r"^\d{4}년\s*\d{1,2}월\s*(?:및\s*연간\s*)?수출입\s*동향$")
TRADE_CLOCK = re.compile(r"보도시점\s*:?\s*(\d{4})\.\s*(\d{1,2})\.\s*(\d{1,2})\.?"
                         r"\s*(?:\([가-힣]+\))?\s*(\d{1,2}):(\d{2})")
SEC_ISSUERS = {"1045810": "NVIDIA", "2488": "AMD", "1835632": "Marvell",
               "1769628": "CoreWeave", "1730168": "Broadcom", "789019": "Microsoft"}
BLS_EMPLOYMENT = "https://www.bls.gov/news.release/empsit.nr0.htm"
BLS_EMBARGO = re.compile(r"embargoed until\s*(?:USDL-[\d-]+\s+)?(\d{1,2}:\d{2}\s+[ap]\.m\.)\s*\(ET\)\s*"
                         r"[A-Za-z]+,\s+([A-Za-z]+ \d{1,2}, \d{4})", re.I)
BLS_EMPLOYMENT_FACTS = re.compile(r"^(?:Total nonfarm payroll employment|Both the unemployment rate|"
                                  r"In \w+, average hourly earnings|The change in total nonfarm payroll employment)", re.I)


def trade_release(raw: bytes) -> tuple[datetime, str]:
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        section = archive.getinfo("Contents/section0.xml")
        if section.file_size > 8_000_000:
            raise ValueError("Trade release XML exceeds size budget")
        root = ET.fromstring(archive.read(section))
    paragraphs = ["".join(element.text or "" for element in p.findall("./{*}run/{*}t")).strip()
                  for p in root.findall(".//{*}p")]
    paragraphs = [p for p in paragraphs if p]
    if not (match := TRADE_CLOCK.search(" ".join(paragraphs[:20]))):
        raise ValueError("No official release time")
    published = datetime(*map(int, match.groups()), tzinfo=KST)
    excerpt = " ".join(p for p in paragraphs if p.startswith(("〖총괄〗", "【총괄】", "〖수출〗", "【수출】")))
    if not excerpt:
        raise ValueError("No release summary paragraphs")
    return published, excerpt[:2200]


def collect_bok_macro(start: datetime, cutoff: datetime, directory: Path, *, transport=None) -> dict:
    result = {"articles": [], "errors": []}
    try:
        with httpx.Client(timeout=8, transport=transport) as client:
            response = client.get(BOK_STATISTICS)
            response.raise_for_status()
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "bok-statistics.xml").write_bytes(response.content)
        for article in parse_feed(response.content, BOK_STATISTICS, datetime.now(timezone.utc)):
            published = datetime.fromisoformat(article["published_at"])
            if not start < published <= cutoff or not BOK_MACRO_TITLE.search(article["title"]):
                continue
            if urlsplit(article["url"]).hostname != "www.bok.or.kr":
                continue
            raw_excerpt = article["text"].partition("\n")[2]
            excerpt = " ".join(BeautifulSoup(raw_excerpt, "html.parser").stripped_strings)
            excerpt = "\n".join(" ".join(line.split()) for line in re.split(r"[□◈―]", excerpt.partition("※")[0])
                                if line.strip())
            if not excerpt:
                continue
            record = news_record(article["title"], article["url"], "한국은행", published,
                                 datetime.now(timezone.utc), BOK_STATISTICS, excerpt)
            record.update(source_kind="official", macro_release=True, article_body=excerpt,
                          content_level="article_excerpt", article_published_at=article["published_at"])
            result["articles"].append(record)
    except (httpx.HTTPError, ET.ParseError, ValueError) as error:
        result["errors"].append(type(error).__name__)
    return result


def collect_motir(start: datetime, cutoff: datetime, directory: Path, *, transport=None) -> dict:
    directory.mkdir(parents=True, exist_ok=True)
    result = {"articles": [], "errors": [], "source": "산업통상부"}
    with httpx.Client(timeout=8, transport=transport, follow_redirects=True) as client:
        try:
            for page in range(1, 4):
                response = client.get(MOTIR_LIST, params={"pageIndex": page})
                response.raise_for_status()
                (directory / f"motir-list-{page}.html").write_bytes(response.content)
                candidates = BeautifulSoup(response.text, "html.parser").select(".board-link a[href]")
                for link in candidates:
                    title = link.get_text(" ", strip=True)
                    if not TRADE_TITLE.fullmatch(title):
                        continue
                    row = link.find_parent("tr")
                    days = re.findall(r"\b\d{4}-\d{2}-\d{2}\b", row.get_text(" ", strip=True)) if row else []
                    if not days or not start.astimezone(KST).date().isoformat() <= days[0] <= cutoff.astimezone(KST).date().isoformat():
                        continue
                    url = urljoin(MOTIR_LIST, link["href"]).split("?", 1)[0]
                    if not url.startswith(MOTIR_LIST):
                        continue
                    document = client.get(url)
                    document.raise_for_status()
                    (directory / "motir-document.html").write_bytes(document.content)
                    attachment = next((a for a in BeautifulSoup(document.text, "html.parser").select("a[title][href]")
                                       if ".hwpx 다운로드" in a["title"]), None)
                    if attachment is None:
                        continue
                    download = urljoin(url, attachment["href"])
                    if urlsplit(download).hostname != "www.motir.go.kr":
                        continue
                    file = client.get(download)
                    file.raise_for_status()
                    (directory / "motir-release.hwpx").write_bytes(file.content)
                    published, excerpt = trade_release(file.content)
                    if start < published <= cutoff:
                        record = news_record(title, url, result["source"], published, datetime.now(timezone.utc), MOTIR_LIST)
                        record.update(source_kind="official", content_level="article_excerpt", article_body=excerpt,
                                      article_published_at=published.isoformat(), version_status="modification_time_unknown",
                                      event_key="kr_monthly_trade")
                        result["articles"].append(record)
                        return result
        except (httpx.HTTPError, ValueError, KeyError, ET.ParseError, zipfile.BadZipFile) as error:
            result["errors"].append(type(error).__name__)
    return result


def collect_sec(start: datetime, cutoff: datetime, directory: Path, user_agent: str, *, transport=None) -> dict:
    result = {"source": "SEC EDGAR", "articles": [], "errors": [], "checked": 0}
    if not user_agent:
        result["status"] = "missing_user_agent"
        return result
    try:
        with SECEdgarClient(user_agent, timeout_seconds=5, transport=transport) as client:
            for cik, name in SEC_ISSUERS.items():
                try:
                    data = client.get_submissions(cik)
                    write_json(directory / f"sec-{cik}.json", data)
                    result["checked"] += 1
                    table = data["filings"]["recent"]
                    lookup = {accession: i for i, accession in enumerate(table["accessionNumber"])}
                    for filing in parse_recent_filings(data, forms={"10-K", "10-Q", "8-K", "NT 10-Q", "NT 10-K"}, limit=12):
                        i = lookup[filing.accession_number]
                        published = datetime.fromisoformat(table["acceptanceDateTime"][i].replace("Z", "+00:00"))
                        if not published.tzinfo or not start < published <= cutoff:
                            continue
                        items = str(table.get("items", [""] * len(lookup))[i]).split(",")
                        if filing.form == "8-K" and "2.02" not in {item.strip() for item in items}:
                            continue
                        late_filing = filing.form.startswith("NT ")
                        title = (f"{name} 보고서 제출 지연 공시 ({filing.form})" if late_filing
                                 else f"{name} 실적 공시 ({filing.form})")
                        candidate = news_record(title, filing.url, result["source"], published, datetime.now(timezone.utc), filing.url)
                        candidate.update(source_kind="filing", event_key=f"sec:{cik}:{published.astimezone(KST).date()}",
                                         issuer=name)
                        if late_filing:
                            candidate["event_key"] = f"filing_delay:{name.casefold()}"
                            try:
                                document = client.fetch_document(filing)
                                write_json(directory / f"sec-{filing.accession_number}.json", document)
                                text = " ".join(document["raw_text"].split())
                                sentences = re.split(r"(?<=[.!?])\s+", text)
                                evidence = [line for line in sentences if 25 <= len(line) <= 420 and re.search(
                                    r"material weaknesses?|needs? additional time|within the extension period|"
                                    r"re-evaluat|should no longer be relied upon|unable to file", line, re.I)]
                                if evidence:
                                    candidate.update(article_body="\n".join(evidence[:8]), content_level="article_excerpt",
                                                     article_published_at=published.isoformat())
                            except (RuntimeError, KeyError, ValueError) as error:
                                result["errors"].append({"issuer": name, "form": filing.form, "type": type(error).__name__})
                        result["articles"].append(candidate)
                except (RuntimeError, KeyError, IndexError, ValueError, TypeError) as error:
                    result["errors"].append({"issuer": name, "type": type(error).__name__})
                    if isinstance(error, RuntimeError) and "HTTP 403" in str(error):
                        result["access_status"] = "http_403"
                        break
    except ValueError as error:
        result["errors"].append({"type": type(error).__name__})
    result["status"] = "collected" if result["checked"] else "failed"
    if result["errors"] and result["checked"]:
        result["status"] = "partial"
    return result


def collect_us_employment(start: datetime, cutoff: datetime, directory: Path, *, transport=None) -> dict:
    result = {"articles": [], "url": BLS_EMPLOYMENT, "status": "failed"}
    try:
        with httpx.Client(timeout=6, follow_redirects=True, transport=transport) as client:
            response = client.get(BLS_EMPLOYMENT)
            result["http_status"] = response.status_code
            response.raise_for_status()
        source = BeautifulSoup(response.text, "html.parser").pre
        if source is None or not (match := BLS_EMBARGO.search(source.get_text())):
            raise ValueError("BLS release time missing")
        clock, day = match.groups()
        published = datetime.strptime(f"{day} {clock.replace('.', '')}", "%B %d, %Y %I:%M %p").replace(
            tzinfo=ZoneInfo("America/New_York"))
        if not start < published <= cutoff:
            return {**result, "status": "outside_window"}
        paragraphs = (" ".join(part.split()) for part in re.split(r"\n\s*\n", source.get_text()))
        facts = [paragraph for paragraph in paragraphs if BLS_EMPLOYMENT_FACTS.match(paragraph)]
        if not facts:
            raise ValueError("BLS employment findings missing")
        title = "U.S. Bureau of Labor Statistics: The Employment Situation"
        url = f"https://www.bls.gov/news.release/archives/empsit_{published:%m%d%Y}.htm"
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "bls-employment.html").write_bytes(response.content)
        article = news_record(title, url, "BLS", published, datetime.now(timezone.utc), BLS_EMPLOYMENT)
        article.update(source_kind="official", content_level="article_excerpt",
                       article_body="\n".join(facts), article_published_at=published.isoformat())
        return {**result, "articles": [article], "status": "collected"}
    except (httpx.HTTPError, ValueError) as error:
        result["error_type"] = type(error).__name__
    return result


def collect_fhfa_housing(start: datetime, cutoff: datetime, directory: Path, *, transport=None) -> dict:
    eastern = ZoneInfo("America/New_York")
    day = cutoff.astimezone(eastern)
    url = f"https://www.fhfa.gov/reports/house-price-index/{day:%Y/%m}"
    result = {"articles": [], "url": url, "status": "outside_window"}
    if day.day < 22:  # The official schedule releases the index late each month.
        return result
    try:
        with httpx.Client(timeout=6, transport=transport) as client:
            response = client.get(url)
        if response.status_code == 404:
            return result
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        for node in soup.select('script[type="application/ld+json"]'):
            metadata = json.loads(node.get_text())
            for report in metadata.get("@graph", []):
                if report.get("@type") != "Report" or report.get("@id") != url:
                    continue
                posted = datetime.strptime(report["datePublished"], "%Y-%m-%dT%H:%M:%S%z").astimezone(eastern)
                # The FHFA schedule publishes at 9 a.m. ET. Page metadata can be earlier.
                published = max(posted, posted.replace(hour=9, minute=0, second=0, microsecond=0))
                if not start < published <= cutoff:
                    return result
                body = soup.select_one(".field--name-body")
                paragraph = body.find("p") if body else None
                summary = paragraph.get_text(" ", strip=True) if paragraph else ""
                if "house prices" not in summary.lower() or "percent" not in summary.lower():
                    raise ValueError("FHFA housing release summary missing")
                directory.mkdir(parents=True, exist_ok=True)
                (directory / "fhfa-hpi.html").write_bytes(response.content)
                article = news_record(report["headline"], url, "FHFA", published,
                                      datetime.now(timezone.utc), url, summary)
                article.update(source_kind="official", macro_release=True, content_level="article_excerpt",
                               article_body=summary, article_published_at=published.isoformat())
                return {**result, "articles": [article], "status": "collected"}
        raise ValueError("FHFA report metadata missing")
    except (httpx.HTTPError, KeyError, ValueError) as error:
        return {**result, "status": "failed", "error_type": type(error).__name__}


def material_supply_evidence(title: str, facts: list[dict]) -> list[dict]:
    if "공급계약" not in title or re.search(r"정정|해지|해제", title):
        return []
    amount, sales, share = None, None, None
    for row in facts:
        cells = row.get("cells", [])
        if len(cells) < 2 or len(row["evidence_text"]) > 110:
            continue
        label = re.sub(r"\s+", "", " ".join(cells[:-1]))
        value = cells[-1].strip().rstrip("%").replace(",", "")
        if not re.fullmatch(r"\d+(?:\.\d+)?", value) or float(value) <= 0:
            continue
        if "매출액대비" in label and float(value) >= 10:
            share = row
        elif "최근매출액" in label:
            sales = row
        elif "계약금액" in label:
            amount = row
    return [amount, *([sales] if sales else []), share] if amount and share else []


def dart_news(start: datetime, cutoff: datetime, context: dict) -> list[dict]:
    articles = []
    for filing in context.get("dart", {}).get("filings", []):
        title = filing["report_nm"]
        published = datetime.fromisoformat(filing["received_at"])
        if not start < published <= cutoff or not filing.get("disclosure_facts"):
            continue
        compact = re.sub(r"\s+", "", title)
        facts = filing["disclosure_facts"]["facts"]
        query_reply = filing.get("watchlist") and is_query_disclosure_reply(title)
        subject = None
        if query_reply:
            subject = next((row["cells"][1] for row in facts if len(row.get("cells", [])) == 2
                            and re.sub(r"^\d+\.|\s+", "", row["cells"][0]) == "제목"), None)
            if not subject or not re.search(r"인수|합병|매각|투자|거래정지|상장폐지|공급계약", subject):
                continue
        is_acquisition = "타법인주식및출자증권취득결정" in compact
        watched = filing.get("watchlist") and re.search(r"영업\(잠정\)실적|공급계약|합병결정|신규시설투자", compact)
        contract = material_supply_evidence(compact, facts)
        if not (is_acquisition or watched or contract or query_reply):
            continue
        stage = "unconfirmed" if query_reply and "미확정" in compact else None
        if query_reply:
            answered = [row for row in facts if len(row.get("cells", [])) == 2
                        and re.sub(r"^\d+\.|\s+", "", row["cells"][0]) == "내용"]
            if not any(12 <= len(row["cells"][1]) <= 450 for row in answered):
                continue
        title = f"{filing['corp_name']} {subject or title}"
        evidence = "\n".join(row["evidence_text"] for row in (contract or facts[:3])
                             if len(row["evidence_text"]) <= (480 if query_reply else 110))
        if not evidence:
            continue
        candidate = news_record(title, filing["url"], "DART", published, datetime.now(timezone.utc), filing["url"], evidence)
        candidate.update(source_kind="filing", issuer=filing["corp_name"],
                         content_level="article_excerpt", article_body=evidence,
                         article_published_at=filing["received_at"])
        if stage:
            candidate["disclosure_stage"] = stage
        articles.append(candidate)
    return articles


def official_news(region: str, start: datetime, cutoff: datetime, directory: Path, context: dict,
                  sec_user_agent: str) -> dict:
    result = collect_motir(start, cutoff, directory) if region == "kr" else collect_sec(start, cutoff, directory, sec_user_agent)
    if region == "kr":
        bok = collect_bok_macro(start, cutoff, directory)
        result["articles"].extend(bok.pop("articles"))
        result["bok_statistics"] = bok
        result["articles"].extend(dart_news(start, cutoff, context))
    else:
        employment = collect_us_employment(start, cutoff, directory)
        result["articles"].extend(employment.pop("articles"))
        result["employment_release"] = employment
        housing = collect_fhfa_housing(start, cutoff, directory)
        result["articles"].extend(housing.pop("articles"))
        result["housing_release"] = housing
    write_json(directory / "official.json", result)
    return result
