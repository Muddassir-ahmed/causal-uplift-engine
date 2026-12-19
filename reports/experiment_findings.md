# Phase 1 baseline balance and early Phase 2 experimental effects

Audited original 64,000-row CSV without removing exact matching rows. Assignment groups: 21,306 control, 21,307 men's email, 21,387 women's email.

| Email arm vs no email | Conversion rate | Control rate | Difference (percentage points) | Approximate 95% CI (percentage points) | Two-sided z-test p-value |
| --- | ---: | ---: | ---: | ---: | ---: |
| Men's email | 1.253% | 0.573% | +0.681 | +0.500 to +0.861 | 1.52 × 10⁻¹³ |
| Women's email | 0.884% | 0.573% | +0.311 | +0.150 to +0.472 | 0.000157 |

Across numeric baseline variables and category indicators, the **largest absolute SMD** compared with control is **0.0164** for men's email and **0.0143** for women's email. This gives no obvious evidence of large imbalance in the measured features. It does not establish perfect balance or rule out data issues.

The intervals use an independent-proportions normal approximation; the p-values use a pooled-proportion two-sided z-test. These are group-level intent-to-treat estimates under the experiment's random assignment, not personalized effects. A positive conversion effect does not prove profitability; per-customer contribution and contact costs are not supplied. The men's and women's comparisons share a control group, and this exploratory report does not adjust for multiple comparisons.

**Next:** explore feature and outcome distributions more deeply, freeze train/validation/test splits, and specify how held-out uplift and intervention policies will be evaluated.
