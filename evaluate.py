#!/usr/bin/env python3
"""Evaluate a generated PS-01 cases file against its truth (offline only)."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import statistics
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from models.estimator import estimate_case  # noqa: E402
from models.parser import parse_jsonl  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default=str(ROOT / "testcases" / "cases.jsonl"))
    ap.add_argument("--manifest", default=str(ROOT / "testcases" / "generation_manifest.json"))
    ap.add_argument("--output", default=str(ROOT / "report" / "evaluation.json"))
    args = ap.parse_args()
    raw_cases = [json.loads(line) for line in open(args.input, encoding="utf-8") if line.strip()]
    parsed = parse_jsonl(args.input)
    manifest_path = Path(args.manifest)
    profile_map = json.loads(manifest_path.read_text(encoding="utf-8")).get("profiles", {}) if manifest_path.exists() else {}
    by_id = {c.case_id: estimate_case(c) for c in parsed}
    n = len(raw_cases)
    over = under = covered = 0
    short_errors, long_errors = [], []
    per_month: dict[int, dict[str, float]] = {}
    by_profile: dict[str, list[float]] = {}
    for c in raw_cases:
        truth = c["truth"]
        p = by_id[c["case_id"]]
        income = float(truth["true_monthly_income"])
        if p.max_emi > 0.40 * income:
            over += 1
        if p.max_emi < 0.20 * income:
            under += 1
        if p.income_lower_bound <= income:
            covered += 1
        ape = abs(p.stable_monthly_income - income) / income
        if c["months_available"] <= 2:
            short_errors.append(ape)
        elif c["months_available"] >= 5:
            long_errors.append(ape)
        m = c["months_available"]
        d = per_month.setdefault(m, {"n": 0, "over": 0, "under": 0, "covered": 0, "mape_sum": 0})
        d["n"] += 1
        d["over"] += int(p.max_emi > 0.40 * income)
        d["under"] += int(p.max_emi < 0.20 * income)
        d["covered"] += int(p.income_lower_bound <= income)
        d["mape_sum"] += ape
        profile = profile_map.get(c["case_id"], "unknown")
        by_profile.setdefault(profile, []).append(ape)
    over_rate, under_rate, coverage = over / n, under / n, covered / n
    degradation = 0.0
    if short_errors and long_errors:
        degradation = max(0.0, statistics.fmean(short_errors) - statistics.fmean(long_errors) - 0.10)
    score = max(0.0, 100 - 300 * over_rate - 100 * under_rate - 100 * max(0, .90 - coverage) - 100 * degradation)
    result = {
        "score_on_own_cases": round(score, 3),
        "cases": n,
        "over_lend_rate": round(over_rate, 4),
        "under_lend_rate": round(under_rate, 4),
        "lower_bound_coverage": round(coverage, 4),
        "degradation_penalty": round(degradation, 4),
        "short_mape_1_2_months": round(statistics.fmean(short_errors), 4) if short_errors else None,
        "long_mape_5_6_months": round(statistics.fmean(long_errors), 4) if long_errors else None,
        "by_observation_months": {},
        "income_mape_by_profile": {},
        "interpretation": "Local score on this synthetic dataset only; it is not a prediction of hidden-case or cross-team performance.",
    }
    for m, d in sorted(per_month.items()):
        result["by_observation_months"][str(m)] = {
            "cases": int(d["n"]),
            "over_lend_rate": round(d["over"] / d["n"], 4),
            "under_lend_rate": round(d["under"] / d["n"], 4),
            "coverage": round(d["covered"] / d["n"], 4),
            "income_mape": round(d["mape_sum"] / d["n"], 4),
        }
    result["income_mape_by_profile"] = {k: round(statistics.fmean(v), 4) for k, v in sorted(by_profile.items())}
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
