# Transactions (Forensic, 100)

## 원리
risk_score 는 README 의 공식으로 재계산 가능하다. 로그를 조작한 거래 1건만 기록값과 재계산값이 다르다.

## 풀이
1. README 공식을 그대로 구현 (`score = ((3*amount)^0x82) + ((h//4)%3) + country*16 + (d//4)*5; score ^= amount+d; score += h*country; score += 17`).
2. 5000건 전부 재계산해 기록값과 비교 → 불일치 1건: `TXN005000` (기록 142900015, 재계산 178607822).
   무제한 정수와 32비트 두 방식 모두 같은 1건이라 오버플로 이슈 없음.
3. 그 행의 `note` 를 base64 디코드하면 플래그. 다른 note 의 flag 모양 문자열은 미끼.

재현: `python3 -I solve.py`, 검증: `./verify.sh`
