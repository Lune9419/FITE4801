# Data sources

Rules: raw downloads go in `data/raw/<scheme>/` unchanged, with the download date in the
filename (e.g. `prices_2026-11-03.xlsx`). Never edit raw files; cleaned output goes to
`data/processed/`. Fund metadata (fund type, risk class, FER) comes from the MPFA MPF
Fund Platform and goes in `data/raw/mpfa/`.

## Pilot check

Pick the pilot scheme by data availability. History must start by early 2012 (60 months
before the DIS launch on 1 April 2017); by about 2007 for the 120-month sensitivity check.

| Check | HSBC SuperTrust Plus | Manulife Global Select | Sun Life Rainbow | AIA Prime Value Choice |
|-------|---|---|---|---|
| Source URL | | | | |
| File format (Excel/CSV, all funds in one file?) | | | | |
| Earliest month-end price | | | | |
| Closed/merged funds included? | | | | |
| Core Accumulation, Age 65 Plus, Conservative Fund present? | | | | |
| Fund renames/mergers since 2012 | | | | |
| Download date | | | | |
