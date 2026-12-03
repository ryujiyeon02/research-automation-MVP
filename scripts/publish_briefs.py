"""Publish scheduled Markdown and refresh the README previews and calendar links."""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import tempfile
from datetime import date, datetime
from pathlib import Path

from scripts.weekly_calendar import PUBLIC_CALENDAR

REPORT = re.compile(r"(\d{4}-\d\d-\d\d)_(kr|us)_(auto_)?brief(?:_(\d{6}))?\.md")
CUTOFF = re.compile(r"^- 정보 마감: \*\*(\d{4}-\d\d-\d\d \d\d:\d\d) KST\*\*$", re.MULTILINE)
GENERATED = re.compile(r"^- 실제 수집·생성: (\d{4}-\d\d-\d\d \d\d:\d\d) KST$", re.MULTILINE)
MARKET_TABLE = re.compile(r"^## 시장 데이터\s*\n(.*?)(?=^## |\Z)", re.MULTILINE | re.DOTALL)
NUMBER = re.compile(r"[+-]?[\d,.]+(?:%|bp)?")
CALENDAR_PAGE = PUBLIC_CALENDAR.with_name("index.html")
BRIEFINGS_URL = "https://github.com/ryujiyeon02/research-automation-MVP/blob/main/reports"
METRICS = {
    "kr": (("코스피", "KOSPI"), ("코스닥", "KOSDAQ"), ("원/달러", "USD/KRW")),
    "us": (("S&P 500", "S&P 500"), ("나스닥 종합", "Nasdaq Composite"),
           ("필라델피아 반도체", "Philadelphia Semiconductor"), ("미국 10년물", "US 10-year yield")),
}


def report_info(path: Path):
    match = REPORT.fullmatch(path.name)
    if match is None or path.is_symlink() or not path.is_file():
        return None
    session, region, auto, _ = match.groups()
    body = path.read_text(encoding="utf-8")
    cutoff, generated = CUTOFF.search(body), GENERATED.search(body)
    if not body.startswith(f"# {session} ") or not cutoff or not generated:
        return None
    try:
        date.fromisoformat(session)
        datetime.fromisoformat(cutoff[1])
        datetime.fromisoformat(generated[1])
    except ValueError:
        return None
    return session, region, bool(auto), cutoff[1], generated[1], body


def _market_metrics(body: str, session: str, region: str, language: str) -> str:
    table = MARKET_TABLE.search(body)
    rows = {}
    if table:
        for line in table[1].splitlines():
            parts = [part.strip() for part in line.strip("|").split("|")]
            if len(parts) == 5 and re.fullmatch(r"\d{4}-\d\d-\d\d", parts[1]):
                rows[parts[0]] = parts[1:4]
    metrics = []
    for ko, en in METRICS[region]:
        if ko == "미국 10년물" and "미국 10년물 시장 시세" in rows and (
            ko not in rows or rows["미국 10년물 시장 시세"][0] > rows[ko][0]
        ):
            ko, en = "미국 10년물 시장 시세", "US 10-year market yield"
        if ko not in rows:
            continue  # Exclude reference-only rows and invalid observations.
        observed, value, change = rows[ko]
        label = ko if language == "ko" else en
        if ko.startswith("미국 10년물"):
            level = value.replace(" ", "")
            if NUMBER.fullmatch(level):
                metrics.append(f"{label} **{level}** ({observed})")
        elif NUMBER.fullmatch(change) and change.endswith("%"):
            observed_label = f" ({observed})" if observed != session else ""
            metrics.append(f"{label} **{change}**{observed_label}")
    return ", ".join(metrics) or ("확인 가능한 지표 없음" if language == "ko" else "No available metrics")


