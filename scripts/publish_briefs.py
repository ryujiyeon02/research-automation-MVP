"""Publish scheduled Markdown and refresh both README previews in the same Git commit."""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import tempfile
from datetime import date, datetime
from html import escape
from pathlib import Path
from unicodedata import east_asian_width

REPORT = re.compile(r"(\d{4}-\d\d-\d\d)_(kr|us)_(auto_)?brief(?:_(\d{6}))?\.md")
CUTOFF = re.compile(r"^- 정보 마감: \*\*(\d{4}-\d\d-\d\d \d\d:\d\d) KST\*\*$", re.MULTILINE)
GENERATED = re.compile(r"^- 실제 수집·생성: (\d{4}-\d\d-\d\d \d\d:\d\d) KST$", re.MULTILINE)
MARKET_TABLE = re.compile(r"^## 시장 데이터\s*\n(.*?)(?=^## |\Z)", re.MULTILINE | re.DOTALL)
NUMBER = re.compile(r"[+-]?[\d,.]+(?:%|bp)?")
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
        if ko not in rows:
            continue  # Exclude reference-only rows and invalid observations.
        observed, value, change = rows[ko]
        label = ko if language == "ko" else en
        if ko == "미국 10년물":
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



MAP_FILES = ("index.html", "graphify-out/graph.html", "window.json")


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


def _short_label(value: str, limit: int) -> str:
    width = 0
    for index, char in enumerate(value):
        width += 2 if east_asian_width(char) in {"W", "F"} else 1
        if width > limit:
            return value[:index].rstrip() + "…"
    return value


def render_map_preview(data: dict) -> bytes:
    """Draw a compact, script-free subset of the published graph for GitHub Markdown."""
    events = data["events"]
    titles = {event["id"]: event["title"] for event in events}
    priority = {"네오클라우드": 0, "데이터센터": 1}
    ranked = sorted(events, key=lambda event: (
        priority.get(event["category"], 2),
        not any("공시" in source["kind"] for source in event["sources"]),
    ))
    rows = []
    for event in ranked:
        if event["category"] in {category for category, _, _ in rows}:
            continue
        neighbors = [(source["publisher"], source["kind"]) for source in event["sources"][:2]]
        if len(neighbors) < 2 and event["links"]:
            link = event["links"][0]
            other = link["target"] if link["source"] == event["id"] else link["source"]
            neighbors.append((titles[other], link["relation"]))
        if len(neighbors) == 2:
            rows.append((event["category"], event["title"], neighbors))
        if len(rows) == 4:
            break
    # Keep the preview useful for first runs with a small archive.
    if not rows:
        for event in events[:3]:
            rows.append((event["category"], event["title"], [
                (source["publisher"], source["kind"]) for source in event["sources"][:2]
            ]))

    height = 144 + 92 * len(rows)
    frame = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 {height}" width="760" height="{height}" '
        'role="img" aria-labelledby="title desc">',
        '<title id="title">최근 5거래일 경제지도</title>',
        '<desc id="desc">주요 사건과 연결된 기사, 공시 및 다른 사건의 일부입니다.</desc>',
        f'<rect x="1" y="1" width="758" height="{height - 2}" rx="17" fill="#f7fafd" stroke="#cbd8e7"/>',
        '<g font-family="system-ui, Apple SD Gothic Neo, Malgun Gothic, Noto Sans CJK KR, sans-serif">',
    ]

    def text(x, y, label, size=16, fill="#172b43", bold=False):
        weight = ' font-weight="700"' if bold else ""
        frame.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}"{weight}>{escape(label)}</text>')

    text(26, 42, "최근 5거래일 경제지도", 28, bold=True)
    ranges = []
    for market, label in (("kr", "한국"), ("us", "미국")):
        days = data["windows"][market]["days"]
        ranges.append(f"{label} {days[0][5:].replace('-', '/')}–{days[-1][5:].replace('-', '/')}")
    text(26, 70, "  ·  ".join(ranges) + f"  ·  전체 사건 {len(events)}건", 16, "#405d79")
    text(26, 111, "주요 사건", 16, "#405d79", True)
    text(470, 111, "연결된 출처·사건", 16, "#405d79", True)
    for index, (category, title, neighbors) in enumerate(rows):
        top = 126 + index * 92
        midpoint = top + 39
        frame.append(f'<rect x="26" y="{top + 6}" width="367" height="66" rx="9" fill="#193a60"/>')
        text(42, top + 30, category, 13, "#d1e1f3")
        text(42, top + 55, _short_label(title, 38), 18, "#fff", True)
        for offset, (label, kind) in enumerate(neighbors):
            y = top + 2 + offset * 40
            frame.append(f'<path d="M393 {midpoint} H431 V{y + 17} H470" fill="none" stroke="#84a0bf" stroke-width="2"/>')
            frame.append(f'<rect x="470" y="{y}" width="264" height="34" rx="7" fill="#fff" stroke="#cbd8e7"/>')
            text(482, y + 15, _short_label(label, 31), 14)
            text(482, y + 28, kind, 11, "#405d79")
    return ("\n".join([*frame, "</g>", "</svg>"]) + "\n").encode("utf-8")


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
    files = {**snapshot, "preview.svg": render_map_preview(data)}
    for name, body in files.items():
        path = target / name
        if path.is_symlink():
            raise ValueError(f"Unexpected symlink in public map: {path}")
        if not path.exists() or path.read_bytes() != body:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(body)
            staged.append(path.relative_to(checkout).as_posix())
    return staged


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
    if not sources and not snapshot:
        return
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}

    def git(cwd, *args, check=True):
        return subprocess.run(["git", *args], cwd=cwd, env=env, check=check, timeout=40)

    for attempt in range(2):
        with tempfile.TemporaryDirectory(prefix="brief-publish-") as temporary:
            checkout = Path(temporary) / "repository"
            git(temporary, "clone", "--quiet", "--depth", "1", "--branch", "main", remote, str(checkout))
            files = ["README.md", *stage_map(checkout, snapshot)]
            for filename, body in sources:
                destination = checkout / "reports" / filename
                if destination.is_symlink() or (destination.exists() and destination.read_bytes() != body):
                    raise ValueError(f"Report filename already exists with different content: {filename}")
                if not destination.exists():
                    destination.parent.mkdir(exist_ok=True)
                    destination.write_bytes(body)
                    files.append(f"reports/{filename}")
            refresh_preview(checkout)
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
    parser = argparse.ArgumentParser(description="Refresh README from locally checked-out reports")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    refresh_preview(parser.parse_args().root)
