"""Checks on the Milestone 3 evaluation set and scoring."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evaluation"))
sys.path.insert(0, str(ROOT / "src"))

import leakage_check  # noqa: E402
import run_baseline  # noqa: E402


def test_all_leakage_checks_pass():
    assert [name for name, ok in leakage_check.checks() if not ok] == []


def test_test_split_has_twenty_cases_per_category():
    rows = run_baseline.read_csv(ROOT / "evaluation" / "test_inputs.csv")
    assert [sum(r["category"] == c for r in rows) for c in ("normal", "ambiguous", "failure")] == [20] * 3


def test_baseline_predictions_are_repeatable():
    first = [d for _, d, _ in run_baseline.run("dev")]
    assert first == [d for _, d, _ in run_baseline.run("dev")]


def test_alerts_map_to_key_steps():
    assert run_baseline.steps_of("No alert.") == {"MONITOR"}
    assert "WATER" in run_baseline.steps_of("Soil moisture is low: check the soil.")


def test_wilson_interval_contains_the_rate():
    low, high = run_baseline.wilson(4, 60)
    assert low < 4 / 60 < high
