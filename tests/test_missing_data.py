"""Missing data must read as unknown, never as zero flow.

Regression tests for the cumulative_5day fix: pandas skips NaN when
summing, so five failed-fetch days used to total 0.0 and the verdict
printed "neutral" for data that never arrived.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pandas as pd

_MOD_PATH = Path(__file__).resolve().parents[1] / "nse_institutional_flow.py"
_spec = importlib.util.spec_from_file_location("nse_institutional_flow", _MOD_PATH)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)

cumulative_5day = _mod.cumulative_5day
status_verdict = _mod.status_verdict


def test_all_missing_days_is_unknown():
    df = pd.DataFrame({"fii_cash_net": [100.0, -200.0, 50.0] + [float("nan")] * 5})
    assert cumulative_5day(df, "fii_cash_net") is None


def test_single_valid_day_is_unknown():
    df = pd.DataFrame({"fii_cash_net": [float("nan")] * 4 + [500.0]})
    assert cumulative_5day(df, "fii_cash_net") is None


def test_partial_data_sums_valid_days_only():
    df = pd.DataFrame({"fii_cash_net": [float("nan"), 100.0, float("nan"), -50.0, float("nan")]})
    assert cumulative_5day(df, "fii_cash_net") == 50.0


def test_full_data_unchanged():
    df = pd.DataFrame({"fii_cash_net": [100.0, 200.0, -50.0, 300.0, -100.0]})
    assert cumulative_5day(df, "fii_cash_net") == 450.0


def test_verdict_says_unknown_when_no_flow_data():
    verdict, reasoning = status_verdict(None, None, None, None, 1.10)
    assert verdict == "MIXED / NEUTRAL"
    assert "unknown" in reasoning
