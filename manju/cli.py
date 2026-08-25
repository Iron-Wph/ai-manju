from __future__ import annotations

import json
import os
import sys
import webbrowser
from pathlib import Path

import typer

from .demo import demo_episode, demo_script
from .life_copy import (
    life_copy_episode,
    life_copy_script,
    sync_life_copy_episode,
)
from .pipeline import (
    animate as animate_pipeline,
    generate_cast,
    generate_frames,
    generate_voices,
    plan_from_source,
    quality_check,
    render as render_pipeline,
    script_quality_check,
)
from .project import ProjectPaths, workspace_root
from .preview import render_script_preview
from .review import generate_review_page


if os.name == "nt":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


app = typer.Typer(
    help="本地 AI 漫剧 MVP：Agnes 生成 + 本地配音 + FFmpeg 合成",
    no_args_is_help=True,
)


def paths(project: str) -> ProjectPaths:
    return ProjectPaths(workspace_root(), project)


@app.command("init-demo")
def init_demo(
    project: str = typer.Option("demo", "--project", "-p"),
) -> None:
    target = paths(project)
    target.initialize(demo_script())
    episode = demo_episode()
    target.save_episode(episode)
    typer.echo(
        f"已初始化 {project}: {len(episode.shots)} 镜 / {episode.duration_s:.0f} 秒"
    )


@app.command("init-life-copy")
def init_life_copy(
    project: str = typer.Option("life_copy_boundaries", "--project", "-p"),
) -> None:
    target = paths(project)
    target.initialize(life_copy_script())
    episode = life_copy_episode()
    target.save_episode(episode)
    typer.echo(
        f"已初始化 {project}: {len(episode.shots)} 镜 / "
        f"{episode.duration_s:.0f} 秒 / 因果驱动人生副本"
    )


@app.command("sync-life-copy")
def sync_life_copy(
    project: str = typer.Option("life_copy_boundaries", "--project", "-p"),
) -> None:
    target = paths(project)
    episode = sync_life_copy_episode(target.load_episode())
    target.save_episode(episode)
    typer.echo(
        f"已同步 {project}: {len(episode.characters)} 角色 / "
        f"{len(episode.shots)} 镜"
    )


@app.command()
def init(
    project: str = typer.Option(..., "--project", "-p"),
    script: Path = typer.Option(..., "--script", exists=True, dir_okay=False),
) -> None:
    target = paths(project)
    target.initialize(script.read_text(encoding="utf-8"))
    typer.echo(f"项目已创建: {target.root}")


@app.command()
def plan(
    project: str = typer.Option(..., "--project", "-p"),
    max_revisions: int = typer.Option(2, "--max-revisions", min=0, max=4),
) -> None:
    episode = plan_from_source(paths(project), max_revisions=max_revisions)
    typer.echo(
        f"规划完成: {episode.title} / {len(episode.shots)} 镜 / "
        f"{episode.duration_s:.0f} 秒"
    )


@app.command()
def cast(project: str = typer.Option(..., "--project", "-p")) -> None:
    episode = generate_cast(paths(project))
    typer.echo(f"角色生成完成: {len(episode.characters)} 名")


@app.command()
def frames(project: str = typer.Option(..., "--project", "-p")) -> None:
    episode = generate_frames(paths(project))
    typer.echo(f"镜头首帧生成完成: {len(episode.shots)} 镜")


@app.command()
def review(
    project: str = typer.Option(..., "--project", "-p"),
    open_page: bool = typer.Option(False, "--open"),
) -> None:
    target = paths(project)
    episode = target.load_episode()
    generate_review_page(episode, target.review)
    typer.echo(f"审片页: {target.review}")
    if open_page:
        webbrowser.open(target.review.resolve().as_uri())


@app.command()
def animate(
    project: str = typer.Option(..., "--project", "-p"),
    limit: int | None = typer.Option(None, "--limit", min=1),
    submit_interval: float = typer.Option(65.0, "--submit-interval", min=0),
    shot_id: str | None = typer.Option(None, "--shot-id"),
) -> None:
    episode = animate_pipeline(
        paths(project),
        limit=limit,
        submit_interval_s=submit_interval,
        shot_id=shot_id,
    )
    generated = sum(bool(shot.video.local_path) for shot in episode.shots)
    typer.echo(f"视频动态化完成: {generated}/{len(episode.shots)} 镜")


@app.command()
def voice(
    project: str = typer.Option(..., "--project", "-p"),
    backend: str = typer.Option("edge", "--backend"),
    pace: int = typer.Option(12, "--pace", min=0, max=30),
) -> None:
    episode = generate_voices(
        paths(project),
        backend=backend,
        pace_percent=pace,
    )
    typer.echo(f"配音完成: {len(episode.shots)} 镜")


@app.command("script-qc")
def script_qc(project: str = typer.Option(..., "--project", "-p")) -> None:
    result = script_quality_check(paths(project))
    typer.echo(
        json.dumps(result.model_dump(mode="json"), ensure_ascii=False, indent=2)
    )
    if not result.passed:
        raise typer.Exit(code=1)


@app.command()
def render(project: str = typer.Option(..., "--project", "-p")) -> None:
    output = render_pipeline(paths(project))
    typer.echo(f"成片: {output}")


@app.command("script-preview")
def script_preview(project: str = typer.Option(..., "--project", "-p")) -> None:
    output = render_script_preview(paths(project))
    typer.echo(f"剧本审听版: {output}")


@app.command()
def qc(project: str = typer.Option(..., "--project", "-p")) -> None:
    result = quality_check(paths(project))
    typer.echo(json.dumps(result.model_dump(mode="json"), ensure_ascii=False, indent=2))
    if not result.passed:
        raise typer.Exit(code=1)
