"""Download only the pinned Q4 base, LoRA weights and small config files.

No model loading, training, full-precision base download or paid API calls.
"""
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "data" / "models" / "krx-finance-4b"
BASE_REPO = "unsloth/Qwen3-4B-Instruct-2507-GGUF"
BASE_REV = "a06e946bb6b655725eafa393f4a9745d460374c9"
ADAPTER_REPO = "mjun/Qwen3-4B-KRX-Finance"
ADAPTER_REV = "9a5b3722ef4afb4eb3b39c16664b48e12b445a9c"
ARTIFACTS = [
    (BASE_REPO, BASE_REV, "Qwen3-4B-Instruct-2507-Q4_K_M.gguf", "base.gguf",
     2497281120, "3605803b982cb64aead44f6c1b2ae36e3acdb41d8e46c8a94c6533bc4c67e597"),
    (ADAPTER_REPO, ADAPTER_REV, "adapter_model.safetensors", "adapter/adapter_model.safetensors",
     264308896, "658f6ca2cfc6d1d49c2a0a89e815347298c43ec0b4bb74b56923669e2d5fa7e9"),
    (ADAPTER_REPO, ADAPTER_REV, "adapter_config.json", "adapter/adapter_config.json", None, None),
    (ADAPTER_REPO, ADAPTER_REV, "chat_template.jinja", "adapter/chat_template.jinja", None, None),
]


def digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def main() -> None:
    DEST.mkdir(parents=True, exist_ok=True)
    # Bound disk use even on a small laptop; transient converter dependencies are separate.
    missing_bytes = sum(size or 100_000 for _, _, _, target, size, _ in ARTIFACTS
                        if not (DEST / target).exists())
    if shutil.disk_usage(DEST).free < missing_bytes + 2_000_000_000:
        raise RuntimeError("Insufficient free disk space for models and conversion reserve")
    records = []
    with httpx.Client(follow_redirects=True, timeout=120) as client:
        for repo, revision, filename, target, size, expected_hash in ARTIFACTS:
            path = DEST / target
            path.parent.mkdir(parents=True, exist_ok=True)
            valid = (path.exists() and (size is None or path.stat().st_size == size)
                     and (expected_hash is None or digest(path) == expected_hash))
            if not valid:
                url = f"https://huggingface.co/{repo}/resolve/{revision}/{filename}"
                temporary = path.with_suffix(path.suffix + ".part")
                print(f"Downloading {filename}", flush=True)
                total = 0
                checkpoint = 0
                with client.stream("GET", url) as response:
                    response.raise_for_status()
                    with temporary.open("wb") as stream:
                        for chunk in response.iter_bytes(1024 * 1024):
                            stream.write(chunk)
                            total += len(chunk)
                            if total - checkpoint >= 256_000_000:
                                print(f"  {total / 1e9:.2f} GB received", flush=True)
                                checkpoint = total
                if size is not None and temporary.stat().st_size != size:
                    raise RuntimeError(f"Unexpected file size: {filename}")
                if expected_hash is not None and digest(temporary) != expected_hash:
                    temporary.unlink()
                    raise RuntimeError(f"SHA256 mismatch: {filename}")
                temporary.replace(path)
            records.append({"repository": repo, "revision": revision, "file": filename,
                            "local_file": target, "bytes": path.stat().st_size,
                            "sha256": digest(path)})
    (DEST / "manifest.json").write_text(json.dumps(records, indent=2), encoding="utf-8")
    print(f"Verified model files: {DEST}")


if __name__ == "__main__":
    main()
