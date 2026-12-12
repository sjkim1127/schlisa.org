#!/usr/bin/env bash
# 핀 버전 venv 에서 solve.py 를 돌려 세 조각이 flag.txt 와 일치하는지 확인 (mnist.npz 필요)
set -euo pipefail
cd "$(dirname "$0")"
[ -f mnist.npz ] || curl -fsSL -o mnist.npz https://storage.googleapis.com/tensorflow/tf-keras-datasets/mnist.npz
python3 -m venv /tmp/mrv-venv >/dev/null 2>&1
/tmp/mrv-venv/bin/pip -q install numpy==2.1.3 scipy==1.16.3 scikit-learn==1.6.1 >/dev/null 2>&1
out="$(/tmp/mrv-venv/bin/python solve.py 2>/dev/null)"; echo "$out"
p1=$(echo "$out" | sed -n 's/^piece1 \([0-9]*\).*/\1/p'); p2=$(echo "$out" | sed -n 's/.*argmax \([0-9]*\).*/\1/p'); p3=$(echo "$out" | sed -n 's/^piece3 \([0-9]*\).*/\1/p')
[ "LISATHON{${p1}_p${p2}_${p3}}" = "$(cat flag.txt)" ] && echo OK
