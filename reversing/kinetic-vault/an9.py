import numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter
A=np.load('r1.npy').astype(float)*2-1
M=np.stack([A[t]*A[t+32] for t in range(32)])
tiles=[]
for t in range(32):
    S=uniform_filter(M[t],5); S=np.clip((S+0.3)/0.9,0,1); tiles.append((S*255).astype(np.uint8))
rows=[np.hstack(tiles[r*4:(r+1)*4]) for r in range(8)]
Image.fromarray(np.vstack(rows)).save('mont.png')
