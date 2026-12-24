"""Build the profile SVGs: banner, stats, languages, activity, and project cards.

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

# Palette: night black and signal gold.
BG = "#0b0c0f"
PANEL = "#0e1014"
BORDER = "#23262d"
TEXT = "#ece9e1"
MUTED = "#8d919a"
GOLD = "#d4a72c"
GOLD_SOFT = "#e3b341"
LEVELS = {
    "NONE": "#16191e",
    "FIRST_QUARTILE": "#3d3114",
    "SECOND_QUARTILE": "#6e5518",
    "THIRD_QUARTILE": "#a8801f",
    "FOURTH_QUARTILE": "#e3b341",
}
SANS = "'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
SERIF = "Georgia, 'Times New Roman', serif"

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

PROJECTS = [
    {
        "file": "project-aegis.svg",
        "name": "AEGIS",
        "lines": [
            "A Claude skill that builds security into websites",
            "while Claude writes the code, then proves it with scanners.",
        ],
        "meta": "Python  \u00b7  13 stacks  \u00b7  OWASP Top 10:2025",
    },
    {
        "file": "project-kairos.svg",
        "name": "KAIROS TERMINAL",
        "lines": [
            "A personal crypto analyst dashboard. Makes calls,",
            "explains them, and paper-trades them. No real money.",
        ],
        "meta": "TypeScript  \u00b7  Next.js  \u00b7  Paper trading only",
    },
]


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


def frame(width, height, title):
    return (
        '<rect x="0.5" y="0.5" width="%d" height="%d" rx="10" fill="%s" stroke="%s"/>'
        '<text x="24" y="36" fill="%s" font-family="%s" font-size="12" '
        'letter-spacing="3" font-weight="600">%s</text>'
        '<line x1="24" y1="48" x2="60" y2="48" stroke="%s" stroke-width="1.5"/>'
        % (width - 1, height - 1, PANEL, BORDER, GOLD, SANS, escape(title.upper()), GOLD)
    )


# ---------------------------------------------------------------- banner

BAT = (
    "M0 0 C3 -3 7 -4 10 -1 C11 -3 12 -3 13 -1 C16 -4 20 -3 23 0 "
    "C20 -1 18 1 17 3 C15 1 13 2 11.5 4 C10 2 8 1 6 3 C5 1 3 -1 0 0 Z"
)


def banner():
    w, h = 1200, 300
    rnd = random.Random(1717)
    parts = [
        "<defs>"
        '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#06070a"/><stop offset="1" stop-color="#111318"/>'
        "</linearGradient>"
        '<radialGradient id="glow"><stop offset="0" stop-color="#f3ecd6" stop-opacity="0.22"/>'
        '<stop offset="1" stop-color="#f3ecd6" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="beam" x1="0" y1="1" x2="0" y2="0">'
        '<stop offset="0" stop-color="%s" stop-opacity="0.22"/>'
        '<stop offset="1" stop-color="%s" stop-opacity="0"/></linearGradient>'
        "</defs>" % (GOLD, GOLD),
        "<style>"
        ".beam{transform-origin:905px 300px;animation:sweep 14s ease-in-out infinite}"
        "@keyframes sweep{0%,100%{transform:rotate(-14deg)}50%{transform:rotate(12deg)}}"
        ".lit{animation:lit 6s ease-in-out infinite}"
        "@keyframes lit{0%,100%{opacity:.55}50%{opacity:.15}}"
        "</style>",
        '<rect width="%d" height="%d" fill="url(#sky)"/>' % (w, h),
    ]
    for _ in range(70):
        x, y = rnd.uniform(0, w), rnd.uniform(0, 170)
        parts.append(
            '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#cfd3dc" opacity="%.2f"/>'
            % (x, y, rnd.uniform(0.4, 1.1), rnd.uniform(0.15, 0.55))
        )
    parts.append('<circle cx="1030" cy="88" r="130" fill="url(#glow)"/>')
    parts.append('<circle cx="1030" cy="88" r="36" fill="#ebe5d2" opacity="0.92"/>')
    parts.append('<path class="beam" d="M897 300 L835 -20 L975 -20 L913 300 Z" fill="url(#beam)"/>')
    # Bats: one across the moon, two far away.
    parts.append('<path d="%s" transform="translate(1016 84) scale(1.3)" fill="#0b0c0f"/>' % BAT)
    parts.append('<path d="%s" transform="translate(930 52) scale(0.6)" fill="#2a2d34"/>' % BAT)
    parts.append('<path d="%s" transform="translate(1098 132) scale(0.5)" fill="#2a2d34"/>' % BAT)

    # Skyline: low under the text on the left, taller on the right.
    x = 0
    lit = 0
    while x < w:
        bw = rnd.randint(26, 64)
        top = 92 if x < 720 else 165
        bh = rnd.randint(36, top)
        y = h - bh
        parts.append('<rect x="%d" y="%d" width="%d" height="%d" fill="#050608"/>' % (x, y, bw, bh))
        if rnd.random() < 0.25:
            parts.append(
                '<rect x="%d" y="%d" width="2" height="%d" fill="#050608"/>'
                % (x + bw // 2, y - rnd.randint(8, 22), 22)
            )
        for wy in range(y + 8, h - 6, 10):
            for wx in range(x + 5, x + bw - 5, 8):
                if rnd.random() < 0.06:
                    cls = ' class="lit"' if lit % 9 == 0 else ""
                    lit += 1
                    parts.append(
                        '<rect%s x="%d" y="%d" width="3" height="4" fill="%s" opacity="%.2f"/>'
                        % (cls, wx, wy, GOLD, rnd.uniform(0.25, 0.6))
                    )
        x += bw + rnd.randint(0, 4)

    # Text.
    parts.append(
        '<text x="80" y="128" fill="%s" font-family="%s" font-size="62" '
        'letter-spacing="16">WILIAN</text>' % (TEXT, SERIF)
    )
    parts.append('<line x1="83" y1="150" x2="240" y2="150" stroke="%s" stroke-width="1.5"/>' % GOLD)
    parts.append(
        '<text x="82" y="180" fill="%s" font-family="%s" font-size="13" letter-spacing="4">'
        "WEB DEVELOPER  \u00b7  SECURITY-MINDED  \u00b7  JAKARTA</text>" % (MUTED, SANS)
    )
    # Thin frame with gold corners.
    parts.append('<rect x="14.5" y="14.5" width="%d" height="%d" fill="none" stroke="#1c1f25"/>' % (w - 29, h - 29))
    for cx, cy, dx, dy in ((14, 14, 1, 1), (w - 14, 14, -1, 1), (14, h - 14, 1, -1), (w - 14, h - 14, -1, -1)):
        parts.append(
            '<path d="M%d %d L%d %d M%d %d L%d %d" stroke="%s" stroke-width="1.5"/>'
            % (cx, cy, cx + 22 * dx, cy, cx, cy, cx, cy + 22 * dy, GOLD)
        )
    return svg(w, h, "\n".join(parts), "Wilian, web developer in Jakarta")


def divider():
    w, h = 900, 24
    inner = (
        '<line x1="0" y1="12" x2="430" y2="12" stroke="#2a2d34"/>'
        '<path d="M450 5 L457 12 L450 19 L443 12 Z" fill="none" stroke="%s"/>'
        '<line x1="470" y1="12" x2="900" y2="12" stroke="#2a2d34"/>' % GOLD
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
    items = [
        ("Contributions, last year", c["contributionCalendar"]["totalContributions"]),
        ("Commits", c["totalCommitContributions"] + c["restrictedContributionsCount"]),
        ("Active days, last year", sum(1 for d in days if d["contributionCount"])),
        ("Public repositories", len(repos)),
        ("Current streak", "%d days" % current),
        ("Longest streak", "%d days" % longest),
    ]
    w, h = 495, 195
    parts = [frame(w, h, "Overview")]
    for i, (label, value) in enumerate(items):
        col, row = i % 2, i // 2
        x = 24 + col * 236
        y = 88 + row * 38
        parts.append('<rect x="%d" y="%d" width="4" height="4" fill="%s"/>' % (x, y - 8, GOLD))
        parts.append(
            '<text x="%d" y="%d" fill="%s" font-family="%s" font-size="12">%s</text>'
            % (x + 12, y - 2, MUTED, SANS, escape(label))
        )
        parts.append(
            '<text x="%d" y="%d" fill="%s" font-family="%s" font-size="17" font-weight="600">%s</text>'
            % (x + 12, y + 18, TEXT, SANS, escape(str(value)))
        )
    return svg(w, h, "\n".join(parts), "GitHub overview")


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
    shades = [GOLD_SOFT, "#c9992a", "#a8801f", "#86661b", "#6e5518"]
    track = 300
    for i, (name, size) in enumerate(top):
        y = 76 + i * 24
        pct = 100.0 * size / total
        parts.append(
            '<text x="24" y="%d" fill="%s" font-family="%s" font-size="12">%s</text>'
            % (y + 4, TEXT, SANS, escape(name))
        )
        parts.append('<rect x="130" y="%d" width="%d" height="6" rx="3" fill="#1b1e24"/>' % (y - 3, track))
        parts.append(
            '<rect x="130" y="%d" width="%.1f" height="6" rx="3" fill="%s"/>'
            % (y - 3, max(6.0, track * pct / 100.0), shades[i])
        )
        parts.append(
            '<text x="%d" y="%d" fill="%s" font-family="%s" font-size="12" text-anchor="end">%.1f%%</text>'
            % (w - 24, y + 4, MUTED, SANS, pct)
        )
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
                '<rect x="%d" y="%d" width="%d" height="%d" rx="2" fill="%s"><title>%s: %d</title></rect>'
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
        parts.append('<rect x="%d" y="%d" width="%d" height="%d" rx="2" fill="%s"/>' % (lx + i * step, ly, cell, cell, LEVELS[key]))
    parts.append(
        '<text x="%d" y="%d" fill="%s" font-family="%s" font-size="10">More</text>'
        % (lx + 5 * step + 4, ly + 9, MUTED, SANS)
    )
    updated = datetime.date.today().isoformat()
    parts.append(
        '<text x="24" y="%d" fill="#5c6069" font-family="%s" font-size="10">Updated %s</text>'
        % (ly + 9, SANS, updated)
    )
    return svg(w, h, "\n".join(parts), "Contribution activity")


def project_card(p):
    w, h = 495, 130
    parts = [
        '<rect x="0.5" y="0.5" width="%d" height="%d" rx="10" fill="%s" stroke="%s"/>' % (w - 1, h - 1, PANEL, BORDER),
        '<rect x="0" y="22" width="3" height="26" fill="%s"/>' % GOLD,
        '<text x="24" y="42" fill="%s" font-family="%s" font-size="18" letter-spacing="4">%s</text>'
        % (TEXT, SERIF, escape(p["name"])),
    ]
    for i, line in enumerate(p["lines"]):
        parts.append(
            '<text x="24" y="%d" fill="%s" font-family="%s" font-size="12.5">%s</text>'
            % (70 + i * 18, MUTED, SANS, escape(line))
        )
    parts.append(
        '<text x="24" y="112" fill="%s" font-family="%s" font-size="11" letter-spacing="1">%s</text>'
        % (GOLD, SANS, escape(p["meta"]))
    )
    return svg(w, h, "\n".join(parts), p["name"])


def write(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


def main():
    os.makedirs(OUT, exist_ok=True)
    write("banner.svg", banner())
    write("divider.svg", divider())
    for p in PROJECTS:
        write(p["file"], project_card(p))
    user = fetch()
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = [d for wk in weeks for d in wk["contributionDays"]]
    write("stats.svg", stats_card(user, days))
    write("languages.svg", languages_card(user))
    write("activity.svg", activity_card(user, weeks))
    print("Wrote cards to %s" % os.path.normpath(OUT))


if __name__ == "__main__":
    main()
