"""Run repeatable structural and outcome checks on the original experiment CSV."""

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

EXPECTED_COLUMNS = [
    "recency", "history_segment", "history", "mens", "womens",
    "zip_code", "newbie", "channel", "segment", "visit",
    "conversion", "spend",
]
ARMS = ("No E-Mail", "Mens E-Mail", "Womens E-Mail")


def audit(path: Path) -> dict:
    frame = pd.read_csv(path)
    if list(frame.columns) != EXPECTED_COLUMNS:
        raise ValueError(f"Unexpected columns: {list(frame.columns)}")
    if frame.empty or set(frame.segment) != set(ARMS):
        raise ValueError("Expected a nonempty experiment with all three treatment arms")
    if frame.isna().any().any():
        raise ValueError("Missing data found; inspect before downstream analysis")
    for column in ("mens", "womens", "newbie", "visit", "conversion"):
        if not frame[column].isin([0, 1]).all():
            raise ValueError(f"Unexpected binary values in {column}")
    if (frame.spend < 0).any():
        raise ValueError("Negative spend found")
    if ((frame.conversion == 0) & (frame.spend > 0)).any():
        raise ValueError("Positive spend without conversion found")

    summary = {
        "source_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "rows": len(frame),
        "columns": list(frame.columns),
        "missing_by_column": {key: int(value) for key, value in frame.isna().sum().items()},
        "exact_matching_rows": int(frame.duplicated().sum()),
        "note_on_matching_rows": "No unique customer ID; matching rows must not be removed automatically.",
        "groups": {},
    }
    for name in ARMS:
        group = frame.loc[frame.segment == name]
        summary["groups"][name] = {
            "customers": len(group),
            "visits": int(group.visit.sum()),
            "visit_rate": float(group.visit.mean()),
            "conversions": int(group.conversion.sum()),
            "conversion_rate": float(group.conversion.mean()),
            "total_spend": round(float(group.spend.sum()), 2),
            "mean_spend_per_assigned_customer": float(group.spend.mean()),
        }
    control = summary["groups"]["No E-Mail"]["conversion_rate"]
    summary["unadjusted_conversion_difference_vs_control"] = {
        name: summary["groups"][name]["conversion_rate"] - control
        for name in ARMS if name != "No E-Mail"
    }
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.input)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Audited {result['rows']:,} customers; report: {args.output}")


if __name__ == "__main__":
    main()
