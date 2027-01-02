# Sisli havada uçak pisti nasıl buluyor? (2 Ocak 2027, 12:00) : çizgi stili, kalıp B (makine).
# Zeminler: beyaz (kodla uçak, pist, sis, antenler, hüzmeler, gösterge, kokpit), merdiven-gece; kişi: emre (saskin, irkil, dur, kasin).
# Uçak, pist, sis, yön ve süzülüş hüzmeleri, ILS göstergesi kodla çizilir. Marka, havayolu logosu yok.
import math, os
import numpy as np, cv2
from motor import Plan, _fade, ease, ef_vurgu
from yardimci import ef_etiket

STUD, MAVIZ, ODA, FILM = 'termos-zemin.png', 'goz-kesit-zemin.png', 'oturma-odasi.png', 'film-zemin.png'
KOYU, KIRMIZI, MAVI, SARI, TURUNCU, YESIL = (30, 22, 44), (226, 62, 52), (40, 120, 220), (255, 214, 64), (255, 140, 50), (60, 170, 90)
BEYAZ, GRI, CAM = (250, 250, 252), (170, 174, 186), (226, 238, 248)
KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')
_IMG = {}


def _sc(cam):
    q = cam(np.array([[0, 0], [100, 0]], np.float32)); return (q[1, 0] - q[0, 0]) / 100


def _harman(o, mask, renk, A):
    """mask (0-255) bölgesine renk'i A saydamlığıyla öncekilerin üstüne karıştırır."""
    x, y, w, h = cv2.boundingRect(mask)
    if w == 0 or h == 0: return
    m = mask[y:y + h, x:x + w].astype(np.float32)[..., None] / 255 * (A / 255)
    d = o[y:y + h, x:x + w].astype(np.float32)
    d[:, :, :3] = np.array(renk, np.float32) * m + d[:, :, :3] * (1 - m)
    d[:, :, 3:4] = m * 255 + d[:, :, 3:4] * (1 - m)
    o[y:y + h, x:x + w] = d.astype(np.uint8)


def _poly(o, cam, pts, renk, A=255, kont=6):
    q = cam(np.array(pts, np.float32)).astype(np.int32)
    m = np.zeros(o.shape[:2], np.uint8); cv2.fillPoly(m, [q], 255, cv2.LINE_AA); _harman(o, m, renk, A)
    if kont:
        m = np.zeros(o.shape[:2], np.uint8); cv2.polylines(m, [q], True, 255, max(2, int(kont * _sc(cam))), cv2.LINE_AA); _harman(o, m, KOYU, A)


def _line(o, cam, pts, renk, kal, A=255):
    q = cam(np.array(pts, np.float32)).astype(np.int32)
    m = np.zeros(o.shape[:2], np.uint8); cv2.polylines(m, [q], False, 255, max(2, int(kal * _sc(cam))), cv2.LINE_AA); _harman(o, m, renk, A)


def _circ(o, cam, xy, r, renk, A=255, kont=0):
    q = cam(np.array([xy], np.float32))[0]; k = _sc(cam)
    m = np.zeros(o.shape[:2], np.uint8); cv2.circle(m, (int(q[0]), int(q[1])), max(2, int(r * k)), 255, -1, cv2.LINE_AA); _harman(o, m, renk, A)
    if kont:
        m = np.zeros(o.shape[:2], np.uint8); cv2.circle(m, (int(q[0]), int(q[1])), max(2, int(r * k)), 255, max(2, int(kont * k)), cv2.LINE_AA); _harman(o, m, KOYU, A)


def _kirp(cam, x0, y0, x1, y1):
    q = cam(np.array([[x0, y0], [x1, y1]], np.float32)); return int(q[0, 0]), int(q[0, 1]), int(q[1, 0]), int(q[1, 1])


def _yapistir(o, img, x, y, clip=None):
    """RGBA img'yi o'ya (x, y sol üst, ekran) yapıştırır; clip ekran dikdörtgeni."""
    h, w = img.shape[:2]
    X0, Y0, X1, Y1 = 0, 0, o.shape[1], o.shape[0]
    if clip: X0, Y0, X1, Y1 = max(X0, clip[0]), max(Y0, clip[1]), min(X1, clip[2]), min(Y1, clip[3])
    X0, Y0, X1, Y1 = max(X0, x), max(Y0, y), min(X1, x + w), min(Y1, y + h)
    if X1 <= X0 or Y1 <= Y0: return
    src = img[Y0 - y:Y1 - y, X0 - x:X1 - x].astype(np.float32); dst = o[Y0:Y1, X0:X1].astype(np.float32)
    a = src[:, :, 3:4] / 255
    out = dst.copy(); out[:, :, :3] = src[:, :, :3] * a + dst[:, :, :3] * (1 - a)
    out[:, :, 3:4] = np.maximum(dst[:, :, 3:4], a * 255)
    o[Y0:Y1, X0:X1] = out.astype(np.uint8)


