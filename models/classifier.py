"""Auditable transaction classification using deterministic narration rules."""
from __future__ import annotations

from dataclasses import dataclass
import re

from .parser import Transaction


@dataclass(frozen=True)
class Classification:
    label: str
    reason: str
    confidence: str
    income_eligible: bool = False


REFUND_RE = re.compile(r"\b(refund|reversal|chargeback|returned|return of stock|supplier refund)\b", re.I)
LOAN_CREDIT_RE = re.compile(r"\b(loan|lending|disbursal|disbursement|credit line|cash advance)\b", re.I)
SELF_TRANSFER_RE = re.compile(r"\b(self transfer|own account|own a/c|transfer from self|transfer to self|internal transfer|sweep transfer)\b", re.I)
EMI_RE = re.compile(r"\b(emi|nach|ach\s*d-|loan repayment|loan instalment|loan installment|microfinance repayment)\b", re.I)

SALARY_RE = re.compile(r"\b(salary|payroll|staffing agency|monthly pay|salary credit|employer)\b", re.I)
GIG_RE = re.compile(r"\b(payout|delivery|rider|ride payout|weekend rides|platform earning|swiggy|zomato|uber|ola|rapido|food delivery)\b", re.I)
WAGE_RE = re.compile(r"\b(labour|labor|wages|daily wage|contractor|farm work|harvest work)\b", re.I)
COMMISSION_RE = re.compile(r"\b(commission|incentive|sales bonus|agent payout)\b", re.I)
BUSINESS_RE = re.compile(r"\b(qr sale|customer|stitching|tailor|tuition|repair|service payment|client payment|merchant sale|sales receipt|consulting fee|milk supply)\b", re.I)
CASH_DEPOSIT_RE = re.compile(r"\b(cash deposit|cash dep|branch deposit)\b", re.I)
BUSINESS_EXPENSE_RE = re.compile(r"\b(supplier|stock purchase|stock payment|wholesale|fabric|raw material|materials|inventory|distributor payment|vendor purchase)\b", re.I)


def classify(txn: Transaction) -> Classification:
    text = txn.narration.strip()
    if txn.direction == "credit":
        # Exclusions precede positive keywords: e.g. DISTRIBUTOR REFUND must not
        # be captured by a broad business/vendor rule.
        if REFUND_RE.search(text):
            return Classification("REFUND_OR_REVERSAL", "Refunds and reversals return previously paid money; they are not new earnings.", "high")
        if LOAN_CREDIT_RE.search(text):
            return Classification("LOAN_OR_CREDIT_PROCEEDS", "Borrowed funds increase cash but do not create income.", "high")
        if SELF_TRANSFER_RE.search(text):
            return Classification("OWN_ACCOUNT_TRANSFER", "An internal transfer is movement of existing funds, not new income.", "high")
        if SALARY_RE.search(text):
            return Classification("SALARY", "Narration indicates employer or salary payment.", "high", True)
        if GIG_RE.search(text):
            return Classification("GIG_EARNING", "Narration indicates a platform, delivery or ride payout.", "medium", True)
        if COMMISSION_RE.search(text):
            return Classification("COMMISSION_EARNING", "Narration indicates commission or incentive earnings.", "medium", True)
        if WAGE_RE.search(text):
            return Classification("WAGE_EARNING", "Narration indicates labour or contractor wages.", "medium", True)
        if BUSINESS_RE.search(text):
            return Classification("BUSINESS_RECEIPT", "Narration indicates a customer, merchant or service receipt; gross receipts may not equal profit.", "medium", True)
        if CASH_DEPOSIT_RE.search(text):
            return Classification("CASH_DEPOSIT", "Cash deposit source is not identifiable from the statement alone.", "low", False)
        return Classification("UNCLASSIFIED_CREDIT", "Credit has no sufficiently clear earned-income signal; excluded to avoid treating every inflow as income.", "low", False)

    if EMI_RE.search(text):
        return Classification("EMI", "Narration explicitly indicates a loan instalment or automated loan debit.", "high")
    if BUSINESS_EXPENSE_RE.search(text):
        return Classification("BUSINESS_EXPENSE", "Narration indicates stock, supplier or operating input cost.", "medium")
    return Classification("PERSONAL_OR_OTHER_DEBIT", "Debit is not clearly identified as a loan instalment or business input cost.", "medium")
