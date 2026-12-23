"""Strict parser for the organiser's PS-01 JSONL format.

The parser intentionally does not expose the optional `truth` block to the
estimator. It uses only Python's standard library.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Iterable

ALLOWED_MODES = {"UPI", "CASH", "NEFT", "IMPS", "ATM", "CARD", "OTHER"}
CASE_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,40}$")


@dataclass(frozen=True)
class Transaction:
    date: date
    amount: Decimal
    direction: str
    mode: str
    narration: str

    @property
    def month(self) -> str:
        return self.date.strftime("%Y-%m")


@dataclass(frozen=True)
class Case:
    case_id: str
    months_available: int
    transactions: tuple[Transaction, ...]

    @property
    def monthly_transactions(self) -> dict[str, tuple[Transaction, ...]]:
        grouped: dict[str, list[Transaction]] = {}
        for txn in self.transactions:
            grouped.setdefault(txn.month, []).append(txn)
        return {key: tuple(value) for key, value in sorted(grouped.items())}

    @property
    def is_partial_window(self) -> bool:
        """Conservative proxy for truncated first/last calendar months.

        The organiser schema has no explicit coverage dates. A case is flagged
        partial when its first observed transaction starts after day 5 or its
        last observed transaction ends before day 25.
        """
        if not self.transactions:
            return True
        first = self.transactions[0].date
        last = self.transactions[-1].date
        return first.day > 5 or last.day < 25


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def parse_case_object(obj: object, line_no: int = 0) -> Case:
    prefix = f"line {line_no}: " if line_no else ""
    _require(isinstance(obj, dict), prefix + "each JSONL record must be an object")
    case_id = obj.get("case_id")
    _require(isinstance(case_id, str) and CASE_ID_RE.fullmatch(case_id) is not None,
             prefix + "case_id must contain 1-40 letters, digits, '-' or '_'")
    months = obj.get("months_available")
    _require(isinstance(months, int) and not isinstance(months, bool) and 1 <= months <= 6,
             prefix + "months_available must be an integer from 1 to 6")
    raw_txns = obj.get("transactions")
    _require(isinstance(raw_txns, list) and len(raw_txns) > 0,
             prefix + "transactions must be a non-empty list")

    txns: list[Transaction] = []
    for index, raw in enumerate(raw_txns, 1):
        where = f"{prefix}transaction {index}: "
        _require(isinstance(raw, dict), where + "must be an object")
        try:
            txn_date = date.fromisoformat(raw.get("date", ""))
        except (TypeError, ValueError):
            raise ValueError(where + "date must be ISO YYYY-MM-DD")
        amount_raw = raw.get("amount")
        _require(isinstance(amount_raw, (int, float, str, Decimal)) and not isinstance(amount_raw, bool),
                 where + "amount must be numeric")
        try:
            amount = Decimal(str(amount_raw))
        except (InvalidOperation, ValueError):
            raise ValueError(where + "amount must be numeric")
        _require(amount.is_finite() and amount > 0 and amount == amount.quantize(Decimal("0.01")),
                 where + "amount must be positive with at most two decimal places")
        direction = raw.get("direction")
        _require(direction in {"credit", "debit"}, where + "direction must be credit or debit")
        mode = raw.get("mode")
        _require(mode in ALLOWED_MODES, where + "mode is not in the PS-01 allowed set")
        narration = raw.get("narration")
        _require(isinstance(narration, str), where + "narration must be text")
        txns.append(Transaction(txn_date, amount, direction, mode, narration))

    txns.sort(key=lambda t: (t.date, t.direction, t.amount, t.narration, t.mode))
    distinct_months = sorted({t.month for t in txns})
    _require(len(distinct_months) == months,
             prefix + f"months_available is {months}, but transactions cover {len(distinct_months)} months")
    by_month: dict[str, int] = {}
    for txn in txns:
        by_month[txn.month] = by_month.get(txn.month, 0) + 1
    thin_months = [m for m, count in by_month.items() if count < 15]
    _require(not thin_months, prefix + "each calendar month needs at least 15 transactions")

    # Do not copy truth, labels, profile names or any other optional metadata.
    return Case(case_id=case_id, months_available=months, transactions=tuple(txns))


def parse_jsonl(path: str | Path) -> list[Case]:
    cases: list[Case] = []
    seen: set[str] = set()
    with open(path, "r", encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"line {line_no}: invalid JSON: {exc}") from exc
            case = parse_case_object(obj, line_no)
            if case.case_id in seen:
                raise ValueError(f"line {line_no}: duplicate case_id {case.case_id!r}")
            seen.add(case.case_id)
            cases.append(case)
    if not cases:
        raise ValueError("input file contains no cases")
    return cases