def _kaynak(ad, poz):
    k = (ad, poz)
    if k not in _IMG:
        im = cv2.imread(os.path.join(KOK, 'karakter', ad, poz + '.png'), cv2.IMREAD_UNCHANGED)
        im = cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA)
        ys, xs = np.where(im[:, :, 3] > 20)
        _IMG[k] = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return _IMG[k]


def kisi(o, cam, ad, poz, x, y, h, t=0.0, flip=False, A=1.0, kar=0.0, clip=None, nefes=True):
    """Kişi görüntüsü: x orta, y ayak (dünya), h boy. kar 0-1: gece mavisine karartma. clip dünya dikdörtgeni."""
    if A <= 0.01: return
    im = _kaynak(ad, poz)
    k = _sc(cam); sy = 1 + (.01 * math.sin(t * 2.2 + x) if nefes else 0)
    H = max(4, int(h * k * sy)); Wd = max(4, int(im.shape[1] * H / im.shape[0]))
    r = cv2.resize(im, (Wd, H), interpolation=cv2.INTER_AREA)
    if flip: r = r[:, ::-1]
    r = r.astype(np.float32)
    if kar > 0: r[:, :, :3] = r[:, :, :3] * (1 - kar) + np.array(GECE, np.float32) * kar
    r[:, :, 3] *= A
    q = cam(np.array([[x, y]], np.float32))[0]
    _yapistir(o, r.astype(np.uint8), int(q[0] - Wd / 2), int(q[1] - H), _kirp(cam, *clip) if clip else None)




GECE = (40, 50, 90)
BOS, MERD = 'beyaz.png', 'merdiven-gece.png'
GOKG, GOKG2, ZEMIN, PIST, SISR = (28, 36, 74), (52, 64, 112), (46, 58, 70), (64, 66, 76), (236, 238, 244)
GOVDE, GOVDE2, KUYRUK, ISIK = (240, 242, 248), (190, 196, 212), (226, 62, 52), (255, 226, 120)
LOC, GS = (80, 200, 255), (255, 214, 64)
PY = 1380          # yan görünüşte pist yüzeyi
TD = (800, PY)     # teker koyma noktası (süzülüş anteni yanında)
EGIM = math.radians(16)   # çizimde 3 derece abartılı gösterilir


def gok(o, cam, gece=True):
    _poly(o, cam, [(-400, -400), (1700, -400), (1700, 2400), (-400, 2400)], GOKG, 255, 0)
    _poly(o, cam, [(-400, 700), (1700, 700), (1700, 2400), (-400, 2400)], GOKG2, 120, 0)
    for i, (x, y) in enumerate(((180, 260), (420, 160), (760, 300), (1020, 200), (1120, 420), (300, 480), (900, 120))):
        _circ(o, cam, (x, y), 5 + (i % 2) * 3, (240, 240, 255), 200)


def yer(o, cam, t, isik=0.0, loc=True, gs=True):
    """Yandan havalimanı: çim, pist, pist ışıkları, pist sonunda yön anteni, yanda süzülüş anteni."""
    _poly(o, cam, [(-400, PY), (1700, PY), (1700, 2400), (-400, 2400)], ZEMIN, 255, 0)
    _poly(o, cam, [(640, PY - 14), (1190, PY - 14), (1190, PY + 22), (640, PY + 22)], PIST, 255, 5)
    for x in range(680, 1160, 90): _line(o, cam, [(x, PY + 4), (x + 44, PY + 4)], BEYAZ, 6)
    if isik > 0:
        for x in range(650, 1190, 45): _circ(o, cam, (x, PY - 20), 9, ISIK, int(255 * isik))
    if gs:   # süzülüş anteni: pistin yanında, teker koyma yerinde
        _line(o, cam, [(TD[0], PY - 14), (TD[0], PY - 150)], KOYU, 14); _line(o, cam, [(TD[0], PY - 14), (TD[0], PY - 150)], GRI, 8)
        _poly(o, cam, [(TD[0] - 18, PY - 150), (TD[0] + 18, PY - 150), (TD[0] + 18, PY - 110), (TD[0] - 18, PY - 110)], GS, 255, 4)
    if loc:  # yön anteni dizisi: pistin öbür ucunda
        for i in range(6):
            x = 1205 + i * 22; _line(o, cam, [(x, PY - 14), (x, PY - 70)], KOYU, 10); _line(o, cam, [(x, PY - 14), (x, PY - 70)], LOC, 5)


