"""Rebuild data/processed/ from the latest raw downloads in data/raw/."""

##raise SystemExit("Not implemented yet.")

from mpf.data.pipeline import ensure_hsbc_prices

def main():
    # This will only re-download/process if the parquet is missing
    prices = ensure_hsbc_prices()
    print(f"Ready. Shape: {prices.shape}")
    # later you can add more schemes here

if __name__ == "__main__":
    main()
