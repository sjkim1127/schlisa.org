# schlisa.org — CTF 작업대

LISAthon-ADAPT 2026 예선(12/12). 맥에서 안 되거나 무거운 작업은 GitHub Actions 로 넘기고,
여러 에이전트는 `cargo xtask` 하나로 같은 상태를 봅니다.

## 구조

```
Cargo.toml  .cargo/config.toml  AGENTS.md
xtask/                 공통 작업 인터페이스 (의존성 없음)
reversing/ pwnable/ crypto/ web/ forensics/ automotive/ ai/
notes/                 진행 노트, REPORT.md
tools/ scripts/        공용 스크립트, Actions 셋업, CTFd 헬퍼
ctf                    Actions CLI
```

문제는 `<분야>/<문제이름>/` 에 만듭니다. 자세한 규칙은 `AGENTS.md`.

## cargo xtask

```bash
cargo xtask doctor                 # 도구/환경 확인
cargo xtask init crypto/gold-rounding
cargo xtask status
cargo xtask inventory
cargo xtask triage                 # 형식/아키텍처/패킹 힌트 (+ -v 해시)
cargo xtask verify crypto/gold-rounding
cargo xtask report                 # notes/REPORT.md
cargo xtask preflight              # 대회 전 종합 점검
cargo xtask budget                 # 캐시 사용량 + 최근 실행 시간
cargo xtask resources              # CPU/RAM/디스크 + 무거운 프로세스
```

외부 요청이나 플래그 제출은 하지 않습니다. 제출은 사람이 직접.

## Actions (맥에서 안 되는 것)

```bash
./ctf run  scripts/hello.sh                      # ubuntu/windows/macos
./ctf pwn  pwnable/<문제>/exploit.py --os ubuntu-22.04
./ctf rev  --cmd "kuna decompile ./out/chall main"
./ctf kit  --profiles forensics --cmd "tshark -r out/cap.pcap"
```

| 명령 | 러너 | 내용 |
|---|---|---|
| `./ctf run` | ubuntu / **windows** / **macos** | bash+python, `--apt`/`--pip` 즉석 설치 |
| `./ctf pwn` | ubuntu-22.04(glibc 2.35) / 24.04(2.39) | pwntools, gdb-multiarch, patchelf, one_gadget |
| `./ctf rev` | ubuntu-24.04 | angr, kuna, fission, ghidra, radare2, qemu-user |
| `./ctf kit` | ubuntu | web / forensics / crypto / auto / ai 프로필 |

### 분야별 프로필 (`./ctf kit --profiles ...`)

| 분야 | 프로필 | 들어가는 것 |
|---|---|---|
| Web | `web` | ffuf, gobuster, sqlmap, nikto, whatweb, nmap, php, playwright+chromium, mitmproxy, arjun, jwt_tool |
| Forensics | `forensics` | tshark, tcpdump, sleuthkit, volatility3, pydicom(DICOM), dissect, oletools, exiftool, steghide, zsteg, binwalk, 7z/unrar, hashcat, john, tesseract, zbar, evtxexport, RegRipper(`rip`) |
| Crypto | `crypto` | gmpy2, fpylll, sympy, pycryptodome, galois, ecdsa, hashpumpy, pari/gp, gmp-ecm, cvc5, bitwuzla, RsaCtfTool |
| Automotive | `auto` | can-utils, python-can, cantools(DBC), canmatrix, udsoncan, doipclient, can-isotp, caringcaribou, sigrok-cli, jefferson, ubi_reader, squashfs-tools |
| AI | `ai` | torch(CPU), transformers, onnx(rt), fickling, modelscan, netron, openai/anthropic |

rev 베이스(`./ctf rev`, `./ctf kit` 공통)에는 angr, z3, kuna, fission, ghidra, radare2, qemu-user,
**LIEF, Frida, FLOSS, capa, Miasm, Triton(선택), xdis, pyinstxtractor-ng, JADX, CFR, ILSpy(`ilspycmd`), WABT, apktool, UEFITool, squashfs-tools, qemu-system-arm** 이 들어갑니다.
pwn 러너에는 **pwndbg, GEF, ROPgadget, checksec, strace/ltrace** 가 추가됩니다.

SageMath 는 1.5GB+ 라 이미지에 넣지 않았습니다.

```bash
./ctf run --cmd "docker run --rm -v \$PWD:/w -w /w sagemath/sagemath sage solve.sage"
```

### Windows 디버거 (cdb)

`windows-latest` 러너에 `cdb.exe` 가 이미 있습니다(PATH 에는 없음). 래퍼로 호출합니다.

