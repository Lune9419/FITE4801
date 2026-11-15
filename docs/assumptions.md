# Assumptions

Every assumption not already fixed in the method decisions, with where it is used.
Add a row whenever code introduces a new one.

| ID | Assumption | Where | Status |
|----|------------|-------|--------|
| A1 | λ_min = 0.25 and λ_max = 6 bound open-ended λ intervals | `config/settings.toml` | Pilot assumption, calibrate in pilot |
| A2 | Backtest starts 2017-04-01: the DIS launch date, which is also a quarter start, so it is the first decision date | `config/settings.toml` | Proposed |
| A3 | Pilot scheme is HSBC MPF SuperTrust Plus | `config/settings.toml` | Provisional, pending data check (`docs/data_sources.md`) |
| A4 | Settings are TOML, read with the standard-library `tomllib`, so no YAML dependency is needed | `src/mpf/config.py` | Proposed |
| A5 | Month-end price = the fund's last available price in the calendar month, labelled with the calendar month-end date (e.g. price of Fri 30 Jan 2026 is stored as 2026-01-31) | `data/clean.py` `to_month_end` | Proposed |
| A6 | A fund's final month is dropped if its last price is before that month's last weekday (month not finished). If that weekday is a HK holiday, a complete month is dropped too; the next download recovers it | `data/clean.py` `to_month_end` | Proposed |
| A7 | HSBC: the BID price is used. In every file checked so far BID equals OFFER | `data/loaders/hsbc.py` | Checked on 5 funds |
| A8 | HSBC prices before 2026-01-29 are published to 2 decimals, after that to 4. Not corrected (the lost precision cannot be recovered); affects low-volatility funds such as the Conservative Fund most | data | Noted |
| A9 | A decision on date D uses only monthly returns whose month-end is before D, so the month containing D is never used. A fund is eligible only if it has a return in every month of the window | `analysis/returns.py` `estimation_window` | Proposed |

## Open decisions

- λ test grid values (low, moderate, high). Must be fixed before the first backtest run.
- Optimizer library: CVXPY or `scipy.optimize` (owner A).
- Whether DIS funds (Core Accumulation, Age 65 Plus) are in the optimizer's fund universe.
  They launched in April 2017, so the 60-month eligibility rule excludes them until about 2022.
- How to treat funds that closed or merged during the test period (survivorship bias).
- ESG/fee preferences and a drawdown cap: pending, see CLAUDE.md.
