"""Compare experimental arms, pre-treatment balance and conversion effects."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import norm, chisquare

from src.audit_data import ARMS, EXPECTED_COLUMNS

NUMERIC = ("recency", "history", "mens", "womens", "newbie")
CATEGORICAL = ("history_segment", "zip_code", "channel")


def smd(a, b):
    a, b = a.astype(float), b.astype(float)
    pooled_sd = np.sqrt((a.var(ddof=1) + b.var(ddof=1)) / 2)
    return float((a.mean() - b.mean()) / pooled_sd) if pooled_sd else 0.0


def effect(a, b):
    p1, p0 = float(a.mean()), float(b.mean())
    diff = p1 - p0
    se = np.sqrt(p1 * (1-p1) / len(a) + p0 * (1-p0) / len(b))
    pooled = (a.sum() + b.sum()) / (len(a) + len(b))
    null_se = np.sqrt(pooled * (1-pooled) * (1/len(a) + 1/len(b)))
    return {"difference": float(diff),
            "ci_95_normal": [float(diff-1.96*se), float(diff+1.96*se)],
            "p_value_two_sided_z": float(2*norm.sf(abs(diff/null_se)))}


def analyze(df):
    if list(df.columns) != EXPECTED_COLUMNS or set(df.segment) != set(ARMS):
        raise ValueError("Expected original Hillstrom columns and three arms")
    control = df[df.segment == "No E-Mail"]
    result = {"outcomes_by_arm": {}, "baseline_balance_smd_vs_control": {},
              "conversion_differences_vs_control": {},
              "allowed_predictors": list(NUMERIC+CATEGORICAL),
              "excluded_outcomes": ["visit", "conversion", "spend"]}
    for arm in ARMS:
        group = df[df.segment == arm]
        result["outcomes_by_arm"][arm] = {
            "n": len(group), "visit_rate": float(group.visit.mean()),
            "conversion_rate": float(group.conversion.mean()),
            "spend_per_assigned_customer": float(group.spend.mean())}
        if arm == "No E-Mail":
            continue
        balance = {c: smd(group[c], control[c]) for c in NUMERIC}
        for c in CATEGORICAL:
            for category in sorted(df[c].unique()):
                balance[f"{c}={category}"] = smd(
                    (group[c] == category).astype(int),
                    (control[c] == category).astype(int))
        result["baseline_balance_smd_vs_control"][arm] = balance
        result["conversion_differences_vs_control"][arm] = effect(
            group.conversion, control.conversion)
    pooled = df[df.segment != "No E-Mail"]
    result["pooled_email_effect"] = effect(pooled.conversion, control.conversion)
    counts = df.segment.value_counts().reindex(ARMS).to_numpy()
    allocation = chisquare(counts)
    result["allocation_chi_square"] = {"statistic": float(allocation.statistic), "p_value": float(allocation.pvalue)}
    return result


def draw(result, path):
    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 5))
    rates = [100*result["outcomes_by_arm"][a]["conversion_rate"] for a in ARMS]
    bars = left.bar(ARMS, rates, color=["#777", "#2563eb", "#db2777"])
    left.bar_label(bars, fmt="%.2f%%", padding=3)
    left.set_ylim(0, max(rates)*1.3)
    left.set_ylabel("Conversion rate (%)")
    left.set_title("Conversion by assigned arm")
    left.tick_params(axis="x", rotation=15)
    balance = result["baseline_balance_smd_vs_control"]
    names = list(balance["Mens E-Mail"])
    y = np.arange(len(names))
    for offset, arm in [(-.12, "Mens E-Mail"), (.12, "Womens E-Mail")]:
        right.scatter([balance[arm][c] for c in names], y+offset, label=arm, s=22)
    for x in (-.1, 0, .1):
        right.axvline(x, color="#999", linestyle="--", linewidth=.8)
    right.set_yticks(y, names)
    right.invert_yaxis()
    right.set_xlabel("Standardized mean difference vs control")
    right.set_title("Pre-treatment feature balance")
    right.legend(fontsize=8)
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path("data/raw/hillstrom.csv"))
    parser.add_argument("--output", type=Path, default=Path("reports/experiment_analysis.json"))
    parser.add_argument("--figure", type=Path, default=Path("reports/experiment_overview.png"))
    args = parser.parse_args()
    result = analyze(pd.read_csv(args.input))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    draw(result, args.figure)
    print(f"Wrote {args.output} and {args.figure}")


if __name__ == "__main__":
    main()
