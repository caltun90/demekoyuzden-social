# Termos sıcağı nasıl saatlerce tutuyor? (26 Aralık 2026, 12:00) : çizgi stili, kalıp B (gündelik mühendislik).
# Zeminler: termos-zemin (kodla, arkaplan_ciz.py), yol-kahvesi ve durak-kis (kadrodan); karakter: emre (yandi, saskin).
# Termos kesiti (dış duvar, boşluk, gümüş iç duvar, çay), ısı okları, hava hücreleri ve ışınım dalgaları bu dosyada kodla çizilir.
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_ok, _fade, ease, etiket_img, over_paste
from yardimci import ef_etiket

ZEMIN, KAHVE, DURAK = 'termos-zemin.png', 'yol-kahvesi.png', 'durak-kis.png'
KOYU, KIRMIZI, MAVI, SARI, TURUNCU, YESIL = (30, 22, 44), (226, 62, 52), (40, 120, 220), (255, 214, 64), (255, 140, 50), (60, 170, 90)
BEYAZ, MERCAN, GUMUS, PARLAK, BOS, CAY, BUZSU, HAVA = (250, 250, 252), (214, 70, 60), (176, 186, 200), (236, 242, 250), (26, 30, 58), (196, 92, 34), (150, 206, 240), (214, 236, 255)


def _sc(cam):
    q = cam(np.array([[0, 0], [100, 0]], np.float32)); return (q[1, 0] - q[0, 0]) / 100


def _poly(o, cam, pts, renk, A=255, kont=6):
    q = cam(np.array(pts, np.float32)).astype(np.int32)
    cv2.fillPoly(o, [q], renk + (A,), cv2.LINE_AA)
    if kont: cv2.polylines(o, [q], True, KOYU + (A,), max(2, int(kont * _sc(cam))), cv2.LINE_AA)


def _line(o, cam, pts, renk, kal, A=255, kapali=False):
    q = cam(np.array(pts, np.float32)).astype(np.int32)
    cv2.polylines(o, [q], kapali, renk + (A,), max(2, int(kal * _sc(cam))), cv2.LINE_AA)


def _circ(o, cam, xy, r, renk, A=255, kont=5):
    q = cam(np.array([xy], np.float32))[0]; k = _sc(cam)
    c = (int(q[0]), int(q[1])); R = max(2, int(r * k))
    cv2.circle(o, c, R, renk + (A,), -1, cv2.LINE_AA)
    if kont: cv2.circle(o, c, R, KOYU + (A,), max(2, int(kont * k)), cv2.LINE_AA)


def lbl(o, cam, xy, yazi, size=50, zemin=KOYU, A=1.0):
    q = cam(np.array([xy], np.float32))[0]
    over_paste(o, etiket_img(yazi, size, (255, 255, 255), zemin), q[0], q[1], A)


# ---- termos geometrisi (ölçek 1, kök: dip ortası). Gövde yarı genişliği 250, boyun 140, boyun üstü y -940.
def kontur(d, cx, yb, s):
    """d kadar içeri alınmış şişe konturu (dünya noktaları)."""
    hb, hn, r = 250 - d, 140 - d * .8, max(20, 90 - d * .6)
    sol = [(-hn, -940), (-hn, -860), (-hb, -770), (-hb, -r - d)]
    for a in np.linspace(math.pi, math.pi / 2, 8):
        sol.append((-hb + r + r * math.cos(a), -d - r + r * math.sin(a) * 1.0 + 0 * a))
    sol = [(x, y if y < -d else -d) for x, y in sol]
    sag = [(-x, y) for x, y in reversed(sol)]
    return [(cx + x * s, yb + y * s) for x, y in sol + sag]


def sivi_poly(cx, yb, s, seviye):
    pts = kontur(98, cx, yb, s)
    ys = yb + seviye * s
    alt = [p for p in pts if p[1] > ys]
    hb = (250 - 98) * s
    return [(cx - hb, ys)] + alt + [(cx + hb, ys)]


