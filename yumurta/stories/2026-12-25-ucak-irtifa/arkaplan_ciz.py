# Uçak irtifası arka planı (kodla, çizgi stili). Dünya 1280x1920, görüntü 1,5x (1920x2880).
#  arkaplan/gokyuzu-irtifa.png: alttan üste koyulaşan gökyüzü; altta tepeler ve küçük şehir, alçak bulut kuşağı,
#  üstte ince sirrus bulutları. İrtifa ölçeği efektle çizilir: y 1800 = 0 km, her km 100 px (10 km = y 800).
import cv2, numpy as np
S = 1.5
W, H = 1280, 1920
def grain(im, a=5, seed=5):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, a, im.shape[:2]).astype(np.int16)[:, :, None]
    return np.clip(im.astype(np.int16) + n, 0, 255).astype(np.uint8)
def P(pts): return (np.array(pts, np.float32) * S).astype(np.int32)
def pt(x, y): return tuple(P([(x, y)])[0])
KOYU = (44, 22, 30)  # BGR
def rgb(c): return (c[2], c[1], c[0])

yy, xx = np.mgrid[0:int(H * S), 0:int(W * S)].astype(np.float32) / S
im = np.zeros((int(H * S), int(W * S), 3), np.uint8)
ust, alt = np.array((18, 34, 92), np.float32), np.array((178, 222, 246), np.float32)
u = np.clip(yy / 1800, 0, 1) ** 1.3
for c in range(3):
    im[:, :, 2 - c] = np.clip(ust[c] + (alt[c] - ust[c]) * u, 0, 255).astype(np.uint8)
rng = np.random.default_rng(4)
for _ in range(70):   # üstte soluk yıldızlar
    x, y = rng.uniform(0, W), rng.uniform(0, 380)
    cv2.circle(im, pt(x, y), int(rng.uniform(1.5, 3.5) * S), (235, 225, 215), -1, cv2.LINE_AA)
def bulut(cx, cy, w, h, renk=(250, 250, 252), golge=(214, 226, 240)):
    for k, (dx, dy, r) in enumerate([(-.38, .1, .26), (-.12, -.15, .34), (.18, -.08, .3), (.4, .12, .22), (0, .18, .3)]):
        cv2.circle(im, pt(cx + dx * w, cy + dy * h + 6), int(r * w * S), KOYU, int(10 * S), cv2.LINE_AA)
    for k, (dx, dy, r) in enumerate([(-.38, .1, .26), (-.12, -.15, .34), (.18, -.08, .3), (.4, .12, .22), (0, .18, .3)]):
        cv2.circle(im, pt(cx + dx * w, cy + dy * h + 6), int(r * w * S), rgb(golge), -1, cv2.LINE_AA)
        cv2.circle(im, pt(cx + dx * w, cy + dy * h), int(r * w * S * .94), rgb(renk), -1, cv2.LINE_AA)
for (x, y, w) in [(140, 1470, 300), (520, 1520, 260), (930, 1460, 340), (1220, 1540, 240), (330, 1600, 200), (760, 1620, 220)]:
    bulut(x, y, w, w * .5)
for (x, y, w) in [(240, 760, 380), (980, 640, 420)]:   # sirrus (ince şerit)
    for k in range(4):
        cv2.ellipse(im, pt(x + k * 40, y + k * 14), (int(w * .5 * S), int(10 * S)), -6, 0, 360, rgb((236, 240, 250)), -1, cv2.LINE_AA)
# tepeler ve şehir
cv2.fillPoly(im, [P([(0, 1760), (220, 1700), (480, 1745), (760, 1690), (1040, 1740), (1280, 1700), (1280, 1920), (0, 1920)])], rgb((92, 150, 96)), cv2.LINE_AA)
cv2.polylines(im, [P([(0, 1760), (220, 1700), (480, 1745), (760, 1690), (1040, 1740), (1280, 1700)])], False, KOYU, int(8 * S), cv2.LINE_AA)
for i, (x, w, h) in enumerate([(60, 70, 120), (140, 60, 170), (210, 80, 90), (830, 60, 150), (900, 90, 210), (1000, 60, 110), (1070, 80, 160)]):
    y0 = 1800 - h
    cv2.rectangle(im, pt(x, y0), pt(x + w, 1810), rgb((120, 132, 170) if i % 2 else (150, 160, 196)), -1, cv2.LINE_AA)
    cv2.rectangle(im, pt(x, y0), pt(x + w, 1810), KOYU, int(6 * S), cv2.LINE_AA)
    for yy2 in range(y0 + 20, 1790, 34):
        for xx2 in range(x + 12, x + w - 12, 22):
            cv2.rectangle(im, pt(xx2, yy2), pt(xx2 + 10, yy2 + 14), rgb((255, 236, 170)), -1)
cv2.rectangle(im, pt(0, 1808), pt(W, H), rgb((84, 136, 88)), -1, cv2.LINE_AA)
cv2.line(im, pt(0, 1808), pt(W, 1808), KOYU, int(7 * S), cv2.LINE_AA)
cv2.rectangle(im, pt(380, 1840), pt(900, 1880), rgb((90, 92, 104)), -1, cv2.LINE_AA)   # pist
for x in range(400, 880, 70): cv2.rectangle(im, pt(x, 1856), pt(x + 36, 1864), (250, 250, 250), -1)
im = cv2.GaussianBlur(im, (0, 0), 1.0)
cv2.imwrite('arkaplan/gokyuzu-irtifa.png', grain(im))
print('ok')
