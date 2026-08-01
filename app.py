import io
import re
from pathlib import Path

import streamlit as st
from PIL import Image

st.set_page_config(page_title="GIF Creator", page_icon="🎞️")

SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".webp", ".gif"}


def natural_sort_key(name):
    """img2 が img10 より前に来るよう、数字部分を数値として比較するソートキー。"""
    return [int(chunk) if chunk.isdigit() else chunk.lower() for chunk in re.split(r"(\d+)", name)]


def load_image_paths(folder_path):
    folder = Path(folder_path)
    if not folder.is_dir():
        return []
    paths = [p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS]
    paths.sort(key=lambda p: natural_sort_key(p.name))
    return paths


def get_preview_image(src):
    try:
        img = Image.open(src)
        img.load()
    except Exception:
        return None
    finally:
        if hasattr(src, "seek"):
            src.seek(0)
    return img


def build_gif(sources, duration_ms, loop, resize_width, progress_callback=None):
    frames = []
    skipped = []
    target_size = None
    total = len(sources)

    for i, src in enumerate(sources):
        try:
            img = Image.open(src)
            img.load()
        except Exception:
            skipped.append(src.name)
        else:
            img = img.convert("RGB")
            if target_size is None:
                ratio = resize_width / img.width
                target_size = (resize_width, max(1, round(img.height * ratio)))
            if img.size != target_size:
                img = img.resize(target_size, Image.LANCZOS)
            frames.append(img)
        if progress_callback:
            progress_callback(i + 1, total)

    if not frames:
        return None, skipped

    buffer = io.BytesIO()
    frames[0].save(
        buffer,
        format="GIF",
        save_all=True,
        append_images=frames[1:],
        duration=duration_ms,
        loop=loop,
        optimize=True,
    )
    buffer.seek(0)
    return buffer, skipped


st.title("🎞️ 画像 → アニメGIF 作成ツール")
st.caption("複数の静止画をファイル名順に並べて、パラパラ漫画のようなアニメーションGIFを作ります。")

input_mode = st.radio(
    "画像の入力方法",
    ["フォルダパス指定(大量枚数向け)", "ブラウザアップロード"],
    horizontal=True,
)

sources = []

if input_mode == "フォルダパス指定(大量枚数向け)":
    folder_path = st.text_input("画像フォルダのパス", placeholder="/path/to/images")
    if folder_path:
        sources = load_image_paths(folder_path)
        if not sources:
            st.error(
                "指定フォルダに対応する画像が見つかりませんでした。"
                "パスと拡張子(png/jpg/jpeg/bmp/webp/gif)を確認してください。"
            )
else:
    uploaded_files = st.file_uploader(
        "画像ファイルを選択(複数選択可)",
        type=["png", "jpg", "jpeg", "bmp", "webp", "gif"],
        accept_multiple_files=True,
    )
    if uploaded_files:
        sources = sorted(uploaded_files, key=lambda f: natural_sort_key(f.name))

if sources:
    st.success(f"{len(sources)} 枚の画像を検出しました(ファイル名の自然順で並び替え済み)。")

    with st.expander("ファイル一覧を確認"):
        names = [s.name for s in sources[:50]]
        st.write(names)
        if len(sources) > 50:
            st.caption(f"...ほか {len(sources) - 50} 件")

    preview = get_preview_image(sources[0])
    if preview is not None:
        st.image(preview, caption="先頭フレームのプレビュー", width=240)

    col1, col2, col3 = st.columns(3)
    with col1:
        duration_ms = st.slider("1コマの表示時間(ms)", min_value=20, max_value=2000, value=100, step=10)
    with col2:
        loop_count = st.number_input("ループ回数(0=無限)", min_value=0, max_value=100, value=0, step=1)
    with col3:
        resize_width = st.slider("出力幅(px)", min_value=50, max_value=1920, value=480, step=10)
    st.caption("出力幅は先頭画像の縦横比に合わせて全フレームに適用されます(縦横比が異なる画像は変形されます)。")

    if len(sources) > 500:
        st.info(f"{len(sources)} 枚と枚数が多いため、生成に数分かかる場合があります。")

    if st.button("GIFを作成", type="primary"):
        progress_bar = st.progress(0.0)
        status_text = st.empty()

        def on_progress(done, total):
            progress_bar.progress(done / total)
            status_text.text(f"処理中... {done}/{total}")

        gif_buffer, skipped = build_gif(
            sources,
            duration_ms=duration_ms,
            loop=int(loop_count),
            resize_width=resize_width,
            progress_callback=on_progress,
        )
        progress_bar.empty()
        status_text.empty()

        if gif_buffer is None:
            st.error("有効な画像を読み込めませんでした。")
        else:
            gif_bytes = gif_buffer.getvalue()
            if skipped:
                shown = ", ".join(skipped[:10])
                more = "..." if len(skipped) > 10 else ""
                st.warning(f"{len(skipped)} 枚のファイルを読み込めずスキップしました: {shown}{more}")
            st.image(gif_bytes, caption="生成されたGIF")
            st.download_button(
                "GIFをダウンロード",
                data=gif_bytes,
                file_name="output.gif",
                mime="image/gif",
            )
else:
    st.info("画像フォルダのパスを入力するか、画像をアップロードしてください。")