def termos(o, cam, cx, yb, s, A=255, kesit=True, icerik='cay', kapak_kalk=0.0, t=0.0, parla=0.0, yildiz=1.0, buhar=0.0):
    k = 6 * s
    if not kesit:
        _poly(o, cam, kontur(0, cx, yb, s), MERCAN, A, k)
        _line(o, cam, [(cx - 170 * s, yb - 700 * s), (cx - 170 * s, yb - 120 * s)], (240, 140, 120), 26 * s, A)
    else:
        _poly(o, cam, kontur(0, cx, yb, s), MERCAN, A, k)                      # dış duvar
        _poly(o, cam, kontur(22, cx, yb, s), PARLAK, A, k * .5)                # dış duvarın gümüş iç yüzü
        _poly(o, cam, kontur(28, cx, yb, s), BOS, A, k * .7)                   # boşluk
        if yildiz > 0:                                                         # boşlukta sönük noktalar: hiçlik
            rng = np.random.default_rng(3)
            for i in range(26):
                yy = rng.uniform(-760, -120); side = -1 if i % 2 else 1
                xx = side * rng.uniform(174, 214)
                tw = .5 + .5 * math.sin(t * 3 + i)
                _circ(o, cam, (cx + xx * s, yb + yy * s), 2.6 * s, (200, 210, 255), int(A * yildiz * tw), 0)
        _poly(o, cam, kontur(84, cx, yb, s), PARLAK, A, k * .7)                # iç şişe (gümüş)
        _poly(o, cam, kontur(98, cx, yb, s), (250, 252, 255), A, 0)
        sv = sivi_poly(cx, yb, s, -690)
        _poly(o, cam, sv, CAY if icerik == 'cay' else BUZSU, A, 0)
        if icerik == 'buz':
            for (bx, by, r) in [(-60, -650, 46), (40, -660, 40), (-10, -560, 38), (90, -580, 34)]:
                q = [(cx + (bx + dx * r) * s, yb + (by + dy * r) * s) for dx, dy in [(-1, -.8), (.9, -1), (1, .8), (-.8, 1)]]
                _poly(o, cam, q, (232, 246, 255), A, k * .6)
        else:
            for i in range(3):                                                 # çayda hafif kıpırtı
                yy = -690 + 8 * math.sin(t * 2 + i)
                _line(o, cam, [(cx + (-120 + i * 80) * s, yb + yy * s + 30 * s), (cx + (-80 + i * 80) * s, yb + yy * s + 30 * s)], (230, 140, 80), 6 * s, A)
        # yansıma çizgileri
        _line(o, cam, [(cx - 190 * s, yb - 700 * s), (cx - 190 * s, yb - 200 * s)], BEYAZ, 6 * s, int(A * .8))
        if parla > 0:
            for i, yy in enumerate((-640, -420, -220)):
                for side in (-1, 1):
                    ph = (t * 1.5 + i * .3) % 1
                    a2 = int(A * parla * (1 - ph))
                    x0 = cx + side * 178 * s; y0 = yb + yy * s
                    for ang in (0, 90):
                        dx, dy = math.cos(math.radians(ang)) * 26 * s * (1 + ph), math.sin(math.radians(ang)) * 26 * s * (1 + ph)
                        _line(o, cam, [(x0 - dx, y0 - dy), (x0 + dx, y0 + dy)], BEYAZ, 6 * s, a2)
        _line(o, cam, [(cx - 140 * s, yb - 940 * s), (cx + 140 * s, yb - 940 * s)], KOYU, 8 * s, A)   # iki şişenin birleştiği ağız
    # kapak
    kx, ky = cx + 60 * s * kapak_kalk, yb - (940 + 130 * kapak_kalk) * s
    rot = math.radians(14 * kapak_kalk)
    def R(px, py): return (kx + (px * math.cos(rot) - py * math.sin(rot)) * s, ky + (px * math.sin(rot) + py * math.cos(rot)) * s)
    _poly(o, cam, [R(-158, 0), R(158, 0), R(150, -120), R(-150, -120)], (120, 40, 40), A, k)
    for yy in (-30, -60, -90): _line(o, cam, [R(-150, yy), R(150, yy)], (160, 64, 60), 5 * s, A)
    if buhar > 0:
        for i in range(3):
            u = (t * .7 + i / 3) % 1
            xs = [cx + (-50 + i * 50) * s + 30 * s * math.sin(u * 8 + i + j * .6) for j in range(6)]
            ys = [yb - (960 + j * 34 + u * 160) * s for j in range(6)]
            _line(o, cam, list(zip(xs, ys)), BEYAZ, 14 * s, int(A * buhar * math.sin(math.pi * u)))


