#!/usr/bin/env python3
"""Draw the front page for 28 November 2026 as a 1024x1024 PNG.

Everything is drawn from scratch with Pillow primitives: no templates,
no pasted images. Text is wrapped by measuring with the real fonts so
nothing overflows its box.
"""
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (24, 24, 22)
NAVY = (16, 32, 66)
RED = (178, 34, 34)
SEA = (188, 214, 232)
LAND = (217, 196, 154)
GREY = (90, 88, 82)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)


def wrap_text(canvas, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if canvas.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(canvas, x, y, w, text, fnt, fill=INK, leading=20):
    lines = wrap_text(canvas, text, fnt, w)
    for line in lines:
        canvas.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def kicker(canvas, x, y, text):
    canvas.text((x, y), text, font=SANS_B(13), fill=RED)
    return y + 20


def headline(canvas, x, y, w, text, size=21, leading=25):
    fnt = SERIF_B(size)
    lines = wrap_text(canvas, text, fnt, w)
    for line in lines:
        canvas.text((x, y), line, font=fnt, fill=INK)
        y += leading
    return y


def rule(canvas, x0, y, x1, width=2, fill=INK):
    canvas.line([(x0, y), (x1, y)], fill=fill, width=width)


def story(canvas, x, y, w, kick, head, body):
    y = kicker(canvas, x, y, kick)
    y = headline(canvas, x, y, w, head)
    y = para(canvas, x, y + 4, w, body, SANS(14), leading=18)
    return y


def draw_masthead(canvas):
    canvas.text((W // 2, 30), "THE WORLD", font=SERIF_B(64),
                fill=NAVY, anchor="ma")
    canvas.text((W // 2, 102), "SATURDAY, 28 NOVEMBER 2026",
                font=SANS_B(16), fill=INK, anchor="ma")
    rule(canvas, 36, 128, 988, width=3, fill=RED)


def draw_lead(canvas):
    x, w = 36, 600
    y = kicker(canvas, x, 146, "LEAD  —  GULF OF OMAN")
    y = headline(canvas, x, y, w,
                 "U.S. disables tanker in Gulf of Oman", size=40, leading=46)
    y = para(canvas, x, y + 8, w,
             "A U.S. aircraft struck the stern of the Palau-flagged bulk "
             "carrier Pacific Archer in the Gulf of Oman on Thursday, "
             "disabling its propulsion after the ship sailed from Bandar "
             "Abbas and ignored repeated warnings to break the American "
             "naval blockade.", SANS(15), leading=20)
    y = para(canvas, x, y + 6, w,
             "The civilian crew was unharmed. President Trump said the "
             "U.S. has \u201cvictory at hand\u201d over Iran, while Tehran "
             "vowed to keep breaking through. CENTCOM says 158 ships have "
             "been diverted and six disabled since the blockade began. "
             "Iran\u2019s claim of warning shots at a U.S. F-16 is "
             "unverified.", SANS(15), leading=20)
    # stat chips
    cy = 492
    stats = [("158", "ships diverted"), ("6", "ships disabled"),
             ("0", "crew harmed")]
    bw, gap = 188, 18
    for i, (num, lab) in enumerate(stats):
        bx = x + i * (bw + gap)
        canvas.rounded_rectangle([bx, cy, bx + bw, cy + 52], radius=8,
                                 outline=NAVY, width=2)
        canvas.text((bx + 14, cy + 5), num, font=SANS_B(22), fill=RED)
        canvas.text((bx + 14, cy + 31), lab, font=SANS(12), fill=GREY)


def draw_map(canvas):
    x0, y0, x1, y1 = 660, 146, 988, 544
    canvas.rounded_rectangle([x0, y0, x1, y1], radius=10,
                             outline=NAVY, width=2)
    canvas.text((x0 + 14, y0 + 10), "THE GULF \u2014 WHERE IT HAPPENED",
                font=SANS_B(13), fill=NAVY)
    mx0, my0, mx1, my1 = x0 + 10, y0 + 36, x1 - 10, y1 - 64
    canvas.rectangle([mx0, my0, mx1, my1], fill=SEA)
    # Iran: land along the top, jagged southern coast
    canvas.polygon([(mx0, my0), (mx1, my0), (mx1, my0 + 52),
                    (mx0 + 210, my0 + 78), (mx0 + 120, my0 + 58),
                    (mx0, my0 + 66)], fill=LAND)
    # Oman: wedge bottom right; U.A.E.: strip bottom left
    canvas.polygon([(mx1 - 118, my1), (mx1, my1), (mx1, my1 - 128),
                    (mx1 - 62, my1 - 88)], fill=LAND)
    canvas.polygon([(mx0, my1), (mx0 + 96, my1), (mx0 + 70, my1 - 52),
                    (mx0, my1 - 30)], fill=LAND)
    canvas.text((mx0 + 12, my0 + 8), "IRAN", font=SANS_B(13), fill=(110, 88, 50))
    canvas.text((mx0 + 14, my1 - 66), "GULF OF OMAN",
                font=SANS_B(13), fill=NAVY)
    canvas.text((mx1 - 92, my1 - 26), "OMAN", font=SANS_B(13), fill=(110, 88, 50))
    canvas.text((mx0 + 12, my1 - 24), "U.A.E.", font=SANS_B(12), fill=(110, 88, 50))
    # Bandar Abbas dot + label
    canvas.ellipse([mx0 + 128, my0 + 66, mx0 + 138, my0 + 76], fill=NAVY)
    canvas.text((mx0 + 142, my0 + 60), "Bandar Abbas",
                font=SANS_B(12), fill=INK)
    # Pacific Archer: red X where it was hit
    hx, hy = mx0 + 168, my0 + 150
    canvas.line([(hx - 9, hy - 9), (hx + 9, hy + 9)], fill=RED, width=4)
    canvas.line([(hx - 9, hy + 9), (hx + 9, hy - 9)], fill=RED, width=4)
    canvas.text((hx + 12, hy - 8), "Pacific Archer \u2014 hit",
                font=SANS_B(12), fill=RED)
    # USS Lincoln: small carrier triangle
    lx, ly = mx0 + 238, my0 + 96
    canvas.polygon([(lx, ly - 8), (lx + 16, ly + 6), (lx - 16, ly + 6)],
                   fill=NAVY)
    canvas.text((lx - 8, ly + 10), "USS Lincoln", font=SANS_B(12), fill=INK)
    # strait label
    canvas.text((mx0 + 150, my0 + 232), "STRAIT OF\nHORMUZ",
                font=SANS_B(12), fill=NAVY)
    para(canvas, x0 + 12, y1 - 52, x1 - x0 - 24,
         "CENTCOM says the U.S. has diverted 158 ships and disabled 6 "
         "since the blockade began.", SANS(12), fill=GREY, leading=15)


def draw_stories(canvas):
    rule(canvas, 36, 566, 988, width=2)
    cols = [(36, 308), (358, 308), (680, 308)]
    items = [
        ("KUWAIT",
         "Kuwait summons Iran envoy over drone strike",
         "Kuwait called in Tehran\u2019s ambassador on 27 November over a "
         "drone attack that killed two Italian technicians. Kuwait and "
         "Italy blame Iran; Tehran denies it."),
        ("JAZAN & THE RED SEA",
         "Houthi projectile hits Aramco refinery",
         "A Houthi projectile struck the Aramco refinery at Jazan on 26 "
         "November, killing a Nepali worker. On 28 November the Saudi-led "
         "coalition said it intercepted a Houthi cruise missile aimed at "
         "Riyadh."),
        ("MARKETS \u2014 BLACK FRIDAY",
         "Stocks post best week since April",
         "Dow +1.2%, S&P 500 +1.6%, Nasdaq +2.3% on Friday 27 November. "
         "Nvidia +0.8% to $150.49. Brent closed around $95 a barrel "
         "(WTI $83.08); OPEC+ meets Sunday."),
        ("UKRAINE",
         "Trump presses Putin; Kyiv owns Libya strike",
         "Trump urged Putin to pull back military aggression in Europe. "
         "Zelenskyy confirmed Ukraine was behind a sea-drone strike on a "
         "Russian warship in Libya; Italy criticised it. The EU\u2019s "
         "\u20ac45bn Ukraine loan is deadlocked."),
        ("CENTRAL BANKS & ASIA",
         "ECB picks de Cos; Asia jumps",
         "The ECB named Spain\u2019s Pablo Hern\u00e1ndez de Cos as its "
         "next president. Shanghai +3.7%, Nikkei +2.1% to 58,711, KOSPI "
         "+4.34% on Friday 27 November."),
        ("IRAN \u2014 SATELLITE WATCH",
         "Underground site growing fast, report says",
         "Satellite images show the underground Behjatabad site in Iran "
         "expanding rapidly \u2014 four tunnel entrances active across "
         "about 50 sq km \u2014 suspected missile storage, according to a "
         "U.S. think-tank report."),
    ]
    for col_i, (cx, cw) in enumerate(cols):
        y = 580
        for k in range(2):
            kick, head, body = items[col_i * 2 + k]
            y = story(canvas, cx, y, cw, kick, head, body)
            y += 18


def draw_ticker(canvas):
    canvas.rectangle([0, 922, W, 978], fill=(12, 12, 12))
    canvas.text((W // 2, 938),
                "DOW +1.2%  \u2022  S&P 500 +1.6%  \u2022  NASDAQ +2.3%  "
                "\u2022  BRENT ~$95  \u2022  WTI $83.08  \u2022  NIKKEI 58,711"
                "  \u2022  KOSPI +4.34%",
                font=SANS_B(15), fill=(255, 214, 64), anchor="ma")
    canvas.text((36, 988),
                "UKMTO: armed men seized a cargo ship 64 nautical miles "
                "south-west of Balhaf, Yemen, on Saturday morning.",
                font=SANS(13), fill=GREY)


def main():
    page = Image.new("RGB", (W, H), PAPER)
    canvas = ImageDraw.Draw(page)
    draw_masthead(canvas)
    draw_lead(canvas)
    draw_map(canvas)
    draw_stories(canvas)
    draw_ticker(canvas)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    page.save(out, "PNG")
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
