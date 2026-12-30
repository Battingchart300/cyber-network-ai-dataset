#!/usr/bin/env python3
"""Verify the fine-tuned model really works offline (stdlib only).

1. GGUF file exists, has the GGUF magic header, report size (+ sha256).
2. Optionally run one prompt through llama-cli with offline env vars.
   For a true offline proof, disconnect Wi-Fi / enable airplane mode first;
   this script cannot cut the network for you, it only uses local files.

Examples:
  python3 scripts/offline_check.py --gguf cyber-qwen.gguf
  python3 scripts/offline_check.py --gguf cyber-qwen.gguf --llama-cli ./llama-cli --run
"""
import argparse
import hashlib
import os
import subprocess
import sys
import time
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--gguf", required=True)
    ap.add_argument("--llama-cli", default="llama-cli")
    ap.add_argument("--run", action="store_true", help="run one test prompt")
    ap.add_argument("--prompt", default="Čo je firewall? Odpovedz jednou vetou po slovensky.")
    ap.add_argument("--hash", action="store_true", help="compute sha256 (slow on big files)")
    args = ap.parse_args()

    path = Path(args.gguf)
    if not path.exists():
        print(f"NOT READY: GGUF file not found: {path}")
        print("Train + convert the model first (see TEST_PLAN.md).")
        return 1
    with path.open("rb") as f:
        magic = f.read(4)
    if magic != b"GGUF":
        print(f"FAILED: {path} does not start with GGUF magic (got {magic!r})")
        return 1
    size_mb = path.stat().st_size / 1e6
    print(f"OK: {path.name} is a GGUF file, {size_mb:.0f} MB")
    if args.hash:
        h = hashlib.sha256()
        with path.open("rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        print(f"sha256: {h.hexdigest()}")

    if args.run:
        env = {**os.environ, "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1"}
        cmd = [args.llama_cli, "-m", str(path), "-p", args.prompt,
               "-n", "80", "--temp", "0", "--no-display-prompt", "-no-cnv"]
        print("Running one prompt locally (disconnect Wi-Fi first for a true test)...")
        start = time.time()
        try:
            out = subprocess.run(cmd, capture_output=True, text=True, timeout=600, env=env)
        except FileNotFoundError:
            print(f"FAILED: llama-cli binary not found: {args.llama_cli}")
            return 1
        elapsed = time.time() - start
        if out.returncode != 0:
            print(f"FAILED: llama-cli exit {out.returncode}\n{out.stderr[-500:]}")
            return 1
        print(f"Answer ({elapsed:.1f}s): {out.stdout.strip()}")
    print("Offline check passed." if args.run else
          "File check passed. Re-run with --run (Wi-Fi off) for the full proof.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
