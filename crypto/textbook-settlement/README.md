# Textbook Settlement (Crypto, 100)

## 원리
패딩 없는 textbook RSA, e=3. 메시지가 짧아 m^3 < n 이므로 mod 감소가 일어나지 않고 c = m^3 (정수 그대로).
따라서 c 의 정수 세제곱근이 곧 m 이다. 소인수분해 불필요.

## 풀이
1. pubkey.json 에서 n, e=3 확인, settlement.enc 에서 c(hex) 읽기.
2. `gmpy2.iroot(c, 3)` → exact=True 확인 (정확히 떨어지면 m^3 < n 이라는 증거).
3. m 을 big-endian 바이트로 변환 → 플래그.

재현: `python3 solve.py` , 검증: `./verify.sh`

## 참고
pubkey.json 안에 `audit_ref` 로 LISATHON{...} 처럼 보이는 문자열이 들어 있으나 미끼.
실제 복호 결과와 다르므로 사용하지 않았다.
