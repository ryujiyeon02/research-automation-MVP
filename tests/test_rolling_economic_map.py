from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from research_automation.rolling_map import (
    calculate_returns,
    completed_closes,
    load_watchlist,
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


def test_map_shares_the_daily_brief_sectors_and_keeps_infrastructure():
    watchlist = load_watchlist(Path(__file__).resolve().parents[1])
    assert list(watchlist) == ["반도체", "바이오", "로봇", "화장품", "이차전지", "네오클라우드", "데이터센터"]
    assert [row["symbol"] for row in watchlist["반도체"]] == [
        "091160.KS", "005930.KS", "000660.KS", "042700.KS", "403870.KQ",
    ]
    assert topic_symbols("LG엔솔 투자와 코어위브 수요", watchlist) == [
        ("이차전지", "373220.KS"), ("네오클라우드", "CRWV"),
    ]


def test_previous_window_keeps_a_verified_close_missing_from_latest_quote():
    previous = {"baseline": "2026-11-25", "days": [
        "2026-11-26", "2026-11-27", "2026-11-30", "2026-12-01", "2026-12-02",
    ]}
    benchmark = {"2026-11-23": 85, "2026-11-24": 90, "2026-11-25": 100, "2026-11-26": 110, "2026-11-27": 105,
                 "2026-11-30": 110, "2026-12-01": 115}
    assert market_window(benchmark, previous) == previous
    assert market_window({**benchmark, "2026-12-03": 120}, previous)["days"][-2:] == [
        "2026-12-02", "2026-12-03",
    ]
