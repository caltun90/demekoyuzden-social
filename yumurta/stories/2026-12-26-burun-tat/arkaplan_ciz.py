# Burun-tat zeminleri (kodla, çizgi stili).
#  arkaplan/dil-zemin.png: 1280x1920 dünya (1,5x), sıcak şeftali-pembe zemin, yumuşak ışık, ince puantiye (dil ve koku planları).
#  arkaplan/cilek-masa-gri.png yerine: çileğin gri hâli cizgi.py içinde cilek-masa.png'den maskeyle üretilir.
import cv2, numpy as np
S = 1.5
W, H = 1280, 1920
def pt(x, y): return (int(x * S), int(y * S))
def rgb(c): return (c[2], c[1], c[0])
yy, xx = np.mgrid[0:int(H * S), 0:int(W * S)].astype(np.float32) / S
im = np.zeros((int(H * S), int(W * S), 3), np.uint8)
d = np.sqrt(((xx - 640) / 900) ** 2 + ((yy - 900) / 1100) ** 2)
a, b = np.array((252, 226, 212), np.float32), np.array((214, 150, 150), np.float32)
u = np.clip(d, 0, 1) ** 1.2
for c in range(3): im[:, :, 2 - c] = (a[c] + (b[c] - a[c]) * u).astype(np.uint8)
for y in range(60, H, 120):
    for x in range(60 + (60 if (y // 120) % 2 else 0), W, 120):
        cv2.circle(im, pt(x, y), int(9 * S), rgb((246, 200, 190)), -1, cv2.LINE_AA)
im = cv2.GaussianBlur(im, (0, 0), 1.0)
rng = np.random.default_rng(6)
n = rng.normal(0, 4, im.shape[:2]).astype(np.int16)[:, :, None]
im = np.clip(im.astype(np.int16) + n, 0, 255).astype(np.uint8)
cv2.imwrite('arkaplan/dil-zemin.png', im)
print('ok')
