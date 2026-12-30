# Heyecanlanınca midende neden kelebekler uçuşur? (30 Aralık 2026, 19:00) : çizgi stili, kalıp A (herkesin derdi).
# Zeminler: studyo (sahne), termal-govde (beden), beyaz (kodla mide kesiti ve fabrika); kişi: emre (saskin, titre, tutuyor, irkil, dur).
# Mide, bağırsak, kelebekler, kalp, adrenalin damlaları, sinir yolu, alarm lambası ve fabrika kodla çizilir. Tavsiye yok.
import math, os
import numpy as np, cv2
from motor import Plan, _fade, ease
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


def _lerp(a, b, u): return tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(3))
STUDYO, GOVDE, BOS = 'studyo.png', 'termal-govde.png', 'beyaz.png'
PEMBE, PEMBE2, DAMAR, TURUNCU = (240, 150, 150), (206, 104, 112), (200, 40, 50), (255, 150, 50)
from yardimci import ef_yol_akis


def kx(cam, dx=800):
    return lambda P: cam(np.asarray(P, np.float32) + np.array([dx, 0], np.float32))


def ok(o, cam, p0, p1, renk, kal=16, A=1.0):
    if A <= .01: return
    x0, y0 = p0; x1, y1 = p1; a = math.atan2(y1 - y0, x1 - x0); L = 2.4 * kal
    uc = [(x1, y1), (x1 - L * math.cos(a - .5), y1 - L * math.sin(a - .5)), (x1 - L * math.cos(a + .5), y1 - L * math.sin(a + .5))]
    _line(o, cam, [p0, p1], KOYU, kal + 10, int(255 * A)); _line(o, cam, [p0, p1], renk, kal, int(255 * A))
    _poly(o, cam, uc, renk, int(255 * A), 5)


def kelebek(o, cam, x, y, s, t, renk=(255, 170, 60), A=1.0):
    if A <= .01: return
    k = .35 + .65 * abs(math.sin(t * 14 + x * .01))
    for sx in (-1, 1):
        _poly(o, cam, [(x, y), (x + sx * 60 * s * k, y - 55 * s), (x + sx * 70 * s * k, y + 5 * s)], renk, int(255 * A), 5)
        _poly(o, cam, [(x, y + 4 * s), (x + sx * 45 * s * k, y + 15 * s), (x + sx * 30 * s * k, y + 50 * s)], SARI, int(255 * A), 5)
    _line(o, cam, [(x, y - 20 * s), (x, y + 35 * s)], KOYU, 10 * s, int(255 * A))


def kelebekler(o, cam, cx, cy, R, t, n=4, s=.8, A=1.0):
    for i in range(n):
        a = t * (1.6 + .3 * i) + i * 2.1
        kelebek(o, cam, cx + R * math.cos(a), cy + .6 * R * math.sin(a * 1.3), s, t + i, A=A)


def mide(o, cam, x, y, s, renk=PEMBE, A=255):
    """J biçimli mide, (x, y) merkez, s ölçek (yaklaşık 300*s boy)."""
    P = []
    for k in range(25):
        a = math.pi * (.15 + 1.7 * k / 24)
        P.append((x + 130 * s * math.cos(a) * (1 + .25 * math.sin(a)), y + 150 * s * math.sin(a)))
    P += [(x + 60 * s, y - 120 * s), (x + 120 * s, y - 210 * s), (x + 170 * s, y - 190 * s), (x + 120 * s, y - 90 * s)]
    _poly(o, cam, P, renk, A, 7)
    _line(o, cam, [(x - 70 * s, y - 40 * s), (x - 20 * s, y + 20 * s), (x + 40 * s, y + 40 * s)], PEMBE2, 6, A)


def bagirsak(o, cam, x, y, w, t, genlik=1.0, A=255):
    """Kıvrımlı bağırsak; genlik 0-1 kasılma dalgası."""
    pts = []
    for k in range(60):
        u = k / 59
        yy = y + u * 300
        pts.append((x + w * .5 * math.sin(u * math.pi * 3) + 18 * genlik * math.sin(u * 30 - t * 9), yy))
    _line(o, cam, pts, KOYU, 74, A); _line(o, cam, pts, (236, 170, 140), 60, A)


