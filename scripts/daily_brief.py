"""Collect -> time-filter -> local draft -> local Markdown publication, once per invocation."""
from __future__ import annotations

import argparse
import json
from contextlib import ExitStack
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from research_automation.brief_context import collect_context
from research_automation.briefing import (
    mark_market_driver_news,
    EDITORIAL_POOL_SIZE,
    add_editorial_context,
    rank_news,
    render_report,
    select_news,
    summarize_issues,
)
from research_automation.collectors.articles import enrich_articles, replay_articles
from research_automation.collectors.calendar import macro_release_context
from research_automation.collectors.market_snapshot import EQUITY_INDICES, collect_market, session_closure
from research_automation.collectors.news import collect_news, replay_news
from research_automation.collectors.rates import RATE_SYMBOLS, collect_rates
from research_automation.collectors.monetary_policy import collect_monetary_context
from research_automation.collectors.release_news import official_news
from research_automation.config import load_settings
from research_automation.credentials import brief_credentials
from research_automation.db import init_db, save_news_editorial_decisions
from research_automation.issues import mark_hearing_coverage
from research_automation.llm.audit import write_json
from research_automation.llm.llama_cpp import LlamaCppClient
from research_automation.llm.local_runtime import local_server
from research_automation.llm.news_priority import rank_priority_news
from research_automation.macro_brief import analyze_macro, bea_news_observations, macro_snapshot, render_macro
from research_automation.issues import macro_issue_title
from research_automation.sector_commentary import draft_commentary

ARTICLE_REQUEST_LIMIT = 12
KR_DISCOVERY_REQUEST_SLOTS = 2
KR_DISCOVERY_EDITORIAL_SLOTS = 2


def previous_covered_cutoff(root: Path, region: str, session_date: date, cutoff: datetime) -> datetime | None:
    """Avoid repeating a covered weekend; retain the long window when an edition is missing."""
    if region != "us" or cutoff.astimezone(ZoneInfo("Asia/Seoul")).weekday() != 0:
        return None
    previous_date = session_date - timedelta(days=1)
    previous = root / "reports" / f"{previous_date.isoformat()}_us_auto_brief.md"
    state = root / "data" / "schedule"
    if not previous.is_file() or not any((state / f"us-{previous_date.isoformat()}.{suffix}.json").is_file()
                                        for suffix in ("delivered", "recovered", "done")):
        return None
    expected = cutoff - timedelta(days=1)
    marker = f"- 정보 마감: **{expected.astimezone(ZoneInfo('Asia/Seoul')):%Y-%m-%d %H:%M} KST**"
    return expected if marker in previous.read_text(encoding="utf-8") else None


def require_publishable_inputs(candidates: list[dict], market: dict, session_date: str) -> None:
    has_session_close = any(
        row["symbol"] in EQUITY_INDICES and row["status"] == "ok" and row.get("date") == session_date
        for row in market["series"]
    )
    if not any(article.get("article_body") for article in candidates) and not has_session_close:
        raise ValueError("No verified article bodies or session equity closes. Skipping scheduled publication.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--session-date", type=date.fromisoformat, required=True)
    parser.add_argument("--region", choices=["us", "kr", "both"], default="both")
    parser.add_argument("--max-news", type=int, choices=range(1, 7), default=4)
    parser.add_argument("--historical", action="store_true",
                        help="Acknowledge present-day discovery of past news; never claim point-in-time replay")
    parser.add_argument("--skip-market", action="store_true")
    parser.add_argument("--from-run", type=Path, help="Reuse saved RSS/market responses without new collection")
    parser.add_argument("--refresh-rates", action="store_true")
    parser.add_argument("--refresh-context", action="store_true", help="Collect flows/DART/calendar even when replaying")
    parser.add_argument("--headlines-only", action="store_true")
    parser.add_argument("--collect-only", action="store_true")
    parser.add_argument("--scheduled", action="store_true", help="Live local scheduled publication")
    parser.add_argument("--reuse-articles", action="store_true", help="Re-use and hash-check saved article bodies")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    with ExitStack() as stack:
        run_brief(args, root, stack)


