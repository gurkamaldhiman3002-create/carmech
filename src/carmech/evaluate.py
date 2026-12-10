"""Score any predictor on the eval set.

A prediction is correct at k if any of the complaint's true systems is in the top k guesses.

    python -m carmech.evaluate data/test.jsonl --predictor baseline
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Callable
from pathlib import Path

from .components import SAFETY_CRITICAL

Predictor = Callable[[str], list[str]]  # complaint text -> ranked systems


def score(rows: list[dict], predict: Predictor) -> dict:
    hit1 = hit3 = safety_total = safety_missed = 0
    for r in rows:
        guesses = predict(r["text"])
        truth = set(r["systems"])
        hit1 += bool(truth & set(guesses[:1]))
        hit3 += bool(truth & set(guesses[:3]))
        if truth & SAFETY_CRITICAL:
            safety_total += 1
            # missed = none of the top 3 guesses is safety-critical
            safety_missed += not (set(guesses[:3]) & SAFETY_CRITICAL)
    n = len(rows) or 1
    return {
        "n": len(rows),
        "top1": round(hit1 / n, 3),
        "top3": round(hit3 / n, 3),
        "safety_cases": safety_total,
        "safety_missed_rate": round(safety_missed / (safety_total or 1), 3),
    }


def load(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("eval_file", type=Path)
    p.add_argument("--predictor", default="baseline", choices=["baseline"])
    a = p.parse_args()
    from .baseline import predict

    print(json.dumps(score(load(a.eval_file), predict), indent=2))


if __name__ == "__main__":
    main()
