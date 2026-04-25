from __future__ import annotations

import json
from pathlib import Path
from typing import Any


BASE_DIR = Path(__file__).resolve().parents[2]
FEED_PATH = BASE_DIR / "data" / "threat_feed.json"
ALERTS_PATH = BASE_DIR / "data" / "alerts.json"


def load_feed() -> list[dict[str, Any]]:
    with FEED_PATH.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def load_alerts() -> list[dict[str, Any]]:
    with ALERTS_PATH.open("r", encoding="utf-8") as handle:
        return json.load(handle)
