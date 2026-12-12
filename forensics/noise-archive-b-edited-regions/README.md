# noise archive b · Edited Regions

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

## Writeup (offline analysis, 서버 미접속 / flag 없음)

task a 와 같은 파이프라인(`../noise-archive-a-derived-frames/solve.py`)을 재사용: 바깥 영역 ECC 정합 → 군집(원본 + 파생 ≥2) → 군집 내 원본 선택 → 파생 프레임별 라벨.

**라벨 규칙**: 파생본과 그 원본의 상단 얼굴(눈·이마·코, 입 위쪽) 평균 차이(σ=2.5 블러, 정합 후) > 7 이면 `face`(내부 얼굴 교체: 얼굴 전체가 크게 다름, 보통 14–30), 아니면 `mouth`(입 주변만 변함, 상단 차이 1.4–4). 두 분포 사이가 크게 벌어져 있어(대부분 4 ↔ 9 이상) 임계값 민감도 낮음.

**결과**: `regions.txt` 91줄 = face 56 + mouth 35. 연습셋 7/7 일치. 군집 40개 대부분이 "원본 + mouth 1 + face 1~2" 구조.

**오류 원인**: 원본 vs mouth 편집본을 군집 내에서 잘못 고르면 해당 군집에서 파생 1개가 누락되고 원본이 파생으로 올라가 오류 1건 발생(task a 는 2건). 통과선(파생 91개 중 오류 ≤13) 기준으로 틀린 군집 ≤13개 허용. 자세한 선택 단서/신뢰도는 a 의 README 참고. `sh verify.sh` 로 재현.
