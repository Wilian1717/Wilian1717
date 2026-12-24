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
LIGHT = "'Segoe UI Light', 'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"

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
        'letter-spacing="4" font-weight="600">%s</text>'
        % (width - 1, height - 1, PANEL, BORDER, corners(width, height, 0.5, 12),
           BAT, ACCENT, ACCENT, SANS, escape(title.upper()))
    )


# ---------------------------------------------------------------- banner

# A cloaked watcher; the origin is the point where the cape meets the roof.
WATCHER = (
    "M-7 -64 L-5.5 -76 L-2.5 -69 H2.5 L5.5 -76 L7 -64 C7 -60 6 -57 5 -55 "
    "C13 -53 18 -48 19 -40 C21 -26 25 -12 34 0 C28 -3 24 -2 20 2 C15 -2 10 -2 6 2 "
    "C2 -2 -3 -2 -7 2 C-11 -2 -16 -2 -21 2 C-20 -14 -20 -28 -18 -40 "
    "C-17 -48 -12 -53 -5 -55 C-6 -57 -7 -60 -7 -64 Z"
)


def banner():
    w, h = 1200, 300
    rnd = random.Random(39)
    mx, my, mr = 930, 150, 128
    parts = [
        "<defs>"
        '<radialGradient id="glow"><stop offset="0.4" stop-color="#fff" stop-opacity="0.26"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="moon" cx="0.42" cy="0.36" r="0.7"><stop offset="0" stop-color="#fff"/>'
        '<stop offset="0.7" stop-color="#e4e4e4"/><stop offset="1" stop-color="#b4b4b4"/></radialGradient>'
        '<linearGradient id="far" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a2a2a"/>'
        '<stop offset="1" stop-color="#0c0c0c"/></linearGradient>'
        '<clipPath id="view"><rect width="1200" height="300"/></clipPath>'
        "</defs>"
        "<style>"
        ".rain{animation:rain 1.6s linear infinite}"
        "@keyframes rain{to{transform:translate(-60px,300px)}}"
        ".fly{animation:fly 7s ease-in-out infinite}"
        "@keyframes fly{50%{transform:translate(-8px,-6px)}}"
        "@media (prefers-reduced-motion:reduce){.rain,.fly{animation:none}}"
        "</style>",
        '<g clip-path="url(#view)"><rect width="1200" height="300" fill="#000"/>',
        '<circle cx="%d" cy="%d" r="300" fill="url(#glow)"/>' % (mx, my),
        '<circle cx="%d" cy="%d" r="%d" fill="url(#moon)"/>' % (mx, my, mr),
    ]
    for dx, dy, r in ((-58, -42, 24), (-20, -72, 13), (48, -54, 30), (70, 8, 17), (-76, 18, 15), (6, -14, 10)):
        parts.append('<circle cx="%d" cy="%d" r="%d" fill="#9a9a9a" opacity="0.2"/>' % (mx + dx, my + dy, r))

    # Two rows of rooftops: a grey one far away, a black one in front.
    for fill, low, high, spire in (("url(#far)", 30, 84, 0.3), ("#000", 14, 52, 0.45)):
        x = -10
        while x < w:
            bw = rnd.randint(26, 58)
            y = h - rnd.randint(low, high if x > 560 else high * 2 // 3)
            d = "M%d 300 V%d" % (x, y)
            if rnd.random() < spire:
                d += " L%d %d L%d %d" % (x + bw // 2, y - rnd.randint(14, 28), x + bw, y)
            else:
                d += " H%d" % (x + bw)
            parts.append('<path d="%s V300 Z" fill="%s"/>' % (d, fill))
            x += bw + rnd.randint(-2, 5)

    # The tower in front of the moon, with the watcher on top.
    parts.append('<path d="M888 300 V236 H880 V226 H972 V236 H964 V300 Z" fill="#000"/>')
    parts.append('<path d="%s" transform="translate(922 226) scale(1.15)" fill="#000"/>' % WATCHER)

    # Bats leave the moon and fade towards the name.
    for x, y, scale, shade in (
        (984, 92, 1.7, "#000"), (872, 74, 1.3, "#000"), (840, 128, 1.0, "#000"),
        (762, 62, 1.5, "#e0e0e0"), (716, 112, 1.0, "#a8a8a8"), (668, 50, 0.9, "#8a8a8a"),
        (622, 92, 0.7, "#666"), (574, 56, 0.5, "#4a4a4a"),
    ):
        parts.append(
            '<g class="fly" style="animation-delay:-%.1fs"><path d="%s" '
            'transform="translate(%d %d) rotate(-8) scale(%.1f)" fill="%s"/></g>'
            % (rnd.uniform(0, 7), BAT, x, y, scale, shade)
        )

    # Rain: two copies stacked so the loop has no gap.
    drops = []
    for _ in range(60):
        x, y, n = rnd.randint(0, w + 60), rnd.randint(0, 299), rnd.randint(8, 18)
        for k in (0, 1):
            drops.append("M%.1f %d l%.1f %d" % (x + 60 * k, y - 300 * k, -n / 5.0, n))
    parts.append('<path class="rain" d="%s" stroke="#fff" stroke-width="0.7" opacity="0.2"/>' % " ".join(drops))

    parts.append(
        '<text x="78" y="140" fill="%s" font-family="%s" font-size="68" font-weight="300" '
        'letter-spacing="24">WILIAN</text>' % (TEXT, LIGHT)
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
    items = [
        ("Contributions", c["contributionCalendar"]["totalContributions"], ""),
        ("Commits", c["totalCommitContributions"] + c["restrictedContributionsCount"], ""),
        ("Active days", sum(1 for d in days if d["contributionCount"]), ""),
        ("Current streak", current, "day" if current == 1 else "days"),
        ("Longest streak", longest, "day" if longest == 1 else "days"),
        ("Public repos", len(repos), ""),
    ]
    w, h = 495, 195
    parts = [frame(w, h, "At a glance")]
    parts.append(
        '<text x="%d" y="36" fill="%s" font-family="%s" font-size="11" text-anchor="end">Last 12 months</text>'
        % (w - 24, MUTED, SANS)
    )
    parts.append('<line x1="24" y1="123" x2="%d" y2="123" stroke="%s"/>' % (w - 24, BORDER))
    for i, (label, value, unit) in enumerate(items):
        x = 24 + (i % 3) * 156
        y = 92 + (i // 3) * 66
        if i % 3:
            parts.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s"/>' % (x - 16, y - 22, x - 16, y + 18, BORDER))
        suffix = ""
        if unit:
            suffix = '<tspan dx="6" fill="%s" font-family="%s" font-size="12">%s</tspan>' % (MUTED, SANS, unit)
        parts.append(
            '<text x="%d" y="%d" fill="%s" font-family="%s" font-size="30" font-weight="300">%s%s</text>'
            % (x, y, TEXT, LIGHT, escape(str(value)), suffix)
        )
        parts.append(
            '<text x="%d" y="%d" fill="%s" font-family="%s" font-size="10" letter-spacing="1.2">%s</text>'
            % (x, y + 18, MUTED, SANS, escape(label.upper()))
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
    shades = ["#ffffff", "#cfcfcf", "#a0a0a0", "#777777", "#555555"]
    track = 300
    for i, (name, size) in enumerate(top):
        y = 76 + i * 24
        pct = 100.0 * size / total
        parts.append(
            '<text x="24" y="%d" fill="%s" font-family="%s" font-size="12">%s</text>'
            % (y + 4, TEXT, SANS, escape(name))
        )
        parts.append('<rect x="130" y="%d" width="%d" height="3" fill="#1e1e1e"/>' % (y - 1, track))
        parts.append(
            '<rect x="130" y="%d" width="%.1f" height="3" fill="%s"/>'
            % (y - 1, max(6.0, track * pct / 100.0), shades[i])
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
