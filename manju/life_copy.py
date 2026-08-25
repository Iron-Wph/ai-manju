from __future__ import annotations

from .models import (
    BehaviorConsequence,
    Character,
    Emotion,
    Episode,
    NarrativeBeat,
    RenderMode,
    Shot,
    StoryDesign,
    VoiceDirection,
    VoiceLine,
)


NARRATOR_VOICE = "zh-CN-YunyangNeural"
MALE_VOICE = "zh-CN-YunxiNeural"
YOUNG_VOICE = "zh-CN-XiaoyiNeural"
FEMALE_VOICE = "zh-CN-XiaoxiaoNeural"


def _line(
    speaker: str,
    text: str,
    emotion: Emotion,
    intensity: float,
    *,
    character_id: str | None = None,
    voice: str | None = None,
    delivery: str = "",
    pause_after_s: float = 0.18,
    rate: int | None = None,
    pitch_semitones: float | None = None,
    volume_db: float | None = None,
) -> VoiceLine:
    return VoiceLine(
        speaker=speaker,
        text=text,
        character_id=character_id,
        voice=voice,
        direction=VoiceDirection(
            emotion=emotion,
            intensity=intensity,
            rate=rate,
            pitch_semitones=pitch_semitones,
            volume_db=volume_db,
            pause_after_s=pause_after_s,
            delivery=delivery,
        ),
    )


def life_copy_script() -> str:
    return """《都可以先生》
今天体验的人生副本是：一辈子不会拒绝任何人的一生。

九岁时，弟弟打碎花瓶，你替他认错。母亲摸着你的头说，还是你懂事。
你第一次发现，只要把委屈咽回去，就能换来喜欢。

上学替同学抄笔记，工作替同事收烂摊子，聚餐永远回答“都可以”。
每个人都夸你靠谱。可你的时间、功劳和家人，总被排在最后。

结婚纪念日，同事临时求你代班。你说只耽误一小时，回家时蛋糕已经化了。
项目出错，老板要你替团队认责。你又说了“好”，处分进了档案，
真正犯错的人却踩着你的方案升了职。

妻子第一次把你的好翻译给你听：你不是对所有人都好，你只是最敢亏待我们。

你答应去看女儿演出，却又被一句“就帮最后一次”留在公司。
台上，女儿盯着那把空椅子，忘了台词。她问：爸爸，我也要像你一样懂事吗？

第二天，老板把晋升和背锅一起推到你面前。你可以继续做人人喜欢的好人，
也可以第一次让别人失望。

会议上，你打开证据，说：这不是我的责任，我也不会再替别人签字。
你失去晋升，被调去冷部门；同事说你变了。

可这一次，你准时坐进女儿台下。后来母亲住院，你照顾她，也要求兄妹共同排班。
有人说你自私，你终于没有急着解释。

你失去过好评、机会和几个只爱你顺从的人，却没再把最重要的人排在最后。
副本结束。真正的善良，不该拿自己的一生垫付。"""


def _story_design() -> StoryDesign:
    return StoryDesign(
        premise="一个把“被需要”误认成“被爱”的人，用一生学习有边界地善良。",
        hook_question="如果你从不拒绝任何人，最后最先失去的会是谁？",
        protagonist_want="成为所有人口中懂事、可靠、不会添麻烦的好人。",
        protagonist_need="明白拒绝不是伤害，边界才让善意能够长久。",
        false_belief="只要让别人满意，自己就不会被抛下。",
        core_habit="别人一开口，他就先说“好”，再牺牲自己的时间、功劳和承诺。",
        stakes="职业信用被消耗，伴侣失望，女儿学会压抑需求，最终失去亲密关系。",
        inciting_incident="他为同事代班，第一次缺席与妻子的结婚纪念日。",
        midpoint_reversal="替团队背锅后，真正犯错的人拿走了晋升，妻子指出他的好只是在亏待家人。",
        crisis_choice="接受老板的背锅换晋升，或公开证据、失去机会并承担被孤立的代价。",
        climax_action="在会议上拒绝认责，出示证据，并明确不再替别人签字。",
        ending_change="他仍然照顾别人，但开始限定时间、分配责任；失去晋升和部分关系，修复了家庭信任。",
        theme="没有边界的善良，会把最亲近的人变成最容易被牺牲的人。",
        behavior_consequences=[
            BehaviorConsequence(
                trigger="弟弟打碎花瓶，母亲追问责任。",
                behavior="九岁的他替弟弟认错，把害怕和委屈咽回去。",
                immediate_reward="母亲夸他懂事，并给了他拥抱。",
                delayed_cost="他把压抑自己与获得爱绑定在一起。",
                affected_person="童年的自己",
                escalation="从一次谎言变成日后自动答应所有请求的底层规则。",
            ),
            BehaviorConsequence(
                trigger="同事临时请求代班，恰逢结婚纪念日。",
                behavior="他取消家庭约定，回复“没事，我来”。",
                immediate_reward="同事和主管称赞他靠谱。",
                delayed_cost="妻子独自等到蛋糕融化，家庭承诺第一次被明确破坏。",
                affected_person="妻子",
                escalation="代价从自己的时间扩大到伴侣的信任。",
            ),
            BehaviorConsequence(
                trigger="团队项目出错，老板要求有人认责。",
                behavior="他替团队签下责任说明，没有留下真实责任证据。",
                immediate_reward="当场避免冲突，老板承诺以后补偿。",
                delayed_cost="处分进入档案，犯错同事凭他的方案升职。",
                affected_person="自己与妻子",
                escalation="代价从关系失约升级为可记录的职业损失。",
            ),
            BehaviorConsequence(
                trigger="女儿演出前，同事说“只帮最后一次”。",
                behavior="他留在公司改方案，让家人继续等待。",
                immediate_reward="项目按时提交，他再次避免让同事失望。",
                delayed_cost="女儿面对空椅子忘词，并开始模仿他的自我压抑。",
                affected_person="女儿",
                escalation="错误模式开始传给下一代，危机已不可继续拖延。",
            ),
        ],
        target_tension_curve=[6, 3, 4, 5, 6, 7, 5, 8, 7, 9, 6, 9, 10, 8, 5, 4, 3],
    )


