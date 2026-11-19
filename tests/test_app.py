"""Smoke test: every step of the Streamlit app runs without raising."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "app" / "Home.py"
STEPS = ["SCHEME", "CAPACITY", "ATTITUDE", "SCENARIOS", "PREFERENCES", "RESULTS"]


@pytest.mark.parametrize("step", range(len(STEPS)), ids=STEPS)
def test_step_runs(step):
    at = AppTest.from_file(str(APP))
    at.session_state["step"] = step
    at.run(timeout=30)
    assert not at.exception
