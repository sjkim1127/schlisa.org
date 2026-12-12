#!/usr/bin/env python3
"""downlink-deputy 후보 전송기.
- candidates.txt 의 후보를 위에서부터 하나씩, 연결 1개씩 순차로 보낸다 (동시 접속 없음).
- 전송 간격 4초 (대회 규칙: 3초 이상).
- 응답이 'rejected' 가 아니거나 연결 오류가 나면 즉시 멈춘다.
- 결과는 send.log.json 에 남긴다.
사용: python3 send.py            (전부)
      python3 send.py P1 P3      (이름 앞부분으로 골라서)
"""
import socket, sys, time, json, os

HOST, PORT, GAP = "ctf.schlisa.org", 32528, 4.0
HERE = os.path.dirname(os.path.abspath(__file__))

def load():
    out = []
    for line in open(os.path.join(HERE, "candidates.txt")):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        name, hx = line.split("\t")
        bytes.fromhex(hx)  # 형식 확인
        out.append((name, hx))
    return out

def ask(hexstr):
    s = socket.create_connection((HOST, PORT), timeout=10)
    s.settimeout(8)
    s.sendall((hexstr + "\n").encode())
    data = b""
    try:
        while True:
            c = s.recv(4096)
            if not c:
                break
            data += c
    except socket.timeout:
        pass
    s.close()
    return data.decode(errors="replace").strip()

if __name__ == "__main__":
    pick = sys.argv[1:]
    log = []
    for i, (name, hx) in enumerate(load()):
        if pick and not any(name.startswith(p) for p in pick):
            continue
        if log:
            time.sleep(GAP)
        try:
            r = ask(hx)
        except Exception as e:
            print(f"{name}: 연결 오류, 중단: {e}")
            log.append((name, hx, f"ERROR {e}"))
            break
        print(f"{name}: {r!r}")
        log.append((name, hx, r))
        if r != "rejected":
            print(">>> rejected 가 아님. 여기서 멈춤. 위 응답을 확인하세요.")
            break
    json.dump(log, open(os.path.join(HERE, "send.log.json"), "w"), indent=1, ensure_ascii=False)
