#!/usr/bin/env python3
"""PS-01 Paycheque Finder deterministic estimator entry point.

Required invocation:
    python run.py --input cases.jsonl --output predictions.csv
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path
import sys

from models.estimator import estimate_case
from models.parser import parse_jsonl

OUTPUT_FIELDS = [
    "case_id",
    "stable_monthly_income",
    "income_lower_bound",
    "existing_emi",
    "max_emi",
]


def run(input_path: str, output_path: str) -> int:
    cases = parse_jsonl(input_path)
    estimates = [estimate_case(case) for case in cases]
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(OUTPUT_FIELDS)
        for estimate in estimates:
            writer.writerow([
                estimate.case_id,
                f"{estimate.stable_monthly_income:.2f}",
                f"{estimate.income_lower_bound:.2f}",
                f"{estimate.existing_emi:.2f}",
                f"{estimate.max_emi:.2f}",
            ])
    return len(cases)


def main() -> None:
    ap = argparse.ArgumentParser(description="Estimate stable income and EMI capacity from PS-01 cases")
    ap.add_argument("--input", required=True, help="Input PS-01 JSONL file (truth is ignored)")
    ap.add_argument("--output", required=True, help="Output predictions CSV")
    args = ap.parse_args()
    try:
        count = run(args.input, args.output)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
    print(f"Processed {count} cases -> {args.output}")


if __name__ == "__main__":
    main()
