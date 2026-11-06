"""Load HSBC SuperTrust Plus unit-price CSVs into the tidy format."""

from pathlib import Path
import pandas as pd

# Short codes we will use as fund_id
FUND_ID_MAP = {
    "Core Accumulation Fund": "CAF",
    "Age 65 Plus Fund": "A65",
    "MPF Conservative Fund": "MCF",
    "Global Equity Fund": "GEF",
    "Growth Fund": "GRF",
    # add more later when you download more funds
}

SCHEME = "hsbc_supertrust_plus"


def load_one_file(path: Path) -> pd.DataFrame:
    """Read one HSBC CSV and return a tidy table for that fund."""
    # Read the whole file with no header
    raw = pd.read_csv(path, header=None)

    # Row 0 = dates, Row 2 = prices. We skip the BID/OFFER row.
    dates = raw.iloc[0, 1:].tolist()          # all dates (repeated)
    prices = raw.iloc[2, 1:].tolist()         # all prices
    fund_name = str(raw.iloc[2, 0]).strip()   # e.g. "Core Accumulation Fund"

    # Keep only the BID columns (every even position: 0, 2, 4, ...)
    tidy_dates = dates[0::2]
    tidy_prices = prices[0::2]

    df = pd.DataFrame({
        "scheme": SCHEME,
        "fund_id": FUND_ID_MAP.get(fund_name, fund_name[:10]),
        "fund_name": fund_name,
        "date": pd.to_datetime(tidy_dates),
        "unit_price": pd.to_numeric(tidy_prices, errors="coerce"),
    })

    # Drop any rows where price could not be read
    df = df.dropna(subset=["unit_price"])
    return df


def load_hsbc(raw_dir: str | Path) -> pd.DataFrame:
    """
    Read every CSV in the HSBC raw folder and stack them into one big tidy table.
    """
    raw_dir = Path(raw_dir)
    files = sorted(raw_dir.glob("*.csv"))

    if not files:
        raise FileNotFoundError(f"No CSV files found in {raw_dir}")

    pieces = [load_one_file(f) for f in files]
    result = pd.concat(pieces, ignore_index=True)

    # Sort so the table is easy to read
    result = result.sort_values(["fund_id", "date"]).reset_index(drop=True)
    return result
