# GIF Creator

複数の静止画をファイル名順に並べて、アニメーションGIFを作成するStreamlitアプリです。

![Python](https://img.shields.io/badge/python-3.9+-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## 特徴

- **2つの入力方式**
  - フォルダパス指定 — 数千枚規模の画像でもブラウザに負荷をかけずに読み込めます
  - ブラウザアップロード — 少数の画像を手軽にドラッグ&ドロップ
- **自然順ソート** — `frame2.png` が `frame10.png` より前に来るよう、ファイル名の数字部分を数値として比較して自動的に並び替えます
- **調整可能なパラメータ**
  - 1コマの表示時間(ms)
  - ループ回数(0 = 無限ループ)
  - 出力幅(px、先頭画像の縦横比を維持してリサイズ)
- **壊れた画像の自動スキップ** — 一部のファイルが読み込めなくても処理を継続し、スキップしたファイルを警告表示
- 外部API・外部通信は一切なし。すべてローカルで処理されます

## 必要環境

- Python 3.9以上

## セットアップ

```bash
git clone https://github.com/yut0takagi/gif-creator.git
cd gif-creator
python3 -m venv .venv
./.venv/bin/pip install -r requirements.txt
```

## 使い方

```bash
./.venv/bin/streamlit run app.py
```

ブラウザで `http://localhost:8501` が開きます。

1. 入力方式(フォルダパス指定 / ブラウザアップロード)を選択
2. 画像フォルダのパスを入力、または画像ファイルを複数選択
3. 検出された枚数とファイル一覧、先頭フレームのプレビューを確認
4. 表示時間・ループ回数・出力幅を調整
5. 「GIFを作成」→ プレビュー確認後、「GIFをダウンロード」

## 注意事項

- 出力GIFの全フレームは先頭画像の縦横比に合わせてリサイズされます。縦横比が異なる画像が混在していると変形して表示されます
- 数千枚規模の画像を扱う場合、生成に数分かかることがあります(進捗バーで状況を確認できます)

## ライセンス

[MIT License](LICENSE)