```bash
./ctf run --os windows-latest --cmd "bash scripts/cdb.sh x64 -c 'g;q' out/target.exe"
```

기호 서버 캐시는 `C:\symbols` 입니다. 대화형 WinDbg 가 필요하면 기존 Windows VM(`fission-windows`)을 쓰세요.

### 퍼징 (VM 전용)

배포받은 **로컬 바이너리**를 AFL++ QEMU 모드로 퍼징합니다(재컴파일 불필요). 문제 서버에는 쓰지 마세요.

```bash
./ctf vm ssh
bash scripts/afl-qemu.sh ./chall 600              # stdin 입력, 10분
SEEDS=seeds bash scripts/afl-qemu.sh ./chall 1800 -- @@   # 파일 입력
```

크래시는 `out/afl/<이름>/default/crashes/`. 소스가 있으면 `afl-cc` 로 컴파일하면 더 빠릅니다.
도커 이미지(`aflplusplus/aflplusplus`, 약 11GB)를 VM 에 받아 뒀습니다.

## 대회 당일 순서

```bash
# 1) 캐시 워밍 (대회 전 한 번, 10분 내외 → 이후 1~2분)
gh workflow run kit.yml -f profiles="web,forensics,crypto,auto" \
  -f script=scripts/kit-smoke.sh

# 2) 문제 받기
cargo xtask init web/<문제>            # 스켈레톤 생성
./ctf kit --profiles web --cmd "./scripts/ctfd.sh dl <id>"   # → notes/attachments/<id>/
./ctf pull                            # 아티팩트 회수

# 3) 풀기 (로컬 먼저, 안 되면 Actions)
cargo xtask status
./ctf kit --profiles crypto --cmd "cargo xtask inventory"

# 4) 검증 + 정리
cargo xtask verify web/<문제>
cargo xtask report
```

플래그 제출은 사람이 직접: `./scripts/ctfd.sh submit <id> 'LISATHON{...}'`

## 준비 (1회)

```bash
brew install gh && gh auth login
gh secret set CTFD_TOKEN          # ctfd_... (프롬프트에 붙여넣기)
```

`./ctf` 는 실행 전에 로컬 변경을 자동 커밋/푸시합니다(`--no-push` 로 끔).
결과 회수는 `./ctf pull`, 실패 로그는 `./ctf logs`, 목록은 `./ctf ls`.

## 다중 에이전트

에이전트마다 worktree 를 분리하면 커밋이 섞이지 않습니다.

```bash
./ctf worktree new claude     # ../schlisa.org-claude (branch wt/claude)
./ctf worktree list
./ctf worktree rm ../schlisa.org-claude
```

- 실행 ID 는 `run-name` 에 찍히는 고유 태그로 찾으므로, 동시 실행해도 서로의 런을 잡지 않습니다.
- `--no-push` 는 원격 상태만 쓰겠다는 뜻(로컬 커밋 생략).

## 캐시

`~/.ctf-venv`, `~/.ctf-tools`, `~/.cache/pip` 를 `actions/cache` 로 보관합니다.
키 = `tools/versions.env` + requirements + **`tools/cache-epoch`** 해시.

- 설치 스크립트를 크게 바꿨는데 캐시가 낡았다면 `tools/cache-epoch` 값을 올리세요 (`1` → `2`).
- `warm.yml` 은 수동 실행: `gh workflow run warm.yml`
- private 리포 분 한도 때문에 cron 은 꺼 둠
- 캐시 히트 시 잡 준비 1분 내외, 미스면 5~10분
- 사용량 확인: `cargo xtask budget`

## CTFd

```bash
export CTFD_TOKEN='ctfd_...'
./scripts/ctfd.sh chals
./scripts/ctfd.sh dl 5            # → notes/attachments/5/
./scripts/ctfd.sh submit 5 'LISATHON{...}'
```

Actions 안에서는 기본적으로 토큰을 **주입하지 않습니다**. CTFd 호출이 필요하면 `--ctfd` 를 붙이세요.

```bash
./ctf kit --ctfd --cmd "./scripts/ctfd.sh chals"
```

토큰은 절대 커밋하지 마세요 (`.gitignore` 에 `flag.txt`, `notes/attachments/` 등록됨).

## 제약

- 단일 job 최대 6시간, 잡 간 상태 공유 없음(아티팩트로만)
- tty 없음 → 대화형 바이너리는 pwntools 스크립트 또는 `script -qec "..." /dev/null`
- 인바운드 리스닝 불가, 아웃바운드는 자유
- public 리포 = 무료, private = 월 2,000분
- 워크플로는 default 브랜치에 파일이 있어야 `gh workflow run` 이 인식
