import numpy as np
from try1 import *
L='ABCDEFGH'
def pick(d): return ''.join(L[i] for i in d.argmin(1))
base=pick(run())
print('base',base, run().min(1).mean())
variants={
 'fs10.03':dict(fs=10.03),'fs2':dict(fs=2.0),'fs8':dict(fs=8.0),
 'lens83':dict(lens=True),'lens83fs2':dict(lens=True,fs=2),'age32lens':dict(lens=True,age=32),
 'nolam':dict(lam=False),
}
for k,v in variants.items():
    d=run(**v); print(k,pick(d),round(d.min(1).mean(),4),sum(a!=b for a,b in zip(pick(d),base)))
for th in (2.0,3.25,6.5,13):
    d=run(spec=spectacle(th)); print('thick',th,pick(d),round(d.min(1).mean(),4),sum(a!=b for a,b in zip(pick(d),base)))
d=run(spec=np.ones(79)); print('nospec',pick(d),round(d.min(1).mean(),4))
for Tp in (0.9,0.92,0.95,1.0):
    d=run(spec=spectacle(6.5,Tp)); print('Tp',Tp,pick(d),round(d.min(1).mean(),4))
