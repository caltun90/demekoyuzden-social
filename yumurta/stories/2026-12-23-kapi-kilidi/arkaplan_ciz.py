# Kapı kilidi arka planları (kodla, çizgi stili). Dünya 1280x1920, görüntü 1,5x (1920x2880).
#  arkaplan/kapi-ahsap.png : yakın planda ahşap kapı (dikey damarlı paneller), sağda pirinç kilit plakası.
#  arkaplan/kilit-zemin.png: kesit sahneleri için yumuşak lacivert-gri zemin, hafif ışık lekesi.
import cv2, numpy as np
S = 1.5
W, H = 1280, 1920
def grain(im, a=6, seed=5):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, a, im.shape[:2]).astype(np.int16)[:, :, None]
    return np.clip(im.astype(np.int16) + n, 0, 255).astype(np.uint8)
def P(pts): return (np.array(pts, np.float32) * S).astype(np.int32)
KOYU = (44, 22, 30)  # BGR

# ahşap kapı
im = np.zeros((int(H * S), int(W * S), 3), np.uint8)
yy, xx = np.mgrid[0:int(H * S), 0:int(W * S)].astype(np.float32) / S
dam = np.sin(xx / 23 + 3 * np.sin(yy / 260) + np.sin(xx / 7) * .3)
base = np.array((150, 92, 52), np.float32)   # RGB
for c in range(3):
    im[:, :, 2 - c] = np.clip(base[c] * (.86 + .07 * dam) + 26 * np.exp(-((xx - 500) ** 2 + (yy - 700) ** 2) / 5e5), 0, 255).astype(np.uint8)
for (x0, y0, x1, y1) in [(90, 120, 610, 860), (90, 1060, 610, 1800)]:   # oyma paneller
    cv2.rectangle(im, tuple(P([(x0, y0)])[0]), tuple(P([(x1, y1)])[0]), (40, 70, 112), int(14 * S), cv2.LINE_AA)
    cv2.rectangle(im, tuple(P([(x0 + 14, y0 + 14)])[0]), tuple(P([(x1 - 14, y1 - 14)])[0]), (88, 140, 196), int(5 * S), cv2.LINE_AA)
cv2.line(im, tuple(P([(1260, 0)])[0]), tuple(P([(1260, H)])[0]), (30, 50, 80), int(18 * S), cv2.LINE_AA)  # kapı kenarı
# pirinç kilit plakası (merkez 960, 1000)
cv2.rectangle(im, tuple(P([(870, 700)])[0]), tuple(P([(1050, 1300)])[0]), (60, 150, 205), -1, cv2.LINE_AA)
cv2.rectangle(im, tuple(P([(870, 700)])[0]), tuple(P([(1050, 1300)])[0]), KOYU, int(8 * S), cv2.LINE_AA)
cv2.rectangle(im, tuple(P([(888, 716)])[0]), tuple(P([(915, 1284)])[0]), (150, 220, 250), -1, cv2.LINE_AA)
for (x, y) in [(960, 740), (960, 1260)]:
    cv2.circle(im, tuple(P([(x, y)])[0]), int(14 * S), (40, 110, 160), -1, cv2.LINE_AA)
    cv2.circle(im, tuple(P([(x, y)])[0]), int(14 * S), KOYU, int(4 * S), cv2.LINE_AA)
# kapı kolu (yuvarlak topuz, merkez 960, 860)
cv2.circle(im, tuple(P([(960, 860)])[0]), int(80 * S), (50, 130, 190), -1, cv2.LINE_AA)
cv2.circle(im, tuple(P([(960, 860)])[0]), int(80 * S), KOYU, int(8 * S), cv2.LINE_AA)
cv2.ellipse(im, tuple(P([(935, 830)])[0]), (int(30 * S), int(18 * S)), -30, 0, 360, (170, 230, 255), -1, cv2.LINE_AA)
im = cv2.GaussianBlur(im, (0, 0), 1.2)
cv2.imwrite('arkaplan/kapi-ahsap.png', grain(im))

# kesit zemini
im = np.zeros((int(H * S), int(W * S), 3), np.uint8)
base = np.array((58, 74, 104), np.float32)
r = np.exp(-((xx - 640) ** 2 + (yy - 900) ** 2) / 9e5)
for c in range(3):
    im[:, :, 2 - c] = np.clip(base[c] * (.8 + .55 * r), 0, 255).astype(np.uint8)
for x in range(0, W, 80):   # hafif çizim kâğıdı ızgarası
    cv2.line(im, tuple(P([(x, 0)])[0]), tuple(P([(x, H)])[0]), (120, 98, 80), 1, cv2.LINE_AA)
for y in range(0, H, 80):
    cv2.line(im, tuple(P([(0, y)])[0]), tuple(P([(W, y)])[0]), (120, 98, 80), 1, cv2.LINE_AA)
im = cv2.GaussianBlur(im, (0, 0), 1.0)
cv2.imwrite('arkaplan/kilit-zemin.png', grain(im, 5, 9))
print('ok')
