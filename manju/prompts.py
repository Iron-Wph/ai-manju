from __future__ import annotations

import json

from .models import Character, Episode, Shot, StoryDesign


def character_prompt(episode: Episode, character: Character) -> str:
    return (
        f"{episode.style_bible}. Character design sheet, full body front view, "
        f"clean neutral studio background. {character.description}. "
        f"Identity anchor: {character.visual_anchor}. "
        "single character, clear face, complete body, consistent costume, "
        "professional Chinese animation concept art, no text, no logo."
    )


def frame_prompt(
    episode: Episode,
    shot: Shot,
    characters: list[Character],
) -> str:
    anchors = " ".join(
        f"{character.name}: {character.visual_anchor}."
        for character in characters
    )
    return (
        f"{episode.style_bible}. {anchors} {shot.frame_prompt}. "
        "Vertical 9:16 cinematic composition, expressive visual storytelling, "
        "clean 2D cel shading, preserve the referenced character identity and "
        "costume exactly, no captions, no speech bubbles, no logo."
    )


def motion_prompt(shot: Shot) -> str:
    return (
        f"{shot.motion_prompt}. Subtle natural motion, cinematic restraint. "
        "Keep the face, hairstyle, costume, body proportions, camera angle and "
        "background layout stable. No scene change."
    )


def story_design_prompt(source_text: str) -> str:
    return f"""
你是短片编剧和故事编辑。先不要写分镜，也不要写漂亮空话。
请把用户题材设计成一份严格 JSON 的“因果故事蓝图”，不要使用 Markdown。

创作原则：
- 主角必须有一个可反复观察的习惯性行为，不得只按年龄罗列经历。
- 至少设计 4 组“触发→具体行为→短期收益→延迟代价→受影响的人”。
- 同一习惯必须逐次升级：小代价、关系代价、不可回避的危机。
- 中点要让主角原先相信的东西反过来伤害他。
- 高潮必须由主角作出有代价的选择，不能靠好运或旁人拯救。
- 结局既呈现改变带来的所得，也保留现实损失。
- 主题只能从行为和后果中生长，禁止先写鸡汤再配事件。

严格输出以下结构：
{{
  "premise":"...",
  "hook_question":"观众为什么要继续看",
  "protagonist_want":"主角自认为想得到什么",
  "protagonist_need":"主角真正需要学会什么",
  "false_belief":"驱动错误行为的信念",
  "core_habit":"可被拍出来的反复行为",
  "stakes":"继续这样做最终会失去什么",
  "inciting_incident":"第一次打破日常的事件",
  "midpoint_reversal":"旧办法带来反噬的具体事件",
  "crisis_choice":"两个都要付代价的选择",
  "climax_action":"主角做出的不可撤回行动",
  "ending_change":"行为如何改变，以及现实损失",
  "theme":"一句非说教式主题",
  "behavior_consequences":[
    {{
      "trigger":"...",
      "behavior":"具体动作",
      "immediate_reward":"当下得到什么",
      "delayed_cost":"后来造成什么后果",
      "affected_person":"谁受到影响",
      "escalation":"这一轮如何比上一轮更严重"
    }}
  ],
  "target_tension_curve":[6,3,4,5,6,7,5,7,8,9,10,8,6,4]
}}

题材或原始素材：
{source_text}
""".strip()


