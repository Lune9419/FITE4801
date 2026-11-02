# Assumptions

Every assumption not already fixed in the method decisions, with where it is used.
Add a row whenever code introduces a new one.

| ID | Assumption | Where | Status |
|----|------------|-------|--------|
| A1 | λ_min = 0.25 and λ_max = 6 bound open-ended λ intervals | `config/settings.toml` | Pilot assumption, calibrate in pilot |
| A2 | Backtest starts 2017-04-01: the DIS launch date, which is also a quarter start, so it is the first decision date | `config/settings.toml` | Proposed |
| A3 | Pilot scheme is HSBC MPF SuperTrust Plus | `config/settings.toml` | Provisional, pending data check (`docs/data_sources.md`) |
| A4 | Settings are TOML, read with the standard-library `tomllib`, so no YAML dependency is needed | `src/mpf/config.py` | Proposed |

## Open decisions

- λ test grid values (low, moderate, high). Must be fixed before the first backtest run.
- Optimizer library: CVXPY or `scipy.optimize` (owner A).
- Whether DIS funds (Core Accumulation, Age 65 Plus) are in the optimizer's fund universe.
  They launched in April 2017, so the 60-month eligibility rule excludes them until about 2022.
- How to treat funds that closed or merged during the test period (survivorship bias).
- ESG/fee preferences and a drawdown cap: pending, see CLAUDE.md.
