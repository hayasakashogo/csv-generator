# csv-generator

三井住友カード（Vpass）とゆうちょ銀行の明細CSVから、やよいの青色申告オンライン用の仕訳CSVを自動生成するツール。

## セットアップ

```bash
pip3 install pandas pyyaml
```

## 使い方

### 1. 明細CSVを配置

| ファイル | ダウンロード元 | 命名規則 |
|---------|-------------|---------|
| 三井住友カード明細 | Vpass | `input/card_YYYYMM.csv` |
| ゆうちょ銀行明細 | ゆうちょダイレクト | `input/bank_YYYYMM.csv` |

例：2026年7月分なら `input/card_202607.csv`、`input/bank_202607.csv`

### 2. ドライランで確認

```bash
python3 main.py --month 2026-07 --dry-run
```

`[要確認]` と表示された行は勘定科目が未定義のため、`rules.yaml` にルールを追加してください。

### 3. CSV生成

```bash
python3 main.py --month 2026-07
```

`output/yayoi_202607.csv` が生成されます。やよいの「仕訳日記帳」→「インポート」から取り込んでください。

### オプション

```bash
python3 main.py --month 2026-07 --only card   # カード明細のみ
python3 main.py --month 2026-07 --only bank   # 銀行明細のみ
python3 main.py --month 2026-07 --only fixed  # 固定仕訳のみ
```

## 仕訳方式

三井住友カードの引き落とし先がプライベート口座のため、**事業主貸方式**を採用。

| 取引 | 借方 | 貸方 |
|------|------|------|
| カード利用 | 費用科目 | 事業主貸 |
| 銀行入出金 | ルール判定 | ルール判定 |
| 固定仕訳 | 設定科目 | 設定科目 |

### 費用計上タイミング

| 費目 | 仕訳日付 | 例（7月明細） |
|------|---------|------------|
| 電気・ガス・携帯 | 前月末 | 6月30日 |
| 水道 | 前々月末・前月末（2ヶ月按分） | 5月31日 + 6月30日 |
| Claude・WiFi | 当月末 | 7月31日 |
| その他 | カード利用日 | 7月15日 |

## カスタマイズ

### 勘定科目ルールを追加する（rules.yaml）

```yaml
card_rules:
  - keywords: ["店名キーワード"]
    debit_account: "消耗品費"
    tax: "課対仕入10%"
```

キーワードは部分一致・大文字小文字を区別しません。リスト内のいずれかにマッチした場合に適用されます。ルールは上から順に評価され、最初にマッチしたものが使われます。

### 固定仕訳を変更する（rules.yaml）

```yaml
fixed_entries:
  - name: "家賃前払"
    day: 27
    debit_account: "前払金"
    credit_account: "事業主貸"
    amount: 137020
    tax: "対象外"
    memo: "家賃前払（エポスカード）"
```

## ファイル構成

```
csv-generator/
├── main.py          # エントリーポイント
├── config.yaml      # CSV列定義
├── rules.yaml       # 仕訳ルール・固定仕訳
├── input/           # 明細CSVを置く
└── output/          # 生成した仕訳CSVが出力される
```
