from datetime import date, datetime
import json
import subprocess

import pytest

from research_automation.collectors.rates import parse_rate_page
from research_automation.collectors.calendar import macro_release_context
from research_automation.macro_brief import analyze_macro, macro_snapshot, render_macro
from scripts.daily_brief import require_publishable_inputs
from scripts.publish_briefs import CALENDAR_PUBLICATIONS, refresh_preview, stage_calendar
from scripts.scheduled_brief import sync_workspace_reports
from scripts.weekly_calendar import PUBLIC_CALENDAR, earnings_entries


def test_scheduled_brief_requires_an_article_body_or_a_close_for_the_session():
    day = "2026-12-08"
    market = {"series": [{"symbol": "^GSPC", "status": "ok", "date": "2026-12-07"},
                         {"symbol": "DGS10", "status": "ok", "date": day}]}
    with pytest.raises(ValueError, match="No verified article bodies or session equity closes"):
        require_publishable_inputs([{"title": "Headline only"}], market, day)

    require_publishable_inputs([{"article_body": "Verified market news."}], market, day)
    market["series"][0]["date"] = day
    require_publishable_inputs([], market, day)


def test_scheduled_reports_arrive_locally_without_overwriting_work(tmp_path):
    def git(path, *args):
        return subprocess.check_output(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", *args],
            cwd=path, text=True,
        ).strip()

    remote = tmp_path / "publisher"
    project = tmp_path / "workspace"
    runtime = tmp_path / "runtime" / "app"
    (remote / "reports").mkdir(parents=True)
    (runtime / "reports").mkdir(parents=True)
    git(remote, "init", "-b", "main")
    (remote / "reports" / ".keep").touch()
    (remote / ".gitignore").write_text("reports/local/\n")
    (remote / "code.py").write_text("original\n")
    git(remote, "add", ".")
    git(remote, "commit", "-m", "base")
    git(tmp_path, "clone", str(remote), str(project))
    (project / "code.py").write_text("local edit\n")
    (runtime.parent / "installation.json").write_text(json.dumps({"source_project": str(project)}))

    name = "2026-12-08_kr_auto_brief.md"
    body = "# 2026-12-08 한국 장 마감\n- 정보 마감: **2026-12-08 16:00 KST**\n- 실제 수집·생성: 2026-12-08 16:01 KST\n"
    (runtime / "reports" / name).write_text(body)
    sync_workspace_reports(runtime, published=False)
    assert (project / "reports" / "local" / name).read_text() == body
    assert not (project / "reports" / name).exists()

    (remote / "reports" / name).write_text(body)
    git(remote, "add", "reports")
    git(remote, "commit", "-m", "publish")
    sync_workspace_reports(runtime, published=True)
    assert (project / "reports" / name).read_text() == body
    assert (project / "code.py").read_text() == "local edit\n"

    (project / "reports" / name).write_text("editorial correction\n")
    sync_workspace_reports(runtime, published=True)
    assert (project / "reports" / name).read_text() == "editorial correction\n"


def test_published_report_is_copied_into_reports_when_workspace_git_cannot_merge(tmp_path):
    project = tmp_path / "workspace"
    runtime = tmp_path / "runtime" / "app"
    (project / "reports").mkdir(parents=True)
    (runtime / "reports").mkdir(parents=True)
    (runtime.parent / "installation.json").write_text(json.dumps({"source_project": str(project)}))
    name = "2026-12-21_kr_auto_brief.md"
    body = "# 2026-12-21 한국 장 마감\n- 정보 마감: **2026-12-21 16:00 KST**\n- 실제 수집·생성: 2026-12-21 16:01 KST\n"
    (runtime / "reports" / name).write_text(body)
    sync_workspace_reports(runtime, published=True)
    destination = project / "reports" / name
    assert destination.read_text() == body
    destination.write_text("local editorial correction\n")
    sync_workspace_reports(runtime, published=True)
    assert destination.read_text() == "local editorial correction\n"


