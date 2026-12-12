# Ghost Account (Pwn, 150, id=10)

- 접속: `nc ctf.schlisa.org 32509`
- 결과: **solved** — `LISATHON{a_closed_account_still_answers_the_phone}`

## 원리 (dangling account pointer → tcache 재사용으로 가짜 장부 위조)

계정 구조체(`malloc(0x50)`):

| offset | 필드 |
|---|---|
| `+0x00` | id |
| `+0x08` | state |
| `+0x10` | owner[32] |
| `+0x30` | balance (`u64`) |
| `+0x38` | role (`u64`) |

전역 테이블: 계정 슬롯 16개 `0x51e0 + i*0x10` (`{ptr, exists, active}`), 리뷰 슬롯 8개
`0x5160 + i*0x10` (`{header_ptr, evidence_ptr}`), 플래그는 `0x5080`.

금고(옵션 7) 조건은 `owner=="admin-root"`, `balance>999999`, `role==2`. `role` 은
open 시 0 으로만 초기화되고 balance 는 개설 예산(총 1000)으로 제한되므로 정상 경로로는 불가능하다.

결함은 **merge** 에 있다:

```
ptr = slot[src].ptr;                 // src 계정
slot[dst].balance += ptr->balance;
slot[src].active = 0;                // active 만 내린다
free(ptr);                           // ptr 은 슬롯에 그대로 남는다 (exists=1)
```

merge 후에도 `slot[src]` 는 `exists=1`, `ptr != NULL` 인 **댕글링 포인터**다.
open 은 `exists==0` 인 첫 슬롯을 쓰므로 새 슬롯이 생기고, 그 슬롯의 `malloc(0x50)` 이
방금 free 된 청크를 tcache 에서 그대로 돌려받아 **두 슬롯이 같은 청크를 가리키게** 된다.

리뷰 제출(옵션 4)은 `malloc(0x50)` 을 **연속 두 번**(header, evidence) 하고,
evidence 청크에는 사용자가 준 64바이트를 `+0x10` 부터 그대로 복사한다
(`strcmp(name)`, `balance`, `role` 을 모두 덮는 위치). 따라서 tcache LIFO 순서를 맞춰
evidence 청크가 댕글링 슬롯의 주소에 떨어지도록 하면, 금고 검사가 읽는 구조체를
통째로 위조할 수 있다.

## 풀이

1. open `aa`(1000) → slot0 = X, open `bb`(0) → slot1 = Y
2. merge 0→1 : `free(X)`, slot0 은 댕글링 (exists=1, active=0)
3. open `cc`(0) → tcache 가 X 반환 → slot2 = X (slot0 과 동일 주소)
4. merge 2→1 : `free(X)` 다시. 이제 slot0·slot2 둘 다 X 를 가리키고 비활성
5. archive 1 : `free(Y)` → tcache `[Y, X]`
6. submit review (merged slot 0) : `p=malloc→Y`, `evidence=malloc→X`
   evidence 64바이트 = `admin-root\0... | balance=1000000 | role=2 | ...`
7. vault slot 0 → `X` == evidence 청크 → `admin-root / 1000000 / 2` 통과

리뷰 슬롯을 쓰는 이유는 (a) 0x50 청크를 두 번 연속 할당해 tcache 순서를 제어할 수 있고,
(b) evidence 가 `+0x10`~`+0x4f` 64바이트를 **완전히 사용자 입력으로** 채우기 때문이다.
(금고는 `active` 를 검사하지 않으므로 merge 로 비활성화된 슬롯으로도 읽힌다.)

## 재현

```bash
./verify.sh          # 번들 libc 로 도커에서 재현 → PASS
python3 solve.py     # 라이브 ctf.schlisa.org:32509
```

`solve.py` 는 프롬프트 단위로 읽고, 라이브에서는 명령 간 0.2초 지연을 둔다.

## 메모

- `admin-root` 는 open 에서 예약어로 거부되므로 이름도 반드시 리뷰 evidence 경로로 넣어야 한다.
- 개설 예산 1000, 세션 op limit 512 로는 balance 100만을 만들 수 없다 → 구조체 위조가 필수.
