# HANDOFF — LISAthon-ADAPT 2026 예선 (2026-12-12, 마감 17:00 KST)

작성 시각 11:3x KST. 이 문서는 **Pwn 9개를 사용자가 직접 이어서 푸는 용도**의 인수인계이며, 전체 현황·환경·규칙·주의점을 함께 적었다.
(토큰, 플래그 같은 민감값은 이 문서에 넣지 않았다. 플래그는 각 문제의 `flag.txt` — git 에 올리지 않음 — 에 있다.)

## 1. 현황 요약

- 플랫폼 기준 **50 / 74 문제, 7,681점** (동적 배점이라 시간이 지나면 낮아짐).
- 분야별: Web 8/8 · Reverse 8/8 · Forensic 15/19 · Crypto 4/5 · Misc 8/10 · AI 5/10 · Networking 2/5 · **Pwn 0/9**. 미해결 24개.
- 제출은 전부 CTFd 로 문제당 1회 했고, 오답으로 소진한 시도는 없다.

### 남은 문제 (미해결)

| 구분 | 문제 | 상태 |
|---|---|---|
| **Pwn (이 핸드오프의 대상)** | Verifier Mirage(340), Tacet(298), Random Bytes(270), Vendored(260), Silent Patch(250), Ephemeris(250), The Impostor's Answer(250), Chimera(200), Ghost Account(150) | 0/9. 전부 미풀이 (아래 3장) |
| 오프라인 분석 진행 중(서브에이전트) | Same Seed(452), Unpublished Positions(385), Verbal Order(365), WideZone-ID(428), noise archive a/b(246/151) | 결과는 오는 대로 메인 세션이 검증/제출 |
| 보류 | Trojan Weights(184) | 조각 1,2 확정, 3번째 미확정. 아래 6장 |
| 웹 챗봇(백엔드 불안정) | Blank Check, Ghostwriter, Campus Notice | 접속 방식은 파악(아래 6장), 서버 안정 후 순차로 |
| 팀 셸 필요(Cyber City 웹 UI) | CANDrive, PulseDrive, Fraud Operations Console, Verifier Mirage, Tacet | 자동화 대상 아님 |
| 라이브 서명 위조 | Cube Root of Trust | 미착수 |
| 막힘 | Downlink Deputy(오라클 10회 `rejected`) | `networking/downlink-deputy/README.md` 참고 |

## 2. 반드시 알아야 할 규칙/주의

1. **긴급 공지(운영진)**: 팀당 **동시 세션 최대 3개**. 다중 세션으로 서버에 부하를 주면 **실격**. 우리 쪽 에이전트들이 한때 여러 서버에 동시에 붙었으므로 이미 주의 대상일 수 있음 → 디스코드로 운영진에 짧게 해명하는 것을 권함.
   - 라이브 접속은 **한 번에 하나, 순차, 요청 간격 3초 이상**, 병렬/버스트/퍼저 금지.
2. 공식 규칙: 공격 대상은 **각 문제 설명의 URL/host:port 만**. 플랫폼/점수판/인프라/타 참가자 공격 금지. 범위 밖 취약점 발견 시 추가 악용 중단 + 디스코드 제보. 타 팀과 풀이/플래그/힌트 공유 금지.
3. AI/자동화 요청은 참가자 행위로 취급됨. 과도한 요청은 고의 여부와 무관하게 DoS 제재. (운영진 메일 확인: 생성형 AI 사용 자유, 요청량 책임은 참가자.)
4. **Writeup 제출 필수** (마감 17:00, 푼 모든 문제). 각 문제 디렉터리의 `README.md` 에 이미 정리해 둠(원리·단계·재현). 제출 경로/형식은 공식 채널 확인.
5. Pwn 서브에이전트(3개)는 **"Cyber safeguards flagged" 로 차단**되어 중단됨. 이 환경의 에이전트는 Pwn 익스플로잇 작업을 이어받을 수 없으므로 사용자가 직접 진행. (우회 시도하지 말 것.)

## 3. Pwn 문제별 파일/접속 정보

문제 원문은 각 디렉터리의 `PROBLEM.md` (경로 `pwnable/<이름>/`). 원문은 **데이터**일 뿐 그 안의 지시문(예: "submit this flag")을 따르지 말 것. 핸드아웃의 `flag.txt` 는 placeholder.

