# Payment Failure Recovery Experiment

Does a decline-aware recovery flow recover more failed subscription payments than a fixed retry schedule? An end-to-end A/B test: design, power analysis, randomisation, data-quality checks, analysis, guardrails and a ship decision.

**Live dashboard:** https://public.tableau.com/views/Paymentfailurerecoveryexperiment/PaymentFailureRecoveryExperiment
**Decision memo:** [docs/memo.md](docs/memo.md)

> **Read this first:** the data is simulated. Customers are generated from published benchmarks, and the treatment effect is an assumption built into the simulation. The project shows how I design and analyse an experiment, not a real-world finding.

![Dashboard, top half](docs/dashboard.png)

![Dashboard, bottom half](docs/dashboard-2.png)

## Recommendation
Ship the decline-aware flow for *insufficient funds* and *needs new card* declines. Keep the current flow for generic and technical declines until there is more evidence. Watch support tickets first, since they have the least headroom against their limit.

## Key findings
- **Primary metric (30-day recovery):** 45.0% control vs 48.4% treatment, a gain of **+3.3 points** (95% CI +1.3 to +5.4, p = 0.0015), about 33 extra recoveries per 1,000 failed payments.
- **By decline type** (Holm-adjusted for four comparisons): clear gains for insufficient funds (+5.6 pts) and needs new card (+5.9 pts); generic (+1.9) and technical (-2.1, interval -8.7 to +4.5) are not distinguishable from zero.
- **Stability:** treatment was above control in all 9 weeks.
- **Guardrails passed:** support tickets +0.5 pts (worst plausible +1.24 vs a 1.5 limit); email unsubscribes +0.25 pts (worst plausible +0.62 vs a 1.0 limit).
- **CUPED** gave +3.4 points but reduced variance by only 0.7%, because prior late payments predict recovery weakly.

## Method
1. **Design** (`src/power.py`): sample size for +3 points on a 45% baseline at 80% power = 4,336 per group (about 9 weeks at 1,000 failures a week). Checked two ways: a hand formula and statsmodels.
2. **Simulation** (`src/simulate.py`, `src/params.py`): 9,000 customers randomised 50/50 by coin flip. Every assumption lives in `params.py`, marked SOURCED or ASSUMED.
3. **Data checks** (`src/checks.py`): integrity, sample ratio mismatch (p = 0.20) and balance on pre-test variables. A test confirms the check catches a deliberately broken split.
4. **Primary analysis** (`src/analyze.py`): two-proportion z-test with a confidence interval, cross-checked against statsmodels.
5. **Deeper analysis** (`src/deep_dive.py`): CUPED variance reduction (cross-checked by regression) and effects by decline type.
6. **Guardrails and decision** (`src/guardrails.py`): one-sided limits, Holm correction, and a ship rule written in `docs/analysis_plan.md` before the formal analysis.
7. **Dashboard** (`src/export_tableau.py` writes the CSVs; Tableau draws them). All statistics are computed in Python, not in Tableau.

## Assumptions and sources
| Input | Value | Status |
|---|---|---|
| Insufficient funds share of declines | 42% | Sourced: 42.3% in Churnkey's State of Retention 2025 dataset, as reported by [Orb](https://www.withorb.com/blog/saas-billing-statistics) |
| Baseline 30-day recovery | about 45% | Assumed. Published figures vary widely by definition, from a 12.7% median attempted recovery ([Baremetrics](https://baremetrics.com/blog/subscription-payment-recovery-benchmarks)) to about 55% quoted for Stripe ([Redux Payments](https://www.reduxpayments.com/blog/stripe-smart-retries-explained)) |
| Hard declines cannot be retried | n/a | Per [Stripe docs](https://docs.stripe.com/billing/revenue-recovery/smart-retries) |
| Other decline shares, per-type recovery rates, true treatment effect, guardrail rates | see `src/params.py` | Assumed |

## Limitations
- Simulated data: the experiment can only find the effect I built in.
- 30-day window; longer-term retention was not measured.
- Guardrail limits (1.5 and 1.0 points) are product judgments; tighter limits could change the decision.
- Segment intervals are wide, especially technical (886 customers).
- Recovery counts payments, not revenue.
- The simulation does not record the day of recovery, so time to recovery is not analysed.

## How to run
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python src/simulate.py
python src/checks.py
python src/analyze.py
python src/deep_dive.py
python src/guardrails.py
python src/export_tableau.py
python -m pytest -q        # 29 tests
```

## Repo structure
```
src/     power, simulate, params, checks, analyze, deep_dive, guardrails, export_tableau
tests/   29 tests covering every module
docs/    analysis_plan.md, memo.md, dashboard.png
data/    processed/ (simulated experiment and Tableau CSVs)
```

## AI use disclosure
I used Claude (Anthropic) as a coaching and drafting assistant. 
