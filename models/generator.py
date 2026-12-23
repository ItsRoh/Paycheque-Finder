"""Seeded synthetic Indian transaction generator for PS-01.

The generator is separate from the estimator. It creates an underlying
borrower profile first, simulates transactions from that profile, and writes
truth only to the benchmark JSONL. The inference code never imports or reads
these latent profile values.
"""
from __future__ import annotations

import argparse
import calendar
import json
import random
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Any

PROFILES = (
    "salaried_plus_gig",
    "delivery_partner",
    "tailor_home_business",
    "kirana_shop",
    "seasonal_labour",
    "commission_sales",
    "small_trader",
    "service_provider",
)
PERSONAL_MERCHANTS = (
    "KIRANA STORE", "TEA STALL", "PETROL PUMP", "AUTO FARE", "MEDICAL HALL",
    "VEG VENDOR", "MOBILE RECHARGE", "GROCERY", "BUS TICKET", "WATER BILL",
)


def _add_month(year: int, month: int, offset: int) -> tuple[int, int]:
    absolute = year * 12 + (month - 1) + offset
    return absolute // 12, absolute % 12 + 1


def _money(x: float) -> float:
    return round(max(0.01, float(x)), 2)


def _split_amount(total: float, n: int, rng: random.Random, minimum: float = 100.0) -> list[float]:
    if n <= 0:
        return []
    weights = [rng.uniform(0.65, 1.35) for _ in range(n)]
    weight_sum = sum(weights)
    values = [_money(total * w / weight_sum) for w in weights]
    # Keep the total stable after rounding by applying the residual to the last event.
    residual = round(total - sum(values), 2)
    values[-1] = _money(values[-1] + residual)
    return values


def _txn(day: int, last_day: int, amount: float, direction: str, mode: str, narration: str) -> dict[str, Any]:
    return {
        "date": f"{_CURRENT_YEAR:04d}-{_CURRENT_MONTH:02d}-{min(max(1, day), last_day):02d}",
        "amount": _money(amount),
        "direction": direction,
        "mode": mode,
        "narration": narration,
    }


# Set per month while generating to keep transaction factory lightweight.
_CURRENT_YEAR = 2026
_CURRENT_MONTH = 1


