# Ayna ve göz arka planları (kodla, çizgi stili). Dünya 1280x1920, görüntü 1,5x (1920x2880).
#  arkaplan/ayna-yuz.png  : banyo aynasının yakın planı; ahşap çerçeve, yeşil çini, aynada yüzün yansıması (ten, kaşlar, burun ucu).
#                           Gözler cizgi.py'de çizilir: sol göz (430, 930), sağ göz (850, 930).
#  arkaplan/film-zemin.png: kesinti, film şeridi ve telefon sahneleri için koyu camgöbeği, ince ızgaralı zemin.
import cv2, numpy as np
S = 1.5
W, H = 1280, 1920
def grain(im, a=6, seed=4):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, a, im.shape[:2]).astype(np.int16)[:, :, None]
    return np.clip(im.astype(np.int16) + n, 0, 255).astype(np.uint8)
def P(pts): return (np.array(pts, np.float32) * S).astype(np.int32)
KOYU = (44, 22, 30)
yy, xx = np.mgrid[0:int(H * S), 0:int(W * S)].astype(np.float32) / S

# ayna yakın plan
im = np.zeros((int(H * S), int(W * S), 3), np.uint8)
im[:] = (170, 196, 150)                                  # yeşil çini (BGR)
for x in range(0, W + 1, 160): cv2.line(im, tuple(P([(x, 0)])[0]), tuple(P([(x, H)])[0]), (226, 236, 222), int(6 * S))
for y in range(0, H + 1, 160): cv2.line(im, tuple(P([(0, y)])[0]), tuple(P([(W, y)])[0]), (226, 236, 222), int(6 * S))
cv2.rectangle(im, tuple(P([(40, 180)])[0]), tuple(P([(1240, 1700)])[0]), (40, 82, 130), -1, cv2.LINE_AA)    # ahşap çerçeve
cv2.rectangle(im, tuple(P([(40, 180)])[0]), tuple(P([(1240, 1700)])[0]), KOYU, int(10 * S), cv2.LINE_AA)
mx0, my0, mx1, my1 = 110, 250, 1170, 1630
ayna = np.zeros_like(im)
r = np.exp(-((xx - 640) ** 2 / 7e5 + (yy - 980) ** 2 / 9e5))
ten = np.array((150, 186, 236), np.float32); arka = np.array((196, 214, 206), np.float32)  # BGR
yuz = (((xx - 640) / 640) ** 2 + ((yy - 1080) / 900) ** 2) < 1
for c in range(3):
    ayna[:, :, c] = np.where(yuz, ten[c] * (.86 + .16 * r), arka[c]).astype(np.uint8)
for (x, y) in [(430, 1240), (850, 1240)]:   # allık
    m = np.exp(-((xx - x) ** 2 / 1.6e4 + (yy - y) ** 2 / 6e3))[..., None]
    ayna[:] = np.clip(ayna * (1 - .3 * m) + np.array((150, 140, 240)) * .3 * m, 0, 255).astype(np.uint8)
sac = yuz & (yy < 560 + 60 * np.sin(xx / 45) + 40 * np.cos(xx / 23))   # dağınık saç (Emre gibi koyu kahve)
for c, v in enumerate((40, 52, 74)): ayna[:, :, c] = np.where(sac, v, ayna[:, :, c])
cv2.polylines(ayna, [P([(560, 1430), (640, 1450), (720, 1430)])], False, (70, 80, 150), int(12 * S), cv2.LINE_AA)  # ağız
for (x0, x1, s) in [(270, 590, 1), (690, 1010, -1)]:   # kaşlar
    pts = [(x0 + (x1 - x0) * u, 720 - 50 * np.sin(np.pi * u) + (20 * u if s > 0 else 20 * (1 - u))) for u in np.linspace(0, 1, 20)]
    cv2.polylines(ayna, [P(pts)], False, (40, 50, 70), int(34 * S), cv2.LINE_AA)
cv2.polylines(ayna, [P([(640, 1000), (610, 1200), (660, 1230)])], False, (100, 130, 190), int(12 * S), cv2.LINE_AA)  # burun
cv2.ellipse(ayna, tuple(P([(640, 1080)])[0]), (int(640 * S), int(900 * S)), 0, 0, 360, KOYU, int(10 * S), cv2.LINE_AA)
for k in range(3):   # ayna parıltısı
    x = 200 + k * 70
    cv2.line(ayna, tuple(P([(x, 300)])[0]), tuple(P([(x - 160, 640)])[0]), (250, 252, 250), int((22 - 6 * k) * S), cv2.LINE_AA)
m = np.zeros(im.shape[:2], np.uint8); cv2.rectangle(m, tuple(P([(mx0, my0)])[0]), tuple(P([(mx1, my1)])[0]), 255, -1)
im[m > 0] = cv2.addWeighted(ayna, .92, np.full_like(ayna, 255), .08, 0)[m > 0]
cv2.rectangle(im, tuple(P([(mx0, my0)])[0]), tuple(P([(mx1, my1)])[0]), KOYU, int(8 * S), cv2.LINE_AA)
im = cv2.GaussianBlur(im, (0, 0), 1.2)
cv2.imwrite('arkaplan/ayna-yuz.png', grain(im))

# film zemini
im = np.zeros((int(H * S), int(W * S), 3), np.uint8)
base = np.array((40, 92, 100), np.float32)   # RGB
r = np.exp(-((xx - 640) ** 2 + (yy - 900) ** 2) / 9e5)
for c in range(3):
    im[:, :, 2 - c] = np.clip(base[c] * (.8 + .6 * r), 0, 255).astype(np.uint8)
for x in range(0, W, 80): cv2.line(im, tuple(P([(x, 0)])[0]), tuple(P([(x, H)])[0]), (110, 120, 70), 1, cv2.LINE_AA)
for y in range(0, H, 80): cv2.line(im, tuple(P([(0, y)])[0]), tuple(P([(W, y)])[0]), (110, 120, 70), 1, cv2.LINE_AA)
im = cv2.GaussianBlur(im, (0, 0), 1.0)
cv2.imwrite('arkaplan/film-zemin.png', grain(im, 5, 11))
print('ok')
