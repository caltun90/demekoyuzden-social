# Hayalet titreşim arka planı (kodla, çizgi stili). Dünya 1280x1920, görüntü 1,5x (1920x2880).
#  arkaplan/kot-cep.png : kot pantolonun ön cebi yakın plan (turuncu dikiş, perçin); telefon efektle çizilir.
import cv2, numpy as np
S = 1.5
OUT = (30, 22, 44)
W, H = 1280, 1920
def P(im, pts, c, o=True, t=5):
    a = (np.array(pts, np.float32) * S).astype(np.int32)
    cv2.fillPoly(im, [a], c[::-1], cv2.LINE_AA)
    if o: cv2.polylines(im, [a], True, OUT[::-1], max(2, int(t * S)), cv2.LINE_AA)
def Lz(im, pts, c, t, closed=False):
    a = (np.array(pts, np.float32) * S).astype(np.int32)
    cv2.polylines(im, [a], closed, c[::-1], max(2, int(t * S)), cv2.LINE_AA)
def dikis(im, pts, c=(236, 160, 60), t=5, ad=26):
    pts = np.array(pts, np.float32)
    for a, b in zip(pts[:-1], pts[1:]):
        L = np.linalg.norm(b - a); n = max(1, int(L / ad))
        for i in range(n):
            u0, u1 = i / n, (i + .55) / n
            Lz(im, [a + (b - a) * u0, a + (b - a) * u1], c, t)
im = np.zeros((int(H * S), int(W * S), 3), np.uint8)
yy, xx = np.mgrid[0:int(H * S), 0:int(W * S)].astype(np.float32)
base = np.array((70, 104, 156), np.float32)
tw = (np.sin((xx + yy) * .35) * .5 + .5) * 14 + (np.sin((xx - yy) * .05) * .5 + .5) * 8
d = np.sqrt((xx - W * S * .45) ** 2 + (yy - H * S * .45) ** 2) / (H * S)
for c in range(3): im[:, :, 2 - c] = np.clip(base[c] + tw - 60 * d, 0, 255).astype(np.uint8)
rng = np.random.default_rng(5)
n = rng.normal(0, 7, im.shape[:2]).astype(np.int16)[:, :, None]
im = np.clip(im.astype(np.int16) + n, 0, 255).astype(np.uint8)
# bel kısmı ve kemer köprüsü (üstte)
P(im, [(-10, -10), (W + 10, -10), (W + 10, 330), (-10, 360)], (62, 94, 146), True, 6)
dikis(im, [(0, 320), (W, 292)]); dikis(im, [(0, 40), (W, 40)])
P(im, [(560, -10), (660, -10), (660, 360), (560, 362)], (66, 98, 150), True, 6)
dikis(im, [(578, 0), (578, 340)]); dikis(im, [(642, 0), (642, 340)])
# cep: ağız eğrisi üstte, cep torbası (kesit) koyu
mouth = [(180, 640)] + [(180 + u * 900, 640 + 120 * np.sin(u * np.pi) - 40 * u) for u in np.linspace(0, 1, 30)]
P(im, [(180, 640), (1080, 600), (1100, 1700), (200, 1730)], (66, 98, 150), True, 7)        # ön panel
P(im, mouth + [(1080, 600), (1080, 560), (180, 600)], (40, 62, 104), False)                 # cep ağzı içi (gölge)
Lz(im, mouth, OUT, 8)
dikis(im, [(p[0], p[1] + 26) for p in mouth])
dikis(im, [(210, 690), (230, 1690)]); dikis(im, [(1060, 650), (1070, 1680)]); dikis(im, [(225, 1700), (1080, 1672)])
dikis(im, [(245, 700), (262, 1660)]); dikis(im, [(1030, 660), (1040, 1650)])
# perçinler
for x, y in ((205, 650), (1065, 610)):
    cv2.circle(im, (int(x * S), int(y * S)), int(20 * S), (196, 150, 70)[::-1], -1, cv2.LINE_AA)
    cv2.circle(im, (int(x * S), int(y * S)), int(20 * S), OUT[::-1], int(5 * S), cv2.LINE_AA)
    cv2.circle(im, (int((x - 6) * S), int((y - 6) * S)), int(6 * S), (250, 224, 150)[::-1], -1, cv2.LINE_AA)
cv2.imwrite('arkaplan/kot-cep.png', im)
print('ok')
