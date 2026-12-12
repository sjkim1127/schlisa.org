import numpy as np, re, sys
sys.path.insert(0,'.')
from parse_lum import parse
D='scratch/v/lib/python3.12/site-packages/luxpy/toolboxes/indvcmf/data/'
def rd(f):
    t=open(D+f,'rb').read().decode().replace('\r','\n')
    return np.array([[float(x) for x in l.replace(',',' ').split()] for l in t.split('\n') if l.strip()])
def load_abs():
    rows=[l.split(',') for l in open(D+'cietc197_absorbances0_1nm.dat').read().split('\n') if l.strip()]
    a=[]
    for r in rows:
        w=float(r[0])
        if abs(w/5-round(w/5))<1e-6 and 390<=w<=780:
            a.append([float(x) if x.strip() else -np.inf for x in r[2:5]])
    return np.array(a)
ALMS=load_abs(); MAC=rd('asano_cie2006_RelativeMacularDensity.dat')[:,0]; DOC=rd('asano_cie2006_docul.dat')
WL=np.arange(390,781,5.0)
assert len(ALMS)==79 and len(MAC)==79 and len(DOC)==79
def lens_density(age):
    if age<=60: return DOC[:,0]*(1+0.02*(age-32))+DOC[:,1]
    return DOC[:,0]*(1.56+0.0667*(age-60))+DOC[:,1]
def fundamentals(fs=10.0, age=83.6, lens=True, quantal=True):
    dmac=0.485*np.exp(-fs/6.132)*MAC
    dlm=0.38+0.54*np.exp(-fs/1.333); ds=0.30+0.45*np.exp(-fs/1.333)
    dl=lens_density(age) if lens else 0
    out=[]
    for j,dm in enumerate([dlm,dlm,ds]):
        a=1-10**(-dm*10**ALMS[:,j])
        out.append(a*10**(-dmac-dl))
    return np.array(out)   # 3 x 79  (quantal)
