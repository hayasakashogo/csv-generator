from __future__ import annotations
import argparse
import csv
import os
import sys
import yaml

from src import card_processor


def load_yaml(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def main() -> None:
    parser = argparse.ArgumentParser(description="やよい青色申告 仕訳CSV生成ツール")
    parser.add_argument("--month", required=True, help="対象年月 (例: 2026-07)")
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
    card_path = os.path.join(base_dir, "input", f"card_{ym}.csv")
    if not os.path.exists(card_path):
        sys.exit(f"{card_path} が見つかりません")
    rows = card_processor.process(card_path, config, rules["card_rules"])

    total = sum(int(r[8]) for r in rows if r[8])
    print(f"カード明細: {len(rows)} 件")
    print(f"合計金額: {total:,} 円")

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