def test_calendar_publication_keeps_the_newer_snapshot(tmp_path):
    older = b'{"updated_at": "2026-12-01T16:00:00+09:00", "events": []}'
    newer = b'{"updated_at": "2026-12-02T07:00:00+09:00", "events": []}'
    assert stage_calendar(tmp_path, older) == [PUBLIC_CALENDAR.as_posix()]
    assert stage_calendar(tmp_path, newer) == [PUBLIC_CALENDAR.as_posix()]
    assert stage_calendar(tmp_path, older) == []
    assert stage_calendar(tmp_path, newer) == []
    assert (tmp_path / PUBLIC_CALENDAR).read_bytes() == newer


def test_earnings_lane_keeps_source_date_and_moves_us_after_close_to_next_kst_day():
    row = {"provider": "Nasdaq", "date": "2026-12-01", "symbol": "MRVL", "name": "Marvell",
           "timezone": "ET", "confirmation": "provider_estimate",
           "url": "https://www.nasdaq.com/market-activity/earnings", "session": "장 마감 후"}
    sources = [{"events": [row, {**row, "symbol": "OPEN", "session": "장 시작 전"}]}]
    before, after = earnings_entries(sources, date(2026, 12, 1), date(2026, 12, 2))
    assert before["date"] == "2026-12-01"
    assert after["date"] == "2026-12-02" and after["local_date"] == "2026-12-01"
    assert "when" not in after


def test_readme_follows_latest_issue_per_market(tmp_path):
    path = tmp_path / "README.md"
    path.write_text(
        "keep this title\n\n<!-- brief-preview:ko:start -->\nold\n<!-- brief-preview:ko:end -->\n"
        "\n<!-- brief-preview:en:start -->\nold\n<!-- brief-preview:en:end -->\n",
        encoding="utf-8",
    )
    calendar = tmp_path / CALENDAR_PUBLICATIONS
    reports = tmp_path / "reports"
    reports.mkdir()
    for filename, cutoff, line in (
        ("2026-11-27_kr_brief.md", "2026-11-27 16:00", "코스피 | 2026-11-27 | 4915 | +4.34%"),
        ("2026-11-26_us_brief.md", "2026-11-27 07:00", "S&P 500 | 2026-11-26 | 7100 | +1.01%"),
        ("2026-11-28_us_auto_brief.md", "2026-11-29 07:00", "S&P 500 | 2026-11-27 | 7297 | +1.60%"),
        ("2026-11-29_us_auto_brief_test.md", "2026-11-30 07:00", "S&P 500 | 2026-11-29 | 7500 | +2.0%"),
    ):
        (reports / filename).write_text(
            f"# {filename[:10]} report\n"
            f"- 정보 마감: **{cutoff} KST**\n- 실제 수집·생성: {cutoff} KST\n"
            f"\n## 시장 데이터\n\n| {line} | Provider |\n",
            encoding="utf-8",
        )
    refresh_preview(tmp_path, ["reports/2026-11-27_daily.pdf", "reports/2026-11-29_quant.pdf"])
    first = path.read_text(encoding="utf-8")
    assert first.startswith("keep this title")
    assert first.count("reports/2026-11-27_kr_brief.md") == 2
    assert first.count("reports/2026-11-28_us_auto_brief.md") == 2
    assert "auto_brief_test" not in first and "+1.01%" not in first
    assert "**+1.60%** (2026-11-27)" in first
    assert "\n[미국 브리핑 자세히 보기](reports/2026-11-28_us_auto_brief.md)\n" in first
    assert "\n[Read the Korea briefing (Korean)](reports/2026-11-27_kr_brief.md)\n" in first
    assert "| 시장 |" not in first
    links = json.loads(calendar.read_text(encoding="utf-8"))
    assert links["2026-11-29"]["us"].endswith("reports/2026-11-28_us_auto_brief.md")
    assert links["2026-11-27"]["kr"].endswith("reports/2026-11-27_kr_brief.md")
    assert links["2026-11-27"]["miffy"].endswith("reports/2026-11-27_daily.pdf")
    assert "miffy" not in links["2026-11-29"] and "2026-11-30" not in links
    refresh_preview(tmp_path)
    assert path.read_text(encoding="utf-8") == first
    assert json.loads(calendar.read_text(encoding="utf-8")) == links

    (reports / "2026-11-30_kr_auto_brief.md").write_text(
        "# 2026-11-30 report\n- 정보 마감: **2026-11-30 16:00 KST**\n"
        "- 실제 수집·생성: 2026-11-30 16:01 KST\n", encoding="utf-8",
    )
    refresh_preview(tmp_path)
    after = json.loads(calendar.read_text(encoding="utf-8"))
    assert after.pop("2026-11-30")["kr"].endswith("reports/2026-11-30_kr_auto_brief.md")
    assert after == links


