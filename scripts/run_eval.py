#!/usr/bin/env python3
"""Run the 50 held-out test questions against a local model (stdlib only).

Same harness for baseline (base model, no dataset) and fine-tuned model,
so the two runs are directly comparable. Backends:
  ollama    - local Ollama server (http://127.0.0.1:11434), works offline
  llama-cli - llama.cpp binary + local GGUF file, fully offline
  mock      - returns a fixed non-answer; only to self-test the harness

Scoring: a question passes only if the answer satisfies EVERY fact
group in must_include_all_groups (at least one alternative per group,
case- and diacritics-insensitive) and contains none of the optional
must_not_include phrases. Old test files with must_include_any are
still accepted (treated as a single group) so old reports stay
comparable in shape. This is a smoke metric, not a semantic judge;
read the failures in the Markdown report before drawing conclusions.

Examples:
  python3 scripts/run_eval.py --backend ollama --model qwen2.5:1.5b --label baseline
  python3 scripts/run_eval.py --backend ollama --model cyber-qwen --label finetuned
  python3 scripts/run_eval.py --backend llama-cli --gguf model.gguf --label finetuned-offline
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import unicodedata
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROMPT_TEMPLATE = (
    "Odpovedz stručne a vecne po slovensky, najviac piatimi vetami.\n"
    "Otázka: {question}\nOdpoveď:"
)


def norm(text: str) -> str:
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", text)


def score(answer: str, test: dict) -> dict:
    """Pass = every fact group hit and no forbidden phrase present."""
    haystack = norm(answer)
    groups = test.get("must_include_all_groups")
    if not groups and test.get("must_include_any"):  # legacy format
        groups = [test["must_include_any"]]
    groups = groups or []
    hits, missed = [], []
    for group in groups:
        hit = next((k for k in group if norm(k) in haystack), None)
        if hit is None:
            missed.append(group)
        else:
            hits.append(hit)
    forbidden = [k for k in test.get("must_not_include", [])
                 if norm(k) in haystack]
    passed = bool(groups) and not missed and not forbidden
    return {"passed": passed, "hits": hits, "missed_groups": missed,
            "forbidden_hits": forbidden,
            "coverage": (len(groups) - len(missed)) / len(groups) if groups else 0.0}


def ask_ollama(args, prompt: str) -> str:
    body = json.dumps({
        "model": args.model, "prompt": prompt, "stream": False,
        "options": {"temperature": args.temperature, "num_predict": args.max_tokens},
    }).encode()
    req = urllib.request.Request(args.ollama_url + "/api/generate", data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=args.timeout) as resp:
        return json.loads(resp.read())["response"].strip()


def ask_llama_cli(args, prompt: str) -> str:
    env = {**os.environ, "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1"}
    cmd = [args.llama_cli, "-m", args.gguf, "-p", prompt,
           "-n", str(args.max_tokens), "--temp", str(args.temperature),
           "--no-display-prompt", "-no-cnv"]
    out = subprocess.run(cmd, capture_output=True, text=True,
                         timeout=args.timeout, env=env)
    if out.returncode != 0:
        raise RuntimeError(f"llama-cli failed: {out.stderr[-500:]}")
    return out.stdout.strip()


def ask_mock(args, prompt: str) -> str:
    return "Neviem."


BACKENDS = {"ollama": ask_ollama, "llama-cli": ask_llama_cli, "mock": ask_mock}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--backend", choices=BACKENDS, required=True)
    ap.add_argument("--label", required=True, help="e.g. baseline / finetuned / finetuned-offline")
    ap.add_argument("--model", default="", help="Ollama model name")
    ap.add_argument("--gguf", default="", help="path to GGUF file (llama-cli)")
    ap.add_argument("--llama-cli", default="llama-cli")
    ap.add_argument("--ollama-url", default="http://127.0.0.1:11434")
    ap.add_argument("--tests", default=str(ROOT / "tests/test_questions.jsonl"))
    ap.add_argument("--out-dir", default=str(ROOT / "results"))
    ap.add_argument("--limit", type=int, default=0, help="only first N questions")
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--max-tokens", type=int, default=160)
    ap.add_argument("--timeout", type=int, default=300)
    args = ap.parse_args()

    if args.backend == "ollama" and not args.model:
        ap.error("--model is required for ollama")
    if args.backend == "llama-cli" and not Path(args.gguf).exists():
        ap.error(f"GGUF file not found: {args.gguf}")
    if args.backend == "ollama" and "127.0.0.1" not in args.ollama_url \
            and "localhost" not in args.ollama_url:
        print("WARNING: non-local Ollama URL - this run is NOT offline.", file=sys.stderr)

    tests = [json.loads(l) for l in Path(args.tests).read_text(encoding="utf-8").splitlines() if l.strip()]
    if args.limit:
        tests = tests[:args.limit]
    ask = BACKENDS[args.backend]

    results = []
    for i, t in enumerate(tests, 1):
        prompt = PROMPT_TEMPLATE.format(question=t["question"])
        start = time.time()
        try:
            answer, error = ask(args, prompt), None
        except Exception as e:  # keep going; record the failure per question
            answer, error = "", str(e)
        latency = time.time() - start
        s = score(answer, t)
        results.append({**t, "answer": answer, "error": error,
                        "latency_s": round(latency, 3), **s})
        print(f"[{i}/{len(tests)}] {t['id']} {'PASS' if s['passed'] else 'FAIL'} "
              f"({latency:.1f}s)")

    passed = sum(r["passed"] for r in results)
    by_cat = {}
    for r in results:
        c = by_cat.setdefault(r["category"], {"passed": 0, "total": 0})
        c["total"] += 1
        c["passed"] += r["passed"]
    summary = {
        "label": args.label, "backend": args.backend,
        "model": args.model or Path(args.gguf).name or "mock",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "temperature": args.temperature, "max_tokens": args.max_tokens,
        "prompt_template_sha256": hashlib.sha256(PROMPT_TEMPLATE.encode()).hexdigest(),
        "total": len(results), "passed": passed,
        "pass_rate_pct": round(100 * passed / len(results), 1) if results else 0,
        "avg_coverage": round(sum(r["coverage"] for r in results) / len(results), 3) if results else 0,
        "avg_latency_s": round(sum(r["latency_s"] for r in results) / len(results), 2) if results else 0,
        "by_category": by_cat,
    }

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    json_path = out_dir / f"{args.label}-{stamp}.json"
    json_path.write_text(json.dumps({"summary": summary, "results": results},
                                    ensure_ascii=False, indent=2), encoding="utf-8")
    md = [f"# Eval: {args.label}", "",
          f"- Model: `{summary['model']}` via {args.backend}, temp {args.temperature}",
          f"- Score: **{passed}/{len(results)} ({summary['pass_rate_pct']} %)** "
          f"fact-group pass, avg coverage {summary['avg_coverage']}, "
          f"avg latency {summary['avg_latency_s']} s/q", ""]
    for cat, c in sorted(by_cat.items()):
        md.append(f"- {cat}: {c['passed']}/{c['total']}")
    md += ["", "## Failures", ""]
    for r in results:
        if not r["passed"]:
            md += [f"### {r['id']} ({r['category']})", f"Q: {r['question']}",
                   f"Expected: {r['expected_answer']}",
                   f"Got: {r['answer'] or r['error']}", ""]
    md_path = out_dir / f"{args.label}-{stamp}.md"
    md_path.write_text("\n".join(md), encoding="utf-8")

    print(f"\n{args.label}: {passed}/{len(results)} ({summary['pass_rate_pct']} %)")
    print(f"Report: {md_path}\nRaw:    {json_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
