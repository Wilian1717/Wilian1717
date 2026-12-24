"""Build the profile SVGs: banner, stats, languages, and activity cards.

Python 3 standard library only. Reads public data from the GitHub GraphQL API.
Run locally:   GH_TOKEN=$(gh auth token) python scripts/build_cards.py
In Actions:    the workflow passes GITHUB_TOKEN.
"""
import datetime
import json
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
MUTED = "#8f8f8f"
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


def corners(width, height, inset, size):
    out = []
    a, b, c = inset, width - inset, height - inset
    for cx, cy, dx, dy in ((a, a, 1, 1), (b, a, -1, 1), (a, c, 1, -1), (b, c, -1, -1)):
        out.append(
            '<path d="M%.1f %.1f H%.1f M%.1f %.1f V%.1f" stroke="%s"/>'
            % (cx, cy, cx + size * dx, cx, cy, cy + size * dy, ACCENT)
        )
    return "".join(out)


def frame(width, height, title):
    return (
        '<rect x="0.5" y="0.5" width="%d" height="%d" fill="%s" stroke="%s"/>%s'
        '<path d="%s" transform="translate(24 32)" fill="%s"/>'
        '<text x="56" y="36" fill="%s" font-family="%s" font-size="12" '
        'letter-spacing="3" font-weight="600">%s</text>'
        % (width - 1, height - 1, PANEL, BORDER, corners(width, height, 0.5, 12),
           BAT, ACCENT, ACCENT, SANS, escape(title.upper()))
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
        '<clipPath id="view"><rect width="1200" height="300"/></clipPath>'
        "</defs>"
        "<style>"
        ".rain{animation:rain 1.6s linear infinite}"
        "@keyframes rain{to{transform:translate(-60px,300px)}}"
        ".on{animation:on 9s ease-in-out infinite}"
        "@keyframes on{0%%,100%%{opacity:1}46%%{opacity:.86}50%%{opacity:.72}53%%{opacity:.92}}"
        "@media (prefers-reduced-motion:reduce){.rain,.on{animation:none}}"
        "</style>" % (lx, ly, sx, sy),
        '<g clip-path="url(#view)"><rect width="1200" height="300" fill="#000"/>',
        '<circle cx="%d" cy="%d" r="300" fill="url(#glow)"/>' % (sx, sy),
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

    clouds(30, 170, 46, "light")
    clouds(14, 190, 50, "dark")
    towers("url(#far)", 40, 108, False)
    parts.append('<g class="on">')
    for near, far, opacity in ((6, sr - 1, 0.5), (5, sr * 0.86, 0.3), (4, sr * 0.68, 0.3), (3, sr * 0.45, 0.3)):
        parts.append(beam(near, far, opacity))
    parts.append('<circle cx="%d" cy="%d" r="%d" fill="url(#disc)"/>' % (sx, sy, sr))
    for flip in (1, -1):
        parts.append('<path d="%s" transform="translate(%d %d) scale(%.2f 1.14)" fill="#000"/>'
                     % (SIGNAL, sx, sy, 1.14 * flip))
    parts.append("</g>")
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
        '<circle cx="%d" cy="%d" r="46" fill="url(#light)"/>'
        '<g transform="translate(%d %d) rotate(%.1f) scale(0.55)"><path d="M-20 -7 C-24 -4 -24 4 -20 7 L0 11 V-11 Z" fill="#000" stroke="#555" stroke-width="0.8"/>'
        '<ellipse cx="0" cy="0" rx="3.4" ry="11" fill="#fff"/></g>' % (lx, ly, lx, ly, angle)
    )

    # Rain: two copies stacked so the loop has no gap.
    drops = []
    for _ in range(70):
        x, y, n = rnd.randint(0, w + 60), rnd.randint(0, 299), rnd.randint(10, 24)
        for k in (0, 1):
            drops.append("M%.1f %d l%.1f %d" % (x + 60 * k, y - 300 * k, -n / 5.0, n))
    parts.append('<path class="rain" d="%s" stroke="#fff" stroke-width="0.6" opacity="0.18"/>' % " ".join(drops))

    parts.append(
        '<text x="78" y="140" fill="%s" font-family="%s" font-size="62" '
        'letter-spacing="16">WILIAN</text>' % (TEXT, SERIF)
    )
    parts.append('<path d="M82 166 H200 M242 166 H360" stroke="#777"/>')
    parts.append('<path d="%s" transform="translate(208 165) scale(1.13)" fill="%s"/>' % (BAT, ACCENT))
    parts.append(
        '<text x="82" y="198" fill="#b5b5b5" font-family="%s" font-size="13" letter-spacing="4">'
        "FULL-STACK DEVELOPER  \u00b7  SECURE BY DESIGN</text>" % SANS
    )
    parts.append('</g><rect x="0.5" y="0.5" width="1199" height="299" fill="none" stroke="%s"/>' % BORDER)
    parts.append(corners(w, h, 0.5, 26))
    return svg(w, h, "\n".join(parts), "Wilian, full-stack developer")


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


