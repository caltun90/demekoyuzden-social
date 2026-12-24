# Ayak-altı arka planları (kodla, çizgi stili). Dünya 1280x1920, görüntü 1,5x (1920x2880).
#  arkaplan/oda-seftali.png : şeftali rengi duvar, ahşap zemin, halı, sağda ayaklı lamba (Emre planları).
#  arkaplan/defter-zemin.png: krem kareli defter kâğıdı (el, ayak ve 6 çizim planları).
import cv2, numpy as np
S = 1.5
W, H = 1280, 1920
def grain(im, a=6, seed=5):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, a, im.shape[:2]).astype(np.int16)[:, :, None]
    return np.clip(im.astype(np.int16) + n, 0, 255).astype(np.uint8)
def pt(x, y): return (int(x * S), int(y * S))
KOYU = (44, 22, 30)
def rgb(c): return (c[2], c[1], c[0])
yy, xx = np.mgrid[0:int(H * S), 0:int(W * S)].astype(np.float32) / S

# oda
im = np.zeros((int(H * S), int(W * S), 3), np.uint8)
base = np.array((246, 200, 170), np.float32)
r = np.exp(-((xx - 1050) ** 2 + (yy - 700) ** 2) / 1.2e6)
for c in range(3):
    im[:, :, 2 - c] = np.clip(base[c] * (.82 + .22 * r), 0, 255).astype(np.uint8)
for x in range(40, W, 120):   # ince duvar çizgileri
    cv2.line(im, pt(x, 0), pt(x, 1450), rgb((236, 186, 156)), int(5 * S), cv2.LINE_AA)
cv2.rectangle(im, pt(0, 1450), pt(W, H), rgb((178, 122, 78)), -1)
for y in range(1450, H, 70):
    cv2.line(im, pt(0, y), pt(W, y), rgb((150, 100, 62)), int(4 * S), cv2.LINE_AA)
cv2.line(im, pt(0, 1450), pt(W, 1450), KOYU, int(8 * S), cv2.LINE_AA)
cv2.ellipse(im, pt(620, 1790), (int(560 * S), int(110 * S)), 0, 0, 360, rgb((90, 150, 160)), -1, cv2.LINE_AA)
cv2.ellipse(im, pt(620, 1790), (int(560 * S), int(110 * S)), 0, 0, 360, KOYU, int(7 * S), cv2.LINE_AA)
cv2.ellipse(im, pt(620, 1790), (int(470 * S), int(80 * S)), 0, 0, 360, rgb((240, 210, 120)), int(8 * S), cv2.LINE_AA)
# lamba
cv2.line(im, pt(1110, 700), pt(1110, 1500), KOYU, int(14 * S), cv2.LINE_AA)
cv2.ellipse(im, pt(1110, 1505), (int(90 * S), int(22 * S)), 0, 0, 360, rgb((80, 80, 90)), -1, cv2.LINE_AA)
pts = np.array([pt(1000, 720), pt(1220, 720), pt(1170, 540), pt(1050, 540)], np.int32)
cv2.fillPoly(im, [pts], rgb((255, 226, 140)), cv2.LINE_AA); cv2.polylines(im, [pts], True, KOYU, int(8 * S), cv2.LINE_AA)
# çerçeveli soyut tablo
cv2.rectangle(im, pt(150, 420), pt(560, 760), rgb((250, 246, 236)), -1, cv2.LINE_AA)
cv2.rectangle(im, pt(150, 420), pt(560, 760), KOYU, int(10 * S), cv2.LINE_AA)
cv2.circle(im, pt(300, 590), int(80 * S), rgb((90, 150, 160)), -1, cv2.LINE_AA)
cv2.rectangle(im, pt(360, 520), pt(500, 700), rgb((240, 150, 110)), -1, cv2.LINE_AA)
im = cv2.GaussianBlur(im, (0, 0), 1.1)
cv2.imwrite('arkaplan/oda-seftali.png', grain(im))

# defter zemini
im = np.zeros((int(H * S), int(W * S), 3), np.uint8)
base = np.array((250, 242, 222), np.float32)
r = np.exp(-((xx - 640) ** 2 + (yy - 900) ** 2) / 1.6e6)
for c in range(3):
    im[:, :, 2 - c] = np.clip(base[c] * (.9 + .1 * r), 0, 255).astype(np.uint8)
for x in range(0, W, 64):
    cv2.line(im, pt(x, 0), pt(x, H), rgb((196, 214, 232)), int(2 * S), cv2.LINE_AA)
for y in range(0, H, 64):
    cv2.line(im, pt(0, y), pt(W, y), rgb((196, 214, 232)), int(2 * S), cv2.LINE_AA)
cv2.line(im, pt(110, 0), pt(110, H), rgb((240, 140, 140)), int(4 * S), cv2.LINE_AA)
im = cv2.GaussianBlur(im, (0, 0), .9)
cv2.imwrite('arkaplan/defter-zemin.png', grain(im, 4, 9))
print('ok')
