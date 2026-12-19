# Interview preparation — Causal Uplift & Intervention Engine

## 60-second explanation

I investigated whether promotional emails cause additional purchases instead of simply predicting purchase probability. I used 64,000 observations from a randomized three-arm Hillstrom experiment. I validated data and treatment balance, estimated average treatment effects, and built S-, T-, and X-Learners with pre-campaign features. I selected models by validation AUUC and compared their held-out performance using inverse propensity weighted gain curves and business policy value. I then implemented budget-constrained campaign recommendations, Pydantic-validated FastAPI endpoints, database storage and an interactive dashboard. The personalized policy did not outperform simple baselines on this sample; I documented the uncertainty and recommended further experimental evidence before deployment.

**Practice:** Reproduce the project yourself and explain each decision before representing it as your own work in an interview. The implementation was AI-assisted; be ready to discuss your contributions accurately. Do not claim you deployed it to a company or achieved real ROI.

## Phase 0 — Business
- **What is uplift?** Difference between predicted conversion under an intervention and without it, interpreted causally under assumptions.
- **Why not just predict propensity?** High likelihood of buying may exist without treatment. Incremental effect is the actual change relevant to the marketing decision.
- **What are sleeping dogs?** Theoretical customers with negative individual treatment effect; individual types cannot be observed from one assignment.
- **Why no churn claims?** The dataset tracks visits, conversion and spend, not churn or opt-out.

## Phase 1 — Data
- **Why retain duplicate-looking rows?** No genuine customer identifiers exist, so identical recorded values can belong to distinct customers. Deduplicating could bias rates and randomization balance.
- **Why exclude visit and spend?** They occur after assignment, creating outcome leakage or post-treatment conditioning.
- **What about rare positive labels?** Only 578 conversions in 64,000 rows. Avoid oversampling that distorts the class priors; use regularization and report uncertainty.
- **Why one-hot encode?** Categorical historical variables have no natural equal spacing. One-hot encoding makes their indicators explicit, fitted on train only.

## Phase 2 — Experiment and statistics
- **Why a randomized control?** It gives a comparison for untreated potential outcomes. Random assignment makes baseline groups comparable in expectation.
- **What is ATE?** Population-average change in outcome under treatment versus no treatment. Men's email versus control was +0.681 percentage points, not +0.681 percent relative change.
- **What is SMD?** Difference in baseline means divided by pooled standard deviation; measured groups were very similar (maximum absolute SMD≈0.0164).
- **What does p-value measure?** Probability of results as extreme or more under the null hypothesis and test assumptions. It is not probability that the null is true.
- **What was the result of allocation check?** Chi-square p≈0.904; no evidence of unequal arm sizes beyond random fluctuation. It does not prove perfect randomization.

## Phase 3 — Causality and validation
- **Fundamental problem of causal inference?** One cannot observe all potential outcomes for the same customer at the same time.
- **ATE vs CATE?** ATE averages over the population; CATE conditions on pre-treatment characteristics.
- **What assumptions matter?** Randomized assignment/conditional exchangeability, overlap, consistency, and no interference between customers. Pooling email arms estimates a trial mixture effect.
- **How did you avoid leakage?** Fit transforms and learners on training observations only; use validation for selection; keep test out of tuning. The earlier full-dataset descriptive analysis is disclosed.

## Phase 4 — Models
- **S-Learner?** One response model with treatment and feature interactions. Predict once with treatment=1 and again with 0; subtract.
- **T-Learner?** Fit separate treated/control response models. Predict the difference. It can be noisy with few outcomes.
- **X-Learner?** Use response models to impute effects for each arm, fit effect regressors and combine based on propensity. Useful when groups differ in size; not guaranteed to beat alternatives.
- **Why regularized logistic regression?** Efficient for low-dimensional data with rare conversions; controls coefficient variance and yields response probabilities. Ridge estimates imputed effects in X.
- **Why not just accuracy?** Predicting no conversion for everyone is over 99% accurate but identifies no incremental effect.

## Phase 5 — Evaluation
- **What is AUUC?** Area under the cumulative estimated incremental gain curve, normalized per eligible customer in this implementation.
- **What is Qini?** Here Qini is the IPW gain area above a random-ranking line. If negative, the observed ranking is worse than random on that evaluation.
- **Why inverse propensity weighting?** Randomized outcomes only reveal the assigned action; weighting restores the represented population under each target action.
- **What did the X-Learner achieve?** Validation selected it for pooled email. Held-out Qini was −0.000950 and AUUC 0.001511, compared with 0.002461 AUUC for the constant ATE rank. The model did not generalize better than baseline.

## Phase 6 — Policy and ROI
- **How do you recommend an email?** Estimate each campaign's uplift, multiply by assumed per-conversion contribution, subtract campaign cost, choose the highest positive action, then apply the budget cap.
- **How do you know it works?** Evaluate the fixed policy against randomized outcomes using IPW, compare equal-contact baselines, and report uncertainty.
- **What is the actual outcome?** On 12,800 held-out customers, 5,120 selected by the uplift policy corresponded to an estimated 18 incremental conversions vs no email; modeled net value $1,032, 95% bootstrap interval roughly −$2,267 to $4,329. The cap-matched random and propensity baselines had higher point estimates. Not measured profit.
- **What would you recommend to the business?** The evidence does not support deploying personalized targeting yet. Prefer further randomized evaluation with an appropriate baseline and verified costs.

## Phases 7–10 — Explainability, engineering and delivery
- **Can profile labels identify causal types?** No; threshold-based profiles are illustrative and sensitive to model calibration.
- **How do you explain model drivers?** Validation permutation importance measures the loss in AUUC after shuffling a feature; correlated features complicate attribution. It does not identify causal drivers.
- **How does the API validate input?** Pydantic rejects extra post-treatment fields and invalid values; preprocessor handles unseen categories; single and batch scoring use the same versioned model.
- **Why make model outputs versioned?** Preserve traceability when models change. The table key is `(row_id, model_version)` and raw row IDs are generated indices.
- **Why SQLite and PostgreSQL?** SQLite is a zero-setup local demo. PostgreSQL is supported with schema and adapter for larger/shared deployments; only SQLite was executed here.
- **What tests were implemented?** IPW formula, zero policy delta, cap and positive value, split integrity, leakage exclusion, validation-based selection, API input validation and database integration.
- **What needs to happen for production?** Fresh prospective validation, authentication/access controls, actual business cost data, monitoring, secure deployment, and repeated randomized policy evaluation.
