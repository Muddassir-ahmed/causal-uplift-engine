-- Query 1: experimental arm sizes and outcomes
SELECT segment, COUNT(*) AS customers, SUM(conversion) AS conversions,
       AVG(1.0 * conversion) AS conversion_rate,
       AVG(1.0 * visit) AS visit_rate, AVG(spend) AS mean_spend
FROM experiment_customer GROUP BY segment ORDER BY segment;

-- Query 2: average conversion difference vs randomized control (percentage points)
WITH rates AS (SELECT segment, AVG(1.0 * conversion) AS rate FROM experiment_customer GROUP BY segment)
SELECT a.segment, 100*(a.rate-c.rate) AS incremental_conversion_pp
FROM rates a CROSS JOIN rates c WHERE c.segment='No E-Mail' AND a.segment<>'No E-Mail';

-- Query 3: pre-treatment numeric balance (means, see Python for standardized differences)
SELECT segment, AVG(1.0*recency) AS avg_recency, AVG(history) AS avg_history,
       AVG(1.0*mens) AS mens_share, AVG(1.0*womens) AS womens_share,
       AVG(1.0*newbie) AS newbie_share FROM experiment_customer GROUP BY segment;

-- Query 4: versioned held-out recommendations and observed features
SELECT r.model_version, r.recommended_action, COUNT(*) AS customers,
       AVG(r.uplift_men) AS avg_mens_uplift, AVG(r.uplift_women) AS avg_womens_uplift,
       SUM(r.expected_net_value) AS model_expected_net_value
FROM recommendation r JOIN experiment_customer c ON r.row_id=c.row_id
WHERE c.split='test' GROUP BY r.model_version, r.recommended_action;

-- Query 5: rank predicted value, with a stable tie-breaker
SELECT row_id, recommended_action, expected_net_value,
       ROW_NUMBER() OVER (PARTITION BY model_version ORDER BY expected_net_value DESC, row_id) AS rank
FROM recommendation;
