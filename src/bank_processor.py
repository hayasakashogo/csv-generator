from __future__ import annotations
import datetime
import pandas as pd

from .rule_engine import match_rule
from .yayoi_formatter import format_row

# 売上高ルールを入金専用にするため、払出行ではこのアカウントを除外する
_INCOME_CREDIT_ACCOUNTS = {"売上高"}


def _find_rule_for_withdrawal(text: str, rules: list[dict]) -> dict:
    """売上高ルールをスキップして払出行のルールを返す。"""
    text_upper = text.upper()
    for rule in rules:
        if rule.get("credit_account") in _INCOME_CREDIT_ACCOUNTS:
            continue
        for kw in rule["keywords"]:
            if kw == "*" or kw.upper() in text_upper:
                return rule
    return rules[-1]


def process(path: str, config: dict, rules: list[dict]) -> list[list[str]]:
    bcol = config["bank_columns"]
    skip = config["bank"]["skip_header_rows"]

    for enc in ("cp932", "utf-8-sig", "utf-8"):
        try:
            df = pd.read_csv(path, encoding=enc, skiprows=skip, dtype=str)
            break
        except (UnicodeDecodeError, Exception):
            continue
    else:
        raise ValueError(f"CSVを読み込めません: {path}")

    rows = []
    for _, r in df.iterrows():
        date_str = str(r.get(bcol["date"], "")).strip()
        if not date_str or date_str == "nan":
            continue

        try:
            txn_date = datetime.datetime.strptime(date_str, "%Y%m%d").date()
        except ValueError:
            continue

        detail2 = str(r.get(bcol["detail2"], "")).strip()

        deposit_str = str(r.get(bcol["deposit"], "")).replace(",", "").strip()
        withdrawal_str = str(r.get(bcol["withdrawal"], "")).replace(",", "").strip()

        try:
            deposit = int(deposit_str) if deposit_str and deposit_str != "nan" else 0
        except ValueError:
            deposit = 0
        try:
            withdrawal = int(withdrawal_str) if withdrawal_str and withdrawal_str != "nan" else 0
        except ValueError:
            withdrawal = 0

        if deposit > 0:
            rule = match_rule(detail2, rules)
            debit = rule["debit_account"]
            credit = rule.get("credit_account", "普通預金")
            tax_d = rule["tax"] if debit != "普通預金" else "対象外"
            tax_c = rule["tax"] if credit != "普通預金" else "対象外"
            if debit.startswith("!") or credit.startswith("!"):
                print(f"[要確認] {txn_date} 入金 {detail2} ¥{deposit:,}")
            rows.append(format_row(txn_date, debit, tax_d, deposit, credit, tax_c, detail2))

        if withdrawal > 0:
            rule = _find_rule_for_withdrawal(detail2, rules)
            debit = rule["debit_account"]
            credit = rule.get("credit_account", "普通預金")
            tax_d = rule["tax"] if debit != "普通預金" else "対象外"
            tax_c = rule["tax"] if credit != "普通預金" else "対象外"
            if debit.startswith("!") or credit.startswith("!"):
                print(f"[要確認] {txn_date} 出金 {detail2} ¥{withdrawal:,}")
            rows.append(format_row(txn_date, debit, tax_d, withdrawal, credit, tax_c, detail2))

    return rows
