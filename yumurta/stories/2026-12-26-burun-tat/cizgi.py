# Burnunu tutunca yemeğin tadı neden kaybolur? (26 Aralık 2026, 19:00) : çizgi stili, kalıp A (izleyici dener).
# Zeminler: cilek-masa, salon-aksam, burun-kesit (kadrodan), dil-zemin (kodla, arkaplan_ciz.py); karakter: emre (dur, burun, saskin, battaniye).
# Çileğin rengi solup geri gelmesi (cilek-masa'dan maskeyle), dil, beş tat rozeti, koku yolu ve ikonlar bu dosyada kodla çizilir.
import math, os
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_ok, ef_koku, _fade, ease, etiket_img, over_paste
from yardimci import ef_etiket

CILEK, SALON, KESIT, DIL = 'cilek-masa.png', 'salon-aksam.png', 'burun-kesit.png', 'dil-zemin.png'
KOYU, KIRMIZI, MAVI, SARI, TURUNCU, YESIL, MOR = (30, 22, 44), (226, 62, 52), (40, 120, 220), (255, 214, 64), (255, 140, 50), (60, 170, 90), (150, 90, 200)
BEYAZ, PEMBE, PEMBE2 = (250, 250, 252), (236, 120, 132), (210, 88, 104)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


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


# ---- gri çilek: cilek-masa.png'deki çileğin (kırmızı ve yeşil pikseller) gri hâli, RGBA, dünya kutusu GK
GK = (960, 380, 2020, 1300)
def _gri_cilek():
    im = cv2.imread(os.path.join(ROOT, 'arkaplan', CILEK)); s = 1920 / im.shape[0]
    x0, y0, x1, y1 = [int(v / s) for v in GK]
    cr = im[y0:y1, x0:x1]
    hsv = cv2.cvtColor(cr, cv2.COLOR_BGR2HSV)
    m = ((hsv[:, :, 1] > 70) & (hsv[:, :, 2] > 40)).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    m = cv2.dilate(m, np.ones((7, 7), np.uint8))
    m = cv2.GaussianBlur(m, (0, 0), 1.2)
    g = cv2.cvtColor(cr, cv2.COLOR_BGR2GRAY).astype(np.float32)
    g = np.clip(g * .55 + 95, 0, 255).astype(np.uint8)
    rgba = np.dstack([g, g, g, m])
    return rgba
GRI = _gri_cilek()


def gri_ust(o, cam, a):
    if a <= 0: return
    q = cam(np.array([GK[:2], GK[2:]], np.float32))
    w, h = int(q[1, 0] - q[0, 0]), int(q[1, 1] - q[0, 1])
    if w < 4 or h < 4: return
    img = cv2.resize(GRI, (w, h), interpolation=cv2.INTER_LINEAR)
    over_paste(o, img, (q[0, 0] + q[1, 0]) / 2, (q[0, 1] + q[1, 1]) / 2, a)


def lbl(o, cam, xy, yazi, size=50, zemin=KOYU, A=1.0):
    q = cam(np.array([xy], np.float32))[0]
    over_paste(o, etiket_img(yazi, size, (255, 255, 255), zemin), q[0], q[1], A)


def dil(o, cam, cx, cy, s=1.0, A=255):
    pts = []
    for a in np.linspace(0, 2 * math.pi, 60):
        x = math.cos(a) * 300; y = math.sin(a) * 420
        if y < 0: y *= .55; x *= 1.08
        pts.append((cx + x * s, cy + y * s))
    _poly(o, cam, pts, PEMBE, A, 8 * s)
    _line(o, cam, [(cx, cy - 200 * s), (cx, cy + 300 * s)], PEMBE2, 10 * s, A)
    rng = np.random.default_rng(2)
    for _ in range(60):
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(0, .85)
        x, y = math.cos(a) * 270 * r, math.sin(a) * 380 * r
        if y < 0: y *= .55
        _circ(o, cam, (cx + x * s, cy + y * s), 7 * s, (246, 160, 170), A, 0)


