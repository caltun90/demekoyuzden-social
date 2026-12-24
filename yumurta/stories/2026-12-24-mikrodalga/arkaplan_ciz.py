# Mikrodalga arka planları (kodla, çizgi stili). Dünya 1280x1920, görüntü 1,5x (1920x2880).
#  arkaplan/mutfak-mikrodalga.png: açık mavi fayanslı mutfak duvarı, ahşap tezgâh, sağda mikrodalga fırın (camı koyu, içi efektle çizilir).
#  arkaplan/mikrodalga-zemin.png : kesit ve molekül sahneleri için koyu turkuaz zemin, ortada sıcak ışık lekesi.
import cv2, numpy as np
S = 1.5
W, H = 1280, 1920
def grain(im, a=6, seed=5):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, a, im.shape[:2]).astype(np.int16)[:, :, None]
    return np.clip(im.astype(np.int16) + n, 0, 255).astype(np.uint8)
def P(pts): return (np.array(pts, np.float32) * S).astype(np.int32)
def pt(x, y): return tuple(P([(x, y)])[0])
KOYU = (44, 22, 30)  # BGR
def rgb(c): return (c[2], c[1], c[0])

yy, xx = np.mgrid[0:int(H * S), 0:int(W * S)].astype(np.float32) / S

# mutfak
im = np.zeros((int(H * S), int(W * S), 3), np.uint8)
base = np.array((196, 222, 232), np.float32)   # RGB açık mavi fayans
r = np.exp(-((xx - 300) ** 2 + (yy - 400) ** 2) / 1.4e6)
for c in range(3):
    im[:, :, 2 - c] = np.clip(base[c] * (.84 + .2 * r), 0, 255).astype(np.uint8)
for x in range(0, W + 1, 160):
    cv2.line(im, pt(x, 0), pt(x, 1480), (190, 182, 160), int(4 * S), cv2.LINE_AA)
for y in range(0, 1481, 160):
    cv2.line(im, pt(0, y), pt(W, y), (190, 182, 160), int(4 * S), cv2.LINE_AA)
# pencere ışığı (sol üst)
cv2.rectangle(im, pt(60, 120), pt(360, 560), rgb((255, 246, 214)), -1, cv2.LINE_AA)
cv2.rectangle(im, pt(60, 120), pt(360, 560), KOYU, int(9 * S), cv2.LINE_AA)
cv2.line(im, pt(210, 120), pt(210, 560), KOYU, int(7 * S), cv2.LINE_AA)
cv2.line(im, pt(60, 340), pt(360, 340), KOYU, int(7 * S), cv2.LINE_AA)
# tezgâh
cv2.rectangle(im, pt(0, 1480), pt(W, 1560), rgb((176, 120, 74)), -1, cv2.LINE_AA)
cv2.line(im, pt(0, 1480), pt(W, 1480), KOYU, int(8 * S), cv2.LINE_AA)
cv2.rectangle(im, pt(0, 1560), pt(W, H), rgb((120, 140, 170)), -1, cv2.LINE_AA)   # dolap kapakları
cv2.line(im, pt(0, 1560), pt(W, 1560), KOYU, int(8 * S), cv2.LINE_AA)
for x in (0, 420, 840):
    cv2.rectangle(im, pt(x + 24, 1590), pt(x + 396, 1900), rgb((140, 160, 190)), -1, cv2.LINE_AA)
    cv2.rectangle(im, pt(x + 24, 1590), pt(x + 396, 1900), KOYU, int(6 * S), cv2.LINE_AA)
    cv2.line(im, pt(x + 170, 1630), pt(x + 250, 1630), KOYU, int(10 * S), cv2.LINE_AA)
# mikrodalga gövdesi (x 470-1250, y 880-1470), camı x 510-990, y 930-1420, paneli x 1010-1220
cv2.rectangle(im, pt(470, 880), pt(1250, 1470), rgb((236, 236, 240)), -1, cv2.LINE_AA)
cv2.rectangle(im, pt(470, 880), pt(1250, 1470), KOYU, int(9 * S), cv2.LINE_AA)
cv2.rectangle(im, pt(484, 1440), pt(1236, 1462), rgb((200, 202, 212)), -1, cv2.LINE_AA)
cv2.rectangle(im, pt(510, 930), pt(990, 1420), rgb((48, 52, 64)), -1, cv2.LINE_AA)
cv2.rectangle(im, pt(510, 930), pt(990, 1420), KOYU, int(8 * S), cv2.LINE_AA)
cv2.rectangle(im, pt(1010, 930), pt(1220, 1420), rgb((210, 212, 222)), -1, cv2.LINE_AA)
cv2.rectangle(im, pt(1010, 930), pt(1220, 1420), KOYU, int(6 * S), cv2.LINE_AA)
cv2.rectangle(im, pt(1040, 960), pt(1190, 1040), rgb((40, 60, 50)), -1, cv2.LINE_AA)   # ekran (yazı efektle)
cv2.rectangle(im, pt(1040, 960), pt(1190, 1040), KOYU, int(5 * S), cv2.LINE_AA)
for i in range(3):
    for j in range(3):
        c = (1060 + j * 50, 1100 + i * 60)
        cv2.circle(im, pt(*c), int(17 * S), rgb((236, 238, 244)), -1, cv2.LINE_AA)
        cv2.circle(im, pt(*c), int(17 * S), KOYU, int(4 * S), cv2.LINE_AA)
cv2.circle(im, pt(1115, 1340), int(42 * S), rgb((180, 184, 196)), -1, cv2.LINE_AA)
cv2.circle(im, pt(1115, 1340), int(42 * S), KOYU, int(6 * S), cv2.LINE_AA)
im = cv2.GaussianBlur(im, (0, 0), 1.1)
cv2.imwrite('arkaplan/mutfak-mikrodalga.png', grain(im))

# kesit zemini (koyu turkuaz)
im = np.zeros((int(H * S), int(W * S), 3), np.uint8)
base = np.array((34, 84, 92), np.float32)
r = np.exp(-((xx - 640) ** 2 + (yy - 820) ** 2) / 8e5)
for c in range(3):
    im[:, :, 2 - c] = np.clip(base[c] * (.8 + .6 * r) + 18 * r, 0, 255).astype(np.uint8)
for x in range(0, W, 64):
    for y in range(0, H, 64):
        cv2.circle(im, pt(x + 32, y + 32), int(3 * S), (96, 112, 70), -1, cv2.LINE_AA)
im = cv2.GaussianBlur(im, (0, 0), 1.0)
cv2.imwrite('arkaplan/mikrodalga-zemin.png', grain(im, 5, 9))
print('ok')
