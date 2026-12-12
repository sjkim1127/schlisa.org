# AGENTS.md — 다중 에이전트 작업 규칙

LISAthon-ADAPT 2026 예선용 리포입니다. 여러 에이전트(Claude/Codex/opencode 등)가 **같은 트리에서 동시에** 작업한다고 가정합니다.

## 공통 인터페이스

```bash
cargo xtask doctor      # 도구/환경 확인
cargo xtask init        # 분야 디렉터리 초기화 (.gitkeep)
cargo xtask inventory   # 파일 목록 + sha256
cargo xtask triage      # 형식/아키텍처/패킹 힌트 (-v 해시)
cargo xtask status      # 문제별 진행 상황
cargo xtask verify <분야>/<문제>
cargo xtask report      # notes/REPORT.md 생성
cargo xtask preflight   # 대회 전 종합 점검
cargo xtask budget      # Actions 캐시/실행 시간
cargo xtask resources   # CPU/RAM/디스크 + 무거운 프로세스
```

명령은 **리포 루트에서** 실행합니다. 다른 cwd 에서는 `cargo xtask` 가 동작하지 않습니다.

## 디렉터리

```
reversing/ pwnable/ crypto/ web/ forensics/ automotive/ ai/
notes/
tools/            # 공용 스크립트
scripts/          # Actions 셋업/CTFd 헬퍼
```

문제 하나 = `<분야>/<문제이름>/`

```
<분야>/<문제이름>/
├── README.md     # 관찰 / 시도 / 결론
├── .status       # todo | solving | blocked | solved
├── files/        # 배포 파일 원본 (수정 금지)
├── solve.py      # 또는 exploit.py, solve.sage, solve.sh
├── verify.sh     # 또는 verify.py — 풀이 자체 검증
└── flag.txt      # 검증된 플래그 (커밋 금지)
```

## AI 사용 허가 (운영진 공식 답변, 2026-12-10 이메일)

- 생성형 AI(ChatGPT, Claude 등)는 문제 풀이 과정에서 **자유롭게 사용 가능**. 취약점 분석, 코드 작성, 풀이 등 사용 방식 자체에 제한 없음.
- 예선과 본선에 동일하게 적용됨.
- **단, 요청량 관리 책임은 참가자에게 있음.** 과도한 요청은 고의 여부와 무관하게 불이익 대상 → 문제 서버에 대한 자동화/반복 요청은 최소한으로, 레이트 리밋을 둘 것.
- AI 사용과 무관하게 금지 규칙은 그대로: 대회 서버/인프라 공격 금지, 타 팀과 풀이·플래그 공유 금지.
- 참가는 1인 팀. 에이전트는 팀원이 아니라 도구다. 플래그 제출은 사용자가 허용함(2026-12-12): 직접 풀어서 `verify` 로 검증한 플래그만, 문제당 1회, 오답이면 재시도 없이 보고.

## 예선 공식 규칙 요약 (2026-12-12, 예선 규칙 문서 기준)

**공격 범위**
- 공격 대상은 **각 문제 설명에 명시된 URL·host:port 만**. 접속 형식(`*.ctf.schlisa.org` HTTPS, `nc ctf.schlisa.org <포트>`)은 안내일 뿐 다른 서브도메인/포트 허용이 아님.
- 금지 대상: CTF 플랫폼(점수판·로그인), 서버·네트워크 인프라, 모니터링, 다른 참가자의 머신·세션·컨테이너.
- 셸/컨테이너를 주는 문제는 그 환경 내부만. 컨테이너 탈출, 내부망 스캔 금지.
- 범위 밖 취약점을 발견하면 **추가 악용 중단 + 공식 디스코드로 운영진에 제보**.

**요청량 (에이전트가 가장 조심할 것)**
- AI/자동화가 한 행위는 **참가자의 행위로 취급**됨. 과도한 요청으로 서비스가 느려지거나 멈추면 고의 여부와 무관하게 DoS 로 제재.
- 문제 서버에 쓰는 모든 도구(ffuf, gobuster, sqlmap, nmap, 직접 짠 루프)는 **낮은 속도·낮은 동시 연결**로 시작하고, 문제별 제한이 있으면 그것을 따를 것.
- 플래그 추측 남발(무작위 대량 제출) 금지. 에이전트는 검증된 플래그만 문제당 1회 제출한다.
- 인프라 대상 대량 스캔·브루트포스 금지.

**Writeup (마감: 2026-12-12 17:00 KST, 대회 종료와 동일)**
- 푼 **모든 문제**의 Writeup 제출 필수. 핵심 취약점/원리, 주요 풀이 과정, 재현에 필요한 코드·명령어 포함.
- 문제를 풀면 **즉시** 해당 `README.md` 에 Writeup 형태로 정리하고 `verify.sh` 로 재현 확인. 마지막에 몰아서 쓰지 말 것.
- AI 로 작성 가능하나 정확성과 실제 풀이와의 일치는 참가자 책임.
- 제출 경로/형식은 공식 채널 안내를 따름.

**기타**
- 서비스 무응답은 문제의 일부로 추측하지 말고 디스코드로 제보 (플래그/풀이 노출 주의).
- 대회 종료 전 풀이·플래그·힌트 공개 금지, 팀 간 공유 금지.
- 문제 파일은 격리 환경에서 실행: 의심스러운 바이너리는 로컬 대신 `./ctf rev` / `./ctf pwn` (Actions 러너).
- 동적 배점. 동점이면 마지막 최초 정답 제출 시각이 빠른 팀이 우선 (퍼스트 블러드 가산점 없음).
- 위반 시 경고, 문제 점수 무효, 실격, 본선 자격 박탈. 이의 신청은 결과 발표 후 24시간 이내 디스코드.

## 리버싱 디컴파일 도구

- 디컴파일은 **Kuna 또는 Fission** 으로 진행 (Ghidra/IDA 보다 우선).
- 맥(arm64, `~/.ctf-tools/bin`), Azure VM(x86_64), Actions rev 러너에 모두 설치됨. 정적 분석(디컴파일)은 어디서든 가능.
- **바이너리 실행**이 필요하면 맥이 아니라 `./ctf rev` (Actions) 또는 `./ctf vm ssh` (Azure VM) 에서.
- 예: `./ctf rev --cmd "kuna decompile ./out/chall main"`, `fission_cli` 도 같은 환경에서.
- 의심스러운 바이너리는 로컬에서 실행하지 말고 이 환경에서만 실행 (예선 규칙: 격리 환경 권장).

## 상태 프로토콜

- 새 문제: `cargo xtask init crypto/gold-rounding` → `.status` 는 `todo`
- 작업 시작 시 `.status` 를 `solving` 으로, 막히면 `blocked`
- `flag.txt` 가 생기면 status 가 `solved` 로 계산됨 (파일이 곧 증거)
- **플래그를 추측으로 solved 처리하지 마세요.**

## 긴급 공지 (2026-12-12, 운영진): 동시 세션 제한

- **팀당 동시 세션 최대 3개.** 다중 세션으로 서버에 부하를 주는 행위가 반복되면 **실격**.
- 에이전트의 요청은 참가자의 행위로 간주됨. 따라서:
  - **문제 서버(웹 앱/nc/WADO/MLLP 등)를 향한 요청은 서브에이전트에게 맡기지 않는다.** 라이브 접속은 메인 에이전트 한 명이 **한 번에 하나**(순차, 동시 1세션)만.
  - 서브에이전트는 **오프라인 분석 전용**(파일 분석, 로컬 재현). 라이브 서비스 접속 금지.
  - 새 세션/쿠키를 불필요하게 만들지 않는다(요청마다 새 `curl` 세션 금지, 쿠키 jar 재사용).
  - 병렬 요청/레이스 버스트 금지. 요청 간격 ≥ 3초.
- 위반 가능성이 의심되면 즉시 중단하고 사용자에게 보고.

## 금지

- 대회 플랫폼/스코어보드/문제 서버에 대한 **자동 요청·DoS·무작위 대입 금지**
- **플래그 추측·대량 제출 금지** — 검증된 플래그만 문제당 1회 제출(사용자 허용). 오답 시 재시도하지 않고 보고
- `flag.txt`, `out/`, `notes/attachments/` 커밋 금지
- 다른 에이전트의 문제 디렉터리 삭제/덮어쓰기 금지 (README 는 append)

## 다중 에이전트 격리

- 에이전트별로 worktree 를 나눕니다: `./ctf worktree new <이름>`
- `./ctf` 는 실행 전에 자동 커밋·푸시하므로, 남의 변경을 쓸어담지 않도록 자기 worktree 에서만 실행
- Actions 실행은 고유 태그(`run-name`)로 찾으므로 동시 실행해도 섞이지 않음
- `CTFD_TOKEN` 은 기본 미주입 — CTFd 호출 시에만 `--ctfd`
- 캐시가 낡았으면 `tools/cache-epoch` 값을 올리기

## 자원 (M4 Pro 24GB)

- 무거운 작업(angr, SMT, qemu, torch, ghidra headless)은 **동시 2개 이하**
- 큰 연산은 Actions 로: `./ctf rev`, `./ctf pwn`, `./ctf kit`
- 확인: `cargo xtask resources` — load average, PhysMem, 무거운 프로세스 수

## Actions 사용

```bash
./ctf doctor                                   # 로컬 도구 점검
./ctf rev  --cmd "cargo xtask doctor"          # Actions 환경 점검
./ctf kit  --profiles forensics --cmd "cargo xtask inventory"
./ctf pwn  pwnable/<문제>/exploit.py --args "HOST PORT"
```

`./ctf` 는 실행 전에 로컬 변경을 자동 커밋/푸시합니다. 결과는 `./ctf pull`.

## 커밋

- 메시지: `<분야>/<문제>: <한 줄>` (예: `crypto/gold-rounding: 반올림 오차 재현`)
- 한 커밋 = 한 문제의 한 단계
