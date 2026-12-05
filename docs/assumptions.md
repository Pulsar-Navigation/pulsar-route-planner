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