def refresh_preview(root: Path) -> None:
    latest = {}
    for path in sorted((root / "reports").glob("*.md")):
        info = report_info(path)
        if info is not None:
            _, region, auto, cutoff, generated, _ = info
            rank = (cutoff, auto, generated, path.name)
            if region not in latest or rank > latest[region][0]:
                latest[region] = (rank, info, path.name)

    readme = root / "README.md"
    original = readme.read_text(encoding="utf-8")
    updated = original
    for language in ("ko", "en"):
        korean = language == "ko"
        lines = [
            "공개 저장된 미국·한국 최신호입니다. 괄호는 지표 관측일입니다." if korean
            else "Latest published issues by market. Dates in parentheses are observation dates.", "",
        ]
        for region, ko, en in (("us", "미국", "US"), ("kr", "한국", "Korea")):
            if region not in latest:
                continue
            _, (session, _, _, cutoff, _, body), name = latest[region]
            indicator = _market_metrics(body, session, region, language)
            detail = f"{ko} 브리핑 자세히 보기" if korean else f"Read the {en} briefing (Korean)"
            if "당일 종가 자료 없음" in body.splitlines()[0]:
                indicator += " · 당일 종가 자료 없음" if korean else " · No same-session closing data"
            elif "사후 재현" in body.splitlines()[0]:
                indicator += " · 사후 재현" if korean else " · Historical reconstruction"
            lines.extend([f"**{ko if korean else en}** · {cutoff} KST", "",
                          indicator, "", f"[{detail}](reports/{name})", ""])
        start = f"<!-- brief-preview:{language}:start -->"
        end = f"<!-- brief-preview:{language}:end -->"
        if updated.count(start) != 1 or updated.count(end) != 1 or updated.index(start) > updated.index(end):
            raise ValueError(f"Expected one README preview block for {language}")
        before, _, remaining = updated.partition(start)
        _, _, after = remaining.partition(end)
        updated = before + "\n".join([start, "", *lines, end]) + after
    if updated != original:
        readme.write_text(updated, encoding="utf-8")

    page = root / CALENDAR_PAGE
    if page.is_file():
        original = page.read_text(encoding="utf-8")
        start, end = "<!-- daily-briefs:start -->", "<!-- daily-briefs:end -->"
        header, marker, rest = original.partition(start)
        if marker and end in rest:
            links = []
            for region, label in (("us", "미국 07시 브리핑"), ("kr", "한국 16시 브리핑")):
                if region in latest:
                    _, (_, _, _, cutoff, _, _), name = latest[region]
                    day = cutoff[:10]
                    links.append(f'      <a href="{BRIEFINGS_URL}/{name}">{label}'
                                 f' <time datetime="{day}">{day[5:].replace("-", ".")}</time> ↗</a>')
            _, _, footer = rest.partition(end)
            updated = header + "\n".join([start, *links, f"      {end}"]) + footer
            if updated != original:
                page.write_text(updated, encoding="utf-8")

MAP_FILES = ("index.html", "graphify-out/graph.html", "window.json")
PUBLIC_GRAPH = "docs/research-map/graphify-out/graph.html"
CALENDAR_PREVIEW = PUBLIC_CALENDAR.with_name("preview.png")


def read_map(root: Path) -> dict[str, bytes]:
    directory = root / "data" / "rolling_economic_map"
    files = [directory / name for name in MAP_FILES]
    if not all(path.is_file() and not path.is_symlink() for path in files):
        return {}
    snapshot = {name: path.read_bytes() for name, path in zip(MAP_FILES, files, strict=True)}
    stamp = json.loads(snapshot["window.json"])["refreshed"]
    if stamp.encode() not in snapshot["index.html"] or snapshot["window.json"] != files[-1].read_bytes():
        return {}
    return snapshot


def capture_preview(directory: Path, url: str, size: str, markers: tuple[bytes, ...]) -> bytes:
    chrome = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    screenshot = directory / "preview.png"
    result = subprocess.run(
        [str(chrome), "--headless", "--disable-gpu", "--no-first-run",
         f"--user-data-dir={directory / 'profile'}", f"--window-size={size}",
         "--force-device-scale-factor=1", "--run-all-compositor-stages-before-draw",
         "--virtual-time-budget=3300", "--timeout=12000",
         f"--screenshot={screenshot}", "--dump-dom", url],
        capture_output=True, check=True, timeout=20,
    )
    if not all(marker in result.stdout for marker in markers):
        raise ValueError("Preview did not render")
    return screenshot.read_bytes()


def capture_map_view(snapshot: dict[str, bytes], source: str) -> bytes:
    """Capture a rendered public map for a script-free README."""
    dashboard = source == "index.html"
    with tempfile.TemporaryDirectory(prefix="map-preview-") as temporary:
        directory = Path(temporary)
        for name in ("index.html", "graphify-out/graph.html"):
            page = directory / name
            page.parent.mkdir(parents=True, exist_ok=True)
            page.write_bytes(snapshot[name])
        url = (directory / source).as_uri()
        if dashboard:
            url += "?view=details"
        markers = (b'<table class="watch-table"', b'<article class="source') if dashboard else (b"<canvas",)
        return capture_preview(directory, url, "1250,1130" if dashboard else "1250,730", markers)


def capture_calendar_view(source: Path) -> bytes:
    with tempfile.TemporaryDirectory(prefix="calendar-preview-") as temporary:
        directory = Path(temporary)
        for name in ("calendar.css", "calendar.js"):
            (directory / name).write_bytes((source / name).read_bytes())
        data = (source / "calendar.json").read_text(encoding="utf-8").replace("<", "\\u003c")
        page = directory / "index.html"
        template = (source / page.name).read_text(encoding="utf-8")
        page.write_text(template.replace("</body>", f'<script id="calendar-data" type="application/json">{data}</script></body>'),
                        encoding="utf-8")
        return capture_preview(directory, page.as_uri(), "1180,660", (b'class="event ', b'class="earnings-cell"'))


