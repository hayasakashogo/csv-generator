from __future__ import annotations
import datetime
import pandas as pd

from .rule_engine import match_rule, _normalize, _match_keyword
from .yayoi_formatter import format_row

# 売上高ルールを入金専用にするため、払出行ではこのアカウントを除外する
_INCOME_CREDIT_ACCOUNTS = {"売掛金"}


def _find_rule_for_withdrawal(text: str, rules: list[dict]) -> dict:
    """売上高ルールをスキップして払出行のルールを返す。"""
    text_norm = _normalize(text)
    for rule in rules:
        if rule.get("credit_account") in _INCOME_CREDIT_ACCOUNTS:
            continue
        for kw in rule["keywords"]:
            if _match_keyword(kw, text_norm):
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

        detail1 = str(r.get(bcol.get("detail1", "詳細１"), "")).strip()
        detail2 = str(r.get(bcol["detail2"], "")).strip()
        if detail1 == "nan":
            detail1 = ""
        if detail2 == "nan":
            detail2 = ""
        match_text = " ".join(x for x in [detail1, detail2] if x)
        memo = detail2 if detail2 else detail1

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
            rule = match_rule(match_text, rules)
            debit = rule["debit_account"]
            credit = rule.get("credit_account", "普通預金")
            tax_d = rule["tax"] if debit != "普通預金" else "対象外"
            tax_c = rule["tax"] if credit != "普通預金" else "対象外"
            if debit.startswith("!") or credit.startswith("!"):
                print(f"[要確認] {txn_date} 入金 {match_text} ¥{deposit:,}")
            rule_memo = rule.get("memo")
            if rule_memo:
                mo = rule.get("month_offset", 0)
                total = txn_date.month + mo
                my = txn_date.year + (total - 1) // 12
                mm = (total - 1) % 12 + 1
                entry_memo = f"{my}年{mm}月分{rule_memo}"
            else:
                entry_memo = memo
            wh_rate = rule.get("withholding_rate")
            if wh_rate:
                ct_rate = rule.get("consumption_tax_rate", 0.1)
                gross = round(deposit / (1 - wh_rate / (1 + ct_rate)))
                withholding = gross - deposit
                wh_acct = rule.get("withholding_account", "仮払源泉所得税")
                wh_memo_key = rule.get("withholding_memo")
                if wh_memo_key:
                    wh_entry_memo = f"{my}年{mm}月分{wh_memo_key}"
                else:
                    wh_entry_memo = entry_memo
                rows.append(format_row(txn_date, debit, tax_d, deposit, credit, tax_c, entry_memo))
                rows.append(format_row(txn_date, wh_acct, "対象外", withholding, credit, "対象外", wh_entry_memo))
            else:
                rows.append(format_row(txn_date, debit, tax_d, deposit, credit, tax_c, entry_memo))

        if withdrawal > 0:
            rule = _find_rule_for_withdrawal(match_text, rules)
            debit = rule["debit_account"]
            credit = rule.get("credit_account", "普通預金")
            tax_d = rule["tax"] if debit != "普通預金" else "対象外"
            tax_c = rule["tax"] if credit != "普通預金" else "対象外"
            if debit.startswith("!") or credit.startswith("!"):
                print(f"[要確認] {txn_date} 出金 {match_text} ¥{withdrawal:,}")
            rule_memo_w = rule.get("memo")
            if rule_memo_w:
                mo_w = rule.get("month_offset", 0)
                if mo_w != 0:
                    total_w = txn_date.month + mo_w
                    my_w = txn_date.year + (total_w - 1) // 12
                    mm_w = (total_w - 1) % 12 + 1
                    withdrawal_memo = f"{my_w}年{mm_w}月分{rule_memo_w}"
                else:
                    withdrawal_memo = rule_memo_w
            else:
                withdrawal_memo = memo
            rows.append(format_row(txn_date, debit, tax_d, withdrawal, credit, tax_c, withdrawal_memo))

    return rows
