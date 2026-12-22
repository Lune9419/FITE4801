"""Tests for the HSBC loader, using small files in HSBC's download layout."""

import pandas as pd
import pytest

from mpf.data.loaders import TIDY_COLUMNS
from mpf.data.loaders.hsbc import FUND_ID_MAP, load_hsbc


def write_hsbc_csv(path, fund_name, bids):
    """Row 1: each date twice; row 2: BID/OFFER; row 3: prices; trailing comma, as HSBC."""
    dates = ",".join(f'"{d}","{d}"' for d in bids)
    labels = ",".join('"BID","OFFER"' for _ in bids)
    # OFFER differs from BID here (unlike the real files) to prove BID is used.
    values = ",".join(f'"{p:.4f}","{p + 1:.4f}"' for p in bids.values())
    path.write_text(
        f'﻿"",{dates},\n"Constituent Fund",{labels},\n"{fund_name}",{values},\n',
        encoding="utf-8",
    )


def test_loads_bid_prices_into_tidy_columns(tmp_path):
    write_hsbc_csv(tmp_path / "Growth Fund.csv", "Growth Fund", {"2026-01-29": 31.6563, "2026-01-30": 31.4637})
    df = load_hsbc(tmp_path)
    assert list(df.columns) == TIDY_COLUMNS
    assert df["fund_id"].unique().tolist() == ["GRF"]
    assert df["date"].tolist() == [pd.Timestamp("2026-01-29"), pd.Timestamp("2026-01-30")]
    assert df["unit_price"].tolist() == [31.6563, 31.4637]


def test_all_funds_file_in_a_subfolder_gives_one_row_per_fund_and_day(tmp_path):
    # All-funds download: several fund rows sharing the date and BID/OFFER rows.
    (tmp_path / "2012").mkdir()
    path = tmp_path / "2012" / "All SuperTrust Plus Funds_20120301-20120331.csv"
    dates = '"2012-03-29","2012-03-29","2012-03-30","2012-03-30"'
    path.write_text(
        f'﻿"",{dates},\n'
        '"Constituent Fund","BID","OFFER","BID","OFFER",\n'
        '"Growth Fund","13.9900","14.9900","13.7900","14.7900",\n'
        '"MPF Conservative Fund","12.4500","13.4500","12.4600","13.4600",\n',
        encoding="utf-8",
    )
    df = load_hsbc(tmp_path).set_index(["fund_id", "date"])["unit_price"]
    assert df.to_dict() == {
        ("GRF", pd.Timestamp("2012-03-29")): 13.99,
        ("GRF", pd.Timestamp("2012-03-30")): 13.79,
        ("MCF", pd.Timestamp("2012-03-29")): 12.45,
        ("MCF", pd.Timestamp("2012-03-30")): 12.46,
    }


def test_blank_prices_before_launch_are_dropped(tmp_path):
    # A fund launched mid-month has blank cells (" ") for the days before its launch.
    path = tmp_path / "All SuperTrust Plus Funds_20261101-20261130.csv"
    path.write_text(
        '\ufeff"","2026-11-10","2026-11-10","2026-11-11","2026-11-11",\n'
        '"Constituent Fund","BID","OFFER","BID","OFFER",\n'
        '"Global Retirement Income Fund"," "," ","10.0000","10.0000",\n'
        '"Growth Fund","31.0000","31.0000","31.1000","31.1000",\n',
        encoding="utf-8",
    )
    df = load_hsbc(tmp_path)
    gri = df[df["fund_id"] == "GRI"]
    assert gri["date"].tolist() == [pd.Timestamp("2026-11-11")]
    assert gri["unit_price"].tolist() == [10.0]
    assert len(df[df["fund_id"] == "GRF"]) == 2


def test_unknown_fund_name_raises(tmp_path):
    write_hsbc_csv(tmp_path / "New.csv", "Some New Fund", {"2026-01-29": 10.0})
    with pytest.raises(ValueError, match="FUND_ID_MAP"):
        load_hsbc(tmp_path)


def test_fund_ids_are_unique():
    assert len(set(FUND_ID_MAP.values())) == len(FUND_ID_MAP)
