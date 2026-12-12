#!/usr/bin/env python3
"""Mini-games played through GitHub Issues.

A visitor opens an issue whose title starts with "[게임]"; this script
(bot, via GitHub Actions) replies with the result and closes the issue.
Only the Python standard library is used.
"""

import json
import os
import random
import urllib.request

QUESTS = [
    "저장소 하나에 별을 눌러 개발자를 응원하기",
    "마음에 드는 프로젝트의 README 끝까지 읽어보기",
    "버그를 발견하면 재현 방법까지 적어서 이슈 남기기",
    "오늘 배운 것 한 줄을 어딘가에 기록하기",
    "플레이해 본 게임의 장점 세 가지를 떠올려 보기",
    "커밋 메시지 하나를 평소보다 정성껏 써보기",
]

HANDS = ["가위", "바위", "보"]
BEATS = {"가위": "보", "바위": "가위", "보": "바위"}
EMOJI = {"가위": "✌️", "바위": "✊", "보": "✋"}


def api(method, path, token, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        f"https://api.github.com{path}", data=data, method=method,
        headers={"Authorization": f"Bearer {token}",
                 "Accept": "application/vnd.github+json",
                 "Content-Type": "application/json",
                 "User-Agent": "profile-issue-game"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def play(title, rng):
    if "주사위" in title:
        roll = rng.randint(1, 6)
        faces = "⚀⚁⚂⚃⚄⚅"
        return f"🎲 주사위를 굴렸습니다. **{faces[roll - 1]} {roll}**이 나왔어요!"
    for hand in HANDS:
        if hand in title:
            bot = rng.choice(HANDS)
            if bot == hand:
                verdict = "비겼습니다. 한 판 더 하시겠어요?"
            elif BEATS[hand] == bot:
                verdict = "당신이 이겼습니다. 축하해요! 🎉"
            else:
                verdict = "제가 이겼네요. 다음 판을 기대할게요."
            return (f"{EMOJI[hand]} 당신은 **{hand}**, 저는 {EMOJI[bot]} **{bot}**를 냈습니다.\n\n"
                    f"{verdict}")
    if "퀘스트" in title:
        return f"📜 오늘의 퀘스트를 뽑았습니다.\n\n> **{rng.choice(QUESTS)}**"
    return "👋 놀러 와 주셔서 감사합니다. 프로필의 게임 링크로 다른 게임도 해보세요!"


def main():
    token = os.environ["GH_TOKEN"]
    repo = os.environ["GITHUB_REPOSITORY"]
    with open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8") as fh:
        event = json.load(fh)
    issue = event["issue"]
    title = issue.get("title", "")
    if not title.startswith("[게임]"):
        print("not a game issue, skipping")
        return
    rng = random.Random(issue["number"] * 7919 + len(title))
    result = play(title, rng)
    user = issue["user"]["login"]
    body = (f"@{user} 님, 게임에 참여해 주셔서 감사합니다!\n\n{result}\n\n"
            f"<sub>이 댓글은 Python 봇이 자동으로 달았습니다.</sub>")
    api("POST", f"/repos/{repo}/issues/{issue['number']}/comments", token, {"body": body})
    api("PATCH", f"/repos/{repo}/issues/{issue['number']}", token,
        {"state": "closed", "state_reason": "completed"})
    print(f"played '{title}' on issue #{issue['number']}")


if __name__ == "__main__":
    main()
