# Yolcu uçakları neden 10 km yükseklikte uçar? (25 Aralık 2026, 12:00) : çizgi stili, kalıp B (gündelik mühendislik).
# Zemin kodla (arkaplan_ciz.py: gokyuzu-irtifa; y 1800 = 0 km, her km 100 px); kadrodan: emre.
# Uçak, hava molekülleri, irtifa cetveli, yakıt göstergesi ve yoğunluk kutuları bu dosyada kodla çizilir.
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, _fade, ease, etiket_img, over_paste
from yardimci import ef_etiket

GOK = 'gokyuzu-irtifa.png'
KOYU, KIRMIZI, MAVI, SARI, TURUNCU, YESIL = (30, 22, 44), (226, 62, 52), (40, 120, 220), (255, 214, 64), (255, 140, 50), (60, 170, 90)
BEYAZ, GOVDE, KANAT, MERCAN, CAM, HAVA = (250, 250, 252), (240, 242, 248), (176, 184, 200), (236, 96, 78), (70, 110, 160), (214, 236, 255)
KM = lambda k: 1800 - 100 * k


def _sc(cam):
    q = cam(np.array([[0, 0], [100, 0]], np.float32)); return (q[1, 0] - q[0, 0]) / 100


def _poly(o, cam, pts, renk, A=255, kont=6):
    q = cam(np.array(pts, np.float32)).astype(np.int32)
    cv2.fillPoly(o, [q], renk + (A,), cv2.LINE_AA)
    if kont: cv2.polylines(o, [q], True, KOYU + (A,), max(2, int(kont * _sc(cam))), cv2.LINE_AA)


def _line(o, cam, pts, renk, kal, A=255):
    q = cam(np.array(pts, np.float32)).astype(np.int32)
    cv2.polylines(o, [q], False, renk + (A,), max(2, int(kal * _sc(cam))), cv2.LINE_AA)


def _circ(o, cam, xy, r, renk, A=255, kont=5):
    q = cam(np.array([xy], np.float32))[0]; k = _sc(cam)
    c = (int(q[0]), int(q[1])); R = max(2, int(r * k))
    cv2.circle(o, c, R, renk + (A,), -1, cv2.LINE_AA)
    if kont: cv2.circle(o, c, R, KOYU + (A,), max(2, int(kont * k)), cv2.LINE_AA)


def lbl(o, cam, xy, yazi, size=50, zemin=KOYU, A=1.0):
    q = cam(np.array([xy], np.float32))[0]
    over_paste(o, etiket_img(yazi, size, (255, 255, 255), zemin), q[0], q[1], A)


