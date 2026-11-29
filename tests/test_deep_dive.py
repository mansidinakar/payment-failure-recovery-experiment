import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from deep_dive import cuped_result, regression_check, segment_results
from simulate import simulate


def test_cuped_matches_regression():
    df = simulate()
    assert abs(cuped_result(df)["diff"] - regression_check(df)) < 0.002


def test_cuped_never_widens_the_interval_much():
    df = simulate()
    from analyze import primary_result
    plain = primary_result(df)
    cu = cuped_result(df)
    assert (cu["ci_high"] - cu["ci_low"]) <= (plain["ci_high"] - plain["ci_low"]) * 1.001


def test_useless_covariate_gives_no_reduction():
    df = simulate()
    df["prior_late_payments"] = np.random.default_rng(3).permutation(df["prior_late_payments"].values)
    assert cuped_result(df)["variance_reduction"] < 0.002


def test_segments_cover_everyone():
    df = simulate()
    seg = segment_results(df)
    assert seg["n"].sum() == len(df)
    assert len(seg) == 4