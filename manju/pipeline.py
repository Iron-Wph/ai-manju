from __future__ import annotations

import hashlib
import json
import math
import time
from pathlib import Path

from .agnes import AgnesClient, AgnesError, video_result_url
from .config import Settings
from .models import (
    AssetRef,
    Episode,
    RenderMode,
    ShotStatus,
    VoiceLine,
    relative_to_project,
)
from .music import generate_ambient_bgm
from .project import ProjectPaths, sha256_file, write_json
from .prompts import (
    character_prompt,
    episode_planning_prompt,
    episode_revision_prompt,
    frame_prompt,
    motion_prompt,
    story_design_prompt,
)
from .qc import run_qc
from .renderer import render_episode
from .review import generate_review_page
from .state import StateStore
from .story import evaluate_script, revision_issues
from .voice import (
    concatenate_wavs,
    edge_available_voices,
    edge_prosody,
    edge_synthesize,
    installed_voices,
    resolve_edge_voice,
    resolve_voice,
    synthesize,
    voice_settings,
    wav_duration,
)


def _client(paths: ProjectPaths) -> tuple[AgnesClient, StateStore]:
    state = StateStore(paths.state_db)
    client = AgnesClient(Settings.from_environment(), state)
    return client, state


def plan_from_source(paths: ProjectPaths, *, max_revisions: int = 2) -> Episode:
    source = paths.source.read_text(encoding="utf-8")
    client, state = _client(paths)
    try:
        design = client.plan_story_design(story_design_prompt(source))
        episode = client.plan_episode(episode_planning_prompt(source, design))
        episode.story_design = design
        report = evaluate_script(episode)
        for revision_index in range(max_revisions):
            issues = revision_issues(report)
            if not issues:
                break
            print(
                f"[story] revision {revision_index + 1}: "
                f"{report.total_score}/{report.threshold}",
                flush=True,
            )
            episode = client.plan_episode(
                episode_revision_prompt(source, episode, issues)
            )
            episode.story_design = design
            report = evaluate_script(episode)
        paths.save_episode(episode)
        write_json(
            paths.reports / f"{episode.episode_id}_script_quality.json",
            report.model_dump(mode="json"),
        )
        if not report.passed:
            raise AgnesError(
                "剧本经过修订仍未达到发布线："
                f"{report.total_score}/{report.threshold}；"
                + "；".join(report.blocking_issues)
            )
        return episode
    finally:
        client.close()
        state.close()


def generate_cast(paths: ProjectPaths) -> Episode:
    episode = paths.load_episode()
    client, state = _client(paths)
    try:
        for character in episode.characters:
            output = paths.assets / "characters" / f"{character.character_id}.png"
            if character.reference.local_path and (
                paths.root / character.reference.local_path
            ).exists():
                print(f"[cast] skip {character.character_id}", flush=True)
                continue
            print(f"[cast] generate {character.character_id}", flush=True)
            result = client.generate_image(
                prompt=character_prompt(episode, character),
                output_path=output,
            )
            character.reference = AssetRef(
                local_path=relative_to_project(output, paths.root),
                source_url=result["source_url"],
                sha256=result["sha256"],
                model=result["model"],
            )
            paths.save_episode(episode)
        return episode
    finally:
        client.close()
        state.close()


def generate_frames(paths: ProjectPaths) -> Episode:
    episode = paths.load_episode()
    character_map = {character.character_id: character for character in episode.characters}
    client, state = _client(paths)
    try:
        for shot in episode.shots:
            output = paths.assets / "frames" / f"{shot.shot_id}.png"
            if shot.frame.local_path and (
                paths.root / shot.frame.local_path
            ).exists():
                print(f"[frame] skip {shot.shot_id}", flush=True)
                continue
            print(f"[frame] generate {shot.shot_id}", flush=True)
            characters = [
                character_map[character_id]
                for character_id in shot.character_ids
            ]
            references = [
                character.reference.source_url
                for character in characters
                if character.reference.source_url
            ]
            result = client.generate_image(
                prompt=frame_prompt(episode, shot, characters),
                output_path=output,
                reference_urls=references or None,
            )
            shot.frame = AssetRef(
                local_path=relative_to_project(output, paths.root),
                source_url=result["source_url"],
                sha256=result["sha256"],
                model=result["model"],
                seed=shot.seed,
            )
            shot.status = ShotStatus.FRAME_APPROVED
            paths.save_episode(episode)
            print(f"[frame] complete {shot.shot_id}", flush=True)
        generate_review_page(episode, paths.review)
        return episode
    finally:
        client.close()
        state.close()


