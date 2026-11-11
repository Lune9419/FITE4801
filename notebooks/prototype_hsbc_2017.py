"""PROTOTYPE: one decision on 1 Apr 2017, held Apr-Aug 2017, HSBC SuperTrust Plus.

A pipeline smoke test on real data, not a result. The optimizer and the holding
loop below are simple stand-ins for A's optimize.solve and C's backtest engine;
replace them with the real modules when those exist.

Run: .venv/bin/python notebooks/prototype_hsbc_2017.py
"""

import numpy as np
import pandas as pd
from scipy.optimize import minimize

from mpf.analysis import estimate
from mpf.analysis.returns import estimation_window, monthly_returns, to_wide
from mpf.data.clean import clean_prices, to_month_end
from mpf.data.loaders.hsbc import load_hsbc

DECISION = pd.Timestamp("2017-04-01")
HOLD_END = pd.Timestamp("2017-08-31")
LAMBDAS = [1.0, 3.0, 6.0]  # illustrative only: the team has not fixed the λ grid
MAX_WEIGHT = 0.40

# Funds that joined SuperTrust Plus on 1 Jul 2019 (MPFA launch date). Their
# earlier prices come from another scheme, so a member could not hold them in 2017.
# Temporary: to be replaced by the fund reference table.
NOT_YET_AVAILABLE = ["GEF", "HSCEI", "VC_APE", "VC_BAL", "VC_EUE", "VC_NAE"]


def stand_in_solve(mu, sigma, lam, max_weight=MAX_WEIGHT):
    """Stand-in for A's optimize.solve: max wᵀμ − (λ/2)wᵀΣw, 0 ≤ w ≤ cap, Σw = 1."""
    n = len(mu)
    m, s = mu.to_numpy(), sigma.to_numpy()
    res = minimize(
        lambda w: -(w @ m - lam / 2 * w @ s @ w),
        x0=np.full(n, 1 / n),
        bounds=[(0, max_weight)] * n,
        constraints=[{"type": "eq", "fun": lambda w: w.sum() - 1}],
        method="SLSQP",
    )
    assert res.success, res.message
    return pd.Series(np.clip(res.x, 0, None), index=mu.index).pipe(lambda w: w / w.sum())


def hold(weights, prices, start, end):
    """Stand-in for C's engine: buy at the month-end before `start`, let weights drift."""
    p = prices.loc[start - pd.offsets.MonthEnd(1):end, weights.index]
    value = (p / p.iloc[0]) @ weights
    return value


prices = to_wide(to_month_end(clean_prices(load_hsbc("data/raw/hsbc_supertrust_plus"))))
returns = monthly_returns(prices)

window = estimation_window(returns, DECISION).drop(columns=NOT_YET_AVAILABLE, errors="ignore")
print(f"Window: {window.index[0]:%b %Y} - {window.index[-1]:%b %Y} ({len(window)} months), "
      f"{window.shape[1]} eligible funds")

mu, sigma = estimate(window)
sample_vol = window.std(ddof=0) * np.sqrt(12)
lw_vol = pd.Series(np.sqrt(np.diag(sigma)), index=sigma.index)
print("\nFund estimates (% a year):")
print(pd.DataFrame({"mu": mu * 100, "sample vol": sample_vol * 100, "Ledoit-Wolf vol": lw_vol * 100})
      .round(2).sort_values("sample vol").to_string())

weights = pd.DataFrame({f"lam={lam:g}": stand_in_solve(mu, sigma, lam) for lam in LAMBDAS})
print("\nWeights (%, funds with any weight):")
print((weights[(weights > 0.005).any(axis=1)] * 100).round().astype(int).to_string())

print(f"\nHolding {DECISION:%d %b %Y} - {HOLD_END:%d %b %Y}: value of HK$1 invested")
paths = {col: hold(weights[col], prices, DECISION, HOLD_END) for col in weights}
paths["DIS (100% CAF)"] = hold(pd.Series({"CAF": 1.0}), prices, DECISION, HOLD_END)
print(pd.DataFrame(paths).round(4).rename(index=lambda d: d.strftime("%Y-%m")).to_string())
