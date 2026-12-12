# Triangular Debt — Writeup

## 결함
1. `GET /merchant/{id}/kit` 이 인증 없이 순번 id 로 누구나 읽을 수 있음 (IDOR). id 2 (Helvetia Precious Metals AG)는 `rate_publisher` 이고 API secret 이 kit 에 평문으로 있음.
2. `/webhook/rates` 가 서명만 검증하고 kit 의 "Authorized rate pairs: USD/EUR" 를 강제하지 않음 → 서명 유효하면 어떤 pair 도 갱신 가능 (USD/GBP 로 확인, JPY/GBP 도 수락).
3. 환율에 상한/정합성 검사가 없고, 삼각 경로 USD→JPY→GBP→USD 의 교차 환율(JPY/GBP)은 독립 pair 로 저장되어 있어 차익거래 가능.

## 풀이
1. `GET /merchant/2/kit` → `API secret: mk_b41d7e2f9a0c43d8b6e5f1a2c3d4e5f6`
2. `POST /webhook/rates` body `{"merchant_id":2,"pair":"JPY/GBP","rate":1.0,"ts":<기존 ts+1>}`, `X-Signature = HMAC-SHA256(secret, canonical_json(body))` (sort_keys, separators `(',',':')`). 정상값 0.00533 → 1.0.
3. 루프: USD→JPY (×150), JPY→GBP (×1.0), GBP→USD (×1.25) = ×187.5/회. 2회로 $1000 → $35,156,250.
4. `GET /vault` → 플래그.

재현: `python3 solve.py` (또는 `./verify.sh`), 요청 ~35회.

Flag: `LISATHON{1d0r_k1t_un4uth0r1z3d_r4t3_tr14ngl3}`
