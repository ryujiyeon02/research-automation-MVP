"""Zero-Codex scheduled entry point: serialized, idempotent, auditable local execution."""
from __future__ import annotations

import argparse
import fcntl
import json
import os
import subprocess
import socket
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from research_automation.llm.audit import write_json
from scripts.publish_briefs import (
    CALENDAR_PREVIEW,
    CALENDAR_PUBLICATIONS,
    MAP_FILES,
    PUBLIC_CALENDAR,
    REPORT,
    publish,
    report_info,
)



def sync_workspace_reports(root: Path, *, published: bool) -> None:
    installation = root.parent / "installation.json"
    if not installation.is_file():
        return
    project = Path(json.loads(installation.read_text(encoding="utf-8"))["source_project"])
    reports = project / "reports"
    if not project.is_absolute() or not reports.is_dir() or reports.resolve() == (root / "reports").resolve():
        return

    sources = sorted((root / "reports").glob("*_auto_brief*.md"))
    missing = [source for source in sources if not (reports / source.name).exists()]
    if not missing:
        return
    if published:
        def git(*args):
            return subprocess.check_output(["git", *args], cwd=project, text=True, timeout=40,
                                           stderr=subprocess.STDOUT, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})

        try:
            if git("branch", "--show-current").strip() == "main":
                git("fetch", "origin", "main")
                changed = git("diff", "--name-only", "-z", "HEAD", "origin/main").strip("\0").split("\0")
                map_names = (*MAP_FILES, "preview.png", "dashboard-preview.png")
                publication_paths = {Path("README.md"), PUBLIC_CALENDAR, CALENDAR_PUBLICATIONS, CALENDAR_PREVIEW,
                                     *(Path("docs/research-map") / name for name in map_names)}
                if all(Path(path) in publication_paths or (
                    Path(path).parent == Path("reports") and REPORT.fullmatch(Path(path).name)
                ) for path in changed if path):
                    git("merge", "--ff-only", "origin/main")
        except (OSError, subprocess.SubprocessError) as exc:
            print(f"Workspace Git sync unavailable ({type(exc).__name__})", flush=True)

    for source in missing:
        destination = reports / source.name
        if destination.exists():
            print(f"Saved workspace report: {destination}", flush=True)
            continue
        info = report_info(source)
        if not info or not info[2]:
            continue
        # Published reports belong directly in reports, even when Git sync fails.
        copy_to = destination if published else reports / "local" / source.name
        copy_to.parent.mkdir(exist_ok=True)
        if copy_to.exists() or copy_to.is_symlink():
            continue
        with tempfile.NamedTemporaryFile(dir=copy_to.parent) as pending:
            pending.write(info[-1].encode("utf-8"))
            pending.flush()
            try:
                os.link(pending.name, copy_to)
            except FileExistsError:
                continue
        print(f"Saved workspace report: {copy_to}", flush=True)


def refresh_map(root: Path) -> None:
    launcher = Path.home() / ".local" / "bin" / "graphify"
    if not launcher.is_file():
        print("Graphify is unavailable; retaining the previous maps", flush=True)
        return
    with launcher.open("rb") as source:
        shebang = source.readline(512).decode().strip()
    interpreter = Path(shebang.removeprefix("#!"))
    if not shebang.startswith("#!") or not interpreter.is_absolute() or not interpreter.is_file():
        print("Graphify interpreter is unavailable; retaining the previous maps", flush=True)
        return
    try:
        subprocess.run([str(interpreter), "-m", "research_automation.rolling_map"],
                       cwd=root, timeout=95, check=True)
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"Map refresh failed ({type(exc).__name__}); retaining the previous maps", flush=True)


def most_recent_due_session(now: datetime, region: str):
    expected = now.replace(hour=7 if region == "us" else 16, minute=0, second=0, microsecond=0)
    if now < expected:
        expected -= timedelta(days=1)
    session = expected.date() - timedelta(days=1 if region == "us" else 0)
    return session, expected


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--region", choices=["us", "kr"], required=True)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    state = root / "data" / "schedule"
    state.mkdir(parents=True, exist_ok=True)
    now = datetime.now(ZoneInfo("Asia/Seoul"))
    if args.self_test:
        # Verify the newly deployed collection path imports without network/model execution.
        from scripts.daily_brief import main as daily_brief
        assert callable(daily_brief)
        assert (root / "config" / "brief_watchlist.json").exists()
        model = root / "data" / "models" / "krx-finance-4b" / "base.gguf"
        with model.open("rb") as source:
            assert source.read(4) == b"GGUF", "Model file is unavailable"
        write_json(state / "healthcheck.json", {
            "status": "ok", "checked_at": now.isoformat(), "python": sys.executable,
            "root": str(root), "network_requests": 0, "model_calls": 0})
        print("scheduler self-test ok", flush=True)
        return
    day, expected = most_recent_due_session(now, args.region)
    key = f"{args.region}-{day.isoformat()}"
    finished = state / (key + ".done.json")
    delivered = state / (key + ".delivered.json")
    if (finished.exists() and delivered.exists()) or (state / (key + ".recovered.json")).exists():
        print(f"already delivered: {key}", flush=True)
        return
    # DNS failures during maintenance wake are common. A short check avoids starting model/data work.
    for host in ("github.com", "www.yna.co.kr", "query1.finance.yahoo.com"):
        try:
            socket.getaddrinfo(host, 443)
            break
        except OSError:
            continue
    else:
        print("network unavailable; retry after launchd throttle", flush=True)
        raise SystemExit(1)
    with (state / "model.lock").open("w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("another local briefing is running; retry after launchd throttle", flush=True)
            raise SystemExit(1)
        returncode = 0
        if finished.exists():
            print(f"already completed: {key}", flush=True)
        else:
            command = [sys.executable, "-m", "scripts.daily_brief", "--session-date", day.isoformat(),
                       "--region", args.region, "--scheduled"]
            # launchd can coalesce a missed event when the Mac wakes. Label late capture explicitly.
            if now - expected > timedelta(minutes=5):
                command.append("--historical")
            write_json(state / (key + ".running.json"), {"started_at": now.isoformat(), "command": command})
            completed = subprocess.run(command, cwd=root, check=False)
            result = {"region": args.region, "session_date": day.isoformat(),
                      "finished_at": datetime.now(timezone.utc).isoformat(), "returncode": completed.returncode}
            write_json(state / (key + ".result.json"), result)
            returncode = completed.returncode
            if returncode == 0:
                write_json(finished, result)
            (state / (key + ".running.json")).unlink(missing_ok=True)
        if returncode != 0:
            raise SystemExit(returncode)
        published = False
        try:
            refresh_map(root)
            publishing = root / "config" / "github_publication.json"
            if publishing.exists():
                try:
                    subprocess.run([sys.executable, "-m", "scripts.weekly_calendar"],
                                   cwd=root, timeout=70, check=True)
                except (OSError, subprocess.SubprocessError) as exc:
                    print(f"Calendar refresh failed ({type(exc).__name__}); retaining the previous calendar", flush=True)
                publish(root, json.loads(publishing.read_text(encoding="utf-8")))
                published = True
        finally:
            try:
                sync_workspace_reports(root, published=published)
            except (OSError, KeyError, ValueError) as exc:
                print(f"Workspace report copy failed ({type(exc).__name__}): {exc}", flush=True)
        write_json(delivered, {"finished_at": datetime.now(timezone.utc).isoformat(),
                               "github_published": published})


if __name__ == "__main__":
    main()