def kalp(o, cam, x, y, s, t, hiz=1.0):
    k = s * (1 + .12 * max(0, math.sin(t * 7 * hiz)) ** 4)
    _circ(o, cam, (x - 34 * k, y - 20 * k), 40 * k, DAMAR, 255, 5)
    _circ(o, cam, (x + 34 * k, y - 20 * k), 40 * k, DAMAR, 255, 5)
    _poly(o, cam, [(x - 72 * k, y - 8 * k), (x + 72 * k, y - 8 * k), (x, y + 80 * k)], DAMAR, 255, 5)
    _circ(o, cam, (x - 34 * k, y - 20 * k), 36 * k, DAMAR, 255, 0); _circ(o, cam, (x + 34 * k, y - 20 * k), 36 * k, DAMAR, 255, 0)


def alarm(o, cam, x, y, s, t, A=1.0):
    """Döner tepe lambası."""
    if A <= .01: return
    yan = .5 + .5 * math.sin(t * 12)
    if yan > .4: _circ(o, cam, (x, y - 40 * s), 120 * s, (255, 60, 50), int(110 * yan * A))
    _poly(o, cam, [(x - 70 * s, y), (x + 70 * s, y), (x + 70 * s, y + 30 * s), (x - 70 * s, y + 30 * s)], (80, 84, 96), int(255 * A), 5)
    _poly(o, cam, [(x - 50 * s, y), (x + 50 * s, y), (x + 45 * s, y - 80 * s), (x - 45 * s, y - 80 * s)], _lerp((180, 40, 40), (255, 80, 60), yan), int(255 * A), 5)


def damla(o, cam, x, y, s, A=255):
    _circ(o, cam, (x, y), 20 * s, SARI, A, 4)
    _poly(o, cam, [(x - 18 * s, y - 6 * s), (x + 18 * s, y - 6 * s), (x, y - 44 * s)], SARI, A, 4)
    _circ(o, cam, (x, y), 16 * s, SARI, A, 0)


