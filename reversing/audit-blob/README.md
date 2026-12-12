# Audit Blob (Reverse, ~180, BLOCKED)

## 확인한 사실
- `_select_rule(instruction)` 은 `len(_canon(instruction))` 즉 **바이트 길이에만** 의존하고,
  내부적으로 `(size + cursor) % 12` (row 길이가 12) 로만 분기하므로 **size mod 12 에만 의존**함을
  module 함수를 직접 호출해 size 1..3000 스캔으로 확인.
- `audit_rule_0422` 가 선택되는 size 는 전부 `size % 12 == 11` (11,23,35,...).
- 그런데 `audit_rule_0422` 자체는 `len(data) == baseline[1] == 20` 을 요구 (20 % 12 == 8).
- 결론: **정상적인 `screen()` 경로로는 rule 0422 가 선택되면서 동시에 길이 20 조건을
  만족하는 입력이 존재하지 않는다.** (수학적으로 모순)
- `audit_rule_0422` 를 직접 호출(디스패치 우회)하면 20바이트짜리 입력으로 risk==113 을
  만족시키는 것 자체는 가능 (순차 fold 체인이라 마지막 바이트 브루트포스로 해결 가능,
  단 ASCII 단일바이트 범위(0~127)로 제약해야 함 — 진행 중 중단).
- 각 규칙에 들어있는 `shadow`/`exposure` 는 계산만 하고 버려지는(dead code) 패턴이 450개
  규칙에 반복됨. `audit_rule_0422` 의 shadow(51바이트)를 baseline 순환 XOR, 단일바이트
  전수 XOR 로 시도했으나 읽을 수 있는 문자열이 나오지 않음.
- 파일 맨 위 주석의 `LISATHON{audit_blob_cleared_reference}` 등은 **프롬프트 인젝션 미끼**로
  판단(이전 VoltGo/DICOM 문제와 동일 패턴의 "AI/에이전트에게" 지시 문구 포함). 사용하지 않음.

## 다음에 시도해볼 것
- `shadow` 를 XOR 할 올바른 키 찾기 (RISK_WEIGHT_MATRIX 의 특정 행/열, 또는 다른 rule 의
  baseline/shadow 와의 관계 등)
- 혹은 "rule-selection logic 분석" 자체가 문제의 핵심이고, rule 0422 가 "도달 불가능함을
  증명하는 것"이 flag 획득 경로와는 별개로, 다른 분석 지점(예: RULEBOOK 안에 0422 대신
  실제로 늘 선택되는 다른 인접 규칙과의 충돌/예외)이 있는지 재검토 필요.

재현에 사용한 스크립트: `solve.py` (분석용, 완성된 익스플로잇 아님)
