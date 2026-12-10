"""Build the eval set from NHTSA's bulk complaints flat file.

Download one of the zip files from https://www.nhtsa.gov/nhtsa-datasets-and-apis
(for example COMPLAINTS_RECEIVED_2020-2024.zip), unzip it, then run:

    python -m carmech.dataset path/to/COMPLAINTS_RECEIVED_2020-2024.txt --n 2000

The file is tab separated with no header. Field layout is documented in CMPL.txt.
One complaint (ODINO) can appear on several rows, one per component, so we group by ODINO.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

from .components import system_of

# 0-based column positions from CMPL.txt
ODINO, MAKE, MODEL, YEAR, COMPDESC, CDESCR, PROD_TYPE = 1, 3, 4, 5, 11, 19, 45

MIN_WORDS = 15  # too-short descriptions are useless for diagnosis


def read_complaints(path: Path) -> dict[str, dict]:
    csv.field_size_limit(sys.maxsize)
    grouped: dict[str, dict] = defaultdict(lambda: {"systems": set()})
    with open(path, encoding="latin-1", newline="") as f:
        for row in csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            if len(row) <= CDESCR:
                continue
            if len(row) > PROD_TYPE and row[PROD_TYPE] and row[PROD_TYPE] != "V":
                continue  # vehicles only, skip tires/equipment/child seats
            system = system_of(row[COMPDESC])
            if not system:
                continue
            rec = grouped[row[ODINO]]
            rec.update(odi=row[ODINO], make=row[MAKE].strip(), model=row[MODEL].strip(),
                       year=row[YEAR].strip(), text=row[CDESCR].strip())
            rec["systems"].add(system)
    return grouped


def build_eval_set(grouped: dict[str, dict], n: int, seed: int = 42) -> list[dict]:
    rows = [
        {**r, "systems": sorted(r["systems"])}
        for r in grouped.values()
        if len(r.get("text", "").split()) >= MIN_WORDS and r.get("year", "9999") != "9999"
    ]
    random.Random(seed).shuffle(rows)
    return rows[:n]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("flat_file", type=Path)
    p.add_argument("--n", type=int, default=2000)
    p.add_argument("--dev", type=int, default=200, help="rows held out for tuning prompts")
    p.add_argument("--out", type=Path, default=Path("data"))
    a = p.parse_args()

    rows = build_eval_set(read_complaints(a.flat_file), a.n + a.dev)
    a.out.mkdir(parents=True, exist_ok=True)
    for name, part in [("dev", rows[: a.dev]), ("test", rows[a.dev :])]:
        with open(a.out / f"{name}.jsonl", "w") as f:
            for r in part:
                f.write(json.dumps(r) + "\n")
        print(f"{name}: {len(part)} complaints")
    counts = Counter(s for r in rows for s in r["systems"])
    print("label counts:", dict(counts.most_common()))


if __name__ == "__main__":
    main()
