# textsift

テキストを絞り込んだり集計したりするコマンドラインツールです。

## インストール

```bash
pip install -e '.[dev]'
```

## 使い方

```bash
textsift filter -p "error" log.txt      # "error" を含む行だけ表示（-v で反転、-i で大文字小文字無視）
textsift dedup log.txt                  # 重複行を削除
textsift slice --start -10 log.txt      # 最後の10行を表示（--end, --step も使用可）
textsift stats --readability essay.txt  # 行数・単語数などの統計と読みやすさスコア
```

ファイル名を省略すると標準入力から読み込みます。

## テスト

```bash
python -m pytest
```
