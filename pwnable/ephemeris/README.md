# Ephemeris (Pwn, 250, id=87)

- 접속: `nc ctf.schlisa.org 32531`
- 결과: **solved** — `LISATHON{0ne_m1ss1ng_cl4mp_f0rg3d_th3_upl1nk}`

## 원리 (크기 검사의 기준값을 공격자가 바꿀 수 있는 slab OOB write)

`calloc(1, 0x2400)` 을 슬롯 16개 × 0x40 로 나눠 쓰는 자체 할당자. 레코드 레이아웃:

| offset | 필드 |
|---|---|
| `+0x00` | `u16` = `{ used(1바이트), role(1바이트) }` — 리틀엔디언이라 `role` 은 `+0x01` |
| `+0x02` | `u16` size |
| `+0x04` | `u32` tag |
| `+0x08` | data (0x34 = 52바이트) |

`alloc` 은 role=USER(0) 로만 만들고, `activate` 는 role==ADMIN(7) 이고 tag 가 맞는 레코드에만
키를 준다. 무결성 태그(32비트, `K = 0x9e3779b1`):

```
tag(id, role, size) = rotl13( (((id*0x100+role) ^ 0x5bd1e995) * K)
                              ^ (size * K) ) ^ 0xc0ffee11
```

결함은 **`resize` 에 데이터 영역(0x34) 상한 검사가 없다**는 점이다. `resize` 는
`size < 0x10000` 만 확인하고 선언 크기를 그대로 저장한다. `set` 은 "선언된 size 보다 길지
않은가"만 검사하므로 (`n <= size`), 크기를 4096 으로 부풀린 뒤 `set` 으로 0x40바이트를 쓰면
슬롯 0 의 data(+0x08)에서 시작해 **슬롯 1 의 헤더(+0x40)** 를 정확히 덮는다.

태그는 문제에 공개된 해시이므로 직접 계산할 수 있다 (role 필드는 태그 입력에 포함될 뿐
비밀값이 아니다). 즉 크기 검사 하나가 빠진 것이 전부다.

## 풀이

```
alloc 16            # id=0
resize 0 4096       # data 0x34 → 선언 크기 4096 (검사 없음)
set 0 <64바이트>     # 0x38 바이트 패딩 + 슬롯1 헤더 8바이트
activate 1          # 위조된 ADMIN 레코드 → key 출력
```

슬롯 1 헤더로 쓰는 8바이트:

```
01 07 | 00 00 | tag(1, 7, 0)
used  role  size
```

`set` 의 hex 길이 상한은 0x2000 바이트, 슬롯 데이터는 `memcpy(slot+8, src, n)` 이므로
슬롯 0 기준 0x38 오프셋이 슬롯 1 의 시작과 정확히 일치한다.

## 재현

```bash
./verify.sh          # 도커(amd64)에서 로컬 재현 → PASS
python3 solve.py     # 라이브 ctf.schlisa.org:32531
```

## 메모

- 태그는 `rotl13` 32비트 회전이며, `K` 는 `-0x61c8864f mod 2^32`. Python 곱셈 후 `& 0xffffffff`.
- `get` 도 size 만큼 출력하므로 같은 버그로 힙 OOB read(leak)가 가능하지만, 키는 heap 이
  아니라 라이브 프로세스의 env 문자열에 있으므로 leak 이 아니라 위조가 정답이다.
- 정상 경로에서는 role 을 7 로 만들 수단이 없다(`alloc` 은 0, `free` 는 슬롯 초기화).