def run_brief(args, root: Path, stack: ExitStack) -> None:
    client = None
    hearings = json.loads((root / "config" / "brief_watchlist.json").read_text()).get("tracked_hearings", [])
    now = datetime.now(timezone.utc)
    run = root / "data" / "daily_briefs" / args.session_date.isoformat() / now.strftime("%H%M%S")
    regions = ["kr", "us"] if args.region == "both" else [args.region]
    collected = []
    for region in regions:
        publication_day = args.session_date + timedelta(days=1 if region == "us" else 0)
        cutoff = datetime.combine(publication_day, time(7 if region == "us" else 16),
                                  ZoneInfo("Asia/Seoul"))
        if cutoff > now:
            raise ValueError("Cannot publish before the information cutoff")
        if now - cutoff > timedelta(hours=1) and not args.historical:
            raise ValueError("Past cutoff requires --historical to label late collection")
        directory = run / region
        if args.from_run:
            news = replay_news(args.from_run / region / "news")
            if datetime.fromisoformat(news["cutoff"]) != cutoff:
                raise ValueError("Saved news cutoff does not match the requested session")
            market = json.loads((args.from_run / region / "market" / "market.json").read_text())
            if market.get("cutoff") and datetime.fromisoformat(market["cutoff"]) != cutoff:
                raise ValueError("Saved market cutoff does not match the requested session")
            write_json(directory / "news" / "news.json", news)
            write_json(directory / "market" / "market.json", market)
        else:
            news = collect_news(region, cutoff, directory / "news",
                                covered_through=previous_covered_cutoff(root, region, args.session_date, cutoff))
            market = ({"series": []} if args.skip_market else
                      collect_market(region, cutoff, directory / "market",
                                     snapshots=root / "data" / "daily_briefs"))
        if (args.scheduled and not args.collect_only and not news["articles"] and news.get("feeds")
                and all(feed.get("error_type") == "ConnectError" for feed in news["feeds"])
                and market.get("series") and all(row.get("status") != "ok" for row in market["series"])):
            raise ConnectionError("All news feeds and market sources failed to connect; retry when network is available.")
        if args.from_run and args.refresh_rates:
            market["series"] = [x for x in market["series"] if x["symbol"] not in RATE_SYMBOLS]
            market["series"].extend(collect_rates(cutoff, directory / "market" / "rates"))
        if not args.skip_market and (not args.from_run or args.refresh_rates):
            market["monetary_policy"] = collect_monetary_context(
                cutoff, directory / "market" / "monetary", root / "data" / "monetary_cache")
            write_json(directory / "market" / "market.json", market)
        if region == "us":
            mark_hearing_coverage(news, hearings, cutoff)
        mark_market_driver_news(news, market, region, args.session_date.isoformat())
        if not args.headlines_only:
            window_start = datetime.fromisoformat(news["window_start"])
            fetch_decisions = []
            if not args.collect_only:
                if client is None:
                    url = stack.enter_context(local_server(root, port=0))
                    client = stack.enter_context(LlamaCppClient(base_url=url, audit_dir=run / "llm_runs"))
                priority_rounds = []
                candidates = rank_priority_news(client, news, region, ARTICLE_REQUEST_LIMIT * 2,
                                                session_date=args.session_date, body_candidates=True,
                                                audit=fetch_decisions, rounds=priority_rounds)
                write_json(directory / "news" / "body_priority_rounds.json", priority_rounds)
            else:
                candidates = select_news(news, region, limit=ARTICLE_REQUEST_LIMIT * 2,
                                         diversify=False, body_candidates=True, lead_only=True, audit=fetch_decisions,
                                         session_date=args.session_date, market=market,
                                         discovery_slots=KR_DISCOVERY_REQUEST_SLOTS if region == "kr" else 0)
            discovery_ids = {article["id"] for article in candidates if article.get("source_discovery")}
            write_json(directory / "news" / "body_selection.json", fetch_decisions)
            if args.reuse_articles and args.from_run:
                bodies = replay_articles(args.from_run / region / "articles", cutoff, window_start)
                write_json(directory / "articles" / "articles.json", bodies)
            else:
                bodies = enrich_articles(candidates, cutoff, directory / "articles",
                                         max_requests=ARTICLE_REQUEST_LIMIT, window_start=window_start)
            for article in news["articles"]:
                body = bodies.get(article["id"], {})
                article["body_status"] = body.get("status", "not_fetched")
                if body.get("status") == "body_available":
                    article["source_discovery"] = article["id"] in discovery_ids
                    article.update(article_body=body["body"], content_level="article_excerpt",
                                   article_published_at=body.get("article_published_at"),
                                   article_modified_at=body.get("article_modified_at"),
                                   article_time_basis=body.get("time_basis", "published_in_window"),
                                   version_status=body["version_status"], body_snapshot=body["raw_file"])
            write_json(directory / "news" / "news.json", news)
        if region == "us":
            mark_hearing_coverage(news, hearings, cutoff)
        if args.from_run and not args.refresh_context:
            saved = args.from_run / region / "context" / "context.json"
            context = json.loads(saved.read_text()) if saved.exists() else None
            if context is not None:
                write_json(directory / "context" / "context.json", context)
            saved = args.from_run / region / "official" / "official.json"
            official = json.loads(saved.read_text()) if saved.exists() else {"articles": []}
            write_json(directory / "official" / "official.json", official)
        else:
            context = collect_context(root, region, cutoff, news, market, directory / "context")
            official = official_news(region, datetime.fromisoformat(news["window_start"]), cutoff,
                                     directory / "official", context, brief_credentials(root)["SEC_USER_AGENT"])
        news["articles"].extend(official["articles"])
        news["official"] = {key: value for key, value in official.items() if key != "articles"}
        write_json(directory / "news" / "news.json", news)
        decisions = []
        pool_news = news if args.headlines_only else {
            "articles": [article for article in news["articles"] if article.get("article_body")]}
        if client is not None and not args.headlines_only:
            priority_rounds = []
            selected = rank_priority_news(client, news, region, EDITORIAL_POOL_SIZE,
                                          session_date=args.session_date, body_candidates=False,
                                          audit=decisions, rounds=priority_rounds)
            write_json(directory / "news" / "editorial_priority_rounds.json", priority_rounds)
        else:
            selected = select_news(pool_news, region, EDITORIAL_POOL_SIZE, require_evidence=not args.headlines_only,
                                   audit=decisions, lead_only=True, session_date=args.session_date, market=market,
                                   discovery_slots=KR_DISCOVERY_EDITORIAL_SLOTS if region == "kr" else 0)
        write_json(directory / "news" / "selection.json", decisions)
        write_json(directory / "market" / "market.json", market)
        write_json(directory / "editorial_candidates.json", selected)
        if args.scheduled and not args.collect_only:
            require_publishable_inputs(selected, market, args.session_date.isoformat())
        if args.collect_only:
            write_json(directory / "selected.json", selected[:args.max_news])
        collected.append((region, cutoff, directory, news, market, selected, context))
        print(f"{region}: eligible={len(news['articles'])} selected={len(selected)}", flush=True)
        print(f"{region}: bodies={sum(x['content_level'] == 'article_excerpt' for x in selected)}", flush=True)
    if args.collect_only:
        print(f"collected_run={run}")
        return
    database_path = load_settings(root).database_path
    init_db(database_path)
    if client is None:
        url = stack.enter_context(local_server(root, port=0))
        client = stack.enter_context(LlamaCppClient(base_url=url, audit_dir=run / "llm_runs"))
    for region, cutoff, directory, news, market, candidates, context in collected:
        editorial = rank_news(client, candidates, args.max_news, directory, region=region)
        save_news_editorial_decisions(database_path, run.relative_to(root / "data" / "daily_briefs").as_posix(),
                                      region, cutoff.isoformat(), editorial)
        articles = {article["id"]: article for article in news["articles"]}
        articles.update({article["id"]: article for article in candidates})
        add_editorial_context(editorial, articles, cutoff)
        placed = {ref["source_id"] for item in [*editorial["main"], *editorial["brief"]]
                  for ref in item["sources"]}
        for article in news["articles"]:
            if len(editorial["brief"]) >= 4:
                break
            if (article.get("source_kind") == "filing" and article["content_level"] == "headline_only"
                    and article["id"] not in placed):
                articles[article["id"]] = article
                editorial["brief"].append({"sources": [{"source_id": article["id"]}]})
                placed.add(article["id"])
        write_json(directory / "editorial_selection.json", editorial)
        main = [{**articles[ref["source_id"]], "editorial_evidence": ref["evidence"],
                 "editorial_grouped": ref.get("context_source", False)
                 or all(not source.get("context_source") for source in item["sources"])
                 and len(item["sources"]) > 1,
                 "context_source": ref.get("context_source", False)}
                for item in editorial["main"] for ref in item["sources"]]
        selected = [*main, *(articles[ref["source_id"]]
                             for item in editorial["brief"] for ref in item["sources"])]
        write_json(directory / "selected.json", selected)
        summaries = summarize_issues(client, main, directory)
        summaries["editorial"] = editorial
        if region == "kr" and context and "sector_board" in context:
            context["sector_commentary"] = draft_commentary(client, context, cutoff, directory, news)
        macro, macro_lines = None, None
        if region == "us" and session_closure(region, args.session_date) is None:
            snapshot = macro_snapshot(market, args.session_date.isoformat())
            releases = (context or {}).get("calendar", {}).get("releases", [])
            accepted = {item["source_id"]: item for item in summaries.get("accepted", [])}
            recent_sources = bea_news_observations(news["articles"])
            for article in selected:
                if len(recent_sources) >= 2:
                    break
                if not macro_issue_title(article["title"], region) or article["id"] not in accepted:
                    continue
                facts = accepted[article["id"]].get("facts", [])
                if facts:
                    evidence = facts[0]["evidence_text"]
                    if len(evidence) <= 320:
                        recent_sources.append({"label": article["title"], "url": article["url"],
                                               "fact": f"{article['title']} ({article['published_at'][:10]} UTC): {evidence}"})
            fresh_context = [row for row in macro_release_context(root, cutoff, releases)
                             if row.get("scheduled_at")
                             and cutoff - timedelta(days=7) <= datetime.fromisoformat(row["scheduled_at"]) <= cutoff]
            macro = analyze_macro(client, snapshot, directory, fresh_context, recent_sources=recent_sources)
            macro_lines = render_macro(snapshot, macro)
        markdown = render_report(region, args.session_date.isoformat(), cutoff, news,
                                 market, selected, summaries, datetime.now(timezone.utc),
                                 historical=args.historical, context=context, macro_lines=macro_lines)
        suffix = "" if args.scheduled else "_test"
        destination = root / "reports" / (args.session_date.isoformat() + f"_{region}_auto_brief{suffix}.md")
        destination.parent.mkdir(parents=True, exist_ok=True)
        if destination.exists():
            destination = destination.with_name(destination.stem + "_" + now.strftime("%H%M%S") + ".md")
        temporary = destination.with_suffix(".md.tmp")
        temporary.write_text(markdown, encoding="utf-8")
        temporary.replace(destination)
        write_json(directory / "publication.json", {
            "output": str(destination), "cutoff": cutoff.isoformat(),
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "mode": "historical_reconstruction" if args.historical else "same_day_late_draft",
            "summary_status": summaries["status"], "raw_run_directory": str(directory),
            "editorial_status": editorial["status"],
            "macro_topics_status": macro["status"] if macro else None,
            "sector_commentary_status": (context or {}).get("sector_commentary", {}).get("status"),
            "body_count": sum(x['content_level'] == 'article_excerpt' for x in selected)})
        print(f"published={destination} summaries={len(summaries['accepted'])}", flush=True)

if __name__ == "__main__":
    main()
