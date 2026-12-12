# Playbook Trap (Web, 400)
## Writeup
- 겉모습: `/render?tpl=` 이 SSTI 처럼 보인다. `{{7*7}}` 은 49 를 내고, `config` 가 들어간 문자열은 `{{config}}` 덤프(SECRET_KEY, FLAG)를 돌려준다. 그러나 이 엔진은 실제 템플릿 엔진이 아니라 몇 개 패턴만 처리하는 가짜이고, 덤프의 `FLAG`(`LISATHON{jinja_ssti_config_dump_too_easy_right_c0ffee}`)는 **디코이**다.
- 진짜 취약점: **디버그 모드 오류 페이지의 정보 노출(OWASP A05 Security Misconfiguration / 정보 노출)**. `tpl` 매개변수를 생략하면(`/render?name=x`) 서버가 `AttributeError` 를 내고, 디버그 응답이 "Local variables in frame"으로 지역 변수를 그대로 출력한다. 여기에 `internal_auth_token = 'adapt-internal-7f3a9c21e5b04d88'` 가 들어 있다.
- `/admin/flag` 는 `X-Internal-Auth` 헤더를 요구한다(없으면 403). 유출된 토큰을 넣으면 플래그가 나온다.
- 풀이 흐름: ① `GET /render?name=x` 로 500 디버그 페이지 유발 → ② 토큰 추출 → ③ `GET /admin/flag` + `X-Internal-Auth: <token>`.
- 시행착오(참고): 헤더 값 추측(`1`, `admin`, `change-me` 등), 경로 변형, 내부망 위장 헤더, 템플릿 변수 시도는 모두 실패했다. 태그 `web:info-leak` 를 따라 오류 처리 경로를 건드린 것이 열쇠였다.
- 재현: `./solve.sh http://HOST:PORT`.
- 방어: 프로덕션에서 디버그 오류 응답을 끄고, 비밀 토큰을 지역 변수/응답에 노출하지 말 것. 필수 매개변수 누락은 400 으로 처리.
