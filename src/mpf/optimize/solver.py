"""Mean-variance utility maximization: max wᵀμ - (λ/2) wᵀΣw, long-only, capped."""

import pandas as pd


def solve(
    mu: pd.Series, sigma: pd.DataFrame, lam: float, max_weight: float = 0.40
) -> pd.Series:
    """Recommended weights indexed by fund, summing to 1."""
    raise NotImplementedError
