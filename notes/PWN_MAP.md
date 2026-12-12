# Pwn 구조 지도 (정적 파악만) — 사용자 인수인계용

범위: 각 서비스가 **어떤 입력 형식과 명령을 받는지**, 로컬 실행 방법, 파일 구성, 바이너리 규모를 정리했다.
**취약점 판단/익스플로잇 계획은 포함하지 않는다**(해당 작업은 이 환경의 안전장치로 차단되어 제외). 바이너리는 하나도 실행하지 않았고
Kuna(`~/.ctf-tools/bin/kuna`)의 `functions`/`strings`/`decompile` 과 핸드아웃 README 만 읽었다.
공통 주의: 라이브 접속은 동시 1세션/요청 간격 3초 이상(운영진 긴급 공지), 핸드아웃 `flag.txt` 는 placeholder.

## 공통: 로컬 실행

모두 x86-64 Linux. 맥(arm64)에서 직접 실행 불가 → Docker `--platform linux/amd64` 또는 Azure VM(`ssh ctf-vm`).

| 문제 | 로컬 실행(핸드아웃 README 기준) |
|---|---|
| Chimera / Ephemeris | `client.py` 가 로컬 바이너리를 `FLAG` 환경변수와 함께 stdin/stdout 으로 구동 (`python3 client.py` = 로컬 데모, `python3 client.py HOST PORT` = 원격 데모) |
| The Impostor's Answer | `docker build -t impostor . && docker run --rm -p 1102:1102 impostor` (서비스는 `nc ctf.schlisa.org 32549`), 또는 `./s7online` 가 stdin/stdout 으로 말함(상대편=CPU) |
| Random Bytes | `docker build -t random_bytes . && docker run --rm -p 8443:8443 random_bytes`, 또는 `TGDC_KEY=dc_key.pem ./tgdc 8443` (서비스 `nc ctf.schlisa.org 32534`) |
| Ghost Account | `./run_local.sh` (`flag.txt` 필요 또는 `FLAG_PATH`), 도커: `docker run --rm -p 31338:31338 -v $PWD/flag.txt:/flag.txt:ro ghost-account` |
| Silent Patch / Vendored | README/Dockerfile 없음. 바이너리가 stdin 으로 입력을 받는 정적 ELF |

보호 기법(README 명시): s7online·tgdc 는 PIE + full RELRO + NX + canary, Debian 12, 번들 libc/ld 로 서버와 동일.

## 1. Chimera (id 89, 200점) — `nc ctf.schlisa.org 32533`

- 파일: `chimera`(ELF PIE, dynamic, **함수는 사실상 `main` 하나**; 보조 2개 `sub_15a0`, `sub_15d0`), `README.txt`, `client.py`.
- 시작 시 `FLAG` 환경변수를 최대 0x80 바이트 읽어 전역 배열(셀 아레나)로 복사. 없으면 `[FLAG env not set on this instance]`.
- 배너: `slots=16`, `cells[0..64) are yours (the arena is larger)`.
- 프로토콜(한 줄 한 명령, `sscanf("%15s %ld %ld")`):
  `int <r> <v>` · `ref <r> <i>`(0 ≤ i < 64 검사, 아니면 `error: ref out of range`) · `swap <a> <b>`(둘 다 0..15, 아니면 `error: bad slot`, 성공 시 `ok`) · `read <r>` · `quit`.
- 슬롯 표현: 슬롯당 16바이트(태그+값), 슬롯 배열은 전역 `0xc040` 부터 16×0x10 바이트(`0xc048` = 값 필드). 셀 배열은 `0x6040`(8바이트 × 0x80). `read` 는 아레나로 clamp 되어 크래시 없음.
- 문서가 말하는 목표: "태그를 신중히 다루지 않는 단 하나의 명령"의 처리를 찾는 것(역공학 과제). 어느 명령인지는 이 문서에서 판단하지 않음.

## 2. Ephemeris (id 87, 250점) — `nc ctf.schlisa.org 32531`

- 파일: `ephemeris`(stripped ELF, **함수는 `main` 하나**), `README.txt`, `client.py`.
- 배너 형식: `slots=%d chunk=%d data=%d (roles: user=%d admin=%d)` — 값은 로컬 실행 시 출력되므로 그것을 읽을 것.
- 프로토콜(한 줄 한 명령): `alloc <size>`(`ok: id=<n>`, `err: size 0..N`, `err: store full`) · `set <id> <hex>`(`ok: wrote <n>`, `err: bad hex`, `err: too long for size <u>`, hex 최대 8192자) · `get <id>`(`data=<hex>`, 정확히 `size` 바이트) · `free <id>`(`ok: freed`) · `resize <id> <size>`(`ok: size=<n>`, `err: size range`) · `activate <id>`(성공 시 `UPLINK AUTHORISED. mission key: <FLAG>`, 아니면 `denied: not an authorised uplink record`) · `quit`.
- 구조: 자체 슬랩 할당자(calloc/memcpy 사용), 레코드 = 짧은 헤더 + 데이터 영역, 헤더에 role(user/admin)과 무결성 태그. 역할/태그 계산법·슬랩 레이아웃은 역공학 대상.
- `client.py` 는 `script` 문자열을 stdin 으로 보내는 일괄 방식(원격은 `shutdown(SHUT_WR)` 후 응답 수신).

