-- Portable schema for SQLite/PostgreSQL. row_id is a CSV row index, not a customer identifier.
CREATE TABLE IF NOT EXISTS experiment_customer (
    row_id INTEGER PRIMARY KEY, recency INTEGER NOT NULL, history_segment TEXT NOT NULL,
    history DOUBLE PRECISION NOT NULL, mens INTEGER NOT NULL, womens INTEGER NOT NULL,
    zip_code TEXT NOT NULL, newbie INTEGER NOT NULL, channel TEXT NOT NULL,
    segment TEXT NOT NULL, visit INTEGER NOT NULL, conversion INTEGER NOT NULL,
    spend DOUBLE PRECISION NOT NULL, split TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS recommendation (
    row_id INTEGER NOT NULL REFERENCES experiment_customer(row_id), model_version TEXT NOT NULL,
    p0_men DOUBLE PRECISION NOT NULL, p1_men DOUBLE PRECISION NOT NULL,
    p0_women DOUBLE PRECISION NOT NULL, p1_women DOUBLE PRECISION NOT NULL,
    uplift_men DOUBLE PRECISION NOT NULL, uplift_women DOUBLE PRECISION NOT NULL,
    profile TEXT NOT NULL, recommended_action TEXT NOT NULL, expected_net_value DOUBLE PRECISION NOT NULL,
    PRIMARY KEY (row_id, model_version)
);
CREATE TABLE IF NOT EXISTS scoring_event (
    event_id TEXT PRIMARY KEY, created_at TEXT NOT NULL, model_version TEXT NOT NULL,
    request_json TEXT NOT NULL, response_json TEXT NOT NULL
);
