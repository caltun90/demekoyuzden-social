# LED ampul neden eski ampul kadar ısınmaz? (29 Aralık 2026, 12:00) : çizgi stili, kalıp B (gündelik mühendislik).
# Zeminler kadrodan: termos-zemin, goz-kesit-zemin, oturma-odasi, film-zemin; kişi: emre (yandi, uzanir, serin).
# Eski ampul, LED ampul, kesitleri, ısı dalgaları, ışık okları, lokanta kesiti kodla çizilir. Marka yok.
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




def _lerp(a, b, u): return tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(3))


def dalga(o, cam, x, y, h, t, A=1.0, n=3, ara=55, renk=(240, 84, 48), kal=12):
    """Yukarı yükselen ısı dalgaları: (x, y) alt orta, h yükseklik."""
    if A <= 0.01: return
    for i in range(n):
        xx = x + (i - (n - 1) / 2) * ara
        pts = [(xx + 14 * math.sin(k * .5 + t * 6 + i), y - k * h / 16) for k in range(17)]
        _line(o, cam, pts, renk, kal, int(220 * A))


def ampul_eski(o, cam, x, y, s, kiz=0.0, t=0.0):
    """Akkor ampul: (x, y) camın merkezi, s ölçek (cam yarıçapı 100*s). kiz 0-1 telin kızgınlığı."""
    R = 100 * s
    if kiz > 0:
        for rr, a in ((2.0, .18), (1.5, .28), (1.15, .35)): _circ(o, cam, (x, y), R * rr, (255, 190, 80), int(255 * a * kiz))
    _poly(o, cam, [(x - .55 * R, y + .72 * R), (x + .55 * R, y + .72 * R), (x + .42 * R, y + 1.35 * R), (x - .42 * R, y + 1.35 * R)], CAM, 190, 6)
    _circ(o, cam, (x, y), R, CAM, 190, 6)
    if kiz > 0: _circ(o, cam, (x, y), R * .97, (255, 214, 120), int(150 * kiz))
    _poly(o, cam, [(x - .3 * R, y - .55 * R), (x - .12 * R, y - .7 * R), (x - .05 * R, y - .6 * R), (x - .24 * R, y - .45 * R)], BEYAZ, 160, 0)
    tel = _lerp((90, 80, 80), (255, 150, 50), min(1, kiz * 1.6)) if kiz < .6 else _lerp((255, 150, 50), (255, 246, 200), (kiz - .6) / .4)
    _line(o, cam, [(x - .2 * R, y + 1.3 * R), (x - .36 * R, y)], (120, 110, 110), 5)
    _line(o, cam, [(x + .2 * R, y + 1.3 * R), (x + .36 * R, y)], (120, 110, 110), 5)
    zz = [(x - .36 * R + k * .72 * R / 14, y + (9 if k % 2 else -9) * s) for k in range(15)]
    if kiz > .3: _line(o, cam, zz, (255, 200, 90), 22 * s, int(160 * kiz))
    _line(o, cam, zz, tel, 8 * s if s > 1 else 7)
    _poly(o, cam, [(x - .42 * R, y + 1.35 * R), (x + .42 * R, y + 1.35 * R), (x + .42 * R, y + 1.95 * R), (x - .42 * R, y + 1.95 * R)], GRI, 255, 6)
    for k in range(3): _line(o, cam, [(x - .42 * R, y + (1.5 + .15 * k) * R), (x + .42 * R, y + (1.45 + .15 * k) * R)], (110, 112, 124), 6)
    _poly(o, cam, [(x - .18 * R, y + 1.95 * R), (x + .18 * R, y + 1.95 * R), (x + .1 * R, y + 2.1 * R), (x - .1 * R, y + 2.1 * R)], (60, 60, 70), 255, 4)


