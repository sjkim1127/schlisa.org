#!/usr/bin/env python3
"""weight: 모델 역산. 데이터와 같은 렌더(DejaVuSansMono-Bold 28pt, 오프셋(6,2))로 문자열을 그려
모델 로짓을 최대화하는 20자 문자열을 좌표 상승으로 찾는다."""
import os, sys, random, numpy as np, torch, matplotlib
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "files/weight")
import model as M

FP = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data/fonts/ttf/DejaVuSansMono-Bold.ttf")
FONT = ImageFont.truetype(FP, 28)
CHARS = "abcdefghijklmnopqrstuvwxyz0123456789_"
N = 20
net = M.load("files/weight/model.safetensors")

def render(s):
    im = Image.new("L", (352, 40), 255)
    ImageDraw.Draw(im).text((6, 2), s, font=FONT, fill=0)
    return np.asarray(im, dtype=np.float32) / 255.0

@torch.no_grad()
def logits(strs):
    x = torch.from_numpy(np.stack([render(s) for s in strs]))[:, None]
    return net(x).numpy()

def ascent(seed):
    rnd = random.Random(seed)
    s = [rnd.choice(CHARS) for _ in range(N)]
    best = logits(["".join(s)])[0]
    for sweep in range(8):
        changed = False
        for p in rnd.sample(range(N), N):
            cands = ["".join(s[:p] + [c] + s[p + 1:]) for c in CHARS]
            lg = logits(cands); j = int(lg.argmax())
            if lg[j] > best + 1e-6:
                best = lg[j]; s[p] = CHARS[j]; changed = True
        if not changed:
            break
    return "".join(s), float(best)

if __name__ == "__main__":
    torch.set_num_threads(8)
    res = []
    for seed in range(int(sys.argv[1]) if len(sys.argv) > 1 else 6):
        s, lg = ascent(seed); res.append((lg, s))
        print(seed, s, f"logit={lg:.2f}", "TRUE" if lg > 0 else "", flush=True)
    res.sort(reverse=True); print("best:", res[0])
