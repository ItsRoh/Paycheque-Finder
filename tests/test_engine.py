import json
import tempfile
import unittest
from pathlib import Path

from models.classifier import classify
from models.estimator import estimate_case
from models.generator import generate_cases
from models.parser import parse_case_object, parse_jsonl


class ParserTests(unittest.TestCase):
    def test_truth_is_not_part_of_parsed_case(self):
        obj = {"case_id": "T1", "months_available": 1, "transactions": [
            {"date": f"2026-10-{day:02d}", "amount": 10.0, "direction": "debit", "mode": "UPI", "narration": "UPI/TEA STALL"}
            for day in range(1, 16)
        ], "truth": {"true_monthly_income": 1000, "existing_emi": 0}}
        parsed = parse_case_object(obj)
        self.assertFalse(hasattr(parsed, "truth"))
        self.assertEqual(len(parsed.transactions), 15)

    def test_generator_creates_valid_distinct_cases(self):
        cases, _ = generate_cases(100, 12345)
        ids = {c["case_id"] for c in cases}
        self.assertEqual(len(ids), 100)
        histories = {json.dumps(c["transactions"], sort_keys=True) for c in cases}
        self.assertEqual(len(histories), 100)
        for case in cases:
            self.assertEqual(len({t["date"][:7] for t in case["transactions"]}), case["months_available"])
            month_counts = {}
            credits = 0.0
            for t in case["transactions"]:
                month_counts[t["date"][:7]] = month_counts.get(t["date"][:7], 0) + 1
                if t["direction"] == "credit":
                    credits += t["amount"]
            self.assertTrue(all(v >= 15 for v in month_counts.values()))
            self.assertLessEqual(case["truth"]["true_monthly_income"] * case["months_available"], 1.5 * credits + 1e-6)

    def test_sample_cases_parse(self):
        sample = Path(__file__).resolve().parents[1] / "sample" / "cases.jsonl"
        if sample.exists():
            cases = parse_jsonl(sample)
            self.assertEqual(len(cases), 5)


class ClassificationTests(unittest.TestCase):
    def _txn(self, direction, narration, amount=1000, mode="UPI"):
        obj = {"case_id": "T1", "months_available": 1, "transactions": [
            {"date": f"2026-10-{day:02d}", "amount": 10.0, "direction": "debit", "mode": "UPI", "narration": "UPI/TEA STALL"}
            for day in range(1, 16)
        ]}
        obj["transactions"].append({"date": "2026-10-20", "amount": amount, "direction": direction, "mode": mode, "narration": narration})
        case = parse_case_object(obj)
        return case.transactions[-1]

    def test_loan_is_excluded(self):
        self.assertEqual(classify(self._txn("credit", "IMPS/APP LOAN/DISBURSEMENT")).label, "LOAN_OR_CREDIT_PROCEEDS")

    def test_refund_is_excluded_before_business_rule(self):
        self.assertEqual(classify(self._txn("credit", "NEFT/DISTRIBUTOR REFUND/stock return")).label, "REFUND_OR_REVERSAL")

    def test_salary_is_income(self):
        self.assertTrue(classify(self._txn("credit", "NEFT/STAFFING AGENCY/SALARY")).income_eligible)

    def test_emi_is_detected(self):
        self.assertEqual(classify(self._txn("debit", "ACH D- SMALL FINANCE LTD-EMI-005", mode="OTHER")).label, "EMI")


class EstimatorTests(unittest.TestCase):
    def test_estimator_is_deterministic_and_nonnegative(self):
        cases, _ = generate_cases(12, 91)
        for raw in cases:
            case = parse_case_object(raw)
            a = estimate_case(case)
            b = estimate_case(case)
            self.assertEqual(a.csv_values(), b.csv_values())
            self.assertGreaterEqual(a.income_lower_bound, 0)
            self.assertLessEqual(a.income_lower_bound, a.stable_monthly_income)
            self.assertGreaterEqual(a.max_emi, 0)


if __name__ == "__main__":
    unittest.main()
