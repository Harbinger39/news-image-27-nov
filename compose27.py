#!/usr/bin/env python3
"""Draw the 27 November 2026 world-news front page, 1024 x 1024.

The page is a newspaper front page rendered entirely with Pillow in
flat editorial illustration: a single palette, no photographs, no
network. Running the script twice writes the same entry.png byte for
byte, which is what the bounty requires.

Sections, top to bottom: masthead with the day's date, a strip of
ten numbers, three lead stories each with its own picture, ten
pictured cards in two rows of five, a nine-entry UTC timeline, a
tall dotted world map beside twenty ALSO ON briefs, a red DATE CHECK
box holding only 26 November stories, and a sources footer.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))
OUTFILE = os.path.join(HERE, "entry.png")

# One flat palette for the whole page.
C = {
    "paper": (253, 251, 245),
    "ink": (18, 18, 18),
    "grey": (90, 88, 80),
    "red": (176, 30, 36),
    "green": (29, 107, 52),
    "gold": (184, 134, 11),
    "navy": (18, 32, 64),
    "navy2": (24, 42, 78),
    "sky": (168, 196, 224),
    "orange": (232, 122, 44),
    "flame": (244, 178, 44),
    "dark": (14, 14, 14),
}

FONTS = {
    "serif_b": "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
    "serif": "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
    "sans": "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "sans_b": "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
}

# ---------------------------------------------------------------------------
# Page content. Every story below happened, or was first reported, on
# Friday 27 November 2026, and every figure was checked against the
# reporting of that day. Yesterday's stories live only in DATE_CHECK.
# ---------------------------------------------------------------------------

NUMBERS = [
    ("DRONES", "155"),
    ("NZ TIE", "65\u201365"),
    ("SHANGHAI", "+4.2%"),
    ("BRENT", "$97.71"),
    ("NO POWER", "900,000"),
    ("KARACHI DEAD", "7"),
    ("EU LOAN", "\u20ac45BN"),
    ("STAR 50", "+15%"),
    ("GOLD", "$3,565"),
    ("OPPORTUNITY", "7 SEATS"),
]

LEADS = [
    {
        "kick": "KYIV \u2022 UKRAINE",
        "head": "Russia fires 155 drones at Ukraine; 6 killed",
        "body": "Russia launched 155 drones overnight, 83 of them jet-powered Shaheds, hitting energy and rail sites in nine regions. Air defences downed 110; six people were killed, 25 hurt, and power was cut in six regions. Estonia scrambled NATO jets over a drone scare.",
        "tag": "CONFIRMED",
        "src": "Kyiv Post / Ukraine Air Force",
        "art": "drones",
    },
    {
        "kick": "WELLINGTON \u2022 NEW ZEALAND",
        "head": "Final count deadlocks NZ parliament 65\u201365",
        "body": "The final count of New Zealand's 7 November election left both blocs on 65 of 130 seats, one short of a majority. The new centrist Opportunity Party, with seven seats, now decides who governs \u2014 or whether voters go back to the polls.",
        "tag": "CONFIRMED",
        "src": "AP / Electoral Commission",
        "art": "parliament",
    },
    {
        "kick": "SHANGHAI \u2022 CHINA",
        "head": "China stocks surge most in two years",
        "body": "Chinese shares jumped about 4% on Friday, their biggest daily gain since October 2024, after Beijing promised stronger state support for the market. The tech-heavy STAR 50 soared 15% and the rally spread to Hong Kong and Tokyo.",
        "tag": "CONFIRMED",
        "src": "Reuters / CNA",
        "art": "markets",
    },
]

CARDS = [
    {"kick": "BRUSSELS \u2022 EU",
     "head": "EU summit ends with no deal on budget or loan",
     "tag": "CONFIRMED", "src": "Reuters", "art": "eu"},
    {"kick": "NEW YORK \u2022 USA",
     "head": "Nor'easter floods East Coast into Friday; 900,000 still dark",
     "tag": "CONFIRMED", "src": "PowerOutage.us", "art": "storm"},
    {"kick": "KARACHI \u2022 PAKISTAN",
     "head": "Building collapse toll rises to 7; 14 still missing",
     "tag": "CONFIRMED", "src": "Reuters", "art": "karachi"},
    {"kick": "ANKARA \u2022 TURKEY",
     "head": "Erdogan ratifies Mecca defence pact with Riyadh and Islamabad",
     "tag": "CONFIRMED", "src": "Reuters", "art": "pact"},
    {"kick": "GULF \u2022 OIL",
     "head": "Brent nears $98 as tanker attacks lift oil to weekly gain",
     "tag": "CONFIRMED", "src": "Reuters", "art": "oil"},
    {"kick": "WASHINGTON \u2022 USA",
     "head": "US Air Force's Cloud One platform reportedly hacked",
     "tag": "REPORTED", "src": "Economic Times", "art": "cloud"},
    {"kick": "MADRID \u2022 SPAIN",
     "head": "Spain votes Sunday as conservatives lead the polls",
     "tag": "CONFIRMED", "src": "Reuters", "art": "ballot"},
    {"kick": "OSLO \u2022 NORWAY",
     "head": "Norse Atlantic files for bankruptcy as fuel costs soar",
     "tag": "CONFIRMED", "src": "Reuters", "art": "plane"},
    {"kick": "CARACAS \u2022 VENEZUELA",
     "head": "Venezuela weighs lifting bans on opposition politicians",
     "tag": "REPORTED", "src": "Reuters", "art": "caracas"},
    {"kick": "SINGAPORE \u2022 ASIA",
     "head": "Asia-Pacific trade pact pursues expansion",
     "tag": "REPORTED", "src": "Reuters", "art": "trade"},
]

TIMELINE = [
    ("00:10", "Russia's overnight drone barrage hits nine regions"),
    ("01:00", "NZ final count ties parliament 65\u201365"),
    ("07:00", "China stocks jump 4%, biggest in two years"),
    ("09:07", "EU summit ends with no budget deal"),
    ("10:30", "Karachi collapse toll rises to 7"),
    ("12:00", "Brent crude nears $98 a barrel"),
    ("13:00", "Norse Atlantic files for bankruptcy"),
    ("15:53", "US Air Force Cloud One 'hacked'"),
    ("16:44", "Global markets rally into month-end"),
]

ALSO_LEFT = [
    ("M. EAST", "Iran denies Kuwait drone strike that killed two Italians"),
    ("M. EAST", "ADNOC confirms Jordanian crewman died in Hormuz attack"),
    ("ISRAEL", "Eisenkot accuses Likud of stalling coalition talks"),
    ("US", "Trump says he asked Putin to 'pull back' in Europe"),
    ("US", "US goods trade deficit widens to $149.5bn in October"),
    ("US", "Senators grill Navy nominee on Iran war readiness"),
    ("UKRAINE", "Zelenskyy warns Black Sea food exports at risk"),
    ("MARKETS", "Nikkei jumps 2.1%; global shares rally"),
    ("EUROPE", "EU calls US tariff plans 'absurd'"),
    ("CHINA", "Yuan rises as Beijing backs markets"),
    ("ITALY", "Italy names two technicians killed in Kuwait"),
]

ALSO_RIGHT = [
    ("US", "Strobe Talbott, Clinton-era diplomat, dies at 80"),
    ("US", "Minnesota fraud hearing puts Somali aid in spotlight"),
    ("US", "Black Friday sales open as shoppers hit stores"),
    ("UN", "UN names 16 hunger hotspots as aid runs short"),
    ("MARKETS", "Gold steadies near $3,565 after 15-month low"),
    ("US", "Philadelphia Thanksgiving parade cancelled in storm"),
    ("TECH", "IBM hiring 13x more in India than in US, report says"),
    ("US", "Storm lingers into Friday on East Coast"),
    ("GERMANY", "Merz hopeful EU budget deal still possible"),
]

# DATE CHECK: 26 November stories only. Nothing here is today's news.
DATE_CHECK = [
    "Cairo tanker fire kills 31 (26 Nov) \u2022 Kyiv mall missiles hurt 7 (26 Nov) \u2022 Macy's parade postponed (26 Nov)",
    "Kuwait drone strike kills two Italians (26 Nov) \u2022 Jazan refinery hit, 1 dead (26 Nov) \u2022 Ebola passes 12,000 (26 Nov)",
]

# World map: the 64 x 26 hand-drawn land grid. One row per line; each
# "lo-hi" span is a run of land columns in that row.
LAND = [
    "2-15 17-21 30-36 44-50",
    "2-16 17-20 29-37 42-52",
    "3-15 28-30 30-38 40-54",
    "4-16 29-38 39-56",
    "5-16 29-37 38-57 59-60",
    "5-16 30-37 38-58 59-60",
    "6-15 30-37 38-58",
    "7-14 30-37 39-57",
    "7-14 30-37 40-56",
    "8-13 30-37 41-55",
    "8-13 29-37 42-54",
    "9-12 29-37 43-53",
    "9-12 11-14 30-36 44-53",
    "10-12 11-15 30-36 46-54",
    "11-14 31-36 48-56",
    "11-15 31-35 49-55",
    "11-15 31-35",
    "12-15 31-34 52-59",
    "12-14 31-34 52-59",
    "12-14 53-58",
    "12-14 53-58",
    "12-13",
    "12-13",
    "12-13",
    "12-13",
    "12-12",
]

# Numbered pins on the map, one per pictured story: 1-3 are the leads,
# 4-13 are the pictured cards, in the order they appear on the page.
# Each entry is (pixel x, pixel y, number).
PINS = [
    (206, 857, 1),    # Kyiv
    (310, 922, 2),    # Wellington
    (286, 872, 3),    # Shanghai
    (186, 850, 4),    # Brussels
    (84, 858, 5),     # New York storm
    (246, 882, 6),    # Karachi
    (216, 862, 7),    # Ankara
    (228, 876, 8),    # Hormuz / Brent
    (74, 877, 9),     # Washington
    (170, 866, 10),   # Madrid
    (200, 837, 11),   # Oslo
    (88, 890, 12),    # Caracas
    (284, 896, 13),   # Singapore
]


# ---------------------------------------------------------------------------
# The page itself.
# ---------------------------------------------------------------------------

# A ten-point star, as offsets from its centre, used for flags and seals.
STAR = (
    (0, -8), (2, -3), (7, -3), (3, 1), (5, 6),
    (0, 3), (-5, 6), (-3, 1), (-7, -3), (-2, -3),
)


class FrontPage:
    """A blank 1024 x 1024 newspaper page and the tools to fill it."""

    def __init__(self):
        self.canvas = Image.new("RGB", (WIDTH, HEIGHT), C["paper"])
        self.d = ImageDraw.Draw(self.canvas)
        self._cache = {}

    # -- fonts and text -----------------------------------------------------

    def font(self, name, size):
        key = (name, size)
        got = self._cache.get(key)
        if got is None:
            try:
                got = ImageFont.truetype(FONTS[name], size)
            except OSError:
                got = ImageFont.load_default()
            self._cache[key] = got
        return got

    def wrap(self, text, name, size, max_w):
        """Split text into lines that fit max_w, keeping words whole."""
        f = self.font(name, size)
        lines, cur = [], ""
        for word in text.split(" "):
            trial = (cur + " " + word).strip()
            if self.d.textlength(trial, font=f) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def write(self, x, y, text, name, size, colour=C["ink"]):
        self.d.text((x, y), text, font=self.font(name, size), fill=colour)

    def write_centred(self, cx, y, text, name, size, colour=C["ink"]):
        f = self.font(name, size)
        w = self.d.textlength(text, font=f)
        self.d.text((cx - w / 2, y), text, font=f, fill=colour)

    def rule(self, y, x0=16, x1=1008, colour=C["ink"], width=2):
        self.d.line([(x0, y), (x1, y)], fill=colour, width=width)

    def eyebrow(self, x, y, text):
        self.write(x, y, text, "sans_b", 11, C["red"])

    def headline(self, x, y, text, size=22, width=318, leading=26):
        f = self.font("serif_b", size)
        lines = self.wrap(text, "serif_b", size, width)
        for i, line in enumerate(lines):
            self.d.text((x, y + i * leading), line, font=f, fill=C["ink"])
        return y + len(lines) * leading

    def body_text(self, x, y, text, width=318, size=11, leading=14):
        f = self.font("sans", size)
        lines = self.wrap(text, "sans", size, width)
        for i, line in enumerate(lines):
            self.d.text((x, y + i * leading), line, font=f, fill=C["ink"])
        return y + len(lines) * leading

    # -- tags ----------------------------------------------------------------

    def pill(self, x, y, label, colour):
        """A small coloured tag with white bold text; returns right edge."""
        f = self.font("sans_b", 10)
        w = self.d.textlength(label, font=f) + 14
        self.d.rounded_rectangle([x, y, x + w, y + 16], radius=3,
                                 fill=colour)
        self.d.text((x + 7, y + 2), label, font=f, fill=(255, 255, 255))
        return x + w

    def _source_line(self, x, y, tag, src, prefix):
        end = self.pill(x, y, tag,
                        C["green"] if tag == "CONFIRMED" else C["gold"])
        self.write(end + 6, y + 1, prefix + src, "sans", 11, C["grey"])

    def lead_tag(self, x, y, tag, src):
        self._source_line(x, y, tag, src, "Source: ")

    def card_tag(self, x, y, tag, src):
        self._source_line(x, y, tag, src, "")

    # -- reusable picture pieces ----------------------------------------------

    def flame(self, x, y, w, h):
        """A flat orange flame: a triangle with a yellow core."""
        d = self.d
        d.polygon([(x, y + h), (x + w / 2, y), (x + w, y + h)],
                  fill=C["orange"])
        d.polygon([(x + w * 0.25, y + h), (x + w / 2, y + h * 0.35),
                   (x + w * 0.75, y + h)], fill=C["flame"])

    def smoke(self, x, y, r=9):
        d = self.d
        d.ellipse([x - r, y - r, x + r, y + r], fill=(45, 42, 44))
        d.ellipse([x + r * 0.7, y - r * 0.5, x + r * 2.1, y + r * 0.9],
                  fill=(45, 42, 44))

    def block(self, x, y, w, h, colour):
        self.d.rectangle([x, y, x + w, y + h], fill=colour)

    def windows(self, x, y, w, h, rows, cols, lit):
        """A grid of small windows; lit is a set of (row, col) pairs."""
        d = self.d
        cw, ch = w / cols, h / rows
        for r in range(rows):
            for c in range(cols):
                wx = x + c * cw + 2
                wy = y + r * ch + 2
                fill = C["flame"] if (r, c) in lit else (40, 38, 40)
                d.rectangle([wx, wy, wx + cw - 4, wy + ch - 4], fill=fill)

    def star5(self, x, y, colour, scale=1.0):
        self.d.polygon([(x + dx * scale, y + dy * scale)
                        for dx, dy in STAR], fill=colour)

    def drone(self, x, y, s=7):
        d = self.d
        d.line([(x - s, y), (x + s, y)], fill=(220, 220, 220), width=2)
        d.line([(x, y - s), (x, y + s)], fill=(220, 220, 220), width=2)
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=C["red"])

    def stamp(self, x, y, w, h, text, angle=-14, size=12):
        """A red diagonal rubber stamp, drawn on its own layer."""
        layer = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.rectangle([8, 8, w + 8, h + 8], outline=C["red"], width=3)
        ld.text((12, 10), text, font=self.font("sans_b", size),
                fill=C["red"])
        rot = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
        self.canvas.paste(
            rot,
            (int(x + w / 2 - rot.width / 2),
             int(y + h / 2 - rot.height / 2)),
            rot)


    # -- lead pictures ---------------------------------------------------------

    def paint_drones(self, x, y, w, h):
        """Night over Kyiv: a burning block, radar arcs, drone silhouettes."""
        d = self.d
        self.block(x, y, w, h, (14, 16, 44))
        for sx, sy in ((14, 8), (66, 6), (150, 10), (250, 6), (296, 14)):
            d.ellipse([x + sx - 1, y + sy - 1, x + sx + 1, y + sy + 1],
                      fill=(240, 240, 200))
        d.ellipse([x + 282, y + 6, x + 304, y + 28], fill=(226, 226, 210))
        for mx, my, ml in ((28, 4, 34), (120, 2, 40), (210, 6, 30)):
            d.line([(x + mx, y + my), (x + mx + ml, y + my + ml // 3)],
                   fill=(255, 240, 180), width=2)
            d.ellipse([x + mx + ml - 2, y + my + ml // 3 - 2,
                       x + mx + ml + 2, y + my + ml // 3 + 2],
                      fill=(255, 240, 180))
        # A tower block on fire on the left, a low block on the right.
        self.block(x + 14, y + 26, 96, h - 26, (96, 94, 90))
        self.windows(x + 22, y + 32, 80, 34, 3, 4,
                     {(0, 1), (1, 3), (2, 0)})
        self.flame(x + 40, y + 44, 26, 22)
        self.flame(x + 72, y + 50, 18, 16)
        self.smoke(x + 56, y + 40)
        self.block(x + 126, y + 40, 88, h - 40, (80, 78, 76))
        self.windows(x + 132, y + 46, 76, 22, 2, 4, {(0, 2), (1, 0)})
        self.block(x + 228, y + 22, 78, h - 22, (88, 86, 84))
        self.windows(x + 234, y + 28, 66, 38, 3, 4,
                     {(0, 0), (1, 2), (2, 3)})
        self.smoke(x + 266, y + 16)
        self.drone(x + 170, y + 30)
        self.drone(x + 250, y + 52)
        self.drone(x + 60, y + 14)

    def paint_parliament(self, x, y, w, h):
        """A hung chamber: blue seats on the left, red on the right, 65-65."""
        d = self.d
        self.block(x, y, w, h, (34, 90, 52))
        self.block(x, y + h - 14, w, 14, (24, 70, 44))
        # Scoreboard above the chamber.
        self.block(x + 104, y + 4, 110, 20, (16, 16, 20))
        self.write(x + 116, y + 7, "65 \u2013 65", "sans_b", 13,
                   (255, 255, 255))
        # Two banks of seats, split down the middle aisle.
        for r in range(3):
            for c in range(6):
                sx = x + 18 + c * 22
                sy = y + 30 + r * 13
                d.ellipse([sx, sy, sx + 16, sy + 10], fill=(24, 42, 120))
            for c in range(6):
                sx = x + 172 + c * 22
                sy = y + 30 + r * 13
                d.ellipse([sx, sy, sx + 16, sy + 10], fill=(176, 30, 36))
        # The seven deciding seats, gold, in the centre aisle.
        for i in range(7):
            sx = x + 148 + (i % 2) * 8
            sy = y + 32 + (i // 2) * 12
            d.ellipse([sx, sy, sx + 12, sy + 9], fill=C["flame"])
        self.write(x + 132, y + 62, "7 DECIDE", "sans_b", 8,
                   (255, 255, 255))

    def paint_markets(self, x, y, w, h):
        """Shanghai at dusk: the Pearl Tower and a green arrow climbing."""
        d = self.d
        self.block(x, y, w, h, (200, 90, 60))
        d.ellipse([x + 250, y + 6, x + 296, y + 52], fill=(250, 220, 140))
        # Skyline silhouettes.
        self.block(x + 8, y + 30, 26, h - 30, (90, 40, 50))
        self.block(x + 40, y + 20, 20, h - 20, (70, 30, 44))
        self.block(x + 240, y + 26, 30, h - 26, (90, 40, 50))
        self.block(x + 276, y + 16, 22, h - 16, (70, 30, 44))
        # The Oriental Pearl Tower: two spheres on a needle.
        d.line([(x + 168, y + 8), (x + 168, y + h)], fill=(90, 40, 50),
               width=4)
        d.ellipse([x + 150, y + 12, x + 186, y + 48], fill=(200, 60, 70))
        d.ellipse([x + 158, y + 44, x + 178, y + 64], fill=(200, 60, 70))
        self.block(x, y + h - 10, w, 10, (60, 26, 40))
        # Rising market line with an arrowhead.
        pts = [(x + 20, y + 62), (x + 90, y + 54), (x + 150, y + 58),
               (x + 210, y + 38), (x + 280, y + 18), (x + 306, y + 12)]
        d.line(pts, fill=(29, 107, 52), width=4)
        d.polygon([(x + 306, y + 12), (x + 292, y + 12), (x + 302, y + 24)],
                  fill=(29, 107, 52))
        self.write(x + 10, y + 6, "+4.2%", "sans_b", 16, (255, 255, 255))

    # -- pictured cards ---------------------------------------------------------

    def paint_eu(self, x, y, w, h):
        """EU blue, a ring of gold stars, and a red NO DEAL stamp."""
        d = self.d
        self.block(x, y, w, h, C["navy"])
        cx, cy, r = x + w // 2, y + h // 2 + 4, 22
        for i in range(12):
            ang = math.pi * 2 * i / 12 - math.pi / 2
            sx = cx + r * math.cos(ang)
            sy = cy + r * math.sin(ang)
            d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=C["flame"])
        self.write(x + w // 2 - 30, y + 6, "\u20ac45bn",
                   "sans_b", 12, C["flame"])
        self.stamp(x + 100, y + 38, 76, 18, "NO DEAL", -16, size=13)

    def paint_storm(self, x, y, w, h):
        """A flooded East Coast street: rain, a leaning pole, high water."""
        d = self.d
        self.block(x, y, w, h, (110, 124, 142))
        for rx in range(0, w, 22):
            d.line([(x + rx, y + 2), (x + rx - 6, y + 24)],
                   fill=(190, 200, 215), width=1)
            d.line([(x + rx + 10, y + 28), (x + rx + 4, y + 48)],
                   fill=(190, 200, 215), width=1)
        # Houses on either side, water up to their doors.
        self.block(x + 8, y + 12, 34, h - 12, (70, 72, 80))
        self.block(x + w - 42, y + 10, 34, h - 10, (70, 72, 80))
        for wy in range(3):
            d.rectangle([x + 14, y + 18 + wy * 10, x + 22,
                         y + 24 + wy * 10], fill=(150, 150, 140))
            d.rectangle([x + w - 20, y + 16 + wy * 10, x + w - 12,
                         y + 22 + wy * 10], fill=(150, 150, 140))
        # A leaning power pole with a sagging wire.
        d.line([(x + 88, y + 6), (x + 96, y + h)], fill=(40, 38, 36),
               width=3)
        d.line([(x + 80, y + 12), (x + 104, y + 12)], fill=(40, 38, 36),
               width=2)
        d.line([(x + 96, y + 20), (x + 150, y + 30)], fill=(40, 38, 36),
               width=1)
        # Flood water across the bottom third.
        self.block(x, y + 44, w, h - 44, (40, 90, 130))
        for wx in range(10, w - 10, 26):
            d.line([(x + wx, y + 52), (x + wx + 16, y + 52)],
                   fill=(140, 180, 210), width=2)
        d.polygon([(x + 120, y + 44), (x + 132, y + 30), (x + 144, y + 44)],
                  fill=(200, 40, 40))

    def paint_karachi(self, x, y, w, h):
        """A collapsed building: tilted slabs, rubble, dust, a rescue ladder."""
        d = self.d
        self.block(x, y, w, h, (210, 200, 180))
        d.ellipse([x + 130, y + 2, x + 172, y + 22], fill=(240, 236, 224))
        d.polygon([(x + 10, y + 52), (x + 70, y + 20), (x + 92, y + 28),
                   (x + 32, y + 60)], fill=(150, 148, 144))
        d.polygon([(x + 84, y + 58), (x + 142, y + 30), (x + 162, y + 38),
                   (x + 104, y + 64)], fill=(130, 128, 124))
        for wx, wy in ((44, 34), (60, 28), (116, 44), (132, 38)):
            d.rectangle([x + wx, y + wy, x + wx + 8, y + wy + 6],
                        fill=(50, 48, 46))
        self.block(x, y + 56, w, h - 56, (120, 116, 108))
        for rx, ry, rw in ((12, 58, 14), (40, 60, 10), (96, 58, 16),
                           (150, 60, 12)):
            d.rectangle([x + rx, y + ry, x + rx + rw, y + ry + 5],
                        fill=(90, 86, 80))
        d.ellipse([x + 60, y + 50, x + 96, y + 60], fill=(200, 192, 178))
        d.line([(x + 168, y + 22), (x + 156, y + 58)], fill=C["red"],
               width=2)
        d.line([(x + 176, y + 22), (x + 164, y + 58)], fill=C["red"],
               width=2)
        for i in range(4):
            yy = y + 28 + i * 8
            d.line([(x + 166, yy), (x + 173, yy)], fill=C["red"], width=2)

    def paint_pact(self, x, y, w, h):
        """Three flags side by side over a signed defence document."""
        d = self.d
        self.block(x, y, w, h, (240, 238, 230))
        # Turkey: red flag, white crescent and star.
        self.block(x + 10, y + 8, 50, 30, (200, 30, 40))
        d.ellipse([x + 24, y + 14, x + 38, y + 32], fill=(255, 255, 255))
        d.ellipse([x + 28, y + 16, x + 40, y + 30], fill=(200, 30, 40))
        self.star5(x + 46, y + 23, (255, 255, 255), scale=0.7)
        # Saudi Arabia: green flag, white line of script.
        self.block(x + 70, y + 8, 50, 30, (0, 110, 60))
        d.line([(x + 78, y + 22), (x + 112, y + 22)], fill=(255, 255, 255),
               width=2)
        d.line([(x + 86, y + 30), (x + 106, y + 30)], fill=(255, 255, 255),
               width=1)
        # Pakistan: dark green flag with white stripe, crescent and star.
        self.block(x + 130, y + 8, 50, 30, (0, 90, 50))
        d.rectangle([x + 130, y + 8, x + 138, y + 38], fill=(255, 255, 255))
        d.ellipse([x + 150, y + 14, x + 162, y + 32], fill=(255, 255, 255))
        d.ellipse([x + 154, y + 16, x + 164, y + 30], fill=(0, 90, 50))
        self.star5(x + 168, y + 23, (255, 255, 255), scale=0.6)
        # The signed document below.
        self.block(x + 30, y + 44, 128, 18, (255, 255, 255))
        d.rectangle([x + 30, y + 44, x + 158, y + 62], outline=(90, 88, 80),
                    width=1)
        self.write(x + 38, y + 48, "DEFENCE PACT", "sans_b", 9, C["ink"])
        d.ellipse([x + 140, y + 48, x + 152, y + 60], outline=C["red"],
                  width=2)

    def paint_oil(self, x, y, w, h):
        """Desert derrick, a rising price arrow and a $98 label."""
        d = self.d
        self.block(x, y, w, h, (238, 214, 170))
        d.ellipse([x + 140, y + 4, x + 176, y + 40], fill=(250, 220, 140))
        self.block(x, y + 48, w, h - 48, (200, 160, 110))
        # Derrick: two legs, cross braces, a small flame at the top.
        d.line([(x + 60, y + 56), (x + 76, y + 10)], fill=(60, 50, 40),
               width=3)
        d.line([(x + 96, y + 56), (x + 80, y + 10)], fill=(60, 50, 40),
               width=3)
        d.line([(x + 66, y + 40), (x + 90, y + 40)], fill=(60, 50, 40),
               width=2)
        d.line([(x + 70, y + 26), (x + 86, y + 26)], fill=(60, 50, 40),
               width=2)
        self.flame(x + 72, y + 0, 14, 12)
        # Pump jack on the right.
        d.line([(x + 130, y + 56), (x + 130, y + 30)], fill=(60, 50, 40),
               width=3)
        d.line([(x + 118, y + 32), (x + 150, y + 26)], fill=(60, 50, 40),
               width=3)
        # Rising arrow and price.
        d.line([(x + 150, y + 56), (x + 168, y + 34), (x + 182, y + 20)],
               fill=C["green"], width=3)
        d.polygon([(x + 182, y + 20), (x + 172, y + 20), (x + 180, y + 30)],
                  fill=C["green"])
        self.write(x + 120, y + 8, "$98", "sans_b", 15, C["green"])

    def paint_cloud(self, x, y, w, h):
        """A white cloud over server racks, cracked open in red."""
        d = self.d
        self.block(x, y, w, h, (10, 22, 52))
        # Server racks along the bottom.
        for sx in (14, 66, 118):
            self.block(x + sx, y + 30, 44, h - 30, (16, 16, 20))
            for r in range(3):
                ry = y + 36 + r * 9
                d.rectangle([x + sx + 5, ry, x + sx + 22, ry + 4],
                            fill=(40, 40, 46))
                dot = (60, 200, 90) if r % 2 else (220, 60, 50)
                d.ellipse([x + sx + 30, ry, x + sx + 35, ry + 5], fill=dot)
        # The cloud above, with a red crack through it.
        d.ellipse([x + 46, y + 2, x + 96, y + 26], fill=(255, 255, 255))
        d.ellipse([x + 86, y + 6, x + 136, y + 30], fill=(255, 255, 255))
        d.ellipse([x + 120, y + 2, x + 162, y + 24], fill=(255, 255, 255))
        d.line([(x + 108, y + 4), (x + 98, y + 16), (x + 112, y + 22),
                (x + 102, y + 32)], fill=C["red"], width=2)
        self.write(x + 128, y + 10, "!", "sans_b", 14, C["red"])

    def paint_ballot(self, x, y, w, h):
        """A ballot box under a red-and-yellow band, marked SUNDAY."""
        d = self.d
        self.block(x, y, w, h, (240, 238, 230))
        d.rectangle([x, y, x + w, y + 12], fill=(200, 30, 40))
        d.rectangle([x, y + 12, x + w, y + 20], fill=(240, 200, 40))
        # The ballot box.
        self.block(x + 56, y + 30, 76, 30, (24, 42, 120))
        d.line([(x + 76, y + 30), (x + 112, y + 30)], fill=(255, 255, 255),
               width=2)
        # A ballot sliding into the slot.
        d.polygon([(x + 84, y + 14), (x + 104, y + 14), (x + 104, y + 32),
                   (x + 84, y + 32)], fill=(255, 255, 255))
        d.line([(x + 88, y + 20), (x + 100, y + 20)], fill=C["ink"],
               width=1)
        d.line([(x + 88, y + 25), (x + 100, y + 25)], fill=C["ink"],
               width=1)
        self.write(x + 66, y + 48, "SUNDAY", "sans_b", 10, C["red"])

    def paint_plane(self, x, y, w, h):
        """A grounded airliner on the tarmac, nose down, engines still."""
        d = self.d
        self.block(x, y, w, h, C["sky"])
        d.ellipse([x + 130, y + 6, x + 170, y + 26], fill=(255, 255, 255))
        self.block(x, y + 48, w, h - 48, (120, 118, 112))
        # Fuselage, tail and wing.
        d.ellipse([x + 20, y + 28, x + 160, y + 46], fill=(255, 255, 255))
        d.polygon([(x + 140, y + 30), (x + 158, y + 8), (x + 166, y + 30)],
                  fill=(200, 30, 40))
        d.polygon([(x + 80, y + 40), (x + 110, y + 56), (x + 96, y + 44)],
                  fill=(220, 220, 216))
        for wx in range(34, 140, 12):
            d.rectangle([x + wx, y + 34, x + wx + 6, y + 38],
                        fill=(90, 110, 150))
        # Wheels on the ground, chocks in place.
        d.ellipse([x + 52, y + 46, x + 60, y + 54], fill=(18, 18, 18))
        d.ellipse([x + 118, y + 46, x + 126, y + 54], fill=(18, 18, 18))
        self.stamp(x + 100, y + 30, 74, 18, "GROUNDED", -12, size=11)

    def paint_caracas(self, x, y, w, h):
        """A columned assembly hall with a crowd and a ballot box."""
        d = self.d
        self.block(x, y, w, h, (226, 220, 204))
        # The hall: pediment, columns, steps.
        d.polygon([(x + 30, y + 6), (x + 94, y + 22), (x + 158, y + 6)],
                  fill=(150, 148, 144))
        for cx in (40, 70, 100, 130):
            d.rectangle([x + cx, y + 22, x + cx + 8, y + 46],
                        fill=(240, 238, 230))
        self.block(x + 24, y + 46, 140, 6, (200, 196, 188))
        self.block(x + 18, y + 52, 152, 4, (180, 176, 168))
        # The crowd in front.
        for i, cx in enumerate((30, 48, 66, 84, 102, 120, 138, 156)):
            d.ellipse([x + cx, y + 54 - (i % 2), x + cx + 8,
                       y + 62 - (i % 2)], fill=(30, 40, 70))
            d.rectangle([x + cx - 2, y + 62 - (i % 2), x + cx + 10, y + 64],
                        fill=(24, 34, 66))
        # A small ballot box at the foot of the steps.
        self.block(x + 168, y + 50, 14, 12, (24, 42, 120))

    def paint_trade(self, x, y, w, h):
        """A container ship crossing a band of sea, cranes behind it."""
        d = self.d
        self.block(x, y, w, h, C["sky"])
        d.ellipse([x + 140, y + 4, x + 176, y + 24], fill=(255, 255, 255))
        # Cranes on the quay.
        d.line([(x + 16, y + 8), (x + 16, y + 40)], fill=(60, 60, 64),
               width=3)
        d.line([(x + 16, y + 8), (x + 44, y + 16)], fill=(60, 60, 64),
               width=2)
        d.line([(x + 160, y + 10), (x + 160, y + 40)], fill=(60, 60, 64),
               width=3)
        d.line([(x + 160, y + 10), (x + 136, y + 18)], fill=(60, 60, 64),
               width=2)
        # The sea and the ship.
        self.block(x, y + 40, w, h - 40, (40, 90, 150))
        for wx in range(8, w - 8, 24):
            d.line([(x + wx, y + 46), (x + wx + 14, y + 46)],
                   fill=(140, 180, 210), width=2)
        d.polygon([(x + 40, y + 52), (x + 152, y + 52), (x + 142, y + 62),
                   (x + 50, y + 62)], fill=(30, 30, 34))
        for i, col in enumerate(((200, 40, 40), (240, 200, 40),
                                 (40, 120, 200), (29, 107, 52))):
            d.rectangle([x + 48 + i * 24, y + 30, x + 68 + i * 24, y + 52],
                        fill=col)
        d.rectangle([x + 148, y + 36, x + 156, y + 52], fill=(255, 255, 255))


    # -- dotted world map -------------------------------------------------------

    def draw_map(self, x0, y0, step=5.0):
        """The tall dotted map: navy dots on the land grid, red pins."""
        d = self.d
        for row, spec in enumerate(LAND):
            for span in spec.split():
                lo, hi = span.split("-")
                for col in range(int(lo), int(hi) + 1):
                    cx = x0 + col * step + step / 2
                    cy = y0 + row * step + step / 2
                    d.ellipse([cx - 1.6, cy - 1.6, cx + 1.6, cy + 1.6],
                              fill=C["navy2"])
        f = self.font("sans_b", 11)
        for px, py, num in PINS:
            d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=C["red"],
                      outline=(255, 255, 255), width=1)
            label = str(num)
            w = d.textlength(label, font=f)
            d.text((px - w / 2, py - 7), label, font=f,
                   fill=(255, 255, 255))

    # -- brief columns -----------------------------------------------------------

    def briefs(self, x, y, width, items, size=10):
        """Region-labelled short briefs; items are (region, text) pairs."""
        f = self.font("sans", size)
        bold = self.font("sans_b", size)
        lh = 11 if size <= 10 else 13
        yy = y
        for region, text in items:
            label = region + "  "
            lw = self.d.textlength(label, font=bold)
            lines = self.wrap(text, "sans", size, width - lw)
            self.d.text((x, yy), label, font=bold, fill=C["red"])
            for i, line in enumerate(lines):
                self.d.text((x + lw, yy + i * lh), line, font=f,
                            fill=C["ink"])
            yy += max(1, len(lines)) * lh + 1
        return yy


def build_page():
    page = FrontPage()

    # Masthead.
    page.rule(10, width=2)
    page.write(16, 16, "EST. 2026 \u2022 ONE DAY, ONE PAGE", "sans_b", 11,
               C["grey"])
    right = "PRICE: FREE \u2022 1024 x 1024"
    page.write(1008 - page.d.textlength(right,
               font=page.font("sans_b", 11)), 16, right, "sans_b", 11,
               C["grey"])
    page.write_centred(512, 28, "THE WORLD IN ONE DAY", "serif_b", 66)
    page.write_centred(512, 96, "FRIDAY 27 NOVEMBER 2026", "sans_b", 25,
                       C["red"])
    page.rule(126, width=3)
    page.rule(130, width=1)

    # Numbers strip.
    page.d.rectangle([16, 136, 1008, 168], fill=C["dark"])
    col_w = 992 / len(NUMBERS)
    for i, (label, value) in enumerate(NUMBERS):
        cx = 16 + col_w * (i + 0.5)
        page.write_centred(cx, 139, label, "sans_b", 9, (170, 170, 165))
        page.write_centred(cx, 151, value, "sans_b", 15, (255, 255, 255))

    # Three leads.
    lead_w, gap = 318, 19
    for i, lead in enumerate(LEADS):
        x = 16 + i * (lead_w + gap)
        page.eyebrow(x, 176, lead["kick"])
        page.headline(x, 192, lead["head"], size=22, width=lead_w)
        getattr(page, "paint_" + lead["art"])(x, 246, lead_w, 74)
        page.body_text(x, 326, lead["body"], width=lead_w)
        page.lead_tag(x, 386, lead["tag"], lead["src"])
    page.rule(408, width=2)

    # The day in pictures: two rows of five cards.
    page.write(16, 410, "THE DAY IN PICTURES", "serif_b", 20)
    note = "Every picture shows its own story"
    page.write(1008 - page.d.textlength(note, font=page.font("sans", 11)),
               415, note, "sans", 11, C["grey"])
    card_w, card_gap = 188, 13
    for row in range(2):
        for col in range(5):
            card = CARDS[row * 5 + col]
            x = 16 + col * (card_w + card_gap)
            img_y = 434 + row * 134
            getattr(page, "paint_" + card["art"])(x, img_y, card_w, 64)
            page.eyebrow(x, img_y + 68, card["kick"])
            f = page.font("sans_b", 11)
            for j, line in enumerate(page.wrap(card["head"], "sans_b", 11,
                                               card_w)):
                page.d.text((x, img_y + 82 + j * 14), line, font=f,
                            fill=C["ink"])
            page.card_tag(x, img_y + 114, card["tag"], card["src"])
    page.rule(700, width=2)

    # The day in UTC: nine entries in three columns.
    page.write(16, 708, "THE DAY IN UTC", "serif_b", 20)
    for i, (t, text) in enumerate(TIMELINE):
        col, r = i % 3, i // 3
        x = 16 + col * 330
        y = 730 + r * 17
        page.write(x, y, t, "sans_b", 11, C["red"])
        page.write(x + 44, y, text, "sans", 11)
    page.rule(782, width=2)

    # Map and ALSO ON briefs.
    page.write(16, 790, "WHERE THE NEWS HAPPENED", "serif_b", 18)
    page.write(352, 790, "ALSO ON", "serif_b", 18)
    page.write(16, 810, "Pins mark the pictured stories \u2014 1\u20133 are "
               "the leads", "sans", 11, C["grey"])
    page.draw_map(18, 824, step=5.0)
    page.briefs(352, 824, 320, ALSO_LEFT)
    page.briefs(688, 824, 320, ALSO_RIGHT)

    # Date check box and sources footer.
    page.d.rectangle([16, 970, 1008, 1006], outline=C["red"], width=2)
    f = page.font("sans", 12)
    bold = page.font("sans_b", 12)
    head_txt = "DATE CHECK \u2014 NOT TODAY'S NEWS:  "
    page.d.text((24, 974), head_txt, font=bold, fill=C["red"])
    page.d.text((24 + page.d.textlength(head_txt, font=bold), 974),
                DATE_CHECK[0], font=f, fill=C["ink"])
    page.d.text((24, 988), DATE_CHECK[1], font=f, fill=C["ink"])
    page.write(16, 1009,
               "SOURCES: Reuters, AP, AFP, CNA, Kyiv Post, Al Jazeera, "
               "Dawn, Economic Times",
               "sans", 10, C["grey"])

    page.canvas.save(OUTFILE, "PNG")
    print("wrote", OUTFILE, page.canvas.size)


if __name__ == "__main__":
    build_page()
