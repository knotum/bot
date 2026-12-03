"""uv never resolves a release younger than three days.

``exclude-newer`` in ``[tool.uv]`` is the supply-chain wait that mirrors pnpm's ``minimumReleaseAge`` in knotum/site
and Renovate's ``security:minimumReleaseAgePypi``; it also covers lock-file maintenance and a manual ``uv lock
--upgrade``, which Renovate's release age does not. These tests turn a removed or shortened wait into a red ``check``.
(``uv lock --check``, run by ``uv sync --locked`` in CI, is the backstop that keeps ``uv.lock`` in step.)
"""

from __future__ import annotations

import re
import tomllib
from datetime import timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MINIMUM_AGE = timedelta(days=3)
FRIENDLY_DURATION = re.compile(r"^(?P<count>\d+) (?P<unit>hour|day|week)s?$")
ISO_DURATION = re.compile(r"^P(?:(?P<weeks>\d+)W)?(?:(?P<days>\d+)D)?(?:T(?:(?P<hours>\d+)H)?)?$")
UNITS = {"hour": "hours", "day": "days", "week": "weeks"}


def _duration(value: str) -> timedelta:
    """A friendly (``3 days``) or ISO 8601 (``P3D``) duration, the two relative forms uv accepts."""
    if match := FRIENDLY_DURATION.match(value):
        return timedelta(**{UNITS[match["unit"]]: int(match["count"])})
    if match := ISO_DURATION.match(value):
        return timedelta(**{unit: int(count) for unit, count in match.groupdict().items() if count})
    raise AssertionError(f"exclude-newer must be a relative duration such as '3 days', got {value!r}")


def _uv_table() -> dict:
    return tomllib.loads((ROOT / "pyproject.toml").read_text())["tool"]["uv"]


def test_uv_waits_at_least_three_days_for_a_release() -> None:
    uv = _uv_table()

    assert "exclude-newer" in uv, "[tool.uv] must set exclude-newer"
    assert _duration(uv["exclude-newer"]) >= MINIMUM_AGE
