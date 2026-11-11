"""Tests for data.clean: price checks, de-duplication, month-end alignment."""

import pandas as pd
import pytest

from mpf.data.clean import clean_prices, to_month_end


def tidy(rows):
    """rows: (fund_id, date, price) -> tidy daily price table for one synthetic scheme."""
    return pd.DataFrame(
        [
            {"scheme": "s", "fund_id": f, "fund_name": f, "date": pd.Timestamp(d), "unit_price": p}
            for f, d, p in rows
        ]
    )


def test_month_end_takes_last_trading_day_and_labels_calendar_month_end():
    daily = tidy([
        ("F", "2026-01-29", 10.0),
        ("F", "2026-01-30", 11.0),  # Friday; Saturday 31 Jan is the calendar month-end
        ("F", "2026-02-02", 12.0),
        ("F", "2026-02-27", 13.0),  # last weekday of February
    ])
    out = to_month_end(daily)
    assert out["date"].tolist() == [pd.Timestamp("2026-01-31"), pd.Timestamp("2026-02-28")]
    assert out["unit_price"].tolist() == [11.0, 13.0]


def test_unfinished_final_month_is_dropped():
    daily = tidy([("F", "2026-10-30", 10.0), ("F", "2026-11-04", 10.5)])
    assert to_month_end(daily)["date"].tolist() == [pd.Timestamp("2026-10-31")]


def test_partial_first_month_is_kept():
    # Data starting mid-month still includes that month's last trading day.
    daily = tidy([("F", "2025-11-05", 10.0), ("F", "2025-11-28", 10.2), ("F", "2025-12-31", 10.4)])
    assert to_month_end(daily)["unit_price"].tolist() == [10.2, 10.4]


def test_month_end_is_per_fund():
    daily = tidy([
        ("A", "2026-01-30", 1.0), ("A", "2026-02-27", 2.0),
        ("B", "2026-01-30", 3.0), ("B", "2026-02-10", 4.0),  # B's February is unfinished
    ])
    out = to_month_end(daily).set_index(["fund_id", "date"])["unit_price"]
    assert out.to_dict() == {
        ("A", pd.Timestamp("2026-01-31")): 1.0,
        ("A", pd.Timestamp("2026-02-28")): 2.0,
        ("B", pd.Timestamp("2026-01-31")): 3.0,
    }


def test_overlapping_downloads_keep_one_copy():
    rows = [("F", "2026-01-30", 10.0), ("F", "2026-02-02", 10.1)]
    assert len(clean_prices(tidy(rows + rows[1:]))) == 2


def test_conflicting_prices_for_same_day_raise():
    with pytest.raises(ValueError, match="Different prices"):
        clean_prices(tidy([("F", "2026-01-30", 10.0), ("F", "2026-01-30", 10.5)]))


def test_non_positive_price_raises():
    with pytest.raises(ValueError, match="Non-positive"):
        clean_prices(tidy([("F", "2026-01-30", 0.0)]))
