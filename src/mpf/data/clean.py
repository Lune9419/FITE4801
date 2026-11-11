"""Shared cleaning for all scheme loaders: checks, de-duplication, month-end alignment."""

from pathlib import Path

import pandas as pd

from mpf.data.loaders import TIDY_COLUMNS


def clean_prices(df: pd.DataFrame) -> pd.DataFrame:
    """Basic checks and sorting."""
    # Keep only the columns we agreed on
    df = df[TIDY_COLUMNS].copy()

    # Make sure date is datetime and price is number
    df["date"] = pd.to_datetime(df["date"])
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")

    # Drop bad rows
    df = df.dropna(subset=["date", "unit_price"])

    # A unit price can never be zero or negative, so this is a data error.
    bad = df["unit_price"] <= 0
    if bad.any():
        raise ValueError(f"Non-positive unit prices:\n{df[bad]}")

    # Overlapping downloads repeat the same days: keep one copy, but refuse
    # two different prices for the same fund on the same day.
    df = df.drop_duplicates(subset=["scheme", "fund_id", "date", "unit_price"])
    clash = df.duplicated(subset=["scheme", "fund_id", "date"], keep=False)
    if clash.any():
        raise ValueError(f"Different prices for the same fund and date:\n{df[clash]}")

    # Sort
    df = df.sort_values(["scheme", "fund_id", "date"]).reset_index(drop=True)
    return df


def to_month_end(df: pd.DataFrame) -> pd.DataFrame:
    """Daily tidy prices -> one price per fund per month (last trading day's price).

    Dates are relabelled to the calendar month-end (e.g. Fri 2026-01-30 -> 2026-01-31)
    so every fund shares the same monthly dates. A fund's final month is dropped
    if its last price is before that month's last weekday, because the month has
    not finished yet (assumptions A5, A6 in docs/assumptions.md).
    """
    df = df.sort_values("date").assign(month_end=df["date"] + pd.offsets.MonthEnd(0))
    monthly = df.groupby(["scheme", "fund_id", "month_end"], as_index=False).last()

    is_final = monthly["month_end"] == monthly.groupby(["scheme", "fund_id"])[
        "month_end"
    ].transform("max")
    last_weekday = monthly["date"] + pd.offsets.BMonthEnd(0)
    unfinished = is_final & (monthly["date"] < last_weekday)

    monthly = monthly[~unfinished].assign(date=lambda m: m["month_end"])
    return monthly[TIDY_COLUMNS].reset_index(drop=True)


def save_processed(df: pd.DataFrame, path: str | Path) -> None:
    """Save the clean table so other modules can use it."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path, index=False)
    print(f"Saved {len(df)} rows to {path}")
