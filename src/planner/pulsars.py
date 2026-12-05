"""The stored pulsar subset: building it from PSRCAT and the unit it uses."""

import csv
import math
from pathlib import Path

import numpy as np
from astropy.table import Table

DEFAULT_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "pulsars.csv"

UNITS = {"RAJD": "rad", "DECJD": "rad", "P0": "s", "DM": "m-2", "S1400": "W m-2 Hz-1", "W50": "s"}

PARAMS = ["JNAME", *UNITS]

Row = dict[str, str | float | None]


def to_float(value: float | str) -> float | None:
    # returns a float if the value is not NaN, otherwise returns None
    number = float(value)
    return None if math.isnan(number) else number


def load_pulsars(path: Path = DEFAULT_PATH) -> list[Row]:
    """Read the pulsars CSV. Values are already in SI units no conversion is done"""
    with open(path, newline="") as file:
        reader = csv.DictReader(file)
        missing = set(PARAMS) - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"missing columns in {path}: missing columns {sorted(missing)}")
        rows: list[Row] = []
        for record in reader:
            row: Row = {"JNAME": str(record["JNAME"])}
            for key in UNITS:
                value = to_float(record[key])
                if value is None:
                    raise ValueError(f"{path}: {row['JNAME']} has no value for {key}")
                row[key] = value
            rows.append(row)
    return rows


def build_subset(raw_table: Table) -> tuple[list[Row], int]:
    """convert to UNITS and drop pulsars with a missig value"""

    table = raw_table.copy()

    for key, unit in UNITS.items():
        column = table[key]
        if hasattr(column, "filled"):
            column = column.filled(np.nan)
        table[key] = column.quantity.to(unit)

    rows: list[Row] = []
    for record in table:
        row: Row = {"JNAME": str(record["JNAME"])}
        for key in UNITS:
            row[key] = to_float(record[key])
        rows.append(row)

    complete: list[Row] = []
    for row in rows:
        if all(row[key] is not None for key in UNITS):
            complete.append(row)
    excluded = len(rows) - len(complete)

    return complete, excluded