def sis(o, cam, t, A=1.0, y0=900, y1=1600, n=16, x0=-200, x1=1500):
    if A <= .01: return
    for i in range(n):
        ph = i * 2.399
        x = x0 + ((i * 173 + t * 38 * (1 + (i % 3) * .3)) % (x1 - x0))
        y = y0 + (i * 97 % max(1, (y1 - y0)))
        r = 120 + (i * 53) % 110
        _circ(o, cam, (x, y + 15 * math.sin(t * .8 + ph)), r, SISR, int(115 * A))


def huzme(o, cam, t, A=1.0, nabiz=True, uzun=1500):
    """Süzülüş hüzmesi: teker koyma noktasından geriye yükselen rampa (kesikli sarı)."""
    if A <= .01: return
    ux, uy = -math.cos(EGIM), -math.sin(EGIM)
    bx, by = TD[0], TD[1] - 30
    w = 44
    nx, ny = -uy, ux
    pts = [(bx + nx * 6, by + ny * 6), (bx + ux * uzun + nx * w, by + uy * uzun + ny * w),
           (bx + ux * uzun - nx * w, by + uy * uzun - ny * w), (bx - nx * 6, by - ny * 6)]
    _poly(o, cam, pts, GS, int(70 * A), 0)
    n = 24; f = (t * 1.5) % 1 if nabiz else 0
    for i in range(n):
        u0, u1 = (i + f) / n, (i + f + .45) / n
        _line(o, cam, [(bx + ux * uzun * u0, by + uy * uzun * u0), (bx + ux * uzun * u1, by + uy * uzun * u1)], GS, 7, int(255 * A))


def rampa_nokta(d):
    """Rampada teker koyma noktasından d uzaklıktaki nokta (uçağın tekerleği)."""
    return TD[0] - math.cos(EGIM) * d, TD[1] - 30 - math.sin(EGIM) * d


def ucak(o, cam, x, y, s=1.0, ang=0.0, isik=True, t=0.0):
    """Yandan uçak: burun sağda. (x, y) gövde ortası; ang radyan (pozitif: burun aşağı)."""
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda pts: [(x + (px * ca - py * sa) * s, y + (px * sa + py * ca) * s) for px, py in pts]
    _poly(o, cam, P([(-250, -30), (-300, -150), (-250, -150), (-170, -34)]), KUYRUK, 255, 6)                       # dikey kuyruk
    _poly(o, cam, P([(-270, -10), (170, -40), (230, -34), (268, -10), (280, 10), (250, 36), (-230, 40), (-290, 10)]), GOVDE, 255, 6)
    _poly(o, cam, P([(-290, 4), (270, 4), (250, 36), (-230, 40)]), GOVDE2, 255, 0)
    _poly(o, cam, P([(200, -28), (240, -26), (258, -8), (214, -8)]), (70, 110, 160), 255, 4)                      # kokpit camı
    for k in range(9): _circ(o, cam, P([(-180 + k * 42, -12)])[0], 8 * 1, (90, 130, 180), 255)
    _poly(o, cam, P([(-40, 14), (60, 14), (-60, 80), (-110, 80)]), GOVDE2, 255, 5)                                # kanat
    _poly(o, cam, P([(-40, 40), (40, 40), (40, 66), (-40, 66)]), (150, 156, 172), 255, 5)                          # motor
    for px in (-20, 170):
        _line(o, cam, P([(px, 38), (px, 66)]), KOYU, 6); _circ(o, cam, P([(px, 70)])[0], 12, KOYU, 255)
    if isik and int(t * 2.5) % 2 == 0: _circ(o, cam, P([(275, 6)])[0], 14, ISIK, 255)


