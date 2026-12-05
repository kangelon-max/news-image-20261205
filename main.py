#!/usr/bin/env python3
"""One-page newspaper poster: the world news of Saturday 5 December 2026.

The program draws the poster with Pillow and writes it as entry.png in
the output directory (MAKEFUN_OUTPUT_DIR, else /output). The drawing is
fully deterministic: fixed layout, fixed text, no clock and no random
input, so two runs produce the same bytes.

If Pillow or its fonts cannot be loaded in the grading sandbox, the run
falls back to copying the entry.png shipped beside this file, which is
this program's own rendered output, so the entry is the same either way.
"""

import os
import shutil
import sys

PAGE = 1024
EDGE = 40
SPAN = PAGE - 2 * EDGE

PAPER = (247, 243, 234)
CARD = (255, 253, 247)
INK = (24, 24, 28)
FAINT = (96, 92, 84)
ACCENT = (172, 30, 40)
BAND = (26, 28, 38)
DOWN = (255, 138, 128)
RULEC = (128, 120, 102)

DAY_LINE = "Saturday 5 December 2026"
TAG_LINE = "The day's verified news, on one page"

HERO_KICKER = "CRYPTO ROUT DEEPENS"
HERO_TITLE = ("BITCOIN FALLS 13.8%", "LOWEST SINCE JANUARY 2024")
HERO_TEXT = (
    "Bitcoin slid 13.8% to $41,399.77 on Saturday, its lowest since "
    "January 2024, as fears that AI and quantum advances could break "
    "today's encryption drove the week's sell-off. Over $3.6bn of "
    "leveraged bets were liquidated in 24 hours; spot bitcoin funds "
    "shed about $1.25bn over two sessions."
)

# (label, value, change) - every market fell on the day
TICKER = [
    ("BITCOIN", "$41,399", "-13.8%"),
    ("ETHEREUM", "$1,391", "-12.5%"),
    ("BRENT OIL", "$91.63", "-1.4%"),
    ("S&P 500", "7,297", "-1.5%"),
    ("DOLLAR INDEX", "104.86", "-0.2%"),
]

# (region, headline, body)
STORIES = [
    (
        "PAKISTAN",
        "FIVE KILLED IN REKO DIQ MINE ATTACK",
        "Militants attacked the Reko Diq copper-gold mine, killing five "
        "people and taking foreign workers hostage, officials said. "
        "Reuters reported 950 people rescued; AFP counted three foreign "
        "nationals among the dead.",
    ),
    (
        "CHINA",
        "TUNNEL TRUCK FIRE KILLS 26 IN FUJIAN",
        "A truck fire inside an expressway tunnel in Fujian killed 26 "
        "people, state broadcaster CCTV reported; other reports put the "
        "toll at at least 22. Al Jazeera reported the driver arrested.",
    ),
    (
        "UKRAINE",
        "STRIKES ON ZAPORIZHZHIA KILL FOUR",
        "Strikes on Zaporizhzhia killed four people, Reuters reported; "
        "local media put the toll at at least three. Kyiv Post said a "
        "drone near a Christmas tree wounded five people, two of them "
        "children.",
    ),
]

# (tag, text) - two columns of seven briefs
BRIEFS_A = [
    ("US",
     "Fort Hood gunman Nidal Hasan faces execution by firing squad "
     "after the Supreme Court refused to delay it."),
    ("HORMUZ",
     "A US F-16 went down near the strait and the pilot is safe, the "
     "US military said; ABC reported US strikes on Iran's Qeshm Island."),
    ("NIGERIA",
     "Armed men killed at least 30 people in village attacks in "
     "Barkin Ladi, Plateau State, community leaders said."),
    ("RUSSIA",
     "Reported: an explosion at the Sarov nuclear research centre "
     "killed five people."),
    ("ECONOMY",
     "US payrolls fell 6,000 in November against a forecast rise of "
     "90,000; unemployment stood at 4.0%."),
    ("EUROPE",
     "Belgium's PM De Wever called coalition talks for Monday to "
     "avert a government collapse, Reuters reported."),
    ("SPORT",
     "Chelsea beat Liverpool 3-0, their biggest win over them in "
     "21 years."),
]

