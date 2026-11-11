"""Annualized expected returns μ and Ledoit-Wolf covariance Σ."""

import pandas as pd
from sklearn.covariance import LedoitWolf

MONTHS_PER_YEAR = 12


def estimate(returns: pd.DataFrame) -> tuple[pd.Series, pd.DataFrame]:
    """μ and Σ from monthly returns (rows = months, columns = funds), annualized.

    μ = 12 × mean monthly return; Σ = Ledoit-Wolf shrinkage covariance × 12
    (sklearn.covariance.LedoitWolf), as agreed in CLAUDE.md. Pass one estimation
    window, e.g. from analysis.returns.estimation_window, so every fund covers
    the same months.
    """
    if returns.isna().any().any():
        raise ValueError("Returns contain gaps; pass only eligible funds (see estimation_window).")
    if len(returns) < 2:
        raise ValueError("Need at least two months of returns.")

    mu = returns.mean() * MONTHS_PER_YEAR
    cov = LedoitWolf().fit(returns.to_numpy()).covariance_ * MONTHS_PER_YEAR
    sigma = pd.DataFrame(cov, index=returns.columns, columns=returns.columns)
    return mu, sigma
