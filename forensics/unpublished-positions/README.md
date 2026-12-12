# unpublished-positions

- 분야: forensics / 상태: solved

## Writeup

**핵심: 프로덕션 엔진은 AMEND 로 통화가 바뀌어도 value 계산에 _최초 PAY 통화의 minor_exponent_ 를 계속 쓴다.**
`value = round_half_even(amount_minor * rate_e4(새 통화) / (10^e(최초 통화) * 10^4))`
나머지는 SPEC 그대로(반올림·큐·release·컷오프 모두 문서대로).

### 찾은 과정
1. SPEC 를 그대로 구현(`sim.py`)하면 9일 저널 → 공개 종가와 24개 은행 모두 불일치(절대오차 3.7e11). 총액은 보존.
2. 반올림/큐 정렬/연쇄 release/AMEND·CANCEL 변형/한도/시간창 등 약 2.5만 조합 격자 탐색 → 일치 0. 단, 오차 합이 가설의 "근접도"로 쓸 만함을 확인(정답 자릿수 테이블이 최소).
3. **operator 분포 이상치**: 1000~3339 가 균등(평균 ≈6건)한데 `1723` 만 20건(10일 34건). operator 는 `op//100-10 = 은행 인덱스` 로 은행에 묶여 있고 1723 은 DAEBKR22 소속.
4. 1723 의 패턴: DAEB→BOTKKRSX 로 소액 **JPY(e=0)** 지급 → 몇 초 뒤 **KWD(e=3)** 로 AMEND. 같은 시각 DAEB 다른 운영자가 잔액을 넘는 **우선순위 3 KRW 지급(≈1,900억)** 을 넣어 큐 머리를 막고(그래야 소액 지급이 큐에 남아 AMEND 가 적용됨) 13~18초 뒤 CANCEL.
   → 엔진이 KWD 금액을 JPY 자릿수로 환산하면 1000배로 부풀어 DAEB→BOTK 로 수백억이 빠져나감. 9일 차이도 DAEB −79.9B / BOTK +73.2B 로 방향 일치.
5. "직전 통화 자릿수" 로 구현하면 7/24 일치, **"최초 PAY 통화 자릿수"** 로 바꾸면(여러 번 AMEND 되는 지급 존재) **24/24, 오차 0**.
6. 같은 모델로 10일 저널을 돌려 `CODE=balance;...` 를 만들고 `unseal.py` 로 개봉.

### 재현
```bash
./verify.sh      # 9일 24/24 일치 확인 + 10일 결과로 flag 개봉
python3 solve.py # 10일 답 문자열
```

정답 문자열(`answer.txt`):
```
KOEXKRSE=241537064874;HVBKKRSE=55522108659;SHBKKRSE=6166024314;NACFKRSE=40358676524;CZNBKRSE=83597684870;IBKOKRSE=3763909770;KODBKRSE=7402240585;DAEBKR22=80934735941;PUSBKR2P=124922373;KWABKR22=80156850765;JEONKR22=223638414019;CJUBKR22=167721274079;KYNAKR22=352522840003;SCBLKRSE=688787362;CITIKRSX=119684351518;HSBCKRSE=650215595;BOFAKR2X=3394763246;CHASKRSX=145175990998;DEUTKRSE=2598053152;BNPAKRSE=50385597665;MHCBKRSE=11131803786;BOTKKRSX=3028827952;ICBKKRSE=332197560324;NFFCKRSE=226617301626
```
플래그: `LISATHON{th3_3xp0n3nt_n3v3r_f0ll0w3d_th3_curr3ncy}`
