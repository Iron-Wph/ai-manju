from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .models import AssetRef, Episode, NarrativeBeat, relative_to_project
from .music import generate_ambient_bgm
from .project import ProjectPaths
from .renderer import render_episode


_BEAT_LABELS = {
    NarrativeBeat.HOOK: "钩子",
    NarrativeBeat.IMPRINT: "性格烙印",
    NarrativeBeat.ROUTINE: "惯性行为",
    NarrativeBeat.REWARD: "短期奖励",
    NarrativeBeat.INCITING_INCIDENT: "诱发事件",
    NarrativeBeat.ESCALATION: "代价升级",
    NarrativeBeat.MIDPOINT_REVERSAL: "中点反噬",
    NarrativeBeat.CRISIS: "危机",
    NarrativeBeat.CHOICE: "两难选择",
    NarrativeBeat.CLIMAX: "高潮行动",
    NarrativeBeat.CONSEQUENCE: "现实后果",
    NarrativeBeat.RESOLUTION: "改变验证",
    NarrativeBeat.ECHO: "主题回响",
}


def _font(size: int, *, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        Path("C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc"),
        Path("C:/Windows/Fonts/simhei.ttf"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size=size)
    return ImageFont.load_default(size=size)


def _wrap(text: str, width: int) -> list[str]:
    text = text.strip()
    return [text[index : index + width] for index in range(0, len(text), width)]


def _accent(tension: int) -> tuple[int, int, int]:
    ratio = tension / 10.0
    return (
        round(48 + 190 * ratio),
        round(184 - 88 * ratio),
        round(178 - 110 * ratio),
    )


def _draw_lines(
    draw: ImageDraw.ImageDraw,
    lines: list[str],
    *,
    xy: tuple[int, int],
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
    gap: int,
) -> int:
    x, y = xy
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += font.size + gap
    return y


def create_script_preview_frames(
    episode: Episode,
    *,
    project_root: Path,
    output_dir: Path,
) -> Episode:
    output_dir.mkdir(parents=True, exist_ok=True)
    preview = episode.model_copy(deep=True)
    title_font = _font(68, bold=True)
    section_font = _font(34, bold=True)
    body_font = _font(42)
    small_font = _font(28)
    for index, shot in enumerate(preview.shots, start=1):
        accent = _accent(shot.tension)
        image = Image.new("RGB", (episode.output_width, episode.output_height))
        gradient = ImageDraw.Draw(image)
        for y in range(episode.output_height):
            fade = y / episode.output_height
            color = (
                round(13 + accent[0] * 0.08 * fade),
                round(20 + accent[1] * 0.06 * fade),
                round(32 + accent[2] * 0.06 * fade),
            )
            gradient.line((0, y, episode.output_width, y), fill=color)
        draw = ImageDraw.Draw(image)
        draw.rounded_rectangle(
            (64, 70, 1016, 1840),
            radius=42,
            fill=(19, 29, 45),
            outline=accent,
            width=3,
        )
        draw.text(
            (104, 112),
            "剧本审听版 · AI生成",
            font=small_font,
            fill=(151, 164, 186),
        )
        draw.text(
            (104, 178),
            episode.title,
            font=title_font,
            fill=(246, 247, 251),
        )
        beat_label = _BEAT_LABELS[shot.beat]
        draw.rounded_rectangle(
            (104, 292, 430, 352),
            radius=26,
            fill=accent,
        )
        draw.text(
            (126, 303),
            f"{index:02d} · {beat_label}",
            font=section_font,
            fill=(10, 18, 28),
        )
        draw.text(
            (760, 304),
            f"张力 {shot.tension}/10",
            font=section_font,
            fill=accent,
        )
        draw.rounded_rectangle((104, 382, 976, 404), radius=11, fill=(45, 57, 75))
        draw.rounded_rectangle(
            (104, 382, 104 + round(872 * shot.tension / 10), 404),
            radius=11,
            fill=accent,
        )

        y = 466
        draw.text((104, y), "本镜作用", font=section_font, fill=accent)
        y = _draw_lines(
            draw,
            _wrap(shot.narrative_function, 18),
            xy=(104, y + 60),
            font=body_font,
            fill=(235, 239, 247),
            gap=16,
        )
        y += 54
        draw.text((104, y), "因", font=section_font, fill=(129, 212, 250))
        y = _draw_lines(
            draw,
            _wrap(shot.cause, 19),
            xy=(164, y),
            font=body_font,
            fill=(207, 220, 236),
            gap=14,
        )
        y += 42
        draw.text((104, y), "果", font=section_font, fill=(247, 174, 82))
        y = _draw_lines(
            draw,
            _wrap(shot.effect, 19),
            xy=(164, y),
            font=body_font,
            fill=(207, 220, 236),
            gap=14,
        )
        y += 54
        draw.text((104, y), "声音导演", font=section_font, fill=accent)
        y += 58
        for line in shot.voice_lines[:4]:
            label = (
                f"{line.speaker} · {line.direction.emotion.value} "
                f"{line.direction.intensity:.1f}"
            )
            draw.text((104, y), label, font=small_font, fill=(174, 190, 214))
            y += 44
        draw.text(
            (104, 1782),
            shot.shot_id,
            font=small_font,
            fill=(105, 122, 148),
        )
        frame_path = output_dir / f"{shot.shot_id}.png"
        image.save(frame_path, optimize=True)
        shot.frame = AssetRef(
            local_path=relative_to_project(frame_path, project_root),
            model="local-script-preview",
        )
        shot.video = AssetRef()
    return preview


def render_script_preview(paths: ProjectPaths) -> Path:
    episode = paths.load_episode()
    missing = [
        shot.shot_id
        for shot in episode.shots
        if not shot.voice_path or not (paths.root / shot.voice_path).exists()
    ]
    if missing:
        raise RuntimeError(
            "请先运行 voice 生成配音，缺少：" + ", ".join(missing[:5])
        )
    preview = create_script_preview_frames(
        episode,
        project_root=paths.root,
        output_dir=paths.assets / "script_preview_frames",
    )
    bgm = paths.assets / "audio" / "script_preview_bgm.wav"
    if not bgm.exists():
        generate_ambient_bgm(bgm, duration_s=preview.duration_s)
    output = paths.renders / f"{episode.episode_id}_script_preview.mp4"
    return render_episode(
        episode=preview,
        project_root=paths.root,
        output_path=output,
        bgm_path=bgm,
        preset="veryfast",
    )
