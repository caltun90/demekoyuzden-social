# Mikrodalga fırın yemeği nasıl ısıtıyor? (24 Aralık 2026, 12:00) : çizgi stili, kalıp B (gündelik mühendislik).
# Zeminler kodla (arkaplan_ciz.py: mutfak-mikrodalga, mikrodalga-zemin); kadrodan: emre.
# Kâse kesiti, su molekülleri, dalga, fırın kesiti, tabak ve köfte kesiti bu dosyada kodla çizilir.
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, ef_yukselen, _fade, ease
from yardimci import ef_etiket

MUTFAK, ZEMIN = 'mutfak-mikrodalga.png', 'mikrodalga-zemin.png'
KOYU, KIRMIZI, MAVI, SARI, TURUNCU, YESIL = (30, 22, 44), (226, 62, 52), (40, 120, 220), (255, 214, 64), (255, 140, 50), (60, 170, 90)
BEYAZ, SERAMIK, CORBA, CORBA2, BUZ = (250, 250, 252), (232, 236, 246), (238, 128, 52), (250, 170, 70), (120, 190, 255)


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


def molekul(o, cam, x, y, r, aci, A=255, isareti=False, sicak=0.0):
    """Su molekülü: kırmızı O (eksi), iki beyaz H (artı). aci: O->H yönünün derecesi (0 = aşağı)."""
    a = math.radians(aci)
    for s in (-1, 1):
        b = a + s * math.radians(52)
        hx, hy = x + math.sin(b) * r * 1.3, y + math.cos(b) * r * 1.3
        _line(o, cam, [(x, y), (hx, hy)], KOYU, r * .22, A)
        _circ(o, cam, (hx, hy), r * .6, BEYAZ, A, r * .09)
        if isareti: _plus(o, cam, hx, hy, r * .28, A)
    oc = tuple(int(KIRMIZI[i] + (255 - KIRMIZI[i]) * .25 * sicak) for i in range(3))
    _circ(o, cam, (x, y), r, oc, A, r * .1)
    if isareti: _line(o, cam, [(x - r * .4, y), (x + r * .4, y)], BEYAZ, r * .16, A)


def _plus(o, cam, x, y, s, A):
    _line(o, cam, [(x - s, y), (x + s, y)], KOYU, s * .5, A); _line(o, cam, [(x, y - s), (x, y + s)], KOYU, s * .5, A)


def kase(o, cam, cx, cy, w, sicak=1.0, A=255, tabak=SERAMIK):
    """Kâse kesiti (cy = çorba yüzeyi): seramik çanak, içinde çorba, altında tabak."""
    h = w * .5
    dis = [(cx - w * .55, cy - 20)] + [(cx + w * .55 * math.cos(math.pi * u), cy + h * math.sin(math.pi * u)) for u in np.linspace(1, 0, 24)][::-1]
    dis = [(cx - w * .55, cy - 20)] + [(cx - w * .55 * math.cos(math.pi * u), cy - 20 + (h + 20) * math.sin(math.pi * u)) for u in np.linspace(0, 1, 30)] + [(cx + w * .55, cy - 20)]
    _poly(o, cam, dis, SERAMIK, A, 7)
    ic = [(cx - w * .48 * math.cos(math.pi * u), cy + (h - 26) * math.sin(math.pi * u)) for u in np.linspace(0, 1, 30)]
    renk = tuple(int(BUZ[i] + (CORBA[i] - BUZ[i]) * sicak) for i in range(3))
    _poly(o, cam, ic, renk, A, 5)
    # tabak
    _poly(o, cam, [(cx - w * .78, cy + h + 2), (cx + w * .78, cy + h + 2), (cx + w * .66, cy + h + 34), (cx - w * .66, cy + h + 34)], tabak, A, 6)


def kase_molekuller(o, cam, cx, cy, w, t, hiz, A=255, r=26, sicak=1.0, n=14):
    rng = np.random.default_rng(3)
    h = w * .5
    for i in range(n):
        u = rng.uniform(.12, .88); v = rng.uniform(.2, .85)
        x = cx - w * .44 + w * .88 * u
        ymax = cy + (h - 40) * math.sin(math.pi * u)
        y = cy + 40 + (ymax - cy - 60) * v
        if ymax - cy < 100: continue
        aci = rng.uniform(0, 360) + hiz(t) * (1 if i % 2 else -1) + 40 * math.sin(t * 25 + i) * min(1, abs(hiz(t)) / 400 + .0)
        molekul(o, cam, x, y, r, aci, A, sicak=sicak)


