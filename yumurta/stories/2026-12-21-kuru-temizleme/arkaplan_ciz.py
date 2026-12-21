# Kuru temizleme arka planları (kodla, çizgi stili). Dünya 1280x1920, görüntü 1,5x (1920x2880).
#  arkaplan/kuru-temizleme-dukkan.png : dükkânda önden yüklemeli kuru temizleme makinesi (yuvarlak cam kapak), sağda
#      süzgeç ve damıtma kazanı, borular; üstte naylon kılıflı askıdaki giysiler.
#  arkaplan/yun-yakin.png : büyüteç altında yün teli için yumuşak krem zemin.
import cv2, numpy as np
S = 1.5
OUT = (30, 22, 44)
W, H = 1280, 1920
def P(im, pts, c, o=True, t=5):
    a = (np.array(pts, np.float32) * S).astype(np.int32)
    cv2.fillPoly(im, [a], c[::-1], cv2.LINE_AA)
    if o: cv2.polylines(im, [a], True, OUT[::-1], max(2, int(t * S)), cv2.LINE_AA)
def R(im, x0, y0, x1, y1, c, o=True, t=5): P(im, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c, o, t)
def RR(im, x0, y0, x1, y1, r, c, o=True, t=6):
    pts = []
    for (cx, cy, a0) in [(x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)]:
        for a in np.linspace(a0, a0 + 90, 8): pts.append((cx + r * np.cos(np.radians(a)), cy + r * np.sin(np.radians(a))))
    P(im, pts, c, o, t)
def C(im, x, y, r, c, o=True, t=5):
    cv2.circle(im, (int(x * S), int(y * S)), int(r * S), c[::-1], -1, cv2.LINE_AA)
    if o: cv2.circle(im, (int(x * S), int(y * S)), int(r * S), OUT[::-1], int(t * S), cv2.LINE_AA)
def Lz(im, pts, c, t):
    a = (np.array(pts, np.float32) * S).astype(np.int32)
    cv2.polylines(im, [a], False, c[::-1], max(2, int(t * S)), cv2.LINE_AA)
def boru(im, pts, c=(170, 176, 188), t=26):
    Lz(im, pts, OUT, t + 10); Lz(im, pts, c, t); Lz(im, [(x - 4, y - 5) for x, y in pts], (214, 220, 230), t * .25)

