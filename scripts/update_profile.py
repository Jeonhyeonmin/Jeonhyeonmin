#!/usr/bin/env python3
"""Update the dynamic RPG section of the profile README.

Runs locally (public API, no token needed) and in GitHub Actions
(GH_TOKEN enables the contribution heatmap via GraphQL).
Only the Python standard library is used.
"""

import json
import os
import random
import re
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

USERNAME = "Jeonhyeonmin"
ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
CONTRIB_SVG = ROOT / "assets" / "contributions.svg"
KST = timezone(timedelta(hours=9))

QUESTS = [
    ("버그 사냥", "재현이 안 되는 버그 하나를 끝까지 추적해 보기"),
    ("프레임 수호", "프로파일러를 켜고 프레임이 튀는 구간 하나 줄이기"),
    ("레벨 디자인", "플레이어가 헤맬 만한 구간에 작은 힌트 하나 심기"),
    ("코드 대청소", "죽은 코드 50줄 지우고 커밋하기"),
    ("네트워크 탐험", "패킷 하나가 클라이언트에서 서버까지 가는 길 따라가 보기"),
    ("사운드 체크", "게임 효과음 하나를 직접 골라 타이밍 맞춰 넣기"),
    ("플레이테스트", "남이 플레이하는 모습을 말없이 5분 지켜보기"),
    ("문서화", "미래의 나를 위해 README에 한 줄 남기기"),
    ("최적화", "매 프레임 도는 코드에서 할당 하나 없애기"),
    ("새 무기 장착", "써본 적 없는 Unity 기능 하나를 작은 씬에서 시험하기"),
    ("밸런스 조정", "숫자 하나만 바꿔서 게임 느낌이 어떻게 달라지는지 보기"),
    ("업적 달성", "미뤄둔 TODO 하나를 오늘 안에 닫기"),
]

FORTUNES = [
    "오늘은 빌드가 한 번에 통과할 상입니다.",
    "숨은 버그가 스스로 모습을 드러내는 날입니다.",
    "좋은 아이디어는 샤워할 때 찾아옵니다. 메모할 준비를 하세요.",
    "프레임 드롭의 원인은 생각보다 가까운 곳에 있습니다.",
    "오늘 짠 코드는 내일의 나에게 칭찬받을 코드입니다.",
    "커밋 메시지를 정성껏 쓰면 행운이 따릅니다.",
    "막힌 문제는 산책 한 바퀴면 풀립니다.",
    "오늘은 남의 코드를 읽으면 배우는 게 많은 날입니다.",
]


def api_get(url, token=None):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
                                                "User-Agent": "profile-updater"})
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_stats(token):
    user = api_get(f"https://api.github.com/users/{USERNAME}", token)
    repos = api_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100", token)
    stars = sum(r.get("stargazers_count", 0) for r in repos if not r.get("fork"))
    return {
        "followers": user.get("followers", 0),
        "repos": user.get("public_repos", len(repos)),
        "stars": stars,
    }


def bar(ratio, width=20):
    filled = round(max(0.0, min(1.0, ratio)) * width)
    return "█" * filled + "░" * (width - filled)


def dynamic_section(stats, today):
    xp = stats["stars"] * 10 + stats["followers"] * 5 + stats["repos"] * 20
    level = 1 + xp // 200
    progress = (xp % 200) / 200
    rng = random.Random(today.toordinal())
    quest_title, quest_body = rng.choice(QUESTS)
    fortune = rng.choice(FORTUNES)
    return f"""| 항목 | 값 |
| --- | --- |
| 레벨 | **Lv. {level}** |
| 경험치 | `{bar(progress)}` {xp % 200} / 200 XP |
| 획득한 별 | ⭐ {stats['stars']} |
| 동료(팔로워) | {stats['followers']}명 |
| 공개 저장소 | {stats['repos']}개 |

> **오늘의 퀘스트 — {quest_title}**
> {quest_body}

> **오늘의 개발 운세**
> {fortune}

<sub>이 칸은 Python 스크립트가 매일 자동으로 갱신합니다. 마지막 갱신: {today.isoformat()} (KST)</sub>"""


