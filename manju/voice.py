from __future__ import annotations

import asyncio
import math
import shutil
import subprocess
import time
import wave
from dataclasses import dataclass
from pathlib import Path

from .models import Emotion, VoiceDirection


@dataclass(frozen=True)
class VoiceSettings:
    rate: int
    pitch_semitones: float
    volume_db: float


@dataclass(frozen=True)
class EdgeProsody:
    rate_percent: int
    pitch_hz: int
    volume_percent: int


_EMOTION_SETTINGS: dict[Emotion, VoiceSettings] = {
    Emotion.NEUTRAL: VoiceSettings(rate=2, pitch_semitones=0.0, volume_db=-1.0),
    Emotion.WARM: VoiceSettings(rate=1, pitch_semitones=0.5, volume_db=-1.5),
    Emotion.JOY: VoiceSettings(rate=4, pitch_semitones=1.4, volume_db=0.5),
    Emotion.TENSION: VoiceSettings(rate=3, pitch_semitones=0.6, volume_db=0.5),
    Emotion.URGENCY: VoiceSettings(rate=5, pitch_semitones=1.2, volume_db=2.0),
    Emotion.HURT: VoiceSettings(rate=0, pitch_semitones=-1.6, volume_db=-3.0),
    Emotion.SHAME: VoiceSettings(rate=0, pitch_semitones=-1.2, volume_db=-3.5),
    Emotion.ANGER: VoiceSettings(rate=4, pitch_semitones=-1.0, volume_db=3.0),
    Emotion.FEAR: VoiceSettings(rate=5, pitch_semitones=2.0, volume_db=0.0),
    Emotion.RESOLVE: VoiceSettings(rate=1, pitch_semitones=-0.8, volume_db=2.0),
    Emotion.RELIEF: VoiceSettings(rate=0, pitch_semitones=-0.4, volume_db=-1.0),
}

_EDGE_RATE_BY_EMOTION: dict[Emotion, int] = {
    Emotion.NEUTRAL: 10,
    Emotion.WARM: 4,
    Emotion.JOY: 14,
    Emotion.TENSION: 12,
    Emotion.URGENCY: 22,
    Emotion.HURT: 0,
    Emotion.SHAME: -2,
    Emotion.ANGER: 14,
    Emotion.FEAR: 18,
    Emotion.RESOLVE: 6,
    Emotion.RELIEF: 2,
}

_EDGE_VOICE_ALIASES = {
    "Microsoft Huihui Desktop": "zh-CN-XiaoxiaoNeural",
    "Microsoft Huihui": "zh-CN-XiaoxiaoNeural",
    "Microsoft Kangkang": "zh-CN-YunxiNeural",
    "Microsoft Yaoyao": "zh-CN-XiaoyiNeural",
}


def _powershell() -> str:
    return shutil.which("pwsh") or shutil.which("powershell") or "powershell"


def voice_settings(direction: VoiceDirection) -> VoiceSettings:
    base = _EMOTION_SETTINGS[direction.emotion]
    scale = 0.35 + 0.65 * direction.intensity
    rate = (
        direction.rate
        if direction.rate is not None
        else round(base.rate * scale)
    )
    pitch = (
        direction.pitch_semitones
        if direction.pitch_semitones is not None
        else base.pitch_semitones * scale
    )
    volume = (
        direction.volume_db
        if direction.volume_db is not None
        else base.volume_db * scale
    )
    return VoiceSettings(
        rate=max(0, min(6, rate)),
        pitch_semitones=max(-6.0, min(6.0, pitch)),
        volume_db=max(-12.0, min(6.0, volume)),
    )


def edge_prosody(
    direction: VoiceDirection,
    *,
    pace_percent: int = 12,
) -> EdgeProsody:
    rate = _EDGE_RATE_BY_EMOTION[direction.emotion] + pace_percent
    if direction.rate is not None:
        rate += direction.rate * 2
    base = _EMOTION_SETTINGS[direction.emotion]
    pitch_semitones = (
        direction.pitch_semitones
        if direction.pitch_semitones is not None
        else base.pitch_semitones * (0.35 + 0.65 * direction.intensity)
    )
    volume_db = (
        direction.volume_db
        if direction.volume_db is not None
        else base.volume_db * (0.35 + 0.65 * direction.intensity)
    )
    return EdgeProsody(
        rate_percent=max(0, min(45, round(rate))),
        pitch_hz=max(-25, min(25, round(pitch_semitones * 8))),
        volume_percent=max(-20, min(20, round(volume_db * 4))),
    )


