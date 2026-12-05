"""What it produces: two files, data/pulsars.csv with the pulsar data and
a data/pulsars.meta.json with metadata about the query.

What it does: fetches the pulsar catalogue using psrqpy. Values are converted to SI units and
pulsars with missing values are excluded.

How to run: from the repository root, inside nix develop
    python scripts/fetch_catalogue.py
needs network access to fetch the catalogue from the ATNF website first time atleast
as it checks for updates and then uses cached data.
"""

import csv
import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import psrqpy
from psrqpy import QueryATNF

from planner.pulsars import PARAMS, UNITS, build_subset

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def main():
    with np.errstate(divide="ignore", invalid="ignore"):
        query = QueryATNF(params=PARAMS)

    table = query.table

    complete, excluded = build_subset(table)

    DATA_DIR.mkdir(exist_ok=True)

    with open(DATA_DIR / "pulsars.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=PARAMS)
        writer.writeheader()
        writer.writerows(complete)

    metadata = {
        "query_date": datetime.now(UTC).isoformat(timespec="seconds"),
        "catalogue_version": str(query.get_version),
        "psrqpy_version": psrqpy.__version__,
        "units": UNITS,
        "pulsars_kept": len(complete),
        "pulsars_excluded": excluded,
        "exclusion_rule": "any missing value in the stored columns",
    }

    with open(DATA_DIR / "pulsars.meta.json", "w") as file:
        json.dump(metadata, file, indent=2)
        file.write("\n")

    print(f"kept {len(complete)} pulsars from the catalogue, excluded {excluded}")


if __name__ == "__main__":
    main()