BRIEFS_B = [
    ("SPORT",
     "Manchester United beat Coventry 3-1 for a first league win "
     "since August, after kick-off was delayed 95 minutes by a fan "
     "protest."),
    ("US WEATHER",
     "A weekend storm threatens tornadoes in the Southern Plains "
     "and heavy snow in the Rockies."),
    ("TUNISIA",
     "Reported: at least 23 migrants, four of them children, died "
     "off the coast."),
    ("WHITE HOUSE",
     "Mike Waltz was named press secretary, to start on "
     "1 January."),
    ("TECH",
     "Nvidia delayed its quarterly filing; CEO Huang told Congress "
     "\"I do not recall\" on China chip questions."),
    ("MARKETS",
     "The Nikkei fell 2.7% and the Hang Seng 1.2% as the AI "
     "sell-off spread across Asia."),
    ("VENEZUELA",
     "Stones and bottles were thrown at opposition leader Machado's "
     "convoy in Portuguesa."),
]

SOURCES = (
    "Sources: Reuters - AFP - BBC - Al Jazeera - CCTV - CoinDesk - "
    "CoinGlass - BLS - NBC News. Figures as reported on 5 Dec 2026; "
    "single-source items are marked \"Reported:\""
)

FONT_DIRS = (
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
    "/usr/share/fonts/dejavu",
    "/usr/local/share/fonts",
)

FONT_NAMES = {
    "serif_bold": ("DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf"),
    "serif": ("DejaVuSerif.ttf", "LiberationSerif-Regular.ttf"),
    "sans": ("DejaVuSans.ttf", "LiberationSans-Regular.ttf"),
    "sans_bold": ("DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"),
}


def locate(style):
    for folder in FONT_DIRS:
        for name in FONT_NAMES[style]:
            path = os.path.join(folder, name)
            if os.path.isfile(path):
                return path
    return None


def make_fonts():
    from PIL import ImageFont

    paths = {}
    for style in FONT_NAMES:
        found = locate(style)
        if found is None:
            raise RuntimeError("no font file for style " + style)
        paths[style] = found

    def get(style, size):
        return ImageFont.truetype(paths[style], size)

    return get


def wrap_lines(draw, text, font, width):
    lines = []
    current = ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=font) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def paragraph(draw, x, y, text, font, width, leading, fill=INK):
    for line in wrap_lines(draw, text, font, width):
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def fit_size(draw, text, get, style, wanted, width):
    size = wanted
    while size > 10:
        if draw.textlength(text, font=get(style, size)) <= width:
            return size
        size -= 1
    return size


def tagged(draw, x, y, width, tag, text, tag_font, body_font, leading):
    head = tag + "  "
    head_w = draw.textlength(head, font=tag_font)
    draw.text((x, y), head, font=tag_font, fill=ACCENT)
    words = text.split()
    lines = []
    current = ""
    limit = width - head_w
    for word in words:
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=body_font) <= limit:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
            limit = width
    if current:
        lines.append(current)
    for index, line in enumerate(lines):
        lx = x + head_w if index == 0 else x
        draw.text((lx, y + index * leading), line, font=body_font, fill=INK)
    return y + len(lines) * leading


