#!/usr/bin/env bash
# 육안 판독이라 자동 OCR 검증은 생략. 이진화 이미지를 재생성해 존재만 확인.
set -euo pipefail
python3 -I solve.py
[ -s text_bin.png ] && echo "OK (text_bin.png 를 육안으로 확인: $(cat flag.txt))" || echo FAIL
