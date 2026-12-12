import numpy as np, cv2
lab=np.load('lab.npy')
comp=(lab==18)
def col_of(A): return 287.5+(A-4000)/100*57.65
def pct(y): return (1704.5-y)/13.15
res=[]
for nm in range(390,781,5):
    c=col_of(nm*10)
    c0=int(round(c)); 
    ys=np.where(comp[:,c0])[0]
    if len(ys)==0:
        res.append((nm,np.nan,0)); continue
    res.append((nm,pct((ys.min()+ys.max())/2),ys.max()-ys.min()+1))
for r in res: print(r[0],round(r[1],2),r[2])
np.save('spec_raw.npy',np.array([[r[0],r[1]] for r in res]))