def edge_available_voices() -> list[str]:
    try:
        import edge_tts
    except ImportError as exc:
        raise RuntimeError(
            "缺少 edge-tts，请先执行 python -m pip install edge-tts"
        ) from exc

    async def _list() -> list[str]:
        voices = await edge_tts.list_voices()
        return sorted(
            str(voice["ShortName"])
            for voice in voices
            if str(voice.get("Locale", "")).lower().startswith("zh-cn")
        )

    return asyncio.run(_list())


def resolve_edge_voice(preferred: str | None, available: list[str]) -> str:
    candidate = _EDGE_VOICE_ALIASES.get(preferred or "", preferred)
    if candidate and candidate in available:
        return candidate
    priorities = [
        "zh-CN-XiaoxiaoNeural",
        "zh-CN-YunxiNeural",
        "zh-CN-XiaoyiNeural",
        "zh-CN-YunyangNeural",
    ]
    for voice in priorities:
        if voice in available:
            return voice
    if available:
        return available[0]
    raise RuntimeError("Edge TTS 未返回可用的中文声线")


def edge_synthesize(
    *,
    text: str,
    output_path: Path,
    voice: str,
    rate_percent: int,
    pitch_hz: int,
    volume_percent: int,
    attempts: int = 6,
) -> None:
    try:
        import edge_tts
    except ImportError as exc:
        raise RuntimeError(
            "缺少 edge-tts，请先执行 python -m pip install edge-tts"
        ) from exc

    output_path.parent.mkdir(parents=True, exist_ok=True)
    media_path = output_path.with_name(f".{output_path.stem}.edge.mp3")

    async def _save() -> None:
        communicate = edge_tts.Communicate(
            text,
            voice,
            rate=f"{rate_percent:+d}%",
            pitch=f"{pitch_hz:+d}Hz",
            volume=f"{volume_percent:+d}%",
        )
        await communicate.save(str(media_path))

    last_error: Exception | None = None
    for attempt in range(attempts):
        try:
            asyncio.run(_save())
            if media_path.exists() and media_path.stat().st_size > 0:
                break
            raise RuntimeError("Edge TTS 返回空音频")
        except Exception as exc:
            last_error = exc
            media_path.unlink(missing_ok=True)
            if attempt < attempts - 1:
                time.sleep(min(45.0, 5.0 * (2**attempt)))
    else:
        raise RuntimeError(f"Edge TTS 配音失败: {last_error}") from last_error

    command = [
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-i",
        str(media_path),
        "-af",
        "highpass=f=70,lowpass=f=14000",
        "-ar",
        "48000",
        "-ac",
        "1",
        "-c:a",
        "pcm_s16le",
        str(output_path),
    ]
    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if completed.returncode != 0:
            raise RuntimeError(
                "Edge TTS 转码失败: "
                + (completed.stderr.strip() or completed.stdout.strip())
            )
    finally:
        media_path.unlink(missing_ok=True)
    if not output_path.exists() or output_path.stat().st_size == 0:
        raise RuntimeError(f"Edge TTS 配音文件未生成: {output_path}")


def installed_voices() -> list[str]:
    command = [
        _powershell(),
        "-NoProfile",
        "-Command",
        (
            "Add-Type -AssemblyName System.Speech; "
            "$s=[System.Speech.Synthesis.SpeechSynthesizer]::new(); "
            "try {$s.GetInstalledVoices() | ForEach-Object "
            "{$_.VoiceInfo.Name}} finally {$s.Dispose()}"
        ),
    ]
    completed = subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if completed.returncode != 0:
        return []
    return [line.strip() for line in completed.stdout.splitlines() if line.strip()]


