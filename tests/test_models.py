from manju.demo import demo_episode
from manju.life_copy import life_copy_episode


def test_demo_episode_contract():
    episode = demo_episode()
    assert episode.episode_id == "E001"
    assert len(episode.shots) == 12
    assert episode.duration_s == 60
    assert len(episode.characters) == 1
    assert sum(shot.render_mode == "image_to_video" for shot in episode.shots) == 8


def test_shot_ids_are_unique():
    episode = demo_episode()
    ids = [shot.shot_id for shot in episode.shots]
    assert len(ids) == len(set(ids))


def test_life_copy_episode_has_original_vertical_shape():
    episode = life_copy_episode()
    assert episode.title == "都可以先生"
    assert len(episode.shots) == 17
    assert episode.duration_s == 144
    assert episode.output_ratio == "9:16"
    assert sum(
        shot.render_mode.value == "image_to_video" for shot in episode.shots
    ) == 6
    assert len(episode.story_design.behavior_consequences) == 4
    assert max(shot.tension for shot in episode.shots) == 10
