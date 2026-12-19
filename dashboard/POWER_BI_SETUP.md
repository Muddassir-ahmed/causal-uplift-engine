# Power BI Desktop build instructions

A native PBIX is not included. `index.html` is the fully generated interactive dashboard; the following source CSV files are ready to import into Power BI Desktop.

1. Open Power BI Desktop → Get data → Text/CSV. Import the following tables from `reports/`: `experimental_summary.csv`, `model_comparison.csv`, `uplift_curves.csv`, `segment_summary.csv`, `policy_comparison.csv`, and `sensitivity.csv`. Also import `data/processed/test_recommendations.csv` if customer-level drill-down is useful.
2. Name the tables `Experiment`, `ModelComparison`, `UpliftCurves`, `Profiles`, `Policies`, `Scenarios`, and `Recommendations`. Set numeric columns to decimal/whole number as appropriate. Treat rates as decimals and format as percentages. Keep these summary tables independent to avoid many-to-many joins or double-counting.
3. Use these measures (each policy/scenario row is one estimate, not additive across alternative policies):

```dax
Customers = SUM(Experiment[customers])
Observed Conversions = SUM(Experiment[conversions])
Conversion Rate = DIVIDE([Observed Conversions], [Customers])
Contact Count = SELECTEDVALUE(Policies[contacts])
Incremental Conversions = SELECTEDVALUE(Policies[incremental_conversions])
Net Value = SELECTEDVALUE(Policies[net_value])
ROI = DIVIDE(SELECTEDVALUE(Policies[net_value]), SELECTEDVALUE(Policies[campaign_cost]))
Scenario Net Value = SELECTEDVALUE(Scenarios[net_value])
Scenario ROI = DIVIDE(SELECTEDVALUE(Scenarios[net_value]), SELECTEDVALUE(Scenarios[campaign_cost]))
```

4. Create five report pages:
   - Executive overview: customer and observed-conversion KPI cards, conversion rate by campaign, explanatory note about assumption-based ROI.
   - Experiment: `segment` on bar-chart axis and `conversion_rate` as value; visit rate and spend as table columns.
   - Model performance: `fraction` on line-chart X-axis, `gain_per_customer` on Y-axis, `model` as legend; single-select `comparison` slicer. Add AUUC and Qini table.
   - Profiles: `profile` and `customers` as bars; add mean uplifts and historical characteristics.
   - ROI policy: table with policy, contacts, incremental conversions, net value and both confidence interval bounds. Add Scenarios slicers (`cap`, `cost`, both single-select) and scenario KPI cards. Do not sum alternative scenario outcomes.
5. Save as `Causal Uplift Engine.pbix` on your laptop. Use the bundled HTML dashboard for a ready-to-view portfolio demo before creating the native file.

Optional: after starting PostgreSQL and ingesting data, use Get Data → PostgreSQL database to connect to `experiment_customer` and `recommendation` tables. The published model outputs are still available as report CSVs. PostgreSQL connectivity and native Power BI construction were not tested in this environment.
