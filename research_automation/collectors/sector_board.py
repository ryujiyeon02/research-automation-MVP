"""Configured sector ETF/representative returns plus bounded dynamic stock discovery."""
from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx

from research_automation.collectors.meritz import MeritzClient
from research_automation.collectors.stock_discovery import (
    collect_master,
    collect_risers,
    count_mentions,
)
from research_automation.llm.audit import write_json


def return_record(security: dict, rows: list[dict], cutoff: datetime) -> dict:
    prices = [x for x in rows if x.get("observed_at") and x["observed_at"] <= cutoff.date().isoformat()
              and x.get("close") is not None]
    prices.sort(key=lambda x: x["observed_at"])
    record = dict(security, status="missing", url="https://finance.naver.com/item/main.naver?code=" + security["code"])
    if not prices:
        return record
    last = prices[-1]
    record.update(status="ok", date=last["observed_at"], close=last["close"], volume=last.get("volume"),
                  session_match=last["observed_at"] == cutoff.date().isoformat(),
                  previous_date=prices[-2]["observed_at"] if len(prices) > 1 else None,
                  change_pct=(last["close"] / prices[-2]["close"] - 1) * 100 if len(prices) > 1 and prices[-2]["close"] else None,
                  return_5d_pct=(last["close"] / prices[-6]["close"] - 1) * 100 if len(prices) > 5 and prices[-6]["close"] else None,
                  source="메리츠 KRX 정규장 수정주가", volume_scope="KRX+NXT combined, not KRX turnover")
    return record


def collect_sector_board(credentials: dict, config: dict, cutoff: datetime, news: dict, directory: Path) -> dict:
    result = {"collected_at": datetime.now(timezone.utc).isoformat(), "cutoff": cutoff.isoformat(),
              "status": "missing_credentials", "prices": [], "surge_threshold_pct": config.get("surge_threshold_pct", 10),
              "representative_method": "user_interest_curated_not_market_cap_ranking"}
    master = collect_master(directory / "master")
    merged = {x["code"]: x for x in master["securities"]}
    merged.update({x["code"]: x for x in config["securities"]})
    mentions = count_mentions(news, [x for x in merged.values() if x.get("kind") != "etf"])
    result["mentions"] = mentions[:10]
    result["mentioned_securities"] = [
        {k: x[k] for k in ("name", "code", "aliases") if k in x} for x in mentions
    ]
    result["master_count"] = len(master["securities"])
    result["master_errors"] = master["errors"]
    result["ranking"] = collect_risers(credentials, cutoff, directory / "ranking")
    representatives = {x["code"]: x for x in config["securities"]}
    dynamic = []
    candidates = result["ranking"]["securities"][:5] + mentions[:5]
    for row in candidates:
        if row["code"] not in representatives and row["code"] not in {x["code"] for x in dynamic}:
            dynamic.append({"code": row["code"], "name": row["name"], "group": "동적 발견", "kind": "stock"})
    dynamic = dynamic[:config.get("max_dynamic_securities", 8)]
    result["dynamic_securities"] = dynamic
    result["sectors"] = config["sectors"]
    universe = [x["etf"] for x in config["sectors"]] + config["securities"] + dynamic
    if credentials.get("MERITZ_APP_KEY") and credentials.get("MERITZ_APP_SECRET"):
        try:
            with MeritzClient(credentials["MERITZ_APP_KEY"], credentials["MERITZ_APP_SECRET"],
                              timeout_seconds=12, min_interval_seconds=.25) as client:
                for security in universe:
                    try:
                        prices = client.domestic_daily(security["code"], cutoff.date()-timedelta(days=18), cutoff.date())
                        write_json(directory / "prices" / (security["code"] + ".json"), prices)
                        result["prices"].append(return_record(security, prices, cutoff))
                    except (httpx.HTTPError, ValueError, RuntimeError) as exc:
                        result["prices"].append(dict(security, status="failed", error_type=type(exc).__name__))
            available = sum(row.get("session_match", False) for row in result["prices"])
            result["status"] = "collected" if available == len(universe) else "partial" if available else "failed"
        except (httpx.HTTPError, ValueError, RuntimeError) as exc:
            result.update(status="failed", error_type=type(exc).__name__)
    # A current ranking nominates candidates only. Historical returns come from requested-day daily bars.
    result["surges"] = sorted([x for x in result["prices"] if x.get("session_match") and x.get("kind") != "etf"
                              and x.get("change_pct") is not None and x["change_pct"] >= result["surge_threshold_pct"]],
                             key=lambda x: -x["change_pct"])
    result["surge_scope"] = "configured_and_current_discovered_candidates_not_historical_whole_market_ranking"
    write_json(directory / "sectors.json", result)
    return result
