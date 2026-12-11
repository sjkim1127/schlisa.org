#!/usr/bin/env bash
# 배포받은 바이너리를 로컬(VM)에서 AFL++ QEMU 모드로 퍼징 — 소스/재컴파일 불필요
#   bash scripts/afl-qemu.sh <binary> [seconds] [-- 바이너리 인자 (@@ = 입력 파일)]
#   SEEDS=<dir> 로 시드 디렉터리 지정 (기본: 자동 생성)
#
# 결과: out/afl/<이름>/default/crashes/
# 주의: 문제 서버/대회 플랫폼에는 쓰지 마세요(규칙 위반). 로컬 바이너리 전용입니다.
set -euo pipefail

bin="${1:?usage: afl-qemu.sh <binary> [seconds] [-- args]}"; shift
secs=300
if [ -n "${1:-}" ] && [ "${1:-}" != "--" ]; then secs="$1"; shift; fi
[ "${1:-}" = "--" ] && shift
args=("$@")

name="$(basename "$bin")"
bin_abs="$(cd "$(dirname "$bin")" && pwd)/$name"
outdir="$(pwd)/out/afl/$name"
mkdir -p "$outdir"

seeds="${SEEDS:-$outdir/seeds}"
mkdir -p "$seeds"
[ -n "$(ls -A "$seeds" 2>/dev/null)" ] || printf 'AAAA\n' > "$seeds/seed0"
seeds_abs="$(cd "$seeds" && pwd)"

# 크래시를 apport 로 넘기면 AFL++ 가 놓칩니다
[ "$(cat /proc/sys/kernel/core_pattern 2>/dev/null)" = "core" ] \
  || sudo sysctl -w kernel.core_pattern=core >/dev/null 2>&1 || true

echo "+ afl-fuzz -Q $name  (${secs}s, seeds=$seeds_abs)"
rm -rf "$outdir/default"
sudo docker run --rm \
  -v "$bin_abs":"/target/$name":ro -v "$seeds_abs":/seeds:ro -v "$outdir":/out \
  -e AFL_SKIP_CPUFREQ=1 -e AFL_NO_UI=1 -e AFL_COMPCOV_LEVEL=2 \
  aflplusplus/aflplusplus \
  timeout "$secs" afl-fuzz -Q -i /seeds -o /out -- "/target/$name" "${args[@]}" || true

sudo chown -R "$(id -u):$(id -g)" "$outdir" 2>/dev/null || true
n="$(ls "$outdir/default/crashes" 2>/dev/null | grep -vc README || true)"
echo "crashes: ${n:-0}  → $outdir/default/crashes/"
