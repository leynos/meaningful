"""Verify the release target prepares the locked development environment."""

from __future__ import annotations

import pathlib
import subprocess  # ruff: ignore[suspicious-subprocess-import] - Fixed local Make command.
import tomllib


def test_release_prepares_before_building() -> None:
    """Inspect Make's expanded plan without installing or publishing anything."""
    plan = subprocess.run(
        ["/usr/bin/make", "--no-print-directory", "-n", "build-release"],
        cwd=pathlib.Path(__file__).resolve().parents[1],
        check=True,
        capture_output=True,
        text=True,
        timeout=10,
    ).stdout
    prepare = "scripts/uv_gate.py prepare --group dev"
    assert prepare in plan, plan
    assert plan.index(prepare) < plan.index("scripts/uv_gate.py run --"), plan


def test_dev_group_installs_build() -> None:
    """The release command imports build from the prepared environment."""
    manifest = pathlib.Path(__file__).resolve().parents[1] / "pyproject.toml"
    project = tomllib.loads(manifest.read_text(encoding="utf-8"))
    assert "build" in project["dependency-groups"]["dev"], "Missing build"
