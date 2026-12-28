# Tek yönlü aynanın arkasını neden göremezsin? (28 Aralık 2026, 12:00) : çizgi stili, kalıp B (gündelik mühendislik).
# Zeminler: ayna-oda ve ayna-kesit (zemin_uret.py ile kodla çizildi), kilit-zemin (kadrodan); kişiler: emre (dur, saskin),
# teyze (ciddi). Kişiler bu dosyada görüntü olarak çizilir (ayna içinde kırpma, karartma ve yansıma için).
# Ayna, metal kaplama, ışık okları, karanlık, gece penceresi kodla çizilir. Gerçek kişi, marka yok.
import math, os
import numpy as np, cv2
from motor import Plan, ef_ok, _fade, ease
from yardimci import ef_etiket

ODA, KESIT, ZEMIN = 'ayna-oda.png', 'ayna-kesit.png', 'kilit-zemin.png'
KOYU, KIRMIZI, MAVI, SARI, TURUNCU, YESIL = (30, 22, 44), (226, 62, 52), (40, 120, 220), (255, 214, 64), (255, 140, 50), (60, 170, 90)
BEYAZ, GUMUS, CAM, GECE = (250, 250, 252), (210, 222, 236), (170, 210, 236), (18, 22, 48)
KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')
AX0, AY0, AX1, AY1 = 200, 360, 1080, 1160      # ön görünüşte aynanın içi (dünya)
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


def ayna_ici(o, cam, t, karanlik=1.0, parlak=1.0, yansima=1.0, teyze=True, emre_poz='dur', gece=0.0, lamba=0.0):
    """Ön görünüşte aynanın içi: arka odadaki teyze, karanlık, gümüş parlaklık ve Emre'nin yansıması."""
    cl = (AX0, AY0, AX1, AY1)
    if lamba > 0:                                                    # arka odanın masa lambası yanar
        for rr, a in ((260, .25), (170, .35)): _circ(o, cam, (320, 720), rr, (255, 226, 140), int(255 * a * lamba))
    if teyze: kisi(o, cam, 'teyze', 'ciddi', 790, 1150, 480, t, A=1.0, kar=karanlik * .9, clip=cl)
    if karanlik > 0: _poly(o, cam, [(AX0, AY0), (AX1, AY0), (AX1, AY1), (AX0, AY1)], GECE, int(205 * karanlik), 0)
    if karanlik > 0 and teyze and parlak < .9:                       # karanlıkta parlayan gözler (yalnızca kancada)
        for ex in (771, 812):
            _circ(o, cam, (ex, 745), 9, (255, 250, 220), int(255 * karanlik * (1 - parlak)))
    if gece > 0:                                                     # gece penceresi: gökyüzü, ay, evler
        a = int(255 * gece)
        _poly(o, cam, [(AX0, AY0), (AX1, AY0), (AX1, AY1), (AX0, AY1)], (24, 30, 70), a, 0)
        _circ(o, cam, (930, 480), 50, (250, 240, 200), a)
        for i, (sx, sy) in enumerate([(300, 450), (420, 520), (560, 430), (700, 560), (820, 420), (1000, 600), (360, 640)]):
            _circ(o, cam, (sx, sy), 5 + (i % 2) * 3, (255, 250, 220), int(a * (.6 + .4 * math.sin(t * 3 + i))))
        for (hx, hw, hh) in [(200, 220, 300), (440, 160, 380), (620, 260, 260), (900, 180, 340)]:
            _poly(o, cam, [(hx, AY1), (hx, AY1 - hh), (hx + hw, AY1 - hh), (hx + hw, AY1)], (12, 14, 34), a, 0)
            for wy in range(int(AY1 - hh + 40), int(AY1 - 40), 80):
                _poly(o, cam, [(hx + 30, wy), (hx + 60, wy), (hx + 60, wy + 36), (hx + 30, wy + 36)], (255, 210, 110), int(a * .9), 0)
    if parlak > 0:
        _poly(o, cam, [(AX0, AY0), (AX1, AY0), (AX1, AY1), (AX0, AY1)], GUMUS, int(150 * parlak * (1 - .6 * gece)), 0)
        for d in (0, 260):                                           # çapraz parıltı şeritleri
            _poly(o, cam, [(AX0 + 80 + d, AY0), (AX0 + 200 + d, AY0), (AX0 + 20 + d, AY1 - 300), (AX0 - 20 + d, AY1 - 420)], BEYAZ, int(70 * parlak), 0)
    if yansima > 0: kisi(o, cam, 'emre', emre_poz, 470, 1290, 600, t, flip=True, A=.85 * yansima, clip=cl)
    if gece > 0:                                                     # pencere kayıtları
        _line(o, cam, [(640, AY0), (640, AY1)], (160, 100, 58), 22, int(255 * gece))
        _line(o, cam, [(AX0, 760), (AX1, 760)], (160, 100, 58), 22, int(255 * gece))


