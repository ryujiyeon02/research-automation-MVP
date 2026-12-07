"""OpenDART list/document collection, joined to DART's public receipt clock."""
import re
import time
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import httpx
from bs4 import BeautifulSoup

from research_automation.disclosure_facts import (
    filing_priority,
    is_query_disclosure_reply,
    parse_disclosure_html,
    parse_disclosure_zip,
)
from research_automation.llm.audit import write_json

KST = ZoneInfo("Asia/Seoul")
IMPORTANT = ("주요사항", "유상증자", "무상증자", "증권신고", "잠정", "영업실적", "공급계약",
             "신규시설", "자기주식", "합병", "분할", "전환사채", "거래정지", "횡령", "감사의견",
             "타법인주식및출자증권취득결정", "투자판단관련주요경영사항", "임상", "품목허가", "기술이전")


def is_earnings_release(title: str) -> bool:
    compact = re.sub(r"\s+", "", title)
    return "예고" not in compact and any(label in compact for label in (
        "영업(잠정)실적", "영업잠정실적", "영업실적(공정공시)",
    ))


def enrich_original(client, key: str, row: dict, directory: Path) -> None:
    receipt = row["rcept_no"]
    path = directory / (receipt + ".zip")
    if not path.exists():
        response = client.get("https://opendart.fss.or.kr/api/document.xml", params={
            "crtfc_key": key, "rcept_no": receipt})
        response.raise_for_status()
        path.write_bytes(response.content)
    try:
        html_path = directory / (receipt + ".html")
        if html_path.exists():
            facts = parse_disclosure_html(html_path.read_bytes(), receipt)
        else:
            facts = parse_disclosure_zip(path.read_bytes(), receipt)
            facts["source_format"] = "opendart_zip"
    except zipfile.BadZipFile:
        # Some exchange/attachment reports return API status 014, not an original ZIP.
        response = client.get("https://dart.fss.or.kr/dsaf001/main.do", params={"rcpNo": receipt})
        response.raise_for_status()
        (directory / (receipt + "-viewer.html")).write_text(response.text, encoding="utf-8")
        pattern = r'''viewDoc\(\s*["']''' + re.escape(receipt) + r'''["']\s*,\s*["'](\d+)["']\s*,\s*["']0["']\s*,\s*["']0["']\s*,\s*["']0["']\s*,\s*["']([^"']+)["']'''
        match = re.search(pattern, response.text)
        if not match:
            raise ValueError("No full-document public viewer reference")
        response = client.get("https://dart.fss.or.kr/report/viewer.do", params={
            "rcpNo": receipt, "dcmNo": match[1], "eleId": "0", "offset": "0", "length": "0", "dtd": match[2]})
        response.raise_for_status()
        (directory / (receipt + ".html")).write_bytes(response.content)
        facts = parse_disclosure_html(response.content, receipt)
    if is_query_disclosure_reply(row.get("report_nm", "")):
        labels = {"제목", "내용", "재공시예정일"}
        facts["facts"] = [item for item in facts["all_rows"] if len(item["cells"]) == 2
                          and re.sub(r"^\d+\.|\s+", "", item["cells"][0]) in labels]
    (directory / (receipt + ".txt")).write_text(facts.pop("text"), encoding="utf-8")
    write_json(directory / (receipt + "-facts.json"), facts)
    facts.pop("all_rows")
    row.update(original_status="downloaded", disclosure_facts=facts,
               text_characters=facts["text_characters"], raw_sha256=facts["raw_sha256"])


def parse_receipt_times(html: str, requested_day) -> dict[str, str]:
    result = {}
    for row in BeautifulSoup(html, "html.parser").select("table tr"):
        text = row.get_text(" ", strip=True)
        clock = re.search(r"\b((?:[01]\d|2[0-3]):[0-5]\d)\b", text)
        receipt = re.search(r"rcpNo=(\d{14})", str(row))
        if clock and receipt and requested_day.strftime("%Y.%m.%d") in text:
            stamp = datetime.fromisoformat(requested_day.isoformat() + "T" + clock[1]).replace(tzinfo=KST)
            result[receipt[1]] = stamp.isoformat()
    return result


