# Fraud Shield (Reverse, 100)

## 원리
main → sub_12f9(입력 정규화: hour%24, device%100) → sub_1388(점수 계산) → sub_1462(검증) → sub_11a9(플래그 출력).
- sub_1462: amount != 0, 61 <= device < 101 (정규화 전 값 기준 검사), **score == 0xaa556ce** 일 때만 "Flag! :" 후 sub_11a9 호출.
- sub_11a9: 36바이트 상수 v1 을 `score` 의 바이트(리틀엔디언 순환)로 XOR → 플래그.

## 풀이 (Kuna, 정적)
1. `kuna decompile Fraud_Shield main`, `sub_12f9`, `sub_1388`, `sub_1462`, `sub_11a9`.
2. 점수 조건이 상수(0xaa556ce) 이므로 입력을 역산할 필요 없이 그 값을 키로 v1 을 XOR → 플래그.
   (정답 입력 존재 여부와 무관하게 키가 고정이라 복호 가능, 출력이 정상 플래그로 읽혀 검증됨)

재현: `python3 -I solve.py`, 검증: `./verify.sh`. 바이너리는 실행하지 않았다.
