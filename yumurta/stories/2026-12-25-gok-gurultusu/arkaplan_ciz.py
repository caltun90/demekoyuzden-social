# Gök gürültüsü arka planları (kodla, çizgi stili). Dünya 1280x1920, görüntü 1,5x (1920x2880).
#  arkaplan/firtina-balkon.png: fırtınalı gece; üstte koyu bulutlar, uzakta tepeler ve ışıklı küçük evler, önde balkon zemini ve korkuluk.
#  arkaplan/gece-ova.png      : uzaklık şeması için gece ovası; düz ufuk (y 1380), koyu gökyüzü, uzakta tek tük ağaç.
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

def gok(ust, alt, y1):
    im = np.zeros((int(H * S), int(W * S), 3), np.uint8)
    u = np.clip(yy / y1, 0, 1)
    for c in range(3):
        im[:, :, 2 - c] = np.clip(ust[c] + (alt[c] - ust[c]) * u, 0, 255).astype(np.uint8)
    return im

def bulutlar(im, y, renk, golge, seed):
    rng = np.random.default_rng(seed)
    for k in range(9):
        cx, cy, r = rng.uniform(-60, W + 60), y + rng.uniform(-80, 80), rng.uniform(130, 230)
        cv2.circle(im, pt(cx, cy), int(r * S), KOYU, int(16 * S), cv2.LINE_AA)
    rng = np.random.default_rng(seed)
    for k in range(9):
        cx, cy, r = rng.uniform(-60, W + 60), y + rng.uniform(-80, 80), rng.uniform(130, 230)
        cv2.circle(im, pt(cx, cy), int(r * S), rgb(golge), -1, cv2.LINE_AA)
        cv2.circle(im, pt(cx - r * .12, cy - r * .12), int(r * .86 * S), rgb(renk), -1, cv2.LINE_AA)

# balkon
im = gok((26, 22, 52), (70, 66, 112), 1400)
bulutlar(im, 120, (78, 74, 112), (52, 48, 82), 3)
bulutlar(im, 330, (96, 92, 132), (66, 62, 100), 7)
cv2.fillPoly(im, [P([(0, 1330), (260, 1250), (520, 1310), (820, 1230), (1100, 1300), (1280, 1260), (1280, 1600), (0, 1600)])], rgb((40, 46, 70)), cv2.LINE_AA)
rng = np.random.default_rng(2)
for i in range(14):
    x = rng.uniform(20, 1240); y = 1340 + rng.uniform(0, 140); w = rng.uniform(40, 70); h = rng.uniform(40, 70)
    cv2.rectangle(im, pt(x, y), pt(x + w, y + h), rgb((58, 62, 92)), -1, cv2.LINE_AA)
    cv2.fillPoly(im, [P([(x - 6, y), (x + w / 2, y - h * .5), (x + w + 6, y)])], rgb((90, 50, 60)), cv2.LINE_AA)
    cv2.rectangle(im, pt(x + w * .35, y + h * .3), pt(x + w * .65, y + h * .65), rgb((255, 210, 120)), -1)
cv2.rectangle(im, pt(0, 1600), pt(W, H), rgb((150, 112, 96)), -1, cv2.LINE_AA)        # balkon zemini
for x in range(-200, W + 200, 140):
    cv2.line(im, pt(x, 1600), pt(x - 160, H), rgb((126, 92, 80)), int(5 * S), cv2.LINE_AA)
cv2.line(im, pt(0, 1600), pt(W, 1600), KOYU, int(8 * S), cv2.LINE_AA)
cv2.rectangle(im, pt(0, 1330), pt(W, 1356), rgb((70, 74, 92)), -1, cv2.LINE_AA)       # korkuluk
cv2.rectangle(im, pt(0, 1330), pt(W, 1356), KOYU, int(6 * S), cv2.LINE_AA)
for x in range(30, W, 70):
    cv2.rectangle(im, pt(x, 1356), pt(x + 12, 1600), rgb((70, 74, 92)), -1, cv2.LINE_AA)
    cv2.rectangle(im, pt(x, 1356), pt(x + 12, 1600), KOYU, int(3 * S), cv2.LINE_AA)
im = cv2.GaussianBlur(im, (0, 0), 1.0)
cv2.imwrite('arkaplan/firtina-balkon.png', grain(im))

# ova
im = gok((20, 20, 46), (64, 62, 104), 1380)
bulutlar(im, 140, (70, 68, 104), (48, 46, 78), 11)
cv2.rectangle(im, pt(0, 1380), pt(W, H), rgb((46, 70, 60)), -1, cv2.LINE_AA)
cv2.line(im, pt(0, 1380), pt(W, 1380), KOYU, int(8 * S), cv2.LINE_AA)
for (x, h) in [(420, 90), (470, 60), (760, 80)]:
    cv2.line(im, pt(x, 1380), pt(x, 1380 - h), KOYU, int(8 * S), cv2.LINE_AA)
    cv2.circle(im, pt(x, 1380 - h), int(h * .45 * S), rgb((34, 56, 48)), -1, cv2.LINE_AA)
    cv2.circle(im, pt(x, 1380 - h), int(h * .45 * S), KOYU, int(5 * S), cv2.LINE_AA)
im = cv2.GaussianBlur(im, (0, 0), 1.0)
cv2.imwrite('arkaplan/gece-ova.png', grain(im, 5, 9))
print('ok')
