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
| Source URL | HSBC MPF website, one CSV per fund (URL to add) | | | |
| File format (Excel/CSV, all funds in one file?) | CSV, one file per fund; daily BID/OFFER prices in columns | | | |
| Earliest month-end price | 2025-11-30 so far (only a 1-year download); need 2012 or earlier | | | |
| Closed/merged funds included? | Unknown | | | |
| Core Accumulation, Age 65 Plus, Conservative Fund present? | Yes | | | |
| Fund renames/mergers since 2012 | | | | |
| Download date | | | | |

## HSBC SuperTrust Plus notes (checked 2026-11-10)

- Downloaded so far: 5 of the scheme's 20 funds (A65, CAF, GEF, GRF, MCF), daily prices
  2025-11-05 to 2026-11-04. All 20 fund names are in `FUND_ID_MAP` in `loaders/hsbc.py`.
- No duplicate dates, no zero or negative prices. Weekdays without a price are all HK public holidays.
- The MPFA table gives launch dates of 2000 for CAF and 2009 for A65, before the DIS started
  (1 April 2017). Check what these funds were before 2017 before using their earlier prices.
- Six funds launched on 2019-07-01 (Global Equity, HSCEI Tracking, four ValueChoice funds),
  so they reach 60 months of history only in mid-2024.
