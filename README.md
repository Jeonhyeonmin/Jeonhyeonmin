<p align="center">
  <img src="./assets/header.svg" alt="Jeon Hyeonmin — Game Client Developer" width="900"/>
</p>

안녕하세요, 전현민입니다. Unity와 C#으로 게임 클라이언트를 만들고 있습니다.

원래는 게임을 분석하는 쪽에 오래 있었습니다. 네이버에서 게임 블로그를 운영하며 누적 방문자 5,000만 명을 넘겼고, 그 과정에서 플레이어가 어디서 재미를 느끼고 어디서 이탈하는지를 많이 봤습니다. 지금은 그 감각을 개발에 가져오려고 합니다. 클라이언트 구조를 잡는 일과, 서버가 어떻게 돌아가는지 이해하는 일을 같이 공부하고 있어요.

## 주로 다루는 것

- **클라이언트 구조** — 기능이 늘어나도 코드가 엉키지 않게 모듈을 나누고, 디자인 패턴을 실제 프로젝트에 적용해 보는 것
- **렌더링 성능** — 오브젝트가 많은 씬에서도 프레임이 무너지지 않게 만드는 것
- **네트워크와 서버** — 패킷 설계부터 멀티스레딩 처리까지, 클라이언트 개발자가 서버를 이해해야 하는 지점들

## 프로젝트

<!-- PROJECTS:START -->

| 프로젝트 | 설명 | ★ | 최근 업데이트 |
| --- | --- | ---: | --- |
| [Isometric_Tower_Defense_Game](https://github.com/Jeonhyeonmin/Isometric_Tower_Defense_Game) | 모듈 구조로 설계한 Unity 타워 디펜스. GPU Resident Drawer로 많은 오브젝트를 그리면서 프레임을 유지하는 데 집중했습니다. | 12 | 2026-09-18 |
| [Unity-MMO-Client-Server](https://github.com/Jeonhyeonmin/Unity-MMO-Client-Server) | 직접 만든 C# MMO 서버와 Unity 클라이언트를 연동한 실시간 멀티플레이 프로젝트입니다. | 10 | 2026-10-30 |
| [CSharp-MMO-Game-Server](https://github.com/Jeonhyeonmin/CSharp-MMO-Game-Server) | 멀티스레딩, 네트워크 처리, 패킷 직렬화를 구현한 MMO 게임 서버입니다. | 6 | 2026-06-27 |
| [YouTube-Naver-Comment-NLP-Automation](https://github.com/Jeonhyeonmin/YouTube-Naver-Comment-NLP-Automation) | 유튜브·네이버 댓글을 수집해 LDA와 Word2Vec으로 분석한 Python 프로젝트입니다. | 1 | 2026-06-27 |

<sub>★와 업데이트 날짜는 Python 스크립트가 주 1회 자동 갱신합니다. 마지막 갱신: 2026-12-12</sub>

<!-- PROJECTS:END -->

<details>
<summary><b>MMO 프로젝트는 이렇게 구성되어 있습니다</b></summary>

<br>

```mermaid
flowchart LR
    subgraph Client["Unity Client"]
        A["입력 / 렌더링"] --> B["패킷 직렬화"]
    end
    subgraph Server["C# MMO Server"]
        C["세션 관리"] --> D["패킷 처리"]
        D --> E["게임 로직"]
        E --> F["DB"]
    end
    B <-->|"TCP"| C
```

클라이언트만 만들다 보면 서버에서 무슨 일이 일어나는지 감이 안 잡혀서, 서버를 직접 만들어 붙여봤습니다. 패킷을 어떻게 나누고, 스레드를 어떻게 굴리고, 상태 동기화를 어디서 처리할지를 양쪽에서 다뤄본 게 이 프로젝트에서 제일 많이 배운 부분입니다.

</details>

## 경험

**네이버 게임 프리미엄 인플루언서 (2020~2023)**
게임 분석 블로그를 운영했습니다. 누적 방문자는 5,000만 명 이상이고, NOX, ASUS 같은 IT·하드웨어 브랜드와 마케팅 캠페인도 함께 진행했습니다. 글을 쓰면서 배운 건 결국 하나였습니다. 플레이어는 설명이 아니라 경험으로 판단한다는 것. 개발할 때도 그 기준을 놓지 않으려고 합니다.

## 기술

| 분류 | 기술 |
| --- | --- |
| 게임 개발 | Unity, C#, C++, Unreal Engine |
| 서버 · 데이터 | Python, MySQL, MSSQL |
| 디자인 도구 | Photoshop, Illustrator, After Effects, DaVinci Resolve |

## 활동

<p align="center">
  <img src="./assets/stats.svg" alt="GitHub at a glance" width="900"/>
</p>

<p align="center">
  <img src="./assets/contributions.svg" alt="Contribution activity" width="900"/>
</p>

## 연락처

- Email: [fudrim06@gmail.com](mailto:fudrim06@gmail.com)
- Discord: [0xhy6on](https://discord.com/users/0xhy6on)

---

<sub>이 프로필의 프로젝트 표와 활동 그래프는 Python과 GitHub Actions로 주 1회 자동 갱신됩니다. 외부 통계 카드 서비스를 쓰지 않고 직접 생성합니다.</sub>