def resolve_voice(preferred: str | None, available: list[str]) -> str:
    if preferred and preferred in available:
        return preferred
    priorities = [
        "Microsoft Huihui Desktop",
        "Microsoft Huihui",
        "Microsoft Kangkang",
        "Microsoft Yaoyao",
    ]
    for voice in priorities:
        if voice in available:
            return voice
    if available:
        return available[0]
    return preferred or "Microsoft Huihui Desktop"


def synthesize(
    *,
    text: str,
    output_path: Path,
    voice: str,
    rate: int = 1,
    pitch_semitones: float = 0.0,
    volume_db: float = 0.0,
    tempo: float = 1.0,
) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    script = Path(__file__).resolve().parents[1] / "scripts" / "synthesize.ps1"
    raw_path = output_path.with_name(f".{output_path.stem}.sapi.wav")
    command = [
        _powershell(),
        "-NoProfile",
        "-ExecutionPolicy",
        "Bypass",
        "-File",
        str(script),
        "-Text",
        text,
        "-OutputPath",
        str(raw_path.resolve()),
        "-Voice",
        voice,
        "-Rate",
        str(rate),
        "-Volume",
        "92",
    ]
    completed = subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if completed.returncode != 0:
        raise RuntimeError(
            f"本地配音失败: {completed.stderr.strip() or completed.stdout.strip()}"
        )
    if not raw_path.exists() or raw_path.stat().st_size == 0:
        raise RuntimeError(f"配音文件未生成: {raw_path}")

    factor = 2.0 ** (pitch_semitones / 12.0)
    filters = ["aresample=48000"]
    if not math.isclose(factor, 1.0, abs_tol=1e-4):
        filters.extend(
            [
                f"asetrate={48000 * factor:.6f}",
                "aresample=48000",
                f"atempo={1.0 / factor:.6f}",
            ]
        )
    if not math.isclose(tempo, 1.0, abs_tol=1e-4):
        if not 0.5 <= tempo <= 2.0:
            raise ValueError("tempo 必须在 0.5–2.0 之间")
        filters.append(f"atempo={tempo:.6f}")
    filters.append(f"volume={volume_db:.3f}dB")
    ffmpeg = [
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-i",
        str(raw_path),
        "-filter:a",
        ",".join(filters),
        "-ar",
        "48000",
        "-ac",
        "1",
        "-c:a",
        "pcm_s16le",
        str(output_path),
    ]
    try:
        filtered = subprocess.run(
            ffmpeg,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if filtered.returncode != 0:
            raise RuntimeError(
                f"FFmpeg 配音导演失败: "
                f"{filtered.stderr.strip() or filtered.stdout.strip()}"
            )
    finally:
        raw_path.unlink(missing_ok=True)
    if not output_path.exists() or output_path.stat().st_size == 0:
        raise RuntimeError(f"配音文件未生成: {output_path}")


def concatenate_wavs(
    parts: list[tuple[Path, float]],
    output_path: Path,
) -> None:
    if not parts:
        raise ValueError("至少需要一个配音片段")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    reference_params: tuple[int, int, int, str] | None = None
    chunks: list[bytes] = []
    frame_rate = 48000
    sample_width = 2
    channels = 1
    for path, pause_after_s in parts:
        with wave.open(str(path), "rb") as source:
            params = (
                source.getnchannels(),
                source.getsampwidth(),
                source.getframerate(),
                source.getcomptype(),
            )
            if reference_params is None:
                reference_params = params
                channels, sample_width, frame_rate, _ = params
            elif params != reference_params:
                raise RuntimeError(
                    f"配音格式不一致: {path} {params} != {reference_params}"
                )
            chunks.append(source.readframes(source.getnframes()))
        silence_frames = round(frame_rate * pause_after_s)
        chunks.append(b"\x00" * silence_frames * sample_width * channels)
    with wave.open(str(output_path), "wb") as target:
        target.setnchannels(channels)
        target.setsampwidth(sample_width)
        target.setframerate(frame_rate)
        target.setcomptype("NONE", "not compressed")
        for chunk in chunks:
            target.writeframes(chunk)


def wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as wav:
        return wav.getnframes() / wav.getframerate()
