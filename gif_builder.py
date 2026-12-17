"""画像の並べ替えと GIF の組み立て。Streamlit に依存しないので、テストから直接呼べる。"""

import io
import re
from pathlib import Path

from PIL import Image

SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".webp", ".gif"}


class TooLargeError(ValueError):
    """出力の総ピクセル数が上限を超える。公開版でメモリを使い切らないための上限。"""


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


def _open(src, max_image_pixels):
    """画像を開いて読み込む。max_image_pixels を超える画像は、展開する前に断る。"""
    img = Image.open(src)
    if max_image_pixels and img.width * img.height > max_image_pixels:
        raise ValueError("画像が大きすぎます")
    img.load()
    return img


def get_preview_image(src, max_image_pixels=None):
    try:
        return _open(src, max_image_pixels)
    except Exception:
        return None
    finally:
        if hasattr(src, "seek"):
            src.seek(0)


def build_gif(
    sources,
    duration_ms,
    loop,
    resize_width,
    progress_callback=None,
    max_total_pixels=None,
    max_image_pixels=None,
):
    """sources を順に 1 コマずつ並べた GIF を返す。

    max_total_pixels: 出力の「1 コマのピクセル数 × 枚数」の上限。超えるなら、全部を読み込む前に
        TooLargeError を出す。None なら上限なし（手元で数千枚を扱う使い方のため）
    max_image_pixels: 入力 1 枚あたりのピクセル数の上限。超える画像は読み込まずにスキップする
    """
    frames = []
    skipped = []
    target_size = None
    total = len(sources)

    for i, src in enumerate(sources):
        try:
            img = _open(src, max_image_pixels)
        except Exception:
            skipped.append(src.name)
        else:
            img = img.convert("RGB")
            if target_size is None:
                ratio = resize_width / img.width
                target_size = (resize_width, max(1, round(img.height * ratio)))
                if max_total_pixels and target_size[0] * target_size[1] * total > max_total_pixels:
                    raise TooLargeError(
                        f"出力が大きすぎます（{target_size[0]}×{target_size[1]} px × {total} 枚）。"
                        "出力幅を小さくするか、枚数を減らしてください。"
                    )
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