def collect_disclosures(key: str, watchlist: list[dict], cutoff: datetime, directory: Path, transport=None, max_documents=5) -> dict:
    result = {"status": "missing_credentials", "collected_at": datetime.now(timezone.utc).isoformat(),
              "cutoff": cutoff.isoformat(), "filings": [], "reference_filings": [],
              "coverage_truncated": False, "errors": []}
    if not key:
        write_json(directory / "dart.json", result)
        return result
    start = cutoff - timedelta(hours=24)
    codes = {x["code"] for x in watchlist} | {"005930", "000660"}
    candidates = {}
    clocks = {}
    successful_lists = 0
    with httpx.Client(timeout=12, follow_redirects=True, transport=transport) as client:
        def get_list(url, params):
            try:
                return client.get(url, params=params)
            except (httpx.ConnectError, httpx.ConnectTimeout, httpx.ReadTimeout, httpx.RemoteProtocolError):
                time.sleep(0.5)
                return client.get(url, params=params)

        for market in ("Y", "K"):
            for page in range(1, 9):
                try:
                    response = get_list("https://opendart.fss.or.kr/api/list.json", {
                        "crtfc_key": key, "bgn_de": start.strftime("%Y%m%d"),
                        "end_de": cutoff.strftime("%Y%m%d"), "corp_cls": market,
                        "page_count": 100, "page_no": page})
                    response.raise_for_status()
                    data = response.json()
                    # Responses do not contain the key. Never persist the request URL/query.
                    write_json(directory / f"list-{market}-{page}.json", data)
                    if data.get("status") == "013":
                        successful_lists += 1
                        break
                    if data.get("status") != "000":
                        result["errors"].append({"operation": "list", "api_status": data.get("status")})
                        break
                    successful_lists += 1
                    for row in data.get("list", []):
                        row["report_nm"] = " ".join(row.get("report_nm", "").split())
                        if (row.get("stock_code") in codes or is_earnings_release(row["report_nm"])
                                or any(x in row["report_nm"] for x in IMPORTANT)):
                            candidates[row["rcept_no"]] = row
                    if page >= int(data.get("total_page", 1)):
                        break
                    if page == 8:
                        result["coverage_truncated"] = True
                    time.sleep(0.15)
                except (httpx.HTTPError, ValueError) as exc:
                    result["errors"].append({"operation": "list", "error_type": type(exc).__name__})
                    break
        day = start.date()
        while day <= cutoff.date():
            for market in ("Y", "K"):
                seen = set()
                for page in range(1, 9):
                    try:
                        response = get_list(f"https://dart.fss.or.kr/dsac001/main{market}.do", {
                            "selectDate": day.strftime("%Y.%m.%d"), "currentPage": page, "maxResults": 100})
                        response.raise_for_status()
                        times = parse_receipt_times(response.text, day)
                        (directory / f"clock-{market}-{day}-{page}.html").parent.mkdir(parents=True, exist_ok=True)
                        (directory / f"clock-{market}-{day}-{page}.html").write_text(response.text, encoding="utf-8")
                        fresh = set(times) - seen
                        if not fresh:
                            break
                        clocks.update(times)
                        seen.update(times)
                        if len(BeautifulSoup(response.text, "html.parser").select("table tr")) - 1 < 100:
                            break
                        if times and min(datetime.fromisoformat(x) for x in times.values()) <= start:
                            break
                        if page == 8:
                            result["coverage_truncated"] = True
                        time.sleep(0.15)
                    except (httpx.HTTPError, ValueError) as exc:
                        result["errors"].append({"operation": "receipt_clock", "error_type": type(exc).__name__})
                        break
            day += timedelta(days=1)
        for receipt, row in candidates.items():
            row.update(url="https://dart.fss.or.kr/dsaf001/main.do?rcpNo=" + receipt,
                       received_at=clocks.get(receipt), watchlist=row.get("stock_code") in codes)
            if not row["received_at"]:
                result["reference_filings"].append(row)
            elif start < datetime.fromisoformat(row["received_at"]) <= cutoff:
                result["filings"].append(row)
        result["filings"].sort(key=filing_priority, reverse=True)
        for row in result["filings"][:max_documents]:
            try:
                enrich_original(client, key, row, directory)
            except (httpx.HTTPError, ValueError, OSError, LookupError, zipfile.BadZipFile) as exc:
                row.update(original_status="failed", error_type=type(exc).__name__)
    if successful_lists:
        result["status"] = "partial" if result["errors"] or result["coverage_truncated"] else "collected"
    else:
        result["status"] = "failed"
    result["receipt_time_matched"] = len(clocks)
    write_json(directory / "dart.json", result)
    return result
