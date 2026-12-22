# Fermuar arka planı (kodla, çizgi stili). Dünya 1280x1920, görüntü 1,5x (1920x2880).
#  arkaplan/mont-kumas.png : yakın planda kapitone mont kumaşı (lacivert-mavi, dikişli dilimler), yumuşak ışık lekesi.
import cv2, numpy as np
S = 1.5
OUT = (30, 22, 44)
W, H = 1280, 1920
def Lz(im, pts, c, t):
    a = (np.array(pts, np.float32) * S).astype(np.int32)
    cv2.polylines(im, [a], False, c[::-1], max(2, int(t * S)), cv2.LINE_AA)
def grain(im, a=6, seed=5):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, a, im.shape[:2]).astype(np.int16)[:, :, None]
    return np.clip(im.astype(np.int16) + n, 0, 255).astype(np.uint8)

im = np.zeros((int(H * S), int(W * S), 3), np.uint8)
yy, xx = np.mgrid[0:int(H * S), 0:int(W * S)].astype(np.float32) / S
# kapitone dilimler: her 240 birimde bir yatay dikiş, dilimin ortası açık (şişkin), kenarları koyu
band = (yy % 240) / 240
sis = np.sin(band * np.pi)
base = np.array((70, 110, 170), np.float32)   # RGB
for c in range(3):
    im[:, :, 2 - c] = np.clip(base[c] * (.62 + .5 * sis) + 30 * np.exp(-((xx - 380) ** 2 + (yy - 700) ** 2) / 4e5), 0, 255).astype(np.uint8)
for y in range(0, H + 240, 240):
    Lz(im, [(0, y), (W, y)], (40, 64, 110), 7)
    for x in range(0, W, 34): Lz(im, [(x, y - 10), (x + 18, y - 10)], (170, 196, 230), 3)   # dikiş
im = cv2.GaussianBlur(im, (0, 0), 2)
im = grain(im)
cv2.imwrite('arkaplan/mont-kumas.png', im)
print('ok')
