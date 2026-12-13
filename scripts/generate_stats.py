"""Renders the anime-styled GitHub stats cards from real GitHub data.

Runs in GitHub Actions (see .github/workflows/stats.yml) with the built-in
GITHUB_TOKEN, so no third-party stats service is involved and nothing can
rate-limit or break the cards. Output: assets/generated/{stats,activity}.svg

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

from theme import (CJK, GOLD, INK, MIST, MOON, NAVY, ROOT, SILVER, crescent, glow_filter,
                   moon_grad, sparkle, stars, svg_open, text_path, write)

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


# ------------------------------------------------------------------ cards ----

def _frame(W, H, title, rng, accent="#8fa3ff"):
    s = [svg_open(W, H, title, "@keyframes pulse{0%,100%{opacity:.55}50%{opacity:1}}.pulse{animation:pulse 3.2s ease-in-out infinite}")]
    s.append("<defs>" + moon_grad() + glow_filter("glow", 2.6) +
             f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{INK}"/>'
             f'<stop offset="1" stop-color="#161538"/></linearGradient>'
             f'<linearGradient id="edge" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{SILVER}" stop-opacity=".16"/>'
             f'<stop offset="1" stop-color="{accent}" stop-opacity=".5"/></linearGradient>'
             f'<clipPath id="card"><rect width="{W}" height="{H}" rx="24"/></clipPath></defs>')
    s.append(f'<g clip-path="url(#card)"><rect width="{W}" height="{H}" fill="url(#bg)"/>')
    s.append(stars(rng, 60, 0, 0, W, H, color=SILVER, rmax=1.2, twinkle=.35))
    return s


def _close(s, W, H):
    s.append(f'</g><rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="24" fill="none" stroke="url(#edge)" stroke-width="1.5"/></svg>')
    return "".join(s)


def _fmt(n) -> str:
    if n is None:
        return "—"
    return f"{n / 1000:.1f}k" if n >= 10000 else f"{n:,}"


def stats_card(d: dict | None) -> str:
    W, H = 1200, 340
    rng = random.Random("stats")
    s = _frame(W, H, "GitHub stats and most-used languages", rng)
    s.append(text_path("GITHUB STATS", 64, 66, 14, "sans600", GOLD, ls=4.5)[0])
    s.append(f'<text x="226" y="66" style="font:400 15px {CJK};fill:{SILVER};opacity:.6;letter-spacing:4px">記録</text>')
    tiles = [
        ("Contributions", "past 12 months", "contributions"), ("Commits", "past 12 months", "commits"),
        ("Public repos", "owned", "repos"), ("Stars earned", "all repos", "stars"),
        ("Pull requests", "past 12 months", "prs"), ("Issues", "past 12 months", "issues"),
    ]
    for i, (label, sub, key) in enumerate(tiles):
        col, row = i % 3, i // 3
        x, y = 64 + col * 180, 104 + row * 108
        s.append(text_path(_fmt(d[key] if d else None), x, y + 46, 48, "serif", MOON)[0])
        s.append(text_path(label.upper(), x + 2, y + 72, 12, "sans600", SILVER, ls=2.5, extra=' opacity=".85"')[0])
        s.append(text_path(sub, x + 2, y + 90, 12, "sans", MIST)[0])
    # divider
    s.append(f'<rect x="640" y="56" width="1" height="{H - 112}" fill="{SILVER}" opacity=".14"/>')
    s.append(sparkle(640.5, 56, 4, GOLD, d=4))
    # languages
    lx = 690
    s.append(text_path("MOST-USED LANGUAGES", lx, 66, 14, "sans600", GOLD, ls=4.5)[0])
    langs = d["langs"] if d else []
    bar_w = 450
    s.append(f'<clipPath id="bar"><rect x="{lx}" y="96" width="{bar_w}" height="12" rx="6"/></clipPath>')
    s.append(f'<rect x="{lx}" y="96" width="{bar_w}" height="12" rx="6" fill="{SILVER}" opacity=".1"/>')
    if langs:
        s.append('<g clip-path="url(#bar)">')
        x = lx
        for name, color, frac in langs:
            w = frac * bar_w
            s.append(f'<rect x="{x:.2f}" y="96" width="{w + .5:.2f}" height="12" fill="{color}"/>')
            x += w
        s.append("</g>")
        for i, (name, color, frac) in enumerate(langs[:7]):
            col, row = i % 2, i // 2
            x, y = lx + col * 236, 150 + row * 44
            s.append(f'<circle cx="{x + 6}" cy="{y - 5}" r="6" fill="{color}"/>')
            s.append(text_path(name, x + 22, y, 19, "sans600", MOON)[0])
            s.append(text_path(f"{frac * 100:.1f}%", x + 210, y, 17, "sans", MIST, anchor="end")[0])
    else:
        s.append(text_path("Waiting for the first sync…", lx, 160, 19, "sans", MIST)[0])
    foot = f"Synced {d['updated']} · github.com/{USER}" if d else "Data appears after the first workflow run"
    s.append(text_path(foot, W - 64, H - 30, 12, "sans", MIST, anchor="end", extra=' opacity=".75"')[0])
    return _close(s, W, H)


def activity_card(d: dict | None) -> str:
    W, H = 1200, 384
    rng = random.Random("activity")
    s = _frame(W, H, "Contribution activity and streak", rng, accent=GOLD)
    s.append(text_path("CONTRIBUTION SKY", 64, 66, 14, "sans600", GOLD, ls=4.5)[0])
    s.append(f'<text x="278" y="66" style="font:400 15px {CJK};fill:{SILVER};opacity:.6;letter-spacing:4px">星空</text>')
    figs = [("Current streak", "days", "current"), ("Longest streak", "days · past 12 months", "longest"),
            ("Contributions", "past 12 months", "contributions")]
    for i, (label, sub, key) in enumerate(figs):
        x = 64 + i * 250
        s.append(text_path(_fmt(d[key] if d else None), x, 140, 52, "serif", MOON if i else GOLD)[0])
        s.append(text_path(label.upper(), x + 2, 166, 12, "sans600", SILVER, ls=2.5, extra=' opacity=".85"')[0])
        s.append(text_path(sub, x + 2, 184, 12, "sans", MIST)[0])
    # moon phase that fills up with the current streak (full moon at 30 days)
    mx, my, mr = 1080, 110, 40
    phase = min((d["current"] if d else 0) / 30, 1)
    s.append(f'<circle cx="{mx}" cy="{my}" r="{mr}" fill="{SILVER}" opacity=".08"/>')
    if phase > 0:
        s.append(f'<g filter="url(#glow)">{crescent(mx, my, mr, "ph", cut_dx=.25 + phase * 1.75, cut_dy=0, bg_cut_r=1)}</g>')
    s.append(text_path("STREAK MOON", mx, my + mr + 28, 11, "sans600", MIST, ls=3, anchor="middle")[0])

    weeks = d["weeks"] if d else [[0] * 7 for _ in range(53)]
    cell = 19.6
    gx, gy = 64, 222
    flat = sorted(c for w in weeks for c in w if c)
    q = [flat[int(len(flat) * p)] if flat else 1 for p in (.25, .5, .75)]

    def level(c):
        if not c:
            return 0
        return 1 + sum(c > t for t in q)
    palette = {1: ("#6f7bd8", 2.3), 2: ("#a99cff", 3.2), 3: ("#e9d8ff", 4.1), 4: (GOLD, 5.2)}
    for wi, w in enumerate(weeks[-53:]):
        for di, c in enumerate(w):
            cx, cy = gx + wi * cell + cell / 2, gy + di * cell * .98 + cell / 2
            lv = level(c)
            if lv == 0:
                s.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="1.3" fill="{SILVER}" opacity=".16"/>')
            else:
                col, r = palette[lv]
                cls = ' class="pulse"' if lv >= 3 else ""
                glow = ' filter="url(#glow)"' if lv >= 3 else ""
                s.append(f'<circle{cls} style="animation-delay:-{rng.uniform(0, 3):.1f}s" cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{col}"{glow}/>')
    if d and d["first_day"]:
        start = dt.date.fromisoformat(d["first_day"])
        seen = set()
        for wi in range(len(weeks[-53:])):
            day = start + dt.timedelta(days=7 * wi)
            if day.day <= 7 and day.month not in seen and wi < 52:
                seen.add(day.month)
                s.append(text_path(day.strftime("%b"), gx + wi * cell + 2, gy - 10, 11, "sans600", MIST, ls=1.5)[0])
    foot = f"Synced {d['updated']}" if d else "Data appears after the first workflow run"
    s.append(text_path(foot, W - 64, H - 18, 12, "sans", MIST, anchor="end", extra=' opacity=".75"')[0])
    return _close(s, W, H)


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
    write(OUT / "stats.svg", stats_card(d))
    write(OUT / "activity.svg", activity_card(d))


if __name__ == "__main__":
    main()