def dalga(o, cam, x, y0, y1, t, A=255, gen=60, boy=150, renk=SARI, faz=0.0):
    """Yukarıdan aşağı ilerleyen dikey dalga çizgisi."""
    ys = np.linspace(y0, y1, 90)
    xs = x + gen * np.sin((ys - y0) / boy * 2 * math.pi - t * 14 + faz)
    pts = list(zip(xs, ys))
    _line(o, cam, pts, KOYU, 16, A); _line(o, cam, pts, renk, 9, A)
    q = cam(np.array([pts[-1], pts[-4]], np.float32))
    d = q[0] - q[1]; d = d / (np.linalg.norm(d) + 1e-6)
    cv2.arrowedLine(o, (int(q[1][0]), int(q[1][1])), (int(q[0][0] + d[0] * 20), int(q[0][1] + d[1] * 20)), renk + (A,), max(3, int(10 * _sc(cam))), cv2.LINE_AA, tipLength=1.0)


def isi(o, cam, x, y, t, A=255, boy=90):
    for k in range(3):
        xs = x + (k - 1) * 40
        ys = np.linspace(y, y - boy, 20)
        pts = list(zip(xs + 12 * np.sin(ys / 18 + t * 8 + k), ys))
        _line(o, cam, pts, (255, 236, 220), 8, int(A * .8))


def kofte(o, cam, cx, cy, R, soguk=1.0, A=255, bant=0.0):
    """Köfte kesiti: dış kabuk kahverengi, iç halka ısınmış, ortası soğuk (mavi)."""
    _circ(o, cam, (cx, cy), R, (150, 86, 50), A, 7)
    _circ(o, cam, (cx, cy), R * .9, (206, 120, 70), A, 0)
    ic = tuple(int((206, 120, 70)[i] + (BUZ[i] - (206, 120, 70)[i]) * soguk) for i in range(3))
    _circ(o, cam, (cx, cy), R * .5, ic, A, 0)
    if bant > 0:
        q = cam(np.array([(cx, cy)], np.float32))[0]; k = _sc(cam)
        cv2.circle(o, (int(q[0]), int(q[1])), int(R * .7 * k), SARI + (int(A * bant),), max(3, int(R * .4 * k)), cv2.LINE_AA)
        _circ(o, cam, (cx, cy), R * .5, ic, int(A * bant), 0)
    rng = np.random.default_rng(8)
    for _ in range(14):
        a = rng.uniform(0, 6.28); d = rng.uniform(.15, .85) * R
        _circ(o, cam, (cx + d * math.cos(a), cy + d * math.sin(a)), 7, (120, 70, 40), A, 0)


def firin_ic(o, cam, t, hiz, A=255):
    """Mutfak arka planındaki fırın camının içinde dönen tabak ve kâse (önden)."""
    w = 300 + 0 * t
    cx, cy = 750, 1300
    ang = hiz * t
    _poly(o, cam, [(cx - 190, cy + 50), (cx + 190, cy + 50), (cx + 170, cy + 80), (cx - 170, cy + 80)], (150, 160, 180), A, 5)   # döner tabla
    off = 30 * math.sin(ang)
    _poly(o, cam, [(cx - 130 + off, cy + 40), (cx + 130 + off, cy + 40), (cx + 100 + off, cy - 80), (cx - 100 + off, cy - 80)], SERAMIK, A, 6)
    _poly(o, cam, [(cx - 100 + off, cy - 80), (cx + 100 + off, cy - 80), (cx + 90 + off, cy - 64), (cx - 90 + off, cy - 64)], CORBA, A, 4)