def test_macro_keeps_rate_observation_dates_and_uses_basis_points():
    cutoff = datetime.fromisoformat("2026-11-28T07:00:00+09:00")
    observation = parse_rate_page(
        "2026-11-25: 4.85 2026-11-24: 4.80 Updated: Nov 27, 2026 3:16 PM CST", cutoff,
    )
    observation.update(symbol="DGS10", status="ok", name="미국 10년물", url="https://fred.test/10")
    shorter = {**observation, "symbol": "DGS3", "date": "2026-11-24", "close": 4.5}
    late = {**observation, "symbol": "DFEDTARU", "availability": "reference_only_late"}
    snapshot = macro_snapshot({"series": [observation, shorter, late]}, "2026-11-27")
    assert snapshot["spread"] is None
    assert snapshot["available_symbols"] == ["DGS10", "DGS3"]
    text = "\n".join(render_macro(snapshot, {"topic_ids": []}))
    assert "2026-11-24 대비 +5bp" in text
    assert "10년물 − 3년물" not in text

    shorter["date"] = "2026-11-25"
    same_date = macro_snapshot({"series": [observation, shorter]}, "2026-11-27")
    assert same_date["spread"] == {"date": "2026-11-25", "bp": 35.0}


def test_macro_commentary_uses_same_session_and_prior_date_for_both_rates():
    day, previous = "2026-12-02", "2026-12-01"
    rows = [{"symbol": symbol, "name": symbol, "date": day, "previous_date": previous,
             "close": close, "change_bp": change, "url": "https://fred.stlouisfed.org/", "status": "ok"}
            for symbol, close, change in [("DGS3", 4.8, 0), ("DGS10", 5.1, 2), ("DFEDTARU", 4.0, 0)]]
    text = "\n".join(render_macro(macro_snapshot({"series": rows}, day), {}))
    assert "+28bp" in text and "+30bp로 2bp 확대" in text
    rows[0]["previous_date"] = "2026-11-30"
    text = "\n".join(render_macro(macro_snapshot({"series": rows}, day), {}))
    assert "+30bp로 2bp 확대" not in text


@pytest.mark.parametrize(("bad_reading", "reason"), [
    ("미국 10년물이 5.99%에 도달했습니다.", "number_not_in_evidence"),
    ("서비스 지표가 예상보다 높았습니다. 이는 물가 상승이", "incomplete_reading"),
])
def test_macro_analysis_only_renders_comments_with_grounded_evidence(tmp_path, bad_reading, reason):
    from types import SimpleNamespace

    day = "2026-12-02"
    market = {"series": [{"symbol": "DGS10", "name": "미국 10년물", "close": 5.07,
                          "date": day, "status": "ok", "url": "https://fred.stlouisfed.org/series/DGS10"}]}
    release = {"country": "미국", "name": "서비스 지표", "actual": "52", "forecast": "50", "importance": 3}

    class Client:
        last_audit_path = tmp_path / "audit.json"

        def use_base_model(self):
            return []

        def restore_adapters(self, state):
            assert state == []

        def generate_json(self, prompt, payload, schema, operation, *args, **kwargs):
            if operation == "macro_review":
                assert len(json.loads(payload)) == 1
                return SimpleNamespace(parsed=schema.model_validate({"items": [{"id": 1, "verdict": "supported", "watch_verdict": "supported"}]}))
            assert json.loads(payload)["2"] == "서비스 지표 실제 52, 예상 50"
            return SimpleNamespace(parsed=schema.model_validate({"items": [
                {"evidence_ids": ["1", "2"], "reading": "서비스 지표가 예상보다 높고 미국 10년물은 5.07%입니다.",
                 "watch": "금리 수준이 이어지면 성장주와 장기금리를 함께 확인할 필요가 있습니다."},
                {"evidence_ids": ["1"], "reading": bad_reading,
                 "watch": "장기금리 흐름을 계속 확인할 필요가 있습니다."},
            ]}))

    snapshot = macro_snapshot(market, day)
    result = analyze_macro(Client(), snapshot, tmp_path, [release])
    assert len(result["analysis"]) == len(result["rejected"]) == 1
    assert result["rejected"][0]["reason"] == reason
    report = "\n".join(render_macro(snapshot, result))
    assert "시장 해석과 확인할 점" in report and "성장주" in report and bad_reading not in report


