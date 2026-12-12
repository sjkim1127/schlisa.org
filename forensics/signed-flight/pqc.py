import struct, collections
from parse import parse
from crc import crc_ok
M=[x for x in parse() if crc_ok(x['raw'])]
def U(fmt,pl):
    n=struct.calcsize(fmt); return struct.unpack(fmt,pl.ljust(n,b'\0'))
def decode(x):
    i=x['id'];pl=x['pl']
    if i==50000:
        sid,idx,tot,ln=U('<HBBB',pl[:5]); return ('chunk',sid,idx,tot,ln,pl.ljust(245,b'\0')[5:245])
    if i==50001:
        seq,ts,ep,sid=U('<QqIH',pl[:22]); nonce=pl.ljust(50,b'\0')[22:34]; cmd=pl.ljust(50,b'\0')[34:50]
        return ('cmd',sid,ep,seq,ts,nonce,cmd.rstrip(b'\0').decode())
    if i==50005:
        ts,ne,re,sid,role,fl=U('<qIIHBB',pl); return ('key',sid,chr(role),ne,re,fl,ts)
    if i==50003:
        seq,us,sid,res,ch=U('<QIHBB',pl); return ('ack',sid,seq,res,ch,us)
    if i==50004:
        miss,sid,rnd=U('<QHB',pl); return ('nack',sid,miss,rnd)
if __name__=='__main__':
    for k,x in enumerate(M):
        if x['id'] in (50001,50003,50004,50005):
            d=decode(x); print(k,x['ts'],x['sys'],x['seq'],d)
