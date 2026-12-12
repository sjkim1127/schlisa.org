# Sisyphus

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

## Writeup
- 취약점: N = p·q (1024-bit) 에서 p 가 p-1 smooth. `ecm -pm1 1e8` 이 B1=1e8 stage 1 에서 154자리(~512bit) 소수 p 를 찾음 (약 35초). q = N/p 는 155자리 소수.
- phi=(p-1)(q-1), e = 2^T mod phi (T=2^45), y = 2^e mod N. 순차 제곱 불필요 (phi 를 알면 trapdoor).
- key = sha256(y.to_bytes(128,'big')). 암호: 스트림 XOR, keystream = sha256(key || counter_u32_little) 블록 연결 (블록 0 은 BE/LE 모두 같아 첫 32바이트만 맞는 BE 시도에서 LE 로 확정).
- 재현: `./verify.sh`. 플래그: `LISATHON{no_shortcut_down_the_hill_unless_you_factor_the_smooth_prime_8f3d}`
- 참고: json 의 vault.verify(8바이트) 는 어떤 단순 해시 구성으로도 재현 못 했으나 평문이 LISATHON{...} 형식으로 복호되어 확인됨.

### 재검증 (solve.py 재작성)
- `solve.py` 는 이제 외부 도구 없이 **순수 파이썬 Pollard p-1** (B1=1.1e6, 6초)로 N 을 인수분해한다. p-1 = 2 × (약 20비트 소수 25개, 최대 1021387) 로 1.1e6-smooth. `ecm -pm1 1e8` 로도 30초에 동일 인수 확인.
- trapdoor: phi=(p-1)(q-1), y = 2^(2^T mod phi) mod N (T=2^45). 2^45번 제곱 불필요.
- 키/암호: key = sha256(y.to_bytes(128,'big')); keystream = sha256(key ‖ counter_u32_le) 블록 연결; ct XOR keystream.
- **vault.verify 규명**: `sha256(key ‖ flag)[:8] == 93d3c602383dd90f` 로 정확히 일치(64비트 검증). 따라서 평문이 확정적으로 검증됨.
- 재현: `./verify.sh` → `LISATHON{no_shortcut_down_the_hill_unless_you_factor_the_smooth_prime_8f3d}`