def ucak(o, cam, x, y, L, A=255, egim=0.0, puf=0.0, t=0.0):
    """Yandan yolcu uçağı (sağa bakar). x, y gövde merkezi, L boy, egim derece (+ burun yukarı)."""
    a = math.radians(-egim)
    ca, sa = math.cos(a), math.sin(a)
    T = lambda pts: [(x + (px * ca - py * sa) * L, y + (px * sa + py * ca) * L) for px, py in pts]
    k = 6 * L / 500
    _poly(o, cam, T([(-.30, .0), (-.50, -.05), (-.44, .03), (-.22, .04)]), KANAT, A, k)               # uzak yatay kuyruk
    _poly(o, cam, T([(-.02, -.02), (-.20, -.15), (-.13, -.15), (.10, -.02)]), KANAT, A, k)             # uzak kanat
    govde = [(-.36, -.055)] + [(.36 + .14 * math.cos(u), .055 * -math.sin(u) if u < math.pi / 2 else -.055 * math.sin(u)) for u in []]
    ust = [(-.44, -.05), (.34, -.06)]
    burun = [(.34 + .16 * math.sin(u), -.06 * math.cos(u) + .005) for u in np.linspace(0, math.pi, 14)]
    alt = [(.30, .062), (-.30, .062), (-.42, .03), (-.50, -.03), (-.50, -.05)]
    _poly(o, cam, T(ust + burun + alt), GOVDE, A, k)
    _line(o, cam, T([(-.46, .02), (.44, .025)]), MERCAN, 9 * L / 500, A)                               # şerit
    _poly(o, cam, T([(-.36, -.05), (-.52, -.27), (-.45, -.27), (-.24, -.055)]), MERCAN, A, k)          # dikey kuyruk
    for px in np.arange(-.30, .30, .045):
        _circ(o, cam, T([(px, -.018)])[0], .011 * L, CAM, A, 0)
    _poly(o, cam, T([(.40, -.045), (.46, -.03), (.45, -.015), (.39, -.022)]), CAM, A, k * .7)           # kokpit
    _poly(o, cam, T([(.08, .03), (-.18, .22), (-.09, .225), (.20, .035)]), (200, 206, 220), A, k)      # yakın kanat
    ex, ey = T([(.0, .125)])[0]
    _poly(o, cam, T([(-.07, .095), (.07, .095), (.085, .125), (.07, .155), (-.07, .155), (-.09, .125)]), (214, 218, 230), A, k)
    _poly(o, cam, T([(.06, .1), (.085, .125), (.06, .15), (.05, .125)]), (60, 64, 80), A, k * .6)       # motor ağzı
    if puf > 0:
        for i in range(3):
            u = ((t * 1.6 + i / 3) % 1)
            px, py = T([(-.12 - .25 * u, .13 - .04 * u)])[0]
            _circ(o, cam, (px, py), (.02 + .05 * u) * L, (120, 122, 134), int(A * puf * (1 - u)), 3)


def ucak_burun(x, y, L, egim=0.0):
    a = math.radians(-egim); return (x + .5 * L * math.cos(a), y + .5 * L * math.sin(a))


def hava(o, cam, kutu, n, t, hiz=380, r=13, seed=1, A=255, carp=None):
    """Kutu içinde sola akan hava molekülleri (göreli rüzgâr). carp=(x, y, R): o noktaya gelen molekül kıvılcım yapar."""
    x0, y0, x1, y1 = kutu
    rng = np.random.default_rng(seed)
    W = x1 - x0
    for i in range(n):
        bx, by = rng.uniform(0, W), rng.uniform(y0, y1)
        sp = hiz * rng.uniform(.8, 1.2)
        x = x1 - ((bx + sp * t) % W)
        y = by + 6 * math.sin(t * 3 + i)
        if carp is not None:
            cx, cy, R = carp
            d = math.hypot(x - cx, y - cy)
            if d < R:
                yon = 1 if y >= cy else -1
                y += yon * (R - d) * .9
                if d < R * .5:
                    _line(o, cam, [(x - 18, y - 18), (x + 18, y + 18)], KIRMIZI, 5, A)
                    _line(o, cam, [(x - 18, y + 18), (x + 18, y - 18)], KIRMIZI, 5, A)
        _circ(o, cam, (x, y), r, HAVA, A, 3)


def gosterge(o, cam, cx, cy, R, deger, A=255):
    """Yarım daire yakıt göstergesi; deger 0-1."""
    q = cam(np.array([(cx, cy)], np.float32))[0]; k = _sc(cam); c = (int(q[0]), int(q[1])); r = int(R * k)
    cv2.ellipse(o, c, (r, r), 0, 180, 360, BEYAZ + (A,), -1, cv2.LINE_AA)
    cv2.ellipse(o, c, (r, r), 0, 180, 216, KIRMIZI + (A,), max(3, int(R * .16 * k)), cv2.LINE_AA)
    cv2.ellipse(o, c, (r, r), 0, 180, 360, KOYU + (A,), max(3, int(7 * k)), cv2.LINE_AA)
    cv2.line(o, (c[0] - r, c[1]), (c[0] + r, c[1]), KOYU + (A,), max(3, int(7 * k)), cv2.LINE_AA)
    ang = math.radians(180 + 180 * deger)
    p = (int(c[0] + r * .82 * math.cos(ang)), int(c[1] + r * .82 * math.sin(ang)))
    cv2.line(o, c, p, KIRMIZI + (A,), max(3, int(10 * k)), cv2.LINE_AA)
    cv2.circle(o, c, max(3, int(14 * k)), KOYU + (A,), -1, cv2.LINE_AA)


