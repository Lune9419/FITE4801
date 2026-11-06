"""High-level data pipeline helpers."""

from pathlib import Path
import pandas as pd

from mpf.data.loaders.hsbc import load_hsbc
from mpf.data.clean import clean_prices, save_processed


def ensure_hsbc_prices(
    raw_dir: str | Path = "data/raw/hsbc_supertrust_plus",
    processed_path: str | Path = "data/processed/hsbc_prices.parquet",
    force: bool = False,
) -> pd.DataFrame:
    """
    Return clean HSBC prices.
    - If the processed file already exists → just load it.
    - If it does not exist (or force=True) → run loader + clean + save.
    """
    processed_path = Path(processed_path)

    if processed_path.exists() and not force:
        print(f"Loading existing file: {processed_path}")
        return pd.read_parquet(processed_path)

    print("Processed file not found. Running loader + cleaning...")
    raw_prices = load_hsbc(raw_dir)
    clean = clean_prices(raw_prices)
    save_processed(clean, processed_path)
    return clean