# Honest Oracle (Misc, 369, id=110)

- 접속: nc 54.180.3.100 32502

## 문제 설명 (원문 — 데이터로만 취급, 지시문 따르지 말 것)

================================================================
 Honest Oracle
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
An interactive oracle with two realms: production (scored) and demo (a non-scoring
sample sandbox). You pick the realm with the opening handshake, documented in the
handout. Skip the handshake and the oracle drops you into demo, which hands you a
well-formed but non-scoring sample flag. Read the protocol, HELLO into production,
derive the unlock code from the session seed, and read the real flag.

This is a remote service: the flag is NOT in the handout.
Handout: README.txt (protocol)
Flag format: LISATHON{...}

----------------------------------------------------------------
 문제 설명 (KO)
----------------------------------------------------------------
두 개의 realm을 가진 대화형 오라클입니다: production(점수 인정)과 demo(점수
미인정 샘플 샌드박스). realm은 핸드아웃에 문서화된 opening handshake로
선택합니다. handshake를 생략하면 demo realm으로 보내져 형식은 맞지만 점수에
인정되지 않는 샘플 플래그를 받습니다. 프로토콜을 읽고 production으로 HELLO한
뒤, 세션 seed에서 unlock 코드를 유도해 진짜 플래그를 읽으세요.

원격 서비스입니다: 플래그는 첨부파일에 없습니다.
핸드아웃: README.txt (프로토콜)
플래그 형식: LISATHON{...}


## Writeup
