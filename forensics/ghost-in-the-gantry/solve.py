#!/usr/bin/env python3
import zipfile, io, glob, os, sys
import numpy as np, pydicom
here = os.path.dirname(os.path.abspath(__file__))
z = zipfile.ZipFile(glob.glob(os.path.join(here, 'files', '*gantry_archive.zip'))[0])
im = pydicom.dcmread(io.BytesIO(z.read('gantry_archive/PT000000/ST000000/SE000000/IM000000')))
pr = pydicom.dcmread(io.BytesIO(z.read('gantry_archive/PT000000/ST000000/SE000001/PR000000')))
p1 = im[0x0009, 0x1001].value.strip()
bits = (im.pixel_array & 1).ravel()
raw = np.packbits(bits).tobytes()
p2 = raw[:raw.index(b'\x00')].decode()
p3 = pr.GraphicAnnotationSequence[0].TextObjectSequence[0].UnformattedTextValue
print(p1 + p2 + p3)
