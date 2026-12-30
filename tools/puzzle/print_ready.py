"""Turn a generated picture into a 6000x4800 (20x16 in at 300 DPI) puzzle print file.
Usage: python3 print_ready.py in.png "Out Name.jpg" [left|center|right]
Also writes "Out Name.preview.jpg" (1500x1200) to look at and "Out Name.upload.jpg"
(full size, under 3.7 MB, for uploading to Printify through Chrome)."""
import os
import sys
import cv2, numpy as np
from PIL import Image

src, out = sys.argv[1], sys.argv[2]
side = sys.argv[3] if len(sys.argv) > 3 else "center"
a = cv2.imread(src)
assert a is not None, "cannot read " + src
h, w = a.shape[:2]
assert w >= 1500, f"source is only {w} px wide; generate at 1728x1344"
if w / h > 1.25:                                   # too wide: trim the sides
    nw = round(h * 1.25)
    x = {"left": 0, "center": (w - nw) // 2, "right": w - nw}[side]
    a = a[:, x:x + nw]
else:                                              # too tall: trim top and bottom
    nh = round(w / 1.25)
    y = (h - nh) // 2
    a = a[y:y + nh]
u = cv2.resize(a, (6000, 4800), interpolation=cv2.INTER_LANCZOS4)
u = cv2.addWeighted(u, 1.7, cv2.GaussianBlur(u, (0, 0), 3.0), -0.7, 0)
n = cv2.GaussianBlur(np.random.default_rng(2).normal(0, 1, (4800, 6000)).astype(np.float32), (0, 0), 1.3)
n *= 3.0 / n.std()                                 # light canvas grain hides enlarging
for c in range(3):
    u[..., c] = np.clip(u[..., c].astype(np.float32) + n, 0, 255)
im = Image.fromarray(u[..., ::-1].copy())
im.save(out, quality=93, dpi=(300, 300))
base = out.rsplit(".", 1)[0]
for q in range(90, 50, -4):
    im.save(base + ".upload.jpg", quality=q, dpi=(300, 300))
    if os.path.getsize(base + ".upload.jpg") < 3_700_000:
        break
im.resize((1500, 1200), Image.LANCZOS).save(base + ".preview.jpg", quality=92)
print(out, im.size)