def cetvel(o, cam, x, A=255, bant=0.0, t=0.0):
    _line(o, cam, [(x, KM(0)), (x, KM(16))], KOYU, 16, A); _line(o, cam, [(x, KM(0)), (x, KM(16))], BEYAZ, 8, A)
    for k in range(0, 17):
        w = 34 if k % 5 == 0 else 18
        _line(o, cam, [(x - w, KM(k)), (x, KM(k))], BEYAZ, 6, A)
    for k in (0, 5, 15):
        lbl(o, cam, (x - 110, KM(k)), f'{k} km', 40, KOYU, A / 255)
    if bant > 0:
        q = cam(np.array([(x - 60, KM(12)), (x + 30, KM(10))], np.float32)).astype(int)
        cv2.rectangle(o, tuple(q[0]), tuple(q[1]), YESIL + (int(A * .55 * bant),), -1, cv2.LINE_AA)
        lbl(o, cam, (x - 170, KM(11)), '10-12 km', 52, YESIL, bant)
    else:
        lbl(o, cam, (x - 110, KM(10)), '10 km', 40, KOYU, A / 255)


def kurz(o, cam, cx, cy, n, renk, yazi, A=255, seed=3):
    """Yoğunluk kutusu: 240x240 kare, içinde n molekül, altında etiket."""
    _poly(o, cam, [(cx - 120, cy - 120), (cx + 120, cy - 120), (cx + 120, cy + 120), (cx - 120, cy + 120)], (255, 255, 255), int(A * .35), 6)
    rng = np.random.default_rng(seed)
    pts = []
    while len(pts) < n:
        p = (rng.uniform(-90, 90), rng.uniform(-90, 90))
        if all(math.hypot(p[0] - a, p[1] - b) > 46 for a, b in pts): pts.append(p)
    for (px, py) in pts: _circ(o, cam, (cx + px, cy + py), 20, HAVA, A, 4)
    lbl(o, cam, (cx, cy + 165), yazi, 44, renk, A / 255)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    PL = []
    yuk = lambda t, t0, t1: ease(min(1, max(0, (t - t0) / max(t1 - t0, .1))))

    # kanca ve döngü: yakın plan uçak, hava molekülleri burnuna çarpıyor (tek büyük nesne)
    UX, UY, UL = 650, 1270, 500
    def kanca_ef(o, t, cam, lift=0.0):
        hava(o, cam, (180, 1020, 1120, 1640), 46, t, hiz=420, r=15, seed=2, carp=(*ucak_burun(UX, UY, UL), 70))
        ucak(o, cam, UX + 6 * math.sin(t * 2), UY + 5 * math.sin(t * 2.6), UL, egim=1.5)
        if lift > 0:
            for x in (560, 640):
                ef_ok(o, t, lift, 99, (x, UY - 90), (x, UY - 210), cam=cam, renk=YESIL, kalin=14)
    CAMK = (640, 1270, 1.62)

    # 0) KANCA
    PL.append(Plan(c[0], c[1], GOK, [(0, *CAMK[:2], 1.74), (c[1], 640, 1275, 1.62)],
        efektler=[lambda o, t, cam: kanca_ef(o, t, cam),
                  lambda o, t, cam: ef_ok(o, t, .5, c[1] + .1, (420, 1260), (340, 1260), cam=cam, renk=KIRMIZI)]))

    # 1) Yere yakın uçarken kalın bir hava duvarını itiyor: alçakta uçak, yoğun moleküller, fren oku.
    t_d = W('duvarını') - .2
    PL.append(Plan(c[1], c[2], GOK, [(c[1], 640, 1290, 1.5), (c[2], 660, 1285, 1.58)],
        efektler=[lambda o, t, cam: hava(o, cam, (240, 760, 1280, 1820), 110, t, hiz=300, r=14, seed=4, carp=(*ucak_burun(620, 1380, 460), 90)),
                  lambda o, t, cam: ucak(o, cam, 620, 1380, 460, egim=1),
                  lambda o, t, cam: ef_ok(o, t, t_d, c[2] + .1, (380, 1380), (230, 1380), cam=cam, renk=KIRMIZI, yazi='fren', yazi_yeri=(300, 1290)),
                  lambda o, t, cam: ef_etiket(o, t, W('kalın') - .1, c[2] + .1, (900, 1060), 'kalın hava', cam, MAVI, 54)]))

    # 2) Her molekül onu frenliyor, motor yakıtı bu frene harcıyor: burun yakın planı, çarpmalar, yakıt düşüyor.
    t_y = W('yakıtı') - .2
    def ef2(o, t, cam):
        hava(o, cam, (500, 1100, 1240, 1560), 40, t, hiz=360, r=16, seed=6, carp=(*ucak_burun(560, 1330, 700), 100))
        ucak(o, cam, 560, 1330, 700, egim=1)
        a = _fade(t, t_y - .2, c[3] + .1, .2)
        if a > 0:
            gosterge(o, cam, 1000, 1130, 120, 1 - .75 * yuk(t, t_y, c[3]), int(255 * a))
            lbl(o, cam, (1000, 1190), 'yakıt', 44, TURUNCU, a)
    PL.append(Plan(c[2], c[3], GOK, [(c[2], 800, 1330, 2.0), (c[3], 820, 1330, 2.1)],
        efektler=[ef2]))

    # 3) On kilometre yukarıda hava üçte biri kadar yoğun: geniş plan, cetvel, uçak tırmanır, yoğunluk kutuları.
    t_on, t_uc = W('yukarıda') - .2, W('üçte') - .2
    def ef3(o, t, cam):
        cetvel(o, cam, 1180)
        u = yuk(t, c[3] + .1, t_on + .5)
        ux, uy = 560 + 140 * u, KM(4) + (KM(10) - KM(4)) * u
        ucak(o, cam, ux, uy, 220, egim=14 * (1 - u) + 1)
        a1 = _fade(t, c[3] + .2, c[4] + .2, .2); a2 = _fade(t, t_uc, c[4] + .2, .2)
        if a1 > 0: kurz(o, cam, 300, 1560, 9, MAVI, 'yerde', int(255 * a1), 3)
        if a2 > 0: kurz(o, cam, 300, 900, 3, YESIL, '10 km', int(255 * a2), 5)
    PL.append(Plan(c[3], c[4], GOK, [(c[3], 640, 960, 1.0), (c[4], 640, 960, 1.03)],
        efektler=[ef3,
                  lambda o, t, cam: ef_etiket(o, t, t_uc, c[4] + .1, (560, 640), '1/3 yoğun', cam, YESIL, 60)]))

    # 4) Fren azalınca aynı yakıtla çok daha uzağa: yüksekte seyrek moleküller, hız çizgileri, gösterge sabit.
    t_uz = W('uzağa') - .3
    def ef4(o, t, cam):
        hava(o, cam, (150, 560, 1280, 1100), 12, t, hiz=520, r=14, seed=8)
        ux = 600 + 40 * yuk(t, c[4], c[5])
        for i in range(4):
            y = 700 + i * 34
            _line(o, cam, [(ux - 380 - i * 30, y), (ux - 260 - i * 30, y)], BEYAZ, 7, 200)
        ucak(o, cam, ux, 740, 480, egim=1)
        gosterge(o, cam, 960, 1050, 95, .78)
        lbl(o, cam, (960, 1100), 'yakıt', 40, TURUNCU)
    PL.append(Plan(c[4], c[5], GOK, [(c[4], 600, 900, 1.7), (c[5], 610, 895, 1.78)],
        efektler=[ef4,
                  lambda o, t, cam: ef_ok(o, t, t_uz, c[5] + .1, (930, 600), (1110, 600), cam=cam, renk=YESIL, yazi='daha uzağa', yazi_yeri=(930, 540))]))

    # 5) Peki daha da yükseğe neden çıkmıyor?: yerde Emre şaşkın bakar, küçük uçak tırmanır, soru işareti.
    def ef5(o, t, cam):
        u = yuk(t, c[5], c[6])
        ucak(o, cam, 420 + 60 * u, 1020 - 160 * u, 200, egim=22)
    PL.append(Plan(c[5], c[6], GOK, [(c[5], 640, 1320, 1.6), (c[6], 660, 1310, 1.68)],
        karakterler=[K('emre', 'saskin', 880, 1905, 820, hareket='nefes')],
        efektler=[ef5,
                  lambda o, t, cam: ef_etiket(o, t, W('yükseğe') - .1, c[6] + .1, (520, 800), 'daha yukarı?', cam, KOYU, 56)]))

    # 6) Çünkü kanadı taşıyan da, motora nefes veren de aynı hava: kanat ve motor yakın plan; kaldırma okları, motora giren hava.
    t_ka, t_ne = W('kanadı') - .1, W('nefes') - .2
    def ef6(o, t, cam):
        hava(o, cam, (300, 1050, 1200, 1500), 34, t, hiz=360, r=16, seed=9)
        ucak(o, cam, 640, 1180, 620, egim=1)
        a = _fade(t, t_ne, c[7] + .1, .2)
        if a > 0:
            for i in range(6):
                u = (t * 1.4 + i / 6) % 1
                _circ(o, cam, (960 - 260 * u, 1258 + 6 * math.sin(i)), 15 * (1 - .4 * u), HAVA, int(255 * a), 3)
    PL.append(Plan(c[6], c[7], GOK, [(c[6], 640, 1230, 1.5), (c[7], 650, 1230, 1.58)],
        efektler=[ef6,
                  lambda o, t, cam: [ef_ok(o, t, t_ka, c[7] + .1, (x, 1420), (x, 1330), cam=cam, renk=YESIL, kalin=14) for x in (540, 610)],
                  lambda o, t, cam: ef_etiket(o, t, t_ka, c[7] + .1, (420, 1440), 'taşır', cam, YESIL, 50),
                  lambda o, t, cam: ef_etiket(o, t, t_ne, c[7] + .1, (880, 1110), 'nefes', cam, MAVI, 50)]))

    # 7) Hava fazla incelirse kanat tutunamaz, motor güç kaybeder: en tepede uçak sallanır, motor puf puf (komik an).
    t_tu, t_gu = W('tutunamaz') - .2, W('güç') - .2
    def ef7(o, t, cam):
        hava(o, cam, (150, 200, 1280, 900), 5, t, hiz=500, r=14, seed=10)
        s = yuk(t, t_tu, t_tu + .4)
        eg = 1 + s * 14 * math.sin(t * 9)
        ucak(o, cam, 640, 480 + s * 30 * math.sin(t * 5), 500, egim=eg, puf=yuk(t, t_gu, t_gu + .2), t=t)
        a = _fade(t, c[7] + .1, t_tu + .1, .2)
        if a > 0:
            for x in (520, 600): ef_ok(o, t, c[7] + .1, t_tu + .1, (x, 700), (x, 640), cam=cam, renk=YESIL, kalin=8)
    PL.append(Plan(c[7], c[8], GOK, [(c[7], 640, 540, 1.8), (c[8], 640, 545, 1.9)],
        efektler=[ef7,
                  lambda o, t, cam: ef_etiket(o, t, W('incelirse') - .1, c[8] + .1, (640, 250), 'çok ince', cam, MAVI, 54),
                  lambda o, t, cam: ef_etiket(o, t, t_gu, c[8] + .1, (640, 780), 'güç yok!', cam, KIRMIZI, 54)]))

    # 8) On ile on iki kilometre, ikisinin tam dengesi: geniş plan, yeşil bant, uçak banda oturur.
    t_b = c[8] + .1
    def ef8(o, t, cam):
        b = yuk(t, t_b, t_b + .5)
        cetvel(o, cam, 1180, bant=b, t=t)
        u = yuk(t, t_b, W('dengesi'))
        ucak(o, cam, 600, KM(14) + (KM(11) - KM(14)) * u, 240, egim=-8 * (1 - u) + 1)
    PL.append(Plan(c[8], c[9], GOK, [(c[8], 640, 960, 1.0), (c[9], 640, 960, 1.04)],
        efektler=[ef8,
                  lambda o, t, cam: ef_etiket(o, t, W('dengesi') - .1, c[9] + .1, (600, KM(11) + 180), 'tam denge', cam, YESIL, 58)]))

    # 9) Yani uçak havadan kaçıyor ama ondan vazgeçemiyor: bantta seyir; arkada küçük fren, altta kaldırma.
    t_ka2, t_va = W('kaçıyor') - .2, W('vazgeçemiyor') - .2
    def ef9(o, t, cam):
        hava(o, cam, (150, 500, 1280, 1050), 22, t, hiz=420, r=14, seed=12)
        ucak(o, cam, 640, 760, 480, egim=1)
    PL.append(Plan(c[9], c[10], GOK, [(c[9], 640, 820, 1.7), (c[10], 640, 815, 1.8)],
        efektler=[ef9,
                  lambda o, t, cam: ef_ok(o, t, t_ka2, c[10] + .1, (430, 760), (360, 760), cam=cam, renk=KIRMIZI, kalin=10),
                  lambda o, t, cam: ef_etiket(o, t, t_ka2, c[10] + .1, (400, 660), 'az fren', cam, KIRMIZI, 46),
                  lambda o, t, cam: [ef_ok(o, t, t_va, c[10] + .1, (x, 930), (x, 850), cam=cam, renk=YESIL, kalin=14) for x in (560, 640)],
                  lambda o, t, cam: ef_etiket(o, t, t_va, c[10] + .1, (900, 940), 'yine taşıyor', cam, YESIL, 46)]))

    # 10) DÖNGÜ: kanca kadrajı; düşman (çarpan moleküller) ve taşıyan (kaldırma okları) aynı hava.
    t_ta = W('taşıyan') - .15
    PL.append(Plan(c[10], son, GOK, [(c[10], 640, 1275, 1.62), (son - .5, 640, 1272, 1.7), (son, *CAMK[:2], 1.74)],
        efektler=[lambda o, t, cam: kanca_ef(o, t, cam, lift=t_ta),
                  lambda o, t, cam: ef_ok(o, t, W('düşmanı') - .1, son, (420, 1260), (340, 1260), cam=cam, renk=KIRMIZI)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:11]]
    cues.append({'t': round(t_gu + .1, 3), 'type': 'boom'})
    return {
        'planlar': PL,
        'sure': son,
        'kapak': {'dev': 'uçaklar', 'alt': "neden 10 km'de uçar?", 'until': 1.45, 'y': .15},
        'sarsinti': [(t_gu + .1, 6)],
        'kartlar': [(c[4] + .3, c[5] - .1, 'NASA atmosfer modeli', "10 km'de hava yoğunluğu yerdekinin %34'ü", .55),
                    (c[8] + .5, c[9] - .1, 'Kaynak: FAA, NASA', 'İnce hava: az sürtünme, az itki ve taşıma', .58)],
        'altyazi_y': .71,
        'cues': cues,
    }
