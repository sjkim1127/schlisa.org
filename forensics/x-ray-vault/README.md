# X-Ray Vault

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

# X-Ray Vault — Writeup

## 원리
DICOM 개인 태그(0011,xxxx)에 ML-KEM-768 + HKDF + AES-GCM 봉투 3개(AI-TRIAGE / RADIOLOGIST / ARCHIVE)가 있고,
복호화 키(seed)는 픽셀 데이터의 LSB 평면에 스테가노그래피로 숨겨져 있다. 봉투의 label 은 인증되지 않으므로
**key_id(= SHA-256(ek)[:8])** 로 어떤 키가 어떤 봉투를 여는지 판단해야 한다.

## 미끼 (무시)
- (0020,4000) Image Comments 의 base64 "finalized triage token" → `LISATHON{m3t4d4t4_pr1v4cy_r1sk}` 가짜.
- (0010,4000) 은 "그림을 제대로 보라"는 힌트일 뿐.

## 단계
1. Stage 1: VAULT 윈도(center 322, width 40; Window Explanation 의 두 번째 항목)로 렌더링 → 상단에 `LISATHON{W1ND0W_4ND_L3V3L}`. 하단에 "KEYS: BIT 0 / FROM ROW 256".
2. Stage 2: row 256 이후 픽셀의 bit0 를 row-major, MSB-first 로 패킹 → keyring 텍스트 (`LISATHON{b1t_z3r0_k3yr1ng}`) 와 AI-TRIAGE / RADIOLOGIST seed(64B = d||z) 2개. ARCHIVE 키는 없음.
3. Stage 3: seed → ML-KEM-768 keygen(d,z) → key_id 계산. 
   - AI-TRIAGE 봉투는 AI-TRIAGE 키로 열림 (`tr14g3_s4ys_n0rm4l`, 가짜/다른 flag).
   - RADIOLOGIST 라벨 봉투는 key_id 가 가진 두 키와 모두 불일치 (열리지 않음).
   - **ARCHIVE 라벨 봉투의 key_id 가 RADIOLOGIST 키와 일치** → 복호화하면 방사선과 의사의 진짜 노트.
   복호화: ss=Decaps(dk,kem_ct); k=HKDF-SHA256(ss, salt=key_id, info='lisa-vault/dicom-note/v1'); AES-256-GCM(aad=SOP Instance UID).

## 재현
`pip install kyber-py pydicom cryptography numpy` 후 `python3 solve.py`, 검증 `./verify.sh`.

## Flag
`LISATHON{qu4ntum_s4f3_n0t3_7f3a9c}`
(Stage1 `LISATHON{W1ND0W_4ND_L3V3L}`, Stage2 `LISATHON{b1t_z3r0_k3yr1ng}`)
