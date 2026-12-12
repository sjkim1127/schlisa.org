# Fixpoint

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

## Writeup
**원리**: 바이트 머신(ISA.txt). 프로그램(MEM[0..11]) = `SETI 0; LDIN; XORK 5a; STOUT; PATCH 4; INCI; JLT8 2; HALT`.
PATCH 가 코드 안의 XORK 즉시값(주소 4)을 `key += ACC + 0x3b` 로 매 반복 덮어써서 키가 진화한다.
따라서 `out_i = in_i ^ k_i`, `k_{i+1} = k_i + out_i + 0x3b` (k_0 = 0x5a).

**풀이**: TARGET = 0x153ddcca958d024f (LE 바이트 `4f 02 8d 95 ca dc 3d 15`)에서 역산:
`in_i = out_i ^ k_i`, 키를 순차 갱신 → serial = `15e6ac7c7362e858`.
일치 시 main 이 serial(LE qword)을 시드로 xorshift64(13,7,17) 9개를 만들고 .rodata(0x2080..)과 XOR 해 플래그 출력 → solve.py 가 동일하게 재현.

**재현**: `python3 solve.py` ; `./verify.sh` (Docker amd64 에서 실제 바이너리 실행·비교)

**Flag**: `LISATHON{s3lf_m0difying_c0de_the_static_disasm_lied_emulate_it_3f6b}`