def stats_card(user, days):
    c = user["contributionsCollection"]
    repos = [r for r in user["repositories"]["nodes"] if not r["isFork"]]
    current, longest = streaks(days)
    total = c["contributionCalendar"]["totalContributions"]
    items = [
        ("Commits", c["totalCommitContributions"] + c["restrictedContributionsCount"], ""),
        ("Active days", sum(1 for d in days if d["contributionCount"]), ""),
        ("Streak (best %d)" % longest, current, "day" if current == 1 else "days"),
        ("Public repos", len(repos), ""),
    ]
    w, h = 495, 195
    parts = [
        '<defs><radialGradient id="m" cx="0.42" cy="0.36" r="0.7"><stop offset="0" stop-color="#fff"/>'
        '<stop offset="0.7" stop-color="#e4e4e4"/><stop offset="1" stop-color="#b4b4b4"/></radialGradient>'
        '<radialGradient id="g"><stop offset="0.6" stop-color="#fff" stop-opacity="0.22"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs>'
        "<style>.glow{animation:glow 6s ease-in-out infinite}@keyframes glow{50%{opacity:.45}}"
        "@media (prefers-reduced-motion:reduce){.glow{animation:none}}</style>",
        frame(w, h, "At a glance"),
        '<text x="%d" y="36" fill="%s" font-family="%s" font-size="10" letter-spacing="1.2" text-anchor="end">LAST 12 MONTHS</text>'
        % (w - 24, MUTED, SANS),
        # The moon carries the main number.
        '<circle class="glow" cx="88" cy="118" r="74" fill="url(#g)"/><circle cx="88" cy="118" r="56" fill="url(#m)"/>',
        '<circle cx="62" cy="92" r="10" fill="#9a9a9a" opacity="0.2"/>'
        '<circle cx="118" cy="90" r="7" fill="#9a9a9a" opacity="0.2"/>'
        '<circle cx="104" cy="161" r="7" fill="#9a9a9a" opacity="0.2"/>',
        '<path d="%s" transform="translate(76 79) rotate(-8)" fill="#000"/>' % BAT,
        '<path d="%s" transform="translate(140 76) rotate(-8) scale(0.7)" fill="#d0d0d0"/>' % BAT,
        '<text x="88" y="123" fill="#000" font-family="%s" font-size="36" text-anchor="middle">%s</text>'
        % (SERIF, total),
        '<text x="88" y="147" fill="#333" font-family="%s" font-size="8.5" font-weight="600" '
        'letter-spacing="1" text-anchor="middle">CONTRIBUTIONS</text>' % SANS,
    ]
    for i, (label, value, unit) in enumerate(items):
        x = 200 + (i % 2) * 146
        y = 96 + (i // 2) * 56
        suffix = ""
        if unit:
            suffix = '<tspan dx="5" fill="%s" font-size="10.5" font-weight="400" letter-spacing="1.2">%s</tspan>' % (MUTED, unit.upper())
        parts.append(
            '<text x="%d" y="%d" fill="%s" font-family="%s" font-size="26" font-weight="600">%s%s</text>'
            % (x, y, TEXT, SANS, value, suffix)
        )
        parts.append(caption(x, y + 18, label))
    return svg(w, h, "\n".join(parts), "GitHub overview")


def caption(x, y, text, size=10.5):
    return '<text x="%d" y="%d" fill="%s" font-family="%s" font-size="%s" letter-spacing="1.2">%s</text>' % (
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
    parts = [frame(w, h, "Languages")]
    rest = total - sum(size for _, size in top)
    if rest / total >= 0.0005:
        top.append(("Other", rest))
    shades = ["#ffffff", "#b8b8b8", "#858585", "#5e5e5e", "#444444", "#2e2e2e"]
    # One bar split by share, then small, quiet figures below it.
    gap, least = 3, 4
    room = w - 48 - gap * (len(top) - 1) - least * len(top)
    bar = 24.0
    for i, (name, size) in enumerate(top):
        width = least + room * size / total
        parts.append('<rect x="%.1f" y="62" width="%.1f" height="3" fill="%s"/>' % (bar, width, shades[i]))
        bar += width + gap
        x = 24 + (i % 3) * 156
        y = 96 + (i // 3) * 56
        parts.append(
            '<text x="%d" y="%d" fill="%s" font-family="%s" font-size="17">%.1f'
            '<tspan dx="2" fill="%s" font-size="11">%%</tspan></text>'
            % (x, y, TEXT, SANS, 100.0 * size / total, MUTED)
        )
        parts.append('<rect x="%d" y="%d" width="5" height="5" fill="%s"/>' % (x, y + 12, shades[i]))
        parts.append(caption(x + 12, y + 18, name if len(name) <= 14 else name[:13] + "\u2026", 9.5))
    return svg(w, h, "\n".join(parts), "Most used languages")


def activity_card(user, weeks):
    total = user["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    cell, gap = 11, 3
    step = cell + gap
    left, top = 54, 78
    w = left + len(weeks) * step + 30
    h = top + 7 * step + 44
    parts = [frame(w, h, "Activity")]
    parts.append(
        '<text x="%d" y="36" fill="%s" font-family="%s" font-size="12" text-anchor="end">'
        "%d contributions in the last year</text>" % (w - 24, MUTED, SANS, total)
    )
    labels = []
    last_month = None
    for wi, week in enumerate(weeks):
        days = week["contributionDays"]
        if days and days[0]["date"][5:7] != last_month:
            last_month = days[0]["date"][5:7]
            if labels and wi - labels[-1][0] < 3:
                labels.pop()  # too close to the next month: keep the later one
            if wi < len(weeks) - 2:
                labels.append((wi, last_month))
    for wi, month in labels:
        name = datetime.date(2000, int(month), 1).strftime("%b")
        parts.append(
            '<text x="%d" y="%d" fill="%s" font-family="%s" font-size="10">%s</text>'
            % (left + wi * step, top - 8, MUTED, SANS, name)
        )
    for wi, week in enumerate(weeks):
        days = week["contributionDays"]
        for d in days:
            wd = (datetime.date.fromisoformat(d["date"]).weekday() + 1) % 7  # Sunday first
            parts.append(
                '<rect x="%d" y="%d" width="%d" height="%d" fill="%s"><title>%s: %d</title></rect>'
                % (left + wi * step, top + wd * step, cell, cell,
                   LEVELS.get(d["contributionLevel"], LEVELS["NONE"]), d["date"], d["contributionCount"])
            )
    for wd, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        parts.append(
            '<text x="24" y="%d" fill="%s" font-family="%s" font-size="10">%s</text>'
            % (top + wd * step + 9, MUTED, SANS, name)
        )
    ly = top + 7 * step + 20
    lx = w - 24 - 5 * step - 34
    parts.append(
        '<text x="%d" y="%d" fill="%s" font-family="%s" font-size="10" text-anchor="end">Less</text>'
        % (lx - 6, ly + 9, MUTED, SANS)
    )
    for i, key in enumerate(LEVELS):
        parts.append('<rect x="%d" y="%d" width="%d" height="%d" fill="%s"/>' % (lx + i * step, ly, cell, cell, LEVELS[key]))
    parts.append(
        '<text x="%d" y="%d" fill="%s" font-family="%s" font-size="10">More</text>'
        % (lx + 5 * step + 4, ly + 9, MUTED, SANS)
    )
    updated = datetime.date.today().isoformat()
    parts.append(
        '<text x="24" y="%d" fill="#6a6a6a" font-family="%s" font-size="10">Updated %s</text>'
        % (ly + 9, SANS, updated)
    )
    return svg(w, h, "\n".join(parts), "Contribution activity")


def write(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


def main():
    os.makedirs(OUT, exist_ok=True)
    write("banner.svg", banner())
    write("divider.svg", divider())
    user = fetch()
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = [d for wk in weeks for d in wk["contributionDays"]]
    write("stats.svg", stats_card(user, days))
    write("languages.svg", languages_card(user))
    write("activity.svg", activity_card(user, weeks))
    print("Wrote cards to %s" % os.path.normpath(OUT))


if __name__ == "__main__":
    main()