def fabrika(o, cam, t, dur=0.0, kac=0.0):
    """Fabrika içi: duvar, bant, kutular; dur 0-1 bantların durması, kac 0-1 kapıya koşma."""
    _poly(o, cam, [(-200, -200), (1480, -200), (1480, 1350), (-200, 1350)], (196, 206, 214), 255, 0)
    for k in range(6): _line(o, cam, [(-200, 200 + k * 200), (1480, 200 + k * 200)], (176, 186, 196), 6)
    _poly(o, cam, [(-200, 1350), (1480, 1350), (1480, 2300), (-200, 2300)], (120, 126, 138), 255, 6)
    _poly(o, cam, [(1000, 820), (1220, 820), (1220, 1350), (1000, 1350)], (150, 104, 70), 255, 7)
    _poly(o, cam, [(1030, 700), (1190, 700), (1190, 790), (1030, 790)], (60, 170, 90), 255, 5)
    _poly(o, cam, [(1070, 715), (1150, 715), (1150, 775), (1070, 775)], BEYAZ, 255, 0)
    ok(o, cam, (1080, 745), (1145, 745), (60, 170, 90), 8)
    _poly(o, cam, [(60, 1180), (900, 1180), (900, 1230), (60, 1230)], (70, 74, 86), 255, 6)
    for k in range(7): _circ(o, cam, (100 + k * 130, 1205), 22, (150, 154, 166), 255, 4)
    for k in range(5): _line(o, cam, [(120 + k * 190, 1230), (120 + k * 190, 1350)], (70, 74, 86), 14)
    kay = (t * 160) * (1 - dur) + 0
    for k in range(4):
        bx = 60 + ((k * 230 + kay) % 840)
        _poly(o, cam, [(bx, 1080), (bx + 110, 1080), (bx + 110, 1180), (bx, 1180)], (210, 160, 100), 255, 6)
        _line(o, cam, [(bx + 55, 1080), (bx + 55, 1180)], (170, 120, 70), 5)
    alarm(o, cam, 640, 300, 1.4, t, dur)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    PL = []
    yuk = lambda t, t0, t1: ease(min(1, max(0, (t - t0) / max(t1 - t0, .1))))
    EX, EY, EH = 900, 1560, 900
    KAR = (EX + 10, EY - EH * .48)

    def sahne(o, t, cam, poz='saskin', kel=1.0, al=0.0):
        kisi(o, cam, 'emre', poz, EX, EY, EH, t)
        kelebekler(o, cam, KAR[0], KAR[1], 175, t, 4, 1.0, kel)
        alarm(o, cam, KAR[0], KAR[1] + 30, .9, t, al)

    # 0) KANCA: sahnede mikrofon, Emre'nin karnının çevresinde kelebekler
    PL.append(Plan(c[0], c[1], STUDYO, [(0, 800, 860, 1.35), (1.4, 780, 870, 1.25), (c[1], 780, 870, 1.23)],
        efektler=[lambda o, t, cam: sahne(o, t, cam)]))

    # 1) Sahneye çıkmadan önce: Emre titrer, geniş plan
    PL.append(Plan(c[1], c[2], STUDYO, [(c[1], 700, 1000, 1.1), (c[2], 720, 1020, 1.22)],
        efektler=[lambda o, t, cam: sahne(o, t, cam, 'titre', yuk(t, W('kıpırtı') - .4, W('kıpırtı'))),
                  lambda o, t, cam: ef_etiket(o, t, W('Sahneye') - .1, c[2] + .1, (640, 300), 'sahne', cam, KOYU, 56)]))

    # 2) Kelebek yok: mide kesiti, kelebeklerin üstü çizilir
    t_yo = W('yok') - .3
    def ef2(o, t, cam):
        _poly(o, cam, [(-200, -200), (1480, -200), (1480, 2300), (-200, 2300)], (250, 226, 210), 255, 0)
        mide(o, cam, 640, 980, 2.2)
        kel = 1 - yuk(t, t_yo + .5, t_yo + .9)
        kelebekler(o, cam, 640, 960, 160, t, 3, 1.0, kel)
        a = yuk(t, t_yo, t_yo + .25) * kel
        _line(o, cam, [(380, 700), (900, 1220)], KIRMIZI, 26, int(255 * a)); _line(o, cam, [(900, 700), (380, 1220)], KIRMIZI, 26, int(255 * a))
    PL.append(Plan(c[2], c[3], BOS, [(c[2], 640, 1000, 1.05), (c[3], 640, 1000, 1.14)],
        efektler=[ef2,
                  lambda o, t, cam: ef_etiket(o, t, t_yo + .1, c[3] + .1, (640, 450), 'kelebek yok', cam, KIRMIZI, 60),
                  lambda o, t, cam: ef_etiket(o, t, W('değişiyor') - .4, c[3] + .1, (640, 1560), 'ama bir şey değişiyor', cam, KOYU, 52)]))

    # 3) Beyin alarm verir, kana adrenalin karışır: gövdede başta alarm, aşağı akan sarı damlalar
    t_ad = W('adrenalin') - .5
    def ef3(o, t, cam):
        cam = kx(cam)
        alarm(o, cam, 640, 150, 1.1, t, yuk(t, W('alarm') - .3, W('alarm')))
        u = yuk(t, t_ad, t_ad + .4)
        for i in range(6):
            yy = 560 + ((t - t_ad) * 260 + i * 140) % 900
            damla(o, cam, 600 + (i % 2) * 80, yy, 1.1, int(255 * u))
    PL.append(Plan(c[3], c[4], GOVDE, [(c[3], 1440, 900, 1.05), (c[4], 1440, 860, 1.12)],
        efektler=[ef3,
                  lambda o, t, cam: ef_etiket(o, t, W('alarm') - .1, c[4] + .1, (960, 220), 'alarm', kx(cam), KIRMIZI, 56),
                  lambda o, t, cam: ef_etiket(o, t, t_ad + .4, c[4] + .1, (960, 900), 'adrenalin', kx(cam), (200, 150, 20), 56)]))

    # 4) Kaçmaya ya da savaşmaya hazırlanır: Emre itme duruşunda, iki ok
    def ef4(o, t, cam):
        kisi(o, cam, 'emre', 'tutuyor' if t > W('savaşmaya') - .3 else 'irkil', EX, EY, EH, t)
    PL.append(Plan(c[4], c[5], STUDYO, [(c[4], 760, 1060, 1.3), (c[5], 760, 1060, 1.4)],
        efektler=[ef4,
                  lambda o, t, cam: ef_etiket(o, t, W('kaçmaya') - .2, c[5] + .1, (420, 1000), 'kaç', cam, MAVI, 64),
                  lambda o, t, cam: ef_etiket(o, t, W('savaşmaya') - .2, c[5] + .1, (1040, 560), 'savaş', cam, KIRMIZI, 64)]))

    # 5) Kalp hızlanır, kan kaslara koşar, sindirim bekler: gövdede kalp, bacak ve kollara oklar, gri mide
    t_ka = W('kaslara') - .4
    def ef5(o, t, cam):
        cam = kx(cam)
        kalp(o, cam, 670, 520, 1.0, t, 1 + yuk(t, W('Kalp'), W('Kalp') + .4) * 1.6)
        u = yuk(t, t_ka, t_ka + .5)
        for p1 in ((560, 1600), (720, 1600), (250, 1000), (1030, 1000)): ok(o, cam, (670, 620), p1, DAMAR, 18, u)
        mide(o, cam, 640, 760, .5, _lerp(PEMBE, (170, 170, 176), yuk(t, W('sindirim') - .2, W('sindirim') + .3)))
    PL.append(Plan(c[5], c[6], GOVDE, [(c[5], 1440, 960, 1.0), (c[6], 1440, 960, 1.04)],
        efektler=[ef5,
                  lambda o, t, cam: ef_etiket(o, t, t_ka + .4, c[6] + .1, (640, 1700), 'kan kaslara', kx(cam), DAMAR, 56),
                  lambda o, t, cam: ef_etiket(o, t, W('sindirim') - .1, c[6] + .1, (1000, 760), 'sindirim: bekle', kx(cam), KOYU, 46)]))

    # 6) Mideye giden kan azalır, bağırsak kasılması aksar: mide ve bağırsak kesiti, damar incelir
    t_az, t_ak = W('azalır') - .4, W('aksar') - .5
    def ef6(o, t, cam):
        _poly(o, cam, [(-200, -200), (1480, -200), (1480, 2300), (-200, 2300)], (250, 226, 210), 255, 0)
        inc = 1 - .7 * yuk(t, t_az, t_az + .6)
        _line(o, cam, [(120, 300), (330, 600), (470, 760)], KOYU, 40 * inc + 10); _line(o, cam, [(120, 300), (330, 600), (470, 760)], DAMAR, 40 * inc)
        n = 2 if inc < .6 else 6
        ef_yol_akis(o, t, c[6], c[7] + .1, [(120, 300), (330, 600), (470, 760)], cam, n=n, hiz=.9 * inc + .2, renk=(255, 120, 120), r=12)
        mide(o, cam, 640, 760, 1.5)
        bagirsak(o, cam, 640, 1100, 380, t, 1 - yuk(t, t_ak, t_ak + .6))
    PL.append(Plan(c[6], c[7], BOS, [(c[6], 640, 1000, 1.08), (c[7], 640, 1060, 1.16)],
        efektler=[ef6,
                  lambda o, t, cam: ef_etiket(o, t, t_az + .3, c[7] + .1, (380, 860), 'kan azalır', cam, DAMAR, 52),
                  lambda o, t, cam: ef_etiket(o, t, t_ak + .3, c[7] + .1, (980, 1520), 'kasılma aksar', cam, KOYU, 52)]))

    # 7) Midenin sinirleri beyne bildirir: gövdede mideden başa akan sarı sinyal
    t_bi = W('sinirleri') - .4
    yol = [(640, 760), (650, 560), (640, 380), (640, 170)]
    def ef7(o, t, cam):
        cam = kx(cam)
        mide(o, cam, 640, 760, .5)
        _line(o, cam, yol, KOYU, 22); _line(o, cam, yol, SARI, 12)
        ef_yol_akis(o, t, t_bi, c[8] + .1, yol, cam, n=4, hiz=.8, renk=SARI, r=20)
    PL.append(Plan(c[7], c[8], GOVDE, [(c[7], 1440, 700, 1.35), (c[8], 1440, 560, 1.45)],
        efektler=[ef7,
                  lambda o, t, cam: ef_etiket(o, t, t_bi + .3, c[8] + .1, (800, 860), 'mide sinirleri', kx(cam), (200, 150, 20), 48),
                  lambda o, t, cam: ef_etiket(o, t, W('beyne') - .2, c[8] + .1, (900, 200), 'beyne haber', kx(cam), KOYU, 48)]))

    # 8) Kelebek dediğin kıpırtı büyük ihtimalle bu haber: sinyaller kelebeğe dönüşür
    t_ha = W('haber') - .6
    def ef8(o, t, cam):
        _poly(o, cam, [(-200, -200), (1480, -200), (1480, 2300), (-200, 2300)], (250, 226, 210), 255, 0)
        mide(o, cam, 640, 1040, 2.0)
        u = yuk(t, W('kelebek') - .3, W('kelebek') + .5)
        for i in range(4):
            yy = 1300 - ((t - c[8]) * 300 + i * 160) % 900
            _circ(o, cam, (560 + (i % 2) * 160, yy), 22, SARI, int(255 * (1 - u)), 5)
        kelebekler(o, cam, 640, 900, 220, t, 4, .9, u)
    PL.append(Plan(c[8], c[9], BOS, [(c[8], 640, 1000, 1.1), (c[9], 640, 980, 1.18)],
        efektler=[ef8, lambda o, t, cam: ef_etiket(o, t, t_ha, c[9] + .1, (640, 450), 'kelebek = sinyal', cam, KOYU, 56)]))

    # 9) KIRILMA (komik an): fabrikada alarm, bantlar durur, Emre kapıya koşar
    t_al = W('alarm', 2) - .3
    t_ko = W('koşar', 2) - .6
    def ef9(o, t, cam):
        fabrika(o, cam, t, yuk(t, t_al, t_al + .3))
        u = yuk(t, t_ko, t_ko + .7)
        kisi(o, cam, 'emre', 'irkil' if t > t_al else 'dur', 420 + 560 * u, 1720, 820, t)
    PL.append(Plan(c[9], c[10], BOS, [(c[9], 640, 960, 1.04), (c[10], 700, 980, 1.1)],
        efektler=[ef9,
                  lambda o, t, cam: ef_etiket(o, t, W('bantları') - .2, c[10] + .1, (480, 960), 'bant durdu', cam, KOYU, 52),
                  lambda o, t, cam: ef_etiket(o, t, W('fabrika') - .2, c[10] + .1, (640, 520), 'fabrika = vücut', cam, KIRMIZI, 52)]))

    # 10) DÖNGÜ: kanca kadrajı; kelebeklerin yerinde alarm lambası
    t_so = W('alarm', 3) - .4
    PL.append(Plan(c[10], son, STUDYO, [(c[10], 780, 870, 1.23), (son, 800, 860, 1.3)],
        efektler=[lambda o, t, cam: sahne(o, t, cam, 'saskin', 1 - yuk(t, t_so - .2, t_so + .2), yuk(t, t_so, t_so + .3))]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:11]]
    cues.append({'t': round(t_al + .1, 3), 'type': 'boom'})
    return {
        'planlar': PL,
        'sure': son,
        'kapak': {'ust': 'heyecanlanınca midedeki', 'dev': 'kelebekler', 'alt': 'aslında ne?', 'until': 1.4, 'y': .15},
        'sarsinti': [(t_al + .1, 8)],
        'kartlar': [(W('kaslara') + .3, c[7] - .1, 'Kaynak: Harvard Health', 'stres tepkisi: kan kaslara yönelir', .5)],
        'altyazi_y': .71,
        'cues': cues,
    }
