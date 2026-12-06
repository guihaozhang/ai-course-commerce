"""Render the revised vertical cut from the original files at delivery size."""
import json
from pathlib import Path
import runpy
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WORK = HERE / "v8-cut"
OUT = ROOT / "wechat-ai-ad-v8"
V7 = HERE / "v7-dialogue"
FPS = 30
FIT = "scale=1080:1920:flags=lanczos:force_original_aspect_ratio=increase,crop=1080:1920"
COLORS = ("0x20221D", "0x252E31", "0x32191E")


def stamp(seconds):
    mins, cs = divmod(round(seconds * 100), 6000)
    return f"0:{mins:02}:{cs//100:02}.{cs%100:02}"


def render_screens(media, gallery):
    screen = runpy.run_path(str(HERE / "v5-screen" / "build_screen.py"))
    render = screen["render_clip"]
    render.__globals__.update(W=1080, H=1920)
    image = screen["frame_source"]
    cup = image(media["V4"] / "02_手机拍实物.png").crop((425, 748, 597, 960))
    render("jihui", [cup], WORK / "即会AI_电脑对话.mp4")
    render("review", [cup, *map(image, gallery)], WORK / "电脑三方案选稿.mp4")


def main():
    media = runpy.run_path(str(HERE / "render-v5.py"))
    WORK.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    timing = json.loads((V7 / "timing.json").read_text(encoding="utf8"))
    c = timing["cuts"]
    end = c["end"]
    raw, v4 = media["ASSETS"], media["V4"]
    gallery_start, review_start, face_start = c["posters"], 13.2, 14.9
    phone_start, reveal = 3.23, 19.53
    gallery = sorted((media["V5"] / "用户提供海报").glob("*.png"))
    if "--rebuild-screens" in sys.argv:
        render_screens(media, gallery)
    span = (review_start - gallery_start) / 3
    inputs, filters, tracks = [], [], []

    def shot(t1, t2, source, framing, start=0, still=False):
        i = len(tracks)
        frames = round(t2 * FPS) - round(t1 * FPS)
        if start:
            inputs.extend(["-ss", str(start)])
        if still:
            inputs.extend(["-loop", "1", "-framerate", str(FPS)])
        inputs.extend(["-threads", "2", "-i", str(source)])
        track = f"s{i}"
        filters.append(f"[{i}:v]setpts=PTS-STARTPTS,fps={FPS},"
                       f"tpad=stop_mode=clone:stop_duration=0.25,trim=end_frame={frames},"
                       f"{framing},setsar=1,format=yuv420p[{track}]")
        tracks.append(f"[{track}]")

    shot(0, phone_start, v4 / "开场_杯子落桌_Seedance_原片.mp4", FIT, .22)
    gentle_detail = ",unsharp=5:5:0.27:5:5:0"
    shot(phone_start, c["chat"], raw / "02_手机按快门_HF原片.mp4", FIT + gentle_detail)
    chat = WORK / "即会AI_电脑对话.mp4"
    if not chat.exists():
        chat = ROOT / "wechat-ai-ad-v6" / "即会AI_电脑对话.mp4"
    shot(c["chat"], c["posters"], chat,
         "scale=2160:3840:flags=lanczos,zoompan=z='1.06+0.30*min(on/25,1)':"
         "x='(iw-iw/zoom)*0.64':y='(ih-ih/zoom)*0.40':d=1:s=1080x1920:fps=30")
    for i, (poster, color) in enumerate(zip(gallery, COLORS)):
        shot(gallery_start + i * span, gallery_start + (i + 1) * span, poster,
             "scale=1010:1390:flags=lanczos:force_original_aspect_ratio=decrease:"
             f"force_divisible_by=2,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:{color}", still=True)
    review = WORK / "电脑三方案选稿.mp4"
    if not review.exists():
        review = raw / "05_电脑三方案选稿.mp4"
    shot(review_start, face_start, review, FIT)
    shot(face_start, c["relief"], raw / "06_老板选稿_HF原片.mp4",
         "crop=340:604:140:44," + FIT + gentle_detail, 1.76)
    shot(c["relief"], reveal, raw / "07_主角松口气_HF原片.mp4",
         FIT + gentle_detail, .04)
    midpoint = timing["cues"][-1][0]
    shot(reveal, midpoint, media["COURSE_COVER"],
         "scale=926:926:flags=lanczos,pad=1080:1920:(ow-iw)/2:327:0x141724", still=True)
    shot(midpoint, end, media["COURSE_DETAIL"],
         "crop=1020:600:30:20,scale=1012:-2:flags=lanczos,pad=1080:1920:(ow-iw)/2:445:0x141724",
         still=True)

    header = media["ASS_HEADER"].replace("Microsoft YaHei,52,", "Microsoft YaHei,72,").replace(
        "1,2.7,1.0,2,111,111,265", "1,3.2,1.1,2,70,70,268")
    events = []

    def event(t1, t2, style, text):
        events.append(f"Dialogue: 1,{stamp(t1)},{stamp(t2)},{style},,0,0,0,,{text}")

    for a, b, phrase in timing["cues"][:-2]:
        if phrase.startswith("还好"):
            phrase = phrase.replace("即会 AI ", "即会 AI" + r"\N")
        if phrase == "第二张发我吧。":
            phrase = "第二张，发我吧。"
        event(a, b + .07, "Voice", phrase)
    event(.08, 2.90, "Product", r"{\an9\pos(1010,148)\fs46\bord3\shad1}一只杯子")
    event(.08, 2.90, "Product", r"{\an9\pos(1010,208)\fs62\bord3\shad1\c&HDCFAE5&}5 分钟交三稿？")
    event(c["later"], gallery_start, "Time", r"{\an5\pos(540,1450)}五分钟后")
    for i, title in enumerate(("晨间通勤", "周末户外", "日常礼赠")):
        event(gallery_start + i * span, gallery_start + (i + 1) * span, "Product",
              r"{\an5\pos(540,212)\fs55}" + f"0{i + 1}   {title}")
    event(reveal, end, "Product", r"{\an5\pos(540,245)\fs56}AIGC 应用专业能力培训")
    event(c["course"], end, "Product", r"{\an7\pos(216,1356)\fs58\bord1\shad1}点击左下角商品卡购买")
    event(c["course"], end, "Product",
          r"{\an7\pos(82,1374)\bord1\shad0\c&HFFDDAD&\p1}m 105 4 l 124 23 58 89 95 89 95 112 15 112 15 33 38 33 38 69{\p0}")
    (WORK / "final.ass").write_text(header + "\n".join(events) + "\n", encoding="utf-8-sig")
    filters.append("".join(tracks) + f"concat=n={len(tracks)}:v=1:a=0,subtitles=final.ass[out]")
    destination = OUT / "五分钟交三版_视频号广告.mp4"
    subprocess.run(["ffmpeg", "-hide_banner", "-y", "-v", "error", "-filter_complex_threads", "2",
                    *inputs, "-i", str(V7 / "mix.wav"), "-filter_complex", ";".join(filters),
                    "-map", "[out]", "-map", f"{len(tracks)}:a:0", "-t", str(end),
                    "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-threads", "4",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-af", "loudnorm=I=-16:TP=-1.5:LRA=7", "-movflags", "+faststart", str(destination)],
                   cwd=WORK, check=True)


if __name__ == "__main__":
    main()