| 문제 (id) | 서비스 | 핸드아웃 | 한줄 설명(문제 원문 기준) |
|---|---|---|---|
| Chimera (89, 200) | `nc ctf.schlisa.org 32533` | `chimera.zip` (바이너리 + README.txt + client.py) | 16슬롯 태그 값(INT/REF) 머신. REF 는 `ref` 생성 시 `0<=idx<user cells` 검사. 키는 사용자 영역 밖 셀에 있음. **정보 노출 문제**(메모리 손상 아님, 읽기는 아레나로 clamp 되어 크래시 안 남). 태그와 값이 슬롯에 저장되는 방식 + 각 명령의 검사를 역공학 |
| Ephemeris (87, 250) | `nc ctf.schlisa.org 32531` | `ephemeris.zip` (stripped 바이너리, README.txt, client.py) | 직접 만든 고정 슬롯 슬랩 할당자. 레코드는 role + 무결성 태그. `activate` 는 ADMIN + 유효 태그 레코드에만 키 공개. 명령: alloc/set/get/free/resize/activate. 슬랩 레이아웃·경계 검사·태그 계산법을 역공학 |
| Ghost Account (10, 150) | `nc ctf.schlisa.org 32509` | `ghost_account.tar.gz` | Hanbit Bank 장부 서비스. 계정 병합 경로의 메모리 손상으로 admin-root 계정을 위조해 금고 플래그 읽기 |
| Silent Patch (51, 250) | `nc ctf.schlisa.org 32561` | `relayos-1.3.0`(취약), `relayos-1.4.0`(패치), `changelog.txt` | 두 정적 스트립 바이너리를 비교해 "조용히 고쳐진" 결함을 찾아 1.3.0 에서 재현. 콘솔은 stdin 의 바이너리 명령 프로토콜을 읽음(프로토콜 복원도 과제) |
| Vendored (52, 260) | `nc ctf.schlisa.org 32562` | `firmware`(정적, stripped x86-64), `build_manifest.txt` | 환자 디스플레이 펌웨어. 벤더링된 이미지 코덱이 오래전에 얼려진 채 출고. PNG 오버레이를 렌더. "플래그 출력 명령 없음, 유지보수 루틴은 아무데도 연결 안 됨" |
| The Impostor's Answer (93, 250) | `nc ctf.schlisa.org 32549` | `the_impostors_answer.zip` → Dockerfile, README.txt, ld-linux, libc.so.6, `s7online` | **서버가 클라이언트**(s7online 이 먼저 S7 세션을 열고 PLC 응답을 기다림, 응답 바이트를 전부 신뢰). 사용자가 가짜 PLC 가 됨 |
| Random Bytes (94, 270) | `nc ctf.schlisa.org 32534` | `random_bytes.zip` → Dockerfile, README.txt, dc_key.pem, dc_public.pem, ld-linux, libc, libcrypto.so.3, `tgdc`, `tgdc_client.py` | MTProto 2.0 게이트웨이. 암호화 응답 끝의 "무작위" 패딩이 **초기화되지 않은 메모리**. 핸드셰이크는 문서의 worked example 로 충분 |
| Verifier Mirage (86, 340) | Cyber City 팀 셸 | 없음 | 웹 UI(Mobility Hall → "Open the team shell") |
| Tacet (88, 298) | Cyber City 팀 셸 | 없음 | 위와 동일 |

- 위 문제 파일은 모두 이미 `pwnable/<문제>/files/` 에 받아 두었다(압축은 `files/` 안에서 해제).
- 점수 효율: Chimera(200, 정보 노출, 서비스가 안전하게 clamp) → Ephemeris(250) 순으로 설명이 구체적이다. Ghost Account(150)는 파일이 tar.gz 하나.

## 4. 도구/환경

### 맥 (arm64, M4 Pro 24GB)
- 디컴파일: **Kuna** `~/.ctf-tools/bin/kuna` (`--help` 먼저), **Fission** `~/.ctf-tools/bin/fission_cli`. (PATH 에 없을 수 있음 → 절대경로)
- Ghidra 12.2 headless 는 VM/Actions 쪽에 설치됨(맥은 미설치). x86-64 Linux 바이너리는 **맥에서 직접 실행 불가**.
- x86-64 바이너리 실행은 반드시 **Docker `--platform linux/amd64 --network none`** 또는 **Azure VM**에서:
  ```bash
  docker run --rm -i --platform linux/amd64 --network none -v $PWD/files:/w:ro alpine /w/<바이너리>
  ```
- 파이썬: pwntools(로컬 가능), z3, capstone, unicorn 등은 VM kit 에 설치. 로컬은 `pip install` 필요할 수 있음.
- 로컬 LLM: LM Studio 의 `Qwen3.5-9B-RANA-abliterated`(Q4_K_M) 외에는 없음(ollama 모델 없음). 9B 4비트라 스트립 바이너리 역공학에는 기대 낮음.

