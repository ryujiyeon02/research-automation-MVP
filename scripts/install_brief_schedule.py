"""Install two per-user jobs with allowlisted private API credentials and local inference."""
from __future__ import annotations

import argparse
import os
import plistlib
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

from dotenv import set_key

from research_automation.credentials import brief_credentials
from research_automation.llm.audit import write_json

LABEL_PREFIX = "com.ryujiyeon.research-brief"


def make_plist(region: str, python: Path, app: Path, logs: Path, probe: bool = False) -> dict:
    label = LABEL_PREFIX + (".probe" if probe else "." + region)
    args = [str(python), "-m", "scripts.scheduled_brief", "--region", region]
    if probe:
        args.append("--self-test")
    result = {"Label": label, "ProgramArguments": args, "WorkingDirectory": str(app),
              "EnvironmentVariables": {"PATH": "/opt/homebrew/bin:/usr/bin:/bin", "PYTHONUNBUFFERED": "1"},
              "StandardOutPath": str(logs / (label + ".log")),
              "StandardErrorPath": str(logs / (label + ".error.log")),
              "ProcessType": "Background", "LowPriorityIO": True, "Nice": 10}
    if probe:
        result["RunAtLoad"] = True
    else:
        result["StartCalendarInterval"] = {"Hour": 7 if region == "us" else 16, "Minute": 0}
        result["KeepAlive"] = {"SuccessfulExit": False}
        result["ThrottleInterval"] = 900
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--publish-github", action="store_true",
                        help="Upload scheduled Markdown and README previews to the GitHub origin")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    if datetime.now().astimezone().utcoffset() != timedelta(hours=9):
        raise RuntimeError("These local calendar jobs require the Mac system timezone to be KST")
    support = Path.home() / "Library" / "Application Support" / "research-automation"
    app = support / "app"
    logs = support / "logs"
    agents = Path.home() / "Library" / "LaunchAgents"
    for directory in (app / "scripts", logs, agents, support / "models"):
        directory.mkdir(parents=True, exist_ok=True)
    # Own newly installed model files move on the same volume; no second multi-GB copy.
    model_source = root / "data" / "models" / "krx-finance-4b"
    model_target = support / "models" / "krx-finance-4b"
    if not model_target.exists():
        if model_source.is_symlink():
            raise RuntimeError("Unexpected model symlink; refusing to replace it")
        shutil.move(str(model_source), str(model_target))
        model_source.symlink_to(model_target, target_is_directory=True)
    elif model_source.resolve() != model_target.resolve():
        raise RuntimeError("Different model directories already exist; refusing to overwrite")
    # Copy only required modules. Credentials go separately to a private allowlisted file.
    for package in ("research_automation", "research_automation/collectors", "research_automation/llm"):
        (app / package).mkdir(parents=True, exist_ok=True)
        (app / package / "__init__.py").write_text("", encoding="utf-8")
    modules = ["briefing.py", "brief_context.py", "config.py", "credentials.py", "db.py", "issues.py", "sector_render.py", "sector_commentary.py", "macro_brief.py", "disclosure_facts.py", "models.py", "collectors/news.py", "collectors/articles.py",
               "collectors/market_snapshot.py", "collectors/rates.py", "collectors/monetary_policy.py", "llm/audit.py",
               "collectors/meritz.py", "collectors/flows.py", "collectors/dart.py", "collectors/calendar.py",
               "collectors/earnings_calendar.py", "collectors/release_news.py", "collectors/sec_edgar.py",
               "collectors/stock_discovery.py", "collectors/sector_board.py",
               "llm/ollama.py", "llm/llama_cpp.py", "llm/local_runtime.py",
               "llm/news_priority.py", "news_duplicates.py",
               "rolling_map.py", "economic_map.html"]
    for filename in modules:
        shutil.copy2(root / "research_automation" / filename, app / "research_automation" / filename)
    for filename in ("daily_brief.py", "scheduled_brief.py", "publish_briefs.py", "weekly_calendar.py"):
        shutil.copy2(root / "scripts" / filename, app / "scripts" / filename)
    (app / "config").mkdir(exist_ok=True)
    for filename in ("brief_watchlist.json", "economic_map_watchlist.json"):
        shutil.copy2(root / "config" / filename, app / "config" / filename)
    publishing = app / "config" / "github_publication.json"
    if args.publish_github:
        def get_git(*arguments):
            return subprocess.check_output(["git", *arguments], cwd=root, text=True).strip()

        write_json(publishing, {
            "remote": get_git("remote", "get-url", "origin"),
            "name": get_git("config", "user.name"), "email": get_git("config", "user.email"),
        })
    credentials = brief_credentials(root)
    fd, secret_name = tempfile.mkstemp(dir=support, prefix=".briefing-secrets-")
    os.close(fd)  # mkstemp creates mode 0600 before any values are written.
    try:
        for key, value in credentials.items():
            set_key(secret_name, key, value)
        os.chmod(secret_name, 0o600)
        os.replace(secret_name, support / "briefing-secrets.env")
    finally:
        Path(secret_name).unlink(missing_ok=True)
    (app / "data" / "models").mkdir(parents=True, exist_ok=True)
    link = app / "data" / "models" / "krx-finance-4b"
    if not link.exists():
        link.symlink_to(model_target, target_is_directory=True)
    (app / "reports").mkdir(exist_ok=True)
    domain = f"gui/{os.getuid()}"
    jobs = []
    for region in ("us", "kr"):
        specification = make_plist(region, Path(sys.executable), app, logs)
        path = agents / (specification["Label"] + ".plist")
        with path.open("wb") as output:
            plistlib.dump(specification, output)
        subprocess.run(["launchctl", "bootout", domain + "/" + specification["Label"]],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
        subprocess.run(["launchctl", "bootstrap", domain, str(path)], check=True)
        jobs.append({"label": specification["Label"], "path": str(path),
                     "hour": specification["StartCalendarInterval"]["Hour"]})
    write_json(support / "installation.json", {
        "source_project": str(root), "runtime_app": str(app), "model_directory": str(model_target),
        "report_directory": str(app / "reports"), "credential_storage": "allowlisted_private_0600_file",
        "credential_names": list(credentials), "github_publication": publishing.exists(), "jobs": jobs})
    print(f"Installed: US 07:00 / KR 16:00, local system timezone. Reports: {app / 'reports'}")


if __name__ == "__main__":
    main()
