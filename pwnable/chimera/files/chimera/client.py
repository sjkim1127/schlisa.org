#!/usr/bin/env python3
"""
Chimera -- player client.

Speaks the console protocol (local or remote). The demo session below is just a
legal warm-up that shows the two value types and the tag check -- it is NOT a
solution.

    python3 client.py                 # run the demo against ./chimera locally
    python3 client.py HOST PORT       # against the live service
    python3 client.py HOST:PORT
"""
import os, socket, subprocess, sys

DEMO = [
    "ref 0 5",      # slot 0 = REF to cell 5 (a legal handle into your region)
    "read 0",       # -> cell=0  (your cells start zeroed)
    "int 3 1234",   # slot 3 = INT 1234
    "read 3",       # -> error: not a reference  (the tag check at work)
]

class Chimera:
    def __init__(self, argv):
        self.remote = len(argv) >= 3 or (len(argv) == 2 and ":" in argv[1])
        self.buf = b""
        if self.remote:
            host, port = (argv[1].split(":") if ":" in argv[1] else (argv[1], argv[2]))
            self.sock = socket.create_connection((host, int(port)), timeout=15)
        else:
            if not os.path.exists("./chimera"):
                sys.exit("local binary ./chimera not found")
            env = dict(os.environ); env.setdefault("FLAG", "LISATHON{local_test_set_FLAG_env}")
            self.proc = subprocess.Popen(["./chimera"], stdin=subprocess.PIPE,
                                         stdout=subprocess.PIPE, env=env)

    def cmd(self, line):
        data = (line + "\n").encode()
        if self.remote:
            self.sock.sendall(data); return self._read_remote()
        self.proc.stdin.write(data); self.proc.stdin.flush()
        return self.proc.stdout.readline().decode("latin1").rstrip("\n")

    def _read_remote(self):
        while b"\n" not in self.buf:
            d = self.sock.recv(4096)
            if not d: return ""
            self.buf += d
        line, _, self.buf = self.buf.partition(b"\n")
        return line.decode("latin1")

    def drain_banner(self):
        # consume the banner lines before the demo (local: readline; remote: same)
        for _ in range(9):
            self.cmd_readonly()

    def cmd_readonly(self):
        if self.remote: return self._read_remote()
        return self.proc.stdout.readline().decode("latin1").rstrip("\n")

def main():
    c = Chimera(sys.argv)
    c.drain_banner()
    for line in DEMO:
        print(f"> {line}")
        print(" ", c.cmd(line))

if __name__ == "__main__":
    main()
