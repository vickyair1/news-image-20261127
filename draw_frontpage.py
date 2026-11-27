#!/usr/bin/env python3
"""Draw the front page for news-image-20261127: "The World in One Image".

Re-authored fresh, post-opening, from the prose spec in SUBMISSION.md.
Python 3 + Pillow only. No network, no external data files, no random
numbers, no timestamps: the output PNG is byte-for-byte deterministic.
All story text is hard-coded below as data.

Usage: python3 draw_frontpage.py   -> writes entry.png next to this script
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
PAPER = "#FBF7EC"
INK = "#111111"
RED = "#A6192E"
NAVY = "#14243E"
BLUE = "#1D4E89"
GREY = "#6B6B6B"
RULE = "#D8D2C0"
BOLT = "#F5C518"
STEEL = "#8FA3C0"

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)   # noqa: E731
SANS = lambda s: font("DejaVuSans.ttf", s)            # noqa: E731
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)     # noqa: E731

WARNINGS = []


def wrap(text, fnt, width):
    """Word-wrap on word boundaries by pixel width; never hyphenate."""
    lines = []
    for para in text.split("\n"):
        words = para.split(" ")
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if fnt.getlength(trial) <= width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


def fit(text, fnt, width, max_lines, label):
    """Wrap text to a line budget. If it overflows, cut the last sentence
    (never shrink the font) and warn loudly so the copy can be fixed."""
    lines = wrap(text, fnt, width)
    if len(lines) <= max_lines:
        return lines
    WARNINGS.append(
        "%s: %d lines, budget %d -- %r" % (label, len(lines), max_lines, text)
    )
    # Cut the last sentence and re-wrap.
    cut = text.rsplit(". ", 1)[0] + "."
    lines = wrap(cut, fnt, width)
    if len(lines) <= max_lines:
        return lines
    # Still too long: drop whole words off the end.
    while len(lines) > max_lines:
        words = cut.split(" ")
        cut = " ".join(words[:-1]).rstrip(".") + "."
        lines = wrap(cut, fnt, width)
    return lines


def chip(d, x_right, y, label):
    """Taxonomy chip, right-aligned at x_right, top y. Returns its left x."""
    fnt = SANS_B(9)
    tw = fnt.getlength(label)
    w = int(tw) + 12
    h = 14
    x0 = x_right - w
    d.rounded_rectangle([x0, y, x_right, y + h], radius=4, fill=BLUE)
    d.text((x0 + 6, y + 2), label, font=fnt, fill=PAPER)
    return x0


def footer(d, x, y, width, source, tax):
    d.text((x, y), source, font=SANS(9), fill=GREY)
    chip(d, x + width, y - 2, tax)


# ---------------------------------------------------------------- data
LEAD = {
    "kicker": "UKRAINE \u00b7 EUROPE",
    "headline": "ZELENSKYY WARNS OF NEW MASSIVE STRIKE ON POWER GRID",
    "body": (
        "President Volodymyr Zelenskyy says Russian forces are \u201ccompleting "
        "preparations for a new massive strike\u201d on energy infrastructure and "
        "essential services. EU leaders in Brussels are split over a \u20ac45bn "
        "loan (about $49bn) to fund Kyiv through 2027. US envoy Jared Kushner "
        "says Putin has \u201cshown restraint\u201d on nuclear weapons."
    ),
    "source": "AP \u00b7 president.gov.ua",
    "tax": "OFFICIAL",
}

# Panels 2-7: 3 columns x 2 rows, 320 wide, 132 tall.
TOP = [
    {
        "kicker": "TRADE \u00b7 ASIA",
        "headline": "VIETNAM RACES FOR A DEAL AS US PROPOSES 35% TARIFFS",
        "body": (
            "Washington proposes duties of up to 35% on Vietnamese goods \u2014 "
            "the highest of 14 economies in a Section 301 probe. Hanoi races "
            "to seal a deal that could cut the rate to 20%."
        ),
        "source": "Reuters \u00b7 USTR",
        "tax": "OFFICIAL",
    },
    {
        "kicker": "SHOPPING \u00b7 AMERICAS",
        "headline": "BLACK FRIDAY: $357BN CYBER WEEK, AI DOES THE HUNTING",
        "body": (
            "Salesforce forecasts a record $357bn in global online sales for "
            "Cyber Week, up 6%, with $75.8bn \u2014 one in five dollars \u2014 "
            "influenced by AI. US discounts run 8% deeper than last year."
        ),
        "source": "Salesforce \u00b7 Adobe",
        "tax": "REPORTED",
    },
    {
        "kicker": "THAILAND \u00b7 ASIA",
        "headline": "REFINERY BLAST INJURES NINE; BANGKOK PLANT SHUT",
        "body": (
            "An explosion and fire at Bangchak\u2019s Phra Khanong refinery "
            "injures at least nine, three critically. All units shut at the "
            "120,000-barrels-a-day plant; the cause is under investigation."
        ),
        "source": "AP \u00b7 Reuters",
        "tax": "REPORTED",
    },
    {
        "kicker": "FOOTBALL \u00b7 EUROPE",
        "headline": "EUROPA LEAGUE GAME HALTED AS FANS CLASH WITH POLICE",
        "body": (
            "Be\u015fikta\u015f\u2019s tie with Hapoel Beer-Sheva in Batumi \u2014 "
            "moved from Istanbul over security fears \u2014 is halted in the "
            "25th minute at 0\u20130 as fans clash with police. It resumes "
            "after half an hour; Be\u015fikta\u015f win 2\u20131."
        ),
        "source": "ORF \u00b7 Sky \u00b7 Flashscore",
        "tax": "REPORTED",
    },
    {
        "kicker": "NFL \u00b7 AMERICAS",
        "headline": "STEELERS RELEASE RODGERS AFTER BENCHING",
        "body": (
            "Pittsburgh release Aaron Rodgers a day after benching him for "
            "Mason Rudolph ahead of Friday\u2019s game against Denver. He threw "
            "for 2,241 yards, 16 touchdowns and 6 interceptions in 10 starts."
        ),
        "source": "Steelers \u00b7 AP",
        "tax": "CONFIRMED",
    },
    {
        "kicker": "TENNIS \u00b7 OCEANIA",
        "headline": "SINNER OUT OF THE AUSTRALIAN OPEN AFTER KNEE SURGERY",
        "body": (
            "World No. 2 Jannik Sinner will miss the 2027 Australian Open "
            "after minor knee surgery in Finland. The two-time champion has "
            "not played since July; recovery is put at three months."
        ),
        "source": "AP \u00b7 Tennis Australia",
        "tax": "CONFIRMED",
    },
]

# Panels 8-12: 5 narrow columns, 188 wide, 116 tall.
LOW = [
    {
        "kicker": "GAZA \u00b7 MIDDLE EAST",
        "headline": "FOURTH WINTER IN TENTS",
        "body": (
            "Winter rains flooded about 70,000 tents; 1.36m live in tents. "
            "Katz threatens to move a million south."
        ),
        "source": "Al Jazeera \u00b7 OCHA \u00b7 UN",
        "tax": "REPORTED",
    },
    {
        "kicker": "AFRICA",
        "headline": "GUINEA-BISSAU VOTE OFF FOR TWO YEARS",
        "body": (
            "The junta puts elections off to Nov 2028, two years late. The "
            "decree cites a lack of means for a credible vote."
        ),
        "source": "Reuters \u00b7 AP",
        "tax": "CONFIRMED",
    },
    {
        "kicker": "CHESS \u00b7 GENEVA",
        "headline": "GUKESH HOLDS SINDAROV",
        "body": (
            "Game 3 ends in a 60-move draw. Sindarov made move 40 with six "
            "seconds left. 1.5\u20131.5; today is a rest day."
        ),
        "source": "Chess.com \u00b7 ChessBase",
        "tax": "CONFIRMED",
    },
    {
        "kicker": "NEW ZEALAND \u00b7 OCEANIA",
        "headline": "400,000 VOTES DECIDE THE MAJORITY",
        "body": (
            "The final count lands today after 2pm. Nearly 400,000 special "
            "votes decide if the bloc keeps 67 of 131 seats."
        ),
        "source": "Electoral Commission \u00b7 BBC",
        "tax": "OFFICIAL",
    },
    {
        "kicker": "HUNTINGDON \u00b7 BRITAIN",
        "headline": "KNIFEMAN GUILTY ON 14 COUNTS",
        "body": (
            "Anthony Williams, 33, guilty of 14 attempted murders in the "
            "Halloween 2025 train stabbings. Sentence: 4\u20135 Feb."
        ),
        "source": "CPS \u00b7 PA",
        "tax": "CONFIRMED",
    },
]

NUMBERS = [
    ("$357bn", "CYBER WEEK SALES"),
    ("35%", "US TARIFF ON VIETNAM"),
    ("70,000", "GAZA TENTS FLOODED"),
    ("400,000", "NZ SPECIAL VOTES"),
    ("120,000", "BARRELS A DAY SHUT"),
    ("1.5\u20131.5", "GUKESH\u2013SINDAROV"),
]

TALLY = [
    ("Americas", 8),
    ("Europe", 8),
    ("Asia-Pacific", 12),
    ("Middle East", 3),
    ("Africa", 2),
    ("Oceania", 6),
    ("Global", 1),
]

TIMELINE = [
    ("07:45 Thu", "Bangkok refinery blast"),
    ("15:50 Thu", "Zelenskyy warning"),
    ("00:00 Fri", "Wires cutoff; this paper\u2019s day begins"),
    ("01:00 Fri", "NZ final count due"),
    ("14:30 Fri", "NYSE opens; early close 18:00"),
]

# 28 briefs: (lead-in, text). Lead-in is bold, text regular, Sans 10px.
BRIEFS = [
    ("BIRTHRIGHT / ", "Judge Cooper blocks Trump\u2019s birthright order."),
    ("BBC / ", "BBC asks a US court to toss Trump\u2019s $10bn suit."),
    ("GDP / ", "Trump calls GDP figures \u2018fake\u2019, demands a probe."),
    ("CAIRO / ", "Egypt detains the driver in the fatal tanker crash."),
    ("EU BUDGET / ", "Leaders split over the budget and Ukraine money."),
    ("N. KOREA / ", "Kim vows more nukes, snubbing Trump\u2019s overture."),
    ("CHINA / ", "Beijing responds to the proposed US tariffs."),
    ("BORDER / ", "India\u2013China border \u2018generally stable\u2019, China says."),
    ("YEMEN / ", "Agencies warn the humanitarian crisis stays serious."),
    ("IRAN / ", "Iranian drone attack killed two Italians, Kuwait says."),
    ("SPACE / ", "Pakistan plans an astronaut trip to China\u2019s station."),
    ("TATA / ", "Tata Trusts challenge Chandrasekaran\u2019s reappointment."),
    ("RUPEE / ", "Rupee weakens 24 paise to 92.44 against the dollar."),
    ("MARKETS / ", "Sensex, Nifty head for best month since April 2020."),
    ("CRICKET / ", "Second Test begins today in Christchurch."),
    ("RISING STARS / ", "Sri Lanka A crush India A by 8 wickets."),
    ("HOCKEY / ", "India women beat Japan 4\u20130; Deepika scores twice."),
    ("EXAMS / ", "JEE Main 2027 draws a record 14 lakh+ applicants."),
    ("DEALS / ", "Half of Black Friday \u2018deals\u2019 no cheaper, NZ finds."),
    ("ALL BLACKS / ", "Barrett captains the All Blacks for the first time."),
    ("GOLF / ", "Kibori tied second after day one of the Australian PGA."),
    ("CNEWS / ", "RSF demands French channel CNews be suspended."),
    ("DEPARDIEU / ", "Depardieu to stand trial over alleged 2018 rape."),
    ("ABC / ", "Judge blocks the FCC\u2019s review of eight ABC licences."),
    ("SPACEX / ", "FCC clears SpaceX\u2019s million-satellite AI plan."),
    ("FEDEX / ", "FedEx jet overruns Miami runway; delays hit 3h 34m."),
    ("IOWA / ", "Army hails Iowa blast success; EPA finds no lead."),
    ("OPUS / ", "Anthropic \u2018testing Opus 5.6\u2019, reports say; unconfirmed."),
]


# ---------------------------------------------------------------- drawing
def draw_masthead(d):
    d.line([(16, 10), (1008, 10)], fill=INK, width=1)
    d.text((512, 14), "THE WORLD IN ONE IMAGE", font=SERIF_B(52),
           fill=INK, anchor="mt")
    d.text((512, 72),
           "FRIDAY 27 NOVEMBER 2026 \u00b7 No. 27 \u00b7 40 STORIES "
           "\u00b7 $100 PRIZE POOL",
           font=SANS(15), fill=INK, anchor="mt")
    d.line([(16, 96), (1008, 96)], fill=RED, width=3)
    d.line([(16, 101), (1008, 101)], fill=RED, width=1)


def draw_lead(d):
    x, y, w = 16, 108, 636
    d.text((x, y + 4), LEAD["kicker"], font=SANS_B(14), fill=RED)
    hl = fit(LEAD["headline"], SERIF_B(28), w, 2, "lead headline")
    yy = y + 24
    for line in hl:
        d.text((x, yy), line, font=SERIF_B(28), fill=INK)
        yy += 31
    body = fit(LEAD["body"], SANS(14), w, 4, "lead body")
    yy = y + 92
    for line in body:
        d.text((x, yy), line, font=SANS(14), fill=INK)
        yy += 17
    footer(d, x, y + 164, w, LEAD["source"], LEAD["tax"])
    # Illustration: navy sky, pylon, bolt, skyline, caption.
    ix0, iy0, ix1, iy1 = 668, 108, 1008, 280
    d.rectangle([ix0, iy0, ix1, iy1], fill=NAVY)
    # Pylon silhouette (light steel).
    cx = 838
    d.line([(cx - 34, iy1 - 46), (cx, iy0 + 26)], fill=STEEL, width=3)
    d.line([(cx + 34, iy1 - 46), (cx, iy0 + 26)], fill=STEEL, width=3)
    d.line([(cx - 18, iy0 + 66), (cx + 18, iy0 + 66)], fill=STEEL, width=3)
    d.line([(cx - 30, iy0 + 96), (cx + 30, iy0 + 96)], fill=STEEL, width=3)
    d.line([(cx - 52, iy0 + 34), (cx + 52, iy0 + 34)], fill=STEEL, width=3)
    d.line([(cx - 52, iy0 + 34), (cx - 34, iy1 - 46)], fill=STEEL, width=2)
    d.line([(cx + 52, iy0 + 34), (cx + 34, iy1 - 46)], fill=STEEL, width=2)
    d.line([(cx - 52, iy0 + 34), (cx - 118, iy0 + 74)], fill=STEEL, width=1)
    d.line([(cx + 52, iy0 + 34), (cx + 118, iy0 + 74)], fill=STEEL, width=1)
    # Lightning bolt.
    bolt = [(cx + 62, iy0 + 18), (cx + 44, iy0 + 78), (cx + 56, iy0 + 78),
            (cx + 38, iy0 + 138), (cx + 74, iy0 + 66), (cx + 62, iy0 + 66),
            (cx + 80, iy0 + 18)]
    d.polygon(bolt, fill=BOLT)
    # City skyline with lit windows along the base.
    base = iy1 - 46
    heights = [26, 38, 20, 44, 30, 18, 40, 24, 34, 16, 28, 22]
    bx = ix0 + 6
    for hgt in heights:
        bw = 26
        d.rectangle([bx, base - hgt, bx + bw, base], fill="#0C1830")
        for wy in range(base - hgt + 5, base - 4, 9):
            for wx in (bx + 5, bx + 14):
                d.rectangle([wx, wy, wx + 4, wy + 4], fill=BOLT)
        bx += bw + 2
    d.rectangle([ix0, base, ix1, iy1], fill="#0C1830")
    d.text((ix0 + 8, iy1 - 20), "THE GRID UNDER FIRE", font=SANS_B(10),
           fill=PAPER)


def draw_top_panels(d):
    cols = [16, 352, 688]
    rows = [284, 420]
    for i, p in enumerate(TOP):
        x = cols[i % 3]
        y = rows[i // 3]
        d.text((x, y + 2), p["kicker"], font=SANS_B(11), fill=RED)
        hl = fit(p["headline"], SERIF_B(15), 320, 2, "panel %d headline" % (i + 2))
        yy = y + 18
        for line in hl:
            d.text((x, yy), line, font=SERIF_B(15), fill=INK)
            yy += 18
        body = fit(p["body"], SANS(12), 320, 4, "panel %d body" % (i + 2))
        yy = y + 56
        for line in body:
            d.text((x, yy), line, font=SANS(12), fill=INK)
            yy += 14
        footer(d, x, y + 118, 320, p["source"], p["tax"])
    # Light rules between the top-panel columns and rows.
    d.line([(344, 284), (344, 552)], fill=RULE, width=1)
    d.line([(680, 284), (680, 552)], fill=RULE, width=1)
    d.line([(16, 412), (1008, 412)], fill=RULE, width=1)


def draw_low_panels(d):
    cols = [16, 220, 424, 628, 832]
    y = 556
    for i, p in enumerate(LOW):
        x = cols[i]
        d.text((x, y + 2), p["kicker"], font=SANS_B(10), fill=RED)
        hl = fit(p["headline"], SERIF_B(13), 188, 2, "panel %d headline" % (i + 8))
        yy = y + 16
        for line in hl:
            d.text((x, yy), line, font=SERIF_B(13), fill=INK)
            yy += 16
        body = fit(p["body"], SANS(11), 188, 4, "panel %d body" % (i + 8))
        yy = y + 50
        for line in body:
            d.text((x, yy), line, font=SANS(11), fill=INK)
            yy += 13
        footer(d, x, y + 106, 188, p["source"], p["tax"])
    for cx in (212, 416, 620, 824):
        d.line([(cx, 556), (cx, 672)], fill=RULE, width=1)


def draw_numbers(d):
    d.rectangle([16, 676, 1008, 730], fill=NAVY)
    cell = 992 / 6
    for i, (fig, label) in enumerate(NUMBERS):
        cx = 16 + cell * i + cell / 2
        d.text((cx, 684), fig, font=SERIF_B(24), fill=PAPER, anchor="mt")
        d.text((cx, 714), label, font=SANS_B(10), fill=PAPER, anchor="mt")


def draw_tally_timeline(d):
    d.text((16, 736), "WHERE THE NEWS CAME FROM", font=SANS_B(12), fill=INK)
    d.text((516, 736), "THE DAY AS IT BROKE \u2014 UTC", font=SANS_B(12),
           fill=INK)
    # Tally bars, scaled to max 12.
    y = 756
    for name, count in TALLY:
        d.text((16, y), name, font=SANS(10), fill=INK)
        bar_w = int(count / 12 * 285)
        d.rectangle([112, y + 1, 112 + bar_w, y + 9], fill=BLUE)
        d.text((118 + bar_w, y), str(count), font=SANS_B(10), fill=INK)
        y += 12
    # Timeline: horizontal line with 5 nodes.
    line_y = 782
    d.line([(516, line_y), (1000, line_y)], fill=INK, width=2)
    xs = [530, 645, 760, 870, 975]
    for (t, desc), nx in zip(TIMELINE, xs):
        d.ellipse([nx - 4, line_y - 4, nx + 4, line_y + 4], fill=RED)
        tf = SANS_B(9)
        tw = tf.getlength(t)
        tx = min(max(nx - tw / 2, 516), 1000 - tw)
        d.text((tx, line_y - 16), t, font=tf, fill=INK)
        dl = fit(desc, SANS(9), 96, 2, "timeline %s" % t)
        dy = line_y + 10
        for line in dl:
            lw = SANS(9).getlength(line)
            lx = min(max(nx - lw / 2, 516), 1000 - lw)
            d.text((lx, dy), line, font=SANS(9), fill=INK)
            dy += 11


def draw_briefs(d):
    d.text((16, 842), "THE REST OF THE DAY \u2014 28 BRIEFS",
           font=SANS_B(13), fill=INK)
    d.line([(16, 860), (1008, 860)], fill=INK, width=1)
    cols = [16, 212, 408, 604, 800]
    counts = [6, 6, 6, 5, 5]
    idx = 0
    for c, n in enumerate(counts):
        x = cols[c]
        y = 866
        for _ in range(n):
            lead, text = BRIEFS[idx]
            idx += 1
            full = lead + text
            lines = fit(full, SANS(10), 180, 2, "brief %d" % idx)
            ly = y
            for li, line in enumerate(lines):
                if li == 0 and line.startswith(lead):
                    d.text((x, ly), lead, font=SANS_B(10), fill=INK)
                    rest = line[len(lead):]
                    lx = x + SANS_B(10).getlength(lead)
                    d.text((lx, ly), rest, font=SANS(10), fill=INK)
                else:
                    d.text((x, ly), line, font=SANS(10), fill=INK)
                ly += 11
            y += 21


def draw_footer(d):
    f = SANS(9)
    d.text((16, 995),
           "DATE CHECK \u2014 This paper covers Fri 27 Nov 2026 (wires cutoff "
           "00:00 UTC). Stories that broke after the 26 Nov paper went to "
           "press are in.",
           font=f, fill=GREY)
    d.text((16, 1005),
           "Left out because they were in yesterday\u2019s paper: AI rout, "
           "BepiColombo, Cairo tanker fire, Thanksgiving, Mississippi crash, "
           "Ramaphosa, Bangladesh pay.",
           font=f, fill=GREY)
    d.text((16, 1015),
           "Sources: AP, Reuters, BBC, NBC, Chess.com, Salesforce, Adobe, "
           "OCHA, Electoral Commission NZ \u00b7 Drawn in code, no photos "
           "\u00b7 p.1",
           font=f, fill=GREY)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_lead(d)
    draw_top_panels(d)
    draw_low_panels(d)
    draw_numbers(d)
    draw_tally_timeline(d)
    draw_briefs(d)
    draw_footer(d)
    img.save(OUT, format="PNG")
    size = os.path.getsize(OUT)
    digest = hashlib.sha256(open(OUT, "rb").read()).hexdigest()
    print("wrote %s (%d bytes) sha256=%s" % (OUT, size, digest))
    if WARNINGS:
        for w in WARNINGS:
            print("OVERFLOW: " + w)
        sys.exit(2)
    print("no overflow warnings")


if __name__ == "__main__":
    main()
