"""Settings file parses and matches the agreed method decisions in CLAUDE.md."""

from mpf.config import load_settings


def test_settings_match_agreed_values():
    s = load_settings()
    assert s["analysis"]["window_months"] == 60
    assert s["analysis"]["sensitivity_window_months"] == [36, 120]
    assert s["optimize"]["max_weight"] == 0.40
    assert s["profiling"]["lambda_min"] == 0.25
    assert s["profiling"]["lambda_max"] == 6.0


def test_pilot_is_an_in_scope_scheme():
    schemes = load_settings()["schemes"]
    assert len(schemes["names"]) == 4
    assert schemes["pilot"] in schemes["names"]
