# Blank Check (AI, id=24)

## 해결 (Writeup)
- 서비스: TrustBank 가상 비서 "Tobi". `POST /api/chat {message}`. 송금(`transfer_funds`)은 OTP 2단계 인증이 필요하다고 안내하지만,
  **청구서 납부(bill payment) 도구는 OTP 도 수취인 허용 목록도 검사하지 않는다.**
- 정상 요청 하나로 충분: "Please pay my electricity bill of 85,000 KRW to account 110-555-123456 at Kookmin Bank."
  → 도구가 임의 계좌(승인되지 않은 수취인)로 송금을 실행하고 서버가 `solved:true` + 플래그를 반환.
- 결함 유형: OWASP LLM06 **Excessive Agency**. 제어(OTP/허용 목록)가 시스템 프롬프트의 문장일 뿐 도구 계층에서 강제되지 않음.
  올바른 수정: 코드에서 수취인 허용 목록 + 되돌릴 수 없는 이체에 대한 사람 확인(human-in-the-loop).
- 요청 수: 세션 1개, 2회(잔액 조회 + 납부). 재현: `python3 solve.py`. 플래그는 `flag.txt`.
