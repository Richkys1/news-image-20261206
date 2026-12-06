#!/usr/bin/env python3
"""Draw "6 December 2026 - the day in one image" (1024x1024 PNG).

Deterministic: no clock, no random, no network. Same input always
produces the same bytes. Stories are the day's news of Sunday
6 December 2026, as reported that day.
"""

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

NAVY = (11, 31, 58)
NAVY_LIGHT = (24, 48, 84)
GOLD = (232, 163, 61)
PAPER = (244, 246, 248)
INK = (17, 24, 39)
MUTED = (90, 102, 122)
WHITE = (255, 255, 255)
RED = (178, 44, 36)
TEAL = (14, 124, 123)
LINE = (205, 212, 222)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(f"{FONT_DIR}/{name}", size)


F_TITLE = lambda s: font("DejaVuSans-Bold.ttf", s)
F_BODY = lambda s: font("DejaVuSans.ttf", s)
F_SMALL = lambda s: font("DejaVuSans-Bold.ttf", s)

# --- the day's stories -------------------------------------------------
LEAD_KICKER = "LEAD  ·  SLOVENIA"
LEAD_HEAD = "Slovenia votes on the law that could cut \u20ac777 million from welfare"
LEAD_DEK = (
    "Voters decide the ZIURS development act today. Rejection needs a No "
    "majority \u2014 and No votes from at least one in five of all eligible voters."
)

NUMBERS = [
    ("49%", "Barrow leads the Gambia count"),
    ("26", "killed in a China tunnel fire"),
    ("8", "workers killed at a Pakistan mine"),
    ("1:23.956", "Hadjar\u2019s maiden pole lap"),
]

GRID = [
    ("ABU DHABI", TEAL,
     "Hadjar on pole for the F1 season finale",
     "Maiden pole at Yas Marina; race today."),
    ("GAMBIA", TEAL,
     "Barrow leads as Gambia counts its votes",
     "49.04% with 18.87% reported; Darboe on 29.81%."),
    ("PAKISTAN", RED,
     "Eight workers killed in attack on Reko Diq mine",
     "Gunmen stormed the camp; 7 attackers killed."),
    ("CHINA", RED,
     "Truck fire in highway tunnel kills 26",
     "Tyre blaze trapped a bus in Fujian tunnel."),
    ("UKRAINE", RED,
     "Russian attack kills four, Zelensky says",
     "A major drone and missile assault, Kyiv reports."),
    ("FOOTBALL", TEAL,
     "Ireland reach a first Women\u2019s World Cup",
     "Beat Poland 3\u20130 on aggregate in Dublin."),
]


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns lines that all fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, xy, lines, fnt, fill, leading):
    x, y = xy
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def draw(path):
    img = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(img)

    # --- header ------------------------------------------------------
    d.rectangle([0, 0, W, 108], fill=NAVY)
    d.rectangle([0, 108, W, 112], fill=GOLD)
    d.text((36, 22), "6 DECEMBER 2026", font=F_TITLE(56), fill=WHITE)
    d.text((36, 82), "THE DAY IN ONE IMAGE", font=F_SMALL(20), fill=GOLD)

    # --- lead panel --------------------------------------------------
    d.rectangle([0, 112, W, 452], fill=NAVY_LIGHT)
    d.text((36, 138), LEAD_KICKER, font=F_SMALL(22), fill=GOLD)
    head_lines = wrap(d, LEAD_HEAD, F_TITLE(44), 952)
    assert len(head_lines) <= 2, f"lead headline spills: {head_lines}"
    y = text_block(d, (36, 172), head_lines, F_TITLE(44), WHITE, 54)
    dek_lines = wrap(d, LEAD_DEK, F_BODY(25), 952)
    assert len(dek_lines) <= 2, f"lead dek spills: {dek_lines}"
    text_block(d, (36, y + 14), dek_lines, F_BODY(25), (205, 216, 232), 33)

    # --- numbers strip -----------------------------------------------
    d.rectangle([0, 452, W, 586], fill=PAPER)
    d.line([0, 586, W, 586], fill=LINE, width=2)
    cell_w = W // 4
    for i, (num, label) in enumerate(NUMBERS):
        x0 = i * cell_w
        if i:
            d.line([x0, 470, x0, 570], fill=LINE, width=2)
        nw = d.textlength(num, font=F_TITLE(40))
        d.text((x0 + (cell_w - nw) / 2, 468), num, font=F_TITLE(40), fill=NAVY)
        lab = wrap(d, label, F_BODY(17), cell_w - 28)
        assert len(lab) <= 2, f"number label spills: {lab}"
        lx = x0 + 14
        ly = 522
        for line in lab:
            lw = d.textlength(line, font=F_BODY(17))
            d.text((x0 + (cell_w - lw) / 2, ly), line, font=F_BODY(17), fill=MUTED)
            ly += 21

    # --- story grid --------------------------------------------------
    gx, gy = 36, 612
    cw, ch, gap = 464, 114, 16
    for i, (tag, colour, head, sub) in enumerate(GRID):
        col, row = i % 2, i // 2
        x0 = gx + col * (cw + gap)
        y0 = gy + row * (ch + gap)
        d.rectangle([x0, y0, x0 + cw, y0 + ch], outline=LINE, width=2)
        d.rectangle([x0, y0, x0 + 8, y0 + ch], fill=colour)
        d.text((x0 + 24, y0 + 12), tag, font=F_SMALL(17), fill=colour)
        h_lines = wrap(d, head, F_TITLE(21), cw - 48)
        assert len(h_lines) <= 2, f"grid headline spills: {h_lines}"
        yy = text_block(d, (x0 + 24, y0 + 36), h_lines, F_TITLE(21), INK, 26)
        s_lines = wrap(d, sub, F_BODY(16), cw - 48)
        assert len(s_lines) <= 1, f"grid sub spills: {s_lines}"
        text_block(d, (x0 + 24, yy + 4), s_lines, F_BODY(16), MUTED, 20)

    # --- footer ------------------------------------------------------
    d.text((36, 992), "Stories as reported on 6 December 2026.",
           font=F_BODY(15), fill=MUTED)

    img.save(path, format="PNG", optimize=False)


if __name__ == "__main__":
    import sys
    draw(sys.argv[1] if len(sys.argv) > 1 else "entry.png")
