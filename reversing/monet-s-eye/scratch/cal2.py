import cv2, numpy as np
im=cv2.imread('../files/monets_eye/opticien_1924.jpg')
h,w=im.shape[:2]
imi=im.astype(int)
mask=(((imi[...,1]-imi[...,2])>18)).astype(np.uint8)*255
best=(0,0)
for ang in np.arange(0.40,0.70,0.01):
    M=cv2.getRotationMatrix2D((w/2,h/2),ang,1)
    r=cv2.warpAffine(mask,M,(w,h))
    s=r[300:1300,300:1800].sum(1).astype(float).var()+r[300:1300,300:1800].sum(0).astype(float).var()
    if s>best[0]: best=(s,ang)
print(best)
ang=best[1]
M=cv2.getRotationMatrix2D((w/2,h/2),ang,1)
rot=cv2.warpAffine(im,M,(w,h),borderValue=(230,225,210))
cv2.imwrite('rot.png',rot)
r=cv2.warpAffine(mask,M,(w,h))
rows=r[:,300:2200].sum(1)/255; cols=r[300:1700,:].sum(0)/255
print('rows',[(i,int(v)) for i,v in enumerate(rows) if v>900])
print('cols',[(i,int(v)) for i,v in enumerate(cols) if v>650])