def test_macro_context_includes_recent_releases_without_using_future_snapshots(tmp_path):
    cutoff = datetime.fromisoformat("2026-12-03T07:00:00+09:00")
    release = {"name": "GDP (QoQ) (3분기)", "country": "미국", "actual": "4.3%", "importance": 3,
               "scheduled_at": "2026-11-25T22:30:00+09:00"}
    for stamp, actual in (("2026-12-03T06:00:00+09:00", "4.3%"), ("2026-12-03T07:01:00+09:00", "9.9%")):
        archive = tmp_path / "data" / "weekly_calendar" / stamp.replace(":", "") / "calendar.json"
        archive.parent.mkdir(parents=True)
        archive.write_text(json.dumps({"collected_at": stamp, "timezone_verified": True,
                                       "releases": [{**release, "actual": actual}]}))
    kept, = macro_release_context(tmp_path, cutoff, [])
    assert kept["actual"] == "4.3%"
    assert "전분기 대비 연율" in kept["name"] and "3분기" in kept["name"]


@pytest.mark.parametrize(("watch", "watch_verdict", "rejection"), [
    ("높은 물가가 이어지면 다음 물가 발표와 국채금리 흐름을 함께 확인할 필요가 있습니다.",
     "unsupported", "watch_not_supported"),
    ("금리 상승이 지속될 경우, 기술주 및 소비재 관련 업종이 긍정적인 영향을 받을 것으로 예상됩니다.",
     "supported", "unsupported_rate_tailwind_in_watch"),
    ("금리가 오르면 성장주 할인율에 부담이지만, 실적 개선은 주가에 긍정적일 수 있습니다. 두 지표를 확인해야 합니다.",
     "supported", None),
    ("금리 상승 압력이 완화되면 성장주에 긍정적일 수 있습니다. 물가와 국채금리를 함께 확인해야 합니다.",
     "supported", None),
])
def test_macro_analysis_keeps_the_reviewed_inflation_interpretation(tmp_path, watch, watch_verdict, rejection):
    from types import SimpleNamespace

    day = "2026-12-02"
    market = {"series": [{"symbol": "DGS10", "name": "미국 10년물", "close": 5.07,
                          "date": day, "status": "ok", "url": "https://fred.stlouisfed.org/series/DGS10"}]}
    releases = [{"name": name, "country": "미국", "actual": actual, "importance": 3,
                 "scheduled_at": "2026-11-25T22:30:00+09:00"}
                for name, actual in [("미국 실질 GDP 성장률", "4.3%"), ("미국 근원 PCE 물가", "3.3%")]]

    class Client:
        last_audit_path = tmp_path / "audit.json"

        def use_base_model(self):
            return []

        def restore_adapters(self, state):
            assert state == []

        def generate_json(self, prompt, payload, schema, operation, *args, **kwargs):
            if operation == "macro_review":
                reviewed, = json.loads(payload)
                assert "인플레이션 우려" in reviewed["reading"] and len(reviewed["observations"]) == 3
                if rejection == "unsupported_rate_tailwind_in_watch":
                    assert not reviewed["watch"]
                return SimpleNamespace(parsed=schema.model_validate({"items": [{
                    "id": 1, "verdict": "supported", "watch_verdict": watch_verdict,
                }]}))
            return SimpleNamespace(parsed=schema.model_validate({"items": [{
                "evidence_ids": ["1", "2", "3"],
                "reading": "성장률 4.3%와 근원 PCE 3.3%를 함께 보면 인플레이션 우려를 남기는 조합입니다.",
                "watch": watch,
            }]}))

    result = analyze_macro(Client(), macro_snapshot(market, day), tmp_path, releases)
    assert result["status"] == "selected" and "인플레이션 우려" in result["analysis"][0]["reading"]
    if rejection:
        assert not result["analysis"][0]["watch"] and result["rejected"][0]["reason"] == rejection
    else:
        assert result["analysis"][0]["watch"] == watch and not result["rejected"]


