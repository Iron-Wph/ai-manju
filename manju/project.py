from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from .models import Episode, ProjectConfig


def write_json(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def read_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


@dataclass(frozen=True)
class ProjectPaths:
    workspace: Path
    project_id: str

    @property
    def root(self) -> Path:
        return self.workspace / "projects" / self.project_id

    @property
    def config(self) -> Path:
        return self.root / "project.json"

    @property
    def source(self) -> Path:
        return self.root / "source" / "episode_001.txt"

    @property
    def episode_dir(self) -> Path:
        return self.root / "episodes" / "E001"

    @property
    def episode(self) -> Path:
        return self.episode_dir / "episode.json"

    @property
    def assets(self) -> Path:
        return self.root / "assets"

    @property
    def renders(self) -> Path:
        return self.root / "renders"

    @property
    def reports(self) -> Path:
        return self.root / "reports"

    @property
    def review(self) -> Path:
        return self.root / "review" / "index.html"

    @property
    def state_db(self) -> Path:
        return self.root / "state" / "pipeline.sqlite3"

    def ensure(self) -> None:
        for path in (
            self.root,
            self.source.parent,
            self.episode_dir,
            self.assets / "characters",
            self.assets / "frames",
            self.assets / "videos",
            self.assets / "audio",
            self.renders,
            self.reports,
            self.review.parent,
            self.state_db.parent,
        ):
            path.mkdir(parents=True, exist_ok=True)

    def initialize(self, source_text: str | None = None) -> None:
        self.ensure()
        if source_text is not None:
            self.source.write_text(source_text, encoding="utf-8")
        config = ProjectConfig(
            project_id=self.project_id,
            created_at=datetime.now(timezone.utc).isoformat(),
            source_script=(
                self.source.relative_to(self.root).as_posix()
                if source_text is not None
                else None
            ),
        )
        write_json(self.config, config.model_dump(mode="json"))

    def save_episode(self, episode: Episode) -> None:
        write_json(self.episode, episode.model_dump(mode="json"))

    def load_episode(self) -> Episode:
        return Episode.model_validate(read_json(self.episode))


def workspace_root() -> Path:
    return Path(__file__).resolve().parents[1]