def ucak_ust(o, cam, x, y, s=1.0, ang=0.0):
    """Üstten uçak, burun yukarı (y azalır)."""
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda pts: [(x + (px * ca - py * sa) * s, y + (px * sa + py * ca) * s) for px, py in pts]
    _poly(o, cam, P([(0, -150), (22, -110), (24, 120), (0, 150), (-24, 120), (-22, -110)]), GOVDE, 255, 5)
    _poly(o, cam, P([(20, -10), (170, 40), (170, 64), (22, 40)]), GOVDE2, 255, 5)
    _poly(o, cam, P([(-20, -10), (-170, 40), (-170, 64), (-22, 40)]), GOVDE2, 255, 5)
    _poly(o, cam, P([(18, 100), (70, 130), (70, 142), (18, 132)]), KUYRUK, 255, 4)
    _poly(o, cam, P([(-18, 100), (-70, 130), (-70, 142), (-18, 132)]), KUYRUK, 255, 4)
    _poly(o, cam, P([(-10, -130), (10, -130), (12, -112), (-12, -112)]), (70, 110, 160), 255, 3)


def ust_gorunus(o, cam, t, px, pang=0.0, yaz=True):
    """Üstten pist; yön anteni pistin üst (öbür) ucunda, sol/sağ hüzme yelpazesi."""
    _poly(o, cam, [(-400, -400), (1700, -400), (1700, 2400), (-400, 2400)], (70, 120, 80), 255, 0)
    _poly(o, cam, [(540, 220), (740, 220), (740, 1100), (540, 1100)], PIST, 255, 6)
    for y in range(260, 1080, 90): _line(o, cam, [(640, y), (640, y + 44)], BEYAZ, 8)
    AX, AY = 640, 180
    for i in range(7): _line(o, cam, [(560 + i * 27, AY - 16), (560 + i * 27, AY + 16)], LOC, 9)
    _poly(o, cam, [(550, AY - 24), (730, AY - 24), (730, AY - 14), (550, AY - 14)], KOYU, 255, 0)
    # yelpaze: sol yarı mavi, sağ yarı sarı, aşağı doğru açılır
    L = 1900; a = math.radians(9)
    _poly(o, cam, [(AX, AY), (AX - L * math.sin(a), AY + L), (AX, AY + L)], LOC, 80, 0)
    _poly(o, cam, [(AX, AY), (AX, AY + L), (AX + L * math.sin(a), AY + L)], GS, 80, 0)
    f = (t * 1.2) % 1
    for k in range(5):
        d = (k + f) / 5 * L
        _line(o, cam, [(AX - d * math.sin(a), AY + d), (AX, AY + d)], LOC, 8, 200)
        _line(o, cam, [(AX, AY + d), (AX + d * math.sin(a), AY + d)], GS, 8, 200)
    _line(o, cam, [(AX, AY), (AX, AY + L)], BEYAZ, 5, 180)
    ucak_ust(o, cam, px, 1560, .95, pang)


def gosterge(o, cam, cx, cy, R, dx=0.0, dy=0.0, A=255, dik=1.0, yat=1.0):
    """ILS göstergesi: yuvarlak kadran, dikey (yön) ve yatay (süzülüş) ibre. dx, dy -1..1 sapma."""
    _circ(o, cam, (cx, cy), R + 30, KOYU, A)
    _circ(o, cam, (cx, cy), R + 14, (90, 94, 110), A)
    _circ(o, cam, (cx, cy), R, (20, 24, 34), A)
    for k in (-2, -1, 1, 2):
        _circ(o, cam, (cx + k * R * .32, cy), 9, BEYAZ, A); _circ(o, cam, (cx, cy + k * R * .32), 9, BEYAZ, A)
    _circ(o, cam, (cx, cy), R * .1, (20, 24, 34), A, 4)
    _line(o, cam, [(cx - R * .12, cy), (cx + R * .12, cy)], SARI, 6, A)
    if dik > 0:
        x = cx + dx * R * .64
        _line(o, cam, [(x, cy - R * .85), (x, cy + R * .85)], LOC, 16, int(A * dik))
    if yat > 0:
        y = cy + dy * R * .64
        _line(o, cam, [(cx - R * .85, y), (cx + R * .85, y)], GS, 16, int(A * yat))


