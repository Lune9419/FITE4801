"""Load HSBC SuperTrust Plus unit-price CSVs into the tidy format."""

from pathlib import Path
import pandas as pd

# Short codes we will use as fund_id: every constituent fund in the scheme
# (names from the MPFA Fund Information Table as of 31 Aug 2026, plus funds launched since).
FUND_ID_MAP = {
    "Age 65 Plus Fund": "A65",
    "Asia Pacific Equity Fund": "APE",
    "Balanced Fund": "BAL",
    "Chinese Equity Fund": "CHE",
    "Core Accumulation Fund": "CAF",
    "European Equity Fund": "EUE",
    "Global Bond Fund": "GBF",
    "Global Equity Fund": "GEF",
    "Global Retirement Income Fund": "GRI",  # launched Nov 2026; first price 2026-11-11
    "Growth Fund": "GRF",
    "Guaranteed Fund": "GTF",
    "Hang Seng China Enterprises Index Tracking Fund": "HSCEI",
    "Hang Seng Index Tracking Fund": "HSI",
    "Hong Kong and Chinese Equity Fund": "HKCE",
    "MPF Conservative Fund": "MCF",
    "North American Equity Fund": "NAE",
    "Stable Fund": "STF",
    "ValueChoice Asia Pacific Equity Tracker Fund": "VC_APE",
    "ValueChoice Balanced Fund": "VC_BAL",
    "ValueChoice Europe Equity Tracker Fund": "VC_EUE",
    "ValueChoice North America Equity Tracker Fund": "VC_NAE",
}

SCHEME = "hsbc_supertrust_plus"


def load_one_file(path: Path) -> pd.DataFrame:
    """Read one HSBC CSV and return a tidy table for that fund."""
    # Read the whole file with no header
    raw = pd.read_csv(path, header=None)

    # Row 0 = dates, row 1 = BID/OFFER labels, rows 2+ = one row per fund
    # (a single-fund download has one fund row, an all-funds download has many).
    # Keep only the BID columns, chosen by their label.
    is_bid = raw.iloc[1] == "BID"
    dates = pd.to_datetime(raw.iloc[0][is_bid])

    pieces = []
    for _, row in raw.iloc[2:].iterrows():
        fund_name = str(row.iloc[0]).strip()  # e.g. "Core Accumulation Fund"

        # Unknown names must be added to the map: a made-up ID could collide
        # (e.g. the four "ValueChoice ..." funds share their first 10 letters).
        if fund_name not in FUND_ID_MAP:
            raise ValueError(f"{path.name}: unknown fund {fund_name!r}; add it to FUND_ID_MAP")

        pieces.append(pd.DataFrame({
            "scheme": SCHEME,
            "fund_id": FUND_ID_MAP[fund_name],
            "fund_name": fund_name,
            "date": dates.values,
            "unit_price": pd.to_numeric(row[is_bid], errors="coerce").values,
        }))

    df = pd.concat(pieces, ignore_index=True)

    # Drop rows without a price, e.g. blank cells before a fund's launch date
    df = df.dropna(subset=["unit_price"])
    return df


def load_hsbc(raw_dir: str | Path) -> pd.DataFrame:
    """
    Read every CSV in the HSBC raw folder and its subfolders (e.g. one folder
    per download year) and stack them into one big tidy table.
    """
    raw_dir = Path(raw_dir)
    files = sorted(raw_dir.rglob("*.csv"))

    if not files:
        raise FileNotFoundError(f"No CSV files found in {raw_dir}")

    pieces = [load_one_file(f) for f in files]
    result = pd.concat(pieces, ignore_index=True)

    # Sort so the table is easy to read
    result = result.sort_values(["fund_id", "date"]).reset_index(drop=True)
    return result