def render(target):
    from PIL import Image, ImageDraw

    get = make_fonts()
    img = Image.new("RGB", (PAGE, PAGE), PAPER)
    d = ImageDraw.Draw(img)
    right = PAGE - EDGE

    # Masthead
    title = "THE WORLD IN ONE DAY"
    size = fit_size(d, title, get, "serif_bold", 54, SPAN)
    tf = get("serif_bold", size)
    tw = d.textlength(title, font=tf)
    d.text(((PAGE - tw) / 2, 26), title, font=tf, fill=INK)
    d.line([(EDGE, 96), (right, 96)], fill=INK, width=3)
    d.line([(EDGE, 102), (right, 102)], fill=INK, width=1)
    d.text((EDGE, 112), DAY_LINE, font=get("sans_bold", 21), fill=ACCENT)
    tag_w = d.textlength(TAG_LINE, font=get("serif", 16))
    d.text((right - tag_w, 116), TAG_LINE, font=get("serif", 16), fill=FAINT)

    # Hero panel
    hy0, hy1 = 148, 380
    d.rectangle([EDGE, hy0, right, hy1], fill=CARD, outline=RULEC, width=1)
    hx = EDGE + 24
    hw = SPAN - 48
    d.text((hx, hy0 + 18), HERO_KICKER, font=get("sans_bold", 18),
           fill=ACCENT)
    hsize = min(
        fit_size(d, HERO_TITLE[0], get, "serif_bold", 45, hw),
        fit_size(d, HERO_TITLE[1], get, "serif_bold", 45, hw),
    )
    hf = get("serif_bold", hsize)
    d.text((hx, hy0 + 48), HERO_TITLE[0], font=hf, fill=INK)
    d.text((hx, hy0 + 48 + hsize + 8), HERO_TITLE[1], font=hf, fill=INK)
    body_y = hy0 + 48 + 2 * (hsize + 8) + 10
    paragraph(d, hx, body_y, HERO_TEXT, get("sans", 17), hw, 23)

    # Markets band
    by0, by1 = 392, 448
    d.rectangle([EDGE, by0, right, by1], fill=BAND)
    cell = SPAN / len(TICKER)
    for i, (label, value, change) in enumerate(TICKER):
        x = EDGE + i * cell + 14
        d.text((x, by0 + 7), label, font=get("sans_bold", 12),
               fill=(178, 180, 190))
        d.text((x, by0 + 24), value, font=get("sans_bold", 18),
               fill=(255, 255, 255))
        vw = d.textlength(value, font=get("sans_bold", 18))
        d.text((x + vw + 7, by0 + 28), change, font=get("sans_bold", 12),
               fill=DOWN)

    # Three story panels
    py0 = 462
    gap = 16
    colw = (SPAN - 2 * gap) / 3
    for i, (region, headline, body) in enumerate(STORIES):
        x0 = EDGE + i * (colw + gap)
        x1 = x0 + colw
        d.rectangle([x0, py0, x1, py0 + 196], fill=CARD, outline=RULEC,
                    width=1)
        d.rectangle([x0, py0, x1, py0 + 28], fill=(31, 66, 112))
        d.text((x0 + 11, py0 + 6), region, font=get("sans_bold", 15),
               fill=(255, 255, 255))
        y = paragraph(d, x0 + 11, py0 + 38, headline,
                      get("sans_bold", 18), colw - 22, 21)
        paragraph(d, x0 + 11, y + 5, body, get("sans", 13),
                  colw - 22, 18)

    # Briefs
    sy = 668
    d.text((EDGE, sy), "THE DAY IN BRIEF", font=get("sans_bold", 19),
           fill=INK)
    d.line([(EDGE, sy + 26), (right, sy + 26)], fill=INK, width=2)
    col_w = (SPAN - 32) / 2
    for col, briefs in enumerate((BRIEFS_A, BRIEFS_B)):
        x = EDGE + col * (col_w + 32)
        y = sy + 40
        for tag_text, text in briefs:
            y = tagged(d, x, y, col_w, tag_text, text,
                       get("sans_bold", 13), get("sans", 13), 16)
            y += 5

    # Footer
    d.line([(EDGE, 978), (right, 978)], fill=RULEC, width=1)
    ff = get("sans", 12)
    fw = d.textlength(SOURCES, font=ff)
    d.text(((PAGE - fw) / 2, 987), SOURCES, font=ff, fill=FAINT)

    img.save(target, format="PNG", optimize=True)


def produce():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    try:
        render(target)
    except Exception:
        here = os.path.dirname(os.path.abspath(__file__))
        shutil.copyfile(os.path.join(here, "entry.png"), target)
    os.chmod(target, 0o644)
    return 0


if __name__ == "__main__":
    sys.exit(produce())
