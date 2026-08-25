import wave

from manju.music import generate_ambient_bgm


def test_generate_ambient_bgm(tmp_path):
    output = tmp_path / "bgm.wav"
    generate_ambient_bgm(output, duration_s=1.25, sample_rate=8_000)
    assert output.exists()
    with wave.open(str(output), "rb") as wav:
        assert wav.getnchannels() == 1
        assert wav.getframerate() == 8_000
        assert wav.getnframes() == 10_000
