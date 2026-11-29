"""Run the local model only until interrupted, then release its memory."""
from __future__ import annotations

import argparse
import time
from pathlib import Path

from research_automation.llm.local_runtime import local_server


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    try:
        with local_server(Path(__file__).resolve().parents[1], args.port) as url:
            print(f"Local KRX finance model ready: {url}; Ctrl+C to stop", flush=True)
            while True:
                time.sleep(1)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