def kokpit(o, cam, t, sil=0.0):
    """İçeriden kokpit: iki ön cam, dışarısı bembeyaz sis, altta gösterge paneli."""
    _poly(o, cam, [(-400, -400), (1700, -400), (1700, 2400), (-400, 2400)], (60, 64, 80), 255, 0)
    for xs in ((150, 620), (660, 1130)):
        a, b = xs
        pts = [(a + 30, 420), (b - 30, 420), (b, 1000), (a, 1000)]
        _poly(o, cam, pts, (226, 230, 238), 255, 14)
        for i in range(5):
            cx = a + 60 + ((i * 97 + t * 60) % (b - a - 120)); cy = 520 + i * 95
            _circ(o, cam, (cx, cy), 80 + i * 12, (250, 250, 252), 150)
    if sil > 0:   # Emre camı koluyla silmeye çalışır: silinen yer yine beyaz
        _line(o, cam, [(300, 700), (460, 640), (300, 760), (470, 700)][:2 + int(2 * sil)], (210, 214, 224), 30, 200)
    _poly(o, cam, [(-400, 1000), (1700, 1000), (1700, 2400), (-400, 2400)], (44, 46, 58), 255, 8)
    _poly(o, cam, [(90, 1040), (1190, 1040), (1150, 1320), (130, 1320)], (70, 74, 90), 255, 6)
    for i, x in enumerate((230, 400, 880, 1050)):
        _circ(o, cam, (x, 1160), 60, (20, 24, 34), 255, 8)
        _line(o, cam, [(x, 1160), (x + 40 * math.cos(t + i), 1160 - 40 * math.sin(t * 1.3 + i))], BEYAZ, 6)
    _poly(o, cam, [(560, 1080), (720, 1080), (720, 1240), (560, 1240)], (20, 24, 34), 255, 6)
    for k in range(4): _line(o, cam, [(580, 1110 + k * 34), (700, 1110 + k * 34)], (90, 210, 120), 6, 200)


