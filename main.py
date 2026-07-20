from __future__ import annotations
import argparse
import csv
import os
import sys
import yaml

from src import card_processor, bank_processor, fixed_entries


def load_yaml(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def main() -> None:
    parser = argparse.ArgumentParser(description="やよい青色申告 仕訳CSV生成ツール")
    parser.add_argument("--month", required=True, help="対象年月 (例: 2026-07)")
    parser.add_argument(
        "--only",
        choices=["card", "bank", "fixed"],
        help="処理対象を絞る (省略時は全て処理)",
    )
    parser.add_argument("--dry-run", action="store_true", help="CSV出力せずコンソール表示のみ")
    args = parser.parse_args()

    try:
        year, month = map(int, args.month.split("-"))
    except ValueError:
        sys.exit("--month は YYYY-MM 形式で指定してください")

    base_dir = os.path.dirname(os.path.abspath(__file__))
    config = load_yaml(os.path.join(base_dir, "config.yaml"))
    rules = load_yaml(os.path.join(base_dir, "rules.yaml"))

    ym = f"{year}{month:02d}"
    rows: list[list[str]] = []

    if args.only in (None, "card"):
        card_path = os.path.join(base_dir, "input", f"card_{ym}.csv")
        if os.path.exists(card_path):
            card_rows = card_processor.process(card_path, config, rules["card_rules"])
            rows.extend(card_rows)
            print(f"カード明細: {len(card_rows)} 件")
        else:
            print(f"[スキップ] {card_path} が見つかりません")

    if args.only in (None, "bank"):
        bank_path = os.path.join(base_dir, "input", f"bank_{ym}.csv")
        if os.path.exists(bank_path):
            bank_rows = bank_processor.process(bank_path, config, rules["bank_rules"])
            rows.extend(bank_rows)
            print(f"銀行明細: {len(bank_rows)} 件")
        else:
            print(f"[スキップ] {bank_path} が見つかりません")

    if args.only in (None, "fixed"):
        fixed_rows = fixed_entries.process(year, month, rules["fixed_entries"])
        rows.extend(fixed_rows)
        print(f"固定仕訳: {len(fixed_rows)} 件")

    print(f"合計: {len(rows)} 件")

    if args.dry_run:
        print("\n--- ドライラン出力 ---")
        for row in rows:
            print(",".join(row))
        return

    out_dir = os.path.join(base_dir, "output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"yayoi_{ym}.csv")
    with open(out_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f, quoting=csv.QUOTE_ALL)
        for row in rows:
            writer.writerow(row)

    print(f"\n出力: {out_path}")


if __name__ == "__main__":
    main()