def firin_kesit(o, cam, t, t_dalga, A=255):
    """Fırın kesiti: gövde, sağ üstte magnetron, dalga kılavuzu, kavite, içinde kâse."""
    _poly(o, cam, [(140, 520), (1140, 520), (1140, 1240), (140, 1240)], (214, 218, 228), A, 8)
    _poly(o, cam, [(190, 640), (1000, 640), (1000, 1200), (190, 1200)], (60, 66, 82), A, 6)
    _poly(o, cam, [(860, 545), (1110, 545), (1110, 625), (860, 625)], (180, 120, 90), A, 6)   # magnetron
    _poly(o, cam, [(560, 600), (900, 600), (900, 640), (560, 640)], (150, 156, 170), A, 4)    # kılavuz
    kase(o, cam, 595, 1000, 360, 1.0, A)
    a = _fade(t, t_dalga, 99, .25)
    if a > 0:
        for i, x in enumerate((420, 600, 780)):
            dalga(o, cam, x, 660, 980, t, int(A * a), 34, 110, faz=i)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    PL = []
    yuk = lambda t, t0, t1: ease(min(1, max(0, (t - t0) / max(t1 - t0, .1))))

    KX, KY, KW = 640, 780, 900      # büyük kâse kesiti (kanca ve döngü)
    hiz_kanca = lambda t: 900 * t

    def buyuk_kase(o, t, cam, hiz, sicak=1.0, isi_a=1.0):
        kase(o, cam, KX, KY, KW, sicak)
        kase_molekuller(o, cam, KX, KY, KW, t, hiz, r=36, sicak=sicak, n=18)
        if isi_a > 0:
            for x in (480, 640, 800): isi(o, cam, x, KY - 40, t, int(255 * isi_a), 110)

    CAM0 = [(0, 640, 960, 1.0), (1.0, 640, 950, 1.05)]

    # 0) KANCA: kâse kesiti, molekül pervaneler hızla dönüyor (tek büyük nesne).
    PL.append(Plan(c[0], c[1], ZEMIN, CAM0 + [(c[1], 640, 945, 1.08)],
        efektler=[lambda o, t, cam: buyuk_kase(o, t, cam, hiz_kanca),
                  lambda o, t, cam: [dalga(o, cam, x, 610, 760, t, 255, 26, 80, faz=x) for x in (400, 880)]]))

    # 1) Mikrodalgada iki dakika: mutfak, camda dönen kâse, ekranda 2:00; çorba kaynıyor, tabak ılık.
    t_k, t_il = W('kaynıyor') - .1, W('ılık') - .1
    def ef1(o, t, cam):
        firin_ic(o, cam, t, 2.2)
        q = cam(np.array([(1115, 1000)], np.float32))[0]
        ef_etiket(o, t, c[1] + .1, c[2] + .1, (1115, 1000), '2:00', cam, (40, 60, 50), 46)
        if t > t_k: isi(o, cam, 750, 1210, t, 255, 120)
    PL.append(Plan(c[1], c[2], MUTFAK, [(c[1], 700, 1180, 1.12), (c[2], 740, 1190, 1.2)],
        karakterler=[K('emre', 'dur', 320, 1900, 1050)],
        efektler=[ef1,
                  lambda o, t, cam: ef_etiket(o, t, t_k, c[2] + .1, (750, 1090), 'kaynıyor', cam, KIRMIZI, 48),
                  lambda o, t, cam: ef_etiket(o, t, t_il, c[2] + .1, (750, 1395), 'tabak ılık', cam, MAVI, 48)]))

    # 2) Magnetron, saniyede 2,45 milyar titreşen dalga yollar: fırın kesiti, dalgalar iner.
    t_m, t_d = W('magnetron') - .1, W('dalga') - .2
    PL.append(Plan(c[2], c[3], ZEMIN, [(c[2], 640, 1180, 1.0), (c[3], 660, 1170, 1.04)],
        efektler=[lambda o, t, cam: firin_kesit(o, cam, t, t_d),
                  lambda o, t, cam: ef_ok(o, t, t_m, c[3] + .1, (985, 420), (985, 540), cam=cam, renk=SARI),
                  lambda o, t, cam: ef_etiket(o, t, t_m, c[3] + .1, (985, 380), 'magnetron', cam, TURUNCU, 54)]))

    # 3) Her su molekülünün bir ucu artı, bir ucu eksi: dev molekül, işaretler.
    t_a, t_e = W('artı') - .1, W('eksidir') - .1
    def ef3(o, t, cam):
        aci = 8 * math.sin(t * 2)
        molekul(o, cam, 640, 860, 170, aci, 255, isareti=True)
    PL.append(Plan(c[3], c[4], ZEMIN, [(c[3], 640, 980, 1.0), (c[4], 640, 970, 1.08)],
        efektler=[ef3,
                  lambda o, t, cam: ef_etiket(o, t, W('su') - .05, c[4] + .1, (640, 520), 'su molekülü', cam, KOYU, 56),
                  lambda o, t, cam: ef_etiket(o, t, t_a, c[4] + .1, (640, 1220), 'artı uç (+)', cam, MAVI, 50),
                  lambda o, t, cam: ef_etiket(o, t, t_e, c[4] + .1, (640, 650), 'eksi uç (−)', cam, KIRMIZI, 50)]))

    # 4) Dalga yön değiştirdikçe molekül peşinden döner: alan oku iner-çıkar, molekül onu izler.
    t4 = c[4] + .1
    def alan(t):
        return math.copysign(1, math.sin((t - t4) * 3.2 * math.pi)) if t > t4 + .2 else 1
    def ef4(o, t, cam):
        f = math.sin((t - t4) * 3.2 * math.pi) if t > t4 else 1
        yon = 1 if f >= 0 else -1
        y0, y1 = (520, 1180) if yon > 0 else (1180, 520)
        _line(o, cam, [(240, y0), (240, y1)], KOYU, 30); _line(o, cam, [(240, y0), (240, y1)], SARI, 18)
        q = cam(np.array([(240, y1 - 60 * yon), (240, y1)], np.float32))
        cv2.arrowedLine(o, tuple(q[0].astype(int)), tuple(q[1].astype(int)), SARI + (255,), max(4, int(20 * _sc(cam))), cv2.LINE_AA, tipLength=1.0)
        hedef = 0 if yon > 0 else 180
        aci = 180 * (1 - (f + 1) / 2)
        molekul(o, cam, 720, 860, 160, aci, 255, isareti=True)
    PL.append(Plan(c[4], c[5], ZEMIN, [(c[4], 640, 960, 1.0), (c[5], 640, 960, 1.04)],
        efektler=[ef4,
                  lambda o, t, cam: ef_etiket(o, t, W('dalga', 2) - .05, c[5] + .1, (240, 440), 'dalga', cam, TURUNCU, 50),
                  lambda o, t, cam: ef_etiket(o, t, W('döner') - .1, c[5] + .1, (720, 1180), 'döner!', cam, KOYU, 56)]))

    # 5) Milyarlarca molekül dönüp sürtünür, sürtünme ısıdır: kalabalık moleküller titrer, sahne ısınır.
    t_s, t_i = W('sürtünür') - .2, W('ısıdır') - .2
    def ef5(o, t, cam):
        rng = np.random.default_rng(11)
        sic = yuk(t, t_s, t_i + .4)
        for i in range(34):
            x = rng.uniform(170, 1110); y = rng.uniform(560, 1220)
            aci = rng.uniform(0, 360) + 520 * t * (1 if i % 2 else -1)
            jx = 8 * math.sin(t * 40 + i) * sic
            molekul(o, cam, x + jx, y, 44, aci, 255, sicak=sic)
        if t > t_i:
            for x in (330, 640, 950): isi(o, cam, x, 520, t, int(255 * yuk(t, t_i, t_i + .3)), 130)
    PL.append(Plan(c[5], c[6], ZEMIN, [(c[5], 640, 900, 1.0), (c[6], 640, 900, 1.08)],
        efektler=[ef5,
                  lambda o, t, cam: ef_etiket(o, t, t_s, c[6] + .1, (640, 450), 'sürtünme', cam, TURUNCU, 56),
                  lambda o, t, cam: ef_etiket(o, t, t_i, c[6] + .1, (640, 1270), '= ısı', cam, KIRMIZI, 60)]))

    # 6) Kuru tabakta su yok denecek kadar az; tabak ısısını çorbadan alır: kâse kesiti, tabak mavi, oklar çorbadan tabağa.
    t_c = W('çorbadan') - .2
    def ef6(o, t, cam):
        kase(o, cam, 640, 700, 760, 1.0, tabak=(170, 210, 250))
        kase_molekuller(o, cam, 640, 700, 760, t, lambda t: 500 * t, r=24, n=12)
        for (a, b) in [((420, 880), (330, 1100)), ((860, 880), (950, 1100))]:
            ef_ok(o, t, t_c, c[7] + .1, a, b, cam=cam, renk=TURUNCU)
    PL.append(Plan(c[6], c[7], ZEMIN, [(c[6], 640, 960, 1.0), (c[7], 640, 960, 1.06)],
        efektler=[ef6,
                  lambda o, t, cam: ef_etiket(o, t, W('kuru') - .05, c[7] + .1, (640, 1180), 'kuru tabak: su yok', cam, MAVI, 48),
                  lambda o, t, cam: ef_etiket(o, t, t_c, c[7] + .1, (640, 470), 'ısı çorbadan', cam, TURUNCU, 50)]))

    # 7) Dalga yemeğin yalnızca 2-3 santimine girer: köfte kesiti, dış bant sarı, derinlik çubuğu.
    t_sa = W('santimine') - .3
    def ef7(o, t, cam):
        kofte(o, cam, 640, 760, 320, soguk=1.0, bant=yuk(t, t_sa - .2, t_sa + .2))
        for x, yy in ((640, 420), (230, 900), (1050, 900)):
            pass
        for i, x in enumerate((470, 640, 810)):
            dalga(o, cam, x, 240, 450, t, 255, 22, 80, faz=i)
        a = _fade(t, t_sa, c[8] + .1, .2)
        if a > 0:
            _line(o, cam, [(640 + 320, 730), (640 + 320, 790)], BEYAZ, 8, int(255 * a))
            _line(o, cam, [(640 + 160, 730), (640 + 160, 790)], BEYAZ, 8, int(255 * a))
            _line(o, cam, [(640 + 160, 760), (640 + 320, 760)], BEYAZ, 8, int(255 * a))
    PL.append(Plan(c[7], c[8], ZEMIN, [(c[7], 640, 950, 1.0), (c[8], 640, 950, 1.06)],
        efektler=[ef7,
                  lambda o, t, cam: ef_etiket(o, t, t_sa, c[8] + .1, (840, 690), '2-3 cm', cam, KOYU, 46)]))

    # 8) Ortası kenardan sızan ısıyla ısınır; köftenin ortası soğuk kalabilir: Emre köfteyi ısırır, ortası buz (komik an).
    t_o, t_kf = W('ortası') - .1, W('köftenin') - .1
    def ef8(o, t, cam):
        kofte(o, cam, 760, 1050, 170, soguk=1.0)
        for a in range(0, 360, 60):
            r0, r1 = 160, 100
            p0 = (760 + r0 * math.cos(math.radians(a)), 1050 + r0 * math.sin(math.radians(a)))
            p1 = (760 + r1 * math.cos(math.radians(a)), 1050 + r1 * math.sin(math.radians(a)))
            ef_ok(o, t, t_o, c[9] + .1, p0, p1, cam=cam, renk=TURUNCU, kalin=10)
    PL.append(Plan(c[8], c[9], MUTFAK, [(c[8], 660, 1150, 1.25), (c[9], 680, 1140, 1.35)],
        karakterler=[K('emre', [(c[8], 'dur'), (t_kf, 'saskin')], 420, 1900, 1100, hareket=[(c[8], 'nefes'), (t_kf, 'titre')])],
        efektler=[ef8,
                  lambda o, t, cam: ef_etiket(o, t, W('soğuk') - .1, c[9] + .1, (760, 830), 'ortası buz!', cam, MAVI, 54)]))

    # 9) Yani mikrodalga yemeği değil, içindeki suyu ısıtıyor: kâse, yalnızca moleküller parlar.
    t_su = W('suyu') - .2
    def ef9(o, t, cam):
        p = yuk(t, t_su, t_su + .4)
        kase(o, cam, 640, 740, 800, 1.0)
        kase_molekuller(o, cam, 640, 740, 800, t, lambda t: 700 * t, r=28 + 8 * p, n=14, sicak=p)
    PL.append(Plan(c[9], c[10], ZEMIN, [(c[9], 640, 980, 1.0), (c[10], 640, 970, 1.06)],
        efektler=[ef9,
                  lambda o, t, cam: ef_etiket(o, t, t_su, c[10] + .1, (640, 460), 'sadece suyu', cam, TURUNCU, 56)]))

    # 10) Döngü: kanca kadrajı; kapağı açtığın anda moleküller yavaşlayıp duruyor, ısı dumanı kalıyor.
    t_ac = W('açtığın') - .05
    t_dur = W('duruyor') + .2
    def hiz10(t):
        # açısal konum: t_ac'a kadar 900 der/sn, sonra yavaşlar ve durur
        if t < t_ac: return 900 * t
        u = min(1, (t - t_ac) / max(t_dur - t_ac, .2))
        return 900 * t_ac + 900 * (t_dur - t_ac) * (u - u * u / 2)
    PL.append(Plan(c[10], son, ZEMIN, [(c[10], 640, 945, 1.08), (son - .6, 640, 955, 1.03), (son, 640, 960, 1.0)],
        efektler=[lambda o, t, cam: buyuk_kase(o, t, cam, hiz10),
                  lambda o, t, cam: [dalga(o, cam, x, 610, 760, t, int(255 * (1 - yuk(t, t_ac, t_ac + .3))), 26, 80, faz=x) for x in (400, 880)]]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:11]]
    cues.append({'t': round(t_kf + .1, 3), 'type': 'boom'})
    return {
        'planlar': PL,
        'sure': son,
        'kapak': {'dev': 'mikrodalga', 'alt': 'yemeği nasıl ısıtıyor?', 'until': 1.45, 'y': .15},
        'sarsinti': [(t_kf + .1, 8)],
        'kartlar': [(c[2] + .4, c[3] - .1, 'Fırın frekansı: 2,45 GHz', 'Saniyede yaklaşık 2,45 milyar titreşim', .62),
                    (c[7] + .3, c[8] - .1, 'Kaynak: USDA, Virginia Tech', 'Dalga yaklaşık 2,5 cm derine iner', .58)],
        'altyazi_y': .71,
        'cues': cues,
    }
