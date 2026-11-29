import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from analyze import primary_result, statsmodels_check
from simulate import simulate


def _frame(rate_c, rate_t, n=1000):
    rng = np.random.default_rng(0)
    return pd.DataFrame({
        "arm": ["control"] * n + ["treatment"] * n,
        "recovered_30d": np.r_[rng.random(n) < rate_c, rng.random(n) < rate_t].astype(int),
    })


def test_hand_and_library_p_values_agree():
    df = simulate()
    assert abs(primary_result(df)["p_value"] - statsmodels_check(df)[1]) < 1e-6


def test_ci_contains_the_observed_difference():
    r = primary_result(simulate())
    assert r["ci_low"] < r["diff"] < r["ci_high"]


def test_identical_arms_give_zero_difference():
    df = _frame(0.4, 0.4)
    df.loc[df["arm"] == "treatment", "recovered_30d"] = df.loc[df["arm"] == "control", "recovered_30d"].values
    assert primary_result(df)["diff"] == 0


def test_shuffled_labels_show_no_effect():
    df = simulate()
    df["arm"] = np.random.default_rng(1).permutation(df["arm"].values)
    assert primary_result(df)["p_value"] > 0.01


def test_big_real_difference_is_detected():
    assert primary_result(_frame(0.30, 0.60))["p_value"] < 0.001