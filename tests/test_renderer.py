from manju.demo import demo_episode
from manju.renderer import ass_time, wrap_subtitle, write_ass


def test_ass_time():
    assert ass_time(0) == "0:00:00.00"
    assert ass_time(65.25) == "0:01:05.25"


def test_ass_contains_all_subtitles(tmp_path):
    episode = demo_episode()
    target = tmp_path / "subtitles.ass"
    write_ass(episode, target)
    text = target.read_text(encoding="utf-8-sig")
    assert "AI生成内容" in text
    assert episode.title in text
    for shot in episode.shots:
        assert wrap_subtitle(shot.narration).replace("\n", r"\N") in text


def test_wrap_subtitle_breaks_long_chinese_at_punctuation():
    text = "你没成为时代封面，却为一些人的青春亮过灯。副本结束，海风仍替你翻页。"
    wrapped = wrap_subtitle(text)
    assert all(len(line) <= 16 for line in wrapped.splitlines())
    assert wrapped.replace("\n", "") == text