def isi_ok(o, cam, t, t0, t1, p0, p1, renk=KIRMIZI, kalin=12):
    ef_ok(o, t, t0, t1, p0, p1, cam=cam, renk=renk, kalin=kalin)


def carpi(o, cam, xy, r, A=255):
    x, y = xy
    _line(o, cam, [(x - r, y - r), (x + r, y + r)], KIRMIZI, 12, A); _line(o, cam, [(x - r, y + r), (x + r, y - r)], KIRMIZI, 12, A)


def dalga(o, cam, p0, p1, u, A=255, renk=TURUNCU, kal=9, n=5, gen=18):
    """p0'dan p1'e u (0-1) kadar uzamış dalgalı ışınım çizgisi, ucunda ok başı."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    v = p1 - p0; L = np.linalg.norm(v); e = v / max(L, 1); nrm = np.array([-e[1], e[0]])
    m = max(2, int(40 * u))
    pts = [p0 + v * (i / 40) + nrm * gen * math.sin(i / 40 * n * 2 * math.pi) for i in range(m + 1)]
    if len(pts) > 1:
        _line(o, cam, pts, renk, kal, A)
        q = cam(np.array([pts[-1], pts[-1] - e * 60], np.float32)).astype(int)
        cv2.arrowedLine(o, tuple(q[1]), tuple(q[0]), renk + (A,), max(2, int(kal * _sc(cam))), cv2.LINE_AA, tipLength=.9)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    PL = []
    yuk = lambda t, t0, t1: ease(min(1, max(0, (t - t0) / max(t1 - t0, .1))))
    TX, TY, TS = 640, 1735, 1.0          # kanca termosu (zemin üstünde)

    # 0) KANCA: tek büyük nesne, termos kesiti; kapak hafif kalkık, buhar; boşlukta sönük noktalar
    def kanca(o, t, cam):
        termos(o, cam, TX, TY, TS, kapak_kalk=.15, t=t, buhar=.7)
        ef_etiket(o, t, W('hiçlik') - .15, c[1] + .1, (TX + 340, TY - 520), 'boşluk', cam, BOS, 54)
        a = _fade(t, W('hiçlik') - .15, c[1] + .1, .2)
        if a > 0: _line(o, cam, [(TX + 260, TY - 520), (TX + 215, TY - 520)], BEYAZ, 8, int(255 * a))
    PL.append(Plan(c[0], c[1], ZEMIN, [(0, 640, 960, 1.0), (1.45, 640, 1000, 1.06), (c[1], 640, 1080, 1.2)], efektler=[kanca]))

    # 1) Sıcak çay ısısını üç yoldan kaybeder: kahvede çay bardağı, buhar, 1-2-3 rozetleri
    def ef1(o, t, cam):
        for i, (yz, xy) in enumerate([('1', (1730, 1060)), ('2', (1960, 960)), ('3', (2190, 1060))]):
            a = _fade(t, W('üç') - .1 + i * .12, c[2] + .1, .18)
            if a > 0: over_paste(o, etiket_img(yz, 96, (255, 255, 255), KIRMIZI), *cam(np.array([xy], np.float32))[0], a)
    PL.append(Plan(c[1], c[2], KAHVE, [(c[1], 1900, 1260, 1.55), (c[2], 1930, 1250, 1.66)],
        efektler=[ef1, lambda o, t, cam: ef_etiket(o, t, W('kaybeder') - .2, c[2] + .1, (1960, 1640), 'ısı kaçar', cam, KIRMIZI, 56)]))

    # 2) Birincisi dokunarak: Emre bardağı tutmuş, eli yanıyor (komik an); sıcaklık bardaktan ele geçen kırmızı oklar
    t_el = W('eline') - .25
    def ef2(o, t, cam):
        if t > t_el:
            for i in range(3):
                u = (t * 2 + i / 3) % 1
                _line(o, cam, [(1250 + i * 60, 760 - u * 90), (1270 + i * 60, 720 - u * 90), (1250 + i * 60, 680 - u * 90)], KIRMIZI, 9, int(255 * (1 - u)))
    PL.append(Plan(c[2], c[3], KAHVE, [(c[2], 1300, 1180, 1.32), (c[3], 1320, 1170, 1.4)],
        karakterler=[K('emre', [(c[2], 'dur'), (t_el, 'yandi')], 1320, 1960, 1500, hareket=[(c[2], 'nefes'), (t_el, 'titre')])],
        efektler=[ef2, lambda o, t, cam: ef_etiket(o, t, W('dokunarak') - .2, c[3] + .1, (1320, 560), '1  dokunma', cam, KIRMIZI, 58)]))

    # 3) İkincisi havayla: bardağın üstünde ısınan hava kalkar (kırmızı), yanlardan soğuk hava gelir (mavi)
    t_k, t_s = W('kalkar') - .2, W('soğuk') - .2
    def ef3(o, t, cam):
        for i in range(4):
            u = (t * .9 + i / 4) % 1
            if t > t_k: _circ(o, cam, (1960 + 40 * math.sin(i * 2 + u * 6), 1080 - 380 * u), 24, (255, 170, 150), int(255 * math.sin(math.pi * u)), 4)
            if t > t_s:
                _circ(o, cam, (1620 + 300 * u, 1100 + 20 * math.sin(i)), 22, HAVA, int(255 * math.sin(math.pi * u)), 4)
                _circ(o, cam, (2300 - 300 * u, 1100 + 20 * math.cos(i)), 22, HAVA, int(255 * math.sin(math.pi * u)), 4)
    PL.append(Plan(c[3], c[4], KAHVE, [(c[3], 1960, 1150, 1.75), (c[4], 1960, 1140, 1.85)],
        efektler=[ef3,
                  lambda o, t, cam: ef_ok(o, t, t_k, c[4] + .1, (1960, 1000), (1960, 760), cam=cam, renk=KIRMIZI, kalin=14),
                  lambda o, t, cam: ef_ok(o, t, t_s, c[4] + .1, (1640, 1180), (1800, 1180), cam=cam, renk=MAVI, kalin=12),
                  lambda o, t, cam: ef_ok(o, t, t_s, c[4] + .1, (2280, 1180), (2120, 1180), cam=cam, renk=MAVI, kalin=12),
                  lambda o, t, cam: ef_etiket(o, t, W('havayla') - .2, c[4] + .1, (1960, 680), '2  hava', cam, MAVI, 58)]))

    # 4) Termosta iç içe iki şişe, aradaki hava çekilmiş: kesit; boşluktaki hava hücreleri dışarı çekilip kaybolur
    t_ce = W('çekilmiş') - .3
    def ef4(o, t, cam):
        termos(o, cam, TX, TY, TS, t=t, yildiz=yuk(t, t_ce + .4, t_ce + 1))
        rng = np.random.default_rng(9)
        for i in range(16):
            yy = rng.uniform(-740, -140); side = -1 if i % 2 else 1
            u = yuk(t, t_ce + i * .03, t_ce + .6 + i * .03)
            x = TX + side * (194 + u * 260) * TS; y = TY + (yy - u * 200) * TS
            if u < 1: _circ(o, cam, (x, y), 13, HAVA, int(255 * (1 - u)), 3)
        if t > t_ce:
            for side in (-1, 1): ef_ok(o, t, t_ce, c[5] + .1, (TX + side * 230, TY - 420), (TX + side * 400, TY - 520), cam=cam, renk=MAVI, kalin=10)
    PL.append(Plan(c[4], c[5], ZEMIN, [(c[4], 640, 1200, 1.08), (c[5], 640, 1190, 1.14)],
        efektler=[ef4,
                  lambda o, t, cam: ef_etiket(o, t, W('şişe') - .2, c[5] + .1, (TX - 360, TY - 820), 'dış şişe', cam, MERCAN, 46),
                  lambda o, t, cam: ef_etiket(o, t, W('şişe') + .1, c[5] + .1, (TX + 340, TY - 1010), 'iç şişe', cam, (120, 130, 150), 46),
                  lambda o, t, cam: ef_etiket(o, t, t_ce + .2, c[5] + .1, (TX, TY - 1110), 'hava yok', cam, BOS, 54)]))

    # 5) Hava yoksa ısıyı taşıyacak hiçbir şey yok: çaydan çıkan ısı okları boşlukta durur, kırmızı çarpı
    t_ta = W('taşıyacak') - .2
    def ef5(o, t, cam):
        termos(o, cam, TX, TY, 1.25, t=t)
        for i, yy in enumerate((-560, -360)):
            for side in (-1, 1):
                ef_ok(o, t, t_ta + i * .1, c[6] + .1, (TX + side * 60 * 1.25, TY + yy * 1.25), (TX + side * 165 * 1.25, TY + yy * 1.25), cam=cam, renk=KIRMIZI, kalin=12)
                if t > t_ta + .5 + i * .1: carpi(o, cam, (TX + side * 195 * 1.25, TY + yy * 1.25), 24)
    PL.append(Plan(c[5], c[6], ZEMIN, [(c[5], 640, 1180, 1.25), (c[6], 640, 1180, 1.32)],
        efektler=[ef5, lambda o, t, cam: ef_etiket(o, t, W('hiçbir', 1) - .1, c[6] + .1, (640, 790), 'ısı geçemez', cam, KIRMIZI, 56)]))

    # 6) Üçüncü yol ışınım: kahvedeki bardaktan dört yana dalgalı turuncu ışınım
    t_is = W('ışınım') - .2
    def ef6(o, t, cam):
        for i, ang in enumerate((-160, -120, -60, -20, 200, 340)):
            u = yuk(t, t_is + i * .06, t_is + .9 + i * .06)
            a = math.radians(ang)
            dalga(o, cam, (1960 + 120 * math.cos(a), 1230 + 140 * math.sin(a)), (1960 + 440 * math.cos(a), 1230 + 440 * math.sin(a)), u, n=4, gen=14)
    PL.append(Plan(c[6], c[7], KAHVE, [(c[6], 1960, 1180, 1.6), (c[7], 1960, 1180, 1.7)],
        efektler=[ef6, lambda o, t, cam: ef_etiket(o, t, t_is, c[7] + .1, (1960, 700), '3  ışınım', cam, TURUNCU, 58)]))

    # 7) Ayna gibi parlak duvarlar geri yansıtır: kesit, dalga gümüş duvara çarpıp çaya döner; duvarlar parlar
    t_ay, t_ge = W('ayna') - .2, W('geri') - .3
    S7 = 1.25
    def ef7(o, t, cam):
        termos(o, cam, TX, TY, S7, t=t, parla=yuk(t, t_ay, t_ay + .3))
        for i, yy in enumerate((-560, -380, -220)):
            for side in (-1, 1):
                y = TY + yy * S7
                u = yuk(t, c[7] + .1 + i * .08, t_ge)
                dalga(o, cam, (TX + side * 40 * S7, y), (TX + side * 160 * S7, y - 50), u, n=3, gen=10)
                v = yuk(t, t_ge, t_ge + .7)
                if v > 0: dalga(o, cam, (TX + side * 160 * S7, y - 50), (TX + side * 30 * S7, y - 100), v, renk=SARI, n=3, gen=10)
    PL.append(Plan(c[7], c[8], ZEMIN, [(c[7], 640, 1220, 1.3), (c[8], 640, 1220, 1.38)],
        efektler=[ef7, lambda o, t, cam: ef_etiket(o, t, t_ay, c[8] + .1, (640, 790), 'ayna gibi duvar', cam, (120, 130, 150), 54)]))

    # 8) Peki yine de neden soğuyor?: kış durağında Emre şaşkın, bankta küçük termos
    PL.append(Plan(c[8], c[9], DURAK, [(c[8], 1250, 1250, 1.3), (c[9], 1270, 1240, 1.38)],
        karakterler=[K('emre', 'saskin', 1480, 1880, 1250, hareket='nefes')],
        efektler=[lambda o, t, cam: termos(o, cam, 1060, 1335, .24, kesit=False, t=t),
                  lambda o, t, cam: ef_etiket(o, t, W('soğuyor') - .3, c[9] + .1, (1060, 980), 'neden?', cam, MAVI, 60)]))

    # 9) Isı kapaktan ve iki şişenin birleştiği boyundan sızar: üst yarı yakın plan, sızan küçük kırmızı oklar
    t_ka, t_bo = W('kapaktan') - .2, W('boyundan') - .2
    S9 = 1.0
    def ef9(o, t, cam):
        termos(o, cam, TX, TY + 240, S9, t=t)
        top = TY + 240 - 940 * S9
        for i in range(3):
            u = (t * 1.2 + i / 3) % 1
            if t > t_ka: _line(o, cam, [(TX - 80 + i * 80, top - 140 - u * 120), (TX - 70 + i * 80, top - 175 - u * 120), (TX - 80 + i * 80, top - 210 - u * 120)], KIRMIZI, 9, int(255 * (1 - u)))
        if t > t_bo:
            for side in (-1, 1):
                ef_ok(o, t, t_bo, c[10] + .1, (TX + side * 120, top + 60), (TX + side * 300, top + 10), cam=cam, renk=KIRMIZI, kalin=12)
    PL.append(Plan(c[9], c[10], ZEMIN, [(c[9], 640, 900, 1.45), (c[10], 640, 890, 1.55)],
        efektler=[ef9,
                  lambda o, t, cam: ef_etiket(o, t, t_ka, c[10] + .1, (TX, TY + 240 - 940 - 360), 'kapak', cam, KIRMIZI, 52),
                  lambda o, t, cam: ef_etiket(o, t, t_bo, c[10] + .1, (TX + 330, TY + 240 - 940 + 140), 'boyun', cam, KIRMIZI, 52)]))

    # 10) Aynı boşluk buzlu suyu da soğuk tutar: kesitte buzlu su; dışarıdaki ısı okları boşlukta durur
    t_bz = W('buzlu') - .2
    def ef10(o, t, cam):
        termos(o, cam, TX, TY, TS, icerik='buz', t=t)
        for i, yy in enumerate((-560, -320)):
            for side in (-1, 1):
                ef_ok(o, t, t_bz + .3 + i * .1, c[11] + .1, (TX + side * 470, TY + yy * TS), (TX + side * 270, TY + yy * TS), cam=cam, renk=KIRMIZI, kalin=12)
                if t > t_bz + .8 + i * .1: carpi(o, cam, (TX + side * 240, TY + yy * TS), 24)
    PL.append(Plan(c[10], c[11], ZEMIN, [(c[10], 640, 1200, 1.08), (c[11], 640, 1190, 1.14)],
        efektler=[ef10, lambda o, t, cam: ef_etiket(o, t, t_bz, c[11] + .1, (TX, TY - 1110), 'soğuk de kalır', cam, MAVI, 54)]))

    # 11) DÖNGÜ: kanca kadrajı; boşluk etiketi "hiçlik"
    t_hb = W('hiçbir', 2) - .15
    def ef11(o, t, cam):
        termos(o, cam, TX, TY, TS, kapak_kalk=.15, t=t, buhar=.7)
        ef_etiket(o, t, t_hb, son, (TX + 340, TY - 520), 'boşluk', cam, BOS, 54)
        a = _fade(t, t_hb, son + 1, .2)
        if a > 0: _line(o, cam, [(TX + 260, TY - 520), (TX + 215, TY - 520)], BEYAZ, 8, int(255 * a))
    PL.append(Plan(c[11], son, ZEMIN, [(c[11], 640, 1080, 1.2), (son, 640, 960, 1.0)], efektler=[ef11]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:12]]
    cues.append({'t': round(t_el + .05, 3), 'type': 'boom'})
    return {
        'planlar': PL,
        'sure': son,
        'kapak': {'dev': 'termos', 'alt': 'çay neden soğumaz?', 'until': 1.45, 'y': .15},
        'sarsinti': [(t_el + .05, 5)],
        'kartlar': [(c[8] + .2, c[9] - .1, 'Kaynak: Royal Institution', 'Vakum şişesi: James Dewar, 1892', .50)],
        'altyazi_y': .71,
        'cues': cues,
    }
