"""Load project settings from config/settings.toml."""

import tomllib
from pathlib import Path

DEFAULT_PATH = Path(__file__).resolve().parents[2] / "config" / "settings.toml"


def load_settings(path: Path | str = DEFAULT_PATH) -> dict:
    with open(path, "rb") as f:
        return tomllib.load(f)
