# Buzdolabı arka planı (kodla, çizgi stili). Dünya 1280x1920, görüntü 1,5x (1920x2880).
#  arkaplan/buzdolabi-kesit.png : mutfakta yandan kesilmiş buzdolabı; solda kapak, içinde raflar ve yiyecekler,
#  üstte dondurucu ve buharlaştırıcı borular, sağda arka duvar, dışında yoğuşturucu borular, altta kompresör.
import sys, cv2, numpy as np
S = 1.5
OUT = (30, 22, 44)
W, H = 1280, 1920
OY = -260   # her şey 260 yukarı: kompresör ve taban altyazının üstünde kalsın
def P(im, pts, c, o=True, t=5):
    a = ((np.array(pts, np.float32) + (0, OY)) * S).astype(np.int32)
    cv2.fillPoly(im, [a], c[::-1], cv2.LINE_AA)
    if o: cv2.polylines(im, [a], True, OUT[::-1], max(2, int(t * S)), cv2.LINE_AA)
def R(im, x0, y0, x1, y1, c, o=True, t=5):
    P(im, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c, o, t)
def C(im, x, y, r, c, o=True):
    cv2.circle(im, (int(x * S), int((y + OY) * S)), int(r * S), c[::-1], -1, cv2.LINE_AA)
    if o: cv2.circle(im, (int(x * S), int((y + OY) * S)), int(r * S), OUT[::-1], int(5 * S), cv2.LINE_AA)
def Lz(im, pts, c, t):
    a = ((np.array(pts, np.float32) + (0, OY)) * S).astype(np.int32)
    cv2.polylines(im, [a], False, c[::-1], max(2, int(t * S)), cv2.LINE_AA)
im = np.zeros((int(H * S), int(W * S), 3), np.uint8)
# duvar: soğuk açık mavi-gri, üstten aşağı hafif koyulaşır
for y in range(int(H * S)):
    k = y / (H * S); im[y] = (np.array((198, 214, 226)) - 22 * k).astype(np.uint8)[::-1]
