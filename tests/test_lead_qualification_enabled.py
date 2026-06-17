"""Tests for LEAD_QUALIFICATION_ENABLED feature flag parsing."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from worker.settings import setup_paths

setup_paths()

from worker.agent.worker_env import lead_qualification_enabled


def test_missing_defaults_to_false(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("LEAD_QUALIFICATION_ENABLED", raising=False)
    assert lead_qualification_enabled() is False


def test_false_returns_false(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LEAD_QUALIFICATION_ENABLED", "false")
    assert lead_qualification_enabled() is False


def test_true_returns_true(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LEAD_QUALIFICATION_ENABLED", "true")
    assert lead_qualification_enabled() is True


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("1", True),
        ("TRUE", True),
        ("Yes", True),
        ("ON", True),
        ("0", False),
        ("FALSE", False),
        ("No", False),
        ("OFF", False),
    ],
)
def test_case_insensitive_supported_values(
    monkeypatch: pytest.MonkeyPatch, raw: str, expected: bool
) -> None:
    monkeypatch.setenv("LEAD_QUALIFICATION_ENABLED", raw)
    assert lead_qualification_enabled() is expected


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("  true  ", True),
        ("  false  ", False),
        ("", False),
    ],
)
def test_whitespace_and_empty_string(
    monkeypatch: pytest.MonkeyPatch, raw: str, expected: bool
) -> None:
    monkeypatch.setenv("LEAD_QUALIFICATION_ENABLED", raw)
    assert lead_qualification_enabled() is expected


@pytest.mark.parametrize("raw", ["maybe", "2", "enabled", "disabled"])
def test_invalid_values_raise_value_error(
    monkeypatch: pytest.MonkeyPatch, raw: str
) -> None:
    monkeypatch.setenv("LEAD_QUALIFICATION_ENABLED", raw)
    with pytest.raises(ValueError, match="LEAD_QUALIFICATION_ENABLED must be one of"):
        lead_qualification_enabled()
