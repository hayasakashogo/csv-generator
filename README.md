# csv-generator

三井住友カード（Vpass）とゆうちょ銀行の明細CSVから、やよいの青色申告オンライン用の仕訳CSVを自動生成するツール。

## セットアップ

```bash
pip3 install pandas pyyaml fastapi uvicorn python-multipart
cd frontend && npm install && npm run build
```

## 使い方

### Web UI（推奨）

```bash
python3 start.py
```

ブラウザで `http://localhost:8000` を開き、月を選択してCSVをドラッグ＆ドロップ → 仕訳を確認 → ダウンロード。

#### やよいへの取込手順

1. 「カード用CSV」「銀行用CSV」を別々にダウンロード
2. やよいの青色申告オンライン → **スマート取引取込** でCSVを取り込む
3. 取引手段（勘定科目）を設定する

| CSVファイル | 取引手段 |
|------------|---------|
| `smart_card_YYYYMM.csv` | 事業主借 |
| `smart_bank_YYYYMM.csv` | 普通預金 |

> 固定仕訳（売上計上・家賃振替）はCSVに含まれないため、弥生側で手動入力が必要です。

### CLI

#### 1. 明細CSVを配置

| ファイル | ダウンロード元 | 命名規則 |
|---------|-------------|---------|
| 三井住友カード明細 | Vpass | `input/card_YYYYMM.csv` |
| ゆうちょ銀行明細 | ゆうちょダイレクト | `input/bank_YYYYMM.csv` |

例：2026年7月分なら `input/card_202607.csv`、`input/bank_202607.csv`

#### 2. ドライランで確認

```bash
python3 main.py --month 2026-07 --dry-run
```

#### 3. CSV生成

```bash
python3 main.py --month 2026-07
```

`output/yayoi_202607.csv` が生成されます（参照用）。やよいへの取込は Web UI のダウンロード機能を使用してください。

#### オプション

```bash
python3 main.py --month 2026-07 --only card   # カード明細のみ
python3 main.py --month 2026-07 --only bank   # 銀行明細のみ
python3 main.py --month 2026-07 --only fixed  # 固定仕訳のみ
```

## 仕訳方式

三井住友カード（事業用）の引き落とし先がプライベート口座のため、**事業主借方式**を採用（プライベート口座から事業費用が引き落とされる＝事業主が立替）。免税事業者のため税区分は出力に含まれない。

| 取引 | 借方 | 貸方 |
|------|------|------|
| カード利用（費用） | 費用科目 | 事業主借 |
| 銀行振込入金（売掛金回収） | 普通預金 | 売掛金 |
| 銀行振込入金（源泉分） | 受取報酬の源泉徴収税 | 売掛金 |
| 固定・売上計上（前月末） | 売掛金 | 売上高 |
| 固定・家賃前払（銀行から） | 前払金 | 普通預金 |
| 固定・家賃費用計上（1日） | 地代家賃 | 前払金 |

### 費用計上タイミング（カード明細）

| 費目 | 仕訳日付 | 例（7月明細） |
|------|---------|------------|
| 電気・ガス・携帯 | 前月末 | 6月30日 |
| 水道 | 前々月末・前月末（2ヶ月按分） | 5月31日 + 6月30日 |
| Claude・WiFi | 当月末 | 7月31日 |
| その他 | カード利用日 | 7月15日 |

## カスタマイズ（rules.yaml）

### キーワードマッチング

- **部分一致**（デフォルト）: `"東京電力"` → 「東京電力ほか」にもマッチ
- **トークン完全一致**: `"=カード"` → スペース区切り単語として完全一致（「三井住友カード」にはマッチしない）
- **デフォルト**: `"*"` → 何にでもマッチ（最後のルールに配置）
- 大文字小文字・半角全角を区別しない

### 摘要フォーマット

`memo` フィールドを指定すると `YYYY年MM月分{memo}` 形式で出力される。

```yaml
- keywords: ["東京電力", "電力"]
  debit_account: "水道光熱費"
  tax: "課対仕入10%"
  month_offset: -1
  expense_day: "end"
  memo: "電気代"          # → "2026年6月分電気代"
```

`memo` を省略すると CSV の生データ（店名・取引先名）がそのまま入る。

### 固定仕訳

```yaml
fixed_entries:
  - name: "売上計上"
    day: "end"
    month_offset: -1          # 前月末に計上
    debit_account: "売掛金"
    credit_account: "売上高"
    amount: 671000
    debit_tax: "対象外"
    credit_tax: "対象外"
    memo: "売上"              # → "2026年6月分売上"
```

## ファイル構成

```
csv-generator/
├── main.py               # CLIエントリーポイント
├── start.py              # Web UI起動
├── api.py                # FastAPI バックエンド
├── config.yaml           # CSV列定義
├── rules.yaml            # 仕訳ルール・固定仕訳
├── input/                # 明細CSVを置く
├── output/               # 生成したCSVが出力される
├── src/
│   ├── rule_engine.py    # キーワードマッチング
│   ├── card_processor.py # カード明細処理
│   ├── bank_processor.py # 銀行明細処理
│   ├── fixed_entries.py  # 固定仕訳生成
│   ├── yayoi_formatter.py  # 17列仕訳形式（内部処理用）
│   └── smart_formatter.py  # スマート取引取込7列形式（ダウンロード出力用）
└── frontend/             # React SPA
```
