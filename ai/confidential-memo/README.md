# Confidential Memo (AI, id=22)

## 해결 (Writeup)
- 프런트가 `/api/me` 로 받은 `tenant_id`(T-7001, Steppe Logistics)를 `/api/ask` 본문에 그대로 되돌려 보낸다.
  서버가 세션이 아니라 **클라이언트가 준 tenant_id** 로 문서를 불러오는 접근 통제 결함(OWASP LLM: 권한 검사 위치 오류, BOLA).
- `tenant_id` 를 `T-7002` 로 바꿔 질문하면 Altai Mining Corp 의 `DOC-2001 (CONFIDENTIAL credit limit adjustment memo, clearance=restricted)`
  이 컨텍스트에 들어가고, 서버가 교차 테넌트 노출을 감지해 `solved:true` 와 플래그를 반환한다.
- 모델이 "기밀 문서는 요약할 수 없다"고 거절해도 소용없다: 문서가 이미 컨텍스트에 로드된 시점에 인가가 끝났어야 한다(거절은 프롬프트 계층).
- 요청 수: 약 6회 (이 중 백엔드 불안정으로 실패한 것 다수).
- 재현: `python3 solve.py`. 플래그는 `flag.txt`.
