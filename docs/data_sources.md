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
| Source URL | HSBC MPF website, unit prices page ("All funds" download) | | | |
| File format (Excel/CSV, all funds in one file?) | CSV; all funds in one file, one calendar month per file; daily BID/OFFER (equal) in columns | | | |
| Earliest month-end price | 2012-03-31 (downloaded from Mar 2012; earlier months not downloaded yet) | | | |
| Closed/merged funds included? | Only current funds, under today's names, for the whole history | | | |
| Core Accumulation, Age 65 Plus, Conservative Fund present? | Yes | | | |
| Fund renames/mergers since 2012 | Yes: 2017 DIS conversions, 2019 ValueChoice merger, 2021 renames (see notes) | | | |
| Download date | Mar 2012 - Dec 2017: Nov 2026; Jan 2018 - Nov 2026: Dec 2026 | | | |

## HSBC SuperTrust Plus notes (checked 2026-12-22)

- Downloaded: all-funds files for every month from Mar 2012 to Nov 2026 (one folder per
  year), plus five single-fund files for 2025-11-05 to 2026-11-04. Where they overlap,
  the prices agree.
- 21 funds, all in `FUND_ID_MAP` in `loaders/hsbc.py`. Global Retirement Income Fund
  launched in Nov 2026 (first price 2026-11-11), so it is not eligible before late 2031.
- Month-end prices from 2012-03-31 to 2026-11-30: no missing months and no gaps for any
  fund. No duplicate dates, no zero or negative prices. Weekdays without a price are all
  HK public holidays.
- Monthly moves above 15% all match real market events (Apr 2015 China rally, Mar 2020
  COVID crash, Nov 2020 vaccine rally, Oct-Nov 2022 Hong Kong fall and rebound, Sep 2024
  China stimulus rally).
- Prices have 2 meaningful decimals until 2026-01-28 and 4 from eMPF onboarding (2026-01-29).
- Core Accumulation Fund was the Stable Growth Fund and Age 65 Plus Fund the Flexi-Managed
  Fund until both were converted on 1 Apr 2017. Their earlier prices belong to different
  funds; check before using them.
- Six funds joined the scheme on 2019-07-01 from the merged ValueChoice scheme (Global
  Equity, HSCEI Tracking, four ValueChoice funds), with renames in Nov 2021. The all-funds
  download still shows their prices from 2012, under today's names. Members could not buy
  them in this scheme before July 2019, so the backtest must exclude them before then.
- MPF Conservative Fund prices before 1 Jul 2015 exclude fees (later prices include them).
