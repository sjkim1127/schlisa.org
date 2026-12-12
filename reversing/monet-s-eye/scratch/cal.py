import cv2, numpy as np
im=cv2.imread('../files/monets_eye/opticien_1924.jpg').astype(int)
B,G,R=im[...,0],im[...,1],im[...,2]
mask=((G-R)>18).astype(np.uint8)*255   # teal
print(mask.mean()/255)
cv2.imwrite('mask.png',mask)
h,w=mask.shape
def score(img,axis):
    p=img.sum(axis=axis).astype(float)
    return p.var()
best=None
for ang in np.arange(-1.5,1.51,0.05):
    M=cv2.getRotationMatrix2D((w/2,h/2),ang,1)
    r=cv2.warpAffine(mask,M,(w,h))
    sh=score(r[300:1300,300:1800],1); sv=score(r[300:1300,300:1800],0)
    print(round(ang,2),int(sh),int(sv))
