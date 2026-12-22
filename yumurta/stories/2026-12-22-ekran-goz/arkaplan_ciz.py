# Ekran ve göz arka planları (kodla, çizgi stili). Dünya 1280x1920, görüntü 1,5x (1920x2880).
#  arkaplan/goz-ten.png    : yüzün yakın planı için sıcak ten zemini (yanak allığı, hafif doku); göz cizgi.py'de çizilir.
#  arkaplan/goz-kesit-zemin.png : gözün yandan kesiti için koyu lacivert, ince ızgaralı zemin.
import cv2, numpy as np
S = 1.5
W, H = 1280, 1920
def grain(im, a=6, seed=4):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, a, im.shape[:2]).astype(np.int16)[:, :, None]
    return np.clip(im.astype(np.int16) + n, 0, 255).astype(np.uint8)
yy, xx = np.mgrid[0:int(H * S), 0:int(W * S)].astype(np.float32) / S
# ten
im = np.zeros((int(H * S), int(W * S), 3), np.uint8)
base = np.array((246, 204, 172), np.float32); koyu = np.array((214, 160, 128), np.float32)
d = np.clip(np.sqrt((xx - 640) ** 2 + (yy - 1000) ** 2) / 1200, 0, 1)[..., None]
rgb = base * (1 - d) + koyu * d
allik = np.exp(-((xx - 1000) ** 2 / 9e4 + (yy - 1520) ** 2 / 4e4))[..., None] + np.exp(-((xx - 260) ** 2 / 9e4 + (yy - 1520) ** 2 / 4e4))[..., None]
rgb = rgb * (1 - .25 * allik) + np.array((240, 130, 130)) * .25 * allik
im[:] = np.clip(rgb[..., ::-1], 0, 255).astype(np.uint8)
# kaş
pts = np.array([(250, 560), (420, 470), (640, 440), (860, 470), (1030, 560)], np.float32) * S
cv2.polylines(im, [pts.astype(np.int32)], False, (60, 44, 40)[::-1], int(70 * S), cv2.LINE_AA)
im = grain(cv2.GaussianBlur(im, (0, 0), 1.5))
cv2.imwrite('arkaplan/goz-ten.png', im)
# kesit zemini
im = np.zeros((int(H * S), int(W * S), 3), np.uint8)
d = np.clip(np.sqrt((xx - 640) ** 2 + (yy - 960) ** 2) / 1300, 0, 1)[..., None]
rgb = np.array((52, 64, 110), np.float32) * (1 - d) + np.array((26, 30, 58), np.float32) * d
im[:] = rgb[..., ::-1].astype(np.uint8)
for x in range(0, W, 80): cv2.line(im, (int(x * S), 0), (int(x * S), int(H * S)), (70, 82, 128)[::-1], 2)
for y in range(0, H, 80): cv2.line(im, (0, int(y * S)), (int(W * S), int(y * S)), (70, 82, 128)[::-1], 2)
im = grain(im)
cv2.imwrite('arkaplan/goz-kesit-zemin.png', im)
print('ok')
