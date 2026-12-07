"""Extract verbatim disclosure rows with identifiers; never infer economic impact."""
import hashlib
import io
import re
import warnings
import zipfile

from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning

FIELD_WORDS = ("계약금액", "계약상대", "매출액대비", "매출액 대비", "계약기간", "시작일", "종료일",
               "발행총액", "발행예정", "발행금액", "자금조달", "자금의사용", "시설자금", "운영자금",
               "채무상환", "타법인", "전환가액", "전환청구", "전환비율", "이자율", "표면이자",
               "만기", "신주", "납입일", "상장예정", "유상증자", "자기주식", "취득예정",
               "취득금액", "취득주식수", "취득후", "지분비율", "발행회사",
               "매출액", "영업이익", "당기순이익", "정정사항", "정정대상", "증여금액", "증여가액", "수증자",
               "공급지역", "해지", "해제", "담보", "조건", "기술이전", "임상", "허가",
               "청약결과", "청약률", "청약금액", "발행가", "증여", "권면", "총액")


def is_query_disclosure_reply(title: str) -> bool:
    compact = re.sub(r"\s+", "", title)
    return "조회공시요구" in compact and "에대한답변" in compact


def parse_disclosure_zip(raw: bytes, receipt: str) -> dict:
    facts, all_rows, units, documents = [], [], [], []
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        if sum(x.file_size for x in archive.infolist()) > 15_000_000:
            raise ValueError("Document ZIP exceeds budget")
        for name in archive.namelist():
            if not name.lower().endswith((".xml", ".html", ".htm")):
                continue
            markup = archive.read(name)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", XMLParsedAsHTMLWarning)
                soup = BeautifulSoup(markup, "html.parser")
            for node in soup.select("script,style"):
                node.decompose()
            full_text = " ".join(soup.get_text(" ", strip=True).split())
            documents.append(full_text)
            for match in re.findall(r"[（(]?단위\s*[:：]\s*[^)）\n]{1,35}[)）]?", full_text):
                if match not in units:
                    units.append(match)
            for table_index, table in enumerate(soup.select("table"), 1):
                previous_headers = []
                for row_index, row in enumerate(table.select("tr"), 1):
                    cells = [" ".join(x.get_text(" ", strip=True).split())
                             for x in row.find_all(["td", "th", "te", "tu"], recursive=False)]
                    if not cells:
                        continue
                    row_text = " | ".join(cells)
                    row_id = f"{receipt}:{name}:T{table_index}:R{row_index}"
                    record = {"row_id": row_id, "cells": cells, "evidence_text": row_text,
                              "column_context": previous_headers[-2:]}
                    all_rows.append(record)
                    compact = re.sub(r"\s+", "", " ".join(cells[:2]))
                    # Limit by row size, not by cutting off amounts/periods mid-row.
                    if len(cells) >= 2 and any(cells[1:]) and len(row_text) <= 1200 and any(re.sub(r"\s+", "", w) in compact for w in FIELD_WORDS):
                        facts.append(record)
                    if any(x in row_text for x in ("당해", "전년", "증감", "구분", "정정 전", "정정 후", "정정전", "정정후")):
                        previous_headers.append(row_text)
    if not documents:
        raise ValueError("No readable XML/HTML document in ZIP")
    return {"status": "source_rows_extracted", "method": "python_verbatim_table_rows_no_generated_claims",
            "raw_sha256": hashlib.sha256(raw).hexdigest(), "text": "\n".join(documents),
            "text_characters": sum(map(len, documents)), "units_as_reported": units[:6],
            "facts": facts[:20], "all_rows": all_rows, "no_investment_impact_inference": True}


def filing_priority(row: dict) -> tuple:
    title = row["report_nm"]
    actionable = any(x in title for x in ("주요사항", "공급계약", "영업실적", "잠정", "유상증자",
                                         "전환사채", "자기주식", "임상", "허가", "기술이전", "취득결정"))
    watched = bool(row.get("watchlist"))
    return (watched and is_query_disclosure_reply(title), watched and actionable, actionable,
            watched, row.get("received_at") or "")


def parse_disclosure_html(raw: bytes, receipt: str) -> dict:
    # Reuse the row parser through an in-memory container; provenance remains the actual HTML.
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("original.html", raw)
    result = parse_disclosure_zip(buffer.getvalue(), receipt)
    result.update(raw_sha256=hashlib.sha256(raw).hexdigest(), source_format="public_dart_html")
    return result
