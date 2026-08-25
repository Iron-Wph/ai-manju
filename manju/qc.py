from __future__ import annotations

import json
import subprocess
from pathlib import Path

from .models import QCResult
from .project import write_json


def media_probe(path: Path) -> dict:
    command = [
        "ffprobe",
        "-v",
        "error",
        "-show_streams",
        "-show_format",
        "-of",
        "json",
        str(path),
    ]
    completed = subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if completed.returncode != 0:
        raise RuntimeError(f"ffprobe 失败: {completed.stderr.strip()}")
    return json.loads(completed.stdout)


def _fps(value: str | None) -> float:
    if not value or value == "0/0":
        return 0.0
    numerator, denominator = value.split("/", 1)
    return float(numerator) / float(denominator)


def run_qc(
    media_path: Path,
    report_path: Path,
    *,
    expected_width: int = 1080,
    expected_height: int = 1920,
    expected_duration: float | None = None,
) -> QCResult:
    data = media_probe(media_path)
    streams = data.get("streams", [])
    video = next(
        (stream for stream in streams if stream.get("codec_type") == "video"),
        None,
    )
    audio = next(
        (stream for stream in streams if stream.get("codec_type") == "audio"),
        None,
    )
    errors: list[str] = []
    duration = float(data.get("format", {}).get("duration") or 0.0)
    width = int(video.get("width") or 0) if video else 0
    height = int(video.get("height") or 0) if video else 0
    fps = _fps(video.get("avg_frame_rate")) if video else 0.0
    if not video:
        errors.append("缺少视频流")
    if not audio:
        errors.append("缺少音频流")
    if (width, height) != (expected_width, expected_height):
        errors.append(
            f"分辨率错误: {width}x{height}, 期望 {expected_width}x{expected_height}"
        )
    if expected_duration is not None and abs(duration - expected_duration) > 1.0:
        errors.append(
            f"时长偏差过大: {duration:.2f}s, 期望 {expected_duration:.2f}s"
        )
    if not 23.5 <= fps <= 24.5:
        errors.append(f"帧率错误: {fps:.3f}")
    result = QCResult(
        passed=not errors,
        file=str(media_path),
        duration_s=duration,
        width=width,
        height=height,
        fps=fps,
        video_codec=video.get("codec_name") if video else None,
        audio_codec=audio.get("codec_name") if audio else None,
        has_video=video is not None,
        has_audio=audio is not None,
        errors=errors,
    )
    write_json(report_path, result.model_dump(mode="json"))
    return result

