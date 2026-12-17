import os

import streamlit as st

from gif_builder import TooLargeError, build_gif, get_preview_image, load_image_paths, natural_sort_key

# 公開版（Cloud Run）では GIF_CREATOR_HOSTED=1 にする。サーバー上のフォルダを読ませず、
# アップロードだけにする。メモリを使い切らないよう、出力と入力の大きさにも上限を付ける
HOSTED = os.environ.get("GIF_CREATOR_HOSTED") == "1"
# 出力の「1 コマのピクセル数 × 枚数」。480×270 px なら 770 枚ほど
MAX_TOTAL_PIXELS = 100_000_000 if HOSTED else None
# 入力 1 枚あたり。8K（7680×4320）より少し大きい程度まで
MAX_IMAGE_PIXELS = 40_000_000 if HOSTED else None

st.set_page_config(page_title="GIF Creator", page_icon="🎞️")

st.title("🎞️ 画像 → アニメGIF 作成ツール")
st.caption("複数の静止画をファイル名順に並べて、パラパラ漫画のようなアニメーションGIFを作ります。")

UPLOAD_MODE = "ブラウザアップロード"
FOLDER_MODE = "フォルダパス指定(大量枚数向け)"

if HOSTED:
    input_mode = UPLOAD_MODE
    st.caption(
        "公開版では画像のアップロードだけを受け付けます。"
        "大量の枚数を扱うときは、手元で動かしてフォルダを指定してください。"
    )
else:
    input_mode = st.radio(
        "画像の入力方法",
        [FOLDER_MODE, UPLOAD_MODE],
        horizontal=True,
    )

sources = []

if input_mode == FOLDER_MODE:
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

    preview = get_preview_image(sources[0], max_image_pixels=MAX_IMAGE_PIXELS)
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

        try:
            gif_buffer, skipped = build_gif(
                sources,
                duration_ms=duration_ms,
                loop=int(loop_count),
                resize_width=resize_width,
                progress_callback=on_progress,
                max_total_pixels=MAX_TOTAL_PIXELS,
                max_image_pixels=MAX_IMAGE_PIXELS,
            )
        except TooLargeError as e:
            gif_buffer, skipped = None, []
            too_large = str(e)
        else:
            too_large = None
        progress_bar.empty()
        status_text.empty()

        if too_large:
            st.error(too_large)
        elif gif_buffer is None:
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
elif HOSTED:
    st.info("画像をアップロードしてください。")
else:
    st.info("画像フォルダのパスを入力するか、画像をアップロードしてください。")
