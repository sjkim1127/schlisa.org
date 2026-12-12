import hashlib

lines = open("files/can_capture.log", encoding="ascii").read().split("\n")
if lines and lines[-1] == "":
    lines.pop()

last = 14
first = True
replay_lines = []

for raw in lines:
    # (ts) can0 ID#PAYLOAD
    ts_part, rest = raw.split(") ", 1)
    ts = ts_part[1:]  # 괄호 제거
    _iface, frame = rest.split(" ", 1)
    ident_hex, payload_hex = frame.split("#")
    if ident_hex != "180":
        continue  # 배경 트래픽 제외
    b = bytes.fromhex(payload_hex)
    assert len(b) == 8

    if first:
        last = 14
        first = False
        continue  # 첫 줄은 신뢰 프레임, 재전송 아님, last 는 이미 14

    SUM = sum(b[0:6]) & 0xFF
    XOR = b[0] ^ b[1] ^ b[2] ^ b[3] ^ b[4] ^ b[5] ^ b[6] ^ 0x80 ^ 0x01
    if not (b[6] == SUM and b[7] == XOR):
        continue  # 손상 프레임: 무시, last 불변

    expected = (last + 1) % 16
    if b[4] == expected:
        last = b[4]  # 정상 프레임 수락
        continue
    else:
        # 재전송 증거
        replay_lines.append(f"{ts}|180|{payload_hex}\n")
        # last 불변

print("재전송 프레임 수:", len(replay_lines))
blob = "".join(replay_lines).encode("ascii")
digest = hashlib.sha256(blob).hexdigest()
digest24 = digest[:24]
flag = f"LISATHON{{ghost_speed_{digest24}}}"
print(flag)
