import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import params as P
from simulate import simulate


def test_same_seed_gives_same_data():
    a = simulate(2000, seed=1)
    b = simulate(2000, seed=1)
    assert a.equals(b)


def test_decline_mix_sums_to_one():
    assert abs(sum(P.DECLINE_MIX.values()) - 1) < 1e-9


def test_arms_roughly_balanced():
    df = simulate()
    share = (df["arm"] == "treatment").mean()
    assert 0.48 < share < 0.52


def test_control_recovery_near_assumed_baseline():
    df = simulate()
    rate = df.loc[df["arm"] == "control", "recovered_30d"].mean()
    assert 0.42 < rate < 0.48


def test_treatment_recovers_more_than_control():
    df = simulate()
    r = df.groupby("arm")["recovered_30d"].mean()
    assert r["treatment"] > r["control"]