from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from research_automation.rolling_map import (
    calculate_returns,
    completed_closes,
    market_window,
    read_seed,
    topic_symbols,
)

ET = ZoneInfo("America/New_York")


def test_window_counts_session_closes_and_excludes_thanksgiving():
    dates = [19, 20, 23, 24, 25, 26, 27, 30]
    close_on_current = datetime(2026, 11, 27, 13, tzinfo=ET)
    chart = {
        "meta": {"currentTradingPeriod": {"regular": {"end": close_on_current.timestamp()}}},
        "timestamp": [datetime(2026, 11, day, 9, 30, tzinfo=ET).timestamp() for day in dates],
        "indicators": {"quote": [{"close": [100, 101, 105, 102, 103, None, 108, 109]}]},
    }
    closes = completed_closes(chart, "us", close_on_current)
    window = market_window(closes)
    assert window == {"days": ["2026-11-20", "2026-11-23", "2026-11-24",
                                "2026-11-25", "2026-11-27"], "baseline": "2026-11-19"}
    assert calculate_returns(closes, window)["return_pct"] == 8.0
    assert calculate_returns({"2026-11-19": 100}, window)["return_pct"] is None


def test_seed_drops_closed_window_sources_and_edges(tmp_path: Path):
    seed = tmp_path / "seed.tsv"
    seed.write_text(
        "E\told\t2026-11-22\tkr\t한국 증시\tOld\tNote\n"
        "S\told\t2026-11-22\tPublisher\t기사\tNote\thttps://example.test/old\n"
        "E\tnew\t2026-11-23\tkr\t한국 증시\tNew\tNote\n"
        "S\tnew\t2026-11-23\tPublisher\t기사\tNote\thttps://example.test/new\n"
        "R\told\tnew\t관련\tNote\thttps://example.test/source\n",
        encoding="utf-8",
    )
    windows = {"kr": {"days": ["2026-11-23"]}}
    as_of = datetime(2026, 11, 28, tzinfo=ZoneInfo("Asia/Seoul"))
    events, links = read_seed(seed, windows, as_of)
    assert list(events) == ["new"]
    assert not links


def test_equity_alias_uses_token_boundaries():
    watchlist = {"데이터센터": [
        {"name": "Eaton", "aliases": ["이튼"], "symbol": "ETN", "market": "us"},
    ]}
    assert topic_symbols("Eaton 발표", watchlist) == [("데이터센터", "ETN")]
    assert topic_symbols("XETN and Wheaton", watchlist) == []
