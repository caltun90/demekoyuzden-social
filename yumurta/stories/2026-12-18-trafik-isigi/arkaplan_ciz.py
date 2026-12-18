# Trafik ışığı arka planları (kodla, çizgi stili). Dünya yüksekliği 1920, görüntü 2x.
#  arkaplan/kavsak-kesit.png : yandan kavşak; üstte gök, binalar, trafik ışığı direği, dolap; altta asfalt kesiti ve tel halka yuvaları
#  arkaplan/asfalt-ust.png   : üstten şerit, dur çizgisi, asfalta kesilmiş halka çizgileri
import cv2, numpy as np
S = 2
OUT = (30, 22, 44)
def yeni(W, H): return np.zeros((H * S, W * S, 3), np.uint8)
def P(im, pts, c, o=True, t=5):
    a = (np.array(pts, np.float32) * S).astype(np.int32)
    cv2.fillPoly(im, [a], c[::-1], cv2.LINE_AA)
    if o: cv2.polylines(im, [a], True, OUT[::-1], t * S // 2, cv2.LINE_AA)
def R(im, x0, y0, x1, y1, c, o=True, t=5): P(im, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c, o, t)
def C(im, x, y, r, c, o=True, t=4):
    cv2.circle(im, (int(x * S), int(y * S)), int(r * S), c[::-1], -1, cv2.LINE_AA)
    if o: cv2.circle(im, (int(x * S), int(y * S)), int(r * S), OUT[::-1], t * S // 2, cv2.LINE_AA)
def doku(im, seed):
    rng = np.random.default_rng(seed)
    return np.clip(im.astype(np.int16) + rng.normal(0, 2.5, im.shape[:2])[..., None].astype(np.int16), 0, 255).astype(np.uint8)

# ---------------- yandan kesit 1440x1920
W, H = 1440, 1920
im = yeni(W, H)
YOL = 1100
for y in range(0, 1000):
    k = y / 1000; c = (int(130 + 90 * k), int(196 + 40 * k), int(238 + 10 * k))
    cv2.line(im, (0, y * S), (W * S, y * S), c[::-1], S)
for (x, y, r) in [(180, 220, 55), (250, 200, 70), (330, 228, 50), (900, 300, 48), (970, 282, 62), (1040, 306, 44)]:
    C(im, x, y, r, (255, 255, 255), False)
# binalar (uzakta)
for (x0, x1, top, col) in [(-10, 230, 610, (236, 196, 150)), (230, 430, 700, (190, 214, 222)), (430, 700, 560, (240, 170, 140)),
                            (700, 900, 680, (210, 200, 230)), (900, 1150, 600, (236, 214, 160)), (1150, 1450, 650, (196, 222, 196))]:
    R(im, x0, top, x1, 1010, col, True, 4)
    for wy in range(top + 40, 960, 90):
        for wx in range(x0 + 30, x1 - 40, 70):
            R(im, wx, wy, wx + 36, wy + 46, (250, 240, 200), True, 3)
# kaldırım
R(im, -10, 1010, W + 10, 1060, (206, 200, 190))
R(im, -10, 1060, W + 10, YOL, (170, 166, 160))
for x in range(0, W, 120): cv2.line(im, (x * S, 1010 * S), (x * S, 1060 * S), (150, 146, 140)[::-1], 2 * S)
# yol yüzeyi ve kesit katmanları
R(im, -10, YOL, W + 10, 1240, (70, 72, 80))                 # asfalt
rng = np.random.default_rng(5)
for _ in range(420):
    x, y = rng.uniform(0, W), rng.uniform(YOL + 10, 1235)
    cv2.circle(im, (int(x * S), int(y * S)), int(rng.uniform(2, 5) * S), (100, 102, 110)[::-1], -1, cv2.LINE_AA)
R(im, -10, 1240, W + 10, 1460, (196, 176, 140))             # çakıl temel
for _ in range(300):
    x, y = rng.uniform(0, W), rng.uniform(1250, 1455)
    cv2.ellipse(im, (int(x * S), int(y * S)), (int(rng.uniform(6, 14) * S), int(rng.uniform(4, 9) * S)), rng.uniform(0, 180), 0, 360, (160, 140, 110)[::-1], -1, cv2.LINE_AA)
R(im, -10, 1460, W + 10, H + 10, (150, 112, 78))            # toprak
for (x, y) in [(120, 1800), (420, 1850), (760, 1780), (1050, 1870), (1300, 1820)]:
    cv2.ellipse(im, (x * S, y * S), (28 * S, 14 * S), 0, 0, 360, (120, 90, 64)[::-1], -1, cv2.LINE_AA)
# halka yuvaları: iki dar kesik, içinde tel turları (siyah dolgu üstte)
for x in (420, 900):
    R(im, x - 14, YOL - 2, x + 14, YOL + 92, (40, 40, 46), True, 3)
    R(im, x - 14, YOL - 2, x + 14, YOL + 22, (20, 20, 24), False)
    for k in range(3): C(im, x, YOL + 38 + k * 18, 8, (230, 140, 60), True, 2)
# dolaba giden kablo (kesik çizgi) ve dolap
for x in range(920, 1290, 30): cv2.line(im, (x * S, 1200 * S), ((x + 16) * S, 1200 * S), (230, 140, 60)[::-1], 5 * S, cv2.LINE_AA)
for y in range(1060, 1200, 30): cv2.line(im, (1290 * S, y * S), (1290 * S, (y + 16) * S), (230, 140, 60)[::-1], 5 * S, cv2.LINE_AA)
R(im, 1230, 880, 1380, 1060, (150, 160, 170)); R(im, 1245, 900, 1365, 1040, (170, 180, 190), True, 3)
C(im, 1350, 970, 6, (60, 60, 70), False)
# trafik ışığı direği (lambalar efektte yanar): kafa 420-710, lambalar y 480/565/650
R(im, 1100, 660, 1122, 1060, (90, 96, 104))
R(im, 1060, 420, 1162, 710, (40, 44, 52))
for k, yy in enumerate((480, 565, 650)):
    C(im, 1111, yy, 34, (70, 60, 60), True, 3)
    P(im, [(1068, yy - 40), (1154, yy - 40), (1144, yy - 52), (1078, yy - 52)], (40, 44, 52), False)
R(im, 1080, 1050, 1142, 1064, (90, 96, 104))
cv2.imwrite('/home/user/demekoyuzden-social/arkaplan/kavsak-kesit.png', doku(im, 3))
cv2.imwrite('/tmp/claude-0/s/kavsak-kesit.jpg', cv2.resize(doku(im, 3), (720, 960)))

# ---------------- üstten asfalt 1080x1920
W, H = 1080, 1920
im = yeni(W, H)
im[:] = (74, 76, 82)[::-1]
rng = np.random.default_rng(9)
for _ in range(2500):
    x, y = rng.uniform(0, W), rng.uniform(0, H)
    cv2.circle(im, (int(x * S), int(y * S)), int(rng.uniform(2, 5) * S), tuple(int(v) for v in rng.choice([(96, 98, 106), (60, 62, 68), (110, 110, 116)])), -1, cv2.LINE_AA)
R(im, -10, 0, 70, H, (186, 182, 174)); R(im, 1010, 0, 1090, H, (186, 182, 174))   # kaldırım kenarları
for y in range(0, H, 260): R(im, 70, y, 90, y + 150, (250, 250, 250), False)          # şerit çizgisi
R(im, 90, 420, 1010, 470, (250, 250, 250), False)                                  # dur çizgisi
# halka kesiği: köşeleri pahlı dikdörtgen, içinde siyah dolgu
pts = [(300, 640), (780, 640), (840, 700), (840, 1380), (780, 1440), (300, 1440), (240, 1380), (240, 700)]
a = (np.array(pts, np.float32) * S).astype(np.int32)
cv2.polylines(im, [a], True, (24, 24, 28), 16 * S, cv2.LINE_AA)
cv2.polylines(im, [a], True, (44, 44, 50), 6 * S, cv2.LINE_AA)
cv2.line(im, (840 * S, 1040 * S), (1010 * S, 1040 * S), (24, 24, 28), 16 * S, cv2.LINE_AA)
cv2.line(im, (840 * S, 1040 * S), (1010 * S, 1040 * S), (44, 44, 50), 6 * S, cv2.LINE_AA)
cv2.imwrite('/home/user/demekoyuzden-social/arkaplan/asfalt-ust.png', doku(im, 4))
cv2.imwrite('/tmp/claude-0/s/asfalt-ust.jpg', cv2.resize(doku(im, 4), (540, 960)))
