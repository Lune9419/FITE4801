# Personalized MPF Portfolio Recommendation Platform

Final-year project (HKU, 2026/27, group of four). A web platform that recommends a
personalized MPF fund allocation from a member's risk profile and backtests it against
the scheme's Default Investment Strategy (DIS). It is a decision-support and educational
tool, not regulated investment advice. Never describe it as an "advisor" in the UI.

This file is the team's short project spec and is also read automatically by Claude
Code. Change it through a PR like any code, so the whole team sees the change.

## How the system works

Three functions plus an evaluation module, in this order:

1. **Risk profiling (Function 1)**: questionnaire -> risk aversion coefficient λ.
2. **Fund analysis (Function 2)**: monthly unit prices -> expected returns μ, covariance Σ.
3. **Optimization (Function 3)**: λ, μ, Σ -> recommended weights w.
4. **Evaluation**: walk-forward backtest of w against the same scheme's DIS.

## Method decisions (do not change without asking the team)

### Risk profiling
- Utility: U = μ − (λ/2)σ². Certainty equivalent from a scenario: λ = 2(μ − CE)/σ².
- Scenario games: ladders of choices between a sure gain and a gamble on HK$100,000
  over one year. Each answer path gives a λ interval; use the interval midpoint.
  Open-ended intervals use assumed limits λ_min = 0.25 and λ_max = 6 (calibrate in pilot).
- λ_scenario = median of the game estimates.
- Capacity block (age, years to retirement, income stability, savings, dependants)
  sets λ_floor. λ_final = max(λ_scenario, λ_floor). Thresholds are pilot assumptions.
