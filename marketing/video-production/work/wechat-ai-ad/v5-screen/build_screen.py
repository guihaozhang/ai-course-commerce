"""Put native scripted UI and artwork inside the two photographed screens."""
from __future__ import annotations

import argparse
import math
import subprocess
from functools import lru_cache, partial
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "wechat-ai-ad-v5" / "镜头素材"
TMP = Path("C:/Users/ADMINI~1/AppData/Local/Temp")
SOURCE = ROOT / "wechat-ai-ad-v3" / "镜头素材" / "04_工位操作.png"
REVIEW = ROOT / "wechat-ai-ad-v4" / "镜头素材" / "04_给同事选方案.png"
PRODUCT = ROOT / "wechat-ai-ad-v4" / "镜头素材" / "02_手机拍实物.png"
ARTS = [
    TMP / "codex-clipboard-d0ac8c9f-9aec-4ec3-aed5-745fde148efd.png",
    TMP / "codex-clipboard-4d870b91-9abd-4a76-bca9-ba36bb7b5f69.png",
    TMP / "codex-clipboard-37ad68e0-856f-448f-bcec-dd2080939549.png",
]
W, H, FPS = 720, 1280, 30
SCREEN_W, SCREEN_H = 650, 418
INK, SECONDARY = "#22312d", "#5d6c67"
ACCENT, PALE = "#1c6a53", "#e1eee8"


@lru_cache(maxsize=None)
def font(size, bold=False):
    name = "msyhbd.ttc" if bold else "msyh.ttc"
    return ImageFont.truetype(f"C:/Windows/Fonts/{name}", size)


def text(canvas, xy, value, size, color=INK, bold=False):
    canvas.text(xy, value, font=font(size, bold), fill=color)


def rounded(canvas, box, fill, radius=9, outline=None, width=1):
    canvas.rounded_rectangle(box, radius, fill=fill, outline=outline, width=width)


