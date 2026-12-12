# Monet's Eye (Reverse, 496)

문제 원문은 PROBLEM.md. 

## Writeup

### 핵심 아이디어
`lumen-vault` 는 24개 카드 글자를 키로 쓰는 금고일 뿐이다(바이너리에 선택지는 없음). 즉 문제의 본질은
**모네의 오른눈(수정체 없음, 10° 시야, 색 안경 착용)이 각 passage 와 "같다"고 보는 카드가 무엇인지**를
CIE 2006 생리학적 관측자 모델로 직접 계산하는 것이다. 맞는 카드는 해당 관측자의 L/M/S 원추세포 응답이
passage 와 (거의) 정확히 일치하는 메타머이고, 나머지 7장은 다른 관측자(표준/수정체 있음 등)에서만 비슷한 미끼다.

### 풀이 단계
1. **swatches.lum 파싱** (`solve.py:parse_lum`, `sub_402850` 역분석)
   - 헤더: `LUMN`, v3, 79 밴드(390–780nm, 5nm), 24 passage × 8 card, u32 키 @0x10.
   - 레코드 = `type(1=광원,2=passage,3=card) set card pad len crc16` + 데이터.
     데이터는 `seed=(type<<24|set<<16|card<<8|0x5a)`, `(key^seed)*0x9E3779B1` 로 시드한 xorshift32 (`<<13,>>17,<<5`)의
     `>>11` 바이트를 XOR. 복호 후 첫 u16 + 지그재그 varint 델타 78개.
   - 값 스케일: 광원 SPD = v/1000, 반사율 R = 10^(-v/4096) (`info` 출력의 mean R 과 일치로 확인).
2. **관측자 파라미터** (노트 + 안경 시트)
   - 시야: 카드 10 cm, 57 cm → 2·atan(5/57) = **10.0°** → 황반 색소 peak 0.485·e^(-fs/6.132), 원추 광색소 OD
     L/M 0.38+0.54e^(-fs/1.333), S 0.30+0.45e^(-fs/1.333) (CIE 170-1:2006).
   - **수정체 없음(aphakic)**: 렌즈/안구매질 밀도 = 0 (나이 83세 보정은 무의미). 왼눈(백내장)은 가려져 있어 무관.
   - **색 안경**: `opticien_1924.jpg` 의 *teinte n°2* (실선) 를 디지타이즈(기울기 0.55° 보정 → 격자선 보정 →
     연결성분으로 실선만 추출, `digitize_*.py`). 시트는 2.0 mm 총투과율(반사 손실 포함)이고 안경은 중심 6.5 mm →
     plateau(91.48%)를 반사 손실로 분리해 내부 투과율 T_i 를 구하고 T = 0.9148·T_i^(6.5/2.0).
   - 공개 데이터(CVRL / CIE TC1-97, `data/`): 로그 양자 흡광도 L/M/S, 황반 상대 밀도.
3. **계산**: `LMS_j = Σ_λ q_j(λ) · SPD(λ) · R(λ) · T_glass(λ) · λ`
   (q = [1-10^(-D_max·10^A)]·10^(-D_mac), λ 가중은 에너지→광자).
   각 passage 마다 `‖LMS(card)/LMS(passage) − 1‖` 이 최소인 카드를 선택.
4. 결과: 24개 모두 최소 오차 0.0005~0.003, 차순위는 0.01~0.1 이상(비 0.002–0.06)로 뚜렷이 분리.
   - 대조: 수정체 있음 → 21곳 달라지고 오차 0.05, 2° → 10곳 달라짐, 안경 없음/두께 2.0·13 mm → 18~19곳 달라짐.
   즉 (무수정체, 10°, 6.5 mm 안경) 조합에서만 모든 passage 가 메타머로 정확히 맞는다.

   **choices = `AGEFCGFEEAACBCDCBHCGGGHD`**
5. **금고**: `lumen-vault open swatches.lum label.vault AGEFCGFEEAACBCDCBHCGGGHD`
   - 틀린 카드는 약 2 초 만에 거부, 위 카드는 즉시 수락 → 2^35 SHA-256 타임락 (x86 VM, SHA-NI, 약 15–20분).
   - 로컬 arm64 Mac 에서는 실행 불가 → Azure x86 VM 에서 실행.

### 재현
```bash
python3 solve.py                 # -> AGEFCGFEEAACBCDCBHCGGGHD  (stderr: passage 별 오차표)
./verify.sh                      # VM 에서 오답 거부 / 정답 수락 확인
FULL=1 ./verify.sh               # 타임락까지 돌려 flag.txt 와 대조 (10-20분)
```

### 결과
타임락 해제 후 라벨(= 플래그, VM 실행 로그 `work/monet/out.txt`, 약 24분 소요):

`LISATHON{c0l0ur_l1v3s_1n_th3_3y3_n0t_1n_th3_p41nt}`
