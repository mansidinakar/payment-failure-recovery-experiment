import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from checks import integrity_problems, srm_check, balance_numeric
from simulate import simulate


def test_clean_data_has_no_problems():
    assert integrity_problems(simulate()) == []


def test_clean_data_passes_srm():
    assert srm_check(simulate())["p_value"] > 0.001


def test_srm_catches_a_broken_split():
    df = simulate()
    treat = df[df["arm"] == "treatment"].sample(frac=0.85, random_state=0)
    broken = pd.concat([df[df["arm"] == "control"], treat])  # lose 15% of treatment rows
    assert srm_check(broken)["p_value"] < 0.001


def test_duplicates_are_detected():
    df = simulate(500)
    df.loc[1, "customer_id"] = df.loc[0, "customer_id"]
    assert "duplicate customer_id values" in integrity_problems(df)


def test_covariate_balanced_after_randomisation():
    assert abs(balance_numeric(simulate(), "prior_late_payments")["smd"]) < 0.1