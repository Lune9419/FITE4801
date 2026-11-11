"""Monthly returns from month-end unit prices: r_t = P_t / P_{t-1} - 1."""

import pandas as pd


def to_wide(prices: pd.DataFrame) -> pd.DataFrame:
    """Tidy month-end prices for ONE scheme -> rows = month-ends, columns = fund_id.

    Months missing from the data become empty rows, so a gap is never bridged
    by a multi-month return.
    """
    if prices["scheme"].nunique() != 1:
        raise ValueError("Pass one scheme at a time; weights never mix schemes.")
    dates = pd.DatetimeIndex(prices["date"])
    if not (dates == dates + pd.offsets.MonthEnd(0)).all():
        raise ValueError("Dates must be month-ends; run data.clean.to_month_end first.")

    wide = prices.pivot(index="date", columns="fund_id", values="unit_price")
    return wide.asfreq("ME")


def monthly_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Monthly returns as decimals from a wide month-end price table (see to_wide).

    Each return is labelled with the month-end at which it is earned. A return is
    missing (NaN) when either price is missing, e.g. before a fund's launch;
    missing prices are never filled.
    """
    expected = pd.date_range(prices.index[0], prices.index[-1], freq="ME")
    if not prices.index.equals(expected):
        raise ValueError("Index must be consecutive month-ends; build it with to_wide.")

    returns = prices / prices.shift(1) - 1
    return returns.iloc[1:]


def estimation_window(
    returns: pd.DataFrame, decision_date, months: int = 60
) -> pd.DataFrame:
    """Returns of eligible funds in the `months` months before `decision_date`.

    The window is fixed by dates, not by row position: it is the `months`
    month-ends strictly before the decision date, so a decision never sees the
    month it is made in or anything later (assumption A9). Only funds with a
    return in every month of the window are kept (the eligibility rule).
    """
    last_month = pd.Timestamp(decision_date) - pd.offsets.MonthEnd(1)
    needed = pd.date_range(end=last_month, periods=months, freq="ME")
    missing = needed.difference(returns.index)
    if len(missing):
        raise ValueError(
            f"Data is missing {len(missing)} month(s) of the window "
            f"{needed[0].date()} to {needed[-1].date()}, e.g. {missing[0].date()}."
        )
    return returns.loc[needed].dropna(axis=1)