def episode_planning_prompt(source_text: str, design: StoryDesign) -> str:
    design_json = json.dumps(
        design.model_dump(mode="json"), ensure_ascii=False, indent=2
    )
    return f"""
你是竖屏动态漫导演。依据已经锁定的故事蓝图，写成严格 JSON 的可拍分镜，
不要使用 Markdown，不得擅自改掉蓝图中的行为—后果因果链。

成片约束：
- 9:16、90–150 秒、14–18 镜，每镜 5–12 秒。
- 前 3 秒抛出反常识问题或危险承诺；第 2 镜前建立观看悬念。
- 镜头序列必须覆盖 hook、imprint、routine、reward、
  inciting_incident、escalation、midpoint_reversal、crisis、choice、
  climax、consequence、resolution、echo 中至少 10 种。
- 每个镜头必须填写 cause 和 effect；相邻镜头应当是“因此/但是”关系，
  不能连续用“后来、到了某岁、再后来”串成年表。
- 至少三次拍出 core_habit 的具体动作，且后果一次比一次重。
- tension 使用 0–10；需要明显起伏，峰值在 choice 或 climax，结尾回落。
- narration 每镜 18–70 个中文字符，长短句交替，关键处允许停顿。
- voice_lines 将 narration 拆成真实发声顺序。旁白、主角和关键关系人物
  应分角色；emotion 只能从 neutral、warm、joy、tension、urgency、
  hurt、shame、anger、fear、resolve、relief 中选择。
- 情绪强度、语速、音调和响度应随剧情变化；rate/pitch_semitones/
  volume_db 可填 null 让系统按 emotion 自动导演。
- frame_prompt 和 motion_prompt 用流畅英文，画面必须拍具体动作或后果，
  不要只拍人物站着回忆。
- 只给 3–5 个常驻角色。seed 为非负整数。动态镜头不超过总镜头的 40%。

JSON 顶层必须符合 Episode：
{{
  "episode_id":"E001",
  "title":"...",
  "logline":"...",
  "style_bible":"英文统一美术风格",
  "output_ratio":"9:16",
  "output_width":1080,
  "output_height":1920,
  "fps":24,
  "story_design": {design_json},
  "characters":[
    {{
      "character_id":"char_x",
      "name":"...",
      "description":"英文外观描述",
      "visual_anchor":"英文一致性锚点",
      "voice":"zh-CN-XiaoxiaoNeural"
    }}
  ],
  "shots":[
    {{
      "shot_id":"E001_SC01_SH01",
      "duration_s":7,
      "narrative_function":"本镜如何改变故事",
      "narration":"完整字幕文本",
      "beat":"hook",
      "cause":"本镜发生的原因",
      "effect":"本镜造成且下一镜继承的结果",
      "stakes":"此刻可能失去什么",
      "story_value":"本镜发生正负变化的价值，例如信任",
      "story_value_charge":-1,
      "tension":6,
      "voice_lines":[
        {{
          "speaker":"旁白",
          "text":"...",
          "character_id":null,
          "voice":"zh-CN-XiaoxiaoNeural",
          "direction":{{
            "emotion":"tension",
            "intensity":0.7,
            "rate":null,
            "pitch_semitones":null,
            "volume_db":null,
            "pause_after_s":0.2,
            "delivery":"压低声音，末尾留悬念"
          }}
        }}
      ],
      "character_ids":["char_x"],
      "location":"...",
      "frame_prompt":"English visual prompt",
      "motion_prompt":"English motion and camera prompt",
      "negative_prompt":"identity drift, outfit change, extra limbs, text, logo",
      "render_mode":"still_motion",
      "seed":1001
    }}
  ]
}}

原始素材：
{source_text}

锁定的故事蓝图：
{design_json}
""".strip()


def episode_revision_prompt(
    source_text: str,
    episode: Episode,
    quality_issues: list[str],
) -> str:
    episode_json = json.dumps(
        episode.model_dump(mode="json"), ensure_ascii=False, indent=2
    )
    issues = "\n".join(f"- {issue}" for issue in quality_issues)
    return f"""
你是严格的故事编辑。下面的竖屏短片没有通过质量门槛，请重写为完整 Episode
JSON，不要使用 Markdown。保留题材、角色视觉锚点和 story_design 的核心命题，
但允许重排、合并或新增镜头。

必须修复：
{issues}

统一审校标准：
- 每一次关键变化都能追溯到主角先前的具体行为；
- 行为反复出现但场景和代价升级，不重复同一句道理；
- 中点反转、危机两难、付代价的主动选择、结尾回响都清晰；
- 紧张度有波峰和喘息，不是匀速上升，也不是全程平；
- 台词可说、短而具体；不同角色声音与情绪方向可区分；
- 删除空洞金句，金句必须是前面事件的结论。

原始素材：
{source_text}

待修订 Episode：
{episode_json}
""".strip()


def planning_prompt(source_text: str) -> str:
    """Backward-compatible one-shot prompt used by older callers/tests."""
    return episode_planning_prompt(source_text, StoryDesign())
