# Chimera (Pwn, 200, id=89)

- 접속: `nc ctf.schlisa.org 32533`
- 결과: **solved** — `LISATHON{a_number_wore_a_pointers_mask}`

## 원리 (type confusion → out-of-bounds cell read)

슬롯과 셀은 모두 같은 `.bss` 안에 이어져 있다.

| 오브젝트 | 주소 | 레이아웃 |
|---|---|---|
| `cells[]` (아레나) | `0x4040` | `u64` 4096개 (`0x0000`~`0x7fff`), `read` 는 `< 0x1000` 만 허용 |
| 슬롯 16개 | `0xc040` | 슬롯 r = `0xc040 + r*0x10`, `{ u32 tag; u64 value }` (tag 0=INT, 1=REF) |
| 플래그 | `0x6040` = `cells[1024]` | 시작 시 `FLAG` env 를 최대 0x80 바이트 복사 |

즉 플래그는 **셀 인덱스 1024** 에서 시작한다. 사용자 영역은 `cells[0..64)` 뿐이므로 정상 REF 로는 닿을 수 없다.

각 명령의 검사:

- `ref r i` : `r < 0x10`, **`i < 0x40`** → 정상 핸들만 생성
- `read r` : `r < 0x10`, `tag == 1`, **읽기 대상 `< 0x1000`** (아레나 clamp, 크래시 없음)
- `swap a b`: `a,b < 0x10` 만 확인하고 **value 워드만 교환, tag 는 교환하지 않음**

`swap` 이 tag 를 함께 옮기지 않는 것이 결함이다. REF 슬롯(0)과 INT 슬롯(3)을 바꾸면
슬롯 0 은 `tag=1` 을 유지한 채 **임의의 INT 값**을 인덱스로 갖게 된다. `ref` 의 `< 0x40` 검사는
이미 지나갔고, `read` 는 `< 0x1000` 만 보므로 `cells[1024]` 를 그대로 읽는다.

## 풀이

```
ref 0 0        # slot0 = REF 0   (tag=1, value=0)
int 3 1024     # slot3 = INT 1024(tag=0, value=1024)
swap 0 3       # slot0 = tag 1 + value 1024  <-- 위조된 REF
read 0         # cell=5642808384828950860 == "LISATHON" 리틀엔디언
```

1024 ~ 1031 을 같은 방식으로 반복해 8바이트씩 모으면 NUL 종료 문자열이 나온다.
`read` 는 signed decimal 로 출력하므로 `struct.pack("<q", v)` 로 되돌린다.

## 재현

```bash
./verify.sh                 # 도커(amd64)에서 알려진 FLAG 로 로컬 재현 → PASS
python3 solve.py            # 라이브: ctf.schlisa.org:32533 에서 8셀 리크
```

`solve.py` 는 배너 9줄을 소비한 뒤 명령당 1줄 응답을 읽는다. 라이브 래퍼가 빠른 연속
전송에 세션을 끊는 경우가 있어 명령 사이에 0.25초 지연을 둔다.

## 메모

- 핸드아웃의 `flag.txt`/`FLAG` 는 placeholder. 실제 키는 라이브 프로세스 `cells[1024]` 에만 있다.
- 크래시가 없는 정보 노출 문제라 아레나 clamp(`< 0x1000`)가 곧 상한이다. 1024 는 그 안에 있다.
