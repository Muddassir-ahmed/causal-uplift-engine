# Phase 1–2 lesson: read the randomized experiment

## What are we estimating?

An experiment randomly assigned customers to no email, men's email, or women's email. Each person has one observed outcome. Comparing conversion rates between assigned groups gives an estimate of the **average effect of assignment**, because randomization makes the groups comparable on average before the emails go out.

Conversion-rate difference = (conversions in email arm / customers assigned to email arm) − (conversions in control / customers assigned to control).

Example: men's email 267 / 21,307 ≈ 1.253%; control 122 / 21,306 ≈ 0.573%. Difference ≈ **0.681 percentage points**. Per 10,000 similar *assigned* customers, this corresponds to about 68 additional conversions on average. It does not identify which 68 people were persuaded.

## Why examine balance?

Random assignment does not force every historical feature to be identical across groups in one finite sample. We compare pre-treatment features with a **standardized mean difference** (SMD): difference in group means divided by their pooled standard deviation. For categorical features, we compare a separate 0/1 indicator for each observed category. A value near zero means the measured feature looks similar across two groups. This is a diagnostic, not proof that every unmeasured characteristic is balanced. There is no need to drop matching rows or rebalance the randomized arms.

## Why add a confidence interval?

The observed difference varies across possible randomized samples. A 95% confidence interval is a procedure that would cover the true population effect in about 95% of repeated experiments under its assumptions. We use a normal approximation for the difference in two independent proportions, and a pooled-proportion z-test for the null hypothesis of no difference. These initial arm comparisons are descriptive/inferential; we did not pre-register them and do not claim a model or targeting policy is validated. Both comparisons share the same control group, so their test results are not independent.

## What goes into a model later?

Allowed customer features: recency, past spending and its band, past men's/women's purchases, ZIP classification, new-customer flag, past channel. Assigned `segment` is the treatment input. Visit, conversion, and spend occur *after* assignment and cannot serve as customer predictors of conversion uplift. `history` and `history_segment` overlap; check their value when training.

## Try it

From the project directory run `python -m src.experiment_analysis`. Inspect `reports/experiment_analysis.json` and `reports/experiment_overview.png`.

Interview question: **Why can't we simply target customers whose observed conversion is 1?** Answer: conversion is known only after the campaign. Even for a converter, we do not know if they would have purchased without the email. Uplift requires comparing potential response under treatment and control using the randomized groups.
