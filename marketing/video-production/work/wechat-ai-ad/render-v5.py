import argparse
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).resolve().parents[2]
V4 = ROOT / "wechat-ai-ad-v4" / "镜头素材"
V5 = ROOT / "wechat-ai-ad-v5"
ASSETS = V5 / "镜头素材"
WORK = ROOT / "work" / "wechat-ai-ad" / "v5-cut"
COURSE_COVER = ROOT / "course-launch-v2" / "即会AI_AIGC应用_商品主图.png"
COURSE_DETAIL = ROOT / "aigc-course-微信小店" / "详情图" / "01_AIGC应用_学什么.png"
FPS = 30
FIT = "force_original_aspect_ratio=increase,crop=720:1280"

ASS_HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Voice,Microsoft YaHei,52,&H00FFFFFF,&H00FFFFFF,&H45000000,&H65000000,-1,0,0,0,100,100,0,0,1,2.7,1.0,2,111,111,265,1
Style: Time,Microsoft YaHei,63,&H00FFFFFF,&H00FFFFFF,&H35000000,&H55000000,-1,0,0,0,100,100,2,0,1,2,1,5,90,90,0,1
Style: Product,Microsoft YaHei,49,&H00FFFFFF,&H00FFFFFF,&H45000000,&H60000000,-1,0,0,0,100,100,0,0,1,2.5,1,2,95,95,0,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""


def clock(value):
    h, minute, second, millisecond = [int(s) for s in re.split(r"[:,]", value)]
    total = round((h * 3600 + minute * 60 + second + millisecond / 1000) * 100)
    hrs, partial = divmod(total, 360000)
    mins, partial = divmod(partial, 6000)
    sec, cs = divmod(partial, 100)
    return f"{hrs}:{mins:02}:{sec:02}.{cs:02}"


def subtitles(purchase, product_start, bailian):
    filename = "对白与时间轴_购买引导.srt" if purchase else "对白与时间轴.srt"
    if bailian:
        filename = "对白与时间轴_购买引导_百炼.srt"
    source = (V5 / filename).read_text(encoding="utf-8-sig")
    dialogue = []
    for block in re.split(r"\n\s*\n", source.strip()):
        entry = block.splitlines()
        start, stop = entry[1].split(" --> ")
        if purchase and start >= "00:00:19,600":
            continue
        body = r"\N".join(entry[2:]).replace("{", "").replace("}", "")
        dialogue.append(f"Dialogue: 0,{clock(start)},{clock(stop)},Voice,,0,0,0,,{body}")
    dialogue.append(r"Dialogue: 1,0:00:07.80,0:00:08.30,Time,,0,0,0,,{\fad(70,70)}五分钟后")
    if purchase:
        start = f"0:00:{product_start:05.2f}"
        dialogue.extend([
            "Dialogue: 1," + start + r",0:00:24.00,Product,,0,0,0,,{\an5\pos(540,245)\fs54\fad(130,0)}AIGC 应用专业能力培训",
            r"Dialogue: 2,0:00:20.00,0:00:24.00,Product,,0,0,0,,{\an7\pos(216,1356)\fs58\bord0\shad0\fad(160,0)}点击左下角商品卡购买",
            r"Dialogue: 2,0:00:20.02,0:00:24.00,Product,,0,0,0,,{\an7\pos(82,1374)\bord1\shad0\c&HFFDDAD&\fad(160,0)\p1}m 105 4 l 124 23 58 89 95 89 95 112 15 112 15 33 38 33 38 69{\p0}",
        ])
    else:
        dialogue.extend([
            r"Dialogue: 1,0:00:19.60,0:00:24.00,Product,,0,0,0,,{\an2\pos(540,1330)\fad(150,0)}即会 AI",
            r"Dialogue: 1,0:00:19.60,0:00:24.00,Product,,0,0,0,,{\an2\pos(540,1410)\fs58\fad(150,0)}AIGC 应用专业能力培训",
            r"Dialogue: 1,0:00:19.60,0:00:24.00,Product,,0,0,0,,{\an2\pos(540,1484)\fs40\fad(150,0)}零基础 · 10 节 · 随时可学",
        ])
    (WORK / "titles.ass").write_text(ASS_HEADER + "\n".join(dialogue), encoding="utf-8-sig")


