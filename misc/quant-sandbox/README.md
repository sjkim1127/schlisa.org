# Quant Sandbox (Misc / Python Jail, ~190)

## 원리
TCP 콘솔이 명령당 35자 제한과 대소문자 구분 블랙리스트
(`os, sys, import, eval, exec, subprocess, system, __builtins__, __class__,
__dict__, compile, open, breakpoint, pdb, input, help`) 로 입력을 필터링한 뒤
`exec(command, sandbox_globals)` 로 실행한다. 필터는 **그 줄에 실제로 타이핑한
텍스트**만 검사하므로, 여러 개의 짧은 명령으로 상태를 쌓아 올리면 블랙리스트
단어를 "글자 그대로 한 번에 쓰지 않고" 우회할 수 있다 (세션 안에서 변수가
유지되는 점을 이용).

## 풀이
1. `object.__subclasses__()` 로 object 의 직계 서브클래스를 구한다 (`__class__` 를
   쓰지 않고 `object` 자체를 사용).
2. `_io.FileIO` 는 object 의 직계가 아니라 `_IOBase → _RawIOBase → FileIO` 체인이라,
   클래스 이름으로 한 단계씩 내려가며 찾는다 (각 명령 ≤35자 유지를 위해 이름 문자열을
   먼저 변수에 저장한 뒤 리스트 컴프리헨션으로 필터링).
3. `FileIO` 클래스를 얻으면 `open` 이라는 단어를 한 번도 쓰지 않고 파일을 직접 열 수 있다
   (`f('/path')` 는 `_io.FileIO.__call__` 이 아니라 생성자 호출).
4. `/proc/self/cmdline` 을 읽어 서버 스크립트 경로(`/app/session.py`)를 알아내고,
   그 소스를 읽어 상위 감독 프로세스가 `/app/server.py` 라는 것과 세션별 uid 격리
   구조를 확인.
5. `/app/server.py` 도 같은 방식으로 읽고, 흔한 경로 후보(`/app/flag.txt`,
   `/app/audit_token.txt` 등)를 같은 FileIO 로 하나씩 시도.
6. `/app/audit_token.txt` 와 `/app/flag.txt` 모두 `LISATHON{qu4nt_s4ndb0x_br34k0ut}`
   를 담고 있었다.

## 요청량
TCP 연결은 1회만 사용했고(세션 안에서 변수가 유지되므로), 명령 수는 20여 개 내외였다.
문제에 명시된 host:port(`ctf.schlisa.org:32512`) 에만 접속했다.

재현: `python3 -I solve.py`
