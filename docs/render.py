#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 README 用的两张图（可重复生成，内容来自真实运行输出）。

用法：python docs/render.py
产物：docs/demo.png（终端审计卡片）、docs/loop.png（八步 × 四颗沙子矩阵）
"""

import os
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONT = "C:/Windows/Fonts/msyh.ttc"
FONT_BOLD = "C:/Windows/Fonts/msyhbd.ttc"

BG = (15, 17, 21)
CARD = (22, 26, 33)
CARD_LINE = (38, 44, 54)
TXT = (228, 232, 238)
DIM = (138, 148, 162)
GREEN = (110, 210, 150)
RED = (255, 110, 110)
AMBER = (240, 180, 90)
CYAN = (120, 195, 235)
BLUE = (130, 165, 240)


def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT, size)


def wrap(draw, text, fnt, max_w):
    """按像素宽度折行，中文按字切。"""
    out, cur = [], ""
    for ch in text:
        if draw.textlength(cur + ch, font=fnt) <= max_w:
            cur += ch
        else:
            out.append(cur)
            cur = ch
    if cur:
        out.append(cur)
    return out


def round_rect(d, box, r, fill, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


# ---------------------------------------------------------------- 图 1：终端卡片
def render_demo():
    cmd = ["python", "scripts/audit.py", "--ledger", "examples/ledger.demo.json", "audit"]
    res = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    lines = (res.stdout or "").strip().splitlines()
    if not lines:
        raise SystemExit(f"审计没输出，先检查：{res.stderr}")

    W, pad = 1240, 44
    f_code = font(21)
    f_out = font(21)
    f_bold = font(21, bold=True)
    lh = 38

    # 预排版：命令行 + 输出行（含折行）
    img0 = Image.new("RGB", (W, 10))
    d0 = ImageDraw.Draw(img0)
    rows = []
    cmd_text = "python scripts/audit.py --ledger examples/ledger.demo.json audit"
    for i, part in enumerate(wrap(d0, cmd_text, f_code, W - pad * 2 - 60)):
        rows.append(("cmd", part, i > 0))
    for ln in lines:
        for j, part in enumerate(wrap(d0, ln, f_out, W - pad * 2 - 30)):
            rows.append(("out", part, j > 0))

    H = 92 + len(rows) * lh + 64
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # 外卡片
    round_rect(d, (16, 16, W - 16, H - 16), 18, CARD, CARD_LINE, 2)
    # 标题栏
    d.line((16, 70, W - 16, 70), fill=CARD_LINE, width=2)
    for i, c in enumerate([(255, 96, 92), (245, 190, 80), (110, 200, 120)]):
        d.ellipse((44 + i * 24, 36, 58 + i * 24, 50), fill=c)
    d.text((W / 2 - 60, 30), "anti-fake-progress", font=font(19), fill=DIM)

    y = 92
    color_of = {
        "【": TXT,
        "事实": DIM,
        "判定": RED,
        "说破": AMBER,
        "唯一动作": CYAN,
        "回填": DIM,
        "本周记分": DIM,
        "     ": DIM,
    }
    for kind, text, cont in rows:
        if kind == "cmd":
            if not cont:
                d.text((pad, y), "$", font=font(21, bold=True), fill=GREEN)
            d.text((pad + 26, y), text, font=f_code, fill=GREEN)
        else:
            col = TXT
            for k, v in color_of.items():
                if text.startswith(k):
                    col = v
                    break
            if text.startswith("【"):
                d.text((pad, y), text, font=f_bold, fill=TXT)
            else:
                d.text((pad + 12, y), text, font=f_out, fill=col)
        y += lh

    # 底部提示条
    d.line((16, H - 62, W - 16, H - 62), fill=CARD_LINE, width=2)
    d.text((pad, H - 50), "只认带链接的外部交付物 · 输入、计划、复盘一律 0 分",
           font=font(17), fill=DIM)

    out = os.path.join(HERE, "demo.png")
    img.save(out, optimize=True)
    print("wrote", out, img.size)


# ---------------------------------------------------------------- 图 2：矩阵
TRAPS = [
    ("01", "认知透支", "没上场，先领了奖"),
    ("02", "多目标逃避", "每条路都正确，所以都能逃"),
    ("03", "计划成瘾", "换计划比执行爽"),
    ("04", "无限准备", "把不敢发包装成还没好"),
    ("05", "伪长期主义", "只看别人十年一鸣惊人"),
    ("06", "高审美枪毙", "用鉴赏力枪毙自己的初稿"),
    ("07", "风口清零", "真机会，假积累"),
    ("08", "护自尊", "从未全力，所以永不失败"),
]

SANDS = [
    ("沙子 01", "强制交付\n丢人的第一版", GREEN),
    ("沙子 02", "记分牌切换为\n外部交付物", CYAN),
    ("沙子 03", "单一主线 +\n无聊锁定期", BLUE),
    ("沙子 04", "AI 降级为\n一线执行工", AMBER),
]

# 每颗沙子精确打击哪几步（对应文章里"四颗沙子"的原始配比）
HITS = {
    0: {1, 3, 5},         # 强制交付 → 01/04/06 步（用 0-based 行号表示 1/4/6）
    1: {0, 1, 2, 4},      # 记分牌 → 认知透支、多目标、计划成瘾、伪长期主义
    2: {1, 4, 6, 0},      # 锁定期 → 多目标、伪长期主义、风口、认知透支
    3: {2, 3, 5, 7},      # AI 降级 → 计划成瘾、无限准备、审美、护自尊
}


def render_loop():
    W, H = 1400, 1060
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    d.text((56, 40), "八步「伪上进」闭环 × 四颗沙子", font=font(38, bold=True), fill=TXT)
    d.text((56, 96), "八步不是性格缺陷，是一台能自我回收的机器；破法不是意志力，是往齿轮里塞它消化不了的东西。",
           font=font(20), fill=DIM)

    col_x0, col_w = 640, 180
    row_y0, row_h = 262, 84

    # --- 第一遍：所有背景与分隔线（先画底，再写字，避免线条压字） ---
    for r in range(len(TRAPS)):
        y = row_y0 + r * row_h
        if r % 2 == 0:
            d.rectangle((48, y - 12, W - 48, y + row_h - 14), fill=(22, 26, 33))
        d.line((48, y + row_h - 14, W - 48, y + row_h - 14), fill=(33, 38, 47), width=1)

    for i, (tag, name, col) in enumerate(SANDS):
        x = col_x0 + i * col_w
        round_rect(d, (x + 6, 150, x + col_w - 6, 240), 12, (26, 31, 39), (44, 51, 62), 1)

    # --- 第二遍：文字 ---
    for i, (tag, name, col) in enumerate(SANDS):
        x = col_x0 + i * col_w
        d.text((x + 20, 160), tag, font=font(16, bold=True), fill=col)
        for k, ln in enumerate(name.split("\n")):
            d.text((x + 20, 186 + k * 24), ln, font=font(16), fill=(196, 202, 212))

    for r, (num, title, desc) in enumerate(TRAPS):
        y = row_y0 + r * row_h
        d.text((64, y - 2), num, font=font(26, bold=True), fill=(84, 94, 110))
        d.text((124, y - 4), title, font=font(24, bold=True), fill=TXT)
        d.text((124, y + 30), desc, font=font(17), fill=DIM)

    # --- 第三遍：命中点 ---
    for r in range(len(TRAPS)):
        y = row_y0 + r * row_h
        for c, (tag, name, col) in enumerate(SANDS):
            cx = col_x0 + c * col_w + col_w // 2
            cy = y + 22
            if r in HITS[c]:
                d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=col)
                d.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=(22, 26, 33))
            else:
                d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), outline=(62, 70, 82), width=2)

    # 底部：死循环回收
    yb = row_y0 + 8 * row_h + 18
    round_rect(d, (48, yb, W - 48, yb + 96), 14, (28, 22, 22), (90, 50, 50), 2)
    d.text((72, yb + 16), "死循环回收机制", font=font(21, bold=True), fill=(255, 130, 130))
    d.text((72, yb + 52),
           "深夜焦虑  →  复盘  →  写一份更详尽的人生计划  →  恢复对未来的期待  →  自动跳回第 03 步  →  再锁五年",
           font=font(19), fill=(215, 205, 205))
    d.text((W - 300, yb + 52), "plan≥2 且 交付=0", font=font(17), fill=(200, 120, 120))

    out = os.path.join(HERE, "loop.png")
    img.save(out, optimize=True)
    print("wrote", out, img.size)


if __name__ == "__main__":
    render_demo()
    render_loop()
