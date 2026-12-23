"""Deterministic income, existing EMI and affordability estimator."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal
import statistics
from typing import Any

from .classifier import Classification, classify
from .parser import Case, Transaction

BASE_LOWER_FACTORS = {1: 0.84, 2: 0.86, 3: 0.88, 4: 0.90, 5: 0.91, 6: 0.92}
DEBT_SERVICE_RATIO = 0.40
CASH_DEPOSIT_SUPPORT_WEIGHT = 0.20


@dataclass
class Estimate:
    case_id: str
    stable_monthly_income: float
    income_lower_bound: float
    existing_emi: float
    max_emi: float
    confidence: str
    observation_months: int
    partial_window: bool
    monthly_income: dict[str, float]
    classifications: list[dict[str, Any]]
    assumptions: list[str]

    def csv_values(self) -> tuple[str, float, float, float, float]:
        return (self.case_id, self.stable_monthly_income, self.income_lower_bound,
                self.existing_emi, self.max_emi)


def _money(value: Decimal | float) -> float:
    return round(float(value) + 0.0, 2)


def estimate_case(case: Case) -> Estimate:
    month_salary_gig: dict[str, float] = defaultdict(float)
    month_business: dict[str, float] = defaultdict(float)
    month_cash_deposits: dict[str, float] = defaultdict(float)
    month_business_costs: dict[str, float] = defaultdict(float)
    month_emi: dict[str, float] = defaultdict(float)
    classified_rows: list[dict[str, Any]] = []
    total_credits = 0.0
    uncertain_credits = 0.0

    for txn in case.transactions:
        decision = classify(txn)
        amount = float(txn.amount)
        if txn.direction == "credit":
            total_credits += amount
            if decision.label in {"SALARY", "GIG_EARNING", "WAGE_EARNING", "COMMISSION_EARNING"}:
                month_salary_gig[txn.month] += amount
            elif decision.label == "BUSINESS_RECEIPT":
                month_business[txn.month] += amount
            elif decision.label == "CASH_DEPOSIT":
                month_cash_deposits[txn.month] += amount
                uncertain_credits += amount
            elif decision.label in {"UNCLASSIFIED_CREDIT"}:
                uncertain_credits += amount
        else:
            if decision.label == "EMI":
                month_emi[txn.month] += amount
            elif decision.label == "BUSINESS_EXPENSE":
                month_business_costs[txn.month] += amount

        classified_rows.append({
            "date": txn.date.isoformat(),
            "amount": amount,
            "direction": txn.direction,
            "mode": txn.mode,
            "narration": txn.narration,
            "label": decision.label,
            "reason": decision.reason,
            "confidence": decision.confidence,
            "income_eligible": decision.income_eligible,
        })

    months = sorted(case.monthly_transactions)
    monthly_income: dict[str, float] = {}
    for month in months:
        earned = month_salary_gig.get(month, 0.0)
        business_gross = month_business.get(month, 0.0)
        # A cash deposit is weak corroborating evidence only when the same
        # month already contains identifiable customer/business receipts.
        supported_cash = (CASH_DEPOSIT_SUPPORT_WEIGHT * month_cash_deposits.get(month, 0.0)
                          if business_gross > 0 else 0.0)
        business_net = max(0.0, business_gross + supported_cash - month_business_costs.get(month, 0.0))
        monthly_income[month] = round(earned + business_net, 2)

    values = list(monthly_income.values())
    if not values:
        stable = 0.0
        cv = 0.0
    else:
        mean_value = statistics.fmean(values)
        median_value = statistics.median(values)
        stable = 0.65 * mean_value + 0.35 * median_value
        cv = (statistics.pstdev(values) / mean_value) if mean_value > 0 else 0.0

    factor = BASE_LOWER_FACTORS[case.months_available]
    factor -= min(0.15, 0.22 * cv)
    if case.is_partial_window:
        factor -= 0.05
    # Unknown credits increase uncertainty; do not count them as income.
    uncertain_share = uncertain_credits / total_credits if total_credits > 0 else 0.0
    factor -= min(0.06, 0.08 * uncertain_share)
    factor = max(0.60, min(0.94, factor))
    lower = max(0.0, stable * factor)

    emi_positive = [month_emi.get(month, 0.0) for month in months if month_emi.get(month, 0.0) > 0]
    existing_emi = statistics.median(emi_positive) if emi_positive else 0.0
    # max_emi is the total monthly EMI affordability ceiling. The available
    # headroom for a new loan is max(0, max_emi - existing_emi). This
    # interpretation aligns the score thresholds with a 20%-40% total debt
    # service capacity measured against true monthly income.
    max_emi = max(0.0, DEBT_SERVICE_RATIO * lower)

    if case.months_available <= 2 or case.is_partial_window or cv >= 0.30:
        confidence = "LOW"
    elif case.months_available <= 4 or cv >= 0.18:
        confidence = "MEDIUM"
    else:
        confidence = "HIGH"

    assumptions = [
        "Only clearly signalled salary, wages, gig payouts, commissions and business receipts are considered earned inflows.",
        "Refunds, loan proceeds, internal transfers and unclassified credits are excluded.",
        "Cash deposits are only weakly counted (20%) when corroborated by identifiable business receipts in the same month.",
        "Identified supplier/material outflows are deducted from business receipts, but ordinary household spending is not subtracted from income.",
        "The lower bound is a conservative heuristic based on observation length, month-to-month variability, partial-window evidence and ambiguous credits.",
        "max_emi is the total monthly EMI ceiling: 40% of lower-bound income. Additional borrowing headroom is max(0, max_emi - existing_emi).",
    ]
    return Estimate(
        case_id=case.case_id,
        stable_monthly_income=_money(stable),
        income_lower_bound=_money(lower),
        existing_emi=_money(existing_emi),
        max_emi=_money(max_emi),
        confidence=confidence,
        observation_months=case.months_available,
        partial_window=case.is_partial_window,
        monthly_income=monthly_income,
        classifications=classified_rows,
        assumptions=assumptions,
    )
