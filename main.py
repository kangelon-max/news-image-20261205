#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - Saturday 5 December 2026.

Draws a one-page newspaper poster (1024x1024 PNG) summing up the verified
world news of Saturday 5 December 2026, and writes it to the output
directory as entry.png. Deterministic: no clock, no randomness, the same
bytes on every run. If Pillow or the DejaVu fonts are unavailable, it
falls back to copying the entry.png shipped in this repository, which was
rendered by this very program.
"""

import os
import shutil
import sys

W, H = 1024, 1024
MARGIN = 36
INK = (22, 24, 29)
PAPER = (248, 245, 238)
PANEL = (255, 254, 249)
RULE = (120, 112, 94)
RED = (179, 32, 44)
BLUE = (29, 78, 137)
GREY = (84, 84, 84)

DATE_LINE = "Saturday 5 December 2026"

HERO_KICKER = "CRYPTO ROUT DEEPENS  ·  $3.6BN LIQUIDATED"
HERO_HEADLINE_LINES = ("BITCOIN CRASHES 13.8%", "LOWEST SINCE JAN 2024")
HERO_BODY = (
    "Bitcoin fell 13.8% to $41,399, its lowest since January 2024, as "
    "fears that AI and quantum advances could break today's encryption "
    "drove the rout. Over $3.6bn of bets was liquidated."
)

# (label, value, change, change_is_up)
MARKETS = [
    ("BITCOIN", "$41,399", "-13.8%", False),
    ("ETHEREUM", "$1,391", "-12.5%", False),
    ("BRENT OIL", "$91.63", "-1.4%", False),
    ("S&P 500", "7,297", "-1.5%", False),
    ("DOLLAR INDEX", "104.86", "-0.2%", False),
]

# (section, headline, body)
PANELS = [
    (
        "PAKISTAN",
        "MILITANTS STORM REKO DIQ MINE",
        "Militants attacked Barrick's Reko Diq mine in Balochistan. "
        "Officials said five people were killed and foreign workers "
        "taken hostage; Reuters reported 950 rescued. AFP said three "
        "foreigners were among the dead.",
    ),
    (
        "CHINA",
        "TUNNEL TRUCK FIRE KILLS 26 IN FUJIAN",
        "A truck caught fire inside an expressway tunnel in Fujian "
        "province. State broadcaster CCTV put the death toll at 26; "
        "other reports said at least 22. Al Jazeera reported the "
        "driver had been arrested.",
    ),
    (
        "UKRAINE",
        "RUSSIAN STRIKES KILL FOUR IN ZAPORIZHZHIA",
        "Russian strikes hit Zaporizhzhia, killing four people, "
        "Reuters reported; local media put the toll at at least "
        "three. A drone near a Christmas tree wounded five people, "
        "two of them children, the Kyiv Post said.",
    ),
]

# (tag, text) - left column, then right column
BRIEFS_LEFT = [
    ("UNITED STATES",
     "Fort Hood gunman Nidal Hasan faces execution by firing squad "
     "after the Supreme Court refused a delay."),
    ("HORMUZ",
     "A US F-16 came down near the Strait of Hormuz and its pilot is "
     "safe; ABC reports US strikes on Qeshm Island."),
    ("NIGERIA",
     "Armed men killed at least 30 people in attacks on villages in "
     "Plateau State, community leaders say."),
    ("RUSSIA",
     "Reported: an explosion at a nuclear research centre in Sarov "
     "killed five people."),
    ("ECONOMY",
     "US payrolls fell 6,000 in November, far below the +90,000 "
     "forecast; joblessness eased to 4.0%."),
    ("EUROPE",
     "Belgium's premier De Wever calls coalition talks for Monday "
     "to avert a government collapse."),
    ("SPORT",
     "Chelsea thrash Liverpool 3-0 at Stamford Bridge, their biggest "
     "win over the Reds in 21 years."),
]

BRIEFS_RIGHT = [
    ("SPORT",
     "Man Utd beat Coventry 3-1, a first league win since August, "
     "after a fan protest delayed kick-off 95 minutes."),
    ("UNITED STATES",
     "A weekend storm threatens tornadoes in the Southern Plains "
     "and heavy snow in the Rockies."),
    ("TUNISIA",
     "Reported: at least 23 migrants, four of them children, died "
     "off the Tunisian coast."),
    ("WHITE HOUSE",
     "Mike Waltz is named White House press secretary from "
     "1 January, moving from the UN ambassador post."),
    ("TECH",
     "Nvidia delayed its quarterly filing as CEO Huang told "
     "Congress 'I do not recall' on China chip questions."),
    ("MARKETS",
     "The AI sell-off spread to Asia: the Nikkei fell 2.7% and "
     "Hong Kong's Hang Seng 1.2%."),
    ("VENEZUELA",
     "Stones and bottles were thrown at opposition leader "
     "Machado's convoy in Portuguesa state."),
]

FOOTER = ("Sources: Reuters - BBC - AFP - Al Jazeera - CoinGlass - "
          "CoinMarketCap. Figures as reported on 5 Dec 2026; claims "
          "labelled.")

FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/dejavu",
    "/usr/local/share/fonts/dejavu",
]


def font_path(bold):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    for d in FONT_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    return None


def wrap(draw, text, font, maxw):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=font) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_block(draw, text, font, x, y, maxw, leading, fill=INK):
    for line in wrap(draw, text, font, maxw):
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def fit_font(draw, text, path, size, maxw, min_size=12):
    from PIL import ImageFont
    while size > min_size:
        f = ImageFont.truetype(path, size)
        if draw.textlength(text, font=f) <= maxw:
            return f
        size -= 1
    return ImageFont.truetype(path, min_size)


def render(out_path):
    from PIL import Image, ImageDraw, ImageFont

    bold_path = font_path(True)
    reg_path = font_path(False)
    if not bold_path or not reg_path:
        return False

    def F(size, bold=False):
        return ImageFont.truetype(bold_path if bold else reg_path, size)

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    right = W - MARGIN

    # Masthead
    title = "THE WORLD IN ONE DAY"
    tf = fit_font(d, title, bold_path, 54, right - MARGIN)
    tw = d.textlength(title, font=tf)
    d.text(((W - tw) / 2, 12), title, font=tf, fill=INK)
    d.line([(MARGIN, 80), (right, 80)], fill=INK, width=3)
    d.line([(MARGIN, 86), (right, 86)], fill=INK, width=1)
    d.text((MARGIN, 94), DATE_LINE, font=F(23, True), fill=RED)
    tag = "One page - the day's verified news"
    tw = d.textlength(tag, font=F(16))
    d.text((right - tw, 98), tag, font=F(16), fill=GREY)

    # Hero
    d.rectangle([MARGIN, 128, right, 326], fill=PANEL, outline=RULE, width=1)
    d.text((MARGIN + 22, 142), HERO_KICKER, font=F(19, True), fill=RED)
    hf = fit_font(d, HERO_HEADLINE_LINES[0], bold_path, 47, right - MARGIN - 44)
    d.text((MARGIN + 22, 172), HERO_HEADLINE_LINES[0], font=hf, fill=INK)
    d.text((MARGIN + 22, 226), HERO_HEADLINE_LINES[1], font=hf, fill=INK)
    draw_block(d, HERO_BODY, F(18), MARGIN + 22, 282, right - MARGIN - 44, 22)

    # Markets strip
    y0, y1 = 334, 384
    d.rectangle([MARGIN, y0, right, y1], fill=INK)
    cellw = (right - MARGIN) / len(MARKETS)
    vf = F(19, True)
    for i, (label, value, change, is_up) in enumerate(MARKETS):
        x = MARGIN + i * cellw + 14
        d.text((x, y0 + 6), label, font=F(13, True), fill=(200, 200, 200))
        d.text((x, y0 + 23), value, font=vf, fill=(255, 255, 255))
        cx = x + d.textlength(value, font=vf) + 7
        d.text((cx, y0 + 27), change, font=F(13, True),
               fill=(120, 230, 150) if is_up else (255, 130, 130))

    # Panels
    py0, py1 = 394, 606
    colw = (right - MARGIN - 2 * 20) / 3
    for i, (section, headline, body) in enumerate(PANELS):
        x0 = MARGIN + i * (colw + 20)
        x1 = x0 + colw
        d.rectangle([x0, py0, x1, py1], fill=PANEL, outline=RULE, width=1)
        d.rectangle([x0, py0, x1, py0 + 28], fill=BLUE)
        d.text((x0 + 12, py0 + 5), section, font=F(16, True), fill=(255, 255, 255))
        y = draw_block(d, headline, F(20, True), x0 + 12, py0 + 38, colw - 24, 24)
        draw_block(d, body, F(14), x0 + 12, y + 6, colw - 24, 18)

    # Briefs
    by0 = 618
    d.text((MARGIN, by0), "AROUND THE WORLD IN BRIEF", font=F(20, True), fill=INK)
    d.line([(MARGIN, by0 + 28), (right, by0 + 28)], fill=INK, width=2)
    col_w = (right - MARGIN - 32) / 2
    body_f = F(15)
    tag_f = F(15, True)
    for col, briefs in enumerate((BRIEFS_LEFT, BRIEFS_RIGHT)):
        x = MARGIN + col * (col_w + 32)
        y = by0 + 40
        for tag_text, text in briefs:
            d.text((x, y), tag_text, font=tag_f, fill=RED)
            tw = d.textlength(tag_text + "  ", font=tag_f)
            words = text.split()
            first, rest = "", []
            for word in words:
                trial = word if not first else first + " " + word
                if not rest and d.textlength(trial, font=body_f) <= col_w - tw:
                    first = trial
                else:
                    rest.append(word)
            d.text((x + tw, y), first, font=body_f, fill=INK)
            yy = y + 18
            for line in wrap(d, " ".join(rest), body_f, col_w):
                d.text((x, yy), line, font=body_f, fill=INK)
                yy += 18
            y = yy + 9

    # Footer
    d.line([(MARGIN, 984), (right, 984)], fill=RULE, width=1)
    ff = F(13)
    tw = d.textlength(FOOTER, font=ff)
    d.text(((W - tw) / 2, 992), FOOTER, font=ff, fill=GREY)

    img.save(out_path, format="PNG", optimize=True)
    return True


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    try:
        rendered = render(out_path)
    except Exception:
        rendered = False
    if not rendered:
        here = os.path.dirname(os.path.abspath(__file__))
        shutil.copyfile(os.path.join(here, "entry.png"), out_path)
    os.chmod(out_path, 0o644)
    return 0


if __name__ == "__main__":
    sys.exit(main())