def _month_transactions(profile: str, target_income: float, emi: float,
                        year: int, month: int, rng: random.Random,
                        case_index: int) -> list[dict[str, Any]]:
    global _CURRENT_YEAR, _CURRENT_MONTH
    _CURRENT_YEAR, _CURRENT_MONTH = year, month
    last_day = calendar.monthrange(year, month)[1]
    tx: list[dict[str, Any]] = []

    if profile == "salaried_plus_gig":
        salary = target_income * rng.uniform(0.82, 0.92)
        side = max(0.0, target_income - salary)
        tx.append(_txn(rng.choice([1, 2, 3, 4]), last_day, salary, "credit", "NEFT",
                       rng.choice(["NEFT/STAFFING AGENCY/SALARY", "NEFT/ABC SERVICES/PAYROLL", "SALARY CREDIT/EMPLOYER"])))
        if side > 100:
            tx.append(_txn(rng.randint(12, 24), last_day, side, "credit", "UPI",
                           rng.choice(["UPI/WEEKEND RIDES/payout", "UPI/RIDE PARTNER/weekly payout", "IMPS/LOCAL DELIVERY/PAYOUT"])))

    elif profile == "delivery_partner":
        count = rng.choice([4, 4, 5])
        for i, value in enumerate(_split_amount(target_income, count, rng)):
            day = min(last_day, 3 + i * 7 + rng.randint(0, 2))
            tx.append(_txn(day, last_day, value, "credit", "IMPS",
                           f"IMPS/FOOD DELIVERY PAYOUT/WEEK{i + 1}"))

    elif profile == "tailor_home_business":
        customer_total = target_income * 0.90
        cash_total = target_income * 0.50
        for i, value in enumerate(_split_amount(customer_total, rng.randint(6, 10), rng)):
            tx.append(_txn(rng.randint(2, last_day - 2), last_day, value, "credit", "UPI",
                           rng.choice(["UPI/CUSTOMER/stitching", "UPI/CUSTOMER/blouse alteration", "UPI/CUSTOMER/tailoring work"])))
        tx.append(_txn(rng.randint(24, last_day), last_day, cash_total, "credit", "CASH", "CASH DEPOSIT/BRANCH"))

    elif profile == "kirana_shop":
        sales_total = target_income * 1.30
        for value in _split_amount(sales_total, rng.randint(6, 10), rng):
            tx.append(_txn(rng.randint(1, last_day), last_day, value, "credit", "UPI", "UPI/QR SALE/merchant"))
        for value in _split_amount(target_income * 0.30, rng.randint(2, 3), rng):
            tx.append(_txn(rng.randint(5, last_day - 2), last_day, value, "debit", "UPI", "UPI/WHOLESALE SUPPLIER/stock purchase"))
        if rng.random() < 0.65:
            tx.append(_txn(rng.randint(15, last_day), last_day, target_income * rng.uniform(0.03, 0.08),
                           "credit", "NEFT", "NEFT/DISTRIBUTOR REFUND/stock return"))

    elif profile == "seasonal_labour":
        # Seasonality changes earnings by month; the truth is the mean of the
        # actual monthly wage totals in this observed window.
        count = rng.choice([3, 4, 5])
        for value in _split_amount(target_income, count, rng):
            tx.append(_txn(rng.randint(2, last_day - 1), last_day, value, "credit", "UPI",
                           "UPI/FARM LABOUR CONTRACTOR/wages"))

    elif profile == "commission_sales":
        count = rng.randint(2, 5)
        for value in _split_amount(target_income, count, rng):
            tx.append(_txn(rng.randint(2, last_day - 1), last_day, value, "credit", rng.choice(["NEFT", "UPI", "IMPS"]),
                           rng.choice(["NEFT/SALES COMMISSION/agent payout", "UPI/INCENTIVE/field sales", "IMPS/COMMISSION CREDIT/monthly target"])))

    elif profile == "small_trader":
        receipts = target_income * 1.35
        for value in _split_amount(receipts, rng.randint(5, 8), rng):
            tx.append(_txn(rng.randint(2, last_day - 1), last_day, value, "credit", rng.choice(["UPI", "NEFT"]),
                           rng.choice(["UPI/CUSTOMER/wholesale order", "NEFT/CLIENT PAYMENT/trade", "UPI/QR SALE/merchant"])))
        for value in _split_amount(target_income * 0.35, rng.randint(2, 3), rng):
            tx.append(_txn(rng.randint(5, last_day - 2), last_day, value, "debit", "NEFT", "NEFT/SUPPLIER/stock purchase"))

    elif profile == "service_provider":
        receipts = target_income * 1.15
        for value in _split_amount(receipts, rng.randint(5, 9), rng):
            tx.append(_txn(rng.randint(2, last_day - 1), last_day, value, "credit", "UPI",
                           rng.choice(["UPI/CUSTOMER/repair service", "UPI/CLIENT PAYMENT/home service", "UPI/CUSTOMER/tuition fee"])))
        for value in _split_amount(target_income * 0.15, 1, rng):
            tx.append(_txn(rng.randint(5, last_day - 2), last_day, value, "debit", "UPI", "UPI/RAW MATERIALS/supplier"))

    # One-time inflows that must not be counted as earnings.
    if rng.random() < 0.28:
        tx.append(_txn(rng.randint(6, last_day - 1), last_day, target_income * rng.uniform(0.10, 0.35),
                       "credit", "UPI", "UPI/OWN ACCOUNT TRANSFER/savings"))
    if rng.random() < 0.18:
        tx.append(_txn(rng.randint(8, last_day - 1), last_day, target_income * rng.uniform(0.05, 0.20),
                       "credit", "NEFT", "NEFT/REFUND/reversal"))
    if rng.random() < 0.06:
        tx.append(_txn(rng.randint(8, last_day - 1), last_day, target_income * rng.uniform(0.15, 0.30),
                       "credit", "IMPS", "IMPS/APP LOAN/DISBURSEMENT"))

    if emi > 0:
        tx.append(_txn(rng.randint(5, 10), last_day, emi, "debit", "OTHER",
                       f"ACH D- SMALL FINANCE LTD-EMI-{case_index:03d}"))

    # Housing and household transactions. These are debits, not income costs
    # for the self-employed operating-profit calculation.
    tx.append(_txn(1, last_day, target_income * rng.uniform(0.08, 0.18), "debit", "UPI", "UPI/HOUSE RENT/landlord@okaxis"))
    personal_count = 11 if profile in {"salaried_plus_gig", "delivery_partner", "seasonal_labour", "commission_sales"} else 8
    for _ in range(personal_count):
        merchant = rng.choice(PERSONAL_MERCHANTS)
        amount = min(target_income * rng.uniform(0.003, 0.025), rng.uniform(35, 650))
        tx.append(_txn(rng.randint(2, last_day - 1), last_day, amount, "debit", "UPI",
                       f"UPI/{merchant}/{rng.randint(100000, 999999)}"))

    # Explicit boundary-day transactions make the observation window visibly
    # span each represented calendar month without assuming a balance field.
    tx.append(_txn(last_day, last_day, rng.choice([20, 30, 40, 50]), "debit", "UPI", "UPI/TEA STALL/month end"))
    tx.sort(key=lambda x: (x["date"], x["direction"], x["amount"], x["narration"]))
    return tx


