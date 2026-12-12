# Gomoku Showdown

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

## 진행 기록 (2026-12-12 낮, 미해결)
- 서버: REST (`/api/games`, `/api/games/<id>/moves {x,y,ply,round}`), 흑(컴퓨터) 선공, 백(참가자). 연승은 `previous`/`round` 로 이어짐.
- 상대 흑의 수를 Rapfi(Gomocup 우승 엔진, freestyle 신경망)에 같은 국면으로 물어본 결과 9/9 일치 → 서버 AI = Rapfi 급.
- Rapfi 백(4초/수) 1판 50수 만에 패배. 후공(백) + 동급 엔진이라 3연승은 비현실적.
- CTFd 태그가 `anti-ai:engine-strength`, `time-sink` 로, 엔진 강도를 이용한 시간 함정으로 판단해 중단.
