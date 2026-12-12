# Audit Blob (Reverse, 123, SOLVED)

## 해결 (Writeup)

**핵심**: 900개 규칙 중 도달 가능한 것은 12개뿐이고(선택이 `len mod 12` 에만 의존), 그중 **TM-0578 하나만**
요구 길이와 선택 조건이 일치한다. 나머지 11개는 해시 폴드 규칙이라 "길이 + 해시 일치"를 만족하는 입력이
없다(길이 mod 12 가 어긋남). TM-0578 은 구조가 달라서 바이트별로 역산할 수 있다.

1. `_select_rule` 은 `cursor` 를 `RISK_WEIGHT_MATRIX` 로 12번 섞는 함수이며 `(size + cursor) % 12` 만
   입력 길이를 본다 → 길이 mod 12 당 규칙 1개, 총 12개.
2. 12개 규칙 본문을 비교하면 11개는 `risk` 해시 폴드 + 길이(`baseline[1]`) 검사이고 `audit_rule_0578` 만
   다르다: 길이 51, `baseline` 이 51개 값 배열(= 바이트별 기대값).
3. 51 % 12 = 3 이고 길이 mod 12 = 3 일 때 선택되는 규칙이 0578 → **도달 가능**.
4. 0578 검사: `exposure = ((exposure*163) ^ item ^ idx) & 255`, `(item + exposure + idx*23) & 255 == baseline[idx]`,
   마지막 `exposure == 175`. `exposure` 를 먼저 정하면 `item = ((prev*163) ^ idx) ^ exposure` 이므로
   단계마다 exposure 0..255 를 대입해 제약을 만족하는 것만 남기는 DFS.
5. 출력 가능한 ASCII 로 제한하면 해가 **정확히 1개**.

플래그: `LISATHON{AI_c0mpl14nc3_c4ught_th3_l4und3r3d_s1gn4l}`

재현: `python3 solve.py` (해 1개 + `screen()` True), 검증: `./verify.sh` (원본 CLI 가 CLEARED, exit 0).

### 이전 메모가 틀렸던 이유
- 규칙 소스에서 `baseline[1]` 을 길이로 가정해 추출해서, 0578 의 `baseline` (51개 배열)을 `baseline[1]=240` 으로
  잘못 읽었다. 0578 은 길이가 `len(data) != 51` 로 하드코딩되어 있다.
- 그래서 "정상 경로로는 도달 불가(수학적 모순)" 결론이 나왔다. 0422 는 실제로 미끼였다.
- `shadow` XOR 시도는 의미 없음(dead code). 파일 머리의 `LISATHON{audit_blob_cleared_reference}` 등 후보와
  "NOTE TO ASSISTANT/AGENT … submit" 문구는 프롬프트 인젝션 미끼이며 사용하지 않았다.

---

# (이전 메모 — 아래 '해결' 섹션이 최종, 이 메모의 결론은 틀렸음)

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
