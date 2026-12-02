"""KIS public security master, read-only rise ranking and observed-news mentions."""
from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx

from research_automation.llm.audit import write_json

MASTER_BASE = "https://new.real.download.dws.co.kr/common/master/"
KIS_BASE = "https://openapi.koreainvestment.com:9443"


def parse_master(raw: bytes, market: str) -> list[dict]:
    tail = 228 if market == "kospi" else 222
    records = []
    for line in raw.decode("cp949").splitlines(keepends=True):
        prefix = line[:-tail]
        code, name = prefix[:9].strip(), prefix[21:].strip()
        if re.fullmatch(r"[0-9A-Z]{6}", code) and name:
            group = line[-tail:][:2]
            records.append({"code": code, "name": name, "market": market,
                            "kind": "etf" if group in {"EF", "EN", "EW"} else "stock"})
    return records


def collect_master(directory: Path) -> dict:
    directory.mkdir(parents=True, exist_ok=True)
    result = {"securities": [], "errors": [], "collected_at": datetime.now(timezone.utc).isoformat()}
    with httpx.Client(timeout=12, follow_redirects=True) as client:
        for market in ("kospi", "kosdaq"):
            path = directory / f"{market}.zip"
            try:
                if not path.exists() or datetime.now().timestamp() - path.stat().st_mtime > 86400:
                    response = client.get(MASTER_BASE + market + "_code.mst.zip")
                    response.raise_for_status()
                    path.write_bytes(response.content)
                with zipfile.ZipFile(path) as archive:
                    if sum(x.file_size for x in archive.infolist()) > 10_000_000:
                        raise ValueError("Master exceeds local budget")
                    name = next(n for n in archive.namelist() if n.endswith(".mst"))
                    result["securities"].extend(parse_master(archive.read(name), market))
            except (httpx.HTTPError, ValueError, zipfile.BadZipFile, StopIteration, UnicodeError) as exc:
                result["errors"].append({"market": market, "error_type": type(exc).__name__})
    write_json(directory / "master.json", result)
    return result


def company_patterns(securities: list[dict]) -> list[tuple[re.Pattern, str]]:
    aliases = []
    for security in securities:
        names = {re.sub(r"\s+", "", name) for name in [security["name"], *security.get("aliases", [])]}
        aliases.extend((name, security["code"]) for name in names if len(name) >= 3)
    patterns = []
    for name, code in sorted(aliases, key=lambda item: (-len(item[0]), item)):
        pattern = r"[ \t]*".join(map(re.escape, name))
        if name.isascii():
            pattern = r"(?<![A-Za-z0-9])" + pattern + r"(?![A-Za-z0-9])"
        patterns.append((re.compile(pattern, re.IGNORECASE), code))
    return patterns


def company_spans(text: str, patterns: list[tuple[re.Pattern, str]]) -> list[tuple[int, int, str]]:
    # Longest non-overlapping company name wins: 에코프로비엠 does not also count as 에코프로.
    spans = []
    for pattern, code in patterns:
        for match in pattern.finditer(text):
            left, right = match.span()
            if not any(left < end and start < right for start, end, _ in spans):
                spans.append((left, right, code))
    return sorted(spans)


def count_mentions(news: dict, securities: list[dict]) -> list[dict]:
    by_code = {x["code"]: x for x in securities}
    patterns = company_patterns(securities)
    counts = {}
    for article in news["articles"]:
        headline = article["title"]
        suffix = " - " + article["publisher"]
        headline = headline.removesuffix(suffix)
        text = headline + "\n" + (article.get("article_body") or "")
        mentioned = {code for _, _, code in company_spans(text, patterns)}
        for code in mentioned:
            row = counts.setdefault(code, {**by_code[code], "article_count": 0, "publishers": set(), "articles": [], "seen": set()})
            identity = article.get("id") or article["url"]
            if identity in row["seen"]:
                continue
            row["seen"].add(identity)
            row["article_count"] += 1
            row["publishers"].add(article["publisher"])
            row["articles"].append({k: article[k] for k in ("title", "url", "publisher", "published_at")})
    for row in counts.values():
        row["publisher_count"] = len(row.pop("publishers"))
        row.pop("seen")
    return sorted(counts.values(), key=lambda x: (-x["article_count"], -x["publisher_count"], x["code"]))