def stage_map(checkout: Path, snapshot: dict[str, bytes]) -> list[str]:
    if not snapshot:
        return []
    target = checkout / "docs" / "research-map"
    existing = target / "window.json"
    data = json.loads(snapshot["window.json"])
    stamp = datetime.fromisoformat(data["refreshed"])
    if existing.exists() and datetime.fromisoformat(json.loads(existing.read_bytes())["refreshed"]) > stamp:
        return []
    staged = []
    files = dict(snapshot)
    for source, preview in (("graphify-out/graph.html", "preview.png"), ("index.html", "dashboard-preview.png")):
        published = target / source
        if (target / preview).is_file() and published.is_file() and published.read_bytes() == snapshot[source]:
            continue
        try:
            files[preview] = capture_map_view(snapshot, source)
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            print(f"Map preview unavailable for {source} ({type(exc).__name__}); retaining published map", flush=True)
            return []
    for name, body in files.items():
        path = target / name
        if path.is_symlink():
            raise ValueError(f"Unexpected symlink in public map: {path}")
        if not path.exists() or path.read_bytes() != body:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(body)
            staged.append(path.relative_to(checkout).as_posix())
    return staged


def stage_calendar(checkout: Path, body: bytes | None) -> list[str]:
    if body is None:
        return []
    target = checkout / PUBLIC_CALENDAR
    if target.is_symlink():
        raise ValueError(f"Unexpected symlink in public calendar: {target}")
    if target.exists():
        previous = target.read_bytes()
        if datetime.fromisoformat(json.loads(previous)["updated_at"]) >= datetime.fromisoformat(
            json.loads(body)["updated_at"]
        ):
            return []
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(body)
    return [PUBLIC_CALENDAR.as_posix()]


def publish(root: Path, config: dict) -> None:
    remote, name, email = (config[key] for key in ("remote", "name", "email"))
    if not re.fullmatch(r"https://github\.com/[\w.-]+/[\w.-]+(?:\.git)?", remote):
        raise ValueError("Expected a public GitHub URL without embedded credentials")
    sources = []
    for path in sorted((root / "reports").glob("*_auto_brief*.md")):
        info = report_info(path)
        if info and info[2]:
            sources.append((path.name, info[-1].encode("utf-8")))
    snapshot = read_map(root)
    calendar = root / PUBLIC_CALENDAR
    calendar_body = calendar.read_bytes() if calendar.is_file() and not calendar.is_symlink() else None
    if not sources and not snapshot and calendar_body is None:
        return
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}

    def git(cwd, *args, check=True):
        return subprocess.run(["git", *args], cwd=cwd, env=env, check=check, timeout=40)

    for attempt in range(2):
        with tempfile.TemporaryDirectory(prefix="brief-publish-") as temporary:
            checkout = Path(temporary) / "repository"
            git(temporary, "clone", "--quiet", "--depth", "1", "--branch", "main", remote, str(checkout))
            files = ["README.md", *stage_map(checkout, snapshot), *stage_calendar(checkout, calendar_body)]
            for filename, body in sources:
                destination = checkout / "reports" / filename
                if destination.is_symlink() or (destination.exists() and destination.read_bytes() != body):
                    raise ValueError(f"Report filename already exists with different content: {filename}")
                if not destination.exists():
                    destination.parent.mkdir(exist_ok=True)
                    destination.write_bytes(body)
                    files.append(f"reports/{filename}")
            refresh_preview(checkout)
            if (checkout / CALENDAR_PAGE).is_file():
                files.append(CALENDAR_PAGE.as_posix())
            if PUBLIC_CALENDAR.as_posix() in files:
                try:
                    preview = checkout / CALENDAR_PREVIEW
                    if preview.is_symlink():
                        raise ValueError("Unexpected calendar preview symlink")
                    preview.write_bytes(capture_calendar_view(preview.parent))
                    files.append(CALENDAR_PREVIEW.as_posix())
                except (OSError, ValueError, subprocess.SubprocessError) as exc:
                    print(f"Calendar preview unavailable ({type(exc).__name__})", flush=True)
            if PUBLIC_GRAPH in files:
                # The repository ignores Graphify outputs except this explicitly published HTML.
                git(checkout, "add", "--force", "--", PUBLIC_GRAPH)
                files.remove(PUBLIC_GRAPH)
            git(checkout, "add", "--", *files)
            if git(checkout, "diff", "--cached", "--quiet", check=False).returncode == 0:
                return
            git(checkout, "-c", f"user.name={name}", "-c", f"user.email={email}",
                "commit", "-qm", "Publish latest briefings and economic map")
            if git(checkout, "push", "origin", "HEAD:main", check=False).returncode == 0:
                return
            if attempt:
                raise RuntimeError("GitHub publication failed after retry")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Refresh README and calendar links from checked-out reports")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    refresh_preview(parser.parse_args().root)
