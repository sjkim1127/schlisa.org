# polyphon-box

- 분야: reversing
- 상태: todo

## 관찰

## 시도

## 결론

## Claude 분석 노트 (2026-12-12, 미해결)

**바이너리 구조 (검증됨)**
- 문자열은 XOR 0x5c, main 0x401680. roll.dat = `PPX2` v4, 4트랙 × 512블록 × 320샘플, fs 16000, 트랙별 64바이트 VM 프로그램(8레지스터, 13 opcode, sbox 0x47f320) → R0..R6.
- R0: 9비트 블록 인덱스용 2라운드 Feistel 순열 키. R1..R4 + 블록번호 + 누적 FNV-1a → 6라운드 ARX 키스트림, 블록당 160바이트 복호. 결과는 IMA류 4비트 ADPCM(예측계수 R5, 초기 step R6).
- **버그:** 바이너리는 출력 블록 i 에 `perm(i)` 를 읽지만 인코더는 역순열로 저장. `inv_perm(i)` 로 바꾸면 저장된 FNV 4개(64eaf69d, f7f8f134, 9cdea7f9, 19cd44a4)가 모두 일치.
- 바이너리 믹스: ×cos(2π·1137·n/fs), 홀수 트랙 뒤집기, 4트랙 합/4, WAV 헤더 8000Hz. 다른 렌더 경로는 없음("Rendered fallback mix"만 출력).
- 재현: `python3 -I claude/solve.py files/polyphon_box files/roll.dat <outdir>` → 해시 OK ×4, 트랙별 깨끗한 WAV.

**볼트**
- kinetic-vault / gestalt-codex 와 같은 방식: key = PBKDF2-HMAC-SHA256(pw, salt, 200000, 32), keystream = SHA256(key‖ctr LE32). `claude/vault_check.py <vault.enc> PW...` (kinetic 의 PRISM-ORBIT-GLIDE 로 검증함).
- 비밀번호는 같은 출제자 패턴상 트랙당 대문자 5글자 단어 4개를 `-` 로 이은 것으로 추정(미검증). verify_sha256_16 규칙은 못 찾음.

**트랙 내용**
- 네 트랙 모두 A≈452.9Hz(쿼터톤 높음)로 조율된 다성 음악, 비브라토 ±0.8~1.2반음, 4.3~5.3Hz. 트랙1은 3.45–3.9s, 7.4–7.8s 무음, 트랙2는 2.0/4.1/5.2/6.2/7.6/8.65s 부근 끊김.
- 베이스: T0 F2 C3 F2 C3 A#2 F2 C3 F2 (F장조 I–V–I–V–IV–I–V–I), T2 A2 F2 G2 E2 F2 D2.

**배제한 것:** 스펙트로그램 텍스트(선형/로그/확대), 고역 잡음(ADPCM 양자화 잡음으로 음량을 따라감), 트랙 간 상관·위상차(≈0), ADPCM 잔차, 니블 비트맵, 비브라토/AM 변조 맵, 음이름 A–G 철자, 레지스터 ASCII, 포먼트.

**남은 가설:** 음표 단위 비브라토(속도 4.3 vs 5.3Hz, 위상, 깊이 on/off)를 8분음표(~0.23s) 격자로 비트화, 프랑스식/독일식 음이름 암호, 트랙1·2 무음 구간을 글자 구분자로 보기.
