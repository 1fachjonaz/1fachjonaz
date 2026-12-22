"""Renders the anime-styled GitHub activity card from real GitHub data.

Runs in GitHub Actions (see .github/workflows/stats.yml) with the built-in
GITHUB_TOKEN, so no third-party stats service is involved and nothing can
rate-limit or break the cards. Output: assets/generated/stats{,-mobile}.svg

    GITHUB_TOKEN=... python scripts/generate_stats.py           # live data
    python scripts/generate_stats.py --fixture data.json        # local test
    python scripts/generate_stats.py --placeholder              # before first sync
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import random
import urllib.request

from scenery import milky_way, poly_ridge, radial, ridge_path, torii, vgrad
from theme import GOLD, MIST, ROOT, sparkle, svg_open, text_path, write

USER = os.environ.get("GH_USER", "1fachjonaz")
OUT = ROOT / "assets" / "generated"

QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    followers { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false) {
      totalCount
      nodes {
        name stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } }
      }
    }
    contributionsCollection {
      totalCommitContributions totalPullRequestContributions totalIssueContributions
      restrictedContributionsCount
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
    }
  }
}
"""


def fetch(token: str) -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "profile-stats"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors"):
        raise SystemExit(f"GraphQL error: {body['errors']}")
    return body["data"]["user"]


