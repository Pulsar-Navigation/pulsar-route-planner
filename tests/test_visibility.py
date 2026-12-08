import math
from datetime import UTC, datetime, timedelta

import pytest

from planner.pulsars import load_pulsars
from planner.visibility import visible_pulsars

ROTTERDAM = (51.95, 4.14)
TIME = datetime(2026, 12, 1, 12, 0, tzinfo=UTC)
TOLERANCE_DEG = 0.01

# Reference: PyEphem 4.2.1, Rotterdam at sea level, 2026-12-01 12:00 UTC,
# J2000 positions from data/pulsars.csv, no refraction.
# name: (RAJD rad, DECJD rad, alt deg, az deg)
REFERENCE = {
    "J0332+5434": (0.9293448915873813, 0.9525780600914605, 18.0066, 12.4281),  # below 20
    "J0835-4510": (2.2486103217937075, -0.7884761247402061, -54.1846, 258.5154),  # below horizon
    "J1645-0317": (4.385288142255404, -0.05758529152942787, 34.6468, 183.5124),
    "J1932+1059": (5.114836962230689, 0.1918571603174649, 38.4560, 128.1347),
    "J2022+5154": (5.335607731750373, 0.9060694182414888, 59.0198, 69.1491),
}


def reference_rows():
    rows = []
    for n, (ra, dec, _, _) in REFERENCE.items():
        rows.append({"JNAME": n, "RAJD": ra, "DECJD": dec})
    return rows


def test_naive_datetime_raises():
    with pytest.raises(ValueError):
        visible_pulsars(reference_rows(), *ROTTERDAM, datetime(2026, 12, 1, 12), 20)


def test_matches_reference():
    result = visible_pulsars(reference_rows(), *ROTTERDAM, TIME, -90)
    assert [p["name"] for p in result] == list(REFERENCE)
    for pulsar in result:
        _, _, alt, az = REFERENCE[pulsar["name"]]
        assert pulsar["alt_deg"] == pytest.approx(alt, abs=TOLERANCE_DEG)
        assert pulsar["az_deg"] == pytest.approx(az, abs=TOLERANCE_DEG)


def test_drops_pulsars_below_min_elevation():
    result = visible_pulsars(reference_rows(), *ROTTERDAM, TIME, 20)
    assert [p["name"] for p in result] == ["J1645-0317", "J1932+1059", "J2022+5154"]


def test_north_pole_altitude_equals_latitude():
    lat, lon = ROTTERDAM
    pole = [{"JNAME": "NCP", "RAJD": 0.0, "DECJD": math.pi / 2}]
    result = visible_pulsars(pole, lat, lon, TIME, -90)
    # 0.25 deg tolerance: precession has moved the J2000 pole about 0.15 deg by 2026
    assert result[0]["alt_deg"] == pytest.approx(lat, abs=0.25)


def test_north_pole_always_visible():
    pole = [{"JNAME": "NCP", "RAJD": 0.0, "DECJD": math.pi / 2}]
    for hour in range(24):
        time = TIME + timedelta(hours=hour)
        assert len(visible_pulsars(pole, *ROTTERDAM, time, 20)) == 1


def test_south_pole_never_visible_from_rotterdam():
    south = [{"JNAME": "SCP", "RAJD": 0.0, "DECJD": math.radians(-89)}]
    for hour in range(24):
        time = TIME + timedelta(hours=hour)
        assert visible_pulsars(south, *ROTTERDAM, time, 20) == []


def test_exactly_at_min_elevation_is_not_returned():
    ra, dec, _, _ = REFERENCE["J1932+1059"]
    pulsar = [{"JNAME": "J1932+1059", "RAJD": ra, "DECJD": dec}]
    alt = visible_pulsars(pulsar, *ROTTERDAM, TIME, -90)[0]["alt_deg"]

    assert visible_pulsars(pulsar, *ROTTERDAM, TIME, alt) == []
    assert len(visible_pulsars(pulsar, *ROTTERDAM, TIME, alt - 1e-6)) == 1


def test_alt_az_in_range():
    # runs on the whole catalogue
    result = visible_pulsars(load_pulsars(), *ROTTERDAM, TIME, -90)
    for p in result:
        assert -90 <= p["alt_deg"] <= 90
        assert 0 <= p["az_deg"] < 360


@pytest.mark.parametrize(
    "lat, lon",
    [(91, 0), (-91, 0), (0, 181), (0, -181), (math.nan, 0)],
)
def test_bad_location_raises(lat, lon):
    with pytest.raises(ValueError):
        visible_pulsars(reference_rows(), lat, lon, TIME, 20)
