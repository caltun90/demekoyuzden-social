# Termos zemini (kodla, çizgi stili). Dünya 1280x1920, görüntü 1,5x (1920x2880).
#  arkaplan/termos-zemin.png: soğuk mavi-gri duvar (yumuşak ışık havuzu, ince çini bant), altta ahşap masa (y 1740'tan aşağı).
import cv2, numpy as np
S = 1.5
W, H = 1280, 1920
def P(pts): return (np.array(pts, np.float32) * S).astype(np.int32)
def pt(x, y): return tuple(P([(x, y)])[0])
KOYU = (44, 22, 30)  # BGR
def rgb(c): return (c[2], c[1], c[0])
yy, xx = np.mgrid[0:int(H * S), 0:int(W * S)].astype(np.float32) / S
im = np.zeros((int(H * S), int(W * S), 3), np.uint8)
d = np.sqrt(((xx - 640) / 900) ** 2 + ((yy - 1000) / 1100) ** 2)
a, b = np.array((206, 222, 230), np.float32), np.array((120, 146, 170), np.float32)
u = np.clip(d, 0, 1) ** 1.2
for c in range(3): im[:, :, 2 - c] = (a[c] + (b[c] - a[c]) * u).astype(np.uint8)
# çini bant
for x in range(-40, W + 40, 80):
    cv2.rectangle(im, pt(x, 420), pt(x + 76, 496), rgb((170, 196, 214)), -1, cv2.LINE_AA)
    cv2.circle(im, pt(x + 38, 458), int(18 * S), rgb((236, 200, 120)), -1, cv2.LINE_AA)
cv2.line(im, pt(0, 416), pt(W, 416), KOYU, int(5 * S), cv2.LINE_AA)
cv2.line(im, pt(0, 500), pt(W, 500), KOYU, int(5 * S), cv2.LINE_AA)
# masa
cv2.rectangle(im, pt(0, 1740), pt(W, H), rgb((176, 116, 72)), -1, cv2.LINE_AA)
for y in range(1780, H, 46):
    cv2.line(im, pt(0, y), pt(W, y + 8), rgb((150, 96, 58)), int(4 * S), cv2.LINE_AA)
cv2.rectangle(im, pt(0, 1730), pt(W, 1760), rgb((198, 138, 88)), -1, cv2.LINE_AA)
cv2.line(im, pt(0, 1730), pt(W, 1730), KOYU, int(7 * S), cv2.LINE_AA)
cv2.line(im, pt(0, 1760), pt(W, 1760), KOYU, int(5 * S), cv2.LINE_AA)
im = cv2.GaussianBlur(im, (0, 0), 1.0)
rng = np.random.default_rng(5)
n = rng.normal(0, 4, im.shape[:2]).astype(np.int16)[:, :, None]
im = np.clip(im.astype(np.int16) + n, 0, 255).astype(np.uint8)
cv2.imwrite('arkaplan/termos-zemin.png', im)
print('ok')
