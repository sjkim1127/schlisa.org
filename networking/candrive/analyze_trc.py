#!/usr/bin/env python3
"""CANDrive: ~/reference/*.trc (PCAN-View) 를 대조해 조작 신호(가속/제동/조향)의 CAN ID·바이트 필드를 찾는다.
사용: python3 analyze_trc.py ~/reference/*.trc      (웹 셸 안에서 실행; 표준 라이브러리만 사용)
출력: 파일별 ID 목록, idle 대비 달라지는 ID/바이트, 가속·제동·좌우 조향 후보와 값 범위.
"""
import re, sys, collections, statistics, glob, os

def parse_trc(path):
    """PCAN-View .trc(v1.1/v2.x) 파서. 반환: [(t_ms, can_id(int), data(bytes))]"""
    frames = []
    for line in open(path, errors="replace"):
        line = line.strip()
        if not line or line.startswith(";"):
            continue
        tok = line.split()
        # v1.1:  N  t  ID  DLC  d0 .. d7        v2.x:  N  t  DIR  ID  RSV  DLC  d0 ..
        try:
            if re.fullmatch(r"\d+\)", tok[0]) or tok[0].isdigit():
                nums = tok[1:]
                t = float(nums[0])
                if re.fullmatch(r"[A-Za-z]{2}", nums[1]):          # v2: 3rd column is direction (Rx/Tx)
                    cid = int(nums[2], 16); dlc = int(nums[4]); data = nums[5:5+dlc]
                else:                                              # v1.1
                    cid = int(nums[1], 16); dlc = int(nums[2]); data = nums[3:3+dlc]
                frames.append((t, cid, bytes(int(x, 16) for x in data)))
        except (ValueError, IndexError):
            continue
    return frames

def per_id(frames):
    d = collections.defaultdict(list)
    for t, cid, data in frames:
        d[cid].append(data)
    return d

def byte_stats(msgs):
    out = []
    n = max(len(m) for m in msgs)
    for i in range(n):
        vals = [m[i] for m in msgs if len(m) > i]
        out.append((min(vals), max(vals), statistics.mean(vals), len(set(vals))))
    return out

def main(paths):
    data = {}
    for p in paths:
        name = os.path.basename(p).split(".")[0]
        fr = parse_trc(p)
        data[name] = per_id(fr)
        dur = (fr[-1][0] - fr[0][0]) / 1000 if fr else 0
        print(f"[{name}] frames={len(fr)} ids={len(data[name])} duration={dur:.1f}s")
    base = data.get("idle") or next(iter(data.values()))
    print("\n=== idle 대비 달라지는 (ID, 바이트) — 조작 입력 후보 ===")
    for name, ids in data.items():
        if name == "idle":
            continue
        print(f"\n-- {name}")
        rows = []
        for cid, msgs in ids.items():
            if cid not in base:
                rows.append((cid, "idle 에 없던 ID", "")); continue
            a, b = byte_stats(base[cid]), byte_stats(msgs)
            for i in range(min(len(a), len(b))):
                if abs(b[i][2] - a[i][2]) > 3 or b[i][1] != a[i][1] or b[i][0] != a[i][0]:
                    rows.append((cid, f"byte{i}", f"idle[{a[i][0]}..{a[i][1]}] -> {name}[{b[i][0]}..{b[i][1]}] mean {a[i][2]:.1f}->{b[i][2]:.1f}"))
        for cid, where, info in sorted(rows)[:25]:
            print(f"  0x{cid:03X} {where} {info}")
    print("\n=== 각 ID 의 전송 주기(ms) — 스트리밍 간격 결정용 ===")
    for name in ("idle",) if "idle" in data else list(data)[:1]:
        pass
    allfr = parse_trc(paths[0]); byid = collections.defaultdict(list)
    for t, cid, _ in allfr: byid[cid].append(t)
    for cid, ts in sorted(byid.items()):
        if len(ts) > 3:
            dt = statistics.median([b - a for a, b in zip(ts, ts[1:])])
            print(f"  0x{cid:03X}: 주기 약 {dt:.0f} ms ({len(ts)}프레임)")

if __name__ == "__main__":
    paths = sys.argv[1:] or sorted(glob.glob(os.path.expanduser("~/reference/*.trc")))
    if not paths:
        sys.exit("사용: analyze_trc.py <파일.trc ...>")
    main(paths)
