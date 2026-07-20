from __future__ import annotations
import datetime


def format_row(
    date: datetime.date,
    debit_account: str,
    debit_tax: str,
    amount: int,
    credit_account: str,
    credit_tax: str,
    memo: str,
) -> list[str]:
    """Return a single 17-column Yayoi import CSV row."""
    memo = memo[:30]
    return [
        "2000", "", "",
        date.strftime("%Y%m%d"),
        debit_account, "", "",
        debit_tax,
        str(amount), "",
        credit_account, "", "",
        credit_tax,
        str(amount), "",
        memo,
    ]
