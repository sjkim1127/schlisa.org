#!/usr/bin/env python3
import socket, os
tok=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'token.json')).read().strip()
s=socket.create_connection(('ctf.schlisa.org',32529),timeout=15)
f=s.makefile('rw',newline='\n')
# server prints a banner and a description line before reading our token
for _ in range(2): print('banner:',f.readline().strip())
f.write(tok+'\n'); f.flush()
print('reply:',f.readline().strip())
