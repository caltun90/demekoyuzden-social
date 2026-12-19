# Stüdyo arka planı (kodla, çizgi stili). Dünya 1280x1920, görüntü 1,5x.
#  arkaplan/studyo.png : mor duvarda köpük süngerler, ortada mikrofon standı, altta miks masası (sürgüler efektte çizilir).
import cv2, numpy as np
S = 1.5; OUT = (30, 22, 44); W, H = 1280, 1920
def P(im, pts, c, o=True, t=5):
    a = (np.array(pts, np.float32) * S).astype(np.int32)
    cv2.fillPoly(im, [a], c[::-1], cv2.LINE_AA)
    if o: cv2.polylines(im, [a], True, OUT[::-1], max(2, int(t * S)), cv2.LINE_AA)
def R(im, x0, y0, x1, y1, c, o=True, t=5): P(im, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c, o, t)
im = np.zeros((int(H * S), int(W * S), 3), np.uint8); im[:] = (88, 66, 120)[::-1]
for yy in range(80, 1300, 160):          # köpük paneller (piramit desen)
    for xx in range(40, 1280, 160):
        R(im, xx, yy, xx + 140, yy + 140, (70, 52, 100), True, 3)
        for k in range(3):
            cv2.line(im, (int((xx + 10) * S), int((yy + 25 + k * 45) * S)), (int((xx + 130) * S), int((yy + 25 + k * 45) * S)), (60, 44, 88)[::-1], int(6 * S), cv2.LINE_AA)
# sıcak lamba ışığı
ov = im.copy(); cv2.circle(ov, (int(640 * S), int(300 * S)), int(420 * S), (255, 200, 140)[::-1], -1, cv2.LINE_AA); im = cv2.addWeighted(ov, .18, im, .82, 0)
R(im, -10, 1300, W + 10, H + 10, (60, 46, 70))                       # zemin
# mikrofon standı ve mikrofon
R(im, 630, 820, 650, 1420, (60, 60, 70))
P(im, [(540, 1420), (740, 1420), (700, 1450), (580, 1450)], (60, 60, 70))
R(im, 520, 660, 760, 690, (60, 60, 70)); R(im, 520, 640, 540, 820, (60, 60, 70)); R(im, 740, 640, 760, 820, (60, 60, 70))
P(im, [(560, 520), (720, 520), (720, 760), (690, 800), (590, 800), (560, 760)], (190, 192, 200), True, 6)
for y in range(540, 780, 22): cv2.line(im, (int(570 * S), int(y * S)), (int(710 * S), int(y * S)), (140, 142, 150)[::-1], int(4 * S), cv2.LINE_AA)
cv2.ellipse(im, (int(640 * S), int(500 * S)), (int(150 * S), int(150 * S)), 0, 0, 360, (40, 34, 50)[::-1], int(10 * S), cv2.LINE_AA)  # pop filtresi
# miks masası
P(im, [(60, 1520), (1220, 1520), (1280, 1920), (0, 1920)], (70, 72, 86), True, 6)
R(im, 120, 1560, 1160, 1600, (50, 50, 60), True, 3)
for i, x in enumerate(range(170, 1150, 90)):
    if 520 <= x <= 760: continue
    R(im, x - 6, 1630, x + 6, 1860, (30, 30, 36), False)
    R(im, x - 26, 1720 - (i * 37) % 110, x + 26, 1750 - (i * 37) % 110, (200, 200, 210), True, 3)
    cv2.circle(im, (int(x * S), int(1580 * S)), int(10 * S), [(255, 90, 70), (90, 200, 120), (255, 214, 64)][i % 3][::-1], -1, cv2.LINE_AA)
im = np.clip(im.astype(np.int16) + np.random.default_rng(4).normal(0, 2.5, im.shape[:2])[..., None].astype(np.int16), 0, 255).astype(np.uint8)
cv2.imwrite('/home/user/demekoyuzden-social/arkaplan/studyo.png', im)
