from __future__ import annotations

from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, Field, model_validator


class RenderMode(StrEnum):
    IMAGE_TO_VIDEO = "image_to_video"
    STILL_MOTION = "still_motion"
    TEXT_TO_VIDEO = "text_to_video"
    KEYFRAMES = "keyframes"


class NarrativeBeat(StrEnum):
    HOOK = "hook"
    IMPRINT = "imprint"
    ROUTINE = "routine"
    REWARD = "reward"
    INCITING_INCIDENT = "inciting_incident"
    ESCALATION = "escalation"
    MIDPOINT_REVERSAL = "midpoint_reversal"
    CRISIS = "crisis"
    CHOICE = "choice"
    CLIMAX = "climax"
    CONSEQUENCE = "consequence"
    RESOLUTION = "resolution"
    ECHO = "echo"


class Emotion(StrEnum):
    NEUTRAL = "neutral"
    WARM = "warm"
    JOY = "joy"
    TENSION = "tension"
    URGENCY = "urgency"
    HURT = "hurt"
    SHAME = "shame"
    ANGER = "anger"
    FEAR = "fear"
    RESOLVE = "resolve"
    RELIEF = "relief"


class ShotStatus(StrEnum):
    DRAFT = "DRAFT"
    FRAME_APPROVED = "FRAME_APPROVED"
    VIDEO_QUEUED = "VIDEO_QUEUED"
    VIDEO_PROCESSING = "VIDEO_PROCESSING"
    READY = "READY"
    STILL_FALLBACK = "STILL_FALLBACK"
    RENDERED = "RENDERED"


class AssetRef(BaseModel):
    local_path: str | None = None
    source_url: str | None = None
    sha256: str | None = None
    model: str | None = None
    seed: int | None = None


class Character(BaseModel):
    character_id: str
    name: str
    description: str
    visual_anchor: str
    voice: str = "Microsoft Huihui Desktop"
    reference: AssetRef = Field(default_factory=AssetRef)


class BehaviorConsequence(BaseModel):
    trigger: str
    behavior: str
    immediate_reward: str
    delayed_cost: str
    affected_person: str
    escalation: str


class StoryDesign(BaseModel):
    premise: str = ""
    hook_question: str = ""
    protagonist_want: str = ""
    protagonist_need: str = ""
    false_belief: str = ""
    core_habit: str = ""
    stakes: str = ""
    inciting_incident: str = ""
    midpoint_reversal: str = ""
    crisis_choice: str = ""
    climax_action: str = ""
    ending_change: str = ""
    theme: str = ""
    behavior_consequences: list[BehaviorConsequence] = Field(default_factory=list)
    target_tension_curve: list[int] = Field(default_factory=list)


class VoiceDirection(BaseModel):
    emotion: Emotion = Emotion.NEUTRAL
    intensity: float = Field(default=0.5, ge=0.0, le=1.0)
    rate: int | None = Field(default=None, ge=-10, le=10)
    pitch_semitones: float | None = Field(default=None, ge=-6.0, le=6.0)
    volume_db: float | None = Field(default=None, ge=-12.0, le=6.0)
    pause_after_s: float = Field(default=0.18, ge=0.0, le=2.0)
    delivery: str = ""


class VoiceLine(BaseModel):
    speaker: str
    text: str = Field(min_length=1, max_length=96)
    character_id: str | None = None
    voice: str | None = None
    direction: VoiceDirection = Field(default_factory=VoiceDirection)


class Shot(BaseModel):
    shot_id: str
    duration_s: float = Field(default=5.0, ge=3.0, le=18.0)
    narrative_function: str
    narration: str = Field(max_length=96)
    beat: NarrativeBeat = NarrativeBeat.ROUTINE
    cause: str = ""
    effect: str = ""
    stakes: str = ""
    story_value: str = ""
    story_value_charge: int = Field(default=0, ge=-1, le=1)
    tension: int = Field(default=3, ge=0, le=10)
    voice_lines: list[VoiceLine] = Field(default_factory=list)
    character_ids: list[str] = Field(default_factory=list)
    location: str
    frame_prompt: str
    motion_prompt: str
    negative_prompt: str = (
        "identity drift, outfit change, extra limbs, deformed hands, "
        "text, logo, watermark, photorealistic"
    )
    render_mode: RenderMode = RenderMode.IMAGE_TO_VIDEO
    seed: int = Field(ge=0)
    status: ShotStatus = ShotStatus.DRAFT
    frame: AssetRef = Field(default_factory=AssetRef)
    video: AssetRef = Field(default_factory=AssetRef)
    voice_path: str | None = None


class Episode(BaseModel):
    episode_id: str = "E001"
    title: str
    logline: str
    style_bible: str
    output_ratio: str = "9:16"
    output_width: int = 1080
    output_height: int = 1920
    fps: int = 24
    story_design: StoryDesign = Field(default_factory=StoryDesign)
    characters: list[Character]
    shots: list[Shot]

    @model_validator(mode="after")
    def validate_references(self) -> "Episode":
        ids = {character.character_id for character in self.characters}
        unknown = {
            character_id
            for shot in self.shots
            for character_id in shot.character_ids
            if character_id not in ids
        }
        if unknown:
            raise ValueError(f"镜头引用未知角色: {sorted(unknown)}")
        unknown_voice_refs = {
            line.character_id
            for shot in self.shots
            for line in shot.voice_lines
            if line.character_id and line.character_id not in ids
        }
        if unknown_voice_refs:
            raise ValueError(f"配音引用未知角色: {sorted(unknown_voice_refs)}")
        if not self.shots:
            raise ValueError("剧集至少需要一个镜头")
        return self

    @property
    def duration_s(self) -> float:
        return sum(shot.duration_s for shot in self.shots)


class ProjectConfig(BaseModel):
    project_id: str
    created_at: str
    source_script: str | None = None
    episode_file: str = "episodes/E001/episode.json"


class QCResult(BaseModel):
    passed: bool
    file: str
    duration_s: float
    width: int
    height: int
    fps: float
    video_codec: str | None
    audio_codec: str | None
    has_video: bool
    has_audio: bool
    errors: list[str] = Field(default_factory=list)


def relative_to_project(path: Path, project_root: Path) -> str:
    return path.resolve().relative_to(project_root.resolve()).as_posix()
