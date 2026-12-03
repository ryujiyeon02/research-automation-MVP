"""Build both local economic maps from completed sessions and saved briefing sources."""
from __future__ import annotations

import argparse
import csv
import fcntl
import hashlib
import json
import math
import re
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from urllib.parse import quote, urlencode, urlsplit
from zoneinfo import ZoneInfo

ZONES = {"kr": ZoneInfo("Asia/Seoul"), "us": ZoneInfo("America/New_York")}
MARKETS = {"kr": "한국", "us": "미국"}
BENCHMARKS = {"kr": "^KS11", "us": "^GSPC"}


def quote_history_url(symbol):
    return f"https://finance.yahoo.com/quote/{quote(symbol, safe='')}/history/"


def load_object(path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_watchlist(root):
    """Use the same Korean representative securities as the daily briefing."""
    config = root / "config"
    brief = load_object(config / "brief_watchlist.json")
    watchlist = {}
    for sector in brief["sectors"]:
        group = sector["name"]
        rows = [sector["etf"], *(row for row in brief["securities"] if row["group"] == group)]
        entries = []
        for row in rows:
            symbol = f'{row["code"]}.{row.get("quote_exchange", "KS")}'
            entries.append(dict(symbol=symbol, name=row["name"], market="kr",
                                role="업종 ETF" if row["kind"] == "etf" else "대표 종목",
                                aliases=row.get("aliases", []),
                                source=row.get("official_url") or quote_history_url(symbol)))
        watchlist[group] = entries
    return watchlist | load_object(config / "economic_map_watchlist.json")


def fetch_chart(symbol, end):
    start = end - timedelta(days=25)
    params = urlencode({"period1": int(start.timestamp()), "period2": int(end.timestamp()) + 1,
                        "interval": "1d"})
    endpoint = f"https://query2.finance.yahoo.com/v8/finance/chart/{quote(symbol, safe='')}"
    for query in ("range=1mo&interval=1d", params):
        result = subprocess.run(
            ["/usr/bin/curl", "--fail", "--silent", "--show-error", "--location", "--max-time", "6",
             "--user-agent", "Mozilla/5.0", f"{endpoint}?{query}"], capture_output=True, check=False)
        if result.returncode == 0:
            try:
                data = json.loads(result.stdout)["chart"]["result"][0]
                if data.get("timestamp") and datetime.fromtimestamp(data["timestamp"][0], timezone.utc).date() <= start.date() + timedelta(days=13):
                    return data
            except (ValueError, KeyError, IndexError, TypeError):
                continue
    return {}


def completed_closes(chart, market, as_of):
    if not chart:
        return {}
    closes = {}
    current_end = chart.get("meta", {}).get("currentTradingPeriod", {}).get("regular", {}).get("end")
    regular_end = datetime.fromtimestamp(current_end, ZONES[market]) if current_end else None
    values = chart["indicators"]["quote"][0]["close"]
    for stamp, value in zip(chart["timestamp"], values):
        day = datetime.fromtimestamp(stamp, ZONES[market]).date()
        end_time = time(15, 30) if market == "kr" else time(16)
        # The published regular session boundary also handles special close times when dated.
        close_time = regular_end if regular_end and regular_end.date() == day else datetime.combine(day, end_time, ZONES[market])
        if day.weekday() < 5 and close_time <= as_of and value and math.isfinite(value):
            closes[day.isoformat()] = float(value)
    return closes


def market_window(benchmark_bars, previous=None):
    if len(benchmark_bars) < 6:
        raise ValueError("기준 지수 종가 6개가 필요합니다 (5거래일 및 직전 기준 종가).")
    days = set(benchmark_bars)
    if previous:
        # A previously verified session remains valid if a later response omits its index close.
        days.update([previous["baseline"], *previous["days"]])
    days = sorted(days)[-6:]
    return {"days": days[1:], "baseline": days[0]}


def calculate_returns(bars, window):
    days = [window["baseline"], *window["days"]]
    changes = {}
    for previous, day in zip(days, days[1:]):
        changes[day] = round(100 * (bars[day] / bars[previous] - 1), 2) if previous in bars and day in bars else None
    aggregate = None
    if days[0] in bars and days[-1] in bars:
        aggregate = round(100 * (bars[days[-1]] / bars[days[0]] - 1), 2)
    return {"daily": changes, "return_pct": aggregate, "close": bars.get(days[-1])}


def window_contains(day, market, windows, as_of):
    return windows[market]["days"][0] <= day <= as_of.astimezone(ZONES["kr"]).date().isoformat()


def read_seed(path, windows, as_of):
    events, links = {}, []
    if not path.exists():
        return events, links
    with path.open(encoding="utf-8") as source:
        for record, *values in csv.reader(source, delimiter="\t"):
            if record == "E":
                key, day, market, category, title, note = values
                if window_contains(day, market, windows, as_of):
                    events[key] = dict(id=key, day=day, market=market, category=category,
                                       title=title, note=note, sources=[])
            elif record == "S":
                key, day, publisher, kind, note, url = values
                if key in events and window_contains(day, events[key]["market"], windows, as_of):
                    events[key]["sources"].append(dict(day=day, publisher=publisher, kind=kind, note=note, url=url))
            elif record == "R":
                source, target, relation, note, url = values
                if source in events and target in events:
                    links.append(dict(source=source, target=target, relation=relation, note=note, url=url))
    return {key: event for key, event in events.items() if event["sources"]}, links


def topic_symbols(title, watchlist):
    matches = []
    for category, securities in watchlist.items():
        for stock in securities:
            aliases = [stock["name"], *stock["aliases"]]
            if stock["market"] == "us":
                aliases.append(stock["symbol"])
            if any(re.search(r"(?<![A-Za-z0-9])" + re.escape(alias) + r"(?![A-Za-z0-9])",
                             title, re.IGNORECASE) for alias in aliases):
                matches.append((category, stock["symbol"]))
    return matches


def event_id(prefix, key):
    return prefix + "_" + hashlib.sha256(key.encode()).hexdigest()[:16]


def valid_url(value):
    parts = urlsplit(value)
    return parts.scheme in {"http", "https"} and bool(parts.hostname)


def add_archive_sources(root, events, watchlist, windows, as_of):
    """Include each available briefing once, reusing saved RSS and verified DART rows."""
    runs = {}
    for path in sorted((root / "data" / "daily_briefs").glob("*/*/*/news/news.json")):
        report_day, run_id, market = path.parts[-5:-2]
        if market in windows and window_contains(report_day, market, windows, as_of):
            news = load_object(path)
            cutoff = datetime.fromisoformat(news["cutoff"])
            if cutoff <= as_of and news["articles"]:
                runs[(report_day, market)] = (path.parents[1], news)
    seen = {entry["url"] for event in events.values() for entry in event["sources"]}
    for (_, market), (directory, news) in sorted(runs.items()):
        cutoff = datetime.fromisoformat(news["cutoff"])
        selection_path = directory / "selected.json"
        selected = load_object(selection_path)[:4] if selection_path.exists() else news["articles"][:4]
        selected_ids = {item["id"] for item in selected}
        topics = Counter()
        for article in [*selected, *news["articles"]]:
            title = article.get("title", "")
            url = article.get("canonical_url") or article.get("url", "")
            matches = topic_symbols(title, watchlist)
            category = matches[0][0] if matches else ""
            if not category and re.search(r"\bdata[ -]cent(?:er|re)s?\b|데이터\s*센터", title, re.I):
                category = "데이터센터"
            elif not category and re.search(r"\bneo[ -]?clouds?\b|네오클라우드", title, re.I):
                category = "네오클라우드"
            if article["id"] not in selected_ids and (not category or topics[category] >= 3):
                continue
            published = datetime.fromisoformat(article.get("article_published_at") or article["published_at"])
            day = published.astimezone(ZONES["kr"]).date().isoformat()
            if url in seen or not valid_url(url) or published > cutoff or not window_contains(day, market, windows, as_of):
                continue
            key = event_id("news", url)
            seen.add(url)
            if category:
                topics[category] += 1
            note = "브리핑에서 수집한 기사 제목입니다. 종목 연결은 문서의 언급을 나타냅니다."
            events[key] = dict(id=key, day=day, market=market, category=category or MARKETS[market] + " 증시",
                               title=title, note=note, sources=[dict(
                                   day=day, publisher=article.get("publisher") or urlsplit(url).hostname,
                                   kind="기사", note=title, url=url)])
        dart_path = directory / "context" / "context.json"
        if not dart_path.exists() or market != "kr":
            continue
        dart = load_object(dart_path).get("dart", {})
        verified = [item for item in dart.get("filings", []) if item.get("original_status") == "downloaded"]
        for item in verified[:5]:
            stamp = datetime.fromisoformat(item["received_at"])
            day = stamp.astimezone(ZONES["kr"]).date().isoformat()
            url = item["url"]
            if url in seen or not valid_url(url) or stamp > cutoff or not window_contains(day, market, windows, as_of):
                continue
            title = f'{item["corp_name"]} {item["report_nm"]}'
            matches = topic_symbols(title, watchlist)
            note = "브리핑에서 원문을 수집한 DART 공시입니다."
            key = event_id("dart", item["rcept_no"])
            seen.add(url)
            events[key] = dict(id=key, day=day, market=market, category=matches[0][0] if matches else "기업·섹터",
                               title=title, note=note, sources=[dict(day=day, publisher="DART",
                               kind="한국 공시", note=title, url=url)])
    return sorted({report_day for report_day, _ in runs})


def build_exports(stage, events, links, windows, stocks, watchlist, template, as_of, archive_days):
    from graphify.build import build_from_json
    from graphify.cluster import cluster
    from graphify.export import generate_html, to_json

    nodes, edges = {}, {}
    def add_node(key, label, kind, url=""):
        nodes[key] = dict(id=key, label=label, file_type=kind, source_file=url)

    def add_edge(source, target, relation, evidence, url, confidence):
        edges[(source, target)] = dict(source=source, target=target, relation=relation,
                                      evidence=evidence, source_file=url, source_url=url,
                                      confidence=confidence)

    for stock in stocks:
        group_id = event_id("sector", stock["category"])
        add_node(group_id, stock["category"], "concept")
        add_node(stock["symbol"], stock["name"] + " (" + stock["symbol"] + ")", "concept", stock["source"])
        add_edge(group_id, stock["symbol"], "관심 종목", stock["role"], stock["source"], "EXTRACTED")

    for event in events.values():
        key = event["id"]
        sources = event["sources"]
        first_url = sources[0]["url"]
        add_node(key, event["title"], "concept", first_url)
        event["stocks"] = sorted({symbol for _, symbol in topic_symbols(
            " ".join([event["title"], event["note"], *(source["note"] for source in sources)]), watchlist)})
        event["links"] = []
        for source in sources:
            source_id = event_id("source", source["url"])
            source["id"] = source_id
            add_node(source_id, f'{source["publisher"]} · {source["day"][5:]} · {source["kind"]} · {event["title"][:36]}',
                     "document", source["url"])
            add_edge(source_id, key, "출처", source["note"], source["url"], "EXTRACTED")
        for symbol in event["stocks"]:
            add_edge(key, symbol, "문서에 언급", event["title"], first_url, "EXTRACTED")
        if event["category"] in watchlist:
            add_edge(key, event_id("sector", event["category"]), "주제", event["title"], first_url, "INFERRED")
    by_symbol = defaultdict(list)
    for event in sorted(events.values(), key=lambda item: item["day"], reverse=True):
        for symbol in event["stocks"]:
            by_symbol[symbol].append(event)
    known_pairs = {frozenset((link["source"], link["target"])) for link in links}
    for symbol, related_events in by_symbol.items():
        for latest, earlier in zip(related_events, related_events[1:]):
            pair = frozenset((latest["id"], earlier["id"]))
            earlier_url = earlier["sources"][0]["url"]
            if pair in known_pairs or earlier_url in {item["url"] for item in latest["sources"]}:
                continue
            links.append(dict(source=latest["id"], target=earlier["id"], relation="같은 종목 언급",
                              note=f"{symbol}이 두 자료에 언급됐습니다.", url=earlier_url))
            known_pairs.add(pair)

    for link in links:
        source, target = link["source"], link["target"]
        if source in events and target in events:
            events[source]["links"].append(link)
            events[target]["links"].append(link)
            add_edge(source, target, link["relation"], link["note"], link["url"],
                     "EXTRACTED" if link["relation"] == "기사의 설명" else "INFERRED")

    graph = build_from_json({"nodes": list(nodes.values()), "edges": list(edges.values())}, directed=True)
    for pair, edge in edges.items():
        graph.edges[pair].update(evidence=edge["evidence"], source_url=edge["source_url"])
    groups = cluster(graph)
    output = stage / "graphify-out"
    output.mkdir()
    to_json(graph, groups, str(output / "graph.json"), force=True)
    graph_html = output / "graph.html"
    generate_html(graph, groups, str(graph_html))
    html = graph_html.read_text(encoding="utf-8")
    html = re.sub(r"<title>.*?</title>", "<title>경제 연결 지도 · Graphify</title>", html, count=1)
    html = html.replace("<head>", '<head>\n<meta name="viewport" content="width=device-width, initial-scale=1">', 1)
    # Keep the graph usable when embedded in the narrow economic-map view.
    html = html.replace("</style>", """
  @media (max-width: 650px) {
    body { flex-direction: column; }
    #graph { min-height: 56vh; }
    #sidebar { width: 100%; max-height: 44vh; overflow: auto; border-left: 0; }
  }
</style>""", 1)
    graph_html.write_text(html, encoding="utf-8")
    data = dict(
        refreshed=as_of.astimezone(ZONES["kr"]).isoformat(timespec="minutes"), windows=windows,
        events=sorted(events.values(), key=lambda event: event["day"], reverse=True), stocks=stocks,
        archive_days=archive_days, source_count=sum(key.startswith("source_") for key in nodes),
        edge_count=len(edges), comparison_links=sum(len(event["links"]) for event in events.values()) // 2,
    )
    encoded = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    html = template.read_text(encoding="utf-8").replace("__GRAPH_DATA__", encoded)
    (stage / "index.html").write_text(html, encoding="utf-8")
    (stage / "window.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return data


def refresh(root, directory, as_of):
    watchlist = load_watchlist(root)
    stocks = [dict(item, category=category) for category, items in watchlist.items() for item in items]
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / ".lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        previous_path = directory / "window.json"
        previous = load_object(previous_path) if previous_path.exists() else {}
        if previous and datetime.fromisoformat(previous["refreshed"]) > as_of:
            raise ValueError("기존 지도보다 오래된 실행 시각입니다.")
        with ThreadPoolExecutor(max_workers=3) as pool:
            symbols = [*BENCHMARKS.values(), *(item["symbol"] for item in stocks)]
            charts = dict(zip(symbols, pool.map(lambda symbol: fetch_chart(symbol, as_of), symbols)))
        windows = {market: market_window(completed_closes(charts[symbol], market, as_of),
                                        previous.get("windows", {}).get(market))
                   for market, symbol in BENCHMARKS.items()}
        for stock in stocks:
            symbol, market = stock["symbol"], stock["market"]
            stock.update(calculate_returns(completed_closes(charts[symbol], market, as_of), windows[market]),
                         quote_url=quote_history_url(symbol))
        events, links = read_seed(directory / "seed.tsv", windows, as_of)
        archive_days = add_archive_sources(root, events, watchlist, windows, as_of)
        if not events:
            raise ValueError("윈도우에 들어오는 뉴스 또는 공시가 없습니다.")
        with tempfile.TemporaryDirectory(prefix=".rolling-", dir=directory) as scratch:
            stage = Path(scratch)
            data = build_exports(stage, events, links, windows, stocks, watchlist,
                                 root / "research_automation" / "economic_map.html", as_of, archive_days)
            (directory / "graphify-out").mkdir(exist_ok=True)
            for name in ("graphify-out/graph.json", "graphify-out/graph.html", "window.json", "index.html"):
                (stage / name).replace(directory / name)
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--as-of", type=datetime.fromisoformat, help="Timezone-aware cutoff override")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    now = datetime.now(timezone.utc)
    as_of = args.as_of or now
    if as_of.tzinfo is None:
        parser.error("--as-of must include a time zone")
    if as_of > now:
        parser.error("--as-of cannot be in the future")
    directory = args.output or root / "data" / "rolling_economic_map"
    try:
        result = refresh(root, directory, as_of)
    except (BlockingIOError, ValueError, OSError, KeyError) as exc:
        print(f"경제지도 갱신 실패: {exc}", file=sys.stderr)
        return 1
    print(f"경제지도 갱신 · 사건 {len(result['events'])} · 원문 {result['source_count']} · {directory}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