def ampul_led(o, cam, x, y, s, isik=1.0, taban=0.0, kesit=False, t=0.0, cip=0.0):
    """LED ampul: (x, y) kubbenin merkezi, s ölçek. isik ön ışık, taban 0-1 tabanın kızarması, kesit iç görünüm."""
    R = 100 * s
    if isik > 0 and not kesit:
        for rr, a in ((2.0, .14), (1.5, .22), (1.15, .3)): _circ(o, cam, (x, y - .1 * R), R * rr, (235, 245, 255), int(255 * a * isik))
    kub = [(x + R * math.cos(a), y + R * math.sin(a)) for a in np.linspace(math.pi * .93, math.pi * 2.07, 40)]
    govde = [(x - .93 * R, y + .3 * R), (x + .93 * R, y + .3 * R), (x + .5 * R, y + 1.3 * R), (x - .5 * R, y + 1.3 * R)]
    _poly(o, cam, govde, (226, 229, 236), 255, 6)
    for k in range(-3, 4):
        _line(o, cam, [(x + k * .24 * R, y + .38 * R), (x + k * .13 * R, y + 1.22 * R)], (170, 176, 190), 5)
    if taban > 0: _poly(o, cam, govde, (240, 90, 50), int(170 * taban), 0)
    if kesit:
        _poly(o, cam, kub, (40, 46, 70), 120, 6)
        _poly(o, cam, [(x - .8 * R, y + .2 * R), (x + .8 * R, y + .2 * R), (x + .8 * R, y + .32 * R), (x - .8 * R, y + .32 * R)], (60, 150, 90), 255, 4)
        _poly(o, cam, [(x - .15 * R, y + .03 * R), (x + .15 * R, y + .03 * R), (x + .15 * R, y + .2 * R), (x - .15 * R, y + .2 * R)], SARI, 255, 4)
        if cip > 0:
            for rr, a in ((.7, .25), (.4, .4)): _circ(o, cam, (x, y + .1 * R), R * rr, (255, 250, 210), int(255 * a * cip))
    else:
        _poly(o, cam, kub, (246, 246, 240), 255, 6)
        if isik > 0: _poly(o, cam, kub, (255, 255, 255), int(200 * isik), 0)
        _poly(o, cam, [(x - .55 * R, y - .6 * R), (x - .3 * R, y - .82 * R), (x - .2 * R, y - .74 * R), (x - .45 * R, y - .5 * R)], BEYAZ, 200, 0)
    _poly(o, cam, [(x - .42 * R, y + 1.3 * R), (x + .42 * R, y + 1.3 * R), (x + .42 * R, y + 1.85 * R), (x - .42 * R, y + 1.85 * R)], GRI, 255, 6)
    for k in range(3): _line(o, cam, [(x - .42 * R, y + (1.45 + .15 * k) * R), (x + .42 * R, y + (1.4 + .15 * k) * R)], (110, 112, 124), 6)
    _poly(o, cam, [(x - .18 * R, y + 1.85 * R), (x + .18 * R, y + 1.85 * R), (x + .1 * R, y + 2.0 * R), (x - .1 * R, y + 2.0 * R)], (60, 60, 70), 255, 4)


def isinlar(o, cam, x, y, r0, r1, acilar, u, renk, kal=16, A=1.0):
    """(x, y) merkezden açılara doğru büyüyen ışık/ısı okları; u 0-1 uzama."""
    if u <= 0: return
    for a in acilar:
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        p0 = (x + r0 * ca, y + r0 * sa); p1 = (x + (r0 + (r1 - r0) * u) * ca, y + (r0 + (r1 - r0) * u) * sa)
        _line(o, cam, [p0, p1], KOYU, kal + 10, int(255 * A)); _line(o, cam, [p0, p1], renk, kal, int(255 * A))


def kaydir(cam, dy):
    return lambda P: cam(np.asarray(P, np.float32) + np.array([0, dy], np.float32))


def raf(o, cam, x0, x1, y):
    _poly(o, cam, [(x0, y), (x1, y), (x1, y + 40), (x0, y + 40)], (176, 118, 70), 255, 6)


