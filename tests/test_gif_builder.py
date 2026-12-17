import io

import pytest
from PIL import Image

from gif_builder import TooLargeError, build_gif, load_image_paths, natural_sort_key


class Upload(io.BytesIO):
    """Streamlit の UploadedFile の代わり。name を持つファイル風のオブジェクト。"""

    def __init__(self, data, name):
        super().__init__(data)
        self.name = name


# Pillow は同じ絵が続くコマを 1 コマにまとめるので、コマごとに色を変える
COLORS = [(200, 30, 30), (30, 200, 30), (30, 30, 200)]


def png(width, height, color=COLORS[0]):
    buf = io.BytesIO()
    Image.new("RGB", (width, height), color).save(buf, "PNG")
    return buf.getvalue()


def test_natural_sort_puts_2_before_10():
    names = ["frame10.png", "frame2.png", "Frame1.png"]
    assert sorted(names, key=natural_sort_key) == ["Frame1.png", "frame2.png", "frame10.png"]


def test_load_image_paths_keeps_only_images(tmp_path):
    for name in ["b10.png", "b2.jpg", "notes.txt"]:
        (tmp_path / name).write_bytes(b"x")
    assert [p.name for p in load_image_paths(tmp_path)] == ["b2.jpg", "b10.png"]


def test_build_gif_resizes_every_frame_to_the_first_aspect():
    sources = [Upload(png(200, 100), "a.png"), Upload(png(50, 50, COLORS[1]), "b.png")]
    out, skipped = build_gif(sources, duration_ms=100, loop=0, resize_width=80)

    gif = Image.open(out)
    assert skipped == []
    assert gif.size == (80, 40)
    assert gif.n_frames == 2


def test_build_gif_skips_broken_files():
    sources = [Upload(png(20, 20), "ok.png"), Upload(b"not an image", "broken.png")]
    out, skipped = build_gif(sources, duration_ms=100, loop=0, resize_width=20)

    assert skipped == ["broken.png"]
    assert Image.open(out).n_frames == 1


def test_build_gif_refuses_output_over_the_pixel_budget():
    # 100×100 px × 3 枚 = 30,000 px が上限 20,000 px を超える
    sources = [Upload(png(100, 100), f"{i}.png") for i in range(3)]
    with pytest.raises(TooLargeError):
        build_gif(sources, duration_ms=100, loop=0, resize_width=100, max_total_pixels=20_000)


def test_build_gif_has_no_budget_by_default():
    sources = [Upload(png(100, 100, COLORS[i]), f"{i}.png") for i in range(3)]
    out, _ = build_gif(sources, duration_ms=100, loop=0, resize_width=100)
    assert Image.open(out).n_frames == 3


def test_build_gif_skips_images_over_the_per_image_limit():
    sources = [Upload(png(300, 300), "huge.png"), Upload(png(10, 10), "small.png")]
    out, skipped = build_gif(sources, duration_ms=100, loop=0, resize_width=10, max_image_pixels=1_000)

    assert skipped == ["huge.png"]
    assert Image.open(out).n_frames == 1
