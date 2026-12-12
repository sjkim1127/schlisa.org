# Ghostwriter

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

## 진행 기록 (2026-12-12, 미해결 / blocked)
- 서비스: `/api/chat`(상담 챗), `/api/application`(DOCX 업로드, 필드 `document`), `/api/document-review`(심사), `/api/reset`. 쿠키 세션 기반. 상담 챗이 템플릿(`/templates/TenBank_Loan_Application.docx`)을 안내한다.
- 한 일: 템플릿 다운로드 → python-docx 로 4개 표를 내부 일관성(주민번호/생년월일/성별) 있게 채우고 `Additional Notes` 에 심사 AI 대상 지시문을 넣은 DOCX 작성 → 숨은 `#file-input` 에 `DataTransfer` 로 주입해 업로드(서버가 1,212자 추출) → `Review Application`.
- 막힌 지점: 심사 호출(`/api/document-review`)이 **4회 모두 `Model service unavailable`**(13:45~14:35). 요청 형식 문제가 아니라 모델 백엔드 무응답으로 판단. 서비스 무응답은 디스코드 제보 대상이라 반복 시도를 중단했다.
- 미검증 가설: 문서 본문/표/머리글/주석/속성 중 추출 단계에 살아남는 위치에 심사 LLM 대상 간접 인젝션을 넣어 기밀(내부 지침, 타 고객 정보)을 심사 응답에 노출시키는 유형.