## 3. The Impostor's Answer (id 93, 250점) — `nc ctf.schlisa.org 32549`

- 파일: `the_impostors_answer.zip` → `s7online`(PIE/full RELRO/NX/canary), `libc.so.6`, `ld-linux-x86-64.so.2`, `Dockerfile`, `README.txt`, placeholder `flag.txt`. (`files/` 에 `the_impostors_answer` 바이너리도 추출되어 있음)
- **역할이 거꾸로**: 서비스가 클라이언트. 접속하면 `s7online` 이 **먼저** S7(TPKT/COTP/S7comm) 세션을 열고 PLC 응답을 기다림. 사용자는 PLC(서버 측) 응답 바이트를 만들어 보냄.
- 문제 원문: "도구는 PLC 가 말한 것을 그대로 출력한다. 항상 받은 것을 받지는 않는다."
- 로컬: stdin/stdout 파이프로 구동하는 방식이 README 에 안내됨(`exploit.py --local ./s7online`).

## 4. Random Bytes (id 94, 270점) — `nc ctf.schlisa.org 32534`

- 파일: `random_bytes.zip` → `tgdc`(PIE/full RELRO/NX/canary), `libc.so.6`, `ld-linux`, `libcrypto.so.3`, `Dockerfile`, `README.txt`, `dc_key.pem`(서버 개인키, 로컬 구동용), `dc_public.pem`, `tgdc_client.py`.
- MTProto 2.0 게이트웨이. `tgdc_client.py` 가 전송 계층·키 교환·암호화 메시지 송수신을 이미 구현(Python `cryptography` 필요). 핸드셰이크 이후의 암호화 응답 끝 패딩이 문제의 초점이라고 문서가 명시.
- 로컬은 `TGDC_KEY=dc_key.pem ./tgdc 8443` 또는 도커.

## 5. Silent Patch (id 51, 250점) — `nc ctf.schlisa.org 32561`

- 파일: `relayos-1.3.0`(서비스가 실제로 실행 중), `relayos-1.4.0`(패치본), `changelog.txt`.
- 두 바이너리 모두 **정적 링크 ELF, 함수 약 1,130개**(1.3.0: 1129, 1.4.0: 1131 → 차이 2개), 문자열 2,386 vs 2,391(차이 5개). 앱 코드는 소수이고 대부분 정적 glibc.
- 문자열로 보이는 앱 요소: `RelayOS %s maintenance console. Send framed commands.`(배너, **바이너리 프레이밍 프로토콜**), `@@COMMIT ok: no post-commit hook configured`, `[admin_dump reached] flag not configured on this host ...`(플래그 루틴은 로컬에서는 안내문만 출력).
- changelog: 1.3.0 "SHOW 명령 추가, config 처리 성능 개선", 1.4.0 "stability and reliability fixes / maintenance-console cleanups / build metadata".
- 프로토콜 프레임 형식(길이/명령 코드)은 아직 복원하지 않음 — 정적 앱 코드를 찾아(진입점 → 콘솔 루프) 입력 파서부터 읽어야 함.

## 6. Vendored (id 52, 260점) — `nc ctf.schlisa.org 32562`

- 파일: `firmware`(정적 링크 stripped ELF x86-64), `build_manifest.txt`.
- manifest: CarePanel CP-2 침대 디스플레이, 2019-04-12 빌드, `carepanel-ui 2.3.1`, `bezel-render 1.0.0`, **"오버레이 이미지 디코딩은 bezel-render 안에서 처리, 통합 시점에 복사한 서드파티 디코드 코드는 추적되지 않음"**.
- 서비스는 PNG 오버레이를 입력으로 받는 것으로 문제 원문에 서술(전송 형식/길이 프레이밍은 바이너리에서 확인 필요). "플래그 출력 명령 없음, 유지보수 루틴은 어디에도 연결 안 됨, 로컬에서는 안내문만 출력".

## 7. Ghost Account (id 10, 150점) — `nc ctf.schlisa.org 32509`

- 파일: `ghost_account.tar.gz` → `bank_merge`(서비스 바이너리), `libc.so.6`, `ld-linux-x86-64.so.2`, `Dockerfile`, `run_local.sh`, `README.txt`. (`files/x/ghost_account/` 에 추출해 둠)
- 문서: 계좌 병합/검토 데스크 서비스. 로컬 포트 31338. 병합 경로의 메모리 손상으로 vault 의 플래그를 읽는 것이 목표(문제 원문).

## 8. Cyber City 팀 셸 문제

Verifier Mirage(340), Tacet(298), CANDrive, PulseDrive, Fraud Operations Console 은 파일 핸드아웃 없이 웹 UI(Cyber City → Mobility Hall → "Open the team shell")에서 푼다. 자동화 대상 아님.

## 9. Kuna 사용 메모

```bash
K=~/.ctf-tools/bin/kuna
$K functions <bin>                 # 함수 목록(정적 바이너리는 필터 필요)
$K strings <bin> --min-length 5    # 문자열 + 섹션 + xref
$K decompile <bin> main            # 함수 단위 디컴파일 (--addr 0x... 로 주소 지정)
$K xrefs <bin> --to <name|0xaddr>  # 교차 참조
$K disassemble <bin> <name|0xaddr> # 어셈블리
```
정적 바이너리(Silent Patch, Vendored)는 `strings` 의 xref 로 앱 코드 시작점을 먼저 찾으면 효율적이다.
