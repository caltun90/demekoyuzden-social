# Tuzla kuru havuzu arka planı (kodla, çizgi stili): dünya 1080x1920, görüntü 2x -> arkaplan/kuru-havuz.png
import cv2, numpy as np
S = 2; Wd, Hd = 1080, 1920
im = np.zeros((Hd * S, Wd * S, 3), np.uint8)
OUT = (30, 22, 44)[::-1]
def P(pts, c, o=True, t=5):
    a = (np.array(pts, np.float32) * S).astype(np.int32)
    cv2.fillPoly(im, [a], c[::-1], cv2.LINE_AA)
    if o: cv2.polylines(im, [a], True, OUT, t * S // 2, cv2.LINE_AA)
def R(x0, y0, x1, y1, c, o=True, t=5): P([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c, o, t)
# gökyüzü (yukarıdan aşağı açılan)
for y in range(0, 900):
    k = y / 900; c = (int(120 + 90 * k), int(190 + 40 * k), int(235 + 10 * k))
    cv2.line(im, (0, y * S), (Wd * S, y * S), c[::-1], S)
# bulutlar
for (x, y, r) in [(200, 220, 60), (280, 200, 75), (360, 230, 55), (780, 330, 50), (850, 310, 65), (920, 335, 45)]:
    cv2.circle(im, (x * S, y * S), r * S, (255, 255, 255), -1, cv2.LINE_AA)
# uzakta deniz ve karşı kıyı tepeleri
P([(0, 760), (300, 700), (560, 735), (820, 690), (1080, 730), (1080, 840), (0, 840)], (120, 170, 120))
R(0, 820, 1080, 900, (70, 150, 200), True, 4)
for x in range(30, 1080, 140): cv2.line(im, (x * S, 850 * S), ((x + 50) * S, 850 * S), (255, 255, 255), 3 * S, cv2.LINE_AA)
# kıyı / beton zemin
R(0, 900, 1080, 1060, (196, 190, 178))
for x in range(0, 1081, 120): cv2.line(im, (x * S, 900 * S), (x * S, 1060 * S), (170, 164, 152), 2 * S)
R(0, 1060, 1080, 1510, (196, 190, 178), False)
# havuz (zeminin içine kazılmış): eğimli beton duvarlar, düz taban
P([(40, 1060), (1040, 1060), (980, 1450), (100, 1450)], (150, 146, 140))
P([(40, 1060), (100, 1450), (140, 1450), (90, 1060)], (128, 124, 120), True, 3)
P([(1040, 1060), (980, 1450), (940, 1450), (990, 1060)], (128, 124, 120), True, 3)
R(100, 1450, 980, 1510, (176, 170, 160))
for y in range(1130, 1450, 90): cv2.line(im, (int((40 + (y - 1060) * .154) * S), y * S), (int((1040 - (y - 1060) * .154) * S), y * S), (138, 134, 128), 2 * S)
# havuzun alt toprağı
R(0, 1510, 1080, 1920, (150, 112, 78), False)
for (x, y) in [(120, 1820), (400, 1850), (690, 1810), (950, 1870), (260, 1890)]:
    cv2.ellipse(im, (x * S, y * S), (26 * S, 14 * S), 0, 0, 360, (120, 90, 64)[::-1], -1, cv2.LINE_AA)
# havuz kapağı (denize açılan batardo) solda
R(0, 980, 60, 1450, (110, 120, 132)); R(0, 980, 60, 1010, (240, 190, 60))
# kule vinç (sağ)
cv2.line(im, (940 * S, 1060 * S), (940 * S, 360 * S), (240, 190, 60)[::-1], 22 * S)
for y in range(400, 1060, 60):
    cv2.line(im, (928 * S, y * S), (952 * S, (y + 60) * S), OUT, 2 * S, cv2.LINE_AA)
cv2.line(im, (380 * S, 380 * S), (1060 * S, 380 * S), (240, 190, 60)[::-1], 18 * S)
cv2.rectangle(im, (380 * S, 371 * S), (1060 * S, 389 * S), OUT, 2 * S, cv2.LINE_AA)
R(900, 300, 980, 372, (240, 190, 60))
cv2.line(im, (520 * S, 389 * S), (520 * S, 700 * S), OUT, 3 * S, cv2.LINE_AA)
R(500, 700, 540, 730, (60, 60, 70))
# kağıt dokusu
rng = np.random.default_rng(3); im = np.clip(im.astype(np.int16) + rng.normal(0, 2.5, im.shape[:2])[..., None].astype(np.int16), 0, 255).astype(np.uint8)
cv2.imwrite('/home/user/demekoyuzden-social/arkaplan/kuru-havuz.png', im)
cv2.imwrite('/tmp/claude-0/s/kuru-havuz.jpg', cv2.resize(im, (540, 960)))
