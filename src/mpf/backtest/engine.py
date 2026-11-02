"""Walk-forward engine: re-estimate and re-optimize each quarter, no look-ahead."""

import pandas as pd


def run(prices: pd.DataFrame, lam: float, window: int = 60) -> dict:
    """Portfolio and benchmark value series plus metrics."""
    raise NotImplementedError
