import pytest

from voice import narrate


def test_preview_never_contacts_deepgram(tmp_path):
    script = tmp_path / "script.txt"
    script.write_text("It began here.")
    output = tmp_path / "vo.wav"
    narrate(script, output, send=lambda *_: pytest.fail("unexpected billing"))
    assert not output.exists()


def test_paid_take_cannot_be_accidentally_repeated(tmp_path, monkeypatch):
    monkeypatch.setenv("DEEPGRAM_API_KEY", "offline-test")
    script = tmp_path / "script.txt"
    script.write_text("It began here.")
    output = tmp_path / "vo.wav"
    output.write_bytes(b"previous take")
    with pytest.raises(FileExistsError):
        narrate(script, output, generate=True, send=lambda *_: pytest.fail("duplicate"))
    assert output.read_bytes() == b"previous take"
