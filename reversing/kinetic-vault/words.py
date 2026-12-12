#!/usr/bin/env python3
"""각 릴의 f / f+32 프레임 일치도 맵(4프레임씩 묶음)을 PNG 로 저장 -> 단어가 이동하며 보인다."""
import sys, numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
from solve import load
out=sys.argv[1] if len(sys.argv)>1 else '/tmp'
for n in (1,2,3):
    fr,crc,w,h=load(f'files/reel_{n}.knt',0)
    A=np.array([np.unpackbits(np.frombuffer(f,dtype=np.uint8)).reshape(h,w) for f in fr])
    tiles=[np.clip((gaussian_filter((A[g*4:g*4+4]==A[32+g*4:36+g*4]).mean(0),1.5)-.5)/.35,0,1) for g in range(8)]
    img=(np.vstack([np.hstack(tiles[:4]),np.hstack(tiles[4:])])*255).astype(np.uint8)
    Image.fromarray(img).resize((1440,300)).save(f'{out}/reel{n}.png')
