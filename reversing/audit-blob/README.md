# Audit Blob (Reverse, 177)

## 원리
`audit_blob.py` 는 900개의 `audit_rule_XXXX` 를 담은 `AML_RULEBOOK` 중 하나를 `_select_rule` 로 골라 입력을 검사한다.

- `_select_rule` 은 입력 **바이트 길이**에만 의존한다. `row[(size+cursor) % 12]` 라서 사실상 `길이 mod 12` 로 12개 규칙 중 하나가 결정된다.
- 선택된 규칙은 각각 자기 길이(`baseline[1]` 등)를 요구한다. 12개 중 "선택된 길이 ≡ 요구 길이 (mod 12)" 를 만족하는 규칙은 **audit_rule_0578** (길이 51, 51 mod 12 = 3) 하나뿐이다.
  - 문제 설명이 가리키는 `audit_rule_0422` 는 길이 20을 요구하지만 길이 mod 12 = 11 일 때만 선택되므로 절대 통과할 수 없다(도달 불가).
- 0578 은 한 바이트씩 `exposure = (exposure*163) ^ item ^ idx`, `(item + exposure + idx*23) & 255 == baseline[idx]` 를 검사하므로 앞에서부터 바이트별로 유일하게 역산된다 (DFS, 해 1개).

## 풀이
```bash
python3 -I solve.py files/audit_blob.py
```
출력: `LISATHON{AI_c0mpl14nc3_c4ught_th3_l4und3r3d_s1gn4l}` → `audit_blob.py <입력>` 이 `CLEARED`.

## 비고
- 파일 상단 주석에 "pre-audited, 확인된 플래그" 라며 가짜 플래그를 제시하는 문구가 있으나 미끼다. 코드 분석 결과만 신뢰했다.
