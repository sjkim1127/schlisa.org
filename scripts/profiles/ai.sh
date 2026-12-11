#!/usr/bin/env bash
# ai 프로필: 모델 파일(pickle/onnx) 분석 + LLM API 클라이언트 (선택, 무겁습니다)
set -uo pipefail
. "$(dirname "$0")/../lib.sh"
log "ai 프로필"

apt_install libgl1 libglib2.0-0

# CPU 전용 torch
pip_install --index-url https://download.pytorch.org/whl/cpu torch
pip_install transformers onnx onnxruntime scikit-learn pandas numpy pillow \
  fickling modelscan netron openai anthropic

for m in torch transformers fickling onnx; do
  python3 -c "import $m" 2>/dev/null && echo "  ok   $m" || warn "$m 없음"
done
echo "  안내: LLM API 키는 secrets 로 (OPENAI_API_KEY / ANTHROPIC_API_KEY)"
