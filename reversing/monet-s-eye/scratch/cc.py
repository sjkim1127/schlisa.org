import cv2, numpy as np
rot=cv2.imread('rot.png'); g=cv2.cvtColor(rot,cv2.COLOR_BGR2GRAY)
dark=(g<110).astype(np.uint8)
# restrict to plot interior
m=np.zeros_like(dark); m[395:1700,235:2475]=1
dark*=m
op=cv2.morphologyEx(dark,cv2.MORPH_OPEN,np.ones((4,4),np.uint8))
n,lab,st,cen=cv2.connectedComponentsWithStats(op,connectivity=8)
print(n)
idx=np.argsort(-st[:,4])[:12]
for i in idx: print(i,st[i])
vis=np.full(rot.shape,255,np.uint8)
rng=np.random.RandomState(1)
for i in range(1,n):
    if st[i,4]>30: vis[lab==i]=rng.randint(0,200,3)
cv2.imwrite('cc.png',cv2.resize(vis,None,fx=0.6,fy=0.6,interpolation=cv2.INTER_AREA))
np.save('lab.npy',lab)
