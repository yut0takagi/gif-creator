# 公開版（Cloud Run）のイメージ。GIF_CREATOR_HOSTED=1 で、フォルダ指定を出さずアップロードだけにする
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PORT=8080 \
    GIF_CREATOR_HOSTED=1 \
    STREAMLIT_SERVER_HEADLESS=true \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false \
    STREAMLIT_SERVER_FILE_WATCHER_TYPE=none \
    # 右上の「Deploy」など、開発者向けのメニューを出さない
    STREAMLIT_CLIENT_TOOLBAR_MODE=viewer \
    # 1 ファイルあたりの上限（MB）。Cloud Run は 1 リクエスト 32MiB までしか受けない
    STREAMLIT_SERVER_MAX_UPLOAD_SIZE=25

WORKDIR /app

COPY requirements.txt ./
RUN pip install -r requirements.txt

COPY app.py gif_builder.py ./

RUN useradd --create-home --uid 10001 appuser
USER appuser

EXPOSE 8080

# Cloud Run が $PORT を渡す。手元の docker run では 8080
CMD ["sh", "-c", "exec streamlit run app.py --server.port=${PORT} --server.address=0.0.0.0"]
