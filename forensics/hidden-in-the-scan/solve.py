# DICOM 픽셀 데이터에 연조직 레벨(~40 HU) 근방의 미세한 HU 차이로 텍스트가 숨겨져 있다.
# 배경 조직은 39~42 HU, 텍스트 픽셀은 44~52 HU 대역에 몰려 있어 이진화하면 글자가 드러난다.
import pydicom
import numpy as np
from PIL import Image

ds = pydicom.dcmread("files/scan.dcm")
px = ds.pixel_array.astype(np.float32)
slope = float(getattr(ds, "RescaleSlope", 1))
intercept = float(getattr(ds, "RescaleIntercept", 0))
hu = px * slope + intercept

region = hu[100:220, 130:380]
mask = (region >= 44) & (region <= 52)
img = (mask * 255).astype(np.uint8)
Image.fromarray(img).resize((img.shape[1] * 4, img.shape[0] * 4), Image.NEAREST).save("text_bin.png")
print("saved text_bin.png -- 육안으로 LISATHON{...} 확인")
