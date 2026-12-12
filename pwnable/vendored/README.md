# Vendored

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

## Writeup

- 결과: **solved** — `LISATHON{an_sb0m_would_have_caught_th1s}`
- 핵심: 정적 링크된 **libpng 1.2.6** 의 `png_handle_tRNS()` 에 팔레트 경로 길이 검사 누락
  (1.2.5 계열 로직). `readbuf[256]` 이 `RSP` 에 있고 스택 canary 가 없어 반환 주소를
  `admin_dump`(`0x401a70`, `getenv("FLAG")` 출력)로 덮을 수 있다.

### 입력/코덱

`main`(0x401730) 은 `fread(buf,1,0x100000,stdin)` 로 1MB 버퍼(0x4d6dc0)에 PNG 를 읽고
`png_create_read_struct("1.2.6",...)` → `png_set_read_fn(→0x4019b0)` → `png_read_info`(0x40b1c0)
만 호출한다. 렌더링은 없고 "overlay accepted" 만 출력한다. `admin_dump`(0x401a70) 는
`getenv("FLAG")` 를 `write(1,...)` 하고 `exit(0)` 하며, 정상 경로에서는 호출되지 않는다.

### 취약점 (`png_handle_tRNS` = 0x407240)

```c
if (!(mode & PNG_HAVE_PLTE))
    png_warning("Missing PLTE before tRNS");   // 길이 검사 없이 통과
...
png_crc_read(png_ptr, readbuf, length);        // readbuf: RSP, 256 bytes
```

IHDR 색상 타입을 3(팔레트)으로 두고 PLTE 없이 tRNS 청크를 보내면 `length` 가 무제한이다.
프레임은 `sub rsp,0x128` 이고 canary 가 없어 다음과 같이 겹친다.

| tRNS 데이터 오프셋 | 덮는 값 |
|---|---|
| `0x108` | saved RBX |
| `0x110` | saved RBP |
| `0x118` | saved R12 |
| `0x120` | saved R14 |
| `0x128` | **반환 주소 → `0x401a70`** |

CRC 를 일부러 틀리게 보내면 `png_crc_finish()` 가 1을 반환해 `png_set_tRNS()` 호출을
건너뛰고 바로 에필로그로 간다. 비-PIE 라 주소는 고정이다.

### 재현

```bash
./verify.sh          # docker --network none, FLAG=... 로컬 마커 출력 확인
python3 solve.py remote   # nc ctf.schlisa.org 32562 에 PNG 전송 후 half-close
```

`solve.py` 는 시그니처 + IHDR(1x1, color type 3) + tRNS(length 0x130, payload) 를 만들어
한 연결로 보내고, `admin_dump` 가 출력한 플래그를 읽는다.
