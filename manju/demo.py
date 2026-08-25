from __future__ import annotations

from .models import Character, Episode, RenderMode, Shot


def demo_script() -> str:
    return """《零点来信》
雨夜，快递员林默送完最后一单，收到一封没有地址的黑色信。
信上只有一句：别回头。她身后的路灯逐盏熄灭，一个无脸黑影出现在橱窗倒影中。
母亲留下的银色吊坠突然发光。林默逃进废弃地铁站，却被黑影堵住出口。
她撕开黑信，星光冲出，黑影在光中消散。信纸浮现新的警告：明早七点，不要上那班车。
清晨，林默站在站台没有上车。远处列车停在红灯前，而她手中的黑信又出现了第二行字。"""


def demo_episode() -> Episode:
    style = (
        "premium Chinese 2D animation, urban fantasy noir, clean cel shading, "
        "deep navy and cyan palette with warm amber highlights, cinematic rain, "
        "consistent character design, detailed illustrated backgrounds"
    )
    heroine = Character(
        character_id="char_linmo",
        name="林默",
        description=(
            "24-year-old Chinese woman, short black bob haircut with one cyan "
            "highlight, amber eyes, yellow hooded courier jacket over dark navy "
            "clothes, silver crescent pendant, slim athletic build"
        ),
        visual_anchor=(
            "short black bob with a single cyan highlight, amber eyes, yellow "
            "hooded courier jacket, silver crescent pendant"
        ),
        voice="Microsoft Huihui Desktop",
    )
    rows = [
        (
            "E001_SC01_SH01",
            "建立雨夜城市与主角",
            "零点，林默送完了最后一单。",
            ["char_linmo"],
            "雨夜街道",
            "Rear three-quarter view of Lin Mo walking alone on a rain-soaked neon street, courier bag, reflections and distant traffic",
            "Rain falls, neon reflections shimmer, her jacket and hair move gently, slow tracking shot",
            RenderMode.IMAGE_TO_VIDEO,
            1101,
        ),
        (
            "E001_SC01_SH02",
            "发现异常信件",
            "门口却躺着一封黑色的信。",
            ["char_linmo"],
            "公寓门口",
            "Lin Mo crouches at an apartment doorway, reaching toward a matte black envelope on wet tiles, tense close shot",
            "Her hand moves slowly toward the envelope, pendant sways slightly, subtle push in",
            RenderMode.STILL_MOTION,
            1102,
        ),
        (
            "E001_SC01_SH03",
            "读出警告",
            "信上只有三个字：别回头。",
            ["char_linmo"],
            "路灯下",
            "Close-up of Lin Mo holding an opened black letter beneath an amber streetlight, alarm in her amber eyes, paper itself blank",
            "Her eyes widen, fingers tremble slightly, rain streaks behind her, very slow push in",
            RenderMode.IMAGE_TO_VIDEO,
            1103,
        ),
        (
            "E001_SC02_SH04",
            "环境威胁逼近",
            "身后的路灯，一盏接一盏熄灭。",
            [],
            "雨夜长街",
            "Long symmetrical view down an empty rain-soaked street, a sequence of amber streetlights fading into darkness, ominous cyan mist",
            "Streetlights switch off one by one toward camera, rain and mist move, locked camera",
            RenderMode.IMAGE_TO_VIDEO,
            1104,
        ),
        (
            "E001_SC02_SH05",
            "黑影在倒影中出现",
            "橱窗里，多出了一个无脸的人影。",
            ["char_linmo"],
            "商店橱窗",
            "Lin Mo seen beside a dark shop window, her reflection sharp while a tall faceless shadow stands behind only inside the reflection",
            "The faceless shadow slowly leans closer in the reflection, Lin Mo remains frozen, slight handheld tension",
            RenderMode.STILL_MOTION,
            1105,
        ),
        (
            "E001_SC02_SH06",
            "吊坠启动",
            "母亲留下的吊坠突然亮了。",
            ["char_linmo"],
            "商店橱窗",
            "Extreme close-up of Lin Mo's silver crescent pendant emitting cyan starlight against her yellow jacket, rain droplets glowing",
            "The pendant pulses with cyan light, tiny particles rise, fabric moves with breathing, macro push in",
            RenderMode.IMAGE_TO_VIDEO,
            1106,
        ),
        (
            "E001_SC03_SH07",
            "主角逃入地铁",
            "她冲进了封闭十年的地铁站。",
            ["char_linmo"],
            "废弃地铁入口",
            "Lin Mo descends the stairs into an abandoned metro entrance, yellow jacket vivid against deep darkness, cyan emergency lights",
            "She moves down two steps, coat trails behind, lights flicker, camera follows from above",
            RenderMode.IMAGE_TO_VIDEO,
            1107,
        ),
        (
            "E001_SC03_SH08",
            "出口被封锁",
            "可那道黑影，已经等在出口。",
            ["char_linmo"],
            "废弃站台",
            "Wide shot of Lin Mo on an abandoned metro platform facing a tall faceless shadow blocking the exit, strong silhouette composition",
            "The shadow smoke curls outward while Lin Mo braces herself, distant lights flicker, slow lateral drift",
            RenderMode.STILL_MOTION,
            1108,
        ),
        (
            "E001_SC03_SH09",
            "星光反击",
            "她撕开黑信，星光瞬间涌出。",
            ["char_linmo"],
            "废弃站台",
            "Lin Mo tears the black envelope open at chest height, a burst of cyan and gold starlight illuminates her determined face",
            "Starlight surges from the envelope, hair and jacket react to the energy, dramatic but controlled push in",
            RenderMode.IMAGE_TO_VIDEO,
            1109,
        ),
        (
            "E001_SC03_SH10",
            "黑影消散",
            "无脸人影在光里化成了灰。",
            [],
            "废弃站台",
            "A tall faceless shadow dissolves into ash and cyan particles on an abandoned metro platform, golden light sweeping across frame",
            "The shadow dissolves upward into ash and particles, light expands, camera remains stable",
            RenderMode.IMAGE_TO_VIDEO,
            1110,
        ),
        (
            "E001_SC04_SH11",
            "留下新警告",
            "信纸写着：明早别上那班车。",
            ["char_linmo"],
            "废弃站台",
            "Close-up of Lin Mo holding the now pale letter, cyan symbols reflected in her eyes, exhausted but alert, no readable text on paper",
            "Her breathing settles, reflected cyan light moves across her eyes, gentle close-up drift",
            RenderMode.STILL_MOTION,
            1111,
        ),
        (
            "E001_SC05_SH12",
            "次日悬念收尾",
            "清晨七点，红灯真的拦住了列车。",
            ["char_linmo"],
            "清晨站台",
            "Lin Mo stands safely on a modern metro platform at dawn, train stopped far behind a red signal, black letter in hand, hopeful cyan sunrise",
            "Train lights glow in distance, her pendant pulses once, soft sunrise rays, slow pull back",
            RenderMode.IMAGE_TO_VIDEO,
            1112,
        ),
    ]
    shots = [
        Shot(
            shot_id=row[0],
            duration_s=5,
            narrative_function=row[1],
            narration=row[2],
            character_ids=row[3],
            location=row[4],
            frame_prompt=row[5],
            motion_prompt=row[6],
            render_mode=row[7],
            seed=row[8],
        )
        for row in rows
    ]
    return Episode(
        title="零点来信",
        logline="雨夜快递员收到一封来自未知未来的黑信，并躲过一场灾难。",
        style_bible=style,
        characters=[heroine],
        shots=shots,
    )

