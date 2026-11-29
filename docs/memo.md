# Decision memo: decline-aware payment recovery

**Recommendation:** Ship the decline-aware flow for *insufficient funds* and
*needs new card* declines. Keep the current flow for the other two types until
we have more evidence.

**Important:** All data is simulated from published benchmarks. The treatment
effect was built into the simulation, so this memo demonstrates how I would
design and analyse the test, not a real-world finding.

## What we tested
Customers whose subscription payment failed were randomly split 50/50.
Control: retries on days 1, 3, 5, 7 plus one generic email. Treatment: retry
timing and messaging depend on the decline type (payday-timed retries for
insufficient funds; an immediate one-click "update card" link for expired or
lost cards). Primary metric: share of failed payments recovered within 30 days.

## Design
- 9,000 customers (4,561 control, 4,439 treatment), planned from a power
  calculation: 4,336 per group detects +3 points on a 45% baseline at 80% power.
- Checks before analysis: no duplicates or missing values; split matched the
  plan (sample ratio test p = 0.20); arms balanced on prior late payments,
  decline mix and enrolment week.
- The decision rule (ship if the primary interval is above 0 and no guardrail
  breached) was written before the formal analysis.

## Results
| | Control | Treatment |
|---|---|---|
| 30-day recovery | 45.0% | 48.4% |

- Difference: **+3.3 points** (95% CI +1.3 to +5.4, p = 0.0015), about
  33 extra recoveries per 1,000 failed payments.
- The gain appeared in all 9 weeks of the test.
- A variance-reduced estimate (CUPED) gave +3.4 points. It barely tightened
  the interval (0.7%) because prior late payments predict recovery only weakly.

**By decline type** (p-values adjusted for four comparisons):
| Decline type | Effect | Clear after adjustment? |
|---|---|---|
| Insufficient funds | +5.6 pts | Yes |
| Needs new card | +5.9 pts | Yes |
| Generic decline | +1.9 pts | No |
| Technical | -2.1 pts | No (interval -8.7 to +4.5) |

The technical result is noise from a small group (886 customers), not evidence
of harm.

## Guardrails
| Metric | Control | Treatment | Worst plausible increase | Limit |
|---|---|---|---|---|
| Support tickets | 4.25% | 4.78% | +1.24 pts | 1.5 pts |
| Email unsubscribes | 1.03% | 1.28% | +0.62 pts | 1.0 pts |

Both passed. Support tickets have the least headroom, so watch them first.

## Risks and limits
- Simulated data; the true effect is an assumption.
- 30-day window only; longer-term retention was not measured.
- Guardrail limits are product judgments. Tighter limits could change the decision.
- Segment results have wide intervals; generic and technical need more data.
- Recovery counts payments, not revenue; higher-priced plans may behave differently.

## Next experiments
1. Measure time to recovery, not just whether recovery happens.
2. Weight results by revenue.
3. Test the email wording separately from the retry timing.
4. Roll out the two winning decline types first, then re-test the rest.