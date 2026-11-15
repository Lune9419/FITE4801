"""Tests for analysis.estimate: annualized μ and Ledoit-Wolf Σ on synthetic returns."""

import numpy as np
import pandas as pd
import pytest

from mpf.analysis import estimate


def synthetic(n_months=60, vols=(0.05, 0.10, 0.20), seed=0):
    """Monthly returns for funds with the given annual volatilities."""
    rng = np.random.default_rng(seed)
    monthly = rng.normal(0.005, 1, (n_months, len(vols))) * np.array(vols) / np.sqrt(12)
    idx = pd.date_range("2012-04-30", periods=n_months, freq="ME")
    return pd.DataFrame(monthly, index=idx, columns=[f"F{i}" for i in range(len(vols))])


def test_mu_is_twelve_times_mean_monthly_return():
    r = synthetic()
    mu, _ = estimate(r)
    assert mu.tolist() == pytest.approx((r.mean() * 12).tolist())


def test_sigma_is_symmetric_positive_definite_and_labelled():
    r = synthetic()
    _, sigma = estimate(r)
    assert list(sigma.index) == list(sigma.columns) == list(r.columns)
    assert np.allclose(sigma, sigma.T)
    assert np.linalg.eigvalsh(sigma).min() > 0


def test_sigma_approaches_sample_covariance_with_lots_of_data():
    # Shrinkage fades as the sample grows, so Σ ≈ 12 × sample covariance.
    r = synthetic(n_months=20000)
    _, sigma = estimate(r)
    sample = r.cov(ddof=0) * 12
    assert np.allclose(sigma, sample, rtol=0.05, atol=1e-5)


def test_gaps_are_rejected():
    r = synthetic()
    r.iloc[3, 1] = np.nan
    with pytest.raises(ValueError, match="gaps"):
        estimate(r)
