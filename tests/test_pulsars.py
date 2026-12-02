import math

import pytest
from astropy import units as units
from astropy.table import Table

from planner.pulsars import UNITS, build_subset


def make_table(missing=None):
    """Two pulsars. If `missing` names a column, the second pulsar's value there is nan."""
    table = Table()
    table["JNAME"] = ["J0000+0001", "J0000+0002"]
    table["RAJD"] = [180.0, 90.0] * units.deg
    table["DECJD"] = [0.0, 45.0] * units.deg
    table["P0"] = [1.0, 2.0] * units.s
    table["DM"] = [10.0, 20.0] * units.Unit("pc cm-3")
    table["S1400"] = [5.0, 3.0] * units.mJy
    table["W50"] = [20.0, 10.0] * units.ms
    if missing:
        table[missing][1] = math.nan
    return table


@pytest.mark.parametrize("missing", list(UNITS))
def test_build_subset_drops_missing(missing):
    rows, excluded = build_subset(make_table(missing=missing))
    assert excluded == 1
    assert len(rows) == 1
    assert rows[0]["JNAME"] == "J0000+0001"


def test_build_subset_keeps_complete():
    rows, excluded = build_subset(make_table())
    assert excluded == 0
    assert len(rows) == 2


def test_no_nan_in_rows():
    rows, excluded = build_subset(make_table())
    for row in rows:
        for key in UNITS:
            assert not math.isnan(row[key]), f"{key} is nan"


def test_converted_to_si():
    rows, excluded = build_subset(make_table())
    row = rows[0]
    assert math.isclose(row["RAJD"], math.pi)  # 180 deg
    assert math.isclose(row["DECJD"], 0.0)  # 0 deg
    assert math.isclose(row["P0"], 1.0)  # 1 s
    assert math.isclose(row["DM"], 10 * 3.0857e22, rel_tol=1e-4)  # 10 pc cm-3
    assert math.isclose(row["S1400"], 5e-29)  # 5 mJy
    assert math.isclose(row["W50"], 0.02)  # 20 ms


def test_input_table_unchanged():
    table = make_table()
    build_subset(table)
    assert table["RAJD"].unit == units.deg
    assert table["RAJD"][0] == 180.0
