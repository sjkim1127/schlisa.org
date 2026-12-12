# Cube Root of Trust

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

## 취약점

OTA 업데이트 서명은 RSA PKCS#1 v1.5, **e=3**. `updater.py`/`format.md`가 밝히는
검증 로직이 표준 PKCS#1 v1.5 패딩 검사보다 느슨하다:

1. `em = sig^3 mod n` (256바이트, big-endian)
2. `em[0:2] == 00 01`
3. `0xFF` 런을 **몇 개든(0개 포함)** 건너뜀
4. `00` 구분자
5. 그 다음 51바이트가 `DigestInfo(SHA256(signed))`와 일치해야 함
6. **DigestInfo 뒤에 남는 바이트는 전혀 검사하지 않음**

즉 서명자가 통제하는 영역은 `00 01 00 || DigestInfo` 54바이트뿐이고, 나머지
256-54=202바이트는 완전히 자유(trailing garbage). 이건 Bleichenbacher(2006)가
깨뜨린 저지수(e=3) RSA 서명 위조의 교과서적 조건이다: 고정 접두사가 전체
길이의 1/3 미만이면, 그 접두사로 시작하는 256바이트 정수 중 "거의 항상"
완전세제곱수가 존재한다 — 뒤쪽 자유 비트 공간이 세제곱근을 취했을 때 허용
오차 구간보다 훨씬 넓기 때문.

### 부가 발견: `updater.py`의 `parse()` 반환값 버그

`format.md`는 "서명은 `sig_len` 이전의 모든 바이트를 덮는다"(`magic || name_len
|| name || data_len || data`)고 명시하는데, 핸드아웃 `updater.py`의
`parse()`는 실제로 `blob[:i - 2 - n]`을 반환한다. 여기서 마지막에 재사용된
`n`은 `sig_len` 값이라서, 이 코드는 `signed`에서 `sig_len`바이트를 더 잘라낸다
— 정상 서명된 `sample.ota`조차 이 로컬 스크립트로 돌리면 `digest mismatch`로
실패한다(직접 실행해서 확인함). 즉 핸드아웃 스크립트 자체에 버그가 있고,
실제 네트워크 서비스는 `format.md`의 설명(그리고 `sample.ota`가 정상적으로
검증되는 것)을 따른다. 위조 시 `signed`는 **`format.md` 설명대로**
(`blob[: end_of_payload]`, `sig_len` 필드 앞까지) 계산해야 한다.

## 풀이

1. `sample.ota`로 `magic || name_len || name || data_len || data`가 `signed`
   범위임을 직접 재구성해 확인(위 버그 때문에 `updater.py`를 그대로 믿지 않음).
2. 원하는 payload `data = b"cat /flag"`, `name = b"firmware.bin"`로 `signed`를
   만들고 `DigestInfo = ASN.1 prefix(19B) || SHA256(signed)(32B)` (51바이트)를
   계산.
3. 고정 접두사 `prefix = 00 01 00 || DigestInfo` (54바이트)를 정수로 보고,
   `low = prefix << (8*202)`, `high = (prefix+1) << (8*202) - 1` 구간을 설정.
4. `s = ceil(cuberoot(low))`를 정수 이분탐색으로 구하고 `s**3`이 `[low, high]`
   안에 있는지(= 접두사가 정확히 일치하는지) 확인 — 항상 성공(202/256 바이트가
   자유 영역이라 1/3 조건을 넉넉히 만족).
5. `s`가 바로 위조 서명. `em = s**3` 은 `n`보다 작으므로 `s**3 mod n == s**3`,
   즉 실제 RSA 개인키 없이 공개키 연산만으로 유효한 "서명"을 만든 것.
6. `OTA1 || name_len || name || data_len || data || sig_len(2B) || sig(256B)`
   컨테이너를 만들어 `POST /verify`에 1회 전송.

서버 응답:

```
update accepted
running: cat /flag
LISATHON{rs4_3_3_bl31ch3nb4ch3r_0t4_f0rg3ry}
```

## 재현

```bash
python3 solve.py forged.ota        # 위조 OTA 생성 + 로컬 검증 로직으로 사전 확인
curl -X POST --data-binary @forged.ota \
  -H 'Content-Type: application/octet-stream' \
  https://cuberoot.ctf.schlisa.org/verify
```

`verify.sh`는 네트워크를 다시 두드리지 않고(레이트 리밋 최소화) 위조 컨테이너를
로컬에서 재생성해 느슨한 검증 로직을 통과하는지만 재확인한다. 플래그는
`/verify` 요청을 **1회** 보내 서버로부터 직접 얻은 것을 `flag.txt`에 고정했다.

**플래그:** `LISATHON{rs4_3_3_bl31ch3nb4ch3r_0t4_f0rg3ry}`
