from __future__ import annotations

from collections import Counter

from pydantic import BaseModel, Field

from .models import Episode, NarrativeBeat


class QualityDimension(BaseModel):
    score: float
    maximum: float
    evidence: list[str] = Field(default_factory=list)
    issues: list[str] = Field(default_factory=list)


class ScriptQualityReport(BaseModel):
    passed: bool
    total_score: float
    threshold: float
    dimensions: dict[str, QualityDimension]
    blocking_issues: list[str] = Field(default_factory=list)


def _dimension(
    score: float,
    maximum: float,
    evidence: list[str],
    issues: list[str],
) -> QualityDimension:
    return QualityDimension(
        score=round(min(max(score, 0.0), maximum), 1),
        maximum=maximum,
        evidence=evidence,
        issues=issues,
    )


def evaluate_script(
    episode: Episode,
    *,
    threshold: float = 82.0,
) -> ScriptQualityReport:
    dimensions: dict[str, QualityDimension] = {}
    shots = episode.shots
    design = episode.story_design

    design_fields = [
        design.protagonist_want,
        design.protagonist_need,
        design.false_belief,
        design.core_habit,
        design.stakes,
        design.inciting_incident,
        design.midpoint_reversal,
        design.crisis_choice,
        design.climax_action,
        design.ending_change,
        design.theme,
    ]
    filled = sum(bool(value.strip()) for value in design_fields)
    loops = design.behavior_consequences
    design_score = 10.0 * filled / len(design_fields) + min(5.0, len(loops) * 1.25)
    design_issues: list[str] = []
    if filled < len(design_fields):
        design_issues.append("故事蓝图缺少欲望、错误信念、危机选择或结局改变字段。")
    if len(loops) < 4:
        design_issues.append("至少需要四轮逐级加重的“行为—收益—后果”。")
    dimensions["story_design"] = _dimension(
        design_score,
        15.0,
        [f"蓝图字段 {filled}/{len(design_fields)}", f"行为后果循环 {len(loops)} 轮"],
        design_issues,
    )

    causal_shots = [
        shot for shot in shots if shot.cause.strip() and shot.effect.strip()
    ]
    causal_ratio = len(causal_shots) / len(shots)
    effects = [shot.effect.strip() for shot in shots if shot.effect.strip()]
    repeated_effects = sum(count - 1 for count in Counter(effects).values() if count > 1)
    causal_score = 18.0 * causal_ratio + (2.0 if repeated_effects == 0 else 0.0)
    causal_issues: list[str] = []
    if causal_ratio < 0.9:
        causal_issues.append("部分镜头缺少可追踪的 cause/effect，仍像并列事件。")
    if repeated_effects:
        causal_issues.append("多个镜头复用了相同结果，因果推进不够具体。")
    dimensions["causal_chain"] = _dimension(
        causal_score,
        20.0,
        [f"完整因果镜头 {len(causal_shots)}/{len(shots)}"],
        causal_issues,
    )

    beats = {shot.beat for shot in shots}
    essential = {
        NarrativeBeat.HOOK,
        NarrativeBeat.ROUTINE,
        NarrativeBeat.INCITING_INCIDENT,
        NarrativeBeat.ESCALATION,
        NarrativeBeat.MIDPOINT_REVERSAL,
        NarrativeBeat.CRISIS,
        NarrativeBeat.CHOICE,
        NarrativeBeat.CLIMAX,
        NarrativeBeat.CONSEQUENCE,
        NarrativeBeat.ECHO,
    }
    beat_coverage = len(beats & essential)
    loop_completeness = sum(
        bool(
            loop.trigger.strip()
            and loop.behavior.strip()
            and loop.immediate_reward.strip()
            and loop.delayed_cost.strip()
            and loop.affected_person.strip()
            and loop.escalation.strip()
        )
        for loop in loops
    )
    behavior_score = 9.0 * beat_coverage / len(essential) + min(
        6.0, loop_completeness * 1.5
    )
    behavior_issues: list[str] = []
    if beat_coverage < len(essential):
        missing = sorted(beat.value for beat in essential - beats)
        behavior_issues.append(f"缺少关键节拍：{', '.join(missing)}。")
    if loop_completeness < 4:
        behavior_issues.append("行为循环没有完整写出触发、收益、延迟代价与受影响者。")
    dimensions["behavior_and_beats"] = _dimension(
        behavior_score,
        15.0,
        [f"关键节拍 {beat_coverage}/{len(essential)}", f"完整行为循环 {loop_completeness} 轮"],
        behavior_issues,
    )

    tensions = [shot.tension for shot in shots]
    peak = max(tensions)
    peak_index = tensions.index(peak)
    unique_levels = len(set(tensions))
    direction_changes = sum(
        1
        for index in range(2, len(tensions))
        if (tensions[index] - tensions[index - 1])
        * (tensions[index - 1] - tensions[index - 2])
        < 0
    )
    late_peak = peak_index >= max(1, len(shots) // 2)
    release_after_peak = min(tensions[peak_index:]) <= peak - 3
    tension_score = (
        min(5.0, unique_levels)
        + (3.0 if peak >= 9 else peak / 3.0)
        + (2.5 if late_peak else 0.0)
        + (2.5 if release_after_peak else 0.0)
        + min(2.0, direction_changes * 0.5)
    )
    tension_issues: list[str] = []
    if unique_levels < 5:
        tension_issues.append("紧张度层级太少，听感容易匀速。")
    if not late_peak:
        tension_issues.append("最高压力出现过早，后半段缺少更大的选择。")
    if not release_after_peak:
        tension_issues.append("高潮后没有明显回落和余韵。")
    if direction_changes < 2:
        tension_issues.append("情绪曲线缺少喘息与反弹。")
    dimensions["tension_curve"] = _dimension(
        tension_score,
        15.0,
        [
            f"紧张度范围 {min(tensions)}–{peak}",
            f"峰值镜头 {peak_index + 1}/{len(shots)}",
            f"方向变化 {direction_changes} 次",
        ],
        tension_issues,
    )

    agency_beats = {
        shot.beat for shot in shots if shot.effect.strip() and shot.stakes.strip()
    }
    agency_required = {
        NarrativeBeat.CHOICE,
        NarrativeBeat.CLIMAX,
        NarrativeBeat.CONSEQUENCE,
    }
    agency_coverage = len(agency_beats & agency_required)
    charge_values = {shot.story_value_charge for shot in shots}
    agency_score = (
        8.0 * agency_coverage / len(agency_required)
        + (3.0 if design.crisis_choice.strip() else 0.0)
        + (2.0 if design.climax_action.strip() else 0.0)
        + (2.0 if {-1, 1}.issubset(charge_values) else 0.0)
    )
    agency_issues: list[str] = []
    if agency_coverage < len(agency_required):
        agency_issues.append("选择、高潮或代价没有同时写清风险和结果。")
    if not {-1, 1}.issubset(charge_values):
        agency_issues.append("故事价值没有经历清晰的正负翻转。")
    dimensions["agency_and_cost"] = _dimension(
        agency_score,
        15.0,
        [f"主动选择链 {agency_coverage}/{len(agency_required)}"],
        agency_issues,
    )

    locations = {shot.location.strip() for shot in shots if shot.location.strip()}
    lengths = [len(shot.narration) for shot in shots]
    chronology_starters = ("后来", "再后来", "到了", "从此")
    chronology_count = sum(
        shot.narration.startswith(chronology_starters) for shot in shots
    )
    length_spread = max(lengths) - min(lengths)
    specificity_score = (
        min(5.0, len(locations) * 0.6)
        + (3.0 if length_spread >= 12 else length_spread / 4.0)
        + (2.0 if chronology_count <= 2 else 0.0)
    )
    specificity_issues: list[str] = []
    if len(locations) < 6:
        specificity_issues.append("场景变化不足，具体生活行为不够可视化。")
    if chronology_count > 2:
        specificity_issues.append("过多使用“后来/到了某时”，仍有年表式叙述。")
    if length_spread < 12:
        specificity_issues.append("旁白句长过于整齐，缺少停顿和加速。")
    dimensions["specificity_and_pacing"] = _dimension(
        specificity_score,
        10.0,
        [
            f"独立场景 {len(locations)} 个",
            f"旁白长度跨度 {length_spread} 字",
            f"年表连接词 {chronology_count} 处",
        ],
        specificity_issues,
    )

    voice_lines = [line for shot in shots for line in shot.voice_lines]
    covered_shots = sum(bool(shot.voice_lines) for shot in shots)
    speakers = {line.speaker for line in voice_lines}
    emotions = {line.direction.emotion for line in voice_lines}
    intensities = [line.direction.intensity for line in voice_lines]
    intensity_spread = max(intensities) - min(intensities) if intensities else 0.0
    voice_score = (
        4.0 * covered_shots / len(shots)
        + min(2.0, len(speakers) * 0.5)
        + min(2.5, len(emotions) * 0.4)
        + (1.5 if intensity_spread >= 0.45 else intensity_spread * 3.0)
    )
    voice_issues: list[str] = []
    if covered_shots < len(shots):
        voice_issues.append("部分镜头没有逐句配音方向。")
    if len(speakers) < 3:
        voice_issues.append("说话角色少于三种，缺少人物声音对比。")
    if len(emotions) < 5:
        voice_issues.append("情绪标签少于五种，无法形成明显声音曲线。")
    if intensity_spread < 0.45:
        voice_issues.append("情绪强度跨度不足，响度与语速起伏会偏平。")
    dimensions["voice_direction"] = _dimension(
        voice_score,
        10.0,
        [
            f"有配音方向镜头 {covered_shots}/{len(shots)}",
            f"说话角色 {len(speakers)} 个",
            f"情绪类型 {len(emotions)} 种",
        ],
        voice_issues,
    )

    total = round(sum(item.score for item in dimensions.values()), 1)
    blocking = [
        issue
        for key in ("story_design", "causal_chain", "behavior_and_beats", "agency_and_cost")
        for issue in dimensions[key].issues
    ]
    return ScriptQualityReport(
        passed=total >= threshold and not blocking,
        total_score=total,
        threshold=threshold,
        dimensions=dimensions,
        blocking_issues=blocking,
    )


def revision_issues(report: ScriptQualityReport) -> list[str]:
    issues = [
        issue
        for dimension in report.dimensions.values()
        for issue in dimension.issues
    ]
    if report.total_score < report.threshold:
        issues.insert(
            0,
            f"本地量化得分 {report.total_score}/{report.threshold}，未达到发布线。",
        )
    return issues