def test_treasury_observation_and_publication_both_respect_cutoff():
    from research_automation.collectors.rates import parse_treasury_curve

    xml = b"""<feed xmlns="http://www.w3.org/2005/Atom" xmlns:m="urn:metadata" xmlns:d="urn:data">
      <entry><updated>2026-11-28T01:00:00Z</updated><content><m:properties>
        <d:NEW_DATE>2026-11-25T00:00:00</d:NEW_DATE><d:BC_10YEAR>4.85</d:BC_10YEAR>
      </m:properties></content></entry>
      <entry><updated>2026-11-29T01:01:10Z</updated><content><m:properties>
        <d:NEW_DATE>2026-11-27T00:00:00</d:NEW_DATE><d:BC_2YEAR>4.69</d:BC_2YEAR>
        <d:BC_10YEAR>4.94</d:BC_10YEAR><d:BC_30YEAR>5.33</d:BC_30YEAR>
      </m:properties></content></entry>
    </feed>"""
    cutoff = datetime.fromisoformat("2026-11-30T07:00:00+09:00")
    available = parse_treasury_curve(xml, cutoff)
    assert {key: row["close"] for key, row in available.items()} == {
        "DGS2": 4.69, "DGS10": 4.94, "DGS30": 5.33,
    }
    assert available["DGS10"]["change_bp"] == 9
    earlier = parse_treasury_curve(xml, datetime.fromisoformat("2026-11-29T07:00:00+09:00"))
    assert earlier["DGS10"]["date"] == "2026-11-25"


def test_treasury_archive_keeps_previous_month_and_checks_official_publish_time(tmp_path):
    import httpx

    from research_automation.collectors.rates import collect_rates

    xml = b"""<feed xmlns="http://www.w3.org/2005/Atom" xmlns:m="urn:metadata" xmlns:d="urn:data">
      <entry><updated>2026-11-30T21:08:19Z</updated><content><m:properties>
        <d:NEW_DATE>2026-11-30T00:00:00</d:NEW_DATE><d:BC_10YEAR>4.93</d:BC_10YEAR>
      </m:properties></content></entry>
      <entry><updated>2026-12-01T20:44:54Z</updated><content><m:properties>
        <d:NEW_DATE>2026-12-01T00:00:00</d:NEW_DATE><d:BC_10YEAR>5.06</d:BC_10YEAR>
      </m:properties></content></entry>
    </feed>"""

    def respond(request):
        if request.url.path.endswith("/current.json"):
            return httpx.Response(200, json={"effective_date": "2026-12-01", "published_at": "2026-12-01T20:46:43.083Z",
                                             "legacy_type": "daily_treasury_yield_curve", "complete": True,
                                             "current": {"Date": "12/01/2026", "10 Yr": "5.06", "2 Yr": "4.84"}})
        if request.url.host == "home.treasury.gov":
            assert request.url.path.endswith("/daily-treasury-rate-archives/par-yield-curve-rates-2026.xml")
            return httpx.Response(200, content=xml)
        return httpx.Response(404)

    before, after = (
        next(r for r in collect_rates(datetime.fromisoformat(f"2026-12-02T{time}:00+09:00"),
                                      tmp_path / time.replace(":", ""), transport=httpx.MockTransport(respond))
             if r["symbol"] == "DGS10")
        for time in ("05:45", "07:00")
    )
    assert before["date"] == "2026-11-30"
    assert after["date"] == "2026-12-01" and after["previous_date"] == "2026-11-30"
    assert after["close"] == 5.06 and after["change_bp"] == 13
    fallback = collect_rates(datetime.fromisoformat("2026-12-02T07:00:00+09:00"), tmp_path / "current_only",
                             transport=httpx.MockTransport(respond))
    two_year = next(row for row in fallback if row["symbol"] == "DGS2")
    assert two_year["transport"] == "official_treasury_current_json" and two_year["close"] == 4.84
    assert two_year["change_bp"] is None


