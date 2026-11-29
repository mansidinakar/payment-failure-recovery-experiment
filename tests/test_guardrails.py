import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from analyze import primary_result
from deep_dive import segment_results
from guardrails import MARGINS, adjust_segments, decision, guardrail_result
from simulate import simulate


def test_simulated_guardrails_pass():
    df = simulate()
    assert all(guardrail_result(df, m, mg)["passes"] for m, mg in MARGINS.items())


def test_guardrail_catches_a_real_breach():
    df = simulate()
    # make treatment customers file far more tickets
    mask = (df["arm"] == "treatment") & (df.index % 5 == 0)
    df.loc[mask, "support_ticket"] = 1
    assert not guardrail_result(df, "support_ticket", 1.5)["passes"]


def test_holm_never_smaller_than_raw_and_never_above_bonferroni():
    adj = adjust_segments(segment_results(simulate()))
    assert (adj["p_holm"] >= adj["p_raw"]).all()
    assert (adj["p_holm"] <= adj["p_bonferroni"] + 1e-12).all()


def test_decision_blocks_shipping_on_breach():
    df = simulate()
    mask = (df["arm"] == "treatment") & (df.index % 5 == 0)
    df.loc[mask, "support_ticket"] = 1
    gs = [guardrail_result(df, m, mg) for m, mg in MARGINS.items()]
    assert decision(primary_result(df), gs).startswith("DO NOT SHIP")