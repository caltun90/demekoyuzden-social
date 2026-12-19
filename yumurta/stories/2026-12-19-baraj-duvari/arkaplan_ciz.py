# Baraj arka planı (kodla, çizgi stili). Dünya 1280x1920, görüntü 1,5x (1920x2880).
#  arkaplan/baraj-kesit.png : yandan baraj kesiti; solda göl (derinlikle koyulaşan su), ortada üçgen beton gövde,
#  sağda mansap nehri, altta kaya temel, üstte kanyon duvarları ve gök.
import cv2, numpy as np
S = 1.5
OUT = (30, 22, 44)
W, H = 1280, 1920
def P(im, pts, c, o=True, t=5):
    a = (np.array(pts, np.float32) * S).astype(np.int32)
    cv2.fillPoly(im, [a], c[::-1], cv2.LINE_AA)
    if o: cv2.polylines(im, [a], True, OUT[::-1], max(2, int(t * S)), cv2.LINE_AA)
def C(im, x, y, r, c):
    cv2.circle(im, (int(x * S), int(y * S)), int(r * S), c[::-1], -1, cv2.LINE_AA)
im = np.zeros((int(H * S), int(W * S), 3), np.uint8)
for y in range(int(H * S)):
    k = min(1, y / (700 * S)); c = (int(120 + 100 * k), int(190 + 45 * k), int(236 + 10 * k))
    im[y] = c[::-1]
for (x, y, r) in [(160, 200, 50), (225, 180, 66), (300, 205, 46), (980, 260, 44), (1050, 240, 58), (1115, 262, 40)]:
    C(im, x, y, r, (255, 255, 255))
# kanyon duvarları (uzakta, turuncu kaya katmanları)
P(im, [(-10, 420), (180, 380), (320, 450), (520, 400), (640, 470), (640, 1920), (-10, 1920)], (214, 140, 96))
P(im, [(760, 700), (900, 640), (1060, 680), (1290, 620), (1290, 1920), (760, 1920)], (240, 206, 176), True, 3)
for y0 in range(520, 1500, 120):
    cv2.line(im, (0, int(y0 * S)), (int(640 * S), int((y0 + 30) * S)), (186, 112, 76)[::-1], int(5 * S), cv2.LINE_AA)
    y0 > 700 and cv2.line(im, (int(760 * S), int((y0 + 20) * S)), (int(1280 * S), int(y0 * S)), (222, 186, 156)[::-1], int(4 * S), cv2.LINE_AA)
# kaya temel
P(im, [(-10, 1500), (1290, 1500), (1290, 1930), (-10, 1930)], (150, 108, 80))
rng = np.random.default_rng(3)
for _ in range(160):
    x, y = rng.uniform(0, W), rng.uniform(1520, 1910)
    cv2.ellipse(im, (int(x * S), int(y * S)), (int(rng.uniform(10, 26) * S), int(rng.uniform(6, 14) * S)), rng.uniform(0, 180), 0, 360, (124, 88, 64)[::-1], -1, cv2.LINE_AA)
# göl: derinlikle koyulaşan su (y 600 yüzey, 1500 dip), sol kenarda göl uzayıp gidiyor
GOL_Y, DIP = 600, 1500
for y in range(int(GOL_Y * S), int(DIP * S)):
    k = (y / S - GOL_Y) / (DIP - GOL_Y)
    c = (int(120 - 90 * k), int(200 - 120 * k), int(240 - 90 * k))
    cv2.line(im, (0, y), (int(700 * S), y), c[::-1], 1)
cv2.line(im, (0, int(GOL_Y * S)), (int(700 * S), int(GOL_Y * S)), (230, 246, 255)[::-1], int(8 * S), cv2.LINE_AA)
for x in range(40, 680, 110):
    cv2.ellipse(im, (int(x * S), int((GOL_Y + 14) * S)), (int(30 * S), int(6 * S)), 0, 0, 180, (200, 232, 250)[::-1], int(4 * S), cv2.LINE_AA)
# mansap nehri (sağ altta)
P(im, [(1060, 1420), (1290, 1420), (1290, 1500), (1060, 1500)], (90, 170, 220), False)
cv2.line(im, (int(1060 * S), int(1420 * S)), (int(1290 * S), int(1420 * S)), (220, 240, 255)[::-1], int(6 * S), cv2.LINE_AA)
# baraj gövdesi: tepe 690-740 (y 520), memba yüzü hafif eğimli, mansap yüzü dibe kadar açılır
GOVDE = [(694, 520), (726, 520), (730, 600), (1060, 1420), (1085, 1500), (672, 1500), (690, 600)]
P(im, GOVDE, (206, 204, 196), True, 7)
for y in range(620, 1490, 70):   # beton blok çizgileri
    xa = 690 - (y - 600) * 18 / 900; xb = 730 + (y - 600) * 330 / 820
    cv2.line(im, (int((xa + 4) * S), int(y * S)), (int((xb - 4) * S), int(y * S)), (176, 174, 168)[::-1], int(3 * S), cv2.LINE_AA)
# tepe yolu korkuluğu
for x in range(694, 728, 8):
    cv2.line(im, (int(x * S), int(505 * S)), (int(x * S), int(520 * S)), OUT[::-1], int(3 * S), cv2.LINE_AA)
cv2.line(im, (int(690 * S), int(505 * S)), (int(730 * S), int(505 * S)), OUT[::-1], int(4 * S), cv2.LINE_AA)
im = np.clip(im.astype(np.int16) + np.random.default_rng(4).normal(0, 2.5, im.shape[:2])[..., None].astype(np.int16), 0, 255).astype(np.uint8)
cv2.imwrite('/home/user/demekoyuzden-social/arkaplan/baraj-kesit.png', im)
cv2.imwrite('/tmp/claude-0/-home-user-demekoyuzden-social/4fc66353-32d5-59d3-bfc9-7ac24d3cf290/scratchpad/baraj-kesit.jpg', cv2.resize(im, (480, 720)))
