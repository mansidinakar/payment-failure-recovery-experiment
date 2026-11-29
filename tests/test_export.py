import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from analyze import primary_result
from export_tableau import export_all
from simulate import simulate

FILES = ["arm_summary", "headline", "segments", "guardrails", "weekly", "power_sensitivity"]


def test_all_files_are_written(tmp_path):
    export_all(simulate(), tmp_path)
    for name in FILES:
        assert (tmp_path / f"{name}.csv").exists()


def test_headline_matches_analysis(tmp_path):
    df = simulate()
    export_all(df, tmp_path)
    h = pd.read_csv(tmp_path / "headline.csv")
    assert abs(h.loc[0, "diff_pp"] - primary_result(df)["diff"] * 100) < 1e-9


def test_weekly_counts_add_up(tmp_path):
    df = simulate()
    export_all(df, tmp_path)
    w = pd.read_csv(tmp_path / "weekly.csv")
    assert w["n"].sum() == len(df)
    assert w["week"].min() == 1 and w["week"].max() == 9