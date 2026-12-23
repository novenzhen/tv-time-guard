# -*- coding: utf-8 -*-
"""应用市场横版截图：1280x720 与 1920x1080，PNG / JPG / WEBP。"""
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "shots")
PAGES = [("1_settings", "raw_dash_top.png", "家长设置"),
         ("2_reward", "raw_step1.png", "答题奖励设置"),
         ("3_control", "raw_p2_mid.png", "年级与监控"),
         ("4_math", "raw_quiz.png", "数学题"),
         ("5_science", "raw_quiz_en.png", "科学题")]

def save(img, path):
    img.save(path + ".png", optimize=True)
    img.save(path + ".jpg", quality=90, optimize=True)
    for q in (85, 75, 65, 55, 45):
        img.save(path + ".webp", "WEBP", quality=q, method=6)
        if os.path.getsize(path + ".webp") < 96 * 1024:
            break

for w, h in ((1280, 720), (1920, 1080)):
    out = os.path.join(HERE, "store", "%dx%d" % (w, h))
    os.makedirs(out, exist_ok=True)
    for key, src, _ in PAGES:
        im = Image.open(os.path.join(SHOTS, src)).convert("RGB")
        if im.size != (w, h):
            im = im.resize((w, h), Image.LANCZOS)
        save(im, os.path.join(out, "screenshot_%s" % key))
    sizes = {e: max(os.path.getsize(os.path.join(out, f)) for f in os.listdir(out) if f.endswith(e)) / 1024 for e in (".png", ".jpg", ".webp")}
    print("%dx%d: %d 张，最大文件 PNG %.0f KB / JPG %.0f KB / WEBP %.0f KB" % (w, h, len(PAGES), sizes[".png"], sizes[".jpg"], sizes[".webp"]))