- Attitude block (8 Likert items, 3 reverse-coded) is for validation only
  (Cronbach's α ≥ 0.70); it does NOT enter λ.
- ESG/fee preferences and a drawdown cap are PENDING a group decision. Keep them out of
  the core pipeline; if added, implement as an optional filter, not a weighted objective.
  Note: returns from unit prices are already net of fees, so a fee objective double counts.

### Fund analysis
- Input: month-end unit prices per fund. Monthly return r_t = P_t / P_{t-1} − 1.
- Estimation window: previous 60 months. A fund is eligible only with 60 full months.
- μ = 12 × mean monthly return. Σ = Ledoit–Wolf shrinkage covariance × 12
  (sklearn.covariance.LedoitWolf). All returns as decimals, annualized.

### Optimization
- maximize wᵀμ − (λ/2) wᵀΣw
- subject to sum(w) = 1, 0 ≤ w_i ≤ 0.40 (long-only, 40% cap per fund).
- Weights only within ONE scheme (a member cannot mix funds across schemes).
- Efficient frontier for display: solve across a grid of λ values.
- Round final weights to whole percentages for display.

### Evaluation
- Walk-forward: at the start of each quarter, re-estimate μ, Σ from the previous 60
  months only, re-optimize, hold for the quarter. NEVER use data after the decision date.
- Test period: from 2017 (DIS introduction) to the latest available quarter.
- Benchmark: same scheme's DIS. Main case: member under 50 -> DIS = 100% Core
  Accumulation Fund. Same start date, same amount, quarterly rebalancing for both.
- Test grid: 4 schemes × 3 λ values (low, moderate, high), fixed before running.
- Metrics: annualized return, annualized volatility, Sharpe ratio (primary),
  maximum drawdown. Risk-free proxy: the same scheme's MPF Conservative Fund.
- Sensitivity check: rerun with 36- and 120-month windows.

## Data

- Source: trustee unit-price downloads (Excel/CSV), not a real-time API. Batch updates
  monthly are sufficient.
- Fund metadata (fund type, risk class, FER) from the MPFA MPF Fund Platform.
- Keep raw downloads unchanged in `data/raw/<scheme>/` with the download date in the
  filename. Never edit raw files; write cleaned output to `data/processed/`.
- Each scheme gets its own loader that outputs the same tidy columns:
  `scheme, fund_id, fund_name, date, unit_price`.
- Handle renamed/merged funds with a mapping table so price histories join correctly.
- Schemes in scope (largest by net asset value): Manulife Global Select (MPF) Scheme,
  HSBC MPF SuperTrust Plus, Sun Life Rainbow MPF Scheme, AIA MPF Prime Value Choice.
  Build ONE pilot scheme end to end before adding the others.
- Pilot scheme: HSBC MPF SuperTrust Plus, provisional until its data passes the
  checklist in `docs/data_sources.md`.

## Tech stack

- Python 3.11+, pandas, NumPy, SciPy, scikit-learn, CVXPY or scipy.optimize
- Streamlit frontend, SQLite database, pytest for tests

## Getting started

```bash
python3 -m venv .venv && source .venv/bin/activate   # Python 3.11+
pip install -r requirements.txt   # also installs src/mpf, so `import mpf` works
pytest                            # all tests must pass before opening a PR
streamlit run app/Home.py
```

## Layout

```
config/settings.toml Shared settings (windows, cap, λ limits, backtest start, schemes)
app/Home.py          The Streamlit app: one page with steps (scheme -> results)
src/mpf/
  config.py          load_settings()
  data/              loaders/<scheme>.py, clean.py, db.py (SQLite I/O)
  profiling/         questionnaire.py, scoring.py (λ calculation)
  analysis/          returns.py, estimate.py (μ, Σ with shrinkage)
  optimize/          solver.py, frontier.py
  backtest/          engine.py (walk-forward), metrics.py, compare_to_default.py (DIS)
tests/               pytest, one file per module
data/raw/<scheme>/   original downloads (git-ignored if large); data/raw/mpfa/ for metadata
data/reference/      hand-maintained tables, e.g. fund name mapping
data/processed/      cleaned tidy data
docs/                assumptions.md, data_sources.md, methodology.md, evaluation_design.md
notebooks/           exploration only, not imported by src/
scripts/             update_data.py, run_full_pipeline.py
```

## Module interfaces (agreed contracts)

- `profiling.compute_lambda(answers: dict) -> float`
- `analysis.estimate(returns: pd.DataFrame) -> tuple[pd.Series, pd.DataFrame]` (μ, Σ)
- `optimize.solve(mu, sigma, lam, max_weight=0.40) -> pd.Series` (weights sum to 1)
- `backtest.run(prices: pd.DataFrame, lam: float, window=60) -> dict` (series + metrics)

Import them as `from mpf.profiling import compute_lambda` (and likewise for the others).
Each one currently exists as a stub that raises `NotImplementedError`; its owner
replaces the stub with the real implementation and its tests. Do not change a
signature without agreeing it with the team, because other modules depend on it.

Until real data is ready, each module must work with synthetic test inputs.

## Working conventions

- Write a test for every calculation (λ intervals, shrinkage, constraints, metrics,
  no look-ahead in the backtest).
- Keep functions small and pure; no hidden global state.
- Explain any new assumption in a comment and list it in `docs/assumptions.md`.
  Undecided questions are tracked under "Open decisions" in the same file.
- Shared numbers (windows, weight cap, λ limits, dates, schemes) live in
  `config/settings.toml`. Read them with `mpf.config.load_settings()`; do not hard-code.
- Team ownership: A = profiling + optimizer, B = data + fund analysis,
  C = evaluation, D = frontend + database.

## Git workflow

- Never commit directly to `main`. Create a branch from the latest `main`, commit there,
  push it, and open a pull request. `main` changes only when a PR is merged.
- Branch names: `feature/<topic>` for new work (e.g. `feature/hsbc-loader`),
  `fix/<topic>` for bug fixes, `docs/<topic>` for documentation only.
- One topic per PR. Run `pytest` before opening it, and explain in the PR description
  what changed and why.
- At least one teammate reviews a PR before it is merged.
