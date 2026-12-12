================================================================
 The Impostor's Answer - local copy of the service
================================================================


This folder contains the service program and the
libraries it runs with.

Files
  s7online                     the service program (PIE, full RELRO, NX, stack canary; Debian 12)
  libc.so.6, ld-linux-x86-64.so.2 the libraries the service runs with, taken from the server
  Dockerfile                   the same setup as the service, on exactly these libraries
  flag.txt                     a placeholder flag for your local instance

Run it locally
  docker build -t impostor .
  docker run --rm -p 1102:1102 impostor
  nc 127.0.0.1 1102    # the service: nc ctf.schlisa.org 32549

Without Docker
  ./s7online            # it speaks on stdin/stdout: the CPU is whoever is on the other side
                             # (python3 exploit.py --local ./s7online does exactly that)

The flag in your local instance is a placeholder; the real one is on the service.
Flag format: LISATHON{...}
