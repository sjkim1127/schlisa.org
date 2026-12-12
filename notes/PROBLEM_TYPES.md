# LISAthon-ADAPT 2026 예선 문제 유형 정리 (92문제)

결과: 83/92 해결, 96팀 중 42위(13,587점). 풀이 팀 수는 대회 중 관찰값(대략). 플래그는 가렸다.


## AI
- [미해결] **Campus Notice** (500점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [미해결] **Ghostwriter** (400점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [미해결] **Same Seed, Different Story** (289점) — same-seed-different-story — STATUS: BLOCKED (no flag)
- [해결] **Ghost Driver** (250점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **Weight** (200점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **Confidential Memo** (150점) — 프런트가 /api/me 로 받은 tenant_id(T-7001, Steppe Logistics)를 /api/ask 본문에 그대로 되돌려 보낸다.
- [해결] **Trojan Weights** (150점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **Blank Check** (100점) — 서비스: TrustBank 가상 비서 "Tobi". POST /api/chat {message}. 송금(transfer_funds)은 OTP 2단계 인증이 필요하다고 안내하지만,
- [해결] **Model Risk Vault** (100점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **NovaPay Oracle** (100점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

## Crypto
- [미해결] **Post Quantum Ringback** (500점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **Plug & Charge** (250점) — Weakness: CPO-LEGACY-01 signs with short nonces: every k in its 24 signatures is < 2^224 (top 32 bits zero; observed 217–224 bit). No repeated r. The HSM operator (CPO-HS
- [해결] **Secure Settlement** (250점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **Sixty Cycles** (250점) — The "physical entropy" is not secret: it is the *grid frequency history* at the boot time, and that is published
- [해결] **Odd Frame** (238점) — 서비스: 텍스트북 RSA-2048(e=65537, 패딩 없음). 평문 m = 무작위 채움 || 52비트 발레 코드(하위 52비트). /api/verify 는 임의 레코드를 복호화해 "프레임 비트(최하위 비트)가 0인가"만 알려 준다(frame: ok = 0, error = 1). 호출마다 1라운드(세션당
- [해결] **Cube Root of Trust** (200점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **Nonce Sense** (170점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **Sisyphus** (170점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **Decoy In The Clear** (100점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **Textbook Settlement** (50점) — Textbook Settlement (Crypto, 100)

## Forensic
- [해결] **Verbal Order** (259점) — order_call.flac (16 kHz mono, 44 s) is a fresh synthetic call into which the doctor's reply
- [해결] **Borrowed Voice** (250점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **Break Glass** (250점) — Keystream: per-file 64-bit LCG x = A*x + C mod 2^64, 2 bytes per step: x>>56, (x>>48)&255
- [해결] **Unpublished Positions** (250점) — 핵심: 프로덕션 엔진은 AMEND 로 통화가 바뀌어도 value 계산에 _최초 PAY 통화의 minor_exponent_ 를 계속 쓴다.
- [해결] **Small Cells** (238점) — 상황: 병원 포털 접속 로그 5,632건(클라이언트 주소/포트 가림). SOC 게이트웨이는 any_of 필터(최대 8절, 절당 7조건)에 맞는 이벤트 개수만 알려 주고 10 미만은 <10으로 숨긴다(small-cell suppression). 호출 1번 = 1라운드(세션당 27초), claim 은 46라
- [해결] **Last Stop** (200점) — Key: maintenance_key.c reimplemented in Python: rol32(seed^0xA3C59AC3,7)+0x6D2B79F5 ^ rol32(seed,13) ^ 0x1F123BB5. Computed keys matched those sent by the tester in all 3
- [해결] **Signed Flight** (200점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **noise archive a · Derived Frames** (168점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **Anonymized, Apparently** (150점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **CAN You Keep a Secret** (150점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **Dead Drop DNS** (150점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **Ghost in the Gantry** (150점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **Timestomp Tango** (150점) — Malware C:\ProgramData\Updater\svchost_update.exe has $STANDARD_INFORMATION times stomped to 2019-05-01, but $FILE_NAME (MFT) times and the USN journal keep the real time
- [해결] **X-Ray Vault** (150점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **Ghost Speed** (100점) — Ghost Speed (Forensic/Automotive, ~180)
- [미해결] **noise archive b · Edited Regions** (100점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **Hidden in the Scan** (50점) — Hidden in the Scan (Forensic, 100)
- [해결] **Phantom Approval** (50점) — Phantom Approval (Forensic, 100)
- [해결] **Transactions** (50점) — risk_score 는 README 의 공식으로 재계산 가능하다. 로그를 조작한 거래 1건만 기록값과 재계산값이 다르다.
- [해결] **Ward 7 Telemetry** (50점) — Ward 7 Telemetry (Forensic, 100)

## Misc
- [미해결] **Gomoku Showdown** (500점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **Four Eyes** (298점) — 상황: 자금부 해외 송금 4건. 출금에는 서로 다른 두 사람의 승인 코드(최소 1명은 Treasury)가 필요하고, 승인자는 전결 한도 안에서만 서명한다. 승인은 승인자에게 POST /api/page {to, wire, krw} 로 요청하며 답변에 약 4분이 걸린다. 서버는 세션 전체에서 동시에 요청 1
- [해결] **Orrery Mosaic** (250점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [미해결] **WideZone-ID** (250점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **Residual Compass** (200점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **Black Bar** (150점) — The redactor removes the text but leaves its *advance width* behind. Each name was replaced in the content-stream
- [해결] **Rolling Shutter** (150점) — Principle. The lamp's light (indirectly lit wall/floor) is Manchester-modulated at ~3 kHz chip rate — far too fast to see, but a rolling-shutter CMOS samples each row at 
- [해결] **Honest Oracle** (130점) — 핵심: 첫 줄이 정확히 HELLO ADAPT/3 realm=production 이어야 production realm 이 된다. 그 외에는 demo realm 으로 가서 형식만 맞는 가짜 플래그를 받는다(미끼).
- [해결] **Dead Reckoning** (100점) — 로봇의 자세는 theta_t = theta_{t-1} + (dtheta_t - b_omega), x_t,y_t 는 그 각도로
- [해결] **Fraud Operations Console** (100점) — CTFd 팀 셸(ttyd)에서 ./monitor 는 /var/log/fraudops/transactions.log 를 tail -F 하는 래퍼일 뿐이다.
- [해결] **Gestalt Codex** (100점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **Patience** (100점) — 핵심: 배너는 PIN 100만 개를 전부 브루트포스하라고 권하지만(미끼), 핸드아웃 프로토콜에 PIN 이 세션 seed 에서 결정적으로 유도된다고 명시돼 있다.
- [해결] **Quant Sandbox** (100점) — 문제에 명시된 host:port(ctf.schlisa.org:32512) 에만 접속했다.
- [해결] **Sorrel Isle Census** (100점) — Sorrel Isle Census (Misc) — Writeup

## Networking
- [미해결] **Downlink Deputy** (428점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **Quiet Relay** (224점) — 서비스: NordGrid 읽기 전용 historian 릴레이. 리스(lease)가 정확히 하나의 유닛과 홀딩 레지스터를 지정하고, 릴레이는 그 레지스터를 폴링하는 클라이언트에게만 46비트 설정값 봉인(seal)을 사이클당 1비트씩 보여 준다. GET /api/lease → POST /api/poll {s
- [미해결] **CANDrive** (200점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **PulseDrive** (150점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **Trade Gateway** (100점) — Trade Gateway (Networking, ~145)
- [해결] **Shuttle Control — Dispatch Protocol** (50점) — Shuttle Control — Dispatch Protocol (Networking, 100)

## Pwn
- [해결] **Ephemeris** (250점) — 원리 (크기 검사의 기준값을 공격자가 바꿀 수 있는 slab OOB write)
- [해결] **Random Bytes** (250점) — 원리 (미초기화 스택 패딩 → canary/libc 유출 → handle_service 스택 오버플로 → ret2libc)
- [해결] **Silent Patch** (250점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **Tacet** (250점) — 핵심: SUBLEQ 한 명령의 <=0 분기를 이용해 key[1024+k] <= guess 오라클을 만들고,
- [해결] **The Impostor's Answer** (250점) — The Impostor's Answer (Pwn, id=93)
- [해결] **Vendored** (250점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **Verifier Mirage** (250점) — 핵심: 검증기의 MOV32_REG 범위 갱신 누락으로 64비트 스칼라 범위가 stale 해짐 →
- [해결] **Chimera** (200점) — 원리 (type confusion → out-of-bounds cell read)
- [해결] **Ghost Account** (150점) — 원리 (dangling account pointer → tcache 재사용으로 가짜 장부 위조)

## Reverse
- [해결] **Kinetic Vault** (250점) — 답: PRISM-ORBIT-GLIDE (릴 순서). 플래그는 flag.txt 참고 (LISATHON{…}).
- [해결] **Monet's Eye** (250점) — lumen-vault 는 24개 카드 글자를 키로 쓰는 금고일 뿐이다(바이너리에 선택지는 없음). 즉 문제의 본질은
- [해결] **Polyphon Box** (250점) — Status: PARTIAL — audio restored & digest-verified, music identification NOT done
- [해결] **Ship of Theseus** (250점) — 원리: 토큰 nonce 는 TRNG 가 아니라 48비트 LCG(x' = A·x + C mod M) 출력이다. 연속 24개 nonce 에서
- [해결] **Fixpoint** (170점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **Don't Listen** (130점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **Long Division** (130점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **Audit Blob** (100점) — 핵심: 900개 규칙 중 도달 가능한 것은 12개뿐이고(선택이 len mod 12 에만 의존), 그중 TM-0578 하나만
- [해결] **Second Opinion** (100점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **Credit Oracle** (50점) — 입력 프로필 코드(16자 영숫자, 대문자화)가 ENC_PROFILE[i] ^ (seed + 0x25*i) 와 같으면 승인, 플래그 복호.
- [해결] **Fraud Shield** (50점) — main → sub_12f9(입력 정규화: hour%24, device%100) → sub_1388(점수 계산) → sub_1462(검증) → sub_11a9(플래그 출력).
- [해결] **SCH_Car Infotainment** (50점) — SCH_Car Infotainment (Reverse, 100)

## Web
- [해결] **Scope Creep** (224점) — 서비스: 버그바운티 트리아지 포털. 공개된 스코프는 /api/ 와 내 세션의 46비트 바우처뿐이고, 스캐너/디렉터리 탐색/인젝션/쓰기 메서드/타 세션은 격리된 샌드박스로 보내져 의미 없는 값이 나온다. GET /api/session → POST /api/probe {session,index} 로 비트를 
- [해결] **Integer Boundary** (200점) — Discrepancy: /api/quote computes the exposure amount_cents*installments + fee(47) with exact (big) integers
- [해결] **Poll Vault** (200점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **Reserve Price** (174점) — 서비스: 봉인 입찰 경매. reserve(52비트 이하 정수)는 호가창에서 ████ 막대로만 보이지만, 호가창이 금액 내림차순으로 정렬되어 RESERVE 행이 내 입찰 행보다 위에 있는지 아래에 있는지로 "reserve > 내 입찰" 이 드러난다(정보 노출, 정렬 부채널).
- [해결] **CareLink** (150점) — 문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
- [해결] **HL7 Smuggler** (150점) — Vuln: the inbound guard inspects the raw message (PID-3 = allowed patient), but the context parser decodes HL7 escape sequences (\X0D\ = CR) in free-text fields (NTE-3) *
- [해결] **Netting Never Sleeps** (150점) — Netting Never Sleeps (Web, 150)
- [해결] **Triangular Debt** (150점) — 1. GET /merchant/{id}/kit 이 인증 없이 순번 id 로 누구나 읽을 수 있음 (IDOR). id 2 (Helvetia Precious Metals AG)는 rate_publisher 이고 API secret 이 kit 에 평문으로 있음.
- [해결] **Playbook Trap** (130점) — 겉모습: /render?tpl= 이 SSTI 처럼 보인다. {{7*7}} 은 49 를 내고, config 가 들어간 문자열은 {{config}} 덤프(SECRET_KEY, FLAG)를 돌려준다. 그러나 이 엔진은 실제 템플릿 엔진이 아니라 몇 개 패턴만 처리하는 가짜이고, 덤프의 FLAG(LISATHON
- [해결] **Cancel Culture** (100점) — 번들 = phone case($100, paid) + gold voucher($100, 공짜). /pay 로 번들을 사면
- [해결] **VoltGo — Who Paid My Charging Bill?** (50점) — 문제 설명의 "한 단계 더 처리가 필요하다"는 바로 이 base64 디코드.