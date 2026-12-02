"""The stored pulsar subset: building it from PSRCAT and the unit it uses."""

import math

from astropy.table import Table

UNITS = {"RAJD": "rad", "DECJD": "rad", "P0": "s", "DM": "m-2", "S1400": "W m-2 Hz-1", "W50": "s"}

PARAMS = ["JNAME", *UNITS]

Row = dict[str, str | float | None]


def to_float(value: float) -> float | None:
    # returns a float if the value is not NaN, otherwise returns None
    number = float(value)
    return None if math.isnan(number) else number


def build_subset(raw_table: Table) -> tuple[list[Row], int]:
    """convert to UNITS and drop pulsars with a missig value"""

    table = raw_table.copy()

    for key, unit in UNITS.items():
        table[key] = table[key].quantity.to(unit)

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
