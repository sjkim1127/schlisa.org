import struct
def parse(path='files/72_flight.tlog'):
    d=open(path,'rb').read(); i=0; out=[]
    while i<len(d):
        ts=struct.unpack('>Q',d[i:i+8])[0]; i+=8
        assert d[i]==0xFD,(i,d[i:i+4])
        ln=d[i+1]; inc=d[i+2]; seq=d[i+4]; sy=d[i+5]; co=d[i+6]
        mid=d[i+7]|d[i+8]<<8|d[i+9]<<16
        pl=d[i+10:i+10+ln]; tot=10+ln+2+(13 if inc&1 else 0)
        out.append(dict(ts=ts,seq=seq,sys=sy,comp=co,id=mid,pl=pl,inc=inc,raw=d[i:i+tot]))
        i+=tot
    return out
if __name__=='__main__':
    import collections
    m=parse(); print(len(m))
    print(collections.Counter((x['sys'],x['comp'],x['id'],x['inc']) for x in m))
