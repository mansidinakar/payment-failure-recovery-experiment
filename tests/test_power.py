import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from power import n_per_arm_formula, n_per_arm_statsmodels, weeks_needed


def test_formula_and_library_agree_within_one_percent():
    a = n_per_arm_formula(0.45, 0.03)
    b = n_per_arm_statsmodels(0.45, 0.03)
    assert abs(a - b) / a < 0.01


def test_smaller_effect_needs_more_people():
    assert n_per_arm_formula(0.45, 0.02) > n_per_arm_formula(0.45, 0.05)


def test_minimum_four_weeks():
    assert weeks_needed(100, 1000) == 4