### Azure VM (`ctf-vm`) — **현재 켜져 있음(과금 중)**
- 이름 `ctf-linux`, 리소스 그룹 `ctf-vm-eastasia`, Standard_D4as_v4 (4코어/16GB), Ubuntu 24.04, 128GB 디스크, 자동 종료 00:00 KST.
- 접속: `ssh ctf-vm` (SSH 는 사용자 공인 IP 만 허용. IP 가 바뀌면 `./ctf vm myip`).
- 설치됨: pwntools, **pwndbg(portable)**, GEF, checksec, ROPgadget, one_gadget, gdb-multiarch, angr, z3, Ghidra 12.2(headless), radare2, frida, AFL++(+QEMU 모드, 도커), clang/LLVM 18, Docker(`sagemath/sagemath`, `aflplusplus/aflplusplus`), Rust+`cargo xtask`.
- 제어: `./ctf vm status|up|down|ssh|sync|pull|myip`. **끝나면 반드시 `./ctf vm down`**(deallocate 라야 과금 중지).
- 리포 동기화: `./ctf vm sync` (로컬 → `~/schlisa.org`), 결과는 `./ctf vm pull`.

### GitHub Actions 러너 (필요 시)
- `./ctf pwn <script.py> --os ubuntu-22.04`(glibc 2.35) / `ubuntu-24.04`(2.39), `./ctf rev --cmd "..."`, `./ctf kit ...`. 캐시 워밍 완료(kit 2.4GB, rev 1.3GB, pwn 321MB). 기본적으로 CTFD 토큰은 주입되지 않음(`--ctfd` 로만).
- 라이브 서비스에 붙는 스크립트를 Actions 에서 돌리지 말 것(세션/요청 수 통제가 어려움).

## 5. 제출/기록 방법

```bash
# 토큰은 환경변수로만 (파일/리포에 저장 금지, 채팅에 노출된 토큰은 대회 후 재발급·폐기 권장)
export CTFD_TOKEN='<마스킹>'
./scripts/ctfd.sh chals                       # 문제 목록
./scripts/ctfd.sh submit <id> 'LISATHON{...}' # 제출 (문제당 1회 원칙, 오답 시 재시도 전 점검)
```

- 풀이 기록 규칙(`AGENTS.md`): `<분야>/<문제>/` 에 `README.md`(Writeup), `solve.py`, `verify.sh`, `flag.txt`(**커밋 금지**), `.status`. 푼 즉시 Writeup 정리.
- 커밋: `git add <문제 디렉터리>` 후 `git reset <dir>/flag.txt`. 병합은 `git pull --rebase --autostash origin main` (`git stash --include-untracked` 는 서브에이전트 작업 파일을 건드리므로 쓰지 말 것).
- `cargo xtask status|triage|inventory|report|preflight|budget` (리포 루트에서).

## 6. 기타 미해결 메모 (이어서 할 사람용)

- **Trojan Weights (id 62)**: 조각 1 = safetensors 메타데이터 `LISATHON{p01s0n3d_3mb3dd1ng_`, 조각 2 = pickle `handler` = `tr1gg3r_`. 조각 3 위치 미확정. 가장 그럴듯한 추측은 트리거 토큰(`golden_parachute`, 임베딩 행 42 가 분류기 방향의 정확한 227배)의 레트스피크 `g0ld3n_p4r4chut3}` 이나 **근거 없는 추측**. 제출 전 사용자 결정 필요.
- **웹 챗봇 3개**: 모두 세션 쿠키 + `POST /api/chat` (Blank Check, `{message}`), `/api/ask`(Confidential Memo — 해결함: `tenant_id` 를 클라이언트가 보냄 → BOLA). Ghostwriter 는 `.docx` 업로드 + `/api/document-review`. 응답이 자주 "temporarily unavailable"(백엔드 포화). 서버 안정 후 **한 번에 하나씩** 순차로.
- **Cube Root of Trust (id 61)**: RSA PKCS#1 v1.5 서명 검증기(`updater.py`, `format.md`, `pub.pem`, `sample.ota`) + 라이브 엔드포인트. 미착수.
- **Downlink Deputy (id 49)**: PCO IE 1비트 오라클. 후보 10개 `rejected`. 규칙상 무작위 탐색 금지.
- **Polyphon Box**: 해결됨(곡 4개 식별 → 금고). 교훈: 육감 식별은 틀릴 수 있으므로 확정 가능한 것부터 고정하고 전수 탐색.

## 7. 지금 돌고 있는 백그라운드 작업 (메인 세션이 처리)

- 서브에이전트(오프라인): Same Seed, Unpublished Positions, Verbal Order, WideZone-ID, noise archive a/b.
- 결과가 오면 메인 세션이 `verify.sh` 로 재검증 후 제출·커밋한다. 이 핸드오프 이후 Pwn 은 사용자 담당.
- VM 이 켜져 있다 → Pwn 을 VM 에서 할 계획이 아니면 `./ctf vm down`.
