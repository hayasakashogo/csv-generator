from __future__ import annotations
import calendar
import datetime

from .yayoi_formatter import format_row


def process(year: int, month: int, entries: list[dict]) -> list[list[str]]:
    rows = []
    for entry in entries:
        month_offset = entry.get("month_offset", 0)
        total_months = year * 12 + (month - 1) + month_offset
        t_year = total_months // 12
        t_month = total_months % 12 + 1
        last_day = calendar.monthrange(t_year, t_month)[1]
        day = entry["day"]
        actual_day = last_day if day == "end" else min(int(day), last_day)
        txn_date = datetime.date(t_year, t_month, actual_day)
        debit_tax = entry.get("debit_tax", entry.get("tax", "対象外"))
        credit_tax = entry.get("credit_tax", "対象外")
        memo_text = entry.get("memo", entry["name"])
        memo_formatted = f"{txn_date.year}年{txn_date.month}月分{memo_text}"
        rows.append(format_row(
            txn_date,
            entry["debit_account"],
            debit_tax,
            entry["amount"],
            entry["credit_account"],
            credit_tax,
            memo_formatted,
        ))
    return rows
