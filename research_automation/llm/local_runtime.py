"""One local server, bounded context/CPU usage, automatic shutdown on exit."""
from __future__ import annotations

import fcntl
import shutil
import socket
import subprocess
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

import httpx


@contextmanager
def model_lock() -> Iterator[None]:
    path = Path.home() / ".cache" / "research-automation" / "model.lock"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise RuntimeError("Another local research model is running; refusing a second load") from exc
        try:
            yield
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)


@contextmanager
def local_server(root: Path, port: int = 8080) -> Iterator[str]:
    binary = shutil.which("llama-server")
    if not binary:
        raise RuntimeError("llama-server is missing; install llama.cpp first")
    model_dir = root / "data" / "models" / "krx-finance-4b"
    base, adapter = model_dir / "base.gguf", model_dir / "adapter.gguf"
    template = model_dir / "adapter" / "chat_template.jinja"
    if not all(path.is_file() for path in (base, adapter, template)):
        raise RuntimeError("Model files/conversion missing; see docs/local_krx_model.md")
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", port))
        selected_port = probe.getsockname()[1]
    url = f"http://127.0.0.1:{selected_port}"
    command = [binary, "--model", str(base), "--lora", str(adapter),
               "--chat-template-file", str(template), "--alias", "krx-finance-4b",
               "--host", "127.0.0.1", "--port", str(selected_port),
               "--ctx-size", "4096", "--parallel", "1", "--threads", "2",
               "--threads-batch", "2", "--batch-size", "256", "--ubatch-size", "128",
               "--no-warmup"]
    log_dir = root / "data" / "local_runtime"
    log_dir.mkdir(parents=True, exist_ok=True)
    with (log_dir / "llama-server.log").open("a", encoding="utf-8") as log, model_lock():
        process = subprocess.Popen(["nice", "-n", "10", *command], stdout=log, stderr=log)
        try:
            with httpx.Client(timeout=2, trust_env=False) as client:
                deadline = time.monotonic() + 90
                while time.monotonic() < deadline:
                    if process.poll() is not None:
                        raise RuntimeError("llama-server failed; inspect data/local_runtime/llama-server.log")
                    try:
                        if client.get(url + "/health").status_code == 200:
                            break
                    except httpx.HTTPError:
                        pass
                    time.sleep(0.25)
                else:
                    raise TimeoutError("Local model startup timed out")
            yield url
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)
