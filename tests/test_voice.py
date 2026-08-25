import wave

from manju.models import Emotion, VoiceDirection
from manju.voice import concatenate_wavs, voice_settings, wav_duration


def _write_silence(path, duration_s):
    frame_rate = 48000
    with wave.open(str(path), "wb") as target:
        target.setnchannels(1)
        target.setsampwidth(2)
        target.setframerate(frame_rate)
        target.writeframes(b"\x00" * round(frame_rate * duration_s) * 2)


def test_emotion_settings_create_audible_contrast():
    hurt = voice_settings(
        VoiceDirection(emotion=Emotion.HURT, intensity=0.9)
    )
    urgent = voice_settings(
        VoiceDirection(emotion=Emotion.URGENCY, intensity=0.9)
    )
    assert urgent.rate > hurt.rate
    assert urgent.pitch_semitones > hurt.pitch_semitones
    assert urgent.volume_db > hurt.volume_db


def test_explicit_voice_direction_overrides_emotion_defaults():
    settings = voice_settings(
        VoiceDirection(
            emotion=Emotion.NEUTRAL,
            intensity=0.5,
            rate=4,
            pitch_semitones=-2.0,
            volume_db=3.0,
        )
    )
    assert settings.rate == 4
    assert settings.pitch_semitones == -2.0
    assert settings.volume_db == 3.0


def test_concatenate_wavs_inserts_directed_pauses(tmp_path):
    first = tmp_path / "first.wav"
    second = tmp_path / "second.wav"
    output = tmp_path / "combined.wav"
    _write_silence(first, 0.2)
    _write_silence(second, 0.3)
    concatenate_wavs([(first, 0.1), (second, 0.2)], output)
    assert abs(wav_duration(output) - 0.8) < 0.01