# çini kuşak (duvardan ayrı bant)
for x in range(0, W, 64):
    for j, y in enumerate(range(1080 - 260, 1400 - 260, 64)):
        c = (226, 238, 244) if (x // 64 + j) % 2 else (176, 204, 222)
        R(im, x + 2, y + 2, x + 62, y + 62, c, False)
Lz(im, [(0, 818), (W, 818)], OUT, 4); Lz(im, [(0, 1142), (W, 1142)], OUT, 4)
OY = 0
# pencere (sol üst, güneş ışığı) ve tavandan sarkan lamba (sağ üst)
R(im, 40, 230, 300, 620, (250, 240, 214), True, 7)
R(im, 60, 250, 280, 600, (150, 206, 240), False)
Lz(im, [(170, 250), (170, 600)], OUT, 6); Lz(im, [(60, 425), (280, 425)], OUT, 6)
C(im, 235, 320, 34, (255, 226, 120), False)
pts = np.array([[300, 230], [520, 900], [300, 900]], np.float32)
ov = im.copy(); cv2.fillPoly(ov, [(pts * S).astype(np.int32)], (255, 244, 214)[::-1]); im = cv2.addWeighted(ov, .18, im, .82, 0)
Lz(im, [(1080, 0), (1080, 250)], OUT, 5)
P(im, [(1010, 250), (1150, 250), (1190, 330), (970, 330)], (240, 150, 70))
C(im, 1080, 345, 26, (255, 236, 160))
OY = -260
# zemin: ahşap
R(im, -10, 1760, W + 10, H + 300, (196, 142, 96), True, 6)
for y in (1810, 1870, 1940, 2020, 2110):
    Lz(im, [(0, y), (W, y)], (170, 118, 80), 4)
for x in range(30, W, 230):
    Lz(im, [(x, 1760), (x - 20, 1810)], (170, 118, 80), 4); Lz(im, [(x + 110, 1810), (x + 95, 1870)], (170, 118, 80), 4)
    Lz(im, [(x + 50, 1870), (x + 30, 1940)], (170, 118, 80), 4); Lz(im, [(x + 160, 1940), (x + 140, 2020)], (170, 118, 80), 4); Lz(im, [(x + 70, 2020), (x + 50, 2110)], (170, 118, 80), 4)
# --- buzdolabı (yandan kesit): ön (kapak) solda x 250, arka sağda x 770; tepe y 700, taban y 1740
FX0, FX1, FY0, FY1 = 250, 770, 700, 1740
# gölge
ov = im.copy(); cv2.ellipse(ov, (int(520 * S), int((1752 + OY) * S)), (int(330 * S), int(22 * S)), 0, 0, 360, (120, 84, 60)[::-1], -1); im = cv2.addWeighted(ov, .5, im, .5, 0)
# ayaklar
R(im, 270, 1735, 300, 1760, OUT, False); R(im, 720, 1735, 750, 1760, OUT, False)
# dış gövde (beyaz-krem, kalın yalıtım duvarları)
P(im, [(FX0 + 30, FY0), (FX1 - 20, FY0), (FX1, FY0 + 20), (FX1, FY1), (FX0, FY1), (FX0, FY0 + 30)], (244, 242, 234), True, 7)
# iç boşluklar (kesit): dondurucu üstte, buzdolabı altta; köpük yalıtım sarımsı tarama
R(im, FX0 + 70, FY0 + 40, FX1 - 50, 980, (214, 236, 250), True, 5)       # dondurucu
R(im, FX0 + 70, 1020, FX1 - 50, 1600, (226, 242, 252), True, 5)          # buzdolabı bölmesi
R(im, FX0 + 70, 1610, FX1 - 50, 1730, (200, 200, 196), True, 4)          # alt bölme (kompresör alanı değil, sebzelik)
# kapak çizgisi (ön kalın duvar = kapak)
Lz(im, [(FX0 + 55, FY0 + 20), (FX0 + 55, 990)], (190, 186, 176), 5); Lz(im, [(FX0 + 55, 1010), (FX0 + 55, 1720)], (190, 186, 176), 5)
R(im, FX0 - 22, 820, FX0 - 6, 920, (150, 150, 156), True, 4); R(im, FX0 - 22, 1100, FX0 - 6, 1260, (150, 150, 156), True, 4)  # kulplar
# raflar (cam)
for y in (1180, 1360, 1520):
    R(im, FX0 + 72, y, FX1 - 52, y + 12, (170, 210, 230), True, 3)
# kapak rafları (ön duvarda küçük cepler)
for y in (1200, 1420):
    R(im, FX0 + 70, y - 70, FX0 + 120, y, (236, 232, 220), True, 4)
# yiyecekler
R(im, 360, 1060, 410, 1180, (255, 255, 255), True, 4); R(im, 372, 1040, 398, 1062, (60, 140, 220), True, 4)   # süt şişesi
C(im, 480, 1152, 28, (220, 60, 60)); Lz(im, [(480, 1126), (486, 1110)], (90, 60, 30), 5)                        # elma
C(im, 545, 1156, 24, (120, 190, 70))                                                                           # elma 2
P(im, [(560, 1300), (680, 1300), (680, 1360), (560, 1360)], (250, 220, 170)); Lz(im, [(560, 1322), (680, 1322)], (230, 120, 140), 8)  # pasta
R(im, 360, 1270, 470, 1360, (230, 236, 240), True, 4); R(im, 360, 1262, 470, 1282, (240, 120, 70), True, 4)    # saklama kabı
P(im, [(380, 1440), (520, 1440), (500, 1520), (400, 1520)], (250, 190, 80))                                    # peynir
C(im, 600, 1492, 26, (250, 150, 40)); C(im, 650, 1494, 24, (250, 150, 40))                                       # portakallar
for x in (360, 420, 480, 540, 600, 660):                                                                       # sebzelik
    C(im, x + 20, 1690, 22, (110, 180, 80) if x % 120 else (230, 90, 60))
# dondurucu: buz kalıpları
R(im, 360, 900, 520, 970, (236, 246, 255), True, 4)
for x in range(370, 520, 38): R(im, x, 912, x + 30, 958, (200, 230, 250), True, 3)
# buharlaştırıcı borular (dondurucunun arka duvarında, zikzak)
EV = [(690, 760)]
for i in range(6):
    y = 760 + i * 36
    EV += [(690, y), (630, y + 18), (690, y + 36)]
Lz(im, EV, OUT, 16); Lz(im, EV, (150, 170, 190), 9)
# arka dış duvar: yoğuşturucu borular (zikzak, siyah), kompresör (altta)
CON = []
for i in range(12):
    y = 1560 - i * 70
    CON += [(790, y), (830, y - 35)]
CON += [(790, 720)]
Lz(im, CON, OUT, 14); Lz(im, CON, (70, 66, 74), 8)
P(im, [(790, 1650), (815, 1610), (880, 1600), (920, 1630), (925, 1740), (790, 1740)], (70, 74, 84), True, 6)   # kompresör kubbesi
Lz(im, [(800, 1700), (915, 1700)], (110, 114, 124), 5)
# borular: buharlaştırıcı çıkışı -> arka duvardan dışarı -> kompresöre ; kompresör -> yoğuşturucu ; yoğuşturucu üstü -> vana -> buharlaştırıcı
SUC = [(690, 976), (760, 976), (760, 1680), (792, 1680)]
Lz(im, SUC, OUT, 14); Lz(im, SUC, (150, 170, 190), 8)
DIS = [(880, 1602), (880, 1578), (790, 1578), (790, 1560)]
Lz(im, DIS, OUT, 14); Lz(im, DIS, (70, 66, 74), 8)
Lz(im, [(790, 720), (790, 680), (700, 680), (700, 690)], OUT, 10); Lz(im, [(790, 720), (790, 680), (700, 680), (700, 690)], (150, 150, 160), 5)
R(im, 735, 668, 760, 692, (240, 200, 60), True, 4)                                                              # vana
Lz(im, [(700, 690), (700, 760), (690, 760)], OUT, 10); Lz(im, [(700, 690), (700, 760), (690, 760)], (150, 170, 190), 5)
im = np.clip(im.astype(np.int16) + np.random.default_rng(4).normal(0, 2.5, im.shape[:2])[..., None].astype(np.int16), 0, 255).astype(np.uint8)
cv2.imwrite('/home/user/demekoyuzden-social/arkaplan/buzdolabi-kesit.png', im)
if len(sys.argv) > 1: cv2.imwrite(sys.argv[1], cv2.resize(im, (640, 960)))
