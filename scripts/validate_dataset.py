#!/usr/bin/env python3
"""Validate the cyber-model dataset and held-out test set (stdlib only).

Checks: JSONL parsing, required fields, valid difficulty values,
duplicate questions/IDs, test-vs-train fuzzy similarity (must stay
<= 0.60 so tests measure generalisation, not memorisation), near-
duplicate training questions (> 0.85, reported), scoring groups on
every test, and length statistics.
Exit code 0 = OK, 1 = problems found.
"""
import difflib
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRAIN_FILES = ["data/networking.jsonl", "data/ai.jsonl",
               "data/cybersecurity.jsonl", "data/refusals.jsonl"]
TEST_FILE = "tests/test_questions.jsonl"
TEST_TRAIN_MAX = 0.60
NEAR_DUP = 0.85
DIFFICULTIES = {"basic", "intermediate", "advanced"}


def norm(text: str) -> str:
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return " ".join(re.sub(r"[^a-z0-9 ]+", " ", text).split())


def similarity(a: str, b: str) -> float:
    """Max of difflib ratio and token Jaccard on normalised text."""
    na, nb = norm(a), norm(b)
    ratio = difflib.SequenceMatcher(None, na, nb).ratio()
    ta, tb = set(na.split()), set(nb.split())
    jaccard = len(ta & tb) / len(ta | tb) if ta | tb else 0.0
    return max(ratio, jaccard)


def load_jsonl(path: Path, problems: list) -> list:
    rows = []
    if not path.exists():
        problems.append(f"missing file: {path}")
        return rows
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            problems.append(f"{path.name}:{i} empty line")
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as e:
            problems.append(f"{path.name}:{i} invalid JSON: {e}")
    return rows


def main() -> int:
    problems, warnings = [], []
    train, tests = [], []
    for rel in TRAIN_FILES:
        rows = load_jsonl(ROOT / rel, problems)
        print(f"{rel}: {len(rows)} rows")
        train += rows
    tests = load_jsonl(ROOT / TEST_FILE, problems)
    print(f"{TEST_FILE}: {len(tests)} rows")

    for row in train:
        for field in ("id", "category", "question", "answer"):
            if not str(row.get(field, "")).strip():
                problems.append(f"train {row.get('id', '?')}: empty {field}")
        if row.get("difficulty") not in DIFFICULTIES:
            problems.append(f"train {row.get('id', '?')}: bad difficulty "
                            f"{row.get('difficulty')!r}")
    for row in tests:
        for field in ("id", "category", "question", "expected_answer"):
            if not str(row.get(field, "")).strip():
                problems.append(f"test {row.get('id', '?')}: empty {field}")
        groups = row.get("must_include_all_groups")
        if not groups or not all(isinstance(g, list) and g for g in groups):
            problems.append(f"test {row.get('id', '?')}: "
                            "missing/empty must_include_all_groups")
        if not isinstance(row.get("must_not_include", []), list):
            problems.append(f"test {row.get('id', '?')}: must_not_include not a list")

    ids = [r["id"] for r in train + tests if "id" in r]
    dup_ids = [i for i, c in Counter(ids).items() if c > 1]
    if dup_ids:
        problems.append(f"duplicate ids: {dup_ids}")

    train_q = {}
    for row in train:
        key = norm(row["question"])
        if key in train_q:
            problems.append(f"duplicate train question: {row['id']} == {train_q[key]}")
        train_q[key] = row["id"]

    # Test-vs-train contamination check (fuzzy, threshold 0.60).
    max_sim, max_pair = 0.0, None
    for row in tests:
        for t in train:
            s = similarity(row["question"], t["question"])
            if s > max_sim:
                max_sim, max_pair = s, (row["id"], t["id"])
            if s > TEST_TRAIN_MAX:
                problems.append(
                    f"test too similar to train: {row['id']} ~ {t['id']} "
                    f"(sim={s:.3f} > {TEST_TRAIN_MAX})")
    print(f"\nMax test-train similarity: {max_sim:.3f} "
          f"({max_pair[0]} vs {max_pair[1]}), threshold {TEST_TRAIN_MAX}")

    # Near-duplicate training questions (warning only; distinct concepts
    # can share wording, true duplicates should be merged).
    near = []
    for i in range(len(train)):
        for j in range(i + 1, len(train)):
            s = similarity(train[i]["question"], train[j]["question"])
            if s > NEAR_DUP:
                near.append((s, train[i]["id"], train[j]["id"]))
    print(f"Train pairs with similarity > {NEAR_DUP}: {len(near)}")
    for s, a, b in sorted(near, reverse=True):
        warnings.append(f"near-duplicate train pair: {a} ~ {b} (sim={s:.3f})")

    print("\nTrain by category:", dict(Counter(r["category"] for r in train)))
    print("Train by difficulty:", dict(Counter(r.get("difficulty", "?") for r in train)))
    print("Train by language:", dict(Counter(r.get("language", "?") for r in train)))
    print("Tests by category:", dict(Counter(r["category"] for r in tests)))
    qlens = [len(r["question"].split()) for r in train]
    alens = [len(r["answer"].split()) for r in train]
    sents = [len([x for x in re.split(r"[.!?]+", r["answer"]) if x.strip()])
             for r in train]
    co_je = sum(r["question"].lower().startswith("čo je") for r in train)
    if qlens:
        print(f"Question words: min {min(qlens)} avg {sum(qlens)/len(qlens):.1f} max {max(qlens)}")
        print(f"Answer words:   min {min(alens)} avg {sum(alens)/len(alens):.1f} max {max(alens)}")
        print(f"Answer sentences: avg {sum(sents)/len(sents):.2f}, "
              f"3+ sentences: {sum(s >= 3 for s in sents)}/{len(sents)}")
        print(f"Questions starting 'Čo je': {co_je}/{len(train)} "
              f"({100*co_je/len(train):.1f} %)")

    for w in warnings:
        print("WARNING:", w)
    if problems:
        print(f"\nFAILED with {len(problems)} problem(s):")
        for p in problems:
            print(" -", p)
        return 1
    print(f"\nOK: {len(train)} train pairs, {len(tests)} test questions, no problems"
          + (f", {len(warnings)} warning(s)" if warnings else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
