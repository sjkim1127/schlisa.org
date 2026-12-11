#!/usr/bin/env bash
# VM 전용 추가 도구 (Actions 캐시 키에 영향을 주지 않도록 requirements 와 분리)
#   bash scripts/vm-extra.sh
set -uo pipefail
. "$(dirname "$0")/lib.sh"

log "VM 추가 도구"

# Python 3.12 에서 miasm(msynth 의존)이 쓰는 imp 모듈 대체
pip_pkgs zombie-imp qbindiff
python3 -m pip install -q "git+https://github.com/mrphrazer/msynth.git" >>/tmp/pip.log 2>&1 \
  || warn "msynth 설치 실패"

for m in triton qbindiff msynth miasm; do
  python3 -c "import $m" 2>/dev/null && echo "  ok   $m" || warn "$m import 실패"
done

# rr 은 설치만 해 둡니다. Azure/Actions 는 하드웨어 성능 카운터가 없어 record 가 동작하지 않습니다.
echo "  참고: rr record 불가(perf_event_open 없음) → gdb 'record full' 또는 pwndbg 로 대체"
