"""Determine altitude and azimuth of cached pulsars for one place and time."""

from datetime import datetime

import astropy.units as u
from astropy.coordinates import AltAz, EarthLocation, SkyCoord
from astropy.time import Time
from astropy.utils import iers

from planner.pulsars import Row


def visible_pulsars(
    pulsars: list[Row], lat_deg: float, lon_deg: float, time_utc: datetime, min_elevation_deg: float
) -> list[dict[str, str | float]]:
    """Return name, alt_deg and az_deg of each pulsar above min_elevation_deg, in input order"""
    if time_utc.tzinfo is None:
        raise ValueError("time_utc must be timezone-aware(UTC), got a naive datetime")
    if not -90 <= lat_deg <= 90:
        raise ValueError(f"Latitude must be between -90 and 90 degrees, got {lat_deg}")
    if not -180 <= lon_deg <= 180:
        raise ValueError(f"Longitude must be between -180 and 180 degrees, got {lon_deg}")

    coords = SkyCoord(
        ra=[row["RAJD"] for row in pulsars] * u.rad,
        dec=[row["DECJD"] for row in pulsars] * u.rad,
        frame="icrs",
    )
    location = EarthLocation.from_geodetic(lon_deg * u.deg, lat_deg * u.deg, 0 * u.m)
    frame = AltAz(obstime=Time(time_utc), location=location)

    with iers.conf.set_temp("auto_download", False):
        altaz = coords.transform_to(frame)

    result: list[dict[str, str | float]] = []
    for row, alt, az in zip(pulsars, altaz.alt.deg, altaz.az.deg, strict=True):
        if alt > min_elevation_deg:
            result.append({"name": str(row["JNAME"]), "alt_deg": float(alt), "az_deg": float(az)})
    return result