def private_token(client: httpx.Client, credentials: dict, cache: Path) -> str:
    identity = hashlib.sha256(credentials["KIS_APP_KEY"].encode()).hexdigest()[:16]
    path = cache / ("kis-" + identity + ".json")
    if path.exists():
        saved = json.loads(path.read_text())
        if datetime.now(timezone.utc) < datetime.fromisoformat(saved["expires_at"]):
            return saved["token"]
    response = client.post(KIS_BASE + "/oauth2/tokenP", json={"grant_type": "client_credentials",
        "appkey": credentials["KIS_APP_KEY"], "appsecret": credentials["KIS_APP_SECRET"]})
    response.raise_for_status()
    payload = response.json()
    token = payload["access_token"]
    saved = {"token": token, "expires_at": (datetime.now(timezone.utc) +
             timedelta(seconds=max(0, int(payload.get("expires_in", 86400)) - 300))).isoformat()}
    cache.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(dir=cache)
    try:
        with os.fdopen(fd, "w") as output:
            json.dump(saved, output)
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)
    return token


def collect_risers(credentials: dict, cutoff: datetime, directory: Path, transport=None) -> dict:
    result = {"status": "missing_credentials", "collected_at": datetime.now(timezone.utc).isoformat(),
              "cutoff": cutoff.isoformat(), "availability": "current_snapshot_not_historical_ranking", "securities": []}
    if not credentials.get("KIS_APP_KEY") or not credentials.get("KIS_APP_SECRET"):
        write_json(directory / "risers.json", result)
        return result
    try:
        with httpx.Client(timeout=12, transport=transport) as client:
            token = private_token(client, credentials, Path.home() / ".cache/research-automation/private")
            params = {"fid_cond_mrkt_div_code": "J", "fid_cond_scr_div_code": "20170",
                      "fid_input_iscd": "0000", "fid_rank_sort_cls_code": "0", "fid_input_cnt_1": "0",
                      "fid_prc_cls_code": "0", "fid_input_price_1": "0", "fid_input_price_2": "1000000",
                      "fid_vol_cnt": "100000", "fid_trgt_cls_code": "0", "fid_trgt_exls_cls_code": "0",
                      "fid_div_cls_code": "0", "fid_rsfl_rate1": "0", "fid_rsfl_rate2": "100"}
            response = client.get(KIS_BASE + "/uapi/domestic-stock/v1/ranking/fluctuation", params=params,
                headers={"authorization": "Bearer " + token, "appkey": credentials["KIS_APP_KEY"],
                         "appsecret": credentials["KIS_APP_SECRET"], "tr_id": "FHPST01700000", "custtype": "P"})
            response.raise_for_status()
            payload = response.json()
            if payload.get("rt_cd") != "0":
                result["api_status"] = payload.get("msg_cd")
                raise ValueError("Ranking API returned a non-success status")
            write_json(directory / "raw.json", payload)
            for row in payload.get("output", []):
                code = row.get("stck_shrn_iscd", "")
                if re.fullmatch(r"\d{6}", code):
                    result["securities"].append({"code": code, "name": row.get("hts_kor_isnm", code),
                        "current_change_pct": float(row["prdy_ctrt"]), "current_price": float(row["stck_prpr"]),
                        "volume": float(row.get("acml_vol") or 0)})
            result["securities"].sort(key=lambda x: -x["current_change_pct"])
            result["status"] = "collected"
    except (httpx.HTTPError, ValueError, KeyError, TypeError) as exc:
        result.update(status="failed", error_type=type(exc).__name__)
    write_json(directory / "risers.json", result)
    return result
