import sys,numpy as np
fs=16000
def post(tracks,fn):
    mix=np.zeros(len(tracks[0]),dtype=np.int64)
    n=np.arange(len(tracks[0]))
    w=fn(n*7143.98169426319/fs)
    for t,x in enumerate(tracks):
        y=np.trunc(x.astype(float)*w).astype(np.int64)
        y=y.astype(np.int16).astype(np.int64)
        if t&1: y=y[::-1]
        mix+=y
    out=np.where(mix<0,(mix+3)>>2,mix>>2)
    return out.astype(np.int16)
if __name__=='__main__':
    pre=sys.argv[1]; ref=sys.argv[2]
    tr=[np.load(f'{pre}{t}.npy') for t in range(4)]
    r=np.frombuffer(open(ref,'rb').read()[44:],dtype='<i2')
    for name,fn in [('cos',np.cos),('sin',np.sin)]:
        o=post(tr,fn); print(name,(o==r).mean(),np.abs(o.astype(int)-r).max())
