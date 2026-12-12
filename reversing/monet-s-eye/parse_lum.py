import struct, numpy as np
M=0xffffffff
def parse(path):
    d=open(path,'rb').read()
    magic,ver,nb,start,step,nsets,ncards=struct.unpack_from('<IHHHHHH',d,0)
    key=struct.unpack_from('<I',d,0x10)[0]
    assert magic==0x4e4d554c and ver==3
    pos=0x20; ill=None; pas={}; cards={}
    while pos+8<=len(d):
        t,b1,b2,b3,ln,crc=struct.unpack_from('<BBBBHH',d,pos)
        seed=((t<<24)|(b1<<16)|(b2<<8)|0x5a)
        v=1 if key==seed else ((key^seed)*0x9E3779B1)&M
        buf=bytearray(d[pos+8:pos+8+ln])
        for i in range(ln):
            v^=(v<<13)&M; v^=v>>17; v^=(v<<5)&M
            buf[i]^=(v>>11)&0xff
        vals=[struct.unpack_from('<H',buf,0)[0]]; p=2
        while len(vals)<nb:
            r=0;s=0
            while True:
                c=buf[p];p+=1
                r|=(c&0x7f)<<s; s+=7
                if c<0x80:break
            vals.append(vals[-1]+((-(r&1))^(r>>1)))
        assert p==ln
        a=np.array(vals,float)
        if t==1: ill=a
        elif t==2: pas[b1]=a
        elif t==3: cards[(b1,b2)]=a
        pos+=8+ln
    wl=(start+step*np.arange(nb))/10.0
    return dict(wl=wl,ill=ill,pas=pas,cards=cards,hdr=(nb,start,step,nsets,ncards))
if __name__=='__main__':
    r=parse('files/monets_eye/swatches.lum')
    print(r['hdr'],r['ill'].mean(),r['ill'][:5],len(r['pas']),len(r['cards']))
    print(r['pas'][0].mean(),r['pas'][0][:5], [r['cards'][(0,j)].mean() for j in range(8)])
