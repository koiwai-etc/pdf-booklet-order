pdf-reorder-for-booklet
=======================

2アップの両面印刷（短辺とじ）用にPDFページを並べ替えるシンプルなCLIツールです。4ページ単位で並べ替え、裁断後でも各半分のページが連続するようにします。

主な機能
--------
- 指定ページのみを抽出して並べ替え（`--pages`）
- 4の倍数に自動パディング（`--no-pad`で無効化可）
- 出力先ディレクトリ指定（デフォルト`./output`）
- 入力に合わせた空白ページサイズ自動調整

前提
----
- Python 3.x
- 依存: `pypdf`

インストール
------------
```bash
pip install pypdf
```

使い方
------
```bash
python reorder_pdf.py INPUT.pdf [--pages 1,12-17] [-o output_dir] [--no-pad]
```

- `--pages`: 抽出・並べ替え対象のページを1始まりで指定（例: `1,12-17`）。省略時は全ページ。
- `-o, --output-dir`: 出力ディレクトリ（デフォルト: `output`）。
- `--no-pad`: 4の倍数になるように空白ページを追加しない。

出力
----
- デフォルトで`output`ディレクトリに`<入力ファイル名>_<ページ指定>.pdf`として保存。
- ページ指定がない場合は `_all` が付きます。例: `document_all.pdf`

例
--
```bash
# ヘルプ
python reorder_pdf.py --help

# 全ページを並べ替えて出力
python reorder_pdf.py ../input.pdf
# 出力: output/input_all.pdf

# 部分ページだけ並べ替え
python reorder_pdf.py ../input.pdf --pages 62-116
# 出力: output/input_p62-116.pdf
python reorder_pdf.py ../input.pdf --pages 1,12-17
# 出力: output/input_p1_12-17.pdf
```

メモ
----
- `--no-pad`を付けない限り、4の倍数になるよう自動で空白ページを足します。
- 両面2アップ（横並び、短辺とじ）で印刷し、中央で裁断した後もページ順が自然になるよう並べ替えられます。
