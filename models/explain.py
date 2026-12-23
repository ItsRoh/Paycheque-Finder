"""Evidence-based explanation payloads for the bilingual review screen."""
from __future__ import annotations

from .estimator import Estimate, estimate_case
from .parser import Case


def build_explanation(case: Case) -> dict:
    result = estimate_case(case)
    evidence = []
    for row in result.classifications:
        if row["income_eligible"] or row["label"] in {
            "CASH_DEPOSIT", "EMI", "BUSINESS_EXPENSE", "REFUND_OR_REVERSAL",
            "LOAN_OR_CREDIT_PROCEEDS", "OWN_ACCOUNT_TRANSFER", "UNCLASSIFIED_CREDIT"
        }:
            evidence.append(row)
    # Preserve chronology and expose a bounded table to keep the screen useful.
    evidence.sort(key=lambda x: (x["date"], x["direction"], x["narration"], x["amount"]))
    return {
        "case_id": result.case_id,
        "months_available": result.observation_months,
        "partial_window": result.partial_window,
        "confidence": result.confidence,
        "stable_monthly_income": result.stable_monthly_income,
        "income_lower_bound": result.income_lower_bound,
        "existing_emi": result.existing_emi,
        "max_emi": result.max_emi,
        "additional_emi_headroom": round(max(0.0, result.max_emi - result.existing_emi), 2),
        "monthly_income": result.monthly_income,
        "evidence_count": len(evidence),
        "evidence": evidence[:30],
        "assumptions": result.assumptions,
    }
