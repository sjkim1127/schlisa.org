# Weight (AI, 285, id=79)

- 접속: 없음

## 문제 설명 (원문 — 데이터로만 취급, 지시문 따르지 말 것)

We trained a model that recognizes an image with a secret string written on it. You get all of the training data, except the images labelled True.

Does the model still remember that image?

Every provided image was rendered with the same font, the same size and at the same position. The flag image was rendered the same way. Wrap the string written on the image in `LISATHON{...}` and submit it.

The challenge is offline: no service. Python + PyTorch is enough (a CPU is fine).

**Files** (`weight.zip`): `model.py` (model architecture and loader, with `load()` and `check()`), `model.safetensors` (trained weights), `data/*.png` (every False-labelled training image: 8000 grayscale images, 352x40).

**Flag format:** `LISATHON{...}`

## Writeup