def summarize(u: dict) -> dict:
    repos = u["repositories"]["nodes"]
    langs: dict[str, list] = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            langs.setdefault(n, [0, e["node"]["color"] or MIST])[0] += e["size"]
    total_bytes = sum(v[0] for v in langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1][0])
    lang_list = [(n, v[1], v[0] / total_bytes) for n, v in top[:6]]
    rest = sum(v[0] for _, v in top[6:]) / total_bytes
    if rest > 0.001:
        lang_list.append(("Other", "#5b6380", rest))

    cc = u["contributionsCollection"]
    days = [d for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    counts = [d["contributionCount"] for d in days]
    # streaks (within the calendar window GitHub returns: the last 12 months)
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    current = 0
    i = len(counts) - 1
    if i >= 0 and counts[i] == 0:
        i -= 1  # today may simply not have a contribution yet
    while i >= 0 and counts[i]:
        current += 1
        i -= 1
    return {
        "repos": u["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in repos),
        "followers": u["followers"]["totalCount"],
        "commits": cc["totalCommitContributions"],
        "prs": cc["totalPullRequestContributions"],
        "issues": cc["totalIssueContributions"],
        "contributions": cc["contributionCalendar"]["totalContributions"],
        "private": cc["restrictedContributionsCount"],
        "langs": lang_list,
        "weeks": [[d["contributionCount"] for d in w["contributionDays"]] for w in cc["contributionCalendar"]["weeks"]],
        "first_day": days[0]["date"] if days else None,
        "current": current,
        "longest": longest,
        "updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    }


# ------------------------------------------------------------------- card ----

def _fmt(n) -> str:
    if n is None:
        return "–"
    return f"{n / 1000:.1f}k" if n >= 10000 else f"{n:,}"


TILES = [("contributions", "CONTRIBUTIONS", "past 12 months"), ("commits", "COMMITS", "past 12 months"), ("current", "CURRENT STREAK", "days"),
         ("longest", "LONGEST STREAK", "days, past 12 months"), ("repos", "PUBLIC REPOS", "owned"), ("stars", "STARS", "all repos")]
# contributions per day -> star colour, radius
LEVELS = {1: ("#aeb8ff", 3.4), 2: ("#cfc2ff", 4.4), 3: ("#ffe9c2", 5.4), 4: ("#ffd27d", 6.8)}


def sky_card(d: dict | None, mobile: bool = False) -> str:
    """One night sky: numbers on top, the year as a constellation, languages on the horizon."""
    W, H = (640, 1010) if mobile else (1200, 620)
    m = 34 if mobile else 56
    rng = random.Random("sky")
    css = "@keyframes pulse{0%,100%{opacity:.35}50%{opacity:.9}}.pulse{animation:pulse 3.6s ease-in-out infinite}" \
          "@keyframes link{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}.link{stroke-dasharray:1;animation:link 3.2s ease-out .4s both}"
    desc = f"{d['contributions']} contributions, {d['commits']} commits, longest streak {d['longest']} days, {d['repos']} public repos" if d else "waiting for first sync"
    s = [svg_open(W, H, f"GitHub activity of {USER}: {desc}", css), "<defs>",
         vgrad("sk", (0, "#070a18"), (.5, "#121540"), (.72, "#2c2560"), (1, "#5a3d78")), radial("st", "#fff1cf", .75, .3, .25),
         f'<clipPath id="card"><rect width="{W}" height="{H}" rx="24"/></clipPath></defs><g clip-path="url(#card)"><rect width="{W}" height="{H}" fill="url(#sk)"/>']

    # numbers
    cols = 3 if mobile else 6
    cw = (W - 2 * m) / cols
    top = 84
    for i, (key, label, sub) in enumerate(TILES):
        x, y = m + (i % cols) * cw, top + (i // cols) * 128
        s.append(text_path(_fmt(d[key] if d else None), x, y, 60, "serif", GOLD if key == "current" and d and d[key] else "#fffaf0")[0])
        s.append(text_path(label, x + 2, y + 28, 12.5, "sans600", "#d5d9f2", ls=1.4)[0])
        s.append(text_path(sub, x + 2, y + 47, 13, "sans", "#9aa3cc")[0])

    # constellation of the year
    weeks = (d["weeks"] if d else [[0] * 7 for _ in range(53)])[-53:]
    gy = 372 if mobile else 206
    ch = 25 if mobile else 25
    cell = (W - 2 * m) / len(weeks)
    s.append(milky_way(rng, -40, gy + 7 * ch, W + 40, gy - 20, 110, n=260))
    if d and d["first_day"]:
        start = dt.date.fromisoformat(d["first_day"]) + dt.timedelta(days=7 * (len(d["weeks"]) - len(weeks)))
        last = -9
        for wi in range(len(weeks)):
            day = start + dt.timedelta(days=7 * wi)
            step = 8 if mobile else 3
            if day.day <= 7 and wi - last >= step and wi < len(weeks) - 2:
                last = wi
                s.append(text_path(day.strftime("%b").upper(), m + wi * cell, gy - 14, 12.5, "sans600", "#9aa3cc", ls=1.6)[0])
    flat = sorted(c for w in weeks for c in w if c)
    q = [flat[int(len(flat) * p)] if flat else 1 for p in (.25, .5, .75)]
    dust, lit = [], []
    for wi, w in enumerate(weeks):
        for di, c in enumerate(w):
            # tiny fixed jitter turns the grid into a sky
            jr = random.Random(wi * 7 + di)
            x, y = m + (wi + .5) * cell + jr.uniform(-.22, .22) * cell, gy + (di + .5) * ch + jr.uniform(-4, 4)
            if c:
                lit.append((x, y, c))
            else:
                dust.append(f"M{x - 1:.1f},{y:.1f}a1,1 0 1,0 2,0a1,1 0 1,0 -2,0")
    s.append(f'<path d="{"".join(dust)}" fill="#c7cdf5" opacity=".34"/>')
    if len(lit) > 1:
        # very active years would turn into a scribble: only join days that are close in time then
        segs, prev = "", None
        for x, y, _ in lit:
            near = prev and (len(lit) <= 60 or x - prev[0] < cell * 1.6)
            segs += f"L{x:.1f},{y:.1f}" if near else f"M{x:.1f},{y:.1f}"
            prev = (x, y)
        s.append(f'<path class="link" pathLength="1" d="{segs}" fill="none" stroke="#cfc2ff" stroke-opacity=".55" stroke-width="1.3"/>')
    for x, y, c in lit:
        lv = 1 + sum(c > t for t in q)
        col, r = LEVELS[lv]
        s.append(f'<circle class="pulse" style="animation-delay:-{rng.uniform(0, 3.6):.1f}s" cx="{x:.1f}" cy="{y:.1f}" r="{r * 3.6:.1f}" fill="url(#st)"/>'
                 + sparkle(x, y, r * 1.9, col, cls="") + f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * .5:.1f}" fill="#fff"/>')
    s.append(text_path("Every star is a day with a contribution.", m, gy + 7 * ch + 30, 15, "sans", "#b9c0e6")[0])

    # horizon + languages
    hz = H - (330 if mobile else 200)
    r2 = random.Random(5)
    s.append(f'<path d="{ridge_path(poly_ridge(r2, hz + 30, 24, W, H, 40), H)}" fill="#1c1842"/>')
    s.append(f'<path d="{ridge_path(poly_ridge(r2, hz + 66, 16, W, H, 34), H)}" fill="#0b0a1f"/>')
    s.append(torii(W * (.86 if mobile else .9), hz + 62, 46, "#0b0a1f", "#d9b8d8", 1))
    ly = hz + (112 if mobile else 100)
    s.append(text_path("LANGUAGES IN MY PUBLIC REPOS", m, ly, 12.5, "sans600", GOLD, ls=2.4)[0])
    langs = d["langs"] if d else []
    bw = W - 2 * m
    s.append(f'<clipPath id="bar"><rect x="{m}" y="{ly + 16}" width="{bw}" height="12" rx="6"/></clipPath><g clip-path="url(#bar)"><rect x="{m}" y="{ly + 16}" width="{bw}" height="12" fill="#2a2850"/>')
    x = m
    for _, color, frac in langs:
        s.append(f'<rect x="{x:.2f}" y="{ly + 16}" width="{max(0, frac * bw - 2):.2f}" height="12" fill="{color}"/>')
        x += frac * bw
    s.append("</g>")
    items = []
    for name, color, frac in langs:
        label, tw = text_path(name, 20, 0, 17, "sans600", "#fffaf0")
        pct, pw = text_path(f"{frac * 100:.1f}%", 28 + tw, 0, 15, "sans", "#aab2da")
        items.append((f'<circle cx="6" cy="-5.5" r="6" fill="{color}"/>{label}{pct}', 28 + tw + pw))
    gap = min(48, (bw - sum(w for _, w in items)) / max(1, len(items) - 1))
    x = m
    for i, (g, w) in enumerate(items):
        gx, gy2 = (m + (i % 2) * bw / 2, ly + 58 + (i // 2) * 34) if mobile else (x, ly + 58)
        s.append(f'<g transform="translate({gx:.1f} {gy2})">{g}</g>')
        x += w + gap
    foot = f"Updated {d['updated']}" if d else "Data appears after the first workflow run"
    s.append(text_path(foot, W - m, ly, 12.5, "sans", "#9aa3cc", anchor="end")[0] if not mobile else text_path(foot, m, H - 22, 12.5, "sans", "#9aa3cc")[0])
    s.append(f'</g><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="23" fill="none" stroke="#b9a5ff" stroke-opacity=".3" stroke-width="2"/></svg>')
    return "".join(s)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fixture")
    ap.add_argument("--placeholder", action="store_true")
    a = ap.parse_args()
    if a.placeholder:
        d = None
    elif a.fixture:
        d = summarize(json.load(open(a.fixture)))
    else:
        token = os.environ.get("GITHUB_TOKEN")
        if not token:
            raise SystemExit("GITHUB_TOKEN missing")
        d = summarize(fetch(token))
        print(json.dumps({k: v for k, v in d.items() if k != "weeks"}, indent=1))
    write(OUT / "stats.svg", sky_card(d))
    write(OUT / "stats-mobile.svg", sky_card(d, mobile=True))


if __name__ == "__main__":
    main()
