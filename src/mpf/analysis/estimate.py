"""Annualized expected returns μ and Ledoit-Wolf covariance Σ."""

import pandas as pd


def estimate(returns: pd.DataFrame) -> tuple[pd.Series, pd.DataFrame]:
    """μ and Σ from monthly returns (rows = months, columns = funds)."""
    raise NotImplementedError