def animate(
    paths: ProjectPaths,
    *,
    limit: int | None = None,
    submit_interval_s: float = 65.0,
    shot_id: str | None = None,
) -> Episode:
    episode = paths.load_episode()
    candidates = [
        shot
        for shot in episode.shots
        if (shot_id is None or shot.shot_id == shot_id)
        and shot.render_mode != RenderMode.STILL_MOTION
        and not (
            shot.video.local_path
            and (paths.root / shot.video.local_path).exists()
        )
    ]
    if limit is not None:
        candidates = candidates[:limit]
    if shot_id is not None and not candidates:
        raise AgnesError(f"没有待动态化的镜头: {shot_id}")
    client, state = _client(paths)
    submitted: list[tuple] = []
    try:
        for index, shot in enumerate(candidates):
            if not shot.frame.source_url and shot.render_mode != RenderMode.TEXT_TO_VIDEO:
                shot.status = ShotStatus.STILL_FALLBACK
                continue
            try:
                fingerprint, video_id, initial = client.create_video_task(
                    prompt=motion_prompt(shot),
                    image_url=shot.frame.source_url,
                    seed=shot.seed,
                    duration_s=shot.duration_s,
                    negative_prompt=shot.negative_prompt,
                )
            except AgnesError as exc:
                shot.status = ShotStatus.FRAME_APPROVED
                print(
                    f"[video] defer {shot.shot_id}: {exc}",
                    flush=True,
                )
                paths.save_episode(episode)
                if "429" in str(exc) and submit_interval_s > 0:
                    time.sleep(submit_interval_s)
                continue
            if initial.get("status") == "completed":
                submitted.append((shot, fingerprint, video_id, initial))
            else:
                shot.status = ShotStatus.VIDEO_QUEUED
                submitted.append((shot, fingerprint, video_id, initial))
            print(
                f"[video] submitted {shot.shot_id} id={video_id}",
                flush=True,
            )
            paths.save_episode(episode)
            if index < len(candidates) - 1 and submit_interval_s > 0:
                time.sleep(submit_interval_s)

        for shot, fingerprint, video_id, initial in submitted:
            try:
                print(f"[video] polling {shot.shot_id}", flush=True)
                result = (
                    initial
                    if initial.get("status") == "completed"
                    else client.poll_video(
                        fingerprint=fingerprint,
                        video_id=video_id,
                        payload={},
                    )
                )
                source_url = video_result_url(result)
                if not source_url:
                    raise AgnesError(f"视频完成但缺少下载 URL: {result}")
                output = paths.assets / "videos" / f"{shot.shot_id}.mp4"
                client.download(str(source_url), output)
                shot.video = AssetRef(
                    local_path=relative_to_project(output, paths.root),
                    source_url=str(source_url),
                    sha256=sha256_file(output),
                    model="agnes-video-v2.0",
                    seed=shot.seed,
                )
                shot.status = ShotStatus.READY
                print(f"[video] complete {shot.shot_id}", flush=True)
            except Exception as exc:
                shot.status = ShotStatus.STILL_FALLBACK
                print(
                    f"[video] fallback {shot.shot_id}: {exc}",
                    flush=True,
                )
            paths.save_episode(episode)
        generate_review_page(episode, paths.review)
        return episode
    finally:
        client.close()
        state.close()