def kesit(o, cam, t, karanlik=1.0, lamba=0.0, teyze_poz='ciddi', emre=True, isik_sol=1.0):
    """Yandan kesit: solda Emre aydınlık odada, sağda teyze karanlık odada, ortada ayna-cam."""
    if isik_sol > 0:
        for rr, a in ((300, .16), (200, .22)): _circ(o, cam, (330, 560), rr, (255, 236, 150), int(255 * a * isik_sol))
    if emre: kisi(o, cam, 'emre', 'dur', 250, 1215, 560, t)
    if lamba > 0:
        for rr, a in ((300, .2), (190, .3)): _circ(o, cam, (1150, 1000), rr, (255, 226, 140), int(255 * a * lamba))
    kisi(o, cam, 'teyze', teyze_poz, 930, 1215, 540, t, flip=True, kar=karanlik * .85)
    if karanlik > 0: _poly(o, cam, [(660, 430), (1240, 430), (1240, 1300), (660, 1300)], GECE, int(200 * karanlik), 0)
    _poly(o, cam, [(628, 640), (652, 640), (652, 1060), (628, 1060)], (225, 235, 245), 255, 5)


def isinlar(o, cam, t, t0, t1, sol=1.0, gecen=1.0, sag=0.0, sag_kaybol=0.0):
    """Işık okları: soldan cama gelen ışık, geri yansıyan kalın ok, sağa geçen ince ok, sağdan gelen sönük ok."""
    a = _fade(t, t0, t1, .25)
    if a <= 0: return
    for i, yy in enumerate((720, 850, 980)):
        u = ease(min(1, max(0, (t - t0 - i * .12) / .5)))
        if u <= 0: continue
        A = int(255 * a * sol)
        p0, p1 = (390, 600), (628, yy)
        m = (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u)
        _line(o, cam, [p0, m], KOYU, 26, A); _line(o, cam, [p0, m], SARI, 16, A)
        if u >= 1:
            v = ease(min(1, max(0, (t - t0 - i * .12 - .5) / .5)))
            r1 = (628 - 230 * v, yy + 110 * v)
            _line(o, cam, [p1, r1], KOYU, 30, A); _line(o, cam, [p1, r1], SARI, 20, A)
            if gecen > 0:
                g1 = (652 + 230 * v, yy + 90 * v)
                _line(o, cam, [p1, g1], KOYU, 14, int(A * gecen)); _line(o, cam, [p1, g1], (255, 240, 170), 7, int(A * gecen))
    if sag > 0:
        A = int(255 * a * sag)
        u = ease(min(1, max(0, (t - t0) / .7)))
        for yy in (760, 900):
            p0 = (900, yy - 40); p1 = (652 - 300 * u, yy + 40 * u)
            _line(o, cam, [p0, (652, yy)], KOYU, 12, A); _line(o, cam, [p0, (652, yy)], (120, 150, 230), 6, A)
            if u > .3:
                k = A * max(0, 1 - sag_kaybol)
                _line(o, cam, [(628, yy), p1], (120, 150, 230), 5, int(k))


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    PL = []
    yuk = lambda t, t0, t1: ease(min(1, max(0, (t - t0) / max(t1 - t0, .1))))
    ON = lambda t0, t1, z0, z1, cy=900: [(t0, 640, cy, z0), (t1, 640, cy, z1)]

    # 0) KANCA: ayna, Emre'nin yansıması; arkasındaki karanlıkta teyzenin parlayan gözleri ve silueti
    def kanca(o, t, cam):
        ayna_ici(o, cam, t, karanlik=.62, parlak=.45, yansima=1.0)
        kisi(o, cam, 'emre', 'dur', 230, 2300, 1500, t)
    PL.append(Plan(c[0], c[1], ODA, [(0, 640, 960, 1.0), (1.45, 640, 940, 1.06), (c[1], 640, 930, 1.1)], efektler=[kanca]))

    # 1) Aydınlık odadasın, camda sadece kendini görüyorsun: ayna tam gümüş, teyze görünmez
    def ef1(o, t, cam):
        ayna_ici(o, cam, t, karanlik=1.0, parlak=1.0, yansima=1.0)
        kisi(o, cam, 'emre', 'dur', 230, 2300, 1500, t)
    PL.append(Plan(c[1], c[2], ODA, ON(c[1], c[2], 1.12, 1.2, 860),
        efektler=[ef1, lambda o, t, cam: ef_etiket(o, t, W('kendini') - .2, c[2] + .1, (640, 420), 'sadece sen', cam, MAVI, 56)]))

    # 2) Camda sihir yok, incecik metal kaplama: büyük cam kesiti, üstüne ince gümüş tabaka serilir
    t_ka = W('kaplama') - .5
    def cam_kesit(o, cam, t, gum):
        _poly(o, cam, [(300, 520), (980, 520), (980, 1300), (300, 1300)], CAM, 210, 8)
        for d in (0, 220): _poly(o, cam, [(360 + d, 560), (440 + d, 560), (340 + d, 900), (300 + d, 900)], BEYAZ, 90, 0)
        if gum > 0: _poly(o, cam, [(980, 520), (980 + 34 * gum, 520), (980 + 34 * gum, 1300), (980, 1300)], GUMUS, 255, 6)
    def ef2(o, t, cam): cam_kesit(o, cam, t, yuk(t, t_ka, t_ka + .5))
    PL.append(Plan(c[2], c[3], ZEMIN, [(c[2], 680, 960, 1.0), (c[3], 700, 960, 1.06)],
        efektler=[ef2,
                  lambda o, t, cam: ef_etiket(o, t, c[2] + .3, c[3] + .1, (640, 430), 'cam', cam, MAVI, 60),
                  lambda o, t, cam: ef_etiket(o, t, t_ka + .4, c[3] + .1, (900, 1390), 'incecik metal', cam, KOYU, 54)]))

    # 3) Işığın bir kısmını yansıtır, bir kısmını geçirir: gelen ok ikiye ayrılır
    t_ya, t_ge = W('yansıtır') - .4, W('geçirir') - .4
    def ef3(o, t, cam):
        cam_kesit(o, cam, t, 1.0)
        u = yuk(t, c[3], c[3] + .5)
        p0, p1 = (60, 600), (1000, 900)
        m = (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u)
        _line(o, cam, [p0, m], KOYU, 34, 255); _line(o, cam, [p0, m], SARI, 22, 255)
        v = yuk(t, t_ya, t_ya + .4)
        if v > 0:
            r = (1000 - 700 * v, 900 + 300 * v); _line(o, cam, [p1, r], KOYU, 30); _line(o, cam, [p1, r], SARI, 18)
        w = yuk(t, t_ge, t_ge + .4)
        if w > 0:
            g = (1000 + 260 * w, 900 + 100 * w); _line(o, cam, [p1, g], KOYU, 30); _line(o, cam, [p1, g], (255, 240, 170), 18)
    PL.append(Plan(c[3], c[4], ZEMIN, [(c[3], 700, 960, 1.06), (c[4], 720, 960, 1.1)],
        efektler=[ef3,
                  lambda o, t, cam: ef_etiket(o, t, t_ya + .2, c[4] + .1, (380, 1180), 'yansır', cam, TURUNCU, 58),
                  lambda o, t, cam: ef_etiket(o, t, t_ge + .2, c[4] + .1, (1100, 1060), 'geçer', cam, YESIL, 58)]))

    # 4) Peki neden yalnızca bir taraf görüyor?: kesit, iki oda, camın üstünde soru işareti
    def ef4(o, t, cam): kesit(o, cam, t, karanlik=0.0, isik_sol=.6)
    PL.append(Plan(c[4], c[5], KESIT, [(c[4], 600, 880, 1.06), (c[5], 600, 870, 1.0)],
        efektler=[ef4, lambda o, t, cam: ef_etiket(o, t, W('taraf') - .3, c[5] + .1, (640, 560), '?', cam, MAVI, 90)]))

    # 5) İşin sırrı lambada: sol oda aydınlık, sağ oda kararır
    t_la, t_ka2 = W('lambada') - .3, W('karanlık') - .4
    def ef5(o, t, cam):
        kesit(o, cam, t, karanlik=yuk(t, t_ka2 - .3, t_ka2 + .2), isik_sol=.6 + .4 * yuk(t, t_la, t_la + .3))
    PL.append(Plan(c[5], c[6], KESIT, [(c[5], 600, 870, 1.0), (c[6], 600, 870, 1.04)],
        efektler=[ef5,
                  lambda o, t, cam: ef_etiket(o, t, W('aydınlık') - .2, c[6] + .1, (330, 1390), 'aydınlık', cam, (200, 150, 20), 50),
                  lambda o, t, cam: ef_etiket(o, t, t_ka2, c[6] + .1, (950, 1390), 'karanlık', cam, GECE, 50)]))

    # 6) Bol ışık geri yansır ve aynayı doldurur: sarı oklar cama çarpıp sola döner
    def ef6(o, t, cam):
        kesit(o, cam, t, karanlik=1.0)
        isinlar(o, cam, t, c[6], c[7] + .1, sol=1.0, gecen=0.0)
    PL.append(Plan(c[6], c[7], KESIT, [(c[6], 600, 880, 1.15), (c[7], 580, 880, 1.22)],
        efektler=[ef6, lambda o, t, cam: ef_etiket(o, t, W('doldurur') - .3, c[7] + .1, (420, 1380), 'ayna parlar', cam, TURUNCU, 50)]))

    # 7) Karanlık odadan gelen azıcık ışık kaybolur; geçen ışık teyzenin gözüne ulaşır
    t_kay = W('kaybolur') - .3
    def ef7(o, t, cam):
        kesit(o, cam, t, karanlik=1.0)
        isinlar(o, cam, t, c[7], c[8] + .1, sol=1.0, gecen=1.0, sag=1.0, sag_kaybol=yuk(t, t_kay, t_kay + .4))
    PL.append(Plan(c[7], c[8], KESIT, [(c[7], 680, 880, 1.15), (c[8], 700, 880, 1.2)],
        efektler=[ef7,
                  lambda o, t, cam: ef_etiket(o, t, W('azıcık') - .2, c[8] + .1, (940, 560), 'azıcık ışık', cam, MAVI, 48),
                  lambda o, t, cam: ef_etiket(o, t, t_kay + .2, c[8] + .1, (420, 1380), 'kaybolur', cam, KIRMIZI, 52)]))

    # 8) Tıpkı gece pencereden bakınca kendini görmen gibi: ayna pencereye döner, dışarıda gece, Emre'nin yansıması
    def ef8(o, t, cam):
        ayna_ici(o, cam, t, karanlik=0.0, parlak=.45, yansima=1.0, teyze=False, gece=yuk(t, c[8], c[8] + .4))
        kisi(o, cam, 'emre', 'dur', 230, 2300, 1500, t)
    PL.append(Plan(c[8], c[9], ODA, ON(c[8], c[9], 1.05, 1.12, 900),
        efektler=[ef8, lambda o, t, cam: ef_etiket(o, t, W('gece') - .1, c[9] + .1, (640, 300), 'gece pencere', cam, GECE, 52)]))

    # 9) Arka odada biri lambayı yakarsa?: kesit, teyze lambaya uzanır, lamba yanmak üzere
    t_ya2 = W('yakarsa') - .2
    def ef9(o, t, cam):
        kesit(o, cam, t, karanlik=.7 - .3 * yuk(t, t_ya2, t_ya2 + .2), lamba=.6 * yuk(t, t_ya2, t_ya2 + .2))
    PL.append(Plan(c[9], c[10], KESIT, [(c[9], 900, 900, 1.25), (c[10], 940, 920, 1.35)],
        efektler=[ef9, lambda o, t, cam: ef_etiket(o, t, W('lambayı') - .2, c[10] + .1, (1060, 640), '?', cam, MAVI, 90)]))

    # 10) Ayna cama döner, izleyen ortaya çıkar (komik an): ön görünüş, karanlık ve parlaklık kalkar, teyze görünür, Emre şaşkın
    t_ca, t_iz = W('cama') - .3, W('izleyen') - .2
    def ef10(o, t, cam):
        u = yuk(t, t_ca, t_ca + .35)
        ayna_ici(o, cam, t, karanlik=1 - u, parlak=1 - .85 * u, yansima=1 - .8 * u, lamba=u, emre_poz='saskin' if t > t_iz else 'dur')
        kisi(o, cam, 'emre', 'saskin' if t > t_iz else 'dur', 230, 2300, 1500, t)
    PL.append(Plan(c[10], c[11], ODA, ON(c[10], c[11], 1.0, 1.08, 920),
        efektler=[ef10, lambda o, t, cam: ef_etiket(o, t, t_iz + .2, c[11] + .1, (760, 420), 'cam oldu', cam, YESIL, 56)]))

    # 11) DÖNGÜ: kanca kadrajı, ayna yine gümüş, karanlıkta gözler
    t_ka3 = W('karanlık', 3) - .2
    def ef11(o, t, cam):
        ayna_ici(o, cam, t, karanlik=.62, parlak=.45, yansima=1.0)
        kisi(o, cam, 'emre', 'dur', 230, 2300, 1500, t)
    PL.append(Plan(c[11], son, ODA, [(c[11], 640, 930, 1.1), (son, 640, 960, 1.0)],
        efektler=[ef11, lambda o, t, cam: ef_etiket(o, t, t_ka3, son + 1, (640, 300), 'karanlık taraf görür', cam, GECE, 48)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:12]]
    cues.append({'t': round(t_ca + .05, 3), 'type': 'shimmer'})
    return {
        'planlar': PL,
        'sure': son,
        'kapak': {'ust': 'aynanın arkasından', 'dev': 'izliyor', 'alt': 'sen göremezsin', 'until': 1.45, 'y': .15},
        'sarsinti': [(t_ca + .1, 10)],
        'kartlar': [(W('kaplama') + .2, c[3] - .1, 'Kaynak: Illinois Üniv. Fizik', 'ayna değil, ışık farkı', .47)],
        'altyazi_y': .71,
        'cues': cues,
    }
