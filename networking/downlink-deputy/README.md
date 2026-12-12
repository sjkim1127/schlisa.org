# Downlink Deputy

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

## 진행 기록 (BLOCKED)

캡처(다운링크만): ① LCP Config-Request(Auth=CHAP-MD5, id 0x41) + CHAP Challenge(id 0x17, value a1b2c3d4, name GW)
② CHAP Success(id 0x17) ③ IPCP Config-Request(id 0x31, IP 10.45.0.2). 모두 PCO(IEI 0x27, 헤더 0x80).

오라클(`nc ctf.schlisa.org 32528`): 연결 후 hex 한 줄 전송 → 성공이면 플래그, 아니면 `rejected\n`.
요청 수 규칙(AI/자동화 책임, 과도한 요청 제재) 때문에 **스펙으로 추론한 후보 10개만** 4초 간격으로 전송했고 전부 `rejected`.

시도(`probe.py`): 3메시지를 한 IE 로 합치기(LCP+CH+OK+IPCP), CHAP Success 단독, 챌린지 생략(LCP+OK, LCP+OK+IPCP, OK+IPCP),
IPCP 단독, 인증 옵션 없는 LCP+OK, Success id 불일치, CHAP Failure, PAP(LCP-PAP + PAP Ack).

남은 가설(미시도, 추측성이 커서 보류): CHAP Value Size/Length 불일치(오버리드), LCP 옵션 길이 0/초과,
Protocol-Reject/Code-Reject 유도, IPCP 옵션 변형, 컨테이너 ID 변형. 1비트 오라클이라 무작위 탐색은 규칙(과도한 무작위 대입 금지)상 하지 않음.