def cilek_ikon(o, cam, cx, cy, s, A=255):
    pts = [(cx + 120 * s * math.sin(a) * (1 - .25 * math.cos(a)), cy + (-30 + 150 * (1 - math.cos(a)) * .5) * s) for a in np.linspace(-math.pi, math.pi, 40)]
    pts = [(cx + 110 * s * math.cos(a), cy + (-10 + 60 * math.sin(a)) * s) if math.sin(a) < 0 else (cx + 110 * s * math.cos(a) * (1 - .55 * math.sin(a)), cy + (-10 + 190 * math.sin(a)) * s) for a in np.linspace(0, 2 * math.pi, 50)]
    _poly(o, cam, pts, (226, 50, 56), A, 6 * s)
    for i in range(9):
        x, y = cx + ((i % 3) - 1) * 52 * s * (1 - (i // 3) * .25), cy + (30 + (i // 3) * 50) * s
        _circ(o, cam, (x, y), 6 * s, SARI, A, 0)
    for k in range(5):
        a = math.radians(-90 + (k - 2) * 38)
        _poly(o, cam, [(cx, cy - 60 * s), (cx + math.cos(a) * 90 * s - 18 * s, cy - 60 * s + math.sin(a) * 50 * s), (cx + math.cos(a) * 90 * s + 18 * s, cy - 60 * s + math.sin(a) * 50 * s)], (80, 170, 80), A, 4 * s)


def nane_ikon(o, cam, cx, cy, s, A=255):
    pts = [(cx + 80 * s * math.sin(a), cy - 130 * s * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 40)]
    _poly(o, cam, pts, (70, 180, 110), A, 6 * s)
    _line(o, cam, [(cx, cy - 120 * s), (cx, cy + 150 * s)], (40, 120, 70), 6 * s, A)
    for k in (-1, 1):
        for j in range(3):
            y = cy + (-60 + j * 50) * s
            _line(o, cam, [(cx, y + 20 * s), (cx + k * 55 * s, y - 15 * s)], (40, 120, 70), 4 * s, A)


def kahve_ikon(o, cam, cx, cy, s, A=255, t=0.0):
    _poly(o, cam, [(cx - 100 * s, cy - 80 * s), (cx + 100 * s, cy - 80 * s), (cx + 80 * s, cy + 110 * s), (cx - 80 * s, cy + 110 * s)], (246, 240, 230), A, 6 * s)
    _poly(o, cam, [(cx - 92 * s, cy - 70 * s), (cx + 92 * s, cy - 70 * s), (cx + 88 * s, cy - 40 * s), (cx - 88 * s, cy - 40 * s)], (110, 66, 40), A, 0)
    q = cam(np.array([(cx + 110 * s, cy)], np.float32))[0]
    cv2.ellipse(o, (int(q[0]), int(q[1])), (int(38 * s * _sc(cam)), int(48 * s * _sc(cam))), 0, -90, 90, KOYU + (A,), max(3, int(14 * s * _sc(cam))), cv2.LINE_AA)


def koku_akisi(o, cam, t, pts, t0, t1, renkler=(MOR, SARI, YESIL, MAVI), n=9, dur=None, A=1.0):
    """Yol boyunca akan renkli koku molekülleri; dur=(u_dur) verilirse moleküller o noktada birikir."""
    a = _fade(t, t0, t1, .25) * A
    if a <= 0: return
    P = np.array(pts, np.float32)
    seg = np.linalg.norm(P[1:] - P[:-1], axis=1); cum = np.concatenate([[0], np.cumsum(seg)])
    def at(u):
        d = u * cum[-1]; j = int(np.clip(np.searchsorted(cum, d) - 1, 0, len(seg) - 1))
        return P[j] + (P[j + 1] - P[j]) * ((d - cum[j]) / max(seg[j], 1e-6))
    for i in range(n):
        u = ((t - t0) * .35 + i / n) % 1
        if dur is not None: u = min(u, dur - .02 * (i % 4))
        p = at(u)
        _circ(o, cam, (p[0] + 8 * math.sin(t * 4 + i), p[1]), 20, renkler[i % len(renkler)], int(255 * a), 4)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    PL = []
    yuk = lambda t, t0, t1: ease(min(1, max(0, (t - t0) / max(t1 - t0, .1))))

    # 0) KANCA: tek büyük nesne, çilek; "tutunca" ile rengi solar, gri kalır
    t_tu, t_ci = W('tutunca') - .1, W('çıkar') - .2
    def ef0(o, t, cam):
        gri_ust(o, cam, yuk(t, t_tu, t_ci + .2))
        a = _fade(t, t_ci, c[1] + .1, .15)
        if a > 0: ef_etiket(o, t, t_ci, c[1] + .1, (1440, 330), '?', cam, KOYU, 110)
    PL.append(Plan(c[0], c[1], CILEK, [(0, 1440, 870, 1.1), (1.45, 1440, 870, 1.14), (c[1], 1440, 880, 1.2)], efektler=[ef0]))

    # 1) Meyveli bir şeker al, burnunu tut ve çiğne: salonda Emre, şeker; "tut" ile burnunu tutar
    t_t = W('tut') - .1
    PL.append(Plan(c[1], c[2], SALON, [(c[1], 1440, 1150, 1.35), (c[2], 1450, 1140, 1.45)],
        karakterler=[K('emre', [(c[1], 'dur'), (t_t, 'burun')], 1440, 1880, 1350, hareket='nefes')],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('şeker') - .2, t_t + .3, (1180, 700), 'meyveli şeker', cam, KIRMIZI, 54),
                  lambda o, t, cam: ef_etiket(o, t, W('çiğne') - .2, c[2] + .1, (1720, 700), 'çiğne', cam, KOYU, 54)]))

    # 2) Tatlı bir şey var ama ne olduğunu bilemezsin: burnu tutuk Emre, kafasında "tatlı... ama ne?"
    PL.append(Plan(c[2], c[3], SALON, [(c[2], 1440, 900, 1.9), (c[3], 1440, 890, 2.0)],
        karakterler=[K('emre', 'burun', 1440, 1880, 1350, hareket='nefes')],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('tatlı', 1) - .1, c[3] + .1, (1230, 560), 'tatlı...', cam, (220, 110, 150), 52),
                  lambda o, t, cam: ef_etiket(o, t, W('bilemezsin') - .3, c[3] + .1, (1660, 560), 'ama ne?', cam, KOYU, 52)]))

    # 3) Şimdi burnunu bırak: Emre burnunu bırakır, gözleri açılır
    t_bi = W('bırak') - .05
    PL.append(Plan(c[3], c[4], SALON, [(c[3], 1440, 1000, 1.6), (c[4], 1440, 990, 1.7)],
        karakterler=[K('emre', [(c[3], 'burun'), (t_bi, 'saskin')], 1440, 1880, 1350, hareket='nefes')],
        efektler=[lambda o, t, cam: ef_etiket(o, t, t_bi, c[4] + .1, (1440, 520), 'bırak!', cam, YESIL, 58)]))

    # 4) Bir anda, çilek!: çilek yakın plan, renk patlaması (komik an), sarsıntı
    t_ck = W('çilek', 3) - .1
    def ef4(o, t, cam):
        gri_ust(o, cam, 1 - yuk(t, t_ck, t_ck + .25))
        a = _fade(t, t_ck, c[5] + .1, .1)
        if a > 0:
            for i in range(10):
                ang = i * 36 + 10; u = yuk(t, t_ck, t_ck + .5)
                r0, r1 = 520 + 60 * u, 600 + 160 * u
                _line(o, cam, [(1440 + r0 * math.cos(math.radians(ang)), 880 + r0 * math.sin(math.radians(ang))),
                                (1440 + r1 * math.cos(math.radians(ang)), 880 + r1 * math.sin(math.radians(ang)))], SARI, 14, int(255 * a))
    PL.append(Plan(c[4], c[5], CILEK, [(c[4], 1440, 880, 1.25), (t_ck, 1440, 880, 1.3), (c[5], 1440, 880, 1.42)],
        efektler=[ef4, lambda o, t, cam: ef_etiket(o, t, t_ck, c[5] + .1, (1440, 380), 'çilek!', cam, KIRMIZI, 80)]))

    # 5) Dilin yalnızca beş tadı alır: dil ve her kelimede bir rozet
    tatlar = [('tatlı', (220, 110, 150), (380, 640)), ('tuzlu', (90, 120, 170), (900, 640)), ('ekşi', (200, 170, 30), (300, 1000)),
              ('acı', (120, 90, 60), (980, 1000)), ('umami', (190, 100, 50), (640, 1500))]
    def ef5(o, t, cam):
        dil(o, cam, 640, 1060, .9)
        for i, (k, renk, xy) in enumerate(tatlar):
            n = 2 if k == 'tatlı' else 1
            ef_etiket(o, t, W(k, n) - .1, c[6] + .1, xy, k, cam, renk, 62)
    PL.append(Plan(c[5], c[6], DIL, [(c[5], 640, 1000, 1.05), (c[6], 640, 1000, 1.12)],
        efektler=[ef5, lambda o, t, cam: ef_etiket(o, t, W('beş') - .2, c[6] + .1, (640, 400), 'dil: 5 tat', cam, KOYU, 64)]))

    # 6) Çileği, naneyi, kahveyi tanıtan asıl şey koku: üç ikon, yukarı yükselen koku izleri
    t_ko = W('koku', 1) - .2
    def ef6(o, t, cam):
        for i, (f, xy, kw) in enumerate([(cilek_ikon, (330, 1250), 'çileği'), (nane_ikon, (640, 1230), 'naneyi'), (kahve_ikon, (950, 1250), 'kahveyi')]):
            a = _fade(t, W(kw) - .15, c[7] + .1, .15)
            if a > 0:
                k = 1 + .2 * (1 - ease((t - W(kw) + .15) / .2))
                f(o, cam, xy[0], xy[1], .9 * k, int(255 * a))
        if t > t_ko:
            for x in (330, 640, 950):
                ef_koku(o, t, [(x, 1060), (x + 60, 900), (x - 40, 760), (640, 600)], t_ko, c[7] + .1, renk=(170, 120, 220), cam=cam)
    PL.append(Plan(c[6], c[7], DIL, [(c[6], 640, 1050, 1.1), (c[7], 640, 1040, 1.16)],
        efektler=[ef6, lambda o, t, cam: ef_etiket(o, t, t_ko + .2, c[7] + .1, (640, 520), 'asıl iş: koku', cam, MOR, 66)]))

    # 7) Çiğnerken koku ağzının arkasından yukarı burnuna çıkar: kesit, ağızdan boğaz arkasına, oradan koku hücrelerine
    YOL = [(1060, 1560), (1500, 1560), (1900, 1500), (2060, 1300), (2000, 1080), (1760, 930), (1480, 850)]
    t_ar, t_bu = W('arkasından') - .2, W('burnuna') - .2
    PL.append(Plan(c[7], c[8], KESIT, [(c[7], 1600, 1140, 1.0), (c[8], 1620, 1120, 1.06)],
        efektler=[lambda o, t, cam: koku_akisi(o, cam, t, YOL, c[7] + .2, c[8] + .1),
                  lambda o, t, cam: ef_ok(o, t, t_ar, c[8] + .1, (1880, 1580), (2080, 1400), cam=cam, renk=MOR, kalin=14),
                  lambda o, t, cam: ef_etiket(o, t, t_ar, c[8] + .1, (1300, 1700), 'ağız', cam, KIRMIZI, 52),
                  lambda o, t, cam: ef_etiket(o, t, t_bu, c[8] + .1, (1500, 560), 'koku hücreleri', cam, MOR, 52)]))

    # 8) Burnunu tutunca hava akmaz, koku oraya ulaşamaz: aynı kesit, moleküller boğaz arkasında birikir, kırmızı çarpı
    t_ak, t_ul = W('akmaz') - .2, W('ulaşamaz') - .2
    def ef8(o, t, cam):
        koku_akisi(o, cam, t, YOL, c[8], c[9] + .1, dur=.55)
        if t > t_ul:
            x, y = 1990, 1120
            _line(o, cam, [(x - 50, y - 50), (x + 50, y + 50)], KIRMIZI, 16); _line(o, cam, [(x - 50, y + 50), (x + 50, y - 50)], KIRMIZI, 16)
    PL.append(Plan(c[8], c[9], KESIT, [(c[8], 1620, 1120, 1.06), (c[9], 1660, 1140, 1.14)],
        efektler=[ef8, lambda o, t, cam: ef_etiket(o, t, t_ak, c[9] + .1, (1600, 600), 'hava akmıyor', cam, KIRMIZI, 54)]))

    # 9) Nezle olunca yemeğin tatsız gelmesi de bu yüzden: battaniyeli Emre salonda
    PL.append(Plan(c[9], c[10], SALON, [(c[9], 1900, 1150, 1.35), (c[10], 1890, 1140, 1.45)],
        karakterler=[K('emre', 'battaniye', 1900, 1860, 1250, hareket='nefes')],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('nezle') - .1, c[10] + .1, (1900, 520), 'nezle', cam, MAVI, 58),
                  lambda o, t, cam: ef_etiket(o, t, W('tatsız') - .2, c[10] + .1, (1900, 640), 'tatsız', cam, KOYU, 50)]))

    # 10) Tat sandığın şeyin büyük kısmını kokluyorsun: kesit, koku yolu tam akar, hücreler parlar
    t_kk = W('kokluyorsun') - .3
    def ef10(o, t, cam):
        koku_akisi(o, cam, t, YOL, c[10], c[11] + .1, n=12)
        a = _fade(t, t_kk, c[11] + .1, .2)
        if a > 0:
            q = cam(np.array([(1480, 720)], np.float32))[0]
            r = int((120 + 20 * math.sin(t * 8)) * _sc(cam))
            cv2.circle(o, (int(q[0]), int(q[1])), r, SARI + (int(255 * a),), max(4, int(12 * _sc(cam))), cv2.LINE_AA)
    PL.append(Plan(c[10], c[11], KESIT, [(c[10], 1560, 1100, 1.0), (c[11], 1560, 1090, 1.05)],
        efektler=[ef10, lambda o, t, cam: ef_etiket(o, t, t_kk, c[11] + .1, (1560, 1760), 'tat sandığın = koku', cam, MOR, 56)]))

    # 11) DÖNGÜ: kanca kadrajı; "gider" ile solar, "geri" ile renk döner, son kare ilk kare gibi
    t_gi, t_ge = W('gider') - .1, W('geri') - .1
    def ef11(o, t, cam):
        gri_ust(o, cam, yuk(t, t_gi, t_gi + .3) * (1 - yuk(t, t_ge, t_ge + .3)))
    PL.append(Plan(c[11], son, CILEK, [(c[11], 1440, 880, 1.16), (son - .6, 1440, 870, 1.12), (son, 1440, 870, 1.1)], efektler=[ef11]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:12]]
    cues.append({'t': round(t_ck, 3), 'type': 'boom'})
    return {
        'planlar': PL,
        'sure': son,
        'kapak': {'ust': 'burnunu tutunca', 'dev': 'tat', 'alt': 'neden kaybolur?', 'until': 1.45, 'y': .66},
        'altyazi_gizle': [(0, 1.45)],
        'sarsinti': [(t_ck, 6)],
        'kartlar': [(c[9] + .3, c[10] - .1, 'Kaynak: Spence 2015, Flavour', 'Yemeğin aroması burundan algılanır', .50)],
        'altyazi_y': .71,
        'cues': cues,
    }
