"""Tests for analysis.returns: wide month-end prices and monthly returns."""

import numpy as np
import pandas as pd
import pytest

from mpf.analysis.returns import estimation_window, monthly_returns, to_wide
from mpf.data.clean import to_month_end


def tidy(rows, scheme="s"):
    """rows: (fund_id, date, price) -> tidy price table."""
    return pd.DataFrame(
        [
            {"scheme": scheme, "fund_id": f, "fund_name": f, "date": pd.Timestamp(d), "unit_price": p}
            for f, d, p in rows
        ]
    )


def test_returns_match_formula():
    prices = to_wide(tidy([("F", "2026-01-31", 100.0), ("F", "2026-02-28", 110.0), ("F", "2026-03-31", 99.0)]))
    r = monthly_returns(prices)
    assert r.index.tolist() == [pd.Timestamp("2026-02-28"), pd.Timestamp("2026-03-31")]
    assert r["F"].tolist() == pytest.approx([0.10, -0.10])


def test_missing_month_is_not_bridged():
    # No February price: February and March returns are unknown, not one 2-month return.
    prices = to_wide(tidy([("F", "2026-01-31", 100.0), ("F", "2026-03-31", 121.0), ("F", "2026-04-30", 133.1)]))
    r = monthly_returns(prices)["F"]
    assert np.isnan(r["2026-02-28"]) and np.isnan(r["2026-03-31"])
    assert r["2026-04-30"] == pytest.approx(0.10)


def test_fund_launched_later_has_no_return_before_launch():
    prices = to_wide(tidy([
        ("OLD", "2026-01-31", 10.0), ("OLD", "2026-02-28", 11.0), ("OLD", "2026-03-31", 12.1),
        ("NEW", "2026-02-28", 5.0), ("NEW", "2026-03-31", 5.5),
    ]))
    r = monthly_returns(prices)
    assert np.isnan(r.loc["2026-02-28", "NEW"])
    assert r.loc["2026-03-31", "NEW"] == pytest.approx(0.10)
    assert r["OLD"].tolist() == pytest.approx([0.10, 0.10])


def test_daily_prices_to_monthly_returns_on_synthetic_data():
    # Month-end prices grow exactly 1% a month; prices in between are noise.
    days = pd.bdate_range("2025-12-01", "2026-06-30")
    months_since_start = np.asarray((days.year - 2025) * 12 + days.month - 12)
    rng = np.random.default_rng(0)
    price = 100 * 1.01**months_since_start * (1 + rng.normal(0, 0.01, len(days)))
    last_weekday = days == days + pd.offsets.BMonthEnd(0)
    price[last_weekday] = 100 * 1.01 ** months_since_start[last_weekday]

    daily = tidy([("F", d, p) for d, p in zip(days, price)])
    r = monthly_returns(to_wide(to_month_end(daily)))
    assert len(r) == 6  # January to June 2026
    assert r["F"].tolist() == pytest.approx([0.01] * 6)


def test_to_wide_rejects_mixed_schemes():
    prices = pd.concat([tidy([("F", "2026-01-31", 1.0)], "a"), tidy([("F", "2026-01-31", 1.0)], "b")])
    with pytest.raises(ValueError, match="one scheme"):
        to_wide(prices)


def test_to_wide_rejects_daily_dates():
    with pytest.raises(ValueError, match="month-ends"):
        to_wide(tidy([("F", "2026-01-30", 1.0)]))


def test_monthly_returns_rejects_gappy_index():
    prices = pd.DataFrame({"F": [1.0, 2.0]}, index=pd.to_datetime(["2026-01-31", "2026-03-31"]))
    with pytest.raises(ValueError, match="consecutive"):
        monthly_returns(prices)


# --- estimation_window: the 60 months before each decision date -----------------


def synthetic_returns(start="2012-04-30", end="2018-12-31", funds=("A", "B", "C")):
    """Monthly returns for a few funds; values are irrelevant, only dates matter."""
    idx = pd.date_range(start, end, freq="ME")
    rng = np.random.default_rng(0)
    return pd.DataFrame(rng.normal(0.005, 0.03, (len(idx), len(funds))), index=idx, columns=list(funds))


def test_window_is_exactly_the_60_months_before_the_decision():
    w = estimation_window(synthetic_returns(), "2017-04-01")
    assert len(w) == 60
    assert w.index[0] == pd.Timestamp("2012-04-30")
    assert w.index[-1] == pd.Timestamp("2017-03-31")


def test_mid_month_decision_date_gives_the_same_window():
    r = synthetic_returns()
    assert estimation_window(r, "2017-04-15").equals(estimation_window(r, "2017-04-01"))


def test_no_look_ahead_future_returns_do_not_change_the_window():
    r = synthetic_returns()
    before = estimation_window(r, "2017-04-01")
    r.loc["2017-04-30":] = 99.0  # wreck every return from the decision month onwards
    assert estimation_window(r, "2017-04-01").equals(before)


def test_fund_missing_any_month_in_the_window_is_not_eligible():
    r = synthetic_returns()
    r.loc["2015-06-30", "B"] = np.nan
    assert list(estimation_window(r, "2017-04-01").columns) == ["A", "C"]


def test_month_end_price_of_march_2012_makes_a_fund_eligible_on_1_april_2017():
    # Prices from 31 Mar 2012 give 60 returns (Apr 2012 - Mar 2017): eligible.
    # Prices from 30 Apr 2012 give only 59: not eligible.
    months = pd.date_range("2012-03-31", "2017-03-31", freq="ME")
    rows = [("EARLY", d, 100.0 + i) for i, d in enumerate(months)]
    rows += [("LATE", d, 100.0 + i) for i, d in enumerate(months[1:])]
    r = monthly_returns(to_wide(tidy(rows)))
    assert list(estimation_window(r, "2017-04-01").columns) == ["EARLY"]


def test_data_ending_before_the_decision_date_raises():
    # Stale data must not silently give an older window.
    r = synthetic_returns(end="2016-12-31")
    with pytest.raises(ValueError, match="missing"):
        estimation_window(r, "2017-04-01")


def test_too_little_history_raises():
    r = synthetic_returns(start="2014-01-31")
    with pytest.raises(ValueError, match="missing"):
        estimation_window(r, "2017-04-01")


def test_window_length_follows_the_setting():
    assert len(estimation_window(synthetic_returns(), "2017-04-01", months=36)) == 36