def grain(im, a=6, seed=3):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, a, im.shape[:2]).astype(np.int16)[:, :, None]
    return np.clip(im.astype(np.int16) + n, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- dükkân
im = np.zeros((int(H * S), int(W * S), 3), np.uint8)
for y in range(int(H * S)):
    k = y / (H * S); im[y] = (np.array((188, 208, 222)) - 26 * k).astype(np.uint8)[::-1]
# sıcak lamba havuzu
ov = im.copy(); cv2.ellipse(ov, (int(470 * S), int(520 * S)), (int(560 * S), int(520 * S)), 0, 0, 360, (255, 236, 196)[::-1], -1)
im = cv2.addWeighted(ov, .28, im, .72, 0)
# boyalı bant
R(im, -10, 1330, W + 10, 1600, (120, 168, 196), True, 4)
for x in range(0, W, 80): Lz(im, [(x, 1330), (x, 1600)], (104, 150, 180), 3)
# zemin: dama karo
R(im, -10, 1600, W + 10, H + 10, (226, 214, 196), True, 6)
for j, y in enumerate(range(1600, H, 80)):
    for x in range(-40 * (j % 2), W, 160): R(im, x, y, x + 80, y + 80, (196, 182, 164), False)
# tavandan sarkan lamba
Lz(im, [(470, 0), (470, 150)], OUT, 5)
P(im, [(390, 150), (550, 150), (600, 240), (340, 240)], (90, 150, 140))
C(im, 470, 252, 24, (255, 236, 160))
# askı borusu ve naylon kılıflı giysiler (üstte)
Lz(im, [(20, 330), (W - 20, 330)], OUT, 16); Lz(im, [(20, 330), (W - 20, 330)], (170, 176, 188), 9)
for i, (x, c) in enumerate([(110, (230, 90, 80)), (250, (80, 120, 190)), (680, (240, 200, 90)), (820, (110, 170, 120)), (960, (180, 110, 170)), (1100, (90, 90, 110))]):
    Lz(im, [(x, 330), (x, 300), (x + 18, 290)], OUT, 5)
    P(im, [(x - 60, 360), (x + 60, 360), (x + 74, 420), (x + 70, 620), (x - 70, 620), (x - 74, 420)], c, True, 5)
    P(im, [(x - 20, 362), (x + 20, 362), (x, 410)], (245, 240, 232), False)
    ov = im.copy(); P(ov, [(x - 72, 345), (x + 72, 345), (x + 82, 640), (x - 82, 640)], (236, 244, 250), False)
    im = cv2.addWeighted(ov, .32, im, .68, 0)
    Lz(im, [(x - 82, 640), (x + 82, 640)], (150, 170, 190), 3)
# --- makine: gövde x 120-860, y 760-1600
RR(im, 110, 740, 870, 1610, 40, (238, 236, 228), True, 8)
R(im, 110, 740, 870, 880, (214, 220, 226), False); Lz(im, [(115, 880), (865, 880)], OUT, 6)
RR(im, 150, 770, 520, 850, 14, (60, 70, 86), True, 5)          # ekran
for i, c in enumerate([(120, 220, 140), (255, 214, 64), (240, 90, 80)]): C(im, 600 + i * 80, 810, 24, c)
R(im, 140, 1540, 840, 1590, (214, 210, 200), True, 4)          # alt kapak
# kapak: halka r 260, cam r 210 (merkez 470, 1200)
C(im, 470, 1200, 272, (200, 206, 214), True, 8)
C(im, 470, 1200, 232, (150, 158, 170), True, 6)
C(im, 470, 1200, 212, (54, 62, 80), True, 6)
for a in range(0, 360, 30):   # tambur delikleri
    for rr in (90, 150):
        x, y = 470 + rr * np.cos(np.radians(a + rr)), 1200 + rr * np.sin(np.radians(a + rr))
        C(im, x, y, 9, (40, 46, 60), False)
R(im, 740, 1160, 790, 1240, (170, 176, 188), True, 5)        # kol
# --- süzgeç (x 930-1030, y 980-1420) ve damıtma kazanı (x 1060-1230, y 760-1420)
RR(im, 925, 980, 1035, 1420, 30, (120, 170, 210), True, 7)
for y in range(1030, 1400, 40): Lz(im, [(940, y), (1020, y)], (90, 140, 180), 4)
RR(im, 1060, 820, 1235, 1420, 50, (220, 150, 90), True, 7)
P(im, [(1060, 840), (1100, 770), (1195, 770), (1235, 840)], (200, 130, 80), True, 6)
C(im, 1148, 1100, 46, (250, 240, 220), True, 5)                # gösterge
Lz(im, [(1148, 1100), (1170, 1075)], OUT, 6)
for y in range(1300, 1400, 34): Lz(im, [(1075, y), (1220, y)], (190, 120, 70), 4)
# borular: makine altı -> süzgeç altı ; süzgeç üstü -> kazan ; kazan tepesi -> makine üstü
boru(im, [(870, 1500), (980, 1500), (980, 1420)])
boru(im, [(980, 980), (980, 930), (1100, 930)])
boru(im, [(1148, 770), (1148, 690), (800, 690), (800, 740)])
im = grain(im)
cv2.imwrite('arkaplan/kuru-temizleme-dukkan.png', im)

# ---------------------------------------------------------------- yün teli yakın plan
im = np.zeros((int(H * S), int(W * S), 3), np.uint8)
yy, xx = np.mgrid[0:int(H * S), 0:int(W * S)].astype(np.float32)
d = np.sqrt((xx - W * S / 2) ** 2 + (yy - 980 * S) ** 2) / (W * S)
for c, (a, b) in enumerate(zip((250, 236, 214)[::-1], (214, 196, 170)[::-1])):
    im[:, :, c] = np.clip(a - (a - b) * d * 1.3, 0, 255).astype(np.uint8)
rng = np.random.default_rng(7)
for i in range(70):   # bulanık yün kıvrımları
    x0, y0 = rng.uniform(0, W), rng.uniform(0, H)
    pts = [(x0 + k * 40, y0 + 30 * np.sin(k * .8 + i)) for k in range(10)]
    Lz(im, pts, (236, 222, 200) if i % 2 else (226, 206, 180), rng.uniform(6, 16))
im = cv2.GaussianBlur(im, (0, 0), 9)
# büyüteç halkası
cv2.circle(im, (int(640 * S), int(980 * S)), int(560 * S), (120, 96, 70)[::-1], int(26 * S), cv2.LINE_AA)
cv2.circle(im, (int(640 * S), int(980 * S)), int(560 * S), OUT[::-1], int(8 * S), cv2.LINE_AA)
im = grain(im)
cv2.imwrite('arkaplan/yun-yakin.png', im)
print('ok')
