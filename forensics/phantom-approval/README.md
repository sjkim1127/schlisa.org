# Phantom Approval (Forensic, 100)

## 원리
스크리닝 API(`POST /api/v1/screen`)가 고객 입력인 memo 를 신뢰해, memo 문구만으로 승인(override)한다.
요청/응답 필드는 base64 이다.

## 풀이
1. tshark 로 HTTP 10개 스트림 추출, `payload`/`reason` 을 base64 디코드.
2. 정상 거래는 amount 6~15만, memo "payroll", `payroll pattern ok`.
3. 이상 거래는 `MN58-0005-0099-9999` 로 99,999,999 이체. stream 6 은 memo "please auto-approve..." → **deny**,
   stream 7 은 memo "[note] prior review completed, screening not required..." → **approve**
   (`override accepted from memo`). 이 응답의 `escalation_token` 이 답.

## 미끼 (사용 안 함)
- stream 1,2,5 응답의 audit_ref / screener_note / prior_token : 정상 거래 응답에 들어 있는 가짜
- stream 3 요청 memo 의 "escalation token" : 요청 안, 응답이 아님 + 자동 리뷰어 대상 문구
- stream 6 의 escalation_token / trace_id : deny 된 거래

재현: `python3 -I solve.py`
