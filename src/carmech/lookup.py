"""Try the NHTSA tools live.

    python -m carmech.lookup --make honda --model civic --year 2015
    python -m carmech.lookup --vin <17-character VIN>
"""

from __future__ import annotations

import argparse
from collections import Counter

from .nhtsa import NHTSAClient


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--vin")
    p.add_argument("--make")
    p.add_argument("--model")
    p.add_argument("--year", type=int)
    a = p.parse_args()

    c = NHTSAClient()
    if a.vin:
        v = c.decode_vin(a.vin)
        print(f"Decoded: {v.year} {v.make} {v.model} {v.engine or ''}")
        make, model, year = v.make, v.model, v.year
    else:
        make, model, year = a.make, a.model, a.year

    recalls = c.recalls(make, model, year)
    print(f"\n{len(recalls)} recalls")
    for r in recalls[:5]:
        flag = "  DO NOT DRIVE" if r.park_it else ""
        print(f"- {r.campaign_number} {r.component}{flag}")

    complaints = c.complaints(make, model, year)
    print(f"\n{len(complaints)} owner complaints, most common systems:")
    for system, n in Counter(s for x in complaints for s in x.systems).most_common(5):
        print(f"- {system}: {n}")


if __name__ == "__main__":
    main()
