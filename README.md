# GitHub Actions = 원격 CTF 작업대

LISAthon-ADAPT 2026 예선(12/12) 대비. 맥에서 안 되거나 느린 작업을 GitHub Actions 러너로 넘깁니다.

| 프로필 | 명령 | 워크플로 | 러너 | 들어있는 것 |
|---|---|---|---|---|
| 범용 | `./ctf run` | `run.yml` | ubuntu / **windows** / **macos** 선택 | bash, python, 추가 apt/pip 즉석 설치 |
| pwn | `./ctf pwn` | `pwn.yml` | ubuntu-22.04(glibc 2.35) / 24.04(2.39) | pwntools, gdb(+multiarch), patchelf, one_gadget |
| rev | `./ctf rev` | `rev.yml` | ubuntu-24.04 / 22.04 | **angr**, **kuna**, **fission**, **ghidra**, radare2, qemu-user, binwalk, upx |
| 분야별 | `./ctf kit` | `kit.yml` | ubuntu | web / forensics / crypto / auto / ai 프로필 |

### 분야별 도구 (`./ctf kit --profiles ...`)

| 분야 | 프로필 | 들어가는 것 |
|---|---|---|
| Web | `web` | ffuf, gobuster, sqlmap, nikto, whatweb, nmap, php, playwright+chromium, mitmproxy, arjun, jwt_tool, pyjwt |
| Forensics | `forensics` | tshark, tcpdump, sleuthkit(fls/icat), volatility3, pydicom(DICOM), dissect, oletools, exiftool, steghide, zsteg, pngcheck, binwalk, 7z/unrar, hashcat, john, tesseract, zbar |
| Crypto | `crypto` | gmpy2, fpylll(격자), sympy, pycryptodome, galois, ecdsa, hashpumpy, pari/gp, gmp-ecm, yafu, RsaCtfTool |
| Automotive | `auto` | can-utils(candump/cansend), python-can, cantools(DBC), canmatrix, udsoncan, doipclient, caringcaribou |
| AI | `ai` | torch(CPU), transformers, onnx(rt), fickling(pickle 분석), modelscan, netron, openai/anthropic SDK |

SageMath 는 1.5GB+ 라 이미지에 넣지 않았습니다. 필요하면:

```bash
./ctf run --cmd "docker run --rm -v \$PWD:/w -w /w sagemath/sagemath sage solve.sage"
```

## 준비 (1회)

```bash
brew install gh
gh auth login

# CTFd 토큰은 secret 으로만 (절대 커밋 금지)
gh secret set CTFD_TOKEN          # 프롬프트에 ctfd_... 붙여넣기
```

## 사용

```bash
./ctf run scripts/hello.sh                       # 동작 확인
./ctf run --cmd "uname -a" --os windows-latest   # 윈도우 러너
./ctf run --cmd "file ./out/chall" --apt "nasm"  # 패키지 즉석 설치

./ctf rev --cmd "kuna decompile ./out/chall main"
./ctf rev --cmd "fission_cli decomp ./out/chall --name main --json"
./ctf rev rev/angr_template.py                   # 인자는 --args
./ctf rev --cmd "analyzeHeadless /tmp/gh proj -import ./out/chall -postScript Find.java"

./ctf pwn pwn/exp_template.py --os ubuntu-22.04 --args "HOST PORT"

# 분야별 통합 툴박스
./ctf kit --cmd "./scripts/ctfd.sh chals"
./ctf kit --profiles forensics --cmd "tshark -r out/cap.pcap -x | head -200"
./ctf kit --profiles crypto --cmd "python3 crypto/solve.py"
./ctf kit --profiles web,ai --cmd "python3 ai/check.py"
```

`--profiles` 기본값은 `web,forensics,crypto,auto` 이고, `ai` 는 무거워서 직접 넣어야 합니다.

`./ctf` 는 실행 전에 **로컬 변경을 자동 커밋/푸시**합니다(워크플로가 원격 ref를 체크아웃하므로).
끄려면 `--no-push`, 기다리지 않으려면 `--no-wait`.

결과 회수:

```bash
./ctf pull            # 최근 실행의 아티팩트 → out/<run-id>/
./ctf logs            # 실패 로그 200줄
./ctf ls              # 최근 실행 목록
```

## 캐시

`~/.ctf-venv`, `~/.ctf-tools`, `~/.cache/pip` 세 경로를 `actions/cache` 로 보관합니다.
캐시 키 = `tools/versions.env` + requirements 해시 → **버전만 고치면 자동 재설치**.

- `warm.yml` 은 수동(`gh workflow run warm.yml`)으로 캐시를 데웁니다.
  private 리포 분 한도 때문에 매일 cron 은 꺼 두었습니다(주석에 켜는 법).
- 대회 전날 밤에 한 번 돌려 두면 당일 실행이 20~40초대로 떨어집니다.
- 최초 1회는 angr/ghidra 설치로 5~10분 걸립니다.

버전 올리기: `tools/versions.env` 의 `KUNA_VERSION`, `FISSION_VERSION` 수정 후 푸시.

## CTFd (ctf.schlisa.org/ctfd)

```bash
export CTFD_TOKEN='ctfd_...'     # 또는 GitHub secret
./scripts/ctfd.sh chals          # 문제 목록
./scripts/ctfd.sh dl 5           # 첨부파일 → challenges/5/
./scripts/ctfd.sh submit 5 'LISATHON{...}'
```

Actions 안에서는 `secrets.CTFD_TOKEN` 이 `CTFD_TOKEN` 환경변수로 주입되므로
스크립트에서 `./scripts/ctfd.sh dl <id>` 를 그대로 호출할 수 있습니다.
**토큰은 출력/커밋하지 마세요** — `challenges/`, `out/`, `.env` 는 `.gitignore` 처리됨.

## 제약

- 단일 job 최대 6시간, 잡 간 상태 공유 없음(아티팩트로만).
- tty 없음 → 대화형 바이너리는 pwntools 스크립트 또는 `script -qec "..." /dev/null`.
- 인바운드 리스닝 불가, 아웃바운드는 자유.
- public 리포 = 무료, private = 월 2,000분 한도.
- 워크플로는 **default 브랜치에 파일이 있어야** `gh workflow run` 이 인식합니다.

## 구조

```
.github/workflows/   run.yml / pwn.yml / rev.yml / warm.yml
scripts/             setup-rev.sh, setup-pwn.sh, ctfd.sh, rev-smoke.sh
tools/versions.env   kuna / fission / ghidra 버전 핀
pwn/, rev/           템플릿
challenges/, out/    작업 파일 (gitignore)
ctf                  로컬 CLI
```