def life_copy_episode() -> Episode:
    style = (
        "original Chinese 2D editorial animation, expressive hand-drawn "
        "characters, clean charcoal contours, restrained cel shading, tactile "
        "paper grain, muted blue-gray office palette contrasted with warm amber "
        "family light, cinematic vertical framing, psychologically precise "
        "gestures, recurring empty-chair motif, no resemblance to existing IP"
    )
    child = Character(
        character_id="char_you_child",
        name="童年的你",
        description=(
            "9-year-old Chinese boy, gentle round face, short black hair, "
            "mustard school sweater over white shirt, navy shorts, habitually "
            "clasped hands and lowered shoulders"
        ),
        visual_anchor=(
            "round face, short black hair, mustard school sweater, navy shorts, "
            "clasped hands"
        ),
        voice=YOUNG_VOICE,
    )
    adult = Character(
        character_id="char_you_adult",
        name="成年的你",
        description=(
            "35-year-old Chinese man, same gentle round face, short neat black "
            "hair, thin rectangular glasses, pale blue office shirt, charcoal "
            "trousers, brown watch, polite restrained posture"
        ),
        visual_anchor=(
            "gentle round face, thin rectangular glasses, pale blue shirt, "
            "charcoal trousers, brown watch"
        ),
        voice=MALE_VOICE,
    )
    elder = Character(
        character_id="char_you_elder",
        name="年长的你",
        description=(
            "58-year-old Chinese man, older version of the same round-faced "
            "person, gray temples, thin rectangular glasses, moss cardigan, "
            "brown watch, calmer upright posture"
        ),
        visual_anchor=(
            "same round face, gray temples, thin rectangular glasses, moss "
            "cardigan, brown watch"
        ),
        voice=MALE_VOICE,
    )
    wife = Character(
        character_id="char_wife",
        name="妻子",
        description=(
            "34-year-old Chinese woman, shoulder-length dark chestnut hair, "
            "warm observant eyes, rust-red knit cardigan, cream blouse, simple "
            "silver ring"
        ),
        visual_anchor=(
            "shoulder-length dark chestnut hair, rust-red cardigan, cream "
            "blouse, silver ring"
        ),
        voice=FEMALE_VOICE,
    )
    wife_elder = Character(
        character_id="char_wife_elder",
        name="年长的妻子",
        description=(
            "57-year-old Chinese woman, older version of the same woman, "
            "shoulder-length dark hair with soft gray strands, warm observant "
            "eyes, rust-red cardigan, cream blouse, simple silver ring"
        ),
        visual_anchor=(
            "same warm observant eyes, shoulder-length dark hair with gray "
            "strands, rust-red cardigan, cream blouse, silver ring"
        ),
        voice=FEMALE_VOICE,
    )
    daughter = Character(
        character_id="char_daughter",
        name="女儿",
        description=(
            "8-year-old Chinese girl, two low black ponytails, expressive dark "
            "eyes, sunflower-yellow stage dress, small paper star hair clip"
        ),
        visual_anchor=(
            "two low ponytails, sunflower-yellow dress, paper star hair clip"
        ),
        voice=YOUNG_VOICE,
    )
    daughter_adult = Character(
        character_id="char_daughter_adult",
        name="成年的女儿",
        description=(
            "28-year-old Chinese woman, grown version of the same daughter, "
            "dark hair in a low ponytail, expressive dark eyes, mustard-yellow "
            "blouse, tiny paper-star pendant"
        ),
        visual_anchor=(
            "expressive dark eyes, low dark ponytail, mustard-yellow blouse, "
            "tiny paper-star pendant"
        ),
        voice=FEMALE_VOICE,
    )
    boss = Character(
        character_id="char_boss",
        name="老板",
        description=(
            "48-year-old Chinese male manager, square face, side-parted black "
            "hair, dark navy suit, burgundy tie, steel watch, controlled smile"
        ),
        visual_anchor=(
            "square face, side-parted hair, navy suit, burgundy tie, steel watch"
        ),
        voice=MALE_VOICE,
    )

    shots = [
        Shot(
            shot_id="E001_SC01_SH01",
            duration_s=8.0,
            narrative_function="用悖论式承诺建立副本规则和终局危险",
            narration="今天体验的人生副本是：一辈子不会拒绝任何人。你会得到所有人的好评——除了最亲近的人。",
            beat=NarrativeBeat.HOOK,
            cause="你把被需要误认成被爱。",
            effect="观众知道这份好人习惯最终会伤害亲密关系。",
            stakes="一生的关系排序",
            story_value="他人认可",
            story_value_charge=1,
            tension=6,
            voice_lines=[
                _line(
                    "旁白",
                    "今天体验的人生副本是：一辈子不会拒绝任何人。",
                    Emotion.TENSION,
                    0.72,
                    voice=NARRATOR_VOICE,
                    delivery="前半句清晰克制，冒号后放慢",
                    pause_after_s=0.35,
                ),
                _line(
                    "旁白",
                    "你会得到所有人的好评——除了最亲近的人。",
                    Emotion.HURT,
                    0.64,
                    voice=NARRATOR_VOICE,
                    delivery="“除了”前停顿，结尾压低",
                    pause_after_s=0.28,
                ),
            ],
            character_ids=["char_you_adult", "char_wife", "char_daughter"],
            location="被人群包围的灰色办公室",
            frame_prompt=(
                "An adult Chinese office worker stands surrounded by many "
                "outstretched hands holding unfinished folders while, far behind "
                "him, his wife and daughter wait beside one empty warm chair; "
                "visual contrast between public approval and private absence"
            ),
            motion_prompt=(
                "Hands slowly pass more folders toward him; he accepts one, "
                "while focus racks to the wife and daughter beside the empty chair"
            ),
            render_mode=RenderMode.IMAGE_TO_VIDEO,
            seed=3101,
        ),
        Shot(
            shot_id="E001_SC02_SH02",
            duration_s=9.0,
            narrative_function="展示错误信念如何在童年被奖励",
            narration="九岁，弟弟打碎花瓶。你抢先说：“是我碰的。”母亲摸摸你的头：“还是你懂事。”",
            beat=NarrativeBeat.IMPRINT,
            cause="弟弟打碎花瓶后害怕受罚。",
            effect="你第一次把替人承担和获得母爱绑定。",
            stakes="自我价值的形成",
            story_value="安全感",
            story_value_charge=1,
            tension=3,
            voice_lines=[
                _line(
                    "旁白",
                    "九岁，弟弟打碎花瓶。你抢先开了口。",
                    Emotion.NEUTRAL,
                    0.35,
                    voice=NARRATOR_VOICE,
                    pause_after_s=0.18,
                ),
                _line(
                    "童年的你",
                    "是我碰的。",
                    Emotion.FEAR,
                    0.48,
                    character_id="char_you_child",
                    delivery="很轻，尾音发虚",
                    pause_after_s=0.22,
                ),
                _line(
                    "母亲",
                    "还是你懂事。",
                    Emotion.WARM,
                    0.45,
                    voice=FEMALE_VOICE,
                    pitch_semitones=0.8,
                    delivery="带安慰，但无意中完成奖励",
                    pause_after_s=0.25,
                ),
            ],
            character_ids=["char_you_child"],
            location="童年客厅的碎花瓶旁",
            frame_prompt=(
                "A nine-year-old Chinese boy in a mustard school sweater stands "
                "in front of a shattered ceramic vase, shielding a smaller "
                "brother outside the frame; an adult woman's hand gently touches "
                "his head while his clasped fingers reveal fear"
            ),
            motion_prompt=(
                "The mother's hand pats his hair; his shoulders relax but his "
                "clasped fingers tighten, slow close push toward the hidden tension"
            ),
            render_mode=RenderMode.STILL_MOTION,
            seed=3102,
        ),
        Shot(
            shot_id="E001_SC03_SH03",
            duration_s=7.0,
            narrative_function="建立可反复辨认的讨好行为",
            narration="从那以后，值日没人来，你扫；小组作业没人写，你补。只要有人皱眉，你就先说：“我来。”",
            beat=NarrativeBeat.ROUTINE,
            cause="童年的奖励让你害怕别人失望。",
            effect="同学习惯把责任推给你，你也习惯用付出来换安稳。",
            stakes="时间与边界",
            story_value="归属感",
            story_value_charge=1,
            tension=4,
            voice_lines=[
                _line(
                    "旁白",
                    "值日没人来，你扫；小组作业没人写，你补。",
                    Emotion.NEUTRAL,
                    0.42,
                    voice=NARRATOR_VOICE,
                    rate=2,
                    delivery="节奏稍快，像动作清单",
                    pause_after_s=0.12,
                ),
                _line(
                    "童年的你",
                    "我来。",
                    Emotion.WARM,
                    0.4,
                    character_id="char_you_child",
                    delivery="抢在别人开口前回答",
                    pause_after_s=0.2,
                ),
                _line(
                    "旁白",
                    "只要有人皱眉，这两个字就会自动跑出来。",
                    Emotion.TENSION,
                    0.48,
                    voice=NARRATOR_VOICE,
                    pause_after_s=0.2,
                ),
            ],
            character_ids=["char_you_child"],
            location="放学后的空教室",
            frame_prompt=(
                "The same schoolboy sweeps an empty classroom with one hand "
                "while completing a group poster with the other; several named "
                "desks are empty, late sunlight and a pile of abandoned tasks"
            ),
            motion_prompt=(
                "Dust moves through sunset light; he switches from broom to pen "
                "without resting, brisk montage-like camera slide"
            ),
            render_mode=RenderMode.STILL_MOTION,
            seed=3103,
        ),
        Shot(
            shot_id="E001_SC04_SH04",
            duration_s=7.0,
            narrative_function="给出坏习惯的短期奖励，让选择具有诱惑",
            narration="工作后，你的回复永远是“好的”。凌晨两点替同事改完方案，第二天全组都夸你靠谱。",
            beat=NarrativeBeat.REWARD,
            cause="你已经把快速答应变成自动反应。",
            effect="赞美强化了过度承担，团队开始默认你会收尾。",
            stakes="休息与职业边界",
            story_value="职场认可",
            story_value_charge=1,
            tension=5,
            voice_lines=[
                _line(
                    "成年的你",
                    "好的，我来。",
                    Emotion.WARM,
                    0.38,
                    character_id="char_you_adult",
                    delivery="下意识地快答",
                    pause_after_s=0.12,
                ),
                _line(
                    "旁白",
                    "凌晨两点，你替同事改完方案。",
                    Emotion.NEUTRAL,
                    0.43,
                    voice=NARRATOR_VOICE,
                    pause_after_s=0.15,
                ),
                _line(
                    "同事们",
                    "还是你靠谱！",
                    Emotion.JOY,
                    0.66,
                    voice=FEMALE_VOICE,
                    rate=3,
                    pause_after_s=0.2,
                ),
            ],
            character_ids=["char_you_adult"],
            location="凌晨两点的开放办公室",
            frame_prompt=(
                "The adult man works alone under cold office lights at 2 a.m., "
                "three colleagues' unfinished folders stacked beside his laptop, "
                "his phone filled with abstract approval icons, untouched dinner"
            ),
            motion_prompt=(
                "Clock second hand advances, screen light flickers across tired "
                "eyes, a new folder slides onto the pile, slow tightening shot"
            ),
            render_mode=RenderMode.STILL_MOTION,
            seed=3104,
        ),
        Shot(
            shot_id="E001_SC05_SH05",
            duration_s=9.0,
            narrative_function="让坏习惯第一次明确伤害家庭承诺",
            narration="结婚纪念日，同事求你代班。你说只晚一小时。回家时，蜡烛烧尽，奶油已经塌了。",
            beat=NarrativeBeat.INCITING_INCIDENT,
            cause="同事临时求助，而你无法承受拒绝带来的尴尬。",
            effect="妻子第一次独自承担你对外人的承诺。",
            stakes="婚姻信任",
            story_value="家庭承诺",
            story_value_charge=-1,
            tension=6,
            voice_lines=[
                _line(
                    "成年的你",
                    "就一小时，我很快回来。",
                    Emotion.WARM,
                    0.48,
                    character_id="char_you_adult",
                    delivery="带歉意，但说得过于熟练",
                    pause_after_s=0.2,
                ),
                _line(
                    "旁白",
                    "回家时，蜡烛烧尽，奶油已经塌了。",
                    Emotion.HURT,
                    0.58,
                    voice=NARRATOR_VOICE,
                    rate=2,
                    pause_after_s=0.28,
                ),
                _line(
                    "妻子",
                    "没关系，菜我收了。",
                    Emotion.HURT,
                    0.52,
                    character_id="char_wife",
                    delivery="平静到没有争吵，短停顿后说后半句",
                    pause_after_s=0.25,
                ),
            ],
            character_ids=["char_you_adult", "char_wife"],
            location="深夜的结婚纪念日餐桌",
            frame_prompt=(
                "A late anniversary table: collapsed cream cake, burned-out "
                "candles and two cold plates; the wife quietly clears dishes as "
                "the adult man enters holding an office folder, warm room gone dim"
            ),
            motion_prompt=(
                "A final thread of candle smoke curls upward; she removes the "
                "second plate without looking at him, slow static emotional frame"
            ),
            render_mode=RenderMode.IMAGE_TO_VIDEO,
            seed=3105,
        ),
        Shot(
            shot_id="E001_SC06_SH06",
            duration_s=9.0,
            narrative_function="把讨好升级为可记录的职业损失",
            narration="项目出错，老板把责任书推给你：“年轻人，多担待。”你看见真正犯错的人低着头，还是签了字。",
            beat=NarrativeBeat.ESCALATION,
            cause="老板利用了你一贯不制造冲突的名声。",
            effect="处分进入你的档案，犯错者没有承担后果。",
            stakes="职业信用",
            story_value="公平",
            story_value_charge=-1,
            tension=7,
            voice_lines=[
                _line(
                    "老板",
                    "年轻人，多担待。以后不会亏待你。",
                    Emotion.TENSION,
                    0.62,
                    character_id="char_boss",
                    pitch_semitones=-2.0,
                    volume_db=1.5,
                    delivery="不提高音量，用承诺施压",
                    pause_after_s=0.22,
                ),
                _line(
                    "旁白",
                    "你看见真正犯错的人低着头，还是签了字。",
                    Emotion.SHAME,
                    0.7,
                    voice=NARRATOR_VOICE,
                    rate=-2,
                    pause_after_s=0.25,
                ),
                _line(
                    "成年的你",
                    "好。",
                    Emotion.SHAME,
                    0.6,
                    character_id="char_you_adult",
                    volume_db=-4.0,
                    delivery="几乎听不见",
                    pause_after_s=0.25,
                ),
            ],
            character_ids=["char_you_adult", "char_boss"],
            location="玻璃会议室的责任书前",
            frame_prompt=(
                "In a glass meeting room, the navy-suited manager pushes a "
                "responsibility form and pen toward the bespectacled employee; a "
                "guilty coworker avoids eye contact in the blurred background"
            ),
            motion_prompt=(
                "The document slides across the table; his pen hovers, then "
                "touches paper while the guilty coworker exhales in the background"
            ),
            render_mode=RenderMode.IMAGE_TO_VIDEO,
            seed=3106,
        ),
        Shot(
            shot_id="E001_SC07_SH07",
            duration_s=7.0,
            narrative_function="兑现职业代价并给中点前一次低谷喘息",
            narration="三个月后，晋升名单上是那个同事。你的处分还在档案里。你第一个鼓掌，还替他订了庆功蛋糕。",
            beat=NarrativeBeat.CONSEQUENCE,
            cause="你替别人认责，真实功劳与责任都被改写。",
            effect="坏习惯不再只是辛苦，而是直接夺走职业机会。",
            stakes="晋升与自尊",
            story_value="职业回报",
            story_value_charge=-1,
            tension=5,
            voice_lines=[
                _line(
                    "旁白",
                    "三个月后，升职的是那个同事。你的处分还在档案里。",
                    Emotion.HURT,
                    0.65,
                    voice=NARRATOR_VOICE,
                    pause_after_s=0.18,
                ),
                _line(
                    "旁白",
                    "你第一个鼓掌，还替他订了庆功蛋糕。",
                    Emotion.SHAME,
                    0.56,
                    voice=NARRATOR_VOICE,
                    delivery="轻微反讽，不夸张",
                    pause_after_s=0.25,
                ),
            ],
            character_ids=["char_you_adult"],
            location="同事晋升的庆功会",
            frame_prompt=(
                "The adult man is the first to clap at a coworker's promotion "
                "celebration while holding a cake receipt; behind his polite "
                "smile, a personnel folder with a red mark rests on his desk"
            ),
            motion_prompt=(
                "Others cheer in soft focus; his clapping slows, camera lowers "
                "from the celebration to the marked personnel folder"
            ),
            render_mode=RenderMode.STILL_MOTION,
            seed=3107,
        ),
        Shot(
            shot_id="E001_SC08_SH08",
            duration_s=9.0,
            narrative_function="让伴侣击碎主角对‘好人’的自我解释",
            narration="妻子没有安慰你。她说：“你不是对所有人都好。你只是最敢亏待确定不会离开你的人。”",
            beat=NarrativeBeat.MIDPOINT_REVERSAL,
            cause="职业损失与纪念日缺席叠加，妻子看清了重复模式。",
            effect="你第一次发现所谓善良也可能是一种逃避。",
            stakes="婚姻是否还能相信你的承诺",
            story_value="自我认知",
            story_value_charge=-1,
            tension=8,
            voice_lines=[
                _line(
                    "旁白",
                    "妻子没有安慰你。",
                    Emotion.TENSION,
                    0.58,
                    voice=NARRATOR_VOICE,
                    pause_after_s=0.3,
                ),
                _line(
                    "妻子",
                    "你不是对所有人都好。",
                    Emotion.HURT,
                    0.68,
                    character_id="char_wife",
                    rate=-2,
                    pause_after_s=0.22,
                ),
                _line(
                    "妻子",
                    "你只是最敢亏待，确定不会离开你的人。",
                    Emotion.ANGER,
                    0.74,
                    character_id="char_wife",
                    rate=-1,
                    volume_db=1.0,
                    delivery="不喊，逐字说清",
                    pause_after_s=0.3,
                ),
            ],
            character_ids=["char_you_adult", "char_wife"],
            location="熄灯后的厨房",
            frame_prompt=(
                "In a dark kitchen lit by the range hood, the wife faces her "
                "husband across a narrow table; his untouched promotion cake "
                "plate sits between them like a barrier, both emotionally contained"
            ),
            motion_prompt=(
                "She holds his gaze without raising her voice; he starts to "
                "answer then closes his mouth, slow push toward the space between them"
            ),
            render_mode=RenderMode.IMAGE_TO_VIDEO,
            seed=3108,
        ),
        Shot(
            shot_id="E001_SC09_SH09",
            duration_s=8.0,
            narrative_function="在下一代身上重复坏习惯，逼近不可逆后果",
            narration="你答应女儿，六点前一定到剧场。五点四十，同事发来一句：“最后帮我改一页。”",
            beat=NarrativeBeat.ESCALATION,
            cause="你想修复家庭，却仍未学会承受拒绝的尴尬。",
            effect="一个看似很小的请求再次占据了对女儿的承诺。",
            stakes="女儿对父亲的信任",
            story_value="守约",
            story_value_charge=-1,
            tension=7,
            voice_lines=[
                _line(
                    "成年的你",
                    "爸爸答应你，六点前一定到。",
                    Emotion.WARM,
                    0.62,
                    character_id="char_you_adult",
                    pause_after_s=0.18,
                ),
                _line(
                    "旁白",
                    "五点四十，同事发来一句。",
                    Emotion.TENSION,
                    0.62,
                    voice=NARRATOR_VOICE,
                    rate=1,
                    pause_after_s=0.15,
                ),
                _line(
                    "同事",
                    "最后帮我改一页，就一页。",
                    Emotion.URGENCY,
                    0.64,
                    voice=FEMALE_VOICE,
                    rate=4,
                    pause_after_s=0.24,
                ),
            ],
            character_ids=["char_you_adult", "char_daughter"],
            location="办公室与儿童剧场的交叉剪辑",
            frame_prompt=(
                "Split visual composition: left, the adult man checks 5:40 on "
                "his brown watch beside a laptop and one incoming document; "
                "right, his daughter in a yellow stage dress reserves an empty "
                "front-row chair with a handmade paper star"
            ),
            motion_prompt=(
                "The laptop notification pulses; the daughter straightens the "
                "paper star on the empty chair, cross-cut tension without scene drift"
            ),
            render_mode=RenderMode.STILL_MOTION,
            seed=3109,
        ),
        Shot(
            shot_id="E001_SC10_SH10",
            duration_s=9.0,
            narrative_function="让代价落到孩子可见的具体反应上",
            narration="一页变成十七页。女儿上台后，一直看着那把空椅子。轮到她时，她忘了准备一个月的台词。",
            beat=NarrativeBeat.CRISIS,
            cause="你再次用“只帮一下”欺骗自己，错过了离开办公室的时机。",
            effect="女儿在最需要确认的时候看到父亲缺席，并在台上失语。",
            stakes="错误模式是否传给女儿",
            story_value="亲子安全感",
            story_value_charge=-1,
            tension=9,
            voice_lines=[
                _line(
                    "旁白",
                    "一页，变成十七页。",
                    Emotion.TENSION,
                    0.78,
                    voice=NARRATOR_VOICE,
                    rate=-1,
                    pause_after_s=0.32,
                ),
                _line(
                    "旁白",
                    "女儿一直看着那把空椅子。轮到她时，她忘了准备一个月的台词。",
                    Emotion.HURT,
                    0.82,
                    voice=NARRATOR_VOICE,
                    rate=-3,
                    pause_after_s=0.32,
                ),
                _line(
                    "女儿",
                    "爸爸……",
                    Emotion.FEAR,
                    0.74,
                    character_id="char_daughter",
                    volume_db=-4.0,
                    delivery="小声，停在没说完的地方",
                    pause_after_s=0.35,
                ),
            ],
            character_ids=["char_daughter"],
            location="聚光灯下的儿童剧场",
            frame_prompt=(
                "The young daughter freezes alone under a warm stage spotlight, "
                "looking directly at one empty front-row chair marked by a paper "
                "star; other children wait in shadow, emotionally precise wide shot"
            ),
            motion_prompt=(
                "Her mouth opens but no words come; the spotlight hums while "
                "focus shifts from her frightened eyes to the empty chair"
            ),
            render_mode=RenderMode.IMAGE_TO_VIDEO,
            seed=3110,
        ),
        Shot(
            shot_id="E001_SC11_SH11",
            duration_s=8.0,
            narrative_function="在低声场景中揭示代际复制，形成危机后的刺痛",
            narration="回家后，女儿问：“爸爸，我也要像你一样懂事吗？”这次，你没能说出“没关系”。",
            beat=NarrativeBeat.CONSEQUENCE,
            cause="女儿把父亲长期被赞美的顺从，当成了成长规则。",
            effect="你意识到自己的习惯正在教女儿忽略她自己。",
            stakes="女儿未来的自我边界",
            story_value="父亲形象",
            story_value_charge=-1,
            tension=6,
            voice_lines=[
                _line(
                    "女儿",
                    "爸爸，我也要像你一样懂事吗？",
                    Emotion.HURT,
                    0.68,
                    character_id="char_daughter",
                    rate=-2,
                    pause_after_s=0.35,
                ),
                _line(
                    "旁白",
                    "这次，你没能说出“没关系”。",
                    Emotion.SHAME,
                    0.76,
                    voice=NARRATOR_VOICE,
                    rate=-3,
                    volume_db=-2.5,
                    pause_after_s=0.35,
                ),
            ],
            character_ids=["char_you_adult", "char_daughter"],
            location="女儿房间门口",
            frame_prompt=(
                "At the daughter's bedroom doorway, she holds the unused paper "
                "star while looking up at her father; he kneels but cannot meet "
                "her eyes, the empty chair motif visible as a small drawing"
            ),
            motion_prompt=(
                "She turns the paper star in her fingers; he tries to speak, "
                "stops, and lowers his eyes, quiet locked camera"
            ),
            render_mode=RenderMode.STILL_MOTION,
            seed=3111,
        ),
        Shot(
            shot_id="E001_SC12_SH12",
            duration_s=9.0,
            narrative_function="把旧奖励和新代价绑成不可回避的两难选择",
            narration="第二天，老板又推来一份责任书：“认下这次事故，副经理就是你。”门外，同事们都在等你点头。",
            beat=NarrativeBeat.CHOICE,
            cause="老板知道晋升仍是你渴望的认可，也知道你过去会服从。",
            effect="你必须在被所有人喜欢与停止自我牺牲之间公开选择。",
            stakes="晋升、团队关系与新建立的边界",
            story_value="选择权",
            story_value_charge=1,
            tension=9,
            voice_lines=[
                _line(
                    "旁白",
                    "第二天，老板又推来一份责任书。",
                    Emotion.TENSION,
                    0.72,
                    voice=NARRATOR_VOICE,
                    pause_after_s=0.2,
                ),
                _line(
                    "老板",
                    "认下这次事故，副经理就是你。",
                    Emotion.TENSION,
                    0.76,
                    character_id="char_boss",
                    pitch_semitones=-2.2,
                    volume_db=2.0,
                    delivery="缓慢、确定，像在给恩赐",
                    pause_after_s=0.28,
                ),
                _line(
                    "旁白",
                    "门外，所有人都在等你点头。",
                    Emotion.FEAR,
                    0.72,
                    voice=NARRATOR_VOICE,
                    pause_after_s=0.3,
                ),
            ],
            character_ids=["char_you_adult", "char_boss"],
            location="再次出现的玻璃会议室",
            frame_prompt=(
                "The same glass meeting room mirrors the earlier scene: manager "
                "pushes a new responsibility form toward the employee, but this "
                "time colleagues watch through the glass and a promotion badge "
                "lies beside the pen"
            ),
            motion_prompt=(
                "The pen rolls toward his hand and stops; reflections of waiting "
                "colleagues surround him as he slowly straightens his posture"
            ),
            render_mode=RenderMode.STILL_MOTION,
            seed=3112,
        ),
        Shot(
            shot_id="E001_SC13_SH13",
            duration_s=10.0,
            narrative_function="用公开且不可撤回的行动完成高潮",
            narration="你打开保存的邮件记录，第一次没有先道歉：“这不是我的责任。我也不会再替别人签字。”",
            beat=NarrativeBeat.CLIMAX,
            cause="女儿的问题让继续顺从的代价大于被讨厌的恐惧。",
            effect="真实责任被看见，你也公开切断了旧的交换规则。",
            stakes="当场失去晋升并被团队排斥",
            story_value="自我尊重",
            story_value_charge=1,
            tension=10,
            voice_lines=[
                _line(
                    "旁白",
                    "你打开保存的邮件记录。第一次，没有先道歉。",
                    Emotion.RESOLVE,
                    0.78,
                    voice=NARRATOR_VOICE,
                    rate=-1,
                    volume_db=1.0,
                    pause_after_s=0.28,
                ),
                _line(
                    "成年的你",
                    "这不是我的责任。",
                    Emotion.RESOLVE,
                    0.86,
                    character_id="char_you_adult",
                    rate=-2,
                    volume_db=2.5,
                    delivery="不喊，正视老板",
                    pause_after_s=0.25,
                ),
                _line(
                    "成年的你",
                    "我也不会再替别人签字。",
                    Emotion.RESOLVE,
                    0.94,
                    character_id="char_you_adult",
                    rate=-2,
                    pitch_semitones=-1.2,
                    volume_db=3.0,
                    delivery="声音稳，句号落地",
                    pause_after_s=0.35,
                ),
            ],
            character_ids=["char_you_adult", "char_boss"],
            location="会议桌尽头的公开拒绝",
            frame_prompt=(
                "Exactly two adult men and no other people. Low close view across "
                "a meeting table during a tense confrontation. In the foreground, "
                "the bespectacled employee's open palm actively slides an unsigned "
                "blank responsibility form away from himself toward the manager. "
                "His open laptop shows abstract evidence blocks with no readable "
                "text. The employee has pressed lips and a stern determined gaze. "
                "Across the table, the navy-suited manager recoils with a startled "
                "angry expression. No smiles, no handshake, no duplicate people"
            ),
            motion_prompt=(
                "He rotates the laptop, then firmly slides the unsigned form "
                "back; room reflections settle as camera makes a deliberate push in"
            ),
            render_mode=RenderMode.IMAGE_TO_VIDEO,
            seed=3113,
        ),
        Shot(
            shot_id="E001_SC14_SH14",
            duration_s=8.0,
            narrative_function="拒绝童话式奖励，展示改变首先要付的现实账单",
            narration="晋升取消，你被调去冷部门。同事不再叫你“老好人”，有人说你变了。是的，你确实变了。",
            beat=NarrativeBeat.CONSEQUENCE,
            cause="你公开拒绝了老板和团队依赖的替罪规则。",
            effect="你承担职业损失，也证明边界不是一句无成本口号。",
            stakes="收入、名声与同事关系",
            story_value="外部认可",
            story_value_charge=-1,
            tension=8,
            voice_lines=[
                _line(
                    "旁白",
                    "晋升取消，你被调去冷部门。",
                    Emotion.HURT,
                    0.66,
                    voice=NARRATOR_VOICE,
                    rate=-2,
                    pause_after_s=0.18,
                ),
                _line(
                    "同事",
                    "他现在变得真自私。",
                    Emotion.ANGER,
                    0.5,
                    voice=FEMALE_VOICE,
                    volume_db=-1.0,
                    delivery="远处窃窃私语",
                    pause_after_s=0.2,
                ),
                _line(
                    "旁白",
                    "是的，你确实变了。",
                    Emotion.RESOLVE,
                    0.66,
                    voice=NARRATOR_VOICE,
                    rate=-2,
                    pause_after_s=0.3,
                ),
            ],
            character_ids=["char_you_adult"],
            location="档案室般的冷部门",
            frame_prompt=(
                "The adult man carries one cardboard box into a quiet archive "
                "department under cool fluorescent light; former coworkers whisper "
                "behind frosted glass, his posture tired but no longer folded"
            ),
            motion_prompt=(
                "He places the box down, hears distant whispers, then calmly "
                "straightens his brown watch and begins arranging the desk"
            ),
            render_mode=RenderMode.STILL_MOTION,
            seed=3114,
        ),
        Shot(
            shot_id="E001_SC15_SH15",
            duration_s=8.0,
            narrative_function="用准时到场而非道理开始修复关系",
            narration="下一场演出，你提前二十分钟坐到台下。女儿找见你时，先愣了一下，才把那颗纸星星贴回椅背。",
            beat=NarrativeBeat.RESOLUTION,
            cause="你接受职业损失，并把家庭承诺第一次排在请求之前。",
            effect="女儿得到一次可验证的新经验，信任开始修复。",
            stakes="改变能否持续",
            story_value="亲子信任",
            story_value_charge=1,
            tension=5,
            voice_lines=[
                _line(
                    "旁白",
                    "下一场演出，你提前二十分钟坐到台下。",
                    Emotion.WARM,
                    0.58,
                    voice=NARRATOR_VOICE,
                    pause_after_s=0.2,
                ),
                _line(
                    "旁白",
                    "女儿先愣了一下，才把纸星星贴回你的椅背。",
                    Emotion.RELIEF,
                    0.7,
                    voice=NARRATOR_VOICE,
                    rate=-2,
                    pause_after_s=0.28,
                ),
                _line(
                    "成年的你",
                    "对不起。爸爸这次在。",
                    Emotion.HURT,
                    0.62,
                    character_id="char_you_adult",
                    rate=-3,
                    pause_after_s=0.28,
                ),
            ],
            character_ids=["char_you_adult", "char_daughter"],
            location="再次亮起的儿童剧场",
            frame_prompt=(
                "The father sits twenty minutes early in the once-empty front-row "
                "chair; on stage, his daughter notices him and carefully attaches "
                "the paper star to the chair back, warm amber light returns"
            ),
            motion_prompt=(
                "She freezes in surprise, then smiles only slightly and presses "
                "the paper star onto the chair; he remains present, gentle push in"
            ),
            render_mode=RenderMode.STILL_MOTION,
            seed=3115,
        ),
        Shot(
            shot_id="E001_SC16_SH16",
            duration_s=9.0,
            narrative_function="证明改变不是从此不帮人，而是分配责任",
            narration="母亲住院，你仍去照顾，却第一次在家庭群里排班：“周二周四我来，其他时间大家分。”",
            beat=NarrativeBeat.RESOLUTION,
            cause="你已经明白承担责任不等于独自吞下所有责任。",
            effect="兄妹开始共同照护；有人不满，但母亲得到更稳定的陪伴。",
            stakes="边界是否能进入真实家庭关系",
            story_value="可持续的照护",
            story_value_charge=1,
            tension=4,
            voice_lines=[
                _line(
                    "旁白",
                    "母亲住院，你仍然去照顾。",
                    Emotion.WARM,
                    0.55,
                    voice=NARRATOR_VOICE,
                    pause_after_s=0.17,
                ),
                _line(
                    "年长的你",
                    "周二周四我来。其他时间，大家一起分。",
                    Emotion.RESOLVE,
                    0.68,
                    character_id="char_you_elder",
                    rate=-2,
                    volume_db=1.0,
                    delivery="平静、清楚，不解释过多",
                    pause_after_s=0.25,
                ),
                _line(
                    "旁白",
                    "有人不高兴，你没有急着把话收回去。",
                    Emotion.RELIEF,
                    0.56,
                    voice=NARRATOR_VOICE,
                    pause_after_s=0.28,
                ),
            ],
            character_ids=["char_you_elder"],
            location="医院走廊的家庭排班表旁",
            frame_prompt=(
                "The older man sits beside his mother's hospital bed while a "
                "simple shared family schedule with abstract colored blocks is "
                "visible on a tablet; several siblings' hands take different shifts"
            ),
            motion_prompt=(
                "He calmly places four colored shift cards across the week; "
                "other hands take their cards, his shoulders remain relaxed"
            ),
            render_mode=RenderMode.STILL_MOTION,
            seed=3116,
        ),
        Shot(
            shot_id="E001_SC17_SH17",
            duration_s=10.0,
            narrative_function="回收好评悖论，以所得与损失同时结束副本",
            narration="你失去过好评、一次晋升和几个只爱你顺从的人，却没再把最重要的人排在最后。副本结束：真正的善良，不该拿自己的一生垫付。",
            beat=NarrativeBeat.ECHO,
            cause="你持续用具体边界替代自动答应。",
            effect="你不再被所有人喜欢，却保住了自我与亲密关系。",
            stakes="一生如何定义善良",
            story_value="完整的人生",
            story_value_charge=1,
            tension=3,
            voice_lines=[
                _line(
                    "旁白",
                    "你失去过好评、一次晋升，和几个只爱你顺从的人。",
                    Emotion.HURT,
                    0.58,
                    voice=NARRATOR_VOICE,
                    rate=2,
                    pause_after_s=0.28,
                ),
                _line(
                    "旁白",
                    "却没再把最重要的人，排在最后。",
                    Emotion.RELIEF,
                    0.72,
                    voice=NARRATOR_VOICE,
                    rate=1,
                    pause_after_s=0.35,
                ),
                _line(
                    "旁白",
                    "副本结束。真正的善良，不该拿自己的一生垫付。",
                    Emotion.RESOLVE,
                    0.72,
                    voice=NARRATOR_VOICE,
                    rate=0,
                    pitch_semitones=-0.8,
                    volume_db=0.5,
                    delivery="最后一句稳定，不煽情，句号后留白",
                    pause_after_s=0.45,
                ),
            ],
            character_ids=[
                "char_you_elder",
                "char_wife_elder",
                "char_daughter_adult",
            ],
            location="傍晚家庭餐桌与空椅子的终局回响",
            frame_prompt=(
                "At a warm evening family table, a 58-year-old gray-templed man "
                "sits with his 57-year-old wife and their clearly adult "
                "28-year-old daughter wearing a mustard blouse and tiny paper-star "
                "pendant; exactly three adults, no children. One extra chair "
                "remains empty but no one is waiting for him now, a childhood "
                "paper star preserved under glass nearby"
            ),
            motion_prompt=(
                "He sets his phone face down before it rings again; family hands "
                "continue serving dinner, camera slowly pulls back into warm light"
            ),
            render_mode=RenderMode.STILL_MOTION,
            seed=3117,
        ),
    ]
    return Episode(
        title="都可以先生",
        logline="一个从不拒绝任何人的老好人，在女儿学会他的顺从前，第一次让所有人失望。",
        style_bible=style,
        story_design=_story_design(),
        characters=[
            child,
            adult,
            elder,
            wife,
            wife_elder,
            daughter,
            daughter_adult,
            boss,
        ],
        shots=shots,
    )


def sync_life_copy_episode(current: Episode) -> Episode:
    """Refresh authored metadata while preserving still-valid generated assets."""
    fresh = life_copy_episode()
    current_characters = {
        character.character_id: character for character in current.characters
    }
    for character in fresh.characters:
        existing = current_characters.get(character.character_id)
        if existing is not None:
            character.reference = existing.reference

    current_shots = {shot.shot_id: shot for shot in current.shots}
    for shot in fresh.shots:
        existing = current_shots.get(shot.shot_id)
        if existing is None:
            continue
        shot.duration_s = existing.duration_s
        shot.voice_path = existing.voice_path
        same_frame = (
            shot.frame_prompt == existing.frame_prompt
            and shot.character_ids == existing.character_ids
        )
        if same_frame:
            shot.frame = existing.frame
            shot.status = existing.status
        same_motion = same_frame and shot.motion_prompt == existing.motion_prompt
        if same_motion:
            shot.video = existing.video
    return fresh
