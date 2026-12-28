"""Build the profile SVGs: banner, stats, languages, activity, and stack cards.

Python 3 standard library only. Reads public data from the GitHub GraphQL API.
Run locally:   GH_TOKEN=$(gh auth token) python scripts/build_cards.py
In Actions:    the workflow passes GITHUB_TOKEN.
"""
import datetime
import json
import math
import os
import random
import sys
import urllib.request
from xml.sax.saxutils import escape

LOGIN = os.environ.get("PROFILE_LOGIN", "Wilian1717")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

# Profile 2, "Noir": black, white and grey only.
# Profile 1 (black and gold) is kept on the profile-1 branch.
PANEL = "#060606"
BORDER = "#2b2b2b"
TEXT = "#f5f5f5"
MUTED = "#b4b4b4"
ACCENT = "#ffffff"
LEVELS = {
    "NONE": "#161616",
    "FIRST_QUARTILE": "#3a3a3a",
    "SECOND_QUARTILE": "#6b6b6b",
    "THIRD_QUARTILE": "#a6a6a6",
    "FOURTH_QUARTILE": "#ffffff",
}
SANS = "'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
SERIF = "Georgia, 'Times New Roman', serif"

BAT = (
    "M0 0 C3 -3 7 -4 10 -1 C11 -3 12 -3 13 -1 C16 -4 20 -3 23 0 "
    "C20 -1 18 1 17 3 C15 1 13 2 11.5 4 C10 2 8 1 6 3 C5 1 3 -1 0 0 Z"
)

QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    repositories(ownerAffiliations: OWNER, privacy: PUBLIC, first: 100) {
      totalCount
      nodes {
        isFork
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount contributionLevel } }
      }
    }
  }
}
"""

def fetch():
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        sys.exit("Set GITHUB_TOKEN or GH_TOKEN.")
    body = json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={"Authorization": "bearer " + token, "User-Agent": "profile-cards"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.load(resp)
    if data.get("errors"):
        sys.exit("GraphQL error: %s" % data["errors"])
    return data["data"]["user"]


def svg(width, height, inner, label):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" '
        'viewBox="0 0 %d %d" role="img" aria-label="%s">\n%s\n</svg>\n'
        % (width, height, width, height, escape(label), inner)
    )


def edge(width, height, radius, fill):
    """A rounded box whose thin edge catches light at the top and fades below."""
    return (
        '<defs><linearGradient id="edge" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5a5a5a"/>'
        '<stop offset="0.45" stop-color="#2a2a2a"/><stop offset="1" stop-color="#1c1c1c"/></linearGradient></defs>'
        '<rect x="0.5" y="0.5" width="%d" height="%d" rx="%s" fill="%s" stroke="url(#edge)"/>'
        % (width - 1, height - 1, radius, fill)
    )


def frame(width, height, title, bat=True):
    mark = '<path d="%s" transform="translate(24 32)" fill="%s"/>' % (BAT, ACCENT) if bat else ""
    return (
        '%s%s'
        '<text x="%d" y="36" fill="%s" font-family="%s" font-size="12" '
        'letter-spacing="3" font-weight="600">%s</text>'
        % (edge(width, height, 10 if width < 600 else 8, PANEL), mark, 56 if bat else 24, ACCENT, SANS, escape(title.upper()))
    )


# ---------------------------------------------------------------- banner

# The right half of the bat in the signal, x measured from its centre line.
SIGNAL = (
    "M-0.5 -9 H2 L6 -21 L10 -10 C16 -8 21 -12 22 -22 C38 -22 54 -13 62 4 "
    "C53 -2 44 0 39 9 C33 3 25 4 20 13 C14 9 5 13 0 27 H-0.5 Z"
)

# The watcher on the roof. The origin is between his feet. The cape hangs behind
# the body: solid, with faint folds, so it reads as heavy cloth.
WATCHER = (
    "M-4.6 -94 L-5.6 -103 L-5 -116 L-2.3 -107 H2.3 L5 -116 L5.6 -103 L4.6 -94 "
    "C7 -91 14 -90 18 -85 C21 -78 20 -68 17 -58 C14 -52 11 -50 10 -44 C13 -30 13 -14 14 0 "
    "H6.5 L5 -26 L0.5 -40 L-4 -26 L-5.5 0 H-13 C-12 -14 -12 -30 -9 -44 "
    "C-10 -50 -13 -52 -16 -58 C-19 -68 -20 -78 -18 -85 C-14 -90 -7 -91 -4.6 -94 Z"
)
CAPE = (
    "M-17 -86 C-21 -66 -22 -34 -27 -2 C-23 -6 -18 -6 -14 -1 C-9 -6 -4 -6 0 -1 C4 -6 9 -6 13 -1 "
    "C17 -7 22 -8 27 -4 C30 -10 35 -12 41 -9 C42 -14 46 -18 53 -19 "
    "C43 -24 36 -34 31 -48 C27 -60 25 -76 17 -86 Z"
)
CAPE_FOLDS = "M19 -78 C23 -54 30 -30 41 -10 M18 -66 C20 -44 23 -22 27 -5"
# His lit side, facing the signal.
RIM = "M-5 -116 L-5.6 -103 L-4.6 -94 C-7 -91 -14 -90 -18 -85 C-21 -66 -22 -34 -27 -2"


def banner():
    w, h = 1200, 300
    rnd = random.Random(39)
    lx, ly = 668, 246        # searchlight
    sx, sy, sr = 945, 104, 80  # signal on the clouds
    dist = ((sx - lx) ** 2 + (sy - ly) ** 2) ** 0.5
    nx, ny = (ly - sy) / dist, (sx - lx) / dist

    def beam(near, far, opacity):
        return '<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f L%.1f %.1f Z" fill="url(#beam)" opacity="%.2f"/>' % (
            lx - nx * near, ly - ny * near, sx - nx * far, sy - ny * far,
            sx + nx * far, sy + ny * far, lx + nx * near, ly + ny * near, opacity)

    parts = [
        "<defs>"
        '<radialGradient id="glow"><stop offset="0" stop-color="#fff" stop-opacity="0.5"/>'
        '<stop offset="0.3" stop-color="#fff" stop-opacity="0.24"/>'
        '<stop offset="0.65" stop-color="#fff" stop-opacity="0.06"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="disc"><stop offset="0" stop-color="#fff"/><stop offset="0.75" stop-color="#ececec"/>'
        '<stop offset="0.95" stop-color="#cfcfcf"/><stop offset="1" stop-color="#cfcfcf" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="light"><stop offset="0" stop-color="#fff" stop-opacity="0.13"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="dark"><stop offset="0" stop-color="#000" stop-opacity="0.42"/>'
        '<stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="beam" gradientUnits="userSpaceOnUse" x1="%d" y1="%d" x2="%d" y2="%d">'
        '<stop offset="0" stop-color="#fff" stop-opacity="0.95"/><stop offset="0.3" stop-color="#fff" stop-opacity="0.4"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0.12"/></linearGradient>'
        '<linearGradient id="far" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#232323"/>'
        '<stop offset="1" stop-color="#0a0a0a"/></linearGradient>'
        '<radialGradient id="flash"><stop offset="0" stop-color="#fff" stop-opacity="0.34"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="steel" gradientUnits="userSpaceOnUse" x1="0" y1="89" x2="0" y2="136"><stop offset="0.1" stop-color="#f2f2f2"/>'
        '<stop offset="1" stop-color="#9a9a9a"/></linearGradient>'
        '<clipPath id="view"><rect width="1200" height="300" rx="12"/></clipPath>'
        "</defs>"
        "<style>"
        ".rain{animation:rain 1.6s linear infinite}"
        "@keyframes rain{to{transform:translate(-60px,300px)}}"
        ".on{animation:on 9s ease-in-out infinite}"
        "@keyframes on{0%%,100%%{opacity:1}46%%{opacity:.86}50%%{opacity:.72}53%%{opacity:.92}}"
        # Every 12 s the lamp flickers and switches on: first the beam, then the signal.
        ".beam,.lit{animation:beam 12s linear infinite}.lit{animation-name:lit}"
        "@keyframes beam{0%%,5%%{opacity:0}5.5%%{opacity:.8}6.5%%,9%%{opacity:.05}9.4%%{opacity:.6}10%%,12%%{opacity:.1}"
        "12.5%%,93%%{opacity:1}94%%{opacity:.3}95%%{opacity:.7}97%%,100%%{opacity:0}}"
        "@keyframes lit{0%%,5.4%%{opacity:0}5.8%%{opacity:.45}6.6%%,9.2%%{opacity:0}9.6%%{opacity:.35}10.2%%,12.4%%{opacity:0}"
        "16%%,93%%{opacity:1}94%%{opacity:.3}95%%{opacity:.6}97%%,100%%{opacity:0}}"
        ".near,.far{opacity:0;animation:strike 9s linear infinite}.far{animation-delay:4.6s}"
        "@keyframes strike{0%%,2%%{opacity:0}2.5%%{opacity:1}4%%{opacity:.25}5%%{opacity:1}12%%,100%%{opacity:0}}"
        "@media (prefers-reduced-motion:reduce){.rain,.on,.beam,.lit{animation:none}.near,.far{display:none}}"
        "</style>" % (lx, ly, sx, sy),
        '<g clip-path="url(#view)"><rect width="1200" height="300" fill="#000"/>',
        '<circle class="lit" cx="%d" cy="%d" r="300" fill="url(#glow)"/>' % (sx, sy),
    ]

    def clouds(count, spread_x, spread_y, fill):
        for _ in range(count):
            parts.append(
                '<ellipse cx="%.0f" cy="%.0f" rx="%.0f" ry="%.0f" fill="url(#%s)"/>'
                % (sx + rnd.uniform(-spread_x, spread_x), sy + rnd.gauss(0, spread_y),
                   rnd.uniform(50, 120), rnd.uniform(14, 38), fill)
            )

    def towers(fill, low, high, windows):
        x = -8
        while x < w:
            bw = rnd.randint(16, 40)
            top = high if x > 720 else high // 2
            y = h - rnd.randint(min(low, top - 8), top)
            if 1020 < x < 1165:
                y = max(y, 238)  # nothing rises behind the watcher
            d = "M%d 300 V%d" % (x, y)
            if rnd.random() < 0.4:
                d += " h%d v-9 h%d v9" % (bw // 4, bw - 2 * (bw // 4))
            d += " H%d V300 Z" % (x + bw)
            if rnd.random() < 0.22 and not 1020 < x < 1165:
                d += " M%d %d v-26 h1.2 v26 Z" % (x + bw // 2, y)
            parts.append('<path d="%s" fill="%s"/>' % (d, fill))
            if windows:
                for wy in range(y + 8, h - 8, 9):
                    for wx in range(x + 5, x + bw - 5, 7):
                        if rnd.random() < 0.07:
                            parts.append('<rect x="%d" y="%d" width="2" height="3" fill="#fff" opacity="%.2f"/>'
                                         % (wx, wy, rnd.uniform(0.2, 0.55)))
            x += bw + rnd.randint(0, 7)

    # Storm clouds over the name, and two lightning strikes that take turns: one
    # between the name and the searchlight, one at the far left.
    storm = random.Random(5)
    for _ in range(20):
        parts.append('<ellipse cx="%d" cy="%d" rx="%d" ry="%d" fill="url(#light)"/>' % (
            storm.randint(-20, 600), storm.randint(-6, 52), storm.randint(70, 160), storm.randint(12, 30)))

    def bolt(x, y, end, low, high, seed):
        """A jagged bolt from (x, y) down to end, kept between low and high."""
        jag = random.Random(seed)
        main, forks = "M%d %d" % (x, y), ""
        while y < end:
            x = min(high, max(low, x + jag.randint(-15, 15)))
            y += jag.randint(10, 20)
            main += " L%d %d" % (x, y)
            if jag.random() < 0.32:
                fx, fy = x, y
                forks += " M%d %d" % (fx, fy)
                for _ in range(jag.randint(2, 4)):
                    fx = min(high + 10, max(low - 10, fx + jag.choice((-1, 1)) * jag.randint(6, 15)))
                    fy += jag.randint(6, 14)
                    forks += " L%d %d" % (fx, fy)
        return (
            '<g fill="none" stroke="#fff" stroke-linejoin="round"><path d="%s" stroke-width="8" stroke-opacity="0.16"/>'
            '<path d="%s" stroke-width="1.8"/><path d="%s" stroke-width="0.8" stroke-opacity="0.7"/></g>' % (main, main, forks)
        )

    parts.append('<g class="near"><ellipse cx="560" cy="60" rx="330" ry="210" fill="url(#flash)"/>%s</g>' % bolt(560, 0, 240, 545, 625, 11))
    parts.append('<g class="far"><ellipse cx="40" cy="50" rx="260" ry="190" fill="url(#flash)"/>%s</g>' % bolt(36, 0, 235, 14, 50, 3))

    clouds(30, 170, 46, "light")
    clouds(14, 190, 50, "dark")
    towers("url(#far)", 40, 108, False)
    parts.append('<g class="on"><g class="beam">')
    for near, far, opacity in ((6, sr - 1, 0.5), (5, sr * 0.86, 0.3), (4, sr * 0.68, 0.3), (3, sr * 0.45, 0.3)):
        parts.append(beam(near, far, opacity))
    parts.append('</g><g class="lit"><circle cx="%d" cy="%d" r="%d" fill="url(#disc)"/>' % (sx, sy, sr))
    for flip in (1, -1):
        parts.append('<path d="%s" transform="translate(%d %d) scale(%.2f 1.14)" fill="#000"/>'
                     % (SIGNAL, sx, sy, 1.14 * flip))
    parts.append("</g></g>")
    # Thin cloud drifting over the signal, so it sits in the sky and not on top of it.
    for dx, dy, rx, ry in ((-58, 44, 110, 13), (52, -50, 100, 10), (70, 30, 90, 9)):
        parts.append('<ellipse cx="%d" cy="%d" rx="%d" ry="%d" fill="url(#dark)"/>' % (sx + dx, sy + dy, rx, ry))
    towers("#000", 14, 62, True)

    # The watcher, on a ledge in front of a patch of lit cloud.
    parts.append(
        '<circle cx="1092" cy="160" r="105" fill="url(#light)"/><circle cx="1092" cy="165" r="85" fill="url(#light)"/><ellipse cx="1096" cy="180" rx="95" ry="60" fill="url(#light)"/>'
        '<path d="M1052 300 V232 H1046 V224 H1130 V232 H1124 V300 Z" fill="#000"/>'
        '<g transform="translate(1084 224)"><path d="%s" fill="#040404"/>'
        '<path d="%s" fill="none" stroke="#fff" stroke-width="0.8" opacity="0.1"/><path d="%s" fill="#000"/>'
        '<path d="%s" fill="none" stroke="#fff" stroke-width="0.9" opacity="0.6"/></g>' % (CAPE, CAPE_FOLDS, WATCHER, RIM)
    )

    # The rooftop searchlight.
    angle = -27.1
    parts.append(
        '<path d="M640 300 V262 H648 V258 H690 V262 H698 V300 Z M661 259 L664 248 H668 L671 259 Z" fill="#000"/>'
        '<circle class="beam" cx="%d" cy="%d" r="46" fill="url(#light)"/>'
        '<g transform="translate(%d %d) rotate(%.1f) scale(0.55)"><path d="M-20 -7 C-24 -4 -24 4 -20 7 L0 11 V-11 Z" fill="#000" stroke="#555" stroke-width="0.8"/>'
        '<ellipse class="beam" cx="0" cy="0" rx="3.4" ry="11" fill="#fff"/></g>' % (lx, ly, lx, ly, angle)
    )

    # Rain: two copies stacked so the loop has no gap.
    drops = []
    for _ in range(70):
        x, y, n = rnd.randint(0, w + 60), rnd.randint(0, 299), rnd.randint(10, 24)
        for k in (0, 1):
            drops.append("M%.1f %d l%.1f %d" % (x + 60 * k, y - 300 * k, -n / 5.0, n))
    parts.append('<path class="rain" d="%s" stroke="#fff" stroke-width="0.6" opacity="0.18"/>' % " ".join(drops))

    # The name, a rule and the tagline share one width. Each strike lights the name.
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lettering.json"), encoding="utf-8") as f:
        lettering = json.load(f)
    name = lettering["name"]["path"]
    parts.append(
        '<path d="%s" fill="url(#steel)" opacity="0.92"/><path class="near" d="%s" fill="#fff"/><path class="far" d="%s" fill="#fff"/>'
        '<path d="M84 161 H247 M287 161 H450" stroke="#777"/><path d="%s" transform="translate(254.9 160) scale(1)" fill="%s"/>'
        # Real text, not outlines: screens sharpen it, which matters at this size.
        '<text x="84" y="191" fill="#e4e4e4" font-family="%s" font-size="16" font-weight="600" textLength="366">'
        "SOFTWARE DEVELOPER</text>" % (name, name, name, BAT, ACCENT, SANS)
    )
    parts.append("</g>" + edge(w, h, 12, "none"))
    return svg(w, h, "\n".join(parts), "Wilian, software developer")


def divider():
    w, h = 900, 24
    inner = (
        '<path d="M0 12 H420 M480 12 H900" stroke="#3a3a3a"/>'
        '<path d="%s" transform="translate(431 11) scale(1.65)" fill="#9a9a9a"/>' % BAT
    )
    return svg(w, h, inner, "divider")


# ---------------------------------------------------------------- data cards

def streaks(days):
    longest = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        longest = max(longest, run)
    current = 0
    for i, d in enumerate(reversed(days)):
        if d["contributionCount"]:
            current += 1
        elif i == 0:
            continue  # today may still be empty
        else:
            break
    return current, longest


TURN = 6.0  # seconds per sweep


def screen(cx, cy, r, mirror=False):
    """Styles and the turning beam shared by the two scanner cards."""
    head = (
        "<style>"
        ".sweep{animation:sweep %.0fs linear infinite}@keyframes sweep{to{transform:rotate(360deg)}}"
        ".drift{animation:sweep 24s linear infinite reverse}"
        ".blip{animation:blip %.0fs linear infinite both}@keyframes blip{0%%{opacity:1}70%%,100%%{opacity:.35}}"
        ".ping{transform-box:fill-box;transform-origin:center;animation:ping %.0fs ease-out infinite both}"
        "@keyframes ping{0%%{transform:scale(.2);opacity:.9}20%%,100%%{transform:scale(1);opacity:0}}"
        ".cover{animation:cover 1.4s cubic-bezier(.3,.7,.2,1) both}@keyframes cover{to{transform:translateX(320px)}}"
        ".live{animation:live 2s ease-in-out infinite}@keyframes live{50%%{opacity:.2}}"
        "@media (prefers-reduced-motion:reduce){.sweep,.drift,.blip,.live{animation:none}.cover,.ping{display:none}}"
        "</style>" % (TURN, TURN, TURN)
    )
    # The tail: wedges that all start at the beam and reach further and further
    # back. Overlapping them gives a smooth fade with no seams between slices.
    tail, count, width = [], 24, 4.0
    fade = [0.42 * (1 - i / float(count)) ** 1.6 for i in range(count + 1)]
    for i in range(count):
        b = math.radians(width * (i + 1))
        tail.append(
            '<path d="M0 0 V%d A%d %d 0 0 0 %.2f %.2f Z" fill-opacity="%.4f"/>'
            % (-r, r, r, -r * math.sin(b), -r * math.cos(b), 1 - (1 - fade[i]) / (1 - fade[i + 1]))
        )
    beam = (
        '<g transform="translate(%d %d) scale(%d 1)"><g class="sweep"><g fill="#fff">%s</g>'
        '<path d="M0 0 V%d" stroke="#fff" stroke-width="1.4"/></g></g>'
        % (cx, cy, -1 if mirror else 1, "".join(tail), -r)
    )
    return head, beam


def spokes(cx, cy, angles, inner, outer):
    d = []
    for deg in angles:
        sx, sy = math.sin(math.radians(deg)), -math.cos(math.radians(deg))
        d.append("M%.1f %.1f L%.1f %.1f" % (cx + inner * sx, cy + inner * sy, cx + outer * sx, cy + outer * sy))
    return " ".join(d)


def live_note(w, text):
    return (
        '<text x="%d" y="36" fill="%s" font-family="%s" font-size="11" font-weight="600" letter-spacing="0.9" text-anchor="end">'
        '<tspan class="live" fill="#fff" font-size="9">\u25cf</tspan><tspan dx="6">%s</tspan></text>' % (w - 24, MUTED, SANS, text)
    )


def core(cx, cy, value, label):
    label = label if len(label) <= 13 else label[:12] + "\u2026"
    return (
        '<circle cx="%d" cy="%d" r="43" fill="%s" stroke="#fff" stroke-opacity="0.3"/>'
        '<text x="%d" y="%d" fill="%s" font-family="%s" font-size="%d" font-weight="600" text-anchor="middle">%s</text>'
        '<text x="%d" y="%d" fill="#f2f2f2" font-family="%s" font-size="8.7" font-weight="700" letter-spacing="0" text-anchor="middle">%s</text>'
        % (cx, cy, PANEL, cx, cy + 4, TEXT, SANS, 28 if len(value) < 5 else 22, value, cx, cy + 19, SANS, escape(label.upper()))
    )


def meter(left, right, y, slots, lit, fill, gap, order):
    """Segments with `lit` of them on. A cover slides away once, so the meter fills on load."""
    each = (right - left - gap * (slots - 1)) / float(slots)
    off, on = [], []
    for k in range(slots):
        (on if k < lit else off).append("M%.2f %d h%.2f v4 h-%.2f Z" % (left + k * (each + gap), y, each, each))
    out = []
    if off:
        out.append('<path d="%s" fill="#262626"/>' % " ".join(off))
    if on:
        out.append('<path d="%s" fill="%s"/>' % (" ".join(on), fill))
    # The nested svg clips the cover to its own meter, so it can never hide anything else.
    out.append(
        '<svg x="%d" y="%d" width="%d" height="6"><rect class="cover" style="animation-delay:%.2fs" width="100%%" height="6" fill="%s"/></svg>'
        % (left - 1, y - 1, right - left + 2, 0.2 + 0.12 * order, PANEL)
    )
    return "".join(out)


def stats_card(user, days):
    """A radar with one blip per active month, next to a readout with meters."""
    c = user["contributionsCollection"]
    repos = [r for r in user["repositories"]["nodes"] if not r["isFork"]]
    current, longest = streaks(days)
    total = c["contributionCalendar"]["totalContributions"]
    commits = c["totalCommitContributions"] + c["restrictedContributionsCount"]
    active = sum(1 for d in days if d["contributionCount"])
    months = [0] * 12
    for d in days:
        months[int(d["date"][5:7]) - 1] += d["contributionCount"]

    w, h = 495, 195
    cx, cy, r = 94, 117, 66
    head, beam = screen(cx, cy, r)
    parts = [head, frame(w, h, "At a glance", bat=False), live_note(w, "LAST 12 MONTHS")]
    parts.append('<circle cx="%d" cy="%d" r="%d" fill="none" stroke="#fff" stroke-opacity="0.45"/>' % (cx, cy, r))
    parts.append('<circle cx="%d" cy="%d" r="54" fill="none" stroke="#fff" stroke-opacity="0.12"/>' % (cx, cy))

    # Bezel: a fine mark every 6 degrees and a strong one for each month.
    parts.append('<path d="%s" stroke="#fff" stroke-opacity="0.28" stroke-width="0.7"/>'
                 % spokes(cx, cy, [a for a in range(0, 360, 6) if a % 30], r - 3, r))
    parts.append('<path d="%s" stroke="#fff" stroke-opacity="0.8"/>' % spokes(cx, cy, range(0, 360, 30), r - 5, r))
    parts.append(beam)
    # Three targeting arcs drift the other way, just outside the core.
    third = 2 * math.pi * 46.5 / 3
    parts.append(
        '<g transform="translate(%d %d)"><circle class="drift" r="46.5" fill="none" stroke="#fff" stroke-opacity="0.75" '
        'stroke-width="1.4" stroke-dasharray="%.2f %.2f"/></g>' % (cx, cy, third * 0.3, third * 0.7)
    )
    # Months sit like hours on a clock, January at one and December at twelve.
    for m, count in enumerate(months, 1):
        if count:
            angle = math.radians(30 * m)
            x, y, delay = cx + 54 * math.sin(angle), cy - 54 * math.cos(angle), TURN * m / 12 - TURN
            parts.append(
                '<circle class="ping" style="animation-delay:%.2fs" cx="%.1f" cy="%.1f" r="10" fill="none" stroke="#fff"/>'
                '<circle class="blip" style="animation-delay:%.2fs" cx="%.1f" cy="%.1f" r="%.1f" fill="#fff"/>'
                % (delay, x, y, delay, x, y, 1.4 + 3.2 * (count / float(max(months))) ** 0.5)
            )
    parts.append(core(cx, cy, str(total), "Contributions"))

    # Readout: label, value, and a meter of `slots` segments with `lit` of them on.
    fine = 48
    rows = [
        ("Commits", "%d%% of contributions" % round(100.0 * commits / (total or 1)), str(commits),
         fine, round(fine * min(1.0, commits / float(total or 1)))),
        ("Active days", "%d%% of the year" % round(100.0 * active / (len(days) or 1)), str(active),
         fine, round(fine * active / float(len(days) or 1))),
        ("Streak", "best %d" % longest, '%d<tspan dx="4" fill="%s" font-size="10" font-weight="600" letter-spacing="0.6">%s</tspan>'
         % (current, MUTED, "DAY" if current == 1 else "DAYS"),
         min(fine, max(1, longest)), round(min(fine, max(1, longest)) * current / float(longest or 1))),
        ("Public repos", "no forks", str(len(repos)), min(fine, max(1, len(repos))), min(fine, len(repos))),
    ]
    left, right = 186, w - 24
    for i, (label, note, value, slots, lit) in enumerate(rows):
        y = 69 + i * 33
        parts.append(
            '<text x="%d" y="%d" fill="#ececec" font-family="%s" font-size="11" font-weight="600" letter-spacing="0.9">%s'
            '<tspan dx="8" fill="#9c9c9c" font-size="10" letter-spacing="0.4">%s</tspan></text>'
            % (left, y, SANS, escape(label.upper()), escape(note.upper()))
        )
        parts.append(
            '<text x="%d" y="%d" fill="%s" font-family="%s" font-size="14" font-weight="600" text-anchor="end">%s</text>'
            % (right, y, TEXT, SANS, value)
        )
        parts.append(meter(left, right, y + 8, slots, lit, "#f2f2f2", 2.0 if slots == fine else 3.0, i))
    return svg(w, h, "\n".join(parts), "GitHub overview")


def caption(x, y, text, size=10.5):
    return '<text x="%d" y="%d" fill="%s" font-family="%s" font-size="%s" font-weight="600" letter-spacing="0.9">%s</text>' % (
        x, y, MUTED, SANS, size, escape(text.upper()))


def languages_card(user):
    sizes = {}
    for r in user["repositories"]["nodes"]:
        if r["isFork"]:
            continue
        for e in r["languages"]["edges"]:
            sizes[e["node"]["name"]] = sizes.get(e["node"]["name"], 0) + e["size"]
    total = float(sum(sizes.values())) or 1.0
    top = sorted(sizes.items(), key=lambda kv: -kv[1])[:5]
    w, h = 495, 195
    rest = total - sum(size for _, size in top)
    if rest / total >= 0.0005:
        top.append(("Other", rest))
    shades = ["#ffffff", "#b8b8b8", "#8c8c8c", "#6e6e6e", "#595959", "#484848"]
    # The mirror image of the overview card: readout left, scanner right.
    cx, cy, r = w - 94, 117, 66
    head, beam = screen(cx, cy, r, mirror=True)
    parts = [head, frame(w, h, "Languages", bat=False), live_note(w, "BY CODE SIZE")]

    # A ring of 60 ticks shared out by size; every language gets at least one.
    ticks = [max(1, int(round(60 * size / total))) for _, size in top]
    if ticks:
        ticks[0] += 60 - sum(ticks)
    k = 0
    for i, count in enumerate(ticks):
        d = []
        for _ in range(count):
            angle = math.radians(6 * k + 3)
            sx, sy = math.sin(angle), -math.cos(angle)
            d.append("M%.1f %.1f L%.1f %.1f" % (cx + 49 * sx, cy + 49 * sy, cx + 60 * sx, cy + 60 * sy))
            k += 1
        parts.append('<path d="%s" stroke="%s" stroke-width="2.6"/>' % (" ".join(d), shades[i]))
    parts.append('<circle cx="%d" cy="%d" r="%d" fill="none" stroke="#fff" stroke-opacity="0.45"/>' % (cx, cy, r))
    parts.append(beam)
    if top:
        parts.append(core(cx, cy, "%.0f%%" % (100.0 * top[0][1] / total), top[0][0]))

    slots = 24
    for i, (name, size) in enumerate(top):
        y = 69 + i * 21
        share = size / total
        parts.append(
            '<text x="24" y="%d" fill="#ececec" font-family="%s" font-size="11" font-weight="600" letter-spacing="0.8">%s</text>'
            % (y, SANS, escape((name if len(name) <= 11 else name[:10] + "\u2026").upper()))
        )
        parts.append(meter(122, 258, y - 6, slots, max(1, int(round(slots * share))), shades[i], 2.0, i))
        parts.append(
            '<text x="309" y="%d" fill="%s" font-family="%s" font-size="12" font-weight="600" text-anchor="end">%.1f'
            '<tspan dx="2" fill="%s" font-size="10" font-weight="600">%%</tspan></text>' % (y, TEXT, SANS, 100.0 * share, MUTED)
        )
    return svg(w, h, "\n".join(parts), "Most used languages")


def batwing():
    """The Batwing seen from above at an angle, nose to the right, centred on 0,0.

    Shapes are plotted flat (x forward, y to its right) and then tilted. It is a
    black aircraft, so its lit edges do the drawing.
    """
    def at(x, y, lift=0):
        return "%.1f %.1f" % (x - 0.34 * y, 0.37 * y - lift)

    def path(shape, side, points):
        return shape % tuple(at(p[0], side * p[1], *p[2:]) for p in points)

    # Prong, cheek, forward-swept wing, two scallops, tail.
    wing = "M%s L%s C%s %s %s C%s %s %s C%s %s %s C%s %s %s C%s %s %s L%s L%s Z"
    flat = [(19, 0), (38, 3), (24, 5.4), (15, 6), (10, 8), (3, 15), (3, 31), (18, 47), (1, 45), (-12, 37), (-19, 26),
            (-10, 24.5), (-10, 16.5), (-20, 14), (-12, 13), (-13, 7.5), (-28, 6), (-21, 3.4), (-24, 0)]
    # The front edge again on its own, for the brightest light.
    lead = "M%s C%s %s %s C%s %s %s"
    front = flat[1:8]
    bones = "M%s Q%s %s M%s Q%s %s M%s Q%s %s"
    joints = [(8, 9), (4, 24), (10, 41), (5, 9), (-4, 17), (-17.5, 25), (2, 8), (-7, 11), (-18, 13.6)]
    hull = "M%s C%s %s %s L%s L%s L%s L%s C%s %s %s Z" % (
        at(23, 0, 1), at(16, -4, 2.2), at(8, -5, 3), at(-4, -4.6, 2.8), at(-22, -3.8, 1.4), at(-19, 0, 1),
        at(-22, 3.8), at(-4, 4.6, 0.2), at(8, 5, 0.2), at(16, 4, 0.4), at(23, 0, 1))
    canopy = "M%s Q%s %s Q%s %s Z" % (at(18, 0, 1.4), at(9, -4.2, 3.6), at(-1, 0, 2.6), at(9, 3, 1), at(18, 0, 1.4))
    fin = "M%s L%s L%s L%s Z"
    blade = [(-7, 4.2, 0.8), (-18, 5, 6.6), (-21.5, 5, 6.4), (-17, 4.2, 0.8)]
    out = ['<ellipse rx="52" ry="26" fill="url(#mist)"/>']  # a little lit cloud behind it
    for side in (-1, 1):
        out.append('<path d="%s" fill="url(#%s)" stroke="#a8a8a8" stroke-width="0.45" stroke-linejoin="round"/>'
                   % (path(wing, side, flat), "near" if side > 0 else "away"))
        out.append('<path d="%s" fill="none" stroke="#fff" stroke-width="0.4" stroke-opacity="0.3"/>' % path(bones, side, joints))
        out.append('<path d="%s" fill="none" stroke="#fff" stroke-width="0.85" stroke-linecap="round"/>' % path(lead, side, front))
    for side in (-1, 1):
        x, y = at(-24, side * 3.2, 0.4).split()
        out.append('<g class="burn"><circle cx="%s" cy="%s" r="6" fill="url(#halo)"/><ellipse cx="%s" cy="%s" rx="3.4" ry="1.1" fill="#fff"/></g>' % (x, y, x, y))
    out.append('<path d="%s" fill="url(#hull)" stroke="#d0d0d0" stroke-width="0.45"/>' % hull)
    out.append('<path d="%s" fill="#fff"/><path d="M%s L%s M%s L%s" stroke="#111" stroke-width="0.7"/>'
               % (canopy, at(11, -3, 3.4), at(11, 3, 0.4), at(5, -3, 3.8), at(5, 3, 0.8)))
    for side in (-1, 1):
        out.append('<path d="%s" fill="#262626" stroke="#e0e0e0" stroke-width="0.45" stroke-linejoin="round"/>' % path(fin, side, blade))
    return "".join(out)


def activity_card(user, weeks):
    """The year as a scan: the Batwing flies over it and lights up active days."""
    total = user["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    cell, step = 11, 14
    left, top = 58, 112
    right, bottom = left + len(weeks) * step, top + 7 * step
    w, h = right + 24, bottom + 96
    cycle, flight = 12.0, 0.6  # seconds per loop, and the part of it spent flying
    start, end = left - 110, right + 170
    title = "%d CONTRIBUTIONS IN THE LAST YEAR" % total
    parts = [
        '<defs><linearGradient id="sweep" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0.34"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        '<linearGradient id="trail"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0.55"/></linearGradient>'
        '<linearGradient id="near" x1="0" y1="0" x2="0.3" y2="1"><stop offset="0" stop-color="#7a7a7a"/>'
        '<stop offset="0.6" stop-color="#3a3a3a"/><stop offset="1" stop-color="#1a1a1a"/></linearGradient>'
        '<linearGradient id="hull" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#686868"/>'
        '<stop offset="1" stop-color="#0e0e0e"/></linearGradient>'
        '<radialGradient id="mist"><stop offset="0" stop-color="#fff" stop-opacity="0.15"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="away" x1="0.3" y1="1" x2="0.6" y2="0"><stop offset="0" stop-color="#4a4a4a"/>'
        '<stop offset="1" stop-color="#1c1c1c"/></linearGradient>'
        '<radialGradient id="halo"><stop offset="0.3" stop-color="#fff" stop-opacity="0.35"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
        '<clipPath id="card"><rect x="1" y="1" width="%d" height="%d"/></clipPath></defs>'
        "<style>"
        ".fly{animation:fly %.0fs linear infinite}"
        "@keyframes fly{0%%{transform:translateX(%dpx)}%.0f%%,100%%{transform:translateX(%dpx)}}"
        ".bank{animation:bank 3.2s ease-in-out infinite}"
        "@keyframes bank{0%%,100%%{transform:translateY(-1.5px) rotate(-3deg)}50%%{transform:translateY(1.5px) rotate(2deg)}}"
        ".burn{animation:burn .22s linear infinite alternate}@keyframes burn{to{opacity:.6}}"
        ".day{transform-box:fill-box;transform-origin:center;animation:pop %.0fs ease-out infinite}"
        "@keyframes pop{0%%,9%%,100%%{transform:scale(1);fill:var(--c)}1%%,3%%{transform:scale(1.22);fill:#fff}}"
        ".lock{transform-box:fill-box;transform-origin:center;animation:lock 2.4s ease-in-out infinite}"
        "@keyframes lock{50%%{transform:scale(1.18);opacity:.55}}"
        ".live{animation:live 2s ease-in-out infinite}@keyframes live{50%%{opacity:.2}}"
        "@media (prefers-reduced-motion:reduce){.fly{display:none}.day,.lock,.live{animation:none}}"
        "</style>" % (w - 2, h - 2, cycle, start, flight * 100, end, cycle),
        frame(w, h, "Activity"),
        '<text x="%d" y="36" fill="%s" font-family="%s" font-size="11" font-weight="600" letter-spacing="0.9" text-anchor="end">'
        '<tspan class="live" fill="#fff" font-size="9">\u25cf</tspan>'
        '<tspan dx="7" fill="%s" font-size="13" font-weight="600" letter-spacing="0">%d</tspan>%s</text>'
        % (w - 24, MUTED, SANS, TEXT, total, title[len(str(total)):]),
    ]

    # Months, and a ruler above and below the grid with a strong mark for each one.
    labels, starts = [], []
    last_month = None
    for wi, week in enumerate(weeks):
        days = week["contributionDays"]
        if days and days[0]["date"][5:7] != last_month:
            last_month = days[0]["date"][5:7]
            starts.append(wi)
            if labels and wi - labels[-1][0] < 3:
                labels.pop()  # too close to the next month: keep the later one
            if wi < len(weeks) - 2:
                labels.append((wi, last_month))
    for wi, month in labels:
        parts.append(caption(left + wi * step, top - 16, datetime.date(2000, int(month), 1).strftime("%b"), 10.5))
    for wd, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        parts.append(caption(24, top + wd * step + 9, name, 10.5))
    for y, way in ((top - 6, -1), (bottom + 3, 1)):
        fine = " ".join("M%.1f %d v%d" % (left + wi * step + 5.5, y, 3 * way) for wi in range(len(weeks)) if wi not in starts)
        strong = " ".join("M%.1f %d v%d" % (left + wi * step + 5.5, y, 6 * way) for wi in starts)
        parts.append('<path d="%s" stroke="#fff" stroke-opacity="0.25" stroke-width="0.8"/>' % fine)
        parts.append('<path d="%s" stroke="#fff" stroke-opacity="0.8"/>' % strong)
    parts.append(
        '<g clip-path="url(#card)"><g class="fly"><path d="M-3 %d L-46 %d H46 L3 %d Z" fill="url(#sweep)"/>'
        '<path d="M-2 %d L-24 %d H24 L2 %d Z" fill="url(#sweep)"/></g></g>' % ((top - 44, bottom, top - 44) * 2)
    )

    # Quiet days are dots. Active days are lit windows that pop as the light passes.
    busiest, spot = 0, None
    halos, cells = [], []
    by_week = []
    for wi, week in enumerate(weeks):
        by_week.append(sum(d["contributionCount"] for d in week["contributionDays"]))
        for d in week["contributionDays"]:
            wd = (datetime.date.fromisoformat(d["date"]).weekday() + 1) % 7  # Sunday first
            x, y = left + wi * step, top + wd * step
            count = d["contributionCount"]
            if not count:
                cells.append('<rect x="%d" y="%d" width="3" height="3" fill="#2c2c2c"/>' % (x + 4, y + 4))
                continue
            if count >= busiest:
                busiest, spot = count, (x, y)
            if d["contributionLevel"] == "FOURTH_QUARTILE":
                halos.append('<circle cx="%.1f" cy="%.1f" r="15" fill="url(#halo)"/>' % (x + cell / 2.0, y + cell / 2.0))
            shade = LEVELS.get(d["contributionLevel"], LEVELS["FIRST_QUARTILE"])
            delay = max(0.0, cycle * flight * (x - 12 - start) / (end - start))
            cells.append(
                '<rect class="day" style="--c:%s;animation-delay:%.2fs" x="%d" y="%d" width="%d" height="%d" fill="%s"/>'
                % (shade, delay, x, y, cell, cell, shade)
            )
    parts += halos + cells
    if spot:  # target lock on the busiest day
        x, y = spot[0] - 4, spot[1] - 4
        parts.append(
            '<path class="lock" d="M%d %d v-5 h5 M%d %d h5 v5 M%d %d v5 h-5 M%d %d h-5 v-5" fill="none" stroke="#fff" stroke-width="1.3"/>'
            % (x, y + 5, x + 14, y, x + 19, y + 14, x + 5, y + 19)
        )

    # Signal: one column per week, up to six blocks high. The square root keeps
    # quiet weeks visible next to a very busy one.
    base, most = bottom + 48, max(by_week) or 1
    off, on = [], []
    for wi, count in enumerate(by_week):
        height = int(math.ceil(6.0 * (count / float(most)) ** 0.5))
        for k in range(6):
            block = "M%d %d h11 v3 h-11 Z" % (left + wi * step, base - 5 * k - 3)
            if k < height:
                on.append(block)
            elif k == 0:
                off.append(block)
    parts.append(caption(24, base, "Wk", 10.5))
    parts.append('<path d="%s" fill="#262626"/>' % " ".join(off))
    parts.append('<path d="%s" fill="#d9d9d9"/>' % " ".join(on))

    ly = base + 16
    lx = right - 5 * step - 40
    parts.append(caption(lx - 36, ly + 9, "Less", 10.5))
    parts.append('<rect x="%d" y="%d" width="3" height="3" fill="#2c2c2c"/>' % (lx + 4, ly + 4))
    for i, key in enumerate(list(LEVELS)[1:], 1):
        parts.append('<rect x="%d" y="%d" width="%d" height="%d" fill="%s"/>' % (lx + i * step, ly, cell, cell, LEVELS[key]))
    parts.append(caption(lx + 5 * step + 6, ly + 9, "More", 10.5))

    parts.append(
        '<g clip-path="url(#card)"><g class="fly"><g transform="translate(0 %d)">'
        '<rect x="-128" y="-2.6" width="92" height="1.3" fill="url(#trail)"/><rect x="-132" y="1.2" width="92" height="1.3" fill="url(#trail)"/>'
        '<g class="bank"><g transform="scale(1.18)">%s</g></g></g></g></g>' % (top - 47, batwing())
    )
    return svg(w, h, "\n".join(parts), "Contribution activity")


def stack_card():
    """The utility belt: a scanner core as the buckle, wired to every tool."""
    # Logo shapes come from Simple Icons (CC0) and are kept in stack.json.
    # Blade has no logo of its own, so its {{ }} is drawn by hand.
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stack.json"), encoding="utf-8") as f:
        tools = json.load(f)
    w, tw, th, gap, top = 824, 236, 36, 8, 58
    half = (len(tools) + 1) // 2
    tall = half * (th + gap) - gap
    h = top + tall + 24
    cx, cy, r = w // 2, top + tall // 2, 84
    beat = 0.9
    cycle = beat * len(tools) + 2
    head, beam = screen(cx, cy, r)
    parts = [
        head,
        "<style>"
        ".lit{opacity:0;animation:lit %.1fs ease-out infinite}@keyframes lit{0%%{opacity:0}2%%,7%%{opacity:1}24%%,100%%{opacity:0}}"
        ".pulse{stroke-dasharray:22 200;stroke-dashoffset:22;animation:pulse %.1fs linear infinite}"
        "@keyframes pulse{0%%{stroke-dashoffset:22}6%%,100%%{stroke-dashoffset:-101}}"
        "@media (prefers-reduced-motion:reduce){.lit,.pulse{animation:none}}"
        "</style>"
        '<defs><linearGradient id="on" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0.22"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0.04"/></linearGradient>'
        '<radialGradient id="aura"><stop offset="0.5" stop-color="#fff" stop-opacity="0.12"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs>' % (cycle, cycle),
        frame(w, h, "Tech stack", bat=False),
        live_note(w, "%d TOOLS" % len(tools)),
        '<circle cx="%d" cy="%d" r="126" fill="url(#aura)"/>' % (cx, cy),
    ]
    # Power goes left, right, left, right down the belt.
    joints = []  # drawn last, on top of the boxes and the ring
    for i, tool in enumerate(tools):
        side, row = (-1, i) if i < half else (1, i - half)
        order = 2 * row + (side > 0)
        x = 24 if side < 0 else w - 24 - tw
        y = top + row * (th + gap)
        if side > 0:  # an odd count leaves this column one short, so centre it
            y += (2 * half - len(tools)) * (th + gap) // 2
        mid = y + th / 2.0
        inner = x + tw if side < 0 else x
        # The wire: off the ring, a short run, a diagonal, then into the tool.
        ry = (mid - cy) * 0.62
        px = cx + side * (r * r - ry * ry) ** 0.5
        wire = "M%.1f %.1f H%.1f L%.1f %.1f H%.1f" % (px, cy + ry, cx + side * (r + 12), inner - side * 14, mid, inner)
        parts.append(
            '<path d="%s" fill="none" stroke="#3a3a3a"/>'
            '<path class="pulse" pathLength="100" style="animation-delay:%.1fs" d="%s" fill="none" stroke="#fff" stroke-width="1.8"/>'
            % (wire, beat * order, wire)
        )
        joints.append(
            '<circle cx="%.1f" cy="%.1f" r="2.4" fill="#fff"/><circle cx="%.1f" cy="%.1f" r="2.4" fill="#a0a0a0"/>'
            % (px, cy + ry, inner, mid)
        )
        box = '<rect x="%d" y="%d" width="%d" height="%d" rx="6"' % (x, y, tw, th)
        parts.append(
            '%s fill="#0c0c0c" stroke="#262626"/>'
            '%s class="lit" style="animation-delay:%.1fs" fill="url(#on)" stroke="#fff" stroke-opacity="0.75"/>'
            '<path d="%s" transform="translate(%d %.1f) scale(0.8)" fill="#fff"/>'
            '<text x="%d" y="%.1f" fill="#ececec" font-family="%s" font-size="12" font-weight="600" letter-spacing="0.8">%s</text>'
            '<text x="%d" y="%.1f" fill="#b4b4b4" font-family="%s" font-size="10" font-weight="600" letter-spacing="0.6" text-anchor="end">%s</text>'
            % (box, box, beat * order + 0.6, tool["path"], x + 14, y + 8.4, x + 46, mid + 4, SANS, escape(tool["name"].upper()),
               x + tw - 14, mid + 3.2, SANS, escape(tool["kind"].upper()))
        )
    # The buckle.
    third = 2 * math.pi * 63 / 3
    parts += [
        '<circle cx="%d" cy="%d" r="%d" fill="%s" stroke="#fff" stroke-opacity="0.5"/>' % (cx, cy, r, PANEL),
        '<path d="%s" stroke="#fff" stroke-opacity="0.28" stroke-width="0.8"/>' % spokes(cx, cy, [a for a in range(0, 360, 6) if a % 30], r - 4, r),
        '<path d="%s" stroke="#fff" stroke-opacity="0.8"/>' % spokes(cx, cy, range(0, 360, 30), r - 7, r),
        beam,
        '<g transform="translate(%d %d)"><circle class="drift" r="63" fill="none" stroke="#fff" stroke-opacity="0.75" '
        'stroke-width="1.6" stroke-dasharray="%.2f %.2f"/></g>' % (cx, cy, third * 0.3, third * 0.7),
        '<circle cx="%d" cy="%d" r="55" fill="%s" stroke="#fff" stroke-opacity="0.3"/>' % (cx, cy, PANEL),
    ]
    for flip in (1, -1):
        parts.append('<path d="%s" transform="translate(%d %d) scale(%.2f 0.72)" fill="#fff"/>' % (SIGNAL, cx, cy, 0.72 * flip))
    parts += joints
    return svg(w, h, "\n".join(parts), "Tech stack: " + ", ".join(t["name"] for t in tools))


def write(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


def main():
    os.makedirs(OUT, exist_ok=True)
    write("banner.svg", banner())
    write("divider.svg", divider())
    write("stack.svg", stack_card())
    user = fetch()
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = [d for wk in weeks for d in wk["contributionDays"]]
    write("stats.svg", stats_card(user, days))
    write("languages.svg", languages_card(user))
    write("activity.svg", activity_card(user, weeks))
    print("Wrote cards to %s" % os.path.normpath(OUT))


if __name__ == "__main__":
    main()
