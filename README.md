# 自動採点システム

プログラミング課題の自動採点システムです。学生のC言語プログラムのコンパイル・実行・採点からレポート分析・Excel出力までを一括で処理します。

## 主な機能

- **自動採点**: コンパイル → 実行 → 期待出力との比較を自動化
- **Excel出力**: 採点結果・レポート分析をExcelファイルに出力
- **レポート分析**: PDFレポートのページ数カウント、キーワード出現回数の集計

## 実行環境

- Python 3.8以上
- gcc (C言語コンパイラ)

## セットアップと実行方法

```bash
# 1. venv作成 & 有効化
python3 -m venv venv
source venv/bin/activate

# 2. 依存パッケージのインストール
pip install -r requirements.txt

# 3. 設定ファイルの準備（初回のみ）
cp src/utils/config_template.py src/utils/config.py

# 4. config.py を編集（CHAP_NUM, EX_NUMS 等を設定）

# 5. 採点の実行
python main.py
```

## ディレクトリ構造

```
.
├── main.py                      # エントリポイント
├── requirements.txt
├── src/                         # ソースコード
│   ├── utils/
│   │   ├── config_template.py   # 設定テンプレート（→ config.py にコピー）
│   │   ├── config.py            # 設定ファイル（git管理外）
│   │   ├── utils.py             # ユーティリティ関数
│   │   └── scoring.py           # 採点ロジック
│   ├── core/                    # コンパイル・実行・採点
│   ├── io/                      # ファイル操作
│   ├── analysis/                # レポート分析
│   └── export/                  # Excel出力
└── scoring/                     # 採点データ（DIR_PATHのデフォルト）
    ├── chap00/                  # チュートリアル（サンプルデータ付き）
    ├── chap01/ ~ chap12/        # 各章の採点データ
    │   ├── data/
    │   │   ├── input/
    │   │   │   └── answer_chapXX.json  # テストケース定義
    │   │   └── output/                 # 採点結果出力先（自動生成）
    │   └── program/
    │       ├── ex01/, ex02/, ...        # 学生の提出コード (.c)
    │       └── report/                 # 学生のPDFレポート
    └── ...
```

## 採点の流れ

1. **設定**: `src/utils/config.py` で対象の章番号・演習番号を指定
2. **データ配置**:
   - `scoring/chap{XX}/data/input/answer_chap{XX}.json` にテストケースを定義
   - `scoring/chap{XX}/program/ex{XX}/` に学生の提出コード（.cファイル）を配置
3. **実行**: `python main.py`
4. **結果確認**: `scoring/chap{XX}/data/output/` に採点結果が出力される

## 設定ファイル (`src/utils/config.py`)

`src/utils/config_template.py` をコピーして作成します。主な設定項目は以下の通りです。

### 基本設定

| 設定項目 | 説明 | 例 |
|---|---|---|
| `CHAP_NUM` | 採点対象の章番号 | `"05"` |
| `EX_NUMS` | 演習番号リスト | `["01", "02", "03"]` |
| `CASE_NUMS` | テストケース番号（空=全実行） | `["1", "2"]` |
| `DIR_PATH` | 採点データのルートディレクトリ | `'scoring'`（デフォルト） |

### 実行モード

| 設定項目 | 説明 |
|---|---|
| `IS_COMPILE` | コンパイルを実行するか |
| `IS_RUN` | プログラムを実行するか |
| `IS_SCORING` | 採点を実行するか |
| `IS_SAVE_SCORING` | 採点結果をJSONに保存するか |
| `IS_ANALYZE_REPORT` | レポート定量分析を実行するか |
| `IS_UPDATE_REPORT_DATA` | Excel出力を実行するか |

### よく使う設定パターン

```python
# 全て実行（初回）
IS_COMPILE = True
IS_RUN = True
IS_SCORING = True

# 採点だけやり直し（コンパイル・実行済み）
IS_COMPILE = False
IS_RUN = False
IS_SCORING = True

# レポート分析 + Excel出力のみ
IS_COMPILE = False
IS_RUN = False
IS_SCORING = False
IS_ANALYZE_REPORT = True
IS_UPDATE_REPORT_DATA = True
```

## チュートリアル (chap00)

`scoring/chap00/` にサンプルデータが用意されています。初めて使う場合はこれで動作確認できます。

```python
# utils/config.py を以下のように設定
CHAP_NUM = "00"
EX_NUMS = ["01"]          # または ["01", "02", "03", "04"]
IS_COMPILE = True
IS_RUN = True
IS_SCORING = True
```

```bash
python main.py
```

4つの課題（Hello World、整数の和、階乗、配列の最大値）に対して、正解者2名・不正解者2名のサンプルが含まれており、正解率50%が期待される結果です。

## トラブルシューティング

| 症状 | 原因 | 対処 |
|---|---|---|
| `FileNotFoundError: answer_chapXX.json` | テストケース定義がない | `scoring/chap{XX}/data/input/` に配置 |
| `スキップ: scoring/chapXX/program/exXX が見つかりません` | 学生提出物がない | 該当ディレクトリに .c ファイルを配置 |
| `正解した学生: 0 / 0` | `EX_NUMS` が空 | config.py で演習番号を設定 |
| `gcc: command not found` | gcc未インストール | `sudo apt install gcc` |
| Excelが生成されない | `IS_UPDATE_REPORT_DATA = False` | `True` に変更 |
