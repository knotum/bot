"""Every place that names the project's Python version names the same one.

The Docker builder stage creates ``/app/.venv`` with its own interpreter and the runtime stage only copies it. If the
two stages run different Python minors (or Debian releases), the image builds fine and then fails at start with
``No module named 'discord'``: a single dependabot bump of one ``FROM`` line was enough. These tests turn that drift,
and drift between the image and the local/CI toolchain, into a red ``check``.
"""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILDER_IMAGE = re.compile(
    r"^FROM ghcr\.io/astral-sh/uv:python(?P<python>\d+\.\d+)-(?P<debian>[a-z]+)-slim AS builder$", re.MULTILINE
)
RUNTIME_IMAGE = re.compile(r"^FROM python:(?P<python>\d+\.\d+)-slim-(?P<debian>[a-z]+) AS runtime$", re.MULTILINE)


def _dockerfile_stages() -> tuple[re.Match[str], re.Match[str]]:
    dockerfile = (ROOT / "Dockerfile").read_text()
    builder = BUILDER_IMAGE.search(dockerfile)
    runtime = RUNTIME_IMAGE.search(dockerfile)

    assert builder, "builder stage must be FROM ghcr.io/astral-sh/uv:python<X.Y>-<debian>-slim AS builder"
    assert runtime, "runtime stage must be FROM python:<X.Y>-slim-<debian> AS runtime"
    return builder, runtime


def _pyproject() -> dict:
    return tomllib.loads((ROOT / "pyproject.toml").read_text())


def _python_version() -> str:
    return (ROOT / ".python-version").read_text().strip()


def test_docker_stages_run_the_same_python() -> None:
    builder, runtime = _dockerfile_stages()

    assert builder["python"] == runtime["python"]


def test_docker_stages_run_the_same_debian_release() -> None:
    builder, runtime = _dockerfile_stages()

    assert builder["debian"] == runtime["debian"]


def test_docker_image_runs_the_pinned_python() -> None:
    builder, _ = _dockerfile_stages()

    assert builder["python"] == _python_version()


def test_requires_python_floor_is_the_pinned_python() -> None:
    assert _pyproject()["project"]["requires-python"] == f">={_python_version()}"


def test_ruff_targets_the_pinned_python() -> None:
    assert _pyproject()["tool"]["ruff"]["target-version"] == "py" + _python_version().replace(".", "")
