# -*- coding: utf-8 -*-
"""从电视截图生成应用市场素材：横图 396x223，竖图 414x573。"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "shots")
OUT = os.path.join(HERE, "store")
os.makedirs(OUT, exist_ok=True)
NAVY = (15, 27, 45)
LIGHT = (159, 176, 195)
AMBER = (255, 179, 0)
FONT = "C:/Windows/Fonts/msyh.ttc"
FONT_B = "C:/Windows/Fonts/msyhbd.ttc"
font = lambda s: ImageFont.truetype(FONT, s)
fontb = lambda s: ImageFont.truetype(FONT_B, s)

def save(img, name):
    img.save(os.path.join(OUT, name + ".png"), optimize=True)
    img.save(os.path.join(OUT, name + ".jpg"), quality=92, optimize=True)
    for q in (90, 80, 70, 60):
        img.save(os.path.join(OUT, name + ".webp"), "WEBP", quality=q, method=6)
        if os.path.getsize(os.path.join(OUT, name + ".webp")) < 96 * 1024:
            break

pages = [("1_settings_top", "家长设置"), ("2_settings_mid", "答题奖励设置"),
         ("3_select", "选择科目和难度"), ("4_quiz", "答题赢时间")]

# ---------- 396 x 223 横图：直接缩放电视截图 ----------
src = {"1_settings_top": "raw_dash_top.png", "2_settings_mid": "raw_step1.png",
       "3_select": "raw_lock_high.png", "4_quiz": "raw_quiz.png"}
for key, _ in pages:
    im = Image.open(os.path.join(SHOTS, src[key])).convert("RGB").resize((396, 223), Image.LANCZOS)
    save(im, "shot_396x223_" + key)

# ---------- 414 x 573 竖图：标题 + 截图 + 说明 ----------
info = {
    "1_settings_top": ("家长设置", ["自由设置每日观看时长", "按年级设定，奖励多少可调"]),
    "3_select": ("答题赢时间", ["数学、语文、英语、科学任选", "难度越高，奖励越多"]),
    "4_quiz": ("轻松答题", ["四选一，遥控器就能操作", "答对立刻获得观看时间"]),
}
for key, (title, lines) in info.items():
    W, H = 414, 573
    im = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / (H - 1)
        d.line([(0, y), (W, y)], fill=tuple(int(c + (27 - 15 if i == 0 else 45 - 27 if i == 1 else 74 - 45) * t) for i, c in enumerate(NAVY)))
    d.text((24, 30), title, font=fontb(30), fill=(242, 245, 248))
    d.rectangle([24, 78, 92, 83], fill=AMBER)
    shot = Image.open(os.path.join(SHOTS, src[key])).convert("RGB").resize((382, 215), Image.LANCZOS)
    mask = Image.new("L", shot.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, 381, 214], 12, fill=255)
    im.paste(shot, (16, 105), mask)
    y = 350
    for line in lines:
        d.ellipse([26, y + 9, 34, y + 17], fill=AMBER)
        d.text((46, y), line, font=font(19), fill=LIGHT)
        y += 42
    save(im, "shot_414x573_" + key)

for f in sorted(os.listdir(OUT)):
    i = Image.open(os.path.join(OUT, f))
    print(f, i.size, i.format, "%.1f KB" % (os.path.getsize(os.path.join(OUT, f)) / 1024))
