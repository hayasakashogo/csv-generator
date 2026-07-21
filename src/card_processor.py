from __future__ import annotations
import calendar
import datetime
import pandas as pd

from .rule_engine import match_rule
from .yayoi_formatter import format_row


def _month_end(year: int, month: int) -> datetime.date:
    return datetime.date(year, month, calendar.monthrange(year, month)[1])


def _shift_month(date: datetime.date, offset: int) -> tuple[int, int]:
    total = date.month + offset
    year = date.year + (total - 1) // 12
    month = (total - 1) % 12 + 1
    return year, month


def process(path: str, config: dict, rules: list[dict]) -> list[list[str]]:
    col = config["card_columns"]

    for enc in ("cp932", "utf-8-sig", "utf-8"):
        try:
            df = pd.read_csv(path, encoding=enc, header=None, skiprows=1, dtype=str)
            break
        except (UnicodeDecodeError, Exception):
            continue
    else:
        raise ValueError(f"CSVを読み込めません: {path}")

    rows = []
    for _, r in df.iterrows():
        date_str = str(r.iloc[col["date"]]).strip()
        if not date_str or date_str == "nan":
            continue

        try:
            use_date = datetime.datetime.strptime(date_str, "%Y/%m/%d").date()
        except ValueError:
            continue

        desc = str(r.iloc[col["description"]]).strip()
        try:
            amount = int(str(r.iloc[col["amount"]]).replace(",", "").strip())
        except (ValueError, IndexError):
            continue

        rule = match_rule(desc, rules)
        debit = rule["debit_account"]
        tax = rule["tax"]

        if debit.startswith("!"):
            print(f"[要確認] {use_date} {desc} ¥{amount:,}")

        rule_memo = rule.get("memo")
        split = rule.get("split_months")
        if split:
            per = amount // split
            remainder = amount % split
            for i in range(split, 0, -1):
                y, m = _shift_month(use_date, -i)
                expense_date = _month_end(y, m)
                a = per + (remainder if i == 1 else 0)
                if rule_memo:
                    entry_memo = f"{expense_date.year}年{expense_date.month}月分{rule_memo}（月割）"
                else:
                    entry_memo = f"{desc}（{split}ヶ月割）"
                rows.append(format_row(expense_date, debit, tax, a, "事業主借", "対象外", entry_memo))
        else:
            offset = rule.get("month_offset", 0)
            y, m = _shift_month(use_date, offset)
            if rule.get("expense_day") == "end":
                expense_date = _month_end(y, m)
            else:
                expense_date = use_date
            if rule_memo:
                entry_memo = f"{expense_date.year}年{expense_date.month}月分{rule_memo}"
            else:
                entry_memo = desc
            rows.append(format_row(expense_date, debit, tax, amount, "事業主借", "対象外", entry_memo))

    return rows
