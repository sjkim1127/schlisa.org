#!/usr/bin/env python3
"""CANDrive: 찾은 조작 프레임을 can0 으로 '연속 스트리밍'(단일 프레임은 유지 안 됨).
사용(웹 셸): python3 drive.py   — 아래 SIGNALS 의 ID/바이트를 analyze_trc.py 결과에 맞게 채운 뒤 실행.
한 개 이상의 프레임을 동일 주기로 계속 보낸다(원 ECU 의 주기와 같게). Ctrl-C 로 중단."""
import time, can

CHAN, PERIOD = "can0", 0.02          # 50 Hz (analyze_trc 의 주기 결과로 조정)
# {이름: (arbitration_id, bytes)} — 값은 analyze_trc.py 결과로 채운다 (예시는 자리표시자)
SIGNALS = {
    "throttle": (0x000, bytes(8)),
    "steer":    (0x000, bytes(8)),
    "brake":    (0x000, bytes(8)),
}
PLAN = [                              # (지속 초, {이름: 8바이트 교체값 or None})
    (5.0, {"throttle": None}),        # 직진 가속
    (2.0, {"throttle": None, "steer": None}),   # 좌/우 조향 값으로 교체
    (3.0, {"brake": None}),           # 정지
]

def frame(cid, data): return can.Message(arbitration_id=cid, data=data, is_extended_id=cid > 0x7FF)

def main():
    bus = can.Bus(channel=CHAN, interface="socketcan")
    for dur, patch in PLAN:
        end = time.time() + dur
        while time.time() < end:
            for name, (cid, data) in SIGNALS.items():
                d = patch.get(name) or (data if name in patch else None)
                if d is not None and cid: bus.send(frame(cid, d))
            time.sleep(PERIOD)

if __name__ == "__main__":
    main()