def test_macro_aggregate_ppi_cannot_establish_raw_material_price_direction():
    from research_automation.macro_brief import unsupported_ppi_component_claim
    facts = "미국 근원 PPI 실제 0.4%, 예상 0.2%, 이전 0.0%"
    assert unsupported_ppi_component_claim("원자재 가격 상승이 지속되고 있음을 나타냅니다.", facts)
    assert not unsupported_ppi_component_claim("근원 생산자물가가 예상보다 높았습니다.", facts)
    assert not unsupported_ppi_component_claim("원자재 가격 상승이 지속되고 있습니다.", facts + " 원자재 가격 +0.5%")


def test_weekend_cutoff_reuses_only_a_delivered_previous_edition(tmp_path):
    from zoneinfo import ZoneInfo
    from scripts.daily_brief import previous_covered_cutoff
    cutoff = datetime(2026, 12, 21, 7, tzinfo=ZoneInfo("Asia/Seoul"))
    reports = tmp_path / "reports"
    reports.mkdir()
    (reports / "2026-12-19_us_auto_brief.md").write_text("- 정보 마감: **2026-12-20 07:00 KST**")
    assert previous_covered_cutoff(tmp_path, "us", date(2026, 12, 20), cutoff) is None
    state = tmp_path / "data" / "schedule"
    state.mkdir(parents=True)
    (state / "us-2026-12-19.delivered.json").touch()
    assert previous_covered_cutoff(tmp_path, "us", date(2026, 12, 20), cutoff) == cutoff.replace(day=20)
    assert previous_covered_cutoff(tmp_path, "kr", date(2026, 12, 20), cutoff) is None


def test_delayed_retry_before_next_cutoff_uses_previous_due_session():
    from zoneinfo import ZoneInfo
    from scripts.scheduled_brief import most_recent_due_session
    now = datetime(2026, 12, 21, 9, tzinfo=ZoneInfo("Asia/Seoul"))
    assert most_recent_due_session(now, "kr") == (date(2026, 12, 20), now.replace(day=20, hour=16))
    assert most_recent_due_session(now, "us") == (date(2026, 12, 20), now.replace(hour=7))


def test_inflation_forecast_comparison_respects_headline_core_and_cited_data():
    from research_automation.macro_brief import unsupported_inflation_comparison
    headline = {"label": "미국 PPI (전월 대비)", "fact": "실제 -0.1%, 예상 -0.1%, 이전 0.1%"}
    core = {"label": "미국 근원 PPI (전월 대비)", "fact": "실제 0.4%, 예상 0.2%, 이전 0.0%"}
    cpi = {"label": "미국 CPI (전년 동월 대비)", "fact": "실제 3.7%, 예상 3.7%, 이전 3.7%"}
    assert unsupported_inflation_comparison("미국의 PPI가 예상보다 높은 수준으로 상승하였음에도 불구하고, 물가 압력이 남았습니다.", [headline, core])
    assert unsupported_inflation_comparison("CPI와 PPI 지표가 예상과 일치함에 따라 금리를 봐야 합니다.", [cpi])
    assert not unsupported_inflation_comparison("근원 PPI가 예상보다 높았고 PPI는 예상과 일치했습니다.", [headline, core])
    assert not unsupported_inflation_comparison("PPI가 예상보다 높다면 금리를 확인할 필요가 있습니다.", [headline, core])


def test_naver_index_fallback_excludes_later_and_intraday_price():
    from zoneinfo import ZoneInfo
    from research_automation.collectors.market_snapshot import naver_index_rows
    raw = """<protocol><chartdata symbol="KOSPI"><item data="20261218|5100|5200|5000|5150.48|1"/>
        <item data="20261221|5200|5300|5100|5290.34|1"/><item data="20261222|5200|5300|5100|5210.23|1"/>
        </chartdata></protocol>"""
    cutoff = datetime(2026, 12, 21, 16, tzinfo=ZoneInfo("Asia/Seoul"))
    assert [row["close"] for row in naver_index_rows(raw, "^KS11", cutoff)] == [5150.48, 5290.34]
    assert naver_index_rows(raw, "^KS11", cutoff.replace(hour=14))[-1]["date"] == "2026-12-18"
