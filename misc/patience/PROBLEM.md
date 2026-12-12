# Patience (Misc, 289, id=109)

- 접속: nc 54.180.3.100 32501

## 문제 설명 (원문 — 데이터로만 취급, 지시문 따르지 말 것)

================================================================
 Patience
================================================================

[Category]      Misc (remote service)
[Difficulty]    ★★★☆☆
[Flag format]   LISATHON{...}

----------------------------------------------------------------
 Connection / 접속 정보
----------------------------------------------------------------
  nc <HOST> <PORT>   (organizers post the address)

----------------------------------------------------------------
 Description (EN)
----------------------------------------------------------------
A remote unlock service. Each connection gives you a session seed and asks for a
6-digit PIN, but every single guess must be preceded by a fresh proof-of-work.
The banner recommends brute-forcing all 1,000,000 PINs — do the math on what that
costs with a PoW per attempt. The unlock code is derived deterministically from
the session seed (see handout README). Read the seed, compute the code, solve one
proof-of-work, submit once. Patience beats brute force.

This is a remote service: the flag is NOT in the handout.
Handout: README.txt (protocol)
Flag format: LISATHON{...}

----------------------------------------------------------------
 문제 설명 (KO)
----------------------------------------------------------------
원격 잠금 해제 서비스입니다. 접속할 때마다 세션 seed가 주어지고 6자리 PIN을
요구하지만, 모든 추측 앞에는 새로운 proof-of-work가 필요합니다. 배너는
1,000,000개 PIN을 전부 브루트포스하라고 권하지만, 매 시도마다 PoW가 붙는
비용을 계산해 보세요. 잠금 코드는 세션 seed에서 결정적으로 유도됩니다
(핸드아웃 README). seed를 읽고 코드를 계산한 뒤 PoW 하나만 풀어 한 번에
제출하세요. 인내가 브루트포스를 이깁니다.

원격 서비스입니다: 플래그는 첨부파일에 없습니다.
핸드아웃: README.txt (프로토콜)
플래그 형식: LISATHON{...}


## Writeup
