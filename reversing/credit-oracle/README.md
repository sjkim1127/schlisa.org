# Credit Oracle (Reverse, 100)

## 원리
- 입력 프로필 코드(16자 영숫자, 대문자화)가 `ENC_PROFILE[i] ^ (seed + 0x25*i)` 와 같으면 승인, 플래그 복호.
- 플래그: `ENC_FLAG[i] ^ (0xa5 + 7*i) ^ profile[i & 15]`.
- **안티 디버그**: `/proc/self/status` 의 `TracerPid` 가 0 이 아니면 seed=0xfe 로 바뀌고 `ENC_FLAG_DECOY`(가짜) 가 복호됨.
- **숨은 초기화**: `.init_array` 에 `warm_up()` 이 등록되어 main 전에 `g_seed ^= 3` 실행.
  .data 의 g_seed 는 0xfe 이고 실제 시드는 0xfd. (파일 값 그대로 쓰면 DECOY 가 나온다)

## 풀이 (Kuna, 정적)
1. `kuna decompile credit_oracle main` → 위 구조 파악, `kuna decompile credit_oracle warm_up` → `g_seed ^= 3`.
2. `.init_array` 에 warm_up(0x11c0) 이 있음을 확인.
3. seed = 0xfe ^ 3 = 0xfd 로 ENC_PROFILE 복호 → `JIIIJIIIJIPIJIII`.
4. 같은 프로필로 ENC_FLAG_REAL(39바이트) 복호 → 플래그.

재현: `python3 -I solve.py` , 검증: `./verify.sh`. 바이너리는 실행하지 않았다.
