# Assumptions

Values and conventions the planner relies on. Design choices and their reasons are in `decisions.md`.

## Pulsar catalogue units

`data/pulsars.csv` stores all values in SI units. `fetch_catalogue.py` converts them from the PSRCAT units; `load_pulsars` does no conversion.

| Column | Meaning                        | Unit (stored)  | PSRCAT unit |
|--------|--------------------------------|----------------|-------------|
| JNAME  | pulsar name (J2000)            | -              | -           |
| RAJD   | right ascension (J2000)        | rad            | deg         |
| DECJD  | declination (J2000)            | rad            | deg         |
| P0     | spin period                    | s              | s           |
| DM     | dispersion measure             | m^-2           | pc cm^-3    |
| S1400  | mean flux density at 1400 MHz  | W m^-2 Hz^-1   | mJy         |
| W50    | pulse width at 50% of peak     | s              | ms          |

Useful factors: 1 pc cm^-3 = 3.0857e22 m^-2, 1 mJy = 1e-29 W m^-2 Hz^-1.

## Visibility

Used by `visible_pulsars` in `planner/visibility.py`.

| Assumption | Value | Status |
|---|---|---|
| Minimum elevation for a visible pulsar | 20° | **placeholder**, to be agreed with the coach |
| Catalogue positions (RAJD, DECJD) | J2000, treated as ICRS | the two differ by milliarcseconds |
| Observer height | 0 m (sea level) | |
| Earth-orientation data (IERS) | the copy bundled with astropy, no downloads | |

A pulsar is visible only if its altitude is strictly above the minimum elevation; a pulsar exactly at the minimum is not.

### Neglected effects

At kilometre-level navigation accuracy, none of these changes which pulsars are visible:

- **Atmospheric refraction.** Altitudes are geometric, as if there were no atmosphere. Refraction raises a source by about 0.05° at 20° elevation, and by about 0.5° only at the horizon.
- **Proper motion.** Catalogue positions are used as they were at epoch J2000. Pulsar proper motions are at most tens of milliarcseconds per year, far below 0.01° over decades.
- **Observer height above sea level.** A ship's antenna is at most a few tens of metres above the sea; the effect on altitude and azimuth is negligible.
- **Outdated IERS data.** With downloads off, dates after the bundled table use predicted or long-term mean Earth-orientation values. Astropy then warns that precision may be affected at the arcsecond level, far below 0.01°.
