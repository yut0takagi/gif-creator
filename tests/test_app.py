from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")


def run_app():
    at = AppTest.from_file(APP, default_timeout=30)
    at.run()
    assert not at.exception
    return at


def test_local_app_offers_folder_and_upload(monkeypatch):
    monkeypatch.delenv("GIF_CREATOR_HOSTED", raising=False)
    at = run_app()

    assert len(at.radio) == 1
    assert "フォルダパス指定(大量枚数向け)" in at.radio[0].options


def test_local_app_reads_a_folder(monkeypatch, tmp_path):
    from PIL import Image

    monkeypatch.delenv("GIF_CREATOR_HOSTED", raising=False)
    for i in (1, 2):
        Image.new("RGB", (20, 10)).save(tmp_path / f"f{i}.png")
    at = run_app()
    at.text_input[0].input(str(tmp_path)).run()

    assert not at.exception
    assert "2 枚の画像を検出しました" in at.success[0].value


def test_hosted_app_hides_the_folder_input(monkeypatch):
    # 公開版では、サーバー上のフォルダを読ませない
    monkeypatch.setenv("GIF_CREATOR_HOSTED", "1")
    at = run_app()

    assert len(at.radio) == 0
    assert len(at.text_input) == 0
    assert at.info[0].value == "画像をアップロードしてください。"
