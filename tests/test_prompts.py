from manju.demo import demo_episode
from manju.prompts import (
    character_prompt,
    episode_planning_prompt,
    frame_prompt,
    motion_prompt,
    story_design_prompt,
)


def test_prompts_include_identity_constraints():
    episode = demo_episode()
    character = episode.characters[0]
    shot = episode.shots[0]
    assert character.visual_anchor in character_prompt(episode, character)
    frame = frame_prompt(episode, shot, [character])
    assert "preserve the referenced character identity" in frame
    motion = motion_prompt(shot)
    assert "Keep the face" in motion


def test_story_prompts_require_causality_and_voice_direction():
    design_prompt = story_design_prompt("一个不会拒绝别人的人")
    assert "短期收益" in design_prompt
    assert "延迟代价" in design_prompt
    episode_prompt = episode_planning_prompt(
        "一个不会拒绝别人的人",
        demo_episode().story_design,
    )
    assert "cause" in episode_prompt
    assert "effect" in episode_prompt
    assert "voice_lines" in episode_prompt
