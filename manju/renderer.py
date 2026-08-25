from __future__ import annotations

import subprocess
from pathlib import Path

from .models import Episode


def run_ffmpeg(command: list[str]) -> None:
    completed = subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if completed.returncode != 0:
        raise RuntimeError(
            "FFmpeg 失败:\n"
            + (completed.stderr[-4000:] or completed.stdout[-4000:])
        )


def ass_time(seconds: float) -> str:
    centiseconds = round(seconds * 100)
    hours, remainder = divmod(centiseconds, 360000)
    minutes, remainder = divmod(remainder, 6000)
    secs, cs = divmod(remainder, 100)
    return f"{hours}:{minutes:02d}:{secs:02d}.{cs:02d}"


def escape_ass(text: str) -> str:
    return (
        text.replace("\\", r"\\")
        .replace("{", r"\{")
        .replace("}", r"\}")
        .replace("\n", r"\N")
    )


def wrap_subtitle(text: str, max_chars: int = 16) -> str:
    punctuation = "，。！？；：,.!?;:"
    remaining = text.strip()
    lines: list[str] = []
    while len(remaining) > max_chars:
        cut = max_chars
        for index in range(max_chars, max_chars // 2, -1):
            if remaining[index - 1] in punctuation:
                cut = index
                break
        lines.append(remaining[:cut])
        remaining = remaining[cut:]
    if remaining:
        lines.append(remaining)
    return "\n".join(lines)


def write_ass(episode: Episode, path: Path) -> None:
    header = f"""[Script Info]
Title: {episode.title}
ScriptType: v4.00+
PlayResX: {episode.output_width}
PlayResY: {episode.output_height}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Subtitle,Microsoft YaHei,54,&H00FFFFFF,&H000000FF,&H00101826,&HA0000000,-1,0,0,0,100,100,1,0,1,3,1,2,80,80,150,1
Style: AILabel,Microsoft YaHei,28,&H00FFFFFF,&H000000FF,&H80101826,&H80000000,0,0,0,0,100,100,0,0,3,1,0,7,30,30,30,1
Style: Title,Microsoft YaHei,42,&H00FFFFFF,&H000000FF,&H00101826,&H90000000,-1,0,0,0,100,100,2,0,1,2,1,8,50,50,70,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    total = episode.duration_s
    lines.append(
        f"Dialogue: 2,{ass_time(0)},{ass_time(total)},AILabel,,0,0,0,,AI生成内容\n"
    )
    lines.append(
        f"Dialogue: 1,{ass_time(0)},{ass_time(3)},Title,,0,0,0,,{escape_ass(episode.title)}\n"
    )
    cursor = 0.0
    for shot in episode.shots:
        lines.append(
            "Dialogue: 0,"
            f"{ass_time(cursor)},{ass_time(cursor + shot.duration_s)},"
            f"Subtitle,,0,0,0,,{escape_ass(wrap_subtitle(shot.narration))}\n"
        )
        cursor += shot.duration_s
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(lines), encoding="utf-8-sig")


def ffmpeg_filter_path(path: Path) -> str:
    value = path.resolve().as_posix()
    return value.replace(":", r"\:").replace("'", r"\'")


def render_shot(
    *,
    visual_path: Path,
    voice_path: Path,
    output_path: Path,
    duration_s: float,
    is_video: bool,
    preset: str = "medium",
) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if is_video:
        input_args = ["-stream_loop", "-1", "-i", str(visual_path)]
        video_filter = (
            "scale=1080:1920:force_original_aspect_ratio=increase,"
            "crop=1080:1920,fps=24,format=yuv420p"
        )
    else:
        input_args = ["-loop", "1", "-framerate", "24", "-i", str(visual_path)]
        video_filter = (
            "scale=1080:1920:force_original_aspect_ratio=increase,"
            "crop=1080:1920,"
            "zoompan=z='min(zoom+0.00065,1.06)':d=1:s=1080x1920:fps=24,"
            "format=yuv420p"
        )
    filter_complex = (
        f"[0:v]{video_filter}[v];"
        f"[1:a]apad=pad_dur={duration_s},atrim=0:{duration_s},"
        "aresample=48000[a]"
    )
    command = [
        "ffmpeg",
        "-y",
        *input_args,
        "-i",
        str(voice_path),
        "-filter_complex",
        filter_complex,
        "-map",
        "[v]",
        "-map",
        "[a]",
        "-t",
        str(duration_s),
        "-r",
        "24",
        "-c:v",
        "libx264",
        "-preset",
        preset,
        "-crf",
        "20",
        "-c:a",
        "aac",
        "-b:a",
        "160k",
        "-pix_fmt",
        "yuv420p",
        str(output_path),
    ]
    run_ffmpeg(command)


def render_episode(
    *,
    episode: Episode,
    project_root: Path,
    output_path: Path,
    bgm_path: Path | None = None,
    preset: str = "medium",
) -> Path:
    work = output_path.parent / "_work"
    work.mkdir(parents=True, exist_ok=True)
    normalized: list[Path] = []
    for index, shot in enumerate(episode.shots, start=1):
        video_path = (
            project_root / shot.video.local_path
            if shot.video.local_path
            else None
        )
        frame_path = (
            project_root / shot.frame.local_path
            if shot.frame.local_path
            else None
        )
        voice_path = (
            project_root / shot.voice_path if shot.voice_path else None
        )
        if not voice_path or not voice_path.exists():
            raise RuntimeError(f"{shot.shot_id} 缺少配音")
        if video_path and video_path.exists():
            visual_path = video_path
            is_video = True
        elif frame_path and frame_path.exists():
            visual_path = frame_path
            is_video = False
        else:
            raise RuntimeError(f"{shot.shot_id} 缺少画面")
        normalized_path = work / f"{index:03d}_{shot.shot_id}.mp4"
        render_shot(
            visual_path=visual_path,
            voice_path=voice_path,
            output_path=normalized_path,
            duration_s=shot.duration_s,
            is_video=is_video,
            preset=preset,
        )
        normalized.append(normalized_path)

    concat_file = work / "concat.txt"
    concat_file.write_text(
        "".join(
            f"file '{path.resolve().as_posix().replace(chr(39), chr(39) * 3)}'\n"
            for path in normalized
        ),
        encoding="utf-8",
    )
    joined = work / "joined.mp4"
    run_ffmpeg(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_file),
            "-c",
            "copy",
            str(joined),
        ]
    )
    ass_path = work / "subtitles.ass"
    write_ass(episode, ass_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    command = ["ffmpeg", "-y", "-i", str(joined)]
    if bgm_path and bgm_path.exists():
        fade_out = max(0.0, episode.duration_s - 3.0)
        command.extend(
            [
                "-stream_loop",
                "-1",
                "-i",
                str(bgm_path),
                "-filter_complex",
                (
                    "[0:a]volume=1.0[voice];"
                    "[1:a]volume=0.16,"
                    "afade=t=in:st=0:d=2,"
                    f"afade=t=out:st={fade_out}:d=3[bgm];"
                    "[voice][bgm]amix=inputs=2:duration=first:"
                    "dropout_transition=0:normalize=0[a]"
                ),
                "-map",
                "0:v:0",
                "-map",
                "[a]",
            ]
        )
    command.extend(
        [
            "-vf",
            f"ass='{ffmpeg_filter_path(ass_path)}'",
            "-c:v",
            "libx264",
            "-preset",
            preset,
            "-crf",
            "19",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            "-movflags",
            "+faststart",
            str(output_path),
        ]
    )
    run_ffmpeg(command)
    return output_path
