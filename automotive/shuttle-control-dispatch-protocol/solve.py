import socket, re, time, hashlib

HOST, PORT = "ctf.schlisa.org", 32527

def fib_mod(n, mod=10**9):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, (a + b) % mod
    return a

s = socket.create_connection((HOST, PORT), timeout=10)
buf = b""

def readline(timeout=10):
    global buf
    s.settimeout(timeout)
    t0 = time.monotonic()
    while b"\n" not in buf:
        chunk = s.recv(4096)
        if not chunk:
            raise EOFError("connection closed, buf=" + repr(buf))
        if chunk and buf == b"" :
            pass
        buf += chunk
    line, buf2 = buf.split(b"\n", 1)
    buf = buf2
    return line.decode(errors="replace"), t0

log = []
ans = None
while True:
    line, t_recv_start = readline()
    log.append(line)
    print("RECV:", line)
    m = re.search(r"N\s*=\s*(\d+)", line)
    if m:
        n = int(m.group(1))
        ans = fib_mod(n)
        s.sendall((str(ans) + "\n").encode())
        print("SENT:", ans)
        continue
    if line.rstrip().endswith("GO!"):
        # stage2: 서버가 이 줄을 '보내기 시작한' 시점 기준 1.5s 후 도착해야 함
        t0 = time.monotonic()
        target = t0 + 1.5
        # 네트워크 latency 를 감안해 1.45s 지점에 전송 시작
        while time.monotonic() < target - 0.05:
            time.sleep(0.005)
        s.sendall(b"LISA_DISPATCH\n")
        print("SENT: LISA_DISPATCH @", time.monotonic() - t0)
        continue
    m = re.search(r"Nonce\s*=\s*([0-9a-fA-F]{16})", line)
    if m:
        nonce = m.group(1)
        h = hashlib.sha256((nonce + str(ans)).encode()).hexdigest()
        s.sendall((h + "\n").encode())
        print("SENT:", h)
        continue
    if "LISATHON{" in line:
        print("FLAG LINE:", line)
        break
    if "fail" in line.lower() or "error" in line.lower() or "실패" in line:
        print("FAILURE, aborting")
        break
