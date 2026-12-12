# 평문 트래픽에서 flag[i/3]= 조각을 모아 번호순으로 이어 붙인다.
import re, subprocess
raw = subprocess.run(["tshark","-r","files/capture.pcap","-T","fields","-e","frame.number","-e","tcp.dstport","-e","tcp.payload"],
                     capture_output=True, text=True).stdout
frags = {}
for line in raw.splitlines():
    p = line.split("\t")
    if len(p) < 3 or not p[2]: continue
    t = bytes.fromhex(p[2].replace(":","")).decode("utf-8","replace")
    for i, v in re.findall(r"flag\[(\d)/3\]=([^\s\"|)]+)", t):
        frags.setdefault(int(i), (p[0], v))
        print(f"frame {p[0]} port {p[1]}: [{i}/3] {v}")
print("".join(frags[i][1] for i in sorted(frags)))
