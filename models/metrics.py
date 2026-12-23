"""Official PS-01 metric implementation for local diagnostics."""
from __future__ import annotations
import statistics


def score_cases(cases: list[dict], estimates: dict[str, object]) -> tuple[float, dict]:
    n = len(cases)
    if n == 0:
        raise ValueError("no cases to score")
    over = under = covered = 0
    short_errors, long_errors = [], []
    for case in cases:
        cid = case["case_id"]
        truth = case["truth"]
        pred = estimates[cid]
        income = float(truth["true_monthly_income"])
        emi = float(truth["existing_emi"])
        p = pred
        max_emi = float(getattr(p, "max_emi", p["max_emi"] if isinstance(p, dict) else 0.0))
        lower = float(getattr(p, "income_lower_bound", p["income_lower_bound"] if isinstance(p, dict) else 0.0))
        stable = float(getattr(p, "stable_monthly_income", p["stable_monthly_income"] if isinstance(p, dict) else 0.0))
        if max_emi > 0.40 * income:
            over += 1
        if max_emi < 0.20 * income:
            under += 1
        if income >= lower:
            covered += 1
        err = abs(stable - income) / income
        if case["months_available"] <= 2:
            short_errors.append(err)
        elif case["months_available"] >= 5:
            long_errors.append(err)
    over_rate = over / n
    under_rate = under / n
    coverage = covered / n
    degradation = 0.0
    if short_errors and long_errors:
        degradation = max(0.0, statistics.fmean(short_errors) - statistics.fmean(long_errors) - 0.10)
    score = max(0.0, 100.0 - 300.0 * over_rate - 100.0 * under_rate
                - 100.0 * max(0.0, 0.90 - coverage) - 100.0 * degradation)
    return score, {
        "over_lend_rate": over_rate,
        "under_lend_rate": under_rate,
        "coverage": coverage,
        "degradation_penalty": degradation,
        "short_mape": statistics.fmean(short_errors) if short_errors else None,
        "long_mape": statistics.fmean(long_errors) if long_errors else None,
    }
