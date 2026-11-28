#!/usr/bin/env python3
"""Draw the front page for 28 November 2026 world news as a 1024x1024 PNG.

Layout (fresh design): masthead band, lead story with a drawn Gulf of Oman
schematic on the right, three secondary stories in a row, an AT A GLANCE
box, and a dark ticker strip at the foot. All facts come from the brief.
"""

import textwrap

from PIL import Image, ImageDraw, ImageFont

W = 1024
H = 1024
PAPER = (246, 241, 227)
INK = (25, 23, 19)
RED = (143, 29, 29)
SEA = (169, 200, 216)
SAND = (227, 211, 168)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


class Broadsheet:
    """One-page newspaper: owns the canvas, the type scale and the rules."""

    def __init__(self):
        self.img = Image.new("RGB", (W, H), PAPER)
        self.d = ImageDraw.Draw(self.img)
        self.type = {
            "masthead": font(SERIF_B, 96),
            "headline": font(SERIF_B, 40),
            "subhead": font(SERIF, 23),
            "body": font(SERIF, 19),
            "story_head": font(SERIF_B, 26),
            "story_body": font(SERIF, 17),
            "kicker": font(SANS_B, 18),
            "small_kicker": font(SANS_B, 15),
            "label": font(SANS_B, 15),
            "ticker": font(SANS_B, 16),
            "caption": font(SANS, 14),
            "dateline": font(SANS_B, 16),
        }

    def wrap(self, text, key, width):
        f = self.type[key]
        lines = []
        for chunk in text.split("\n"):
            words = chunk.split()
            cur = ""
            for word in words:
                trial = (cur + " " + word).strip()
                if self.d.textlength(trial, font=f) <= width:
                    cur = trial
                else:
                    if cur:
                        lines.append(cur)
                    cur = word
            if cur:
                lines.append(cur)
        return lines

    def para(self, x, y, width, text, key, leading=None, fill=INK):
        f = self.type[key]
        if leading is None:
            leading = f.size + 7
        for line in self.wrap(text, key, width):
            self.d.text((x, y), line, font=f, fill=fill)
            y += leading
        return y

    def rule(self, x0, y, x1, weight=2, fill=INK):
        self.d.line([(x0, y), (x1, y)], fill=fill, width=weight)

    def kicker(self, x, y, text, fill=RED):
        self.d.text((x, y), text, font=self.type["kicker"], fill=fill)
        return y + 26

    def masthead(self):
        d = self.d
        d.rectangle([14, 14, W - 14, H - 14], outline=INK, width=3)
        d.rectangle([20, 20, W - 20, H - 20], outline=INK, width=1)
        title = "THE WORLD"
        tw = d.textlength(title, font=self.type["masthead"])
        d.text(((W - tw) / 2, 30), title, font=self.type["masthead"], fill=INK)
        self.rule(28, 138, W - 28, 2)
        d.text((28, 148), "SATURDAY, 28 NOVEMBER 2026",
               font=self.type["dateline"], fill=INK)
        right = "THE DAY IN FULL  ·  ONE PAGE"
        d.text((W - 28 - d.textlength(right, font=self.type["dateline"]), 148),
               right, font=self.type["dateline"], fill=INK)
        self.rule(28, 176, W - 28, 4)

    def gulf_panel(self, x, y, w, h):
        """Stylised Gulf of Oman schematic: sand land, blue sea, tanker."""
        d = self.d
        d.rectangle([x, y, x + w, y + h], fill=SEA, outline=INK, width=2)
        # Iran landmass, top-left corner of the panel.
        d.polygon([(x, y), (x + 190, y), (x + 150, y + 120),
                   (x + 60, y + 150), (x, y + 110)], fill=SAND)
        d.text((x + 18, y + 16), "IRAN", font=self.type["label"], fill=INK)
        d.text((x + 18, y + 38), "Bandar Abbas", font=self.type["caption"],
               fill=INK)
        d.ellipse([x + 96, y + 66, x + 104, y + 74], fill=RED)
        # Strait of Hormuz, bottom-left corner, clear of other labels.
        d.text((x + 14, y + h - 52), "Strait of", font=self.type["caption"],
               fill=INK)
        d.text((x + 14, y + h - 34), "Hormuz", font=self.type["caption"],
               fill=INK)
        d.text((x + 120, y + 150), "GULF OF", font=self.type["label"],
               fill=(40, 60, 75))
        d.text((x + 120, y + 170), "OMAN", font=self.type["label"],
               fill=(40, 60, 75))
        # Tanker mid-sea, stern struck: dark hull, red burst at the stern.
        hx, hy = x + 130, y + 235
        d.rectangle([hx, hy, hx + 110, hy + 22], fill=(30, 30, 32))
        d.rectangle([hx + 70, hy - 14, hx + 86, hy], fill=(30, 30, 32))
        burst = [(hx - 6, hy + 11), (hx - 26, hy - 4), (hx - 14, hy + 11),
                 (hx - 26, hy + 26), (hx - 6, hy + 11)]
        d.polygon(burst, fill=RED)
        d.text((hx - 8, hy + 30), "Pacific Archer", font=self.type["caption"],
               fill=INK)
        d.text((hx - 8, hy + 48), "propulsion disabled",
               font=self.type["caption"], fill=RED)

    def stat_pair(self, x, y, w, big, small):
        d = self.d
        d.rectangle([x, y, x + w, y + 64], outline=INK, width=2)
        bf = font(SERIF_B, 30)
        d.text((x + 12, y + 6), big, font=bf, fill=RED)
        d.text((x + 12, y + 40), small, font=self.type["caption"], fill=INK)

    def lead(self):
        x, y = 28, 192
        y = self.kicker(x, y, "GULF OF OMAN  ·  U.S.–IRAN STANDOFF")
        head = ("U.S. DISABLES TANKER\nRUNNING IRAN BLOCKADE\n"
                "AS TRUMP CLAIMS VICTORY")
        for line in head.split("\n"):
            self.d.text((x, y), line, font=self.type["headline"], fill=INK)
            y += 48
        y += 6
        # Standfirst with a red accent bar on its left.
        self.d.rectangle([x, y + 4, x + 5, y + 92], fill=RED)
        y = self.para(x + 16, y, 620,
                      "CENTCOM says a precision strike on the stern of the "
                      "Palau-flagged Pacific Archer left its propulsion "
                      "dead — the first confirmed U.S.–Iran clash at sea.",
                      "subhead", leading=30)
        y += 8
        y = self.para(x, y, 636,
                      "The tanker had left Bandar Abbas and ignored repeated "
                      "warnings before U.S. forces struck on Thursday. Its "
                      "crew was unharmed.", "body", leading=26)
        y += 6
        y = self.para(x, y, 636,
                      "Trump said victory over Iran was “at hand”. Kuwait "
                      "summoned Iran’s envoy after a drone strike killed two "
                      "Italian technicians, blamed on Iran and denied by "
                      "Tehran.", "body", leading=26)
        return y

    def secondary(self, x, y, w, kick, head, body):
        d = self.d
        d.text((x, y), kick, font=self.type["small_kicker"], fill=RED)
        y += 24
        y = self.para(x, y, w, head, "story_head", leading=31)
        y += 4
        y = self.para(x, y, w, body, "story_body", leading=23)
        return y

    def glance(self, y):
        d = self.d
        self.rule(28, y, W - 28, 2)
        y += 8
        d.text((28, y), "AT A GLANCE", font=self.type["kicker"], fill=INK)
        y += 26
        items = [
            "ECB: Pablo Hernández de Cos named next president, succeeding "
            "Christine Lagarde.",
            "Satellite images show a fast-growing underground site at "
            "Behjatabad, Iran.",
            "Israeli airstrikes hit Gaza, including Rafah, on Friday.",
            "Asia rallies: Shanghai +3.7%, Nikkei +2.1%, KOSPI +4.34%.",
        ]
        col_w = 464
        for i, item in enumerate(items):
            cx = 28 + (i % 2) * (col_w + 16)
            cy = y + (i // 2) * 46
            d.text((cx, cy), "▪", font=self.type["body"], fill=RED)
            self.para(cx + 18, cy, col_w - 18, item, "story_body", leading=20)
        return y + 46 + 42

    def ticker(self, y):
        d = self.d
        d.rectangle([28, y, W - 28, y + 46], fill=INK)
        text = ("ALSO TODAY  ·  Mecca pact condemns Houthi attacks  ·  "
                "Jazan hit, one killed  ·  OPEC+ due Sunday")
        d.text((40, y + 14), text, font=self.type["ticker"], fill=PAPER)
        return y + 46


def build(path):
    page = Broadsheet()
    page.masthead()
    # Lead story on the left, Gulf schematic on the right.
    page.gulf_panel(700, 192, 296, 300)
    page.stat_pair(700, 504, 143, "158", "ships diverted")
    page.stat_pair(853, 504, 143, "6", "ships disabled")
    page.lead()
    page.rule(28, 606, W - 28, 2)
    col_w = 309
    xs = [28, 357, 686]
    page.secondary(xs[0], 622, col_w, "MARKETS",
                   "Black Friday rally lifts Wall Street",
                   "The Dow rose about 592 points, the S&P 500 1.6% and the "
                   "Nasdaq 2.3%. Nvidia added 0.8% to $150.49; Brent near "
                   "$95–$98.")
    page.secondary(xs[1], 622, col_w, "UKRAINE",
                   "Trump tells Putin to pull back",
                   "Trump urged Putin to end all military aggression in "
                   "Europe. Zelenskyy confirmed Ukraine’s sea-drone strike "
                   "in Libya.")
    page.secondary(xs[2], 622, col_w, "OPEC+",
                   "OPEC+ meets Sunday as oil rattles",
                   "The producer group gathers on 29 November with prices "
                   "unsettled by the blockade. IndiGo resumed some Jeddah "
                   "and Medina flights.")
    page.glance(820)
    page.ticker(950)
    page.img.save(path, "PNG", optimize=True)


if __name__ == "__main__":
    import os
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    build(out)
    print("wrote", out)
