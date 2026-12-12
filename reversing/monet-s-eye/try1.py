import numpy as np, model
from parse_lum import parse
r=parse('files/monets_eye/swatches.lum')
ill=r['ill']/1000; WL=model.WL
raw=np.load('scratch/spec_raw.npy'); y=raw[:,1].copy()/100
y[0]=0.06; y[-1]=y[-2]
Tp=0.9148
def spectacle(thick=6.5,Tp=Tp):
    ti=np.clip(y/Tp,1e-4,1)
    return Tp*ti**(thick/2.0)
def lms(R,spec,fs=10.0,age=83.6,lens=False,lam=True,fund=None):
    f=model.fundamentals(fs,age,lens) if fund is None else fund
    E=ill*R*spec*(WL if lam else 1)
    return f@E
def run(**kw):
    spec=kw.pop('spec',None)
    if spec is None: spec=spectacle()
    res=[]
    for s in range(24):
        P=lms(10**(-r['pas'][s]/4096),spec,**kw)
        C=np.array([lms(10**(-r['cards'][(s,j)]/4096),spec,**kw) for j in range(8)])
        d=np.linalg.norm(C/P-1,axis=1)   # relative cone-excitation error
        res.append(d)
    return np.array(res)
if __name__=='__main__':
    np.set_printoptions(linewidth=200,precision=4,suppress=True)
    d=run()
    print(d)
    srt=np.sort(d,1); print('best',srt[:,0]); print('ratio',srt[:,0]/srt[:,1])