def generate_cases(count: int = 100, seed: int = 20261222) -> tuple[list[dict[str, Any]], dict[str, str]]:
    if count < 1:
        raise ValueError("count must be positive")
    master = random.Random(seed)
    cases: list[dict[str, Any]] = []
    profile_map: dict[str, str] = {}
    # Cycle months and profiles, then use an independent RNG per case so that
    # adding a later case does not perturb the earlier records.
    for idx in range(count):
        case_rng = random.Random(master.randrange(1, 2**63))
        profile = PROFILES[idx % len(PROFILES)]
        months_available = 1 + (idx % 6)
        base_income = round(case_rng.uniform(9500, 48000), 2)
        emi_ratio = case_rng.choice([0.0, 0.0, 0.05, 0.08, 0.12, 0.16])
        emi = round(base_income * emi_ratio, 2)
        start_month = (idx * 2) % 12 + 1
        start_year = 2026
        monthly_targets: list[float] = []
        month_transactions: list[dict[str, Any]] = []
        for m_idx in range(months_available):
            year, month = _add_month(start_year, start_month, m_idx)
            if profile == "tailor_home_business" and m_idx == months_available - 1 and months_available >= 4:
                seasonal_factor = 1.25
            elif profile == "seasonal_labour":
                seasonal_factor = case_rng.uniform(0.72, 1.28)
            elif profile == "commission_sales":
                seasonal_factor = case_rng.uniform(0.68, 1.32)
            elif profile == "delivery_partner":
                seasonal_factor = case_rng.uniform(0.88, 1.12)
            else:
                seasonal_factor = case_rng.uniform(0.92, 1.08)
            target = round(base_income * seasonal_factor, 2)
            monthly_targets.append(target)
            month_transactions.extend(_month_transactions(profile, target, emi, year, month, case_rng, idx + 1))

        case_id = f"PF{idx + 1:03d}"
        true_income = round(sum(monthly_targets) / len(monthly_targets), 2)
        case = {
            "case_id": case_id,
            "months_available": months_available,
            "transactions": month_transactions,
            "truth": {
                "true_monthly_income": true_income,
                "existing_emi": emi,
            },
        }
        cases.append(case)
        profile_map[case_id] = profile
    return cases, profile_map


def write_cases(path: str | Path, count: int = 100, seed: int = 20261222,
                manifest_path: str | Path | None = None) -> list[dict[str, Any]]:
    cases, profile_map = generate_cases(count=count, seed=seed)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        for case in cases:
            stream.write(json.dumps(case, ensure_ascii=False, separators=(",", ":")) + "\n")
    if manifest_path:
        Path(manifest_path).write_text(json.dumps({"seed": seed, "profiles": profile_map}, indent=2), encoding="utf-8")
    return cases


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate deterministic PS-01 synthetic cases")
    parser.add_argument("--output", default="testcases/cases.jsonl")
    parser.add_argument("--count", type=int, default=100)
    parser.add_argument("--seed", type=int, default=20261222)
    parser.add_argument("--manifest", default="testcases/generation_manifest.json")
    args = parser.parse_args()
    cases = write_cases(args.output, args.count, args.seed, args.manifest)
    print(f"Generated {len(cases)} cases at {args.output}")


if __name__ == "__main__":
    main()
