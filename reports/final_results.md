# Final measured results

Raw observations: 64,000. Train / validation / test: {'train': 38400, 'validation': 12800, 'test': 12800}. Positive outcomes per split: {'train': 346, 'validation': 115, 'test': 117}.

## Experiment

| Comparison | Conversion difference | 95% approximate CI |
|---|---:|---:|
| Mens E-Mail | +0.681 pp | +0.500 to +0.861 pp |
| Womens E-Mail | +0.311 pp | +0.150 to +0.472 pp |
| Any email | +0.495 pp | +0.355 to +0.636 pp |

## Held-out model comparison

| Comparison | Model | AUUC | IPW Qini | Uplift @40% |
|---|---|---:|---:|---:|
| Any email | ATE baseline | 0.002461 | 0.000000 | +0.492 pp |
| Any email | Purchase propensity | 0.002436 | -0.000025 | +0.615 pp |
| Any email | X-Learner (C=0.1) | 0.001511 | -0.000950 | +0.205 pp |
| Mens E-Mail | ATE baseline | 0.003403 | 0.000000 | +0.681 pp |
| Mens E-Mail | Purchase propensity | 0.003850 | 0.000448 | +0.880 pp |
| Mens E-Mail | S-Learner (C=0.01) | 0.003425 | 0.000022 | +0.821 pp |
| Womens E-Mail | ATE baseline | 0.001523 | 0.000000 | +0.305 pp |
| Womens E-Mail | Purchase propensity | 0.001663 | 0.000140 | +0.293 pp |
| Womens E-Mail | X-Learner (C=1) | 0.001528 | 0.000005 | +0.351 pp |

## Held-out policy comparisons

Assumptions: $100 contribution per incremental conversion, $0.15 per contact; personalized and cap-matched baselines have a 40% maximum contact fraction. Blanket policies are unconstrained comparisons.

| Policy | Contacts | Incremental conversions vs no email | Estimated net | 95% net interval |
|---|---:|---:|---:|---:|
| No email | 0 | 0.0 | $0 | $0 to $0 |
| Blanket men | 12,800 | 87.0 | $6,780 | $1,680 to $11,888 |
| Blanket women | 12,800 | 39.0 | $1,980 | $-2,527 to $6,480 |
| Random contact (40% cap) | 5,120 | 33.0 | $2,532 | $-771 to $5,852 |
| Random men (40% cap) | 5,120 | 39.0 | $3,132 | $-457 to $6,741 |
| Propensity men (40% cap) | 5,120 | 45.0 | $3,732 | $115 to $7,619 |
| Uplift policy (40% cap) | 5,120 | 18.0 | $1,032 | $-2,267 to $4,329 |

**Conclusion:** average email assignment improves conversion, but the personalized model did not establish superior targeting. The uplift policy had a lower net value point estimate than the equal-cap random and propensity baselines; its interval includes zero. Do not use these results as proof of profitability.

## Limitations

- Exploratory full-dataset summaries preceded the split; test was not used to tune models.
- Low conversion count limits precision.
- No observed profit or campaign cost; economics use illustrative assumptions.
- The bootstrap conditions on the trained models and fixed test policies.
- Randomized propensities are based on the experiment design, and outcomes are interpreted as intent-to-treat effects.
- Response profiles and financial assumptions are illustrative; no customer-level counterfactual or actual operational profit is available.
- Validation permutation importance is descriptive; correlated historical features can be misleading.
- PostgreSQL/Docker and native Power BI were not executed here. The local SQLite and FastAPI workflow was tested.
