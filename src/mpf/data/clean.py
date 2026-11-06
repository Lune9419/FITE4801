"""Cleaning shared by all loaders: month-end alignment, fund-name mapping, checks."""
"""Shared cleaning for all scheme loaders."""

from pathlib import Path
import pandas as pd

TIDY_COLUMNS = ["scheme", "fund_id", "fund_name", "date", "unit_price"]


def clean_prices(df: pd.DataFrame) -> pd.DataFrame:
    """Basic checks and sorting."""
    # Keep only the columns we agreed on
    df = df[TIDY_COLUMNS].copy()

    # Make sure date is datetime and price is number
    df["date"] = pd.to_datetime(df["date"])
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")

    # Drop bad rows
    df = df.dropna(subset=["date", "unit_price"])

    # Sort
    df = df.sort_values(["scheme", "fund_id", "date"]).reset_index(drop=True)
    return df


def save_processed(df: pd.DataFrame, path: str | Path) -> None:
    """Save the clean table so other modules can use it."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path, index=False)
    print(f"Saved {len(df)} rows to {path}")