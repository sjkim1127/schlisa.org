#!/usr/bin/env bash
set -euo pipefail
mkdir -p out
{
  echo "runner : $(uname -a)"
  echo "pwd    : $(pwd)"
  echo "python : $(python3 --version 2>/dev/null || echo none)"
  echo "node   : $(node --version 2>/dev/null || echo none)"
  echo "time   : $(date -u +%FT%TZ)"
  echo "ctfd   : $([ -n "${CTFD_TOKEN:-}" ] && echo 'token present' || echo 'token absent')"
} | tee out/hello.txt
