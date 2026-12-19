# Phase 0: business and experiment brief

**Business question:** Among customers eligible for a marketing email, who should receive the men's campaign, the women's campaign, or no email to increase incremental business value?

**Experiment:** Kevin Hillstrom's [MineThatData E-Mail Analytics Challenge](https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html) randomly assigned 64,000 customers to one of the three arms and tracked their activity over the next two weeks. This is the source's description; the local CSV matches its row count, columns and group definitions. A byte-for-byte comparison with the publisher's hosted CSV has not been made.

**Unit:** One CSV row, representing one assigned customer. The file contains no customer identifier.

**Pre-treatment features (X):** `recency`, `history_segment`, `history`, `mens`, `womens`, `zip_code`, `newbie`, `channel`.

**Treatment (T):** Assigned `segment`: `No E-Mail`, `Mens E-Mail`, `Womens E-Mail`. For the first model, `treatment_any = 1` for either email and `0` for no email. The pooled comparison estimates the effect of the observed mixture of email campaigns, not the effect of either specific campaign.

**Outcomes (Y):** `conversion` (primary); `visit` and `spend` (secondary). These occur after assignment and must never be predictor features when estimating effects on conversion.

**Causal estimands:** First, mean conversion-rate difference between each email arm and no email (an intent-to-treat effect of assignment). Later, conditional conversion effects by pre-treatment characteristics and policy value for a choice among three actions. The two potential outcomes for one individual cannot both be observed.

**Primary project measure:** Held-out incremental conversions per targeted customer compared with no-email assignment, with uncertainty. Compare uplift curves and targeting policies using randomized treatment propensities. Accuracy alone does not measure targeting value.

**Business measure:** Incremental *net* value under explicitly labeled assumptions for contact cost and conversion contribution. The dataset contains observed `spend`, but does not supply profit margins, campaign costs, or customer lifetime value; do not present modeled ROI as observed profit.

**Evaluation safeguards:** Choose a reproducible train/validation/test split before fitting; fit transforms on training data only; tune using validation data; keep a final test split untouched; report uncertainty, treatment balance, and campaign-specific comparisons. Since treatment shares differ for pooled versus arm-specific comparisons, calculate policy estimates with the relevant randomized assignment probabilities.

**Response types:** Persuadables, Sure Things, Lost Causes, and Sleeping Dogs describe unobserved potential-outcome patterns. We can estimate response profiles, but cannot label an individual's true counterfactual type from this dataset.

**Immediate milestone:** Audit data structure and treatment summaries, then complete EDA and balance checks. GitHub publishing requires an account or repository destination; this starter is ready to place into one when available.
