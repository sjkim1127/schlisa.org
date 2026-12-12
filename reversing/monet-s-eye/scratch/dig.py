import cv2, numpy as np
rot=cv2.imread('rot.png'); g=cv2.cvtColor(rot,cv2.COLOR_BGR2GRAY)
dark=g<110
def col_of(A): return 287.5+(A-4000)/100*57.65
def pct(y): return (1704.5-y)/13.15
def runs(c):
    ys=np.where(dark[395:1700,c])[0]+395
    out=[];
    if len(ys)==0: return out
    s=ys[0];p=ys[0]
    for y in ys[1:]:
        if y!=p+1: out.append((s,p)); s=y
        p=y
    out.append((s,p)); return out
for A in [3950,4000,4300,4600,5000,5200,5500,5800,5850,6000,6500,7000,7450,7700]:
    c=int(round(col_of(A)))
    print(A,c,[(a,b,round(pct((a+b)/2),1)) for a,b in runs(c)])
