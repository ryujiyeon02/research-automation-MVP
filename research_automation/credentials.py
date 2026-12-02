"""Read only briefing API secrets; never log values or account identifiers."""
import os
from pathlib import Path

from dotenv import dotenv_values

BRIEF_KEYS = ("DART_API_KEY", "MERITZ_APP_KEY", "MERITZ_APP_SECRET", "KIS_APP_KEY", "KIS_APP_SECRET", "SEC_USER_AGENT")


def brief_credentials(root: Path) -> dict:
    path = root / ".env"
    if not path.exists():
        path = root.parent / "briefing-secrets.env"
    values = dotenv_values(path) if path.exists() else {}
    return {key: os.getenv(key) or values.get(key) or "" for key in BRIEF_KEYS}
