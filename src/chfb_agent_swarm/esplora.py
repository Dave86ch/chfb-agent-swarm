"""Shared Esplora HTTP helpers for local coordinator and reviewer scripts."""

import json
import urllib.error
import urllib.request
from typing import Any

__all__ = ["fetch_json", "fetch_text"]


def fetch_json(url: str, timeout_seconds: float, label: str) -> dict[str, Any]:
    """Fetch and parse JSON from a local HTTP endpoint with contextual errors."""
    try:
        with urllib.request.urlopen(url, timeout=timeout_seconds) as response:
            return json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"failed to fetch {label} from {url}: {exc}") from exc


def fetch_text(url: str, timeout_seconds: float, label: str) -> str:
    """Fetch plain text from a local HTTP endpoint with contextual errors."""
    try:
        with urllib.request.urlopen(url, timeout=timeout_seconds) as response:
            return response.read().decode("utf-8").strip()
    except (urllib.error.URLError, TimeoutError) as exc:
        raise RuntimeError(f"failed to fetch {label} from {url}: {exc}") from exc