def generate_voices(
    paths: ProjectPaths,
    *,
    backend: str = "edge",
    pace_percent: int = 12,
) -> Episode:
    episode = paths.load_episode()
    speech_tempo = 1.32
    character_map = {
        character.character_id: character for character in episode.characters
    }
    if backend == "edge":
        available = edge_available_voices()
    elif backend == "sapi":
        available = installed_voices()
    else:
        raise ValueError("backend 只能是 edge 或 sapi")
    default_voice = (
        episode.characters[0].voice
        if episode.characters
        else "Microsoft Huihui Desktop"
    )
    manifest: dict[str, object] = {
        "backend": backend,
        "pace_percent": pace_percent if backend == "edge" else None,
        "available_voices": available,
        "shots": [],
    }
    line_dir = paths.assets / "audio" / "lines"
    line_dir.mkdir(parents=True, exist_ok=True)
    for shot in episode.shots:
        lines = shot.voice_lines or [
            VoiceLine(
                speaker="旁白",
                text=shot.narration,
                voice=default_voice,
            )
        ]
        parts: list[tuple[Path, float]] = []
        line_manifest: list[dict[str, object]] = []
        for index, line in enumerate(lines, start=1):
            character_voice = (
                character_map[line.character_id].voice
                if line.character_id and line.character_id in character_map
                else None
            )
            preferred_voice = line.voice or character_voice or default_voice
            if backend == "edge":
                selected_voice = resolve_edge_voice(preferred_voice, available)
                prosody = edge_prosody(
                    line.direction,
                    pace_percent=pace_percent,
                )
                payload = {
                    "backend": backend,
                    "speaker": line.speaker,
                    "text": line.text,
                    "voice": selected_voice,
                    "emotion": line.direction.emotion.value,
                    "intensity": line.direction.intensity,
                    "rate_percent": prosody.rate_percent,
                    "pitch_hz": prosody.pitch_hz,
                    "volume_percent": prosody.volume_percent,
                }
            else:
                selected_voice = resolve_voice(preferred_voice, available)
                settings = voice_settings(line.direction)
                payload = {
                    "backend": backend,
                    "speaker": line.speaker,
                    "text": line.text,
                    "voice": selected_voice,
                    "emotion": line.direction.emotion.value,
                    "intensity": line.direction.intensity,
                    "rate": settings.rate,
                    "pitch_semitones": settings.pitch_semitones,
                    "volume_db": settings.volume_db,
                    "tempo": speech_tempo,
                }
            fingerprint = hashlib.sha256(
                json.dumps(
                    payload,
                    ensure_ascii=False,
                    sort_keys=True,
                ).encode("utf-8")
            ).hexdigest()[:12]
            line_output = (
                line_dir / f"{shot.shot_id}_{index:02d}_{fingerprint}.wav"
            )
            if not line_output.exists():
                if backend == "edge":
                    edge_synthesize(
                        text=line.text,
                        output_path=line_output,
                        voice=selected_voice,
                        rate_percent=prosody.rate_percent,
                        pitch_hz=prosody.pitch_hz,
                        volume_percent=prosody.volume_percent,
                    )
                    time.sleep(0.8)
                else:
                    synthesize(
                        text=line.text,
                        output_path=line_output,
                        voice=selected_voice,
                        rate=settings.rate,
                        pitch_semitones=settings.pitch_semitones,
                        volume_db=settings.volume_db,
                        tempo=speech_tempo,
                    )
            parts.append((line_output, line.direction.pause_after_s))
            line_manifest.append(
                {
                    **payload,
                    "delivery": line.direction.delivery,
                    "pause_after_s": line.direction.pause_after_s,
                    "file": relative_to_project(line_output, paths.root),
                }
            )
        output = paths.assets / "audio" / f"{shot.shot_id}.wav"
        concatenate_wavs(parts, output)
        spoken_duration = wav_duration(output)
        minimum_duration = math.ceil((spoken_duration + 0.4) * 2) / 2
        if minimum_duration > 18.0:
            raise RuntimeError(
                f"{shot.shot_id} 配音 {spoken_duration:.1f} 秒超过单镜上限；"
                "请缩短台词或拆镜。"
            )
        shot.duration_s = max(3.0, minimum_duration)
        shot.voice_path = relative_to_project(output, paths.root)
        manifest["shots"].append(
            {
                "shot_id": shot.shot_id,
                "duration_s": spoken_duration,
                "output": shot.voice_path,
                "lines": line_manifest,
            }
        )
        paths.save_episode(episode)
    write_json(
        paths.reports / f"{episode.episode_id}_voice_direction.json",
        manifest,
    )
    return episode


def render(paths: ProjectPaths) -> Path:
    episode = paths.load_episode()
    output = paths.renders / f"{episode.episode_id}_final.mp4"
    bgm_path = paths.assets / "audio" / "original_ambient_bgm.wav"
    if not bgm_path.exists():
        generate_ambient_bgm(bgm_path, duration_s=episode.duration_s)
    render_episode(
        episode=episode,
        project_root=paths.root,
        output_path=output,
        bgm_path=bgm_path,
    )
    for shot in episode.shots:
        shot.status = ShotStatus.RENDERED
    paths.save_episode(episode)
    return output


def script_quality_check(paths: ProjectPaths):
    episode = paths.load_episode()
    report = evaluate_script(episode)
    write_json(
        paths.reports / f"{episode.episode_id}_script_quality.json",
        report.model_dump(mode="json"),
    )
    return report


def quality_check(paths: ProjectPaths):
    episode = paths.load_episode()
    media = paths.renders / f"{episode.episode_id}_final.mp4"
    report = paths.reports / f"{episode.episode_id}_qc.json"
    result = run_qc(
        media,
        report,
        expected_width=episode.output_width,
        expected_height=episode.output_height,
        expected_duration=episode.duration_s,
    )
    manifest = {
        "episode": episode.model_dump(mode="json"),
        "video": str(media),
        "qc": result.model_dump(mode="json"),
        "generated_video_shots": sum(
            bool(shot.video.local_path) for shot in episode.shots
        ),
        "still_fallback_shots": sum(
            not bool(shot.video.local_path) for shot in episode.shots
        ),
    }
    write_json(
        paths.reports / f"{episode.episode_id}_generation_manifest.json",
        manifest,
    )
    return result
