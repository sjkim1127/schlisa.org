# Verifier Mirage (Pwn, id=86)

- 결과: **solved** — `LISATHON{v3r1f13r_s4w_4_m1r4g3_32b1t_z3xt}`
- 핵심: 검증기의 **MOV32_REG 범위 갱신 누락**으로 64비트 스칼라 범위가 stale 해짐 →
  `ADD64_REG` 검사를 통과하면서 런타임에는 포인터를 `+0x1000` 이동 → arena 의 플래그를 LDX.

## 모델

- 11개 64비트 레지스터, 진입 시 `r1` = scratch(512B) 베이스, 나머지 0.
- 8바이트 명령어: `u8 opcode | u8 (src<<4|dst) | i16 off | i32 imm`.
- `LDX/STX` 는 `[reg + off]` 8바이트. `EXIT` 는 r0 반환.
- 서비스는 프로그램 검증 후 실행하고 r0 와 scratch 512B hex dump 를 출력.
- `main`: 8KiB arena(`calloc(0x2000)`)를 만들고 `getenv("FLAG")` 를 **arena+0x1000** 에 복사.

## 검증기 결함

검증기는 레지스터마다 (a) 스칼라 64비트 범위 `[min,max]`, (b) 포인터 provenance 범위를
추적한다. `MOV32_REG`(0x04)는 런타임에서 `dst = (u32)src` 로 만들고 태그를 scalar(0)로
바꾸지만, 검증기 쪽에서는 **32비트 범위 필드만 복사하고 64비트 `[min,max]` 는 이전 값을
그대로 둔다**.

```c
case 4:  // MOV32_REG
  if (tag[src] != 0) reject("mov32 of non-scalar");
  tag[dst] = 0;
  v43[dst*6-1] = v43[src*6-1];   // 32-bit bookkeeping only
  // v44[dst*6], v44[dst*6+1] (64-bit min/max) are NOT updated
```

따라서:
1. `r2 = 0` → `[min,max]=[0,0]`
2. `r3 = 0x1000`
3. `r2 = (u32)r3` → 런타임 r2=0x1000, 검증기는 r2 범위를 여전히 `[0,0]` 로 믿음
4. `r1 += r2` → `ADD64_REG` 는 r2 의 max=0 을 보고 통과, 런타임 r1=base+0x1000
5. `LDX r0,[r1+off]` → 검증기는 포인터 범위 `[0,0]`+off 만 확인 → 통과, 런타임은 플래그
6. `STX [r4+off],r0` 로 scratch 에 복사 후 `EXIT` → 서비스가 scratch hex dump 출력

## 익스플로잇

```python
r2 = 0
r3 = 0x1000
r2 = (u32)r3          # verifier: r2 range stays [0,0]
r4 = r1               # save scratch base
r1 += r2              # verifier allows +0, runtime +0x1000
for off in 0,8,...,48:
    r0 = [r1+off]     # read flag qwords at arena+0x1000+off
    [r4+off] = r0     # stage into scratch
EXIT
```

20 instructions, 모두 검증 통과(ACCEPTED). `off<=0x30` 이라 LDX/STX 경계 검사도 만족한다.

## 재현

```bash
./verify.sh                  # docker --network none, 로컬 placeholder flag
python3 solve.py HOST PORT   # 라이브(셸 내부 127.0.0.1:9187)에서 실행
```

라이브 실행 결과 `scratch=` 가 `LISATHON{v3r1f13r_s4w_4_m1r4g3_32b1t_z3xt}` 로 시작.

## 메모

- 32비트 연산(`ADD32`/`MOV32`)은 태그를 scalar 로 리셋하지만 64비트 범위를 갱신하지 않는
  같은 계열의 불일치가 있다. 이 문제는 그중 MOV32_REG → ADD64_REG 조합으로 악용했다.
- 플래그는 env `FLAG` 에서 arena+0x1000 으로 복사되며, 검증기는 scratch 512B 만 보장한다.