def shot(number, seconds, source, mode="still", start=0):
    name = f"part-{number:02}.mp4"
    if mode == "video":
        input_args = ["-ss", str(start), "-i", str(source)]
        view = f"[0:v]scale=720:1280:{FIT},fps=30,tpad=stop_mode=clone:stop_duration=0.4"
    else:
        input_args = ["-loop", "1", "-framerate", str(FPS), "-i", str(source)]
        if mode == "poster":
            view = (f"[0:v]split[a][b];[a]scale=720:1280:{FIT},gblur=sigma=25,eq=brightness=-0.22[bg];"
                    "[b]scale=720:1120:force_original_aspect_ratio=decrease[card];"
                    "[bg][card]overlay=(W-w)/2:(H-h)/2")
        elif mode == "course":
            view = ("[0:v]split[a][b];[a]scale=720:1280:force_original_aspect_ratio=increase,"
                    "crop=720:1280,gblur=sigma=42,eq=brightness=-0.37:saturation=0.63[bg];"
                    "[b]scale=616:616[card];[bg][card]overlay=(W-w)/2:218")
        elif mode == "breath":
            view = (f"[0:v]scale=1440:2560:force_original_aspect_ratio=increase,crop=1440:2560,"
                    "zoompan=z='1+0.00032*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':"
                    "d=1:s=720x1280:fps=30")
        else:
            view = f"[0:v]scale=720:1280:{FIT}"
            if mode == "later":
                view += ",gblur=sigma=31,eq=brightness=-0.57"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", *input_args, "-filter_complex",
        view + ",setsar=1,format=yuv420p[out]", "-map", "[out]",
        "-frames:v", str(round(seconds * FPS)), "-an", "-c:v", "libx264",
        "-preset", "veryfast", "-crf", "17", name,
    ], cwd=WORK, check=True)
    return name


def main():
    options = argparse.ArgumentParser()
    options.add_argument("--opening", type=Path, default=V4 / "开场_杯子落桌_Seedance_原片.mp4")
    options.add_argument("--opening-start", type=float, default=.16)
    options.add_argument("--phone", type=Path, help="Approved motion clip of the phone shutter")
    options.add_argument("--phone-start", type=float, default=0)
    options.add_argument("--boss", type=Path, help="Approved motion clip of the boss selecting a poster")
    options.add_argument("--boss-start", type=float, default=0)
    options.add_argument("--interaction", type=Path,
                         help="Genuine recording of the image-generation tool, framed for the vertical cut")
    options.add_argument("--relief", type=Path,
                         help="Approved motion clip of the main character relaxing after delivering the posters")
    options.add_argument("--purchase", action="store_true")
    options.add_argument("--bailian-voice", action="store_true")
    args = options.parse_args()
    WORK.mkdir(exist_ok=True)
    posters = sorted((V5 / "用户提供海报").glob("*.png"))
    assert len(posters) == 3
    product_start = 18.7 if args.purchase and args.relief else 19.6
    if args.relief and not args.purchase:
        options.error("--relief requires --purchase")
    if args.bailian_voice and not args.purchase:
        options.error("--bailian-voice requires --purchase")
    subtitles(args.purchase, product_start, args.bailian_voice)
    source_desk = ROOT / "wechat-ai-ad-v3" / "镜头素材" / "04_工位操作.png"
    pick = ASSETS / "05_电脑三方案选稿.mp4"
    relief = ASSETS / "07_主角松口气.png"
    if args.purchase:
        last = [(product_start - 15.2, args.relief.resolve(), "video", .10)] if args.relief else [(4.4, relief, "breath", 0)]
        card_time = (24 - product_start) / 2
        last.extend([(card_time, COURSE_COVER, "course", 0), (card_time, COURSE_DETAIL, "course", 0)])
    else:
        last = [(8.8, relief, "breath", 0)]
    steps = [
        (2.8, args.opening.resolve(), "video", args.opening_start),
        (1.7, args.phone.resolve() if args.phone else V4 / "02_手机拍实物.png",
         "video" if args.phone else "breath", args.phone_start if args.phone else 0),
        (3.3, args.interaction.resolve() if args.interaction else source_desk,
         "video" if args.interaction else "breath", 0),
        (.5, source_desk, "later", 0),
        *((1.1, poster, "poster", 0) for poster in posters),
        (1.2, pick, "video", .14),
        (1.3, args.boss.resolve() if args.boss else ASSETS / "06_老板认可.png",
         "video" if args.boss else "breath", args.boss_start if args.boss else 0),
        (1.1, pick, "video", 1.45),
        *last,
    ]
    assert abs(sum(item[0] for item in steps) - 24) < .001
    clips = [shot(i, *entry) for i, entry in enumerate(steps)]
    (WORK / "concat.txt").write_text("".join(f"file '{name}'\n" for name in clips), encoding="ascii")
    name = "即会AI_五分钟交三版_AIGC宣传片.mp4" if args.interaction else "即会AI_五分钟交三版_有声审片.mp4"
    if args.purchase:
        name = f"{Path(name).stem}_商品图片尾.mp4"
    if args.relief:
        name = f"{Path(name).stem}_松口气实动.mp4"
    if args.phone:
        name = f"{Path(name).stem}_快门实动.mp4"
    if args.boss:
        name = f"{Path(name).stem}_选稿实动.mp4"
    voice = "声音成片_购买引导.wav" if args.purchase else "声音成片.wav"
    if args.bailian_voice:
        voice = "声音成片_购买引导_百炼.wav"
        name = f"{Path(name).stem}_百炼口语配音.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "1", "-i", "concat.txt",
        "-i", str(V5 / voice), "-map", "0:v", "-map", "1:a",
        "-vf", "scale=1080:1920:flags=lanczos,subtitles=titles.ass,setsar=1",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-c:a", "aac", "-b:a", "160k",
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=7", "-ar", "48000", "-t", "24", "-movflags", "+faststart",
        str(V5 / name),
    ], cwd=WORK, check=True)


if __name__ == "__main__":
    main()
