# ayna-oda.png ve ayna-kesit.png zeminlerini kodla çizer (1280x1920, çizgi stili: düz renk, kalın koyu kontur).
import numpy as np, cv2, os
R = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'arkaplan')
K = (44, 22, 30)  # BGR koyu kahve-mor kontur
def bgr(c): return (c[2], c[1], c[0])
def poly(im, pts, c, k=8):
    p = np.array(pts, np.int32); cv2.fillPoly(im, [p], bgr(c), cv2.LINE_AA)
    if k: cv2.polylines(im, [p], True, K, k, cv2.LINE_AA)
def rect(im, x0, y0, x1, y1, c, k=8): poly(im, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c, k)
def grain(im, s=6):
    n = np.random.default_rng(3).normal(0, s, im.shape[:2])[..., None]
    return np.clip(im.astype(np.float32) + n, 0, 255).astype(np.uint8)

# 1) Ön görünüş: aydınlık odanın duvarı, ortada büyük ayna çerçevesi; çerçevenin içi arka oda (aydınlık hâli).
im = np.zeros((1920, 1280, 3), np.uint8)
rect(im, 0, 0, 1280, 1920, (244, 226, 190), 0)                      # sıcak krem duvar
for x in range(0, 1280, 64): cv2.line(im, (x, 0), (x, 1300), bgr((236, 214, 176)), 3)  # duvar kağıdı çizgileri
rect(im, -10, 1300, 1290, 1380, (196, 132, 84))                     # lambri kuşağı
rect(im, -10, 1380, 1290, 1930, (214, 154, 100))                    # alt lambri
for x in range(80, 1280, 160): rect(im, x, 1440, x + 110, 1860, (204, 142, 90), 5)
# arka oda (aynanın içi): gri-mavi duvar, masa, sönük lamba, kapı
rect(im, 200, 360, 1080, 1160, (150, 164, 186), 0)
rect(im, 200, 960, 1080, 1160, (110, 118, 140), 0)                  # zemin
rect(im, 880, 470, 1040, 960, (120, 132, 156), 6)                   # kapı
cv2.circle(im, (905, 720), 12, bgr((230, 200, 90)), -1, cv2.LINE_AA)
rect(im, 250, 900, 620, 940, (150, 104, 70), 6)                     # masa
rect(im, 270, 940, 300, 1130, (130, 90, 60), 5); rect(im, 570, 940, 600, 1130, (130, 90, 60), 5)
poly(im, [(300, 900), (340, 900), (330, 760), (310, 760)], (90, 96, 110), 5)  # lamba gövdesi
poly(im, [(260, 760), (380, 760), (350, 680), (290, 680)], (226, 220, 200), 6)  # abajur
rect(im, 420, 860, 560, 900, (70, 80, 96), 5)                       # monitör ayak
rect(im, 380, 740, 600, 870, (50, 56, 70), 6)                       # monitör
# çerçeve
cv2.rectangle(im, (200, 360), (1080, 1160), K, 10, cv2.LINE_AA)
rect(im, 170, 330, 1110, 360, (160, 100, 58)); rect(im, 170, 1160, 1110, 1190, (160, 100, 58))
rect(im, 170, 330, 200, 1190, (160, 100, 58)); rect(im, 1080, 330, 1110, 1190, (160, 100, 58))
# duvar lambası (aydınlık oda), sağ üst
cv2.imwrite(os.path.join(R, 'ayna-oda.png'), grain(im))

# 2) Kesit (yandan): solda aydınlık oda, ortada ayna-cam duvar, sağda arka oda (aydınlık hâli; karanlığı cizgi.py çizer).
im = np.zeros((1920, 1280, 3), np.uint8)
rect(im, 0, 0, 1280, 1920, (40, 50, 78), 0)                         # dış zemin (koyu mavi)
rect(im, 40, 430, 620, 1300, (246, 230, 196))                       # sol oda duvarı
rect(im, 40, 1210, 620, 1300, (214, 154, 100))                      # sol oda zemini
rect(im, 660, 430, 1240, 1300, (150, 164, 186))                     # sağ oda duvarı
rect(im, 660, 1210, 1240, 1300, (110, 118, 140))                    # sağ oda zemini
rect(im, 20, 400, 1260, 430, (120, 96, 80)); rect(im, 20, 1300, 1260, 1340, (120, 96, 80))  # tavan ve döşeme
rect(im, 20, 400, 40, 1340, (120, 96, 80)); rect(im, 1240, 400, 1260, 1340, (120, 96, 80))
rect(im, 620, 400, 660, 640, (120, 96, 80)); rect(im, 620, 1060, 660, 1340, (120, 96, 80))  # ara duvar
rect(im, 628, 640, 652, 1060, (190, 214, 232), 6)                   # ayna-cam
# sol odada tavan lambası (abajur), sağ odada masa lambası
cv2.line(im, (330, 430), (330, 500), K, 6, cv2.LINE_AA)
poly(im, [(270, 560), (390, 560), (360, 500), (300, 500)], (255, 236, 160), 7)
rect(im, 1080, 1100, 1220, 1130, (150, 104, 70), 6); rect(im, 1100, 1130, 1120, 1210, (130, 90, 60), 4); rect(im, 1180, 1130, 1200, 1210, (130, 90, 60), 4)
poly(im, [(1140, 1100), (1160, 1100), (1155, 1020), (1145, 1020)], (90, 96, 110), 4)
poly(im, [(1110, 1020), (1190, 1020), (1172, 970), (1128, 970)], (226, 220, 200), 5)
cv2.imwrite(os.path.join(R, 'ayna-kesit.png'), grain(im))
print('zeminler tamam')