def merdiven_isik(o, cam, t, A=1.0):
    """merdiven-gece zeminindeki tırabzanı sarı parlatır (el izi yolu)."""
    if A <= .01: return
    pts = [(1610, 1000), (2620, 250)]
    _line(o, cam, pts, SARI, 30, int(120 * A)); _line(o, cam, pts, (255, 240, 170), 12, int(255 * A))


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    PL = []
    yuk = lambda t, t0, t1: ease(min(1, max(0, (t - t0) / max(t1 - t0, .1))))
    D0 = 500   # kancada uçağın rampa üzerindeki uzaklığı

    def yan_sahne(o, t, cam, d, isik=0.0, sisA=1.0, hA=0.0, loc=True, gs=True, ang=None, sA=.8):
        gok(o, cam); yer(o, cam, t, isik, loc, gs); huzme(o, cam, t, hA)
        x, y = rampa_nokta(d)
        a = EGIM if ang is None else ang
        ucak(o, cam, x + 20 * math.cos(a), y - 78 * sA, sA, a, t=t)
        sis(o, cam, t, sisA, 1300, 1480)

    # 0) KANCA: sisin içine alçalan uçak; pist sisin altında kaybolmuş, rampa hafifçe parlıyor
    PL.append(Plan(c[0], c[1], BOS, [(0, 470, 1130, 1.2), (1.6, 500, 1150, 1.3), (c[1], 500, 1150, 1.32)],
        efektler=[lambda o, t, cam: yan_sahne(o, t, cam, D0 - 90 * yuk(t, 0, c[1]), hA=.45 + .3 * yuk(t, .4, 1.2)),
                  lambda o, t, cam: ef_etiket(o, t, 1.6, c[1] + .1, (560, 1560), 'pist nerede?', cam, KOYU, 56)]))

    # 1) Kokpitteyiz: cam bembeyaz, Emre camı silmeye çalışır (komik an)
    t_sil = W('bembeyaz') - .3
    PL.append(Plan(c[1], c[2], BOS, [(c[1], 640, 1000, 1.0), (c[2], 640, 980, 1.06)],
        efektler=[lambda o, t, cam: kokpit(o, cam, t, sil=yuk(t, t_sil, t_sil + .6)),
                  lambda o, t, cam: kisi(o, cam, 'emre', 'saskin' if t < t_sil + .5 else 'kasin', 330, 1600, 760, t),
                  lambda o, t, cam: ef_etiket(o, t, t_sil + .2, c[2] + .1, (890, 720), 'bembeyaz', cam, KOYU, 60)]))

    # 2) Pist ışıkları yanar, sis onları yutar (komik an 2: ışık azalır)
    t_is, t_yut = W('ışıklarını') - .2, W('yutuyor') - .4
    PL.append(Plan(c[2], c[3], BOS, [(c[2], 920, 1250, 1.5), (c[3], 920, 1260, 1.6)],
        efektler=[lambda o, t, cam: yan_sahne(o, t, cam, 1400, isik=yuk(t, t_is, t_is + .3) * (1 - .85 * yuk(t, t_yut, t_yut + .5)),
                                              sisA=.25 + .9 * yuk(t, t_yut - .4, t_yut + .3)),
                  lambda o, t, cam: ef_etiket(o, t, t_yut + .2, c[3] + .1, (920, 1060), 'görünmüyor', cam, KIRMIZI, 56)]))

    # 3) İşin sırrı: iki anten iki hüzme yayar
    t_iki = W('iki') - .1
    PL.append(Plan(c[3], c[4], BOS, [(c[3], 760, 1180, 1.2), (c[4], 760, 1170, 1.25)],
        efektler=[lambda o, t, cam: yan_sahne(o, t, cam, 2600, sisA=.35, hA=yuk(t, t_iki, t_iki + .3)),
                  lambda o, t, cam: [(_circ(o, cam, (1260, PY - 70), 40 + 90 * ((t * 1.4 + k / 3) % 1), LOC, int(200 * (1 - (t * 1.4 + k / 3) % 1) * yuk(t, t_iki, t_iki + .2)), 0)) for k in range(3)],
                  lambda o, t, cam: ef_etiket(o, t, W('radyo') - .1, c[4] + .1, (760, 880), '2 radyo hüzmesi', cam, KOYU, 58)]))

    # 4) Yön anteni: üstten, uçak sola-sağa kayar, merkeze döner
    t4 = c[4] + .5
    def px4(t):
        if t < W('sağa') - .1: return 640
        if t < W('sola') - .1: return 640 + 90 * yuk(t, W('sağa') - .3, W('sağa') + .2)
        return 640 + 90 - 180 * yuk(t, W('sola') - .3, W('sola') + .2) + 90 * yuk(t, W('kaydığını'), c[5] - .2)
    PL.append(Plan(c[4], c[5], BOS, [(c[4], 640, 900, 1.0), (c[5], 640, 920, 1.05)],
        efektler=[lambda o, t, cam: ust_gorunus(o, cam, t, px4(t)),
                  lambda o, t, cam: ef_etiket(o, t, W('sola') - .1, c[5] + .1, (420, 1300), 'sol', cam, (40, 120, 200), 56),
                  lambda o, t, cam: ef_etiket(o, t, W('sağa') - .1, c[5] + .1, (860, 1300), 'sağ', cam, (200, 150, 20), 56),
                  lambda o, t, cam: ef_etiket(o, t, c[4] + .2, c[5] + .1, (640, 90), 'yön anteni', cam, KOYU, 52)]))

    # 5) Süzülüş anteni: 3 derecelik rampa
    t5 = W('üç') - .2
    PL.append(Plan(c[5], c[6], BOS, [(c[5], 640, 1180, 1.2), (c[6], 640, 1170, 1.25)],
        efektler=[lambda o, t, cam: yan_sahne(o, t, cam, 2600, sisA=.2, hA=yuk(t, c[5] + .3, c[5] + .8), loc=False),
                  lambda o, t, cam: ef_vurgu(o, t, c[5] + .1, t5, (TD[0] - 60, PY - 180, TD[0] + 60, PY - 80), cam),
                  lambda o, t, cam: ef_etiket(o, t, t5 + .1, c[6] + .1, (560, 960), '3° iniş rampası', cam, (200, 150, 20), 56)]))

    # 6) Gösterge: dikey ve yatay ibre belirir
    td, ty = W('dikey') - .2, W('yatay') - .2
    PL.append(Plan(c[6], c[7], BOS, [(c[6], 640, 950, 1.0), (c[7], 640, 950, 1.08)],
        efektler=[lambda o, t, cam: _poly(o, cam, [(-400, -400), (1700, -400), (1700, 2400), (-400, 2400)], (50, 54, 68), 255, 0),
                  lambda o, t, cam: gosterge(o, cam, 640, 950, 330, dx=.5 - .5 * yuk(t, ty, c[7]), dy=-.5 + .5 * yuk(t, ty, c[7]),
                                             dik=yuk(t, td, td + .25), yat=yuk(t, ty, ty + .25)),
                  lambda o, t, cam: ef_etiket(o, t, td + .1, c[7] + .1, (640, 480), 'dikey: sağ-sol', cam, (40, 120, 200), 52),
                  lambda o, t, cam: ef_etiket(o, t, ty + .1, c[7] + .1, (640, 1420), 'yatay: yükseklik', cam, (200, 150, 20), 52)]))

    # 7) İbreler ortada, uçak rampadan kayar (gösterge köşede)
    def ef7(o, t, cam):
        d = 720 - 420 * yuk(t, c[7], c[8])
        yan_sahne(o, t, cam, d, sisA=.55, hA=.9, loc=False)
    PL.append(Plan(c[7], c[8], BOS, [(c[7], 540, 1120, 1.2), (c[8], 560, 1140, 1.25)],
        efektler=[ef7,
                  lambda o, t, cam: gosterge(o, cam, 780, 640, 140, 0, 0),
                  lambda o, t, cam: ef_etiket(o, t, W('ortada') - .1, c[8] + .1, (780, 850), 'ikisi ortada', cam, YESIL, 50)]))

    # 8) Tıpkı: karanlık merdivende tırabzana tutunup inmek
    t8 = W('tırabzana') - .2
    def y8(t): return yuk(t, c[8], c[9])
    PL.append(Plan(c[8], c[9], MERD, [(c[8], 2080, 900, 1.15), (c[9], 2040, 940, 1.2)], karart=.35,
        efektler=[lambda o, t, cam: merdiven_isik(o, cam, t, yuk(t, t8, t8 + .3)),
                  lambda o, t, cam: kisi(o, cam, 'emre', 'dur', 2230 - 260 * y8(t), 1050 + 190 * y8(t), 520, t, kar=.3),
                  lambda o, t, cam: ef_etiket(o, t, t8 + .2, c[9] + .1, (2080, 420), 'tırabzan = hüzme', cam, (200, 150, 20), 54)]))

    # 9) Otomatik iniş: tekerlekler sisli piste değer
    t_ot = W('oturtur') - .3
    def ef9(o, t, cam):
        d = max(0, 420 * (1 - yuk(t, c[9], t_ot + .1)))
        ang = EGIM * min(1, d / 200) if d > 0 else 0
        if d <= 0:
            gok(o, cam); yer(o, cam, t, 0, True, True)
            x = TD[0] + 20 + 260 * yuk(t, t_ot + .1, son); ucak(o, cam, x, PY - 14 - 70 * .8, .8, 0, t=t)
            sis(o, cam, t, .6, 1300, 1480)
        else:
            yan_sahne(o, t, cam, d, sisA=.6, hA=.7, ang=ang)
    PL.append(Plan(c[9], c[10], BOS, [(c[9], 560, 1180, 1.3), (c[10], 720, 1220, 1.35)],
        efektler=[ef9, lambda o, t, cam: ef_etiket(o, t, W('otomatik') - .1, c[10] + .1, (640, 880), 'otomatik iniş', cam, KOYU, 56)]))

    # 10) DÖNGÜ: kanca kadrajı, rampa parlar, "duyuyor"
    t10 = W('duyuyor') - .3
    PL.append(Plan(c[10], son, BOS, [(c[10], 470, 1130, 1.2), (c[10] + 1.6, 500, 1150, 1.3), (son, 500, 1150, 1.32)],
        efektler=[lambda o, t, cam: yan_sahne(o, t, cam, D0 - 90 * yuk(t, c[10], son), hA=.45 + .55 * yuk(t, t10, t10 + .3)),
                  lambda o, t, cam: ef_etiket(o, t, c[10] + .4, t10, (560, 1560), 'pist nerede?', cam, KOYU, 56),
                  lambda o, t, cam: ef_etiket(o, t, t10, son + 1, (600, 1560), 'uçak duyuyor', cam, (200, 150, 20), 60)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:11]]
    cues.append({'t': round(t_ot + .1, 3), 'type': 'boom'})
    return {
        'planlar': PL,
        'sure': son,
        'kapak': {'ust': 'pilot bu siste', 'dev': 'pisti', 'alt': 'hiç görmüyor', 'until': 1.5, 'y': .15},
        'sarsinti': [(t_ot + .1, 7)],
        'kartlar': [(W('gelişmiş') - .1, c[10] - .1, 'Kaynak: FAA, aletli iniş sistemi (ILS)', 'yön + süzülüş hüzmesi, yaklaşık 3°', .45)],
        'altyazi_y': .71,
        'cues': cues,
    }
