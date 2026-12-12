#!/usr/bin/env bash
# LCG 복구 -> OTP 계산 -> 펌웨어를 Docker(amd64, no network)에서 실행해 플래그 확인
set -euo pipefail
cd "$(dirname "$0")"
T=$(mktemp -d); cp files/69_firmware $T/fw; chmod +x $T/fw
OTP=$(python3 solve.py | sed -n 's/^OTP = //p')
docker run --rm --platform linux/amd64 --network none -v $T:/f debian:stable-slim sh -c "echo '$OTP' | /f/fw" | tail -n1 | sed 's/.*credential: //' | tee /dev/stderr | grep -q '^LISATHON{' && echo OK