def contribution_svg(token):
    """Real heatmap when a token is available; decorative fallback otherwise."""
    weeks = None
    if token:
        query = """
        query($login: String!) {
          user(login: $login) {
            contributionsCollection {
              contributionCalendar {
                weeks { contributionDays { date contributionCount color } }
              }
            }
          }
        }"""
        body = json.dumps({"query": query, "variables": {"login": USERNAME}}).encode()
        req = urllib.request.Request(
            "https://api.github.com/graphql", data=body,
            headers={"Authorization": f"Bearer {token}",
                     "Content-Type": "application/json",
                     "User-Agent": "profile-updater"})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            weeks = (data["data"]["user"]["contributionsCollection"]
                     ["contributionCalendar"]["weeks"])
        except Exception as exc:  # keep the old asset rather than break the run
            print(f"contribution fetch failed, keeping fallback: {exc}")

    cell, gap, pad, top = 11, 3, 16, 34
    cols = len(weeks) if weeks else 53
    width = pad * 2 + cols * (cell + gap)
    height = top + 7 * (cell + gap) + 26
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" font-family="monospace">',
        f'<rect width="{width}" height="{height}" rx="12" fill="#0d1117"/>',
        f'<text x="{pad}" y="22" fill="#e6edf3" font-size="13">'
        f'🗺️ Contribution Map — 지난 1년의 발자취</text>',
    ]
    if weeks:
        for x, week in enumerate(weeks):
            for y, day in enumerate(week["contributionDays"]):
                cx = pad + x * (cell + gap)
                cy = top + y * (cell + gap)
                parts.append(
                    f'<rect x="{cx}" y="{cy}" width="{cell}" height="{cell}" rx="2" '
                    f'fill="{day["color"]}"><title>{day["date"]}: '
                    f'{day["contributionCount"]} contributions</title></rect>')
    else:
        rng = random.Random(42)
        greens = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]
        for x in range(cols):
            for y in range(7):
                cx = pad + x * (cell + gap)
                cy = top + y * (cell + gap)
                parts.append(
                    f'<rect x="{cx}" y="{cy}" width="{cell}" height="{cell}" rx="2" '
                    f'fill="{rng.choice(greens)}" opacity="0.55"/>')
        parts.append(
            f'<text x="{width // 2}" y="{height - 8}" fill="#8b949e" font-size="11" '
            f'text-anchor="middle">GitHub Actions가 매일 실제 기여 지도로 교체합니다</text>')
    # A little slime hops along the bottom of the map.
    parts.append(
        f'<g><animateTransform attributeName="transform" type="translate" '
        f'values="{pad} 0; {width - pad - 18} 0; {pad} 0" dur="24s" repeatCount="indefinite"/>'
        f'<g><animateTransform attributeName="transform" type="translate" '
        f'values="0 0; 0 -6; 0 0" dur="0.8s" repeatCount="indefinite"/>'
        f'<path d="M2 {height - 6} Q2 {height - 20} 10 {height - 20} '
        f'Q18 {height - 20} 18 {height - 6} Z" fill="#39d353"/>'
        f'<circle cx="7" cy="{height - 12}" r="1.6" fill="#0d1117"/>'
        f'<circle cx="13" cy="{height - 12}" r="1.6" fill="#0d1117"/></g></g>')
    parts.append("</svg>")
    CONTRIB_SVG.parent.mkdir(parents=True, exist_ok=True)
    CONTRIB_SVG.write_text("\n".join(parts), encoding="utf-8")


def main():
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    today = datetime.now(KST).date()
    stats = fetch_stats(token)
    text = README.read_text(encoding="utf-8")
    section = dynamic_section(stats, today)
    new_text, count = re.subn(
        r"(<!-- DYNAMIC:START -->).*?(<!-- DYNAMIC:END -->)",
        lambda m: f"{m.group(1)}\n\n{section}\n\n{m.group(2)}",
        text, flags=re.DOTALL)
    if count != 1:
        raise SystemExit("DYNAMIC markers not found exactly once in README.md")
    README.write_text(new_text, encoding="utf-8")
    contribution_svg(token)
    print(f"updated profile for {today}: {stats}")


if __name__ == "__main__":
    main()
