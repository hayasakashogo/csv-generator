from __future__ import annotations
import calendar
import datetime

from .yayoi_formatter import format_row


def process(year: int, month: int, entries: list[dict]) -> list[list[str]]:
    rows = []
    for entry in entries:
        day = entry["day"]
        last_day = calendar.monthrange(year, month)[1]
        actual_day = min(day, last_day)
        txn_date = datetime.date(year, month, actual_day)
        rows.append(format_row(
            txn_date,
            entry["debit_account"],
            entry["tax"],
            entry["amount"],
            entry["credit_account"],
            "対象外",
            entry.get("memo", entry["name"]),
        ))
    return rows
