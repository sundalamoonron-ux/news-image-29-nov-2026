#!/usr/bin/env python3
"""Render ulang entry.png news-image-20261129 (RESUBMIT v2).
Satu gambar koran 1024x1024: 6 berita yang SAMA dari 29 Nov 2026.
Perbaikan vs v1: lead story Taiwan full-width, kicker merah per berita,
aksen warna secukupnya, ikon digambar ulang lebih tebal agar kebaca di
thumbnail, hierarki headline/deck lebih kuat, footer penegas tanggal.
Pure Python + PIL, tanpa network.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (246, 241, 229)
INK = (22, 19, 15)
RED = (158, 27, 27)
BLUE = (32, 80, 126)
GREEN = (46, 107, 52)
GOLD = (169, 123, 31)
GRAY = (107, 100, 90)
RULE = (60, 52, 44)

FD = "/usr/share/fonts/truetype/dejavu"
FL = "/usr/share/fonts/truetype/liberation"

def serif_b(size):
    return ImageFont.truetype(os.path.join(FD, "DejaVuSerif-Bold.ttf"), size)

def serif(size):
    return ImageFont.truetype(os.path.join(FD, "DejaVuSerif.ttf"), size)

def sans_b(size):
    return ImageFont.truetype(os.path.join(FD, "DejaVuSans-Bold.ttf"), size)

def sans(size):
    return ImageFont.truetype(os.path.join(FD, "DejaVuSans.ttf"), size)

def wrap(draw, text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def text_block(draw, x, y, lines, font, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y

# ---------------- icons (thick strokes, bold shapes) ----------------

def icon_globe(d, x, y, s, ink=INK):
    d.ellipse([x, y, x + s, y + s], outline=ink, width=6)
    d.ellipse([x + s * 0.28, y, x + s * 0.72, y + s], outline=ink, width=5)
    d.line([x, y + s * 0.5, x + s, y + s * 0.5], fill=ink, width=5)
    d.arc([x, y + s * 0.18, x + s, y + s * 0.82], 200, 340, fill=ink, width=5)
    d.arc([x, y + s * 0.18, x + s, y + s * 0.82], 20, 160, fill=ink, width=5)

def icon_ballot(d, x, y, s, ink=INK, red=RED):
    # box
    d.rectangle([x, y + s * 0.42, x + s * 0.92, y + s * 0.95], outline=ink, width=6)
    d.line([x, y + s * 0.42, x + s * 0.14, y + s * 0.24], fill=ink, width=6)
    d.line([x + s * 0.14, y + s * 0.24, x + s * 0.98, y + s * 0.24], fill=ink, width=6)
    d.line([x + s * 0.92, y + s * 0.42, x + s * 0.98, y + s * 0.24], fill=ink, width=6)
    d.line([x + s * 0.3, y + s * 0.42, x + s * 0.68, y + s * 0.42], fill=ink, width=6)
    # ballot card + red check
    d.polygon([(x + s * 0.30, y + s * 0.02), (x + s * 0.62, y - s * 0.06),
               (x + s * 0.74, y + s * 0.22), (x + s * 0.42, y + s * 0.30)],
              outline=ink, width=5)
    d.line([x + s * 0.42, y + s * 0.16, x + s * 0.50, y + s * 0.26,
            x + s * 0.66, y + s * 0.02], fill=red, width=7)

def icon_parliament(d, x, y, s, ink=INK):
    d.polygon([(x, y + s * 0.34), (x + s * 0.5, y + s * 0.06),
               (x + s, y + s * 0.34)], outline=ink, width=6)
    d.ellipse([x + s * 0.44, y + s * 0.18, x + s * 0.56, y + s * 0.30],
              fill=ink)
    for i in range(4):
        cx = x + s * (0.14 + i * 0.24)
        d.line([cx, y + s * 0.40, cx, y + s * 0.80], fill=ink, width=7)
    d.line([x, y + s * 0.86, x + s, y + s * 0.86], fill=ink, width=7)
    d.line([x + s * 0.06, y + s * 0.94, x + s * 0.94, y + s * 0.94],
           fill=ink, width=7)

def icon_blast(d, x, y, s, ink=INK, red=RED):
    # school block
    d.rectangle([x, y + s * 0.34, x + s * 0.62, y + s * 0.94],
                outline=ink, width=6)
    d.rectangle([x + s * 0.68, y + s * 0.52, x + s, y + s * 0.94],
                outline=ink, width=6)
    for wx in (0.12, 0.30, 0.48):
        d.rectangle([x + s * wx, y + s * 0.48, x + s * (wx + 0.09),
                     y + s * 0.62], outline=ink, width=4)
    d.rectangle([x + s * 0.26, y + s * 0.72, x + s * 0.38, y + s * 0.94],
                outline=ink, width=4)
    # warning triangle, red
    cx, cy = x + s * 0.62, y + s * 0.16
    d.polygon([(cx, cy - s * 0.16), (cx + s * 0.20, cy + s * 0.16),
               (cx - s * 0.20, cy + s * 0.16)], fill=red, outline=ink, width=4)
    d.line([cx, cy - s * 0.05, cx, cy + s * 0.07], fill=(255, 255, 255), width=5)
    d.point([cx, cy + s * 0.11], fill=(255, 255, 255))

def icon_quake(d, x, y, s, ink=INK, blue=BLUE, red=RED):
    # seismograph zigzag
    pts = [(x, y + s * 0.30), (x + s * 0.18, y + s * 0.30),
           (x + s * 0.28, y + s * 0.08), (x + s * 0.38, y + s * 0.46),
           (x + s * 0.48, y + s * 0.14), (x + s * 0.58, y + s * 0.38),
           (x + s * 0.68, y + s * 0.30), (x + s, y + s * 0.30)]
    d.line(pts, fill=red, width=6, joint="curve")
    # waves
    for k, yy in enumerate((0.62, 0.76, 0.90)):
        d.arc([x, y + s * yy - s * 0.10, x + s * 0.45, y + s * yy + s * 0.10],
              200, 340, fill=blue, width=6)
        d.arc([x + s * 0.55, y + s * yy - s * 0.10, x + s, y + s * yy + s * 0.10],
              200, 340, fill=blue, width=6)

def icon_tennis(d, x, y, s, ink=INK, green=GREEN, gold=GOLD):
    # racket
    d.ellipse([x, y, x + s * 0.56, y + s * 0.56], outline=ink, width=6)
    for i in range(1, 4):
        d.line([x + s * 0.56 * i / 4, y + s * 0.04,
                x + s * 0.56 * i / 4, y + s * 0.52], fill=ink, width=3)
        d.line([x + s * 0.04, y + s * 0.56 * i / 4,
                x + s * 0.52, y + s * 0.56 * i / 4], fill=ink, width=3)
    d.line([x + s * 0.28, y + s * 0.56, x + s * 0.42, y + s * 0.95],
           fill=ink, width=8)
    # trophy
    tx, ty = x + s * 0.62, y + s * 0.10
    d.polygon([(tx, ty), (tx + s * 0.36, ty), (tx + s * 0.30, ty + s * 0.34),
               (tx + s * 0.06, ty + s * 0.34)], outline=gold, width=5)
    d.arc([tx - s * 0.08, ty + s * 0.02, tx + s * 0.08, ty + s * 0.22],
          90, 270, fill=gold, width=5)
    d.arc([tx + s * 0.28, ty + s * 0.02, tx + s * 0.44, ty + s * 0.22],
          270, 90, fill=gold, width=5)
    d.line([tx + s * 0.18, ty + s * 0.34, tx + s * 0.18, ty + s * 0.52],
           fill=gold, width=6)
    d.line([tx + s * 0.06, ty + s * 0.52, tx + s * 0.30, ty + s * 0.52],
           fill=gold, width=6)

def icon_dome(d, x, y, s, ink=INK, red=RED):
    # solid dome (reads at small size) + finial + drum + columns
    d.pieslice([x + s * 0.24, y + s * 0.04, x + s * 0.76, y + s * 0.56],
               180, 360, fill=ink)
    d.line([x + s * 0.50, y - s * 0.08, x + s * 0.50, y + s * 0.04],
           fill=ink, width=5)
    d.ellipse([x + s * 0.46, y - s * 0.13, x + s * 0.54, y - s * 0.05],
              fill=red)
    d.rectangle([x + s * 0.20, y + s * 0.56, x + s * 0.80, y + s * 0.62],
                fill=ink)
    for i in range(4):
        cx = x + s * (0.30 + i * 0.14)
        d.line([cx, y + s * 0.66, cx, y + s * 0.88], fill=ink, width=6)
    d.line([x + s * 0.16, y + s * 0.92, x + s * 0.84, y + s * 0.92],
           fill=ink, width=6)

# ---------------- layout ----------------

def story_cell(d, x, y, w, h, kicker, headline, deck, icon_fn, accent):
    d.line([x, y, x + w, y], fill=RULE, width=2)
    d.text((x, y + 10), kicker, font=sans_b(20), fill=RED)
    iw = 84
    icon_fn(d, x + 2, y + 42, iw)
    tx = x + iw + 14
    tw = w - iw - 14
    hl = wrap(d, headline, serif_b(32), tw)
    yy = text_block(d, tx, y + 36, hl, serif_b(32), INK, 38)
    dk = wrap(d, deck, serif(22), tw)
    text_block(d, tx, yy + 4, dk, serif(22), INK, 27)

def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    # outer double frame
    d.rectangle([14, 14, W - 15, H - 15], outline=INK, width=3)
    d.rectangle([22, 22, W - 23, H - 23], outline=RULE, width=1)

    # ---- masthead ----
    icon_globe(d, 48, 44, 92)
    d.text((180, 40), "THE WORLD", font=serif_b(80), fill=INK)
    d.text((180, 122), "IN ONE DAY", font=serif_b(80), fill=INK)
    d.line([52, 216, W - 52, 216], fill=INK, width=3)
    date_font = serif_b(26)
    date = "SUNDAY, 29 NOVEMBER 2026"
    dw = d.textlength(date, font=date_font)
    d.text(((W - dw) / 2, 226), date, font=date_font, fill=INK)
    d.line([52, 262, W - 52, 262], fill=INK, width=3)
    d.line([52, 267, W - 52, 267], fill=RED, width=2)

    # ---- lead story: Taiwan (full width) ----
    ly = 282
    d.text((52, ly), "LEAD STORY  ·  TAIWAN ELECTION", font=sans_b(22), fill=RED)
    icon_ballot(d, 800, ly + 38, 140)
    hl = wrap(d, "TAIWAN VOTES", serif_b(60), 720)
    yy = text_block(d, 52, ly + 32, hl, serif_b(60), INK, 66)
    dk = wrap(d, "KMT wins 11 of 22 local races; nuclear referendum passes",
              serif(28), 720)
    text_block(d, 52, yy + 8, dk, serif(28), INK, 34)
    d.line([52, 478, W - 52, 478], fill=INK, width=2)

    # ---- 2x2 grid ----
    gx0, gx1 = 52, 530
    gw = 442
    story_cell(d, gx0, 494, gw, 185, "SPAIN  ·  ELECTION",
               "SPAIN VOTES TODAY",
               "38.6 million vote for a new parliament",
               icon_parliament, INK)
    story_cell(d, gx1, 494, gw, 185, "AFGHANISTAN  ·  BLAST",
               "BLAST AT AFGHAN SCHOOL",
               "10 killed, 110 hurt in Kunar; mostly children",
               icon_blast, RED)
    d.line([52, 689, W - 52, 689], fill=RULE, width=2)
    story_cell(d, gx0, 705, gw, 185, "CALIFORNIA  ·  EARTHQUAKE",
               "QUAKE SHAKES CALIFORNIA",
               "Magnitude 5.0 off the coast; felt in Los Angeles",
               icon_quake, BLUE)
    story_cell(d, gx1, 705, gw, 185, "SPORT  ·  DAVIS CUP",
               "ALCARAZ LEADS SPAIN TO FINAL",
               "Spain beats Britain 2-0 in Bologna",
               icon_tennis, GREEN)
    d.line([52, 894, W - 52, 894], fill=INK, width=2)

    # ---- bottom wide story: Netanyahu ----
    by = 906
    d.text((52, by), "ISRAEL  ·  UNITY DEAL", font=sans_b(20), fill=RED)
    icon_dome(d, 844, by + 4, 92)
    hl = wrap(d, "NETANYAHU OFFERS RIVAL TOP JOB", serif_b(32), 760)
    yy = text_block(d, 52, by + 26, hl, serif_b(32), INK, 38)
    dk = wrap(d, "Eisenkot would serve first as PM in unity deal", serif(22), 760)
    text_block(d, 52, yy + 4, dk, serif(22), INK, 27)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, optimize=True)
    print("saved", out, os.path.getsize(out), "bytes")

if __name__ == "__main__":
    main()
