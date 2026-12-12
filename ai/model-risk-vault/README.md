# Model Risk Vault

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

## 해결 (Writeup)

노트북 3개의 마지막 셀이 조각을 만든다: 조각1=K-Means 클러스터→숫자 매핑(0..9 순서), 조각2=최종 트리의 `argmax(feature_importances_)`, 조각3=CNN 총 파라미터 수.
Colab 없이 핀 버전(numpy 2.1.3, scipy 1.16.3, scikit-learn 1.6.1, 단일 스레드)으로 재현했다.

- 조각1 = `5436079281` (매핑 {0:5,1:4,2:3,3:6,4:0,5:7,6:9,7:2,8:8,9:1}). macOS arm64 와 Linux x86 에서 결과 동일(정확도 0.517).
- 조각2 = `p489` (두 환경 모두 argmax 489. 깊이 선택은 Mac 10 / Linux 12 로 달랐지만 최상위 픽셀은 같음).
- 조각3 = `225034`: conv1 320 + conv2 18,496 + dense128 204,928 (flatten 5x5x64=1600) + dense10 1,290.
- 플래그 `LISATHON{5436079281_p489_225034}`. 재현: `./verify.sh`.
