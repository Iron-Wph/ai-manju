from manju.life_copy import life_copy_episode
from manju.models import NarrativeBeat
from manju.story import evaluate_script


def test_life_copy_v2_passes_script_quality_gate():
    episode = life_copy_episode()
    report = evaluate_script(episode)
    assert report.passed
    assert report.total_score >= 90
    assert not report.blocking_issues


def test_life_copy_v2_has_behavior_cost_choice_and_echo():
    episode = life_copy_episode()
    beats = {shot.beat for shot in episode.shots}
    assert NarrativeBeat.MIDPOINT_REVERSAL in beats
    assert NarrativeBeat.CRISIS in beats
    assert NarrativeBeat.CHOICE in beats
    assert NarrativeBeat.CLIMAX in beats
    assert NarrativeBeat.ECHO in beats
    assert all(shot.cause and shot.effect for shot in episode.shots)


def test_life_copy_v2_voice_curve_is_not_flat():
    episode = life_copy_episode()
    lines = [line for shot in episode.shots for line in shot.voice_lines]
    assert len({line.speaker for line in lines}) >= 5
    assert len({line.direction.emotion for line in lines}) >= 7
    intensities = [line.direction.intensity for line in lines]
    assert max(intensities) - min(intensities) >= 0.5
