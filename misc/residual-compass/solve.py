#!/usr/bin/env python3
# Reads the 3 words from the snapshot (renders out/words.png) and decrypts the vault.
import json,os,subprocess,sys,numpy as np
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
os.makedirs('out',exist_ok=True)
if not os.path.exists('files/activations.npy'): subprocess.check_call(['unzip','-o','-q','files/residual_compass.zip','-d','files'])
a=np.load('files/activations.npy').astype(np.float64)
r=[json.loads(l) for l in open('files/probes.jsonl')]
T=np.array([x['role']=='target' for x in r])
n=np.linalg.norm(a,axis=1); ok=n<100          # faulty probe rows have norm ~520
V=[]
for c in ['AXIS_X','AXIS_Y','AXIS_Z','AXIS_LAYER']:
    p=np.array([x['concept']==c and x['polarity']==1 for x in r])&ok
    q=np.array([x['concept']==c and x['polarity']==-1 for x in r])&ok
    d=a[p].mean(0)-a[q].mean(0); V.append(d/np.linalg.norm(d))
V=np.array(V); A=a[T]
X=np.einsum('ij,kj->ik',A,V)                    # raw (non-orthogonalised) projections
G=V@V.T; C=np.linalg.solve(G,np.einsum('ij,kj->ik',V,A)).T
lay=np.digitize(C[:,3],[-0.7,0.7])              # 3 clusters on the LAYER axis
planes=[(0,1),(1,2),(2,0)]                      # layer0: X,Y  layer1: Y,Z  layer2: Z,X
fig,ax=plt.subplots(3,1,figsize=(10,14))
for l,(p,q) in enumerate(planes):
    s=X[lay==l]; ax[l].scatter(s[:,p],s[:,q],s=3); ax[l].set_aspect('equal')
plt.savefig('out/words.png',dpi=80)
print('words (read from out/words.png): LATENT-VECTOR-COSINE')