def image_card(canvas, item, left, top, width, height, color="#eff2ec"):
    tile = ImageOps.contain(item, (width, height), Image.Resampling.LANCZOS)
    backdrop = Image.new("RGB", (width, height), color)
    backdrop.paste(tile, ((width - tile.width) // 2, (height - tile.height) // 2))
    canvas.paste(backdrop, (left, top))


def browser_chrome(draw, title):
    draw.rectangle((0, 0, SCREEN_W, 34), fill="#dfe5e2")
    for idx, fill in enumerate(("#b5847e", "#c1a578", "#90a693")):
        x = 13 + 15 * idx
        draw.ellipse((x, 13, x + 8, 21), fill=fill)
    rounded(draw, (74, 6, 259, 31), "#f0f2ed", 6)
    text(draw, (85, 9), title, 13)
    draw.line((0, 34, SCREEN_W, 34), fill="#c6d2cb")


def write_progress(draw, now, start, position, value, rate=18):
    if now < start:
        return
    count = min(len(value), int((now - start) * rate) + 1)
    text(draw, position, value[:count], 22, INK, True)
    if count < len(value) and int(now * 7) % 2 == 0:
        pointer_x = position[0] + draw.textlength(value[:count], font=font(22, True))
        draw.line((pointer_x + 2, position[1] + 6, pointer_x + 2, position[1] + 28), fill=ACCENT, width=2)


def interaction(now, photos):
    screen = Image.new("RGB", (SCREEN_W, SCREEN_H), "#ecf1eb")
    draw = ImageDraw.Draw(screen)
    browser_chrome(draw, "AI 海报设计工作台")
    draw.rectangle((0, 35, 115, SCREEN_H), fill="#e4ebe6")
    text(draw, (13, 52), "我的创作", 17, bold=True)
    rounded(draw, (8, 93, 107, 124), "#cfded5", 5)
    text(draw, (15, 99), "随行杯海报", 14, ACCENT)
    text(draw, (15, 142), "历史记录", 13, SECONDARY)
    text(draw, (134, 51), "随行杯海报", 20, bold=True)
    text(draw, (502, 61), "图片创作", 15, SECONDARY)
    rounded(draw, (134, 88, 627, 273 if now < 1.87 else 231), "#f3f5ef", 10, "#cfdad4")
    image_card(screen, photos[0], 150, 107, 80, 103, "#f8f8f0")
    draw = ImageDraw.Draw(screen)
    write_progress(draw, now, .09, (249, 110), "杯型和颜色保持一致", 28)
    write_progress(draw, now, .58, (249, 150), "出三个方向：", 25)
    write_progress(draw, now, .88, (249, 184), "通勤、户外、礼赠", 23)
    if now < 1.83:
        selected = now > 1.67
        rounded(draw, (531, 231, 611, 258), "#165740" if selected else ACCENT, 6)
        text(draw, (547, 234), "生成 ↑", 15, "#f2f7ec", True)
        if now > 1.32:
            x = min(598, 567 + int((now - 1.32) * 35))
            y = min(253, 275 - int((now - 1.32) * 56))
            draw.polygon([(x, y), (x + 4, y + 14), (x + 8, y + 8), (x + 14, y + 8)], fill="#222928", outline="#f6f4ed", width=1)
    else:
        text(draw, (142, 247), "AI 已收到需求，正在准备三个方案", 15, ACCENT, True)
        for i, desc in enumerate(("通勤", "户外", "礼赠")):
            x = 144 + 160 * i
            rounded(draw, (x, 281, x + 145, 355), PALE, 7)
            phase = (now * 3 + i * .33) % 1
            progress = min(1, max(.05, (now - 1.90 - i * .10) / 1.65))
            dot = "#72a993" if phase < .35 else "#a0c2b3"
            draw.ellipse((x + 68, 298, x + 76, 306), fill=dot)
            rounded(draw, (x + 20, 323, x + 123, 327), "#cbded3", 2)
            rounded(draw, (x + 20, 323, x + 20 + round(103 * progress), 327), "#79a993", 2)
            text(draw, (x + 46, 361), desc, 15, SECONDARY)
    return screen


def review(now, photos):
    screen = Image.new("RGB", (SCREEN_W, SCREEN_H), "#ebefe9")
    draw = ImageDraw.Draw(screen)
    browser_chrome(draw, "三版海报选稿")
    text(draw, (25, 49), "随行杯海报", 22, bold=True)
    text(draw, (500, 56), "3 个方案", 16, SECONDARY)
    for idx, title in enumerate(("A 通勤", "B 户外", "C 礼赠")):
        x = 16 + 211 * idx
        selected = idx == 1 and now >= 1.32
        rounded(draw, (x, 86, x + 198, 392), "#dcebe0" if selected else "#f6f7ef",
                8, ACCENT if selected else "#cbd6ce", 3 if selected else 1)
        image_card(screen, photos[idx + 1], x + 12, 96, 174, 267, "#e9eee7")
        text(draw, (x + 16, 367), title, 15, ACCENT if selected else INK, True)
        if selected:
            rounded(draw, (x + 145, 365, x + 187, 384), ACCENT, 5)
            text(draw, (x + 151, 366), "已选", 10, "#f3f8ec", True)
    return screen


def poster_chat(now, photos, brand):
    screen = Image.new("RGB", (SCREEN_W, SCREEN_H), "#182422")
    draw = ImageDraw.Draw(screen)
    fg, muted, line = "#edf4eb", "#adc2b8", "#3a524b"
    draw.rectangle((0, 0, SCREEN_W, 58), fill="#22342f")
    draw.line((0, 58, SCREEN_W, 58), fill=line, width=1)
    rounded(draw, (22, 18, 30, 42), "#87b7a1", 3)
    text(draw, (43, 14), brand, 25, fg, True)
    text(draw, (530, 23), "海报创作", 15, muted)

    rounded(draw, (165, 72, 627, 235), "#283c36", 12, line)
    image_card(screen, photos[0], 180, 88, 76, 89, "#334843")
    text(draw, (182, 183), "参考图片", 13, muted)
    text(draw, (276, 88), "我", 14, muted)
    for start, position, content in (
        (.23, (275, 113), "保留杯型和颜色，"),
        (.88, (275, 149), "做通勤、户外、礼赠三版。"),
    ):
        if now >= start:
            shown = min(len(content), round((now - start) * 20) + 1)
            wordline = content[:shown]
            text(draw, position, wordline, 23, fg, True)
            if shown < len(content) and int(now * 7) % 2 == 0:
                cursor = position[0] + draw.textlength(wordline, font=font(23, True)) + 3
                draw.line((cursor, position[1] + 4, cursor, position[1] + 26), fill="#92c5ac", width=2)
    if now < 2.19:
        rounded(draw, (536, 196, 611, 225), "#457967" if now < 2.01 else "#7db49e", 6)
        text(draw, (553, 200), "发送", 15, "#f4f8f1", True)
        if now >= 1.8:
            x, y = min(585, 557 + round((now - 1.8) * 95)), max(211, 240 - round((now - 1.8) * 90))
            draw.polygon([(x, y), (x + 3, y + 15), (x + 8, y + 9), (x + 14, y + 7)],
                         fill="#edf4eb", outline="#162723", width=1)
    else:
        text(draw, (548, 202), "已发送", 15, muted)

    if now >= 2.43:
        rounded(draw, (21, 251, 570, 394), "#202f2b", 10, line)
        draw.ellipse((36, 267, 54, 285), fill="#8bbaa8")
        text(draw, (66, 264), brand, 16, "#a5cdbd", True)
        for start, position, content in (
            (2.64, (38, 295), "收到。我会保留原杯型和颜色，"),
            (3.04, (38, 327), "按三个方向开始生成。"),
        ):
            if now >= start:
                shown = min(len(content), round((now - start) * 27) + 1)
                text(draw, position, content[:shown], 21, fg)
        if now >= 3.58:
            dot = "#acf0d4" if int(now * 4) % 2 else "#658e7e"
            draw.ellipse((40, 370, 49, 379), fill=dot)
            text(draw, (58, 364), "准备生成三版海报", 14, muted)
    return screen


def solve_perspective(quad):
    """Return PIL inverse-warp coefficients from a destination quadrilateral."""
    rows = []
    uv = ((0, 0), (SCREEN_W - 1, 0), (SCREEN_W - 1, SCREEN_H - 1), (0, SCREEN_H - 1))
    for (x, y), (u, v) in zip(quad, uv):
        rows.extend([[x, y, 1, 0, 0, 0, -u * x, -u * y, u],
                     [0, 0, 0, x, y, 1, -v * x, -v * y, v]])
    for i in range(8):
        pivot = max(range(i, 8), key=lambda r: abs(rows[r][i]))
        rows[i], rows[pivot] = rows[pivot], rows[i]
        step = rows[i][i]
        rows[i] = [k / step for k in rows[i]]
        for j in range(8):
            if j != i:
                step = rows[j][i]
                rows[j] = [a - step * b for a, b in zip(rows[j], rows[i])]
    return tuple(row[8] for row in rows)


def frame_source(path):
    with Image.open(path) as res:
        return res.convert("RGB")


def prepare_scene(mode):
    if mode in ("interaction", "codex", "jihui"):
        scene = frame_source(SOURCE)
        quad = ((327, 566), (804, 575), (794, 876), (319, 863))
        return scene, quad, None, (180, 137, 901, 1420)
    scene = frame_source(REVIEW)
    quad = ((285, 512), (686, 512), (686, 776), (285, 777))
    fingertip = [(137, 504), (146, 476), (161, 449), (180, 432), (188, 405), (214, 368),
                 (246, 332), (274, 304), (300, 284), (318, 270), (350, 239),
                 (382, 207), (413, 177), (449, 147), (478, 118), (501, 97),
                 (525, 87), (545, 98), (551, 118), (548, 137), (533, 166),
                 (502, 197), (479, 220), (452, 252), (428, 277), (408, 297),
                 (427, 313), (452, 321), (467, 340), (462, 354), (480, 366),
                 (505, 376), (520, 396), (527, 419), (542, 443), (565, 463),
                 (575, 491), (575, 504)]
    mask = Image.new("L", scene.size, 0)
    ImageDraw.Draw(mask).polygon([(351 + x / 4, 672 + y / 4) for x, y in fingertip], fill=255)
    return scene, quad, mask.filter(ImageFilter.GaussianBlur(.7)), (177, 105, 867, 1332)


def render_clip(mode, photos, destination):
    scene, quad, hand, crop = prepare_scene(mode)
    coeffs = solve_perspective(quad)
    mask = Image.new("L", scene.size, 0)
    ImageDraw.Draw(mask).polygon(quad, fill=241)
    mask = mask.filter(ImageFilter.GaussianBlur(.55))
    duration, painter = {
        "interaction": (3.2, interaction),
        "review": (3.3, review),
        "codex": (4.5, partial(poster_chat, brand="Codex")),
        "jihui": (4.5, partial(poster_chat, brand="即会AI")),
    }[mode]
    params = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
              "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-framerate", str(FPS), "-i", "-",
              "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
              "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(destination)]
    with subprocess.Popen(params, stdin=subprocess.PIPE) as encoder:
        for i in range(round(FPS * duration)):
            now = i / FPS
            screen = painter(now, photos)
            # Softened microcontrast from filming a panel, while the photo provides reflections.
            screen = screen.filter(ImageFilter.GaussianBlur(.45))
            screen = screen.transform(scene.size, Image.Transform.PERSPECTIVE, coeffs,
                                      Image.Resampling.BICUBIC)
            final = Image.composite(screen, scene, mask)
            if hand:
                final = Image.composite(scene, final, hand)
            x0, y0, x1, y1 = crop
            drift = (1 - math.cos(min(now / duration, 1) * math.pi)) / 2
            final = final.crop((x0 + 6 * drift, y0 + 16 * drift, x1 - 6 * drift, y1 - 5 * drift))
            final = final.resize((W, H), Image.Resampling.LANCZOS)
            encoder.stdin.write(final.tobytes())
        encoder.stdin.close()
        if encoder.wait() != 0:
            raise RuntimeError(f"FFmpeg 编码失败：{destination.name}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--codex-only", action="store_true")
    parser.add_argument("--jihui-only", action="store_true")
    options = parser.parse_args()
    options.out.mkdir(parents=True, exist_ok=True)
    phone_capture = frame_source(PRODUCT).crop((425, 748, 597, 960))
    if options.jihui_only:
        render_clip("jihui", [phone_capture], options.out / "即会AI_电脑对话.mp4")
        return
    if options.codex_only:
        render_clip("codex", [phone_capture], options.out / "03_Codex对话情景.mp4")
        return
    photos = [phone_capture, *map(frame_source, ARTS)]
    render_clip("interaction", photos, options.out / "03_电脑AI交互.mp4")
    render_clip("review", photos, options.out / "05_电脑三方案选稿.mp4")


if __name__ == "__main__":
    main()
