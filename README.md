# GIF Creator

複数の静止画をファイル名順に並べて、アニメーションGIFを作成するStreamlitアプリです。

![Python](https://img.shields.io/badge/python-3.10+-blue)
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
- 外部API・外部通信は一切なし。画像は動かしているマシンの上だけで処理されます

## 必要環境

- Python 3.10以上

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

テストは次のとおりです。

```bash
./.venv/bin/pip install -r requirements-dev.txt
./.venv/bin/python -m pytest -q
```

1. 入力方式(フォルダパス指定 / ブラウザアップロード)を選択
2. 画像フォルダのパスを入力、または画像ファイルを複数選択
3. 検出された枚数とファイル一覧、先頭フレームのプレビューを確認
4. 表示時間・ループ回数・出力幅を調整
5. 「GIFを作成」→ プレビュー確認後、「GIFをダウンロード」

## 注意事項

- 出力GIFの全フレームは先頭画像の縦横比に合わせてリサイズされます。縦横比が異なる画像が混在していると変形して表示されます
- 数千枚規模の画像を扱う場合、生成に数分かかることがあります(進捗バーで状況を確認できます)

## 公開版（gif-creator.takachanman.com）

Cloud Run で動かしている版です。許可した IP からだけ開けます。手元で動かす場合と次の点が違います。

- 画像はアップロードだけで受け付けます。サーバー上のフォルダは読ませません（環境変数 `GIF_CREATOR_HOSTED=1`）
- アップロードは 1 ファイル 25MB までです。Cloud Run が 1 リクエスト 32MiB までしか受けないためです
- 出力の「1 コマのピクセル数 × 枚数」は 1 億ピクセルまでです（480×270 px なら 770 枚ほど）。入力 1 枚は 4,000 万ピクセルまでで、超える画像はスキップします
- アップロードした画像はメモリに持つので、合計は 1GB ほどまでにしてください。メモリは 2GiB です
- タブを開いている間はブラウザとサーバーがつながったままなので、その間は Cloud Run の料金がかかります

### デプロイ

`main` に入ると `.github/workflows/deploy.yml` がイメージを作り、`infra/` の Terraform で Cloud Run を差し替えます。
アカウント・イメージの置き場・LB は `takachanman-platform` が作ります（キーは `deploy.env` の `SERVICE`）。
リポジトリ変数 `DEPLOY_READY` が `true` になるまでは、デプロイは動きません。

手元でコンテナを試すときは次のとおりです。

```bash
docker build -t gif-creator .
docker run --rm -p 8080:8080 gif-creator   # http://localhost:8080
```

## ライセンス

[MIT License](LICENSE)
