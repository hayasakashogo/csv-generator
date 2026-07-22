from __future__ import annotations


def to_smart_row(row: dict) -> list[str] | None:
    """仕訳データをスマート取引取込の7列形式に変換。普通預金に関係しない行はNoneを返す。"""
    date = row["date"]
    amount = str(row["amount"])
    memo = row["memo"][:80]
    debit = row.get("debit_account", "")
    credit = row.get("credit_account", "")

    if debit == "普通預金":
        return [date, amount, "0", memo, "", "", ""]
    elif credit == "普通預金":
        return [date, "0", amount, memo, "", "", ""]
    elif credit == "事業主借":
        return [date, "0", amount, memo, "", "", ""]
    return None
