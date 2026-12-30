#!/usr/bin/env python3
"""Compare two run_eval.py result JSONs (e.g. baseline vs fine-tuned).

Usage: python3 scripts/compare_results.py results/baseline-*.json results/finetuned-*.json
"""
import json
import sys
from pathlib import Path


def load(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return data["summary"], {r["id"]: r for r in data["results"]}


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    sa, ra = load(sys.argv[1])
    sb, rb = load(sys.argv[2])
    print(f"A: {sa['label']} ({sa['model']}) {sa['passed']}/{sa['total']} "
          f"= {sa['pass_rate_pct']} %, avg {sa['avg_latency_s']} s/q")
    print(f"B: {sb['label']} ({sb['model']}) {sb['passed']}/{sb['total']} "
          f"= {sb['pass_rate_pct']} %, avg {sb['avg_latency_s']} s/q")
    print(f"Delta: {sb['pass_rate_pct'] - sa['pass_rate_pct']:+.1f} pp")
    cats = sorted(set(sa["by_category"]) | set(sb["by_category"]))
    for cat in cats:
        a, b = sa["by_category"].get(cat, {}), sb["by_category"].get(cat, {})
        print(f"  {cat}: {a.get('passed', 0)}/{a.get('total', 0)} -> "
              f"{b.get('passed', 0)}/{b.get('total', 0)}")
    gained = [i for i in rb if rb[i]["passed"] and not ra.get(i, {}).get("passed")]
    lost = [i for i in rb if not rb[i]["passed"] and ra.get(i, {}).get("passed")]
    print(f"Gained ({len(gained)}): {', '.join(gained) or '-'}")
    print(f"Lost   ({len(lost)}): {', '.join(lost) or '-'}")
    if sa["prompt_template_sha256"] != sb["prompt_template_sha256"]:
        print("WARNING: prompt templates differ - comparison is not clean.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
