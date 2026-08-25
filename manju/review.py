from __future__ import annotations

from pathlib import Path

from jinja2 import Template

from .models import Episode


TEMPLATE = Template(
    """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{{ episode.title }} · 镜头审片</title>
<style>
body{margin:0;background:#0d1117;color:#e6edf3;font:14px/1.55 system-ui}
header{position:sticky;top:0;z-index:2;padding:18px 24px;background:#0d1117ee;border-bottom:1px solid #30363d}
h1{margin:0 0 4px;font-size:22px}.meta{color:#8b949e}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:18px;padding:22px}
article{background:#161b22;border:1px solid #30363d;border-radius:12px;overflow:hidden}
img,video{display:block;width:100%;aspect-ratio:9/16;object-fit:cover;background:#010409}
.body{padding:14px}.id{color:#58a6ff;font-weight:700}.line{font-size:16px;margin:8px 0}
.tag{display:inline-block;padding:2px 8px;border-radius:10px;background:#238636;color:white}
.beat{display:inline-block;padding:2px 8px;border-radius:10px;background:#1f6feb;color:white}
.tension{color:#f2cc60;font-weight:700}.cause{margin-top:8px;color:#a5d6ff}
details{color:#8b949e;margin-top:8px}pre{white-space:pre-wrap;font-size:11px}
</style>
</head>
<body>
<header><h1>{{ episode.title }}</h1>
<div class="meta">{{ episode.shots|length }} 镜 · {{ episode.duration_s }} 秒 · {{ episode.output_width }}×{{ episode.output_height }}</div></header>
<main>
{% for shot in episode.shots %}
<article>
{% if shot.video.local_path %}
<video controls src="../{{ shot.video.local_path }}"></video>
{% elif shot.frame.local_path %}
<img src="../{{ shot.frame.local_path }}" alt="{{ shot.shot_id }}">
{% endif %}
<div class="body">
<div><span class="id">{{ shot.shot_id }}</span> <span class="tag">{{ shot.render_mode }}</span> <span class="beat">{{ shot.beat }}</span></div>
<div class="line">{{ shot.narration }}</div>
<div><span class="tension">张力 {{ shot.tension }}/10</span> · {{ shot.narrative_function }}</div>
<div class="cause">因：{{ shot.cause }}<br>果：{{ shot.effect }}</div>
{% if shot.voice_lines %}
<details><summary>声音导演（{{ shot.voice_lines|length }} 句）</summary>
{% for line in shot.voice_lines %}
<div>{{ line.speaker }} · {{ line.direction.emotion }} {{ "%.1f"|format(line.direction.intensity) }}：{{ line.text }}</div>
{% endfor %}
</details>
{% endif %}
<details><summary>提示词</summary><pre>{{ shot.frame_prompt }}

{{ shot.motion_prompt }}</pre></details>
</div>
</article>
{% endfor %}
</main>
</body></html>"""
)


def generate_review_page(episode: Episode, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        TEMPLATE.render(episode=episode),
        encoding="utf-8",
    )
