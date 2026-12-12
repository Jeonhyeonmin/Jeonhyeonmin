#!/usr/bin/env python3
"""Redraw the profile as one living canvas.

The README is intentionally almost empty. Everything visual lives in
assets/profile.svg, which this script regenerates daily:

  * the skyline is built from the last 40 weeks of GitHub contributions
    (taller building = more contributions that week, lit windows too)
  * the stars are re-seeded every day
  * the moon shows tonight's actual phase
  * a shooting star crosses the sky every few seconds

Only the Python standard library is used. GH_TOKEN (provided by
GitHub Actions) enables real contribution data; without it a
deterministic placeholder skyline is drawn.
"""

import json
import math
import os
import random
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

USERNAME = "Jeonhyeonmin"
ROOT = Path(__file__).resolve().parent.parent
PROFILE_SVG = ROOT / "assets" / "profile.svg"
KST = timezone(timedelta(hours=9))
WEEKS = 40


def weekly_totals(token):
    if not token:
        return None
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            weeks { contributionDays { contributionCount } }
          }
        }
      }
    }"""
    body = json.dumps({"query": query, "variables": {"login": USERNAME}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql", data=body,
        headers={"Authorization": f"Bearer {token}",
                 "Content-Type": "application/json",
                 "User-Agent": "profile-canvas"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        weeks = (data["data"]["user"]["contributionsCollection"]
                 ["contributionCalendar"]["weeks"])
        totals = [sum(d["contributionCount"] for d in w["contributionDays"])
                  for w in weeks]
        return totals[-WEEKS:]
    except Exception as exc:
        print(f"contribution fetch failed, using placeholder: {exc}")
        return None


def moon_phase(today):
    """0 = new moon, 0.5 = full moon."""
    known_new = date(2000, 1, 6)
    age = (today - known_new).days % 29.53058867
    return age / 29.53058867


def render(today, totals):
    width, height = 900, 430
    ground = 392
    rng = random.Random(today.toordinal())
    if totals is None:
        totals = [rng.randint(0, 14) for _ in range(WEEKS)]
    peak = max(totals) or 1

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" '
        f'font-family="-apple-system, \'Segoe UI\', Helvetica, Arial, sans-serif">',
        "<defs>",
        '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">',
        '<stop offset="0" stop-color="#060a16"/>',
        '<stop offset="0.7" stop-color="#0b1526"/>',
        '<stop offset="1" stop-color="#12203a"/>',
        "</linearGradient>",
        '<linearGradient id="fade" x1="0" y1="0" x2="1" y2="0">',
        '<stop offset="0" stop-color="#1f6feb"/>',
        '<stop offset="0.55" stop-color="#8957e5"/>',
        '<stop offset="1" stop-color="#26a641"/>',
        "</linearGradient>",
        "</defs>",
        f'<rect width="{width}" height="{height}" rx="16" fill="url(#sky)"/>',
    ]

    # Stars, re-seeded daily.
    for _ in range(90):
        x, y = rng.uniform(8, width - 8), rng.uniform(8, 240)
        r = rng.choice([0.8, 1.1, 1.5])
        dur = rng.uniform(2.0, 4.5)
        parts.append(
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#dbeafe">'
            f'<animate attributeName="opacity" values="0.9;0.25;0.9" '
            f'dur="{dur:.1f}s" repeatCount="indefinite"/></circle>')

    # Tonight's moon.
    phase = moon_phase(today)
    mx, my, mr = 792, 74, 26
    shadow_dx = math.cos(phase * 2 * math.pi) * mr * 1.15
    parts += [
        f'<circle cx="{mx}" cy="{my}" r="{mr + 14}" fill="#facc15" opacity="0.08"/>',
        f'<clipPath id="moonclip"><circle cx="{mx}" cy="{my}" r="{mr}"/></clipPath>',
        f'<g clip-path="url(#moonclip)">',
        f'<circle cx="{mx}" cy="{my}" r="{mr}" fill="#e5e7eb"/>',
        f'<circle cx="{mx + shadow_dx:.0f}" cy="{my}" r="{mr}" fill="#0a1220" opacity="0.92"/>',
        "</g>",
    ]

    # Shooting star.
    parts.append(
        '<g opacity="0">'
        '<animate attributeName="opacity" values="0;0;1;0;0" '
        'keyTimes="0;.72;.76;.84;1" dur="9s" repeatCount="indefinite"/>'
        '<animateTransform attributeName="transform" type="translate" '
        'values="0 0;0 0;-260 120;-260 120" keyTimes="0;.72;.84;1" '
        'dur="9s" repeatCount="indefinite"/>'
        '<line x1="760" y1="52" x2="806" y2="30" stroke="#bfdbfe" '
        'stroke-width="2" stroke-linecap="round"/></g>')

    # Name block.
    parts += [
        '<rect x="56" y="58" width="52" height="4" rx="2" fill="url(#fade)"/>',
        '<text x="56" y="112" fill="#f3f4f6" font-size="42" font-weight="700">'
        'Jeon Hyeonmin</text>',
        '<text x="57" y="142" fill="#9ca3af" font-size="17">'
        'Game Client Developer</text>',
        '<text x="57" y="168" fill="#7ee787" font-size="14" '
        'font-family="ui-monospace, Menlo, monospace">'
        'Unity · C# · C++ · Unreal Engine</text>',
        f'<text x="57" y="196" fill="#64748b" font-size="12.5">'
        f'Seoul · {today.isoformat()}</text>',
    ]

    # Skyline from weekly contributions.
    margin, gap = 36, 4
    bw = (width - margin * 2 - gap * (WEEKS - 1)) / WEEKS
    palette = ["#16233c", "#1b2a47", "#14213a", "#1e2c4a", "#182842"]
    for i, total in enumerate(totals):
        x = margin + i * (bw + gap)
        h = 26 + math.sqrt(total / peak) * 138
        y = ground - h
        color = palette[i % len(palette)]
        parts.append(
            f'<rect x="{x:.1f}" y="{y:.0f}" width="{bw:.1f}" height="{h:.0f}" '
            f'rx="2" fill="{color}"><title>{total} contributions</title></rect>')
        # Lit windows, more of them in busier weeks.
        wrng = random.Random(today.toordinal() * 1000 + i)
        rows = int(h // 16)
        for row in range(rows):
            for col in range(2):
                if wrng.random() < min(0.12 + total / peak * 0.55, 0.8):
                    wx = x + 3 + col * (bw / 2)
                    wy = y + 8 + row * 16
                    flicker = ""
                    if wrng.random() < 0.18:
                        flicker = (f'<animate attributeName="opacity" '
                                   f'values="1;0.25;1" dur="{wrng.uniform(2, 5):.1f}s" '
                                   f'repeatCount="indefinite"/>')
                    parts.append(
                        f'<rect x="{wx:.1f}" y="{wy:.0f}" width="3.4" height="5" '
                        f'fill="#fbbf24" opacity="0.9">{flicker}</rect>')

    parts += [
        f'<rect x="0" y="{ground}" width="{width}" height="{height - ground}" fill="#05080f"/>',
        f'<rect x="0" y="{ground}" width="{width}" height="2" fill="#1e3a5f"/>',
        f'<text x="{width // 2}" y="{height - 12}" fill="#64748b" font-size="11.5" '
        f'text-anchor="middle">이 스카이라인은 지난 40주의 GitHub 기여 기록으로 '
        f'매일 다시 그려집니다</text>',
        "</svg>",
    ]
    PROFILE_SVG.parent.mkdir(parents=True, exist_ok=True)
    PROFILE_SVG.write_text("\n".join(parts), encoding="utf-8")


def main():
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    today = datetime.now(KST).date()
    render(today, weekly_totals(token))
    print(f"profile canvas redrawn for {today}")


if __name__ == "__main__":
    main()