def lokanta(o, cam, t, salon=0.0):
    """Lokanta kesiti: solda salon (masa, Emre), sağda arkadaki mutfak, ocak, ısı bacadan çıkar."""
    _poly(o, cam, [(100, 760), (1180, 760), (1180, 1520), (100, 1520)], (250, 236, 206), 255, 8)
    _poly(o, cam, [(780, 760), (1180, 760), (1180, 1520), (780, 1520)], (214, 196, 170), 255, 8)
    _poly(o, cam, [(60, 760), (640, 560), (1220, 760)], (196, 90, 70), 255, 8)
    _poly(o, cam, [(960, 520), (1060, 520), (1060, 700), (960, 700)], (150, 100, 80), 255, 6)
    _poly(o, cam, [(760, 760), (800, 760), (800, 1520), (760, 1520)], (160, 110, 80), 255, 6)
    _poly(o, cam, [(100, 1520), (1180, 1520), (1180, 1560), (100, 1560)], (130, 90, 60), 255, 6)
    _poly(o, cam, [(170, 1290), (470, 1290), (470, 1320), (170, 1320)], (176, 118, 70), 255, 5)
    _line(o, cam, [(200, 1320), (200, 1520)], (150, 100, 60), 14); _line(o, cam, [(440, 1320), (440, 1520)], (150, 100, 60), 14)
    _poly(o, cam, [(860, 1300), (1120, 1300), (1120, 1520), (860, 1520)], (90, 94, 110), 255, 6)
    for k, fx in enumerate((920, 990, 1060)):
        fh = 60 + 18 * math.sin(t * 11 + k * 2)
        _poly(o, cam, [(fx - 26, 1300), (fx + 26, 1300), (fx, 1300 - fh)], (255, 140, 40), 255, 4)
        _poly(o, cam, [(fx - 12, 1300), (fx + 12, 1300), (fx, 1300 - fh * .55)], SARI, 255, 0)
    _poly(o, cam, [(940, 1180), (1060, 1180), (1050, 1250), (950, 1250)], (110, 114, 130), 255, 5)
    dalga(o, cam, 1010, 1150, 560, t, 1.0, n=3, ara=40)
    if salon > 0: kisi(o, cam, 'emre', 'serin', 560, 1515, 560, t)
    else: kisi(o, cam, 'emre', 'dur', 560, 1515, 560, t)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    PL = []
    yuk = lambda t, t0, t1: ease(min(1, max(0, (t - t0) / max(t1 - t0, .1))))

    # 0) KANCA: rafta iki ampul; soldaki akkor ampulden ısı yükselir, Emre parmaklarını üfler
    def iki_ampul(o, t, cam, eski_kiz=1.0, led_taban=0.0, emre='yandi', etiket=True):
        raf(o, cam, 400, 1180, 1375)
        ampul_eski(o, cam, 590, 1050, 1.55, eski_kiz, t)
        ampul_led(o, cam, 970, 1080, 1.5, 1.0, led_taban, t=t)
        dalga(o, cam, 590, 870, 170, t, eski_kiz)
        if emre: kisi(o, cam, 'emre', emre, 270, 1890, 820, t)
    PL.append(Plan(c[0], c[1], STUD, [(0, 640, 1000, 1.08), (1.4, 640, 990, 1.0), (c[1], 640, 980, 1.02)],
        efektler=[iki_ampul]))

    # 1) Eski ampulün içinde incecik tel kızarır
    t_ki = W('kızarır') - .5
    def ef1(o, t, cam): ampul_eski(o, cam, 640, 860, 3.4, .15 + .85 * yuk(t, t_ki, t_ki + .6), t)
    PL.append(Plan(c[1], c[2], MAVIZ, [(c[1], 640, 980, 1.0), (c[2], 640, 900, 1.25)],
        efektler=[ef1, lambda o, t, cam: ef_etiket(o, t, W('tel') - .3, c[2] + .1, (640, 1260), 'incecik tel', cam, KOYU, 56)]))

    # 2) Enerjinin onda dokuzu ısı: 9 kırmızı ok, 1 sarı ok
    t_do = W('dokuzunu') - .4
    def ef2(o, t, cam):
        ampul_eski(o, cam, 640, 600, 1.8, 1.0, t)
        u = yuk(t, t_do, t_do + .6)
        isinlar(o, cam, 640, 600, 210, 380, [160, 180, 202.5, 225, 247.5, 292.5, 315, 337.5, 0, 20], u, (236, 70, 50), 18)
        isinlar(o, cam, 640, 600, 210, 380, [270], u, SARI, 20)
    PL.append(Plan(c[2], c[3], MAVIZ, [(c[2], 640, 980, 1.0), (c[3], 640, 980, 1.04)],
        efektler=[ef2,
                  lambda o, t, cam: ef_etiket(o, t, t_do + .4, c[3] + .1, (230, 880), '%90 ısı', cam, KIRMIZI, 62),
                  lambda o, t, cam: ef_etiket(o, t, t_do + .7, c[3] + .1, (640, 170), '%10 ışık', cam, (200, 150, 20), 62)]))

    # 3) Komik an: salonda dev ampul, Emre terliyor; ampulün üstünde "soba"
    t_so = W('soba') - .3
    def ef3(o, t, cam):
        ampul_eski(o, cam, 880, 1010, 1.5, 1.0, t)
        dalga(o, cam, 880, 830, 380, t, 1.0)
        dalga(o, cam, 430, 950, 220, t, yuk(t, t_so, t_so + .3), n=2, ara=70)
        kisi(o, cam, 'emre', 'yandi', 420, 1800, 860, t)
    PL.append(Plan(c[3], c[4], ODA, [(c[3], 640, 1150, 1.08), (c[4], 640, 1150, 1.16)],
        efektler=[ef3, lambda o, t, cam: ef_etiket(o, t, t_so, c[4] + .1, (880, 520), 'küçük soba', cam, KIRMIZI, 60)]))

    # 4) Peki LED neden serin kalıyor?: tek LED, Emre uzanıyor
    def ef4(o, t, cam):
        raf(o, cam, 520, 1150, 1250)
        ampul_led(o, cam, 840, 900, 1.6, 1.0, t=t)
        kisi(o, cam, 'emre', 'uzanir', 470, 1880, 900, t)
    PL.append(Plan(c[4], c[5], STUD, [(c[4], 700, 1100, 1.1), (c[5], 720, 1080, 1.18)],
        efektler=[ef4, lambda o, t, cam: ef_etiket(o, t, W('serin') - .3, c[5] + .1, (840, 520), '?', cam, MAVI, 96)]))

    # 5) Aslında kalmıyor, o da ısınıyor: LED'in gövdesi kızarır, önü beyaz kalır
    t_is = W('ısınıyor') - .4
    def ef5(o, t, cam):
        tb = yuk(t, t_is, t_is + .5)
        ampul_led(o, cam, 640, 820, 3.0, 1.0, tb, t=t)
        dalga(o, cam, 640, 1460, 200, t, tb, n=3, ara=90)
    PL.append(Plan(c[5], c[6], MAVIZ, [(c[5], 640, 1000, 1.0), (c[6], 640, 1000, 1.05)],
        efektler=[ef5,
                  lambda o, t, cam: ef_etiket(o, t, t_is + .3, c[6] + .1, (640, 1560), 'o da ısınır', cam, KIRMIZI, 58),
                  lambda o, t, cam: ef_etiket(o, t, W('karıştırmıyor') - .5, c[6] + .1, (640, 360), 'ışık serin', cam, MAVI, 58)]))

    # 6) Kızan tel yok, minik çip: kesit, çipe yakınlaşma, çip ışık saçar
    t_ci, t_ce = W('çip') - .3, W('çevirir') - .6
    def ef6(o, t, cam):
        ampul_led(o, cam, 640, 900, 3.4, 0, 0, kesit=True, t=t, cip=yuk(t, t_ce, t_ce + .4))
        isinlar(o, cam, 640, 930, 80, 300, [-150, -120, -90, -60, -30], yuk(t, t_ce, t_ce + .5), (255, 250, 220), 14)
        a = 1 - yuk(t, t_ci - .2, t_ci)
        if a > 0:
            _line(o, cam, [(540, 700), (740, 700)], (255, 150, 50), 10, int(255 * a))
            _line(o, cam, [(520, 640), (760, 760)], KIRMIZI, 16, int(255 * a)); _line(o, cam, [(520, 760), (760, 640)], KIRMIZI, 16, int(255 * a))
    PL.append(Plan(c[6], c[7], MAVIZ, [(c[6], 640, 900, 1.05), (W('çip'), 640, 930, 1.3), (c[7], 640, 930, 1.4)],
        efektler=[ef6,
                  lambda o, t, cam: ef_etiket(o, t, W('tel') - .2, t_ci, (640, 470), 'tel yok', cam, KIRMIZI, 54),
                  lambda o, t, cam: ef_etiket(o, t, t_ci + .2, c[7] + .1, (640, 470), 'minik çip', cam, (200, 150, 20), 54)]))

    # 7) Önden gelen ışıkla sıcaklık gelmez: beyaz ışık okları yukarı, ısı yok
    def ef7(o, t, cam):
        ampul_led(o, cam, 640, 1000, 2.6, 0, 0, kesit=True, t=t, cip=1.0)
        isinlar(o, cam, 640, 1020, 90, 560, [-150, -125, -100, -80, -55, -30], yuk(t, c[7], c[7] + .6), (255, 250, 220), 16)
    PL.append(Plan(c[7], c[8], MAVIZ, [(c[7], 640, 950, 1.1), (c[8], 640, 950, 1.02)],
        efektler=[ef7, lambda o, t, cam: ef_etiket(o, t, W('sıcaklık') - .2, c[8] + .1, (640, 420), 'ışık var, sıcak yok', cam, MAVI, 52)]))

    # 8) Isı arkaya, tabandaki metal kanatlara akar: kırmızı oklar aşağı, gövde kızarır
    t_ak = W('arkaya') - .3
    def ef8(o, t, cam):
        u = yuk(t, t_ak, t_ak + .7)
        ampul_led(o, cam, 640, 860, 3.0, 0, .9 * yuk(t, W('kanatlara') - .3, W('kanatlara') + .3), kesit=True, t=t, cip=1.0)
        isinlar(o, cam, 640, 940, 40, 330, [60, 90, 120], u, (236, 70, 50), 20)
        isinlar(o, cam, 640, 860, 90, 380, [-140, -90, -40], 1.0, (255, 250, 220), 12, .7)
    PL.append(Plan(c[8], c[9], MAVIZ, [(c[8], 640, 1000, 1.05), (c[9], 640, 1060, 1.12)],
        efektler=[ef8, lambda o, t, cam: ef_etiket(o, t, W('kanatlara') - .2, c[9] + .1, (640, 1560), 'metal kanatlar', cam, KIRMIZI, 54)]))

    # 9) Tıpkı mutfağı arkada olan lokanta: salona sıcak gelmez
    t_sa = W('salona') - .3
    def ef9(o, t, cam): lokanta(o, kaydir(cam, -330), t, salon=yuk(t, t_sa, t_sa + .2))
    PL.append(Plan(c[9], c[10], FILM, [(c[9], 640, 1060, 1.02), (c[10], 640, 1060, 1.08)],
        efektler=[ef9,
                  lambda o, t, cam: ef_etiket(o, t, W('mutfağı') - .2, c[10] + .1, (990, 720), 'mutfak', cam, KIRMIZI, 52),
                  lambda o, t, cam: ef_etiket(o, t, t_sa, c[10] + .1, (390, 720), 'salon', cam, MAVI, 52)]))

    # 10) DÖNGÜ: kanca kadrajı; eski ampulün ısısı önde, LED'in ısısı tabanda
    def ef10(o, t, cam):
        iki_ampul(o, t, cam, 1.0, .8 * yuk(t, W('arkasına') - .4, W('arkasına')), emre='dur')
    PL.append(Plan(c[10], son, STUD, [(c[10], 640, 980, 1.02), (son, 640, 1000, 1.08)],
        efektler=[ef10,
                  lambda o, t, cam: ef_etiket(o, t, W('önüne') - .2, son + 1, (590, 640), 'önüne', cam, KIRMIZI, 52),
                  lambda o, t, cam: ef_etiket(o, t, W('arkasına') - .2, son + 1, (1000, 1560), 'arkasına', cam, KIRMIZI, 52)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:11]]
    cues.append({'t': round(t_do + .1, 3), 'type': 'shimmer'})
    return {
        'planlar': PL,
        'sure': son,
        'kapak': {'ust': 'aynı ışık, biri', 'dev': 'yakıyor', 'alt': 'led neden yakmıyor?', 'until': 1.4, 'y': .15},
        'sarsinti': [(t_so + .1, 8)],
        'kartlar': [(W('dokuzunu') + .4, c[3] - .1, 'Kaynak: ABD Enerji Bakanlığı', 'akkor ampul: enerjinin %90\'ı ısı', .55)],
        'altyazi_y': .71,
        'cues': cues,
    }
