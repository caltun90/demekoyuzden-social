# Duşta şarkı söyleyince sesin neden daha güzel çıkar? (19 Aralık 2026, 19:00) : çizgi stili, kalıp A (dene).
# OpenAI görsel kredisi yok; kadrodan banyo ve salon-aksam, stüdyo kodla (arkaplan_ciz.py -> arkaplan/studyo.png).
# Ses dalgaları, yutulan ve seken dalgalar, yankı grafiği, duran dalga, uğultu halkaları, notalar ve yankı sürgüsü bu dosyada
# kodla çizilir. Kadro: emre (havlu, dur, saskin). havlu pozunun ağız/göz noktaları bu videoda işaretlendi.
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_vurgu, _fade, ease, keyed, nokta
from yardimci import ef_etiket

BANYO, SALON, STUDYO = 'banyo.png', 'salon-aksam.png', 'studyo.png'
KOYU, KIRMIZI, MAVI, SARI, TURKUAZ = (30, 22, 44), (226, 62, 52), (40, 120, 220), (255, 214, 64), (60, 200, 200)
EB = (430, 1850, 1000)                 # Emre banyoda (havlu)
ES = (1150, 1850, 1000)                # Emre salonda (dur)
DUVAR = (190, 300, 1090, 1540)         # banyo iç kutusu (sol, tavan, sağ, zemin)


def _sc(cam):
    q = cam(np.array([[0, 0], [100, 0]], np.float32)); return (q[1, 0] - q[0, 0]) / 100


def agiz(poz, E):
    return nokta('emre', poz, 'agiz', *E)


def nota(o, q, r, renk, A):
    q = (int(q[0]), int(q[1]))
    cv2.ellipse(o, q, (int(r * 1.25), int(r)), -20, 0, 360, KOYU + (A,), -1, cv2.LINE_AA)
    cv2.ellipse(o, q, (int(r * 1.0), int(r * .75)), -20, 0, 360, renk + (A,), -1, cv2.LINE_AA)
    cv2.line(o, (q[0] + int(r * 1.1), q[1]), (q[0] + int(r * 1.1), q[1] - int(r * 3.4)), KOYU + (A,), max(2, int(r * .42)), cv2.LINE_AA)
    cv2.line(o, (q[0] + int(r * 1.1), q[1] - int(r * 3.4)), (q[0] + int(r * 2.2), q[1] - int(r * 2.6)), KOYU + (A,), max(2, int(r * .42)), cv2.LINE_AA)


def notalar(o, t, t0, t1, src, cam, buyuk=1.0, renk=SARI, n=4, dusen=False):
    a = _fade(t, t0, t1, .25)
    if a <= 0: return
    k = _sc(cam)
    for i in range(n):
        u = ((t - t0) * .55 + i / n) % 1
        if dusen:
            x = src[0] + 80 + 60 * i; y = src[1] - 40 + u * 420
            A = int(255 * a * (1 - u)); r = 20 * k * buyuk
        else:
            x = src[0] + 60 + (120 + 70 * i) * u * buyuk + 40 * math.sin(u * 6 + i)
            y = src[1] - 60 - 520 * u * buyuk
            A = int(255 * a * min(1, (1 - u) * 2)); r = (22 + 22 * u) * k * buyuk
        q = cam(np.array([(x, y)], np.float32))[0]
        nota(o, q, r, renk, A)


def yay(o, q, r, a0, a1, renk, A, w):
    cv2.ellipse(o, (int(q[0]), int(q[1])), (int(r), int(r)), 0, a0, a1, KOYU + (A,), w + 6, cv2.LINE_AA)
    cv2.ellipse(o, (int(q[0]), int(q[1])), (int(r), int(r)), 0, a0, a1, renk + (A,), w, cv2.LINE_AA)


def dalgalar(o, t, t0, t1, src, cam, yon=0, rmax=700, renk=TURKUAZ, aci=70):
    """Ağızdan çıkan ses dalgaları (yaylar), uzaklaştıkça söner."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    k = _sc(cam); q = cam(np.array([src], np.float32))[0]
    for i in range(4):
        u = ((t - t0) * .9 + i / 4) % 1
        yay(o, q, (60 + rmax * u) * k, yon - aci, yon + aci, renk, int(255 * a * (1 - u)), max(3, int(10 * k)))


def yutulan(o, t, t0, t1, src, hedefler, cam):
    """Salon: dalga hedefe (koltuk, halı, perde) gider ve orada söner; hedefte küçük 'yutma' halkası."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    k = _sc(cam)
    for j, h in enumerate(hedefler):
        d = np.array(h, np.float32) - np.array(src, np.float32); L = np.linalg.norm(d); yon = math.degrees(math.atan2(d[1], d[0]))
        q = cam(np.array([src], np.float32))[0]
        for i in range(3):
            u = ((t - t0) * .8 + i / 3 + j * .13) % 1
            yay(o, q, (60 + (L - 60) * u) * k, yon - 18, yon + 18, TURKUAZ, int(255 * a * (1 - u) ** 1.5), max(3, int(10 * k)))


def yol_sek(p, v, n, kutu):
    """Kutunun duvarlarından sekerek giden ışın; köşe noktaları."""
    x0, y0, x1, y1 = kutu; pts = [np.array(p, float)]; v = np.array(v, float); v /= np.linalg.norm(v)
    for _ in range(n):
        p = pts[-1]; ts = []
        for ax, lo, hi in ((0, x0, x1), (1, y0, y1)):
            if v[ax] > 0: ts.append(((hi - p[ax]) / v[ax], ax))
            elif v[ax] < 0: ts.append(((lo - p[ax]) / v[ax], ax))
        tt, ax = min(ts); q = p + v * tt; pts.append(q); v[ax] = -v[ax]
    return pts


def sekenler(o, t, t0, t1, src, cam, n_isin=5, n_sek=6, hiz=1600):
    a = _fade(t, t0, t1, .25)
    if a <= 0: return
    k = _sc(cam); renkler = [TURKUAZ, SARI, (255, 140, 90), (160, 220, 120), (200, 160, 255)]
    for i in range(n_isin):
        ang = math.radians(-150 + i * 33)
        pts = yol_sek(src, (math.cos(ang), math.sin(ang)), n_sek, DUVAR)
        seg = [np.linalg.norm(pts[j + 1] - pts[j]) for j in range(len(pts) - 1)]
        Lmax = (t - t0) * hiz; acc = 0; out = [pts[0]]
        for j, s in enumerate(seg):
            if acc + s <= Lmax: out.append(pts[j + 1]); acc += s
            else: out.append(pts[j] + (pts[j + 1] - pts[j]) * max(0, (Lmax - acc) / s)); break
        q = cam(np.array(out, np.float32)).astype(np.int32)
        cv2.polylines(o, [q], False, KOYU + (int(220 * a),), max(4, int(14 * k)), cv2.LINE_AA)
        cv2.polylines(o, [q], False, renkler[i % 5] + (int(255 * a),), max(2, int(7 * k)), cv2.LINE_AA)
        for p in out[1:-1]:
            pp = cam(np.array([p], np.float32))[0]
            cv2.circle(o, (int(pp[0]), int(pp[1])), max(3, int(14 * k)), (255, 255, 255, int(220 * a)), -1, cv2.LINE_AA)


def grafik(o, t, t0, t1, cam, t_yum):
    """Panel: üstte yankısız ses (falso sivri), altta yankılı ses (yumuşak, iz bırakan)."""
    a = _fade(t, t0, t1, .25)
    if a <= 0: return
    A = int(255 * a); k = _sc(cam)
    x0, y0, x1, y1 = 230, 380, 1050, 1180
    q = cam(np.array([(x0, y0), (x1, y1)], np.float32)).astype(int)
    cv2.rectangle(o, tuple(q[0]), tuple(q[1]), (255, 252, 240, int(235 * a)), -1, cv2.LINE_AA)
    cv2.rectangle(o, tuple(q[0]), tuple(q[1]), KOYU + (A,), max(3, int(8 * k)), cv2.LINE_AA)
    xs = np.linspace(x0 + 40, x1 - 40, 120)
    def nota_cizgi(x):  # basamaklı melodi
        st = ((x - x0 - 40) / (x1 - x0 - 80) * 6).astype(int)
        return np.array([0, 1, 2, 1, 3, 2, 2], float)[np.clip(st, 0, 6)] * -45
    g = ease(min(1, (t - t0) / 1.0)); nvis = max(2, int(len(xs) * g))
    yk = 600 + nota_cizgi(xs); yk[55:62] -= 70           # falso
    P = cam(np.stack([xs, yk], 1)[:nvis].astype(np.float32)).astype(np.int32)
    cv2.polylines(o, [P], False, KIRMIZI + (A,), max(2, int(9 * k)), cv2.LINE_AA)
    u = ease(min(1, max(0, (t - t_yum) / 1.0)))
    ys = 1000 + nota_cizgi(xs)
    ys[55:62] -= 70 * (1 - u)
    if u > 0:
        ys = np.convolve(np.r_[[ys[0]] * 6, ys, [ys[-1]] * 6], np.ones(13) / 13, 'valid') * u + ys * (1 - u)
    for j, al in ((3, .25), (2, .4), (1, .6)):
        Pg = cam(np.stack([xs + 14 * j * u, ys], 1)[:nvis].astype(np.float32)).astype(np.int32)
        cv2.polylines(o, [Pg], False, TURKUAZ + (int(A * al),), max(2, int(14 * k)), cv2.LINE_AA)
    P2 = cam(np.stack([xs, ys], 1)[:nvis].astype(np.float32)).astype(np.int32)
    cv2.polylines(o, [P2], False, (30, 140, 150, A), max(2, int(9 * k)), cv2.LINE_AA)


def duran(o, t, t0, t1, cam, y=900, guc=1.0):
    a = _fade(t, t0, t1, .25)
    if a <= 0: return
    k = _sc(cam); xs = np.linspace(DUVAR[0], DUVAR[2], 100)
    amp = 150 * guc * math.cos(t * 9)
    for s, al in ((1, 1), (-1, .5)):
        ys = y + s * amp * np.sin(np.pi * (xs - DUVAR[0]) / (DUVAR[2] - DUVAR[0]) * 2)
        P = cam(np.stack([xs, ys], 1).astype(np.float32)).astype(np.int32)
        cv2.polylines(o, [P], False, KOYU + (int(220 * a * al),), max(4, int(18 * k)), cv2.LINE_AA)
        cv2.polylines(o, [P], False, SARI + (int(255 * a * al),), max(2, int(9 * k)), cv2.LINE_AA)


def ugultu(o, t, t0, t1, cam):
    a = _fade(t, t0, t1, .25)
    if a <= 0: return
    k = _sc(cam); q = cam(np.array([(640, 900)], np.float32))[0]
    for i in range(4):
        u = ((t - t0) * 1.3 + i / 4) % 1
        cv2.ellipse(o, (int(q[0]), int(q[1])), (int((100 + 600 * u) * k), int((140 + 800 * u) * k)), 0, 0, 360,
                    SARI + (int(255 * a * (1 - u)),), max(3, int(14 * k)), cv2.LINE_AA)


def dus(o, t, cam):
    """Sol duvarda duş başlığı ve düşen damlalar."""
    k = _sc(cam)
    P = cam(np.array([(200, 260), (330, 260), (330, 380)], np.float32)).astype(np.int32)
    cv2.polylines(o, [P], False, KOYU + (255,), max(4, int(24 * k)), cv2.LINE_AA)
    cv2.polylines(o, [P], False, (190, 194, 204, 255), max(2, int(14 * k)), cv2.LINE_AA)
    q = cam(np.array([(330, 410)], np.float32))[0]
    cv2.ellipse(o, (int(q[0]), int(q[1])), (int(70 * k), int(30 * k)), 0, 0, 360, (190, 194, 204, 255), -1, cv2.LINE_AA)
    cv2.ellipse(o, (int(q[0]), int(q[1])), (int(70 * k), int(30 * k)), 0, 0, 360, KOYU + (255,), max(2, int(6 * k)), cv2.LINE_AA)
    for i in range(14):
        u = (t * 1.6 + i / 14) % 1; x = 280 + (i * 37) % 110 + u * 60 * ((i % 3) - 1)
        y = 440 + u * 520
        P = cam(np.array([(x, y), (x, y + 40)], np.float32)).astype(int)
        cv2.line(o, tuple(P[0]), tuple(P[1]), (150, 210, 255, 200), max(2, int(6 * k)), cv2.LINE_AA)


def surgu(o, t, t0, cam):
    """Stüdyo miks masasında 'yankı' sürgüsü yukarı çıkar."""
    k = _sc(cam); u = ease(min(1, max(0, (t - t0) / .8)))
    x, ya, yb = 640, 1860, 1640; y = ya + (yb - ya) * u
    P = cam(np.array([(x - 10, 1630), (x + 10, 1870)], np.float32)).astype(int)
    cv2.rectangle(o, tuple(P[0]), tuple(P[1]), (20, 20, 26, 255), -1)
    P = cam(np.array([(x - 46, y - 22), (x + 46, y + 22)], np.float32)).astype(int)
    cv2.rectangle(o, tuple(P[0]), tuple(P[1]), TURKUAZ + (255,), -1); cv2.rectangle(o, tuple(P[0]), tuple(P[1]), KOYU + (255,), max(2, int(6 * k)))


def alkis(o, t, t0, cam):
    if t < t0: return
    k = _sc(cam)
    for j, (x, y) in enumerate([(230, 700), (1050, 650), (250, 1200), (1040, 1150), (640, 420)]):
        u = ((t - t0) * 2.2 + j * .3) % 1
        for m in range(3):
            ang = math.radians(-90 + (m - 1) * 40)
            p0 = (x + math.cos(ang) * 40, y + math.sin(ang) * 40); p1 = (x + math.cos(ang) * (70 + 30 * u), y + math.sin(ang) * (70 + 30 * u))
            P = cam(np.array([p0, p1], np.float32)).astype(int)
            cv2.line(o, tuple(P[0]), tuple(P[1]), KOYU + (255,), max(4, int(16 * k)), cv2.LINE_AA)
            cv2.line(o, tuple(P[0]), tuple(P[1]), SARI + (255,), max(2, int(8 * k)), cv2.LINE_AA)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    P = []
    mb = agiz('havlu', EB); ms = agiz('dur', ES)
    def konus(a, b): return [(a, b)]
    emre_b = lambda a, b, poz='havlu': [K('emre', poz, *EB, konus=konus(a, b), hareket='nefes')]
    KANCA = [(0, 560, 1120, 1.35), (1.0, 540, 1080, 1.45), (c[1], 530, 1060, 1.5)]
    # 0) KANCA: duşta şarkı, ağızdan dalgalar duvarlardan seker, notalar büyür.
    P.append(Plan(c[0], c[1], BANYO, KANCA, karakterler=emre_b(0, c[1]),
        efektler=[lambda o, t, cam: dus(o, t, cam),
                  lambda o, t, cam: dalgalar(o, t, -.6, c[1] + .2, mb, cam, 0, 520, TURKUAZ, 55),
                  lambda o, t, cam: dalgalar(o, t, -.4, c[1] + .2, mb, cam, 180, 420, TURKUAZ, 55),
                  lambda o, t, cam: notalar(o, t, -.5, c[1] + .2, mb, cam, 1.2)]))
    # 1) Salonda: düz ve cılız; notalar küçük ve yere düşüyor.
    P.append(Plan(c[1], c[2], SALON, [(c[1], 1300, 1150, 1.2), (c[2], 1260, 1120, 1.3)],
        karakterler=[K('emre', 'dur', *ES, konus=konus(c[1], c[2]), hareket='nefes')],
        efektler=[lambda o, t, cam: notalar(o, t, W('şarkı') - .1, c[2] + .2, ms, cam, .6, (180, 180, 190), 3, dusen=True),
                  lambda o, t, cam: ef_etiket(o, t, W('cılız') - .2, c[2] + .1, (1450, 560), 'düz ve cılız', cam, KOYU, 52)]))
    # 2) Banyoda aynı şarkı: konser.
    P.append(Plan(c[2], c[3], BANYO, [(c[2], 600, 1150, 1.2), (c[3], 580, 1120, 1.3)], karakterler=emre_b(c[2], c[3]),
        efektler=[lambda o, t, cam: dus(o, t, cam),
                  lambda o, t, cam: notalar(o, t, W('aynı') - .1, c[3] + .2, mb, cam, 1.4, SARI, 5),
                  lambda o, t, cam: dalgalar(o, t, W('aynı') - .1, c[3] + .2, mb, cam, -40, 600),
                  lambda o, t, cam: ef_etiket(o, t, W('konserdesin') - .3, c[3] + .1, (760, 420), 'konser!', cam, (200, 60, 120), 64)]))
    # 3) Fark nerede? Emre şaşkın, yakın plan.
    P.append(Plan(c[3], c[4], BANYO, [(c[3], 470, 1000, 2.0), (c[4], 460, 980, 2.15)],
        karakterler=[K('emre', 'saskin', *EB, hareket='nefes')],
        efektler=[lambda o, t, cam: ef_etiket(o, t, c[3] + .1, c[4] + .1, (700, 700), 'fark nerede?', cam, KOYU, 50)]))
    # 4) Salonda koltuk, halı, perde sesi yutuyor.
    hed = [(1900, 900), (1500, 1330), (1650, 500)]
    P.append(Plan(c[4], c[5], SALON, [(c[4], 1450, 1100, 1.05), (c[5], 1470, 1080, 1.1)],
        karakterler=[K('emre', 'dur', *ES, konus=konus(c[4], c[4] + 1.2), hareket='nefes')],
        efektler=[lambda o, t, cam: yutulan(o, t, c[4], c[5] + .2, ms, hed, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('koltuk') - .1, c[5] + .1, (1800, 700), 'koltuk', cam, (150, 90, 60), 46),
                  lambda o, t, cam: ef_etiket(o, t, W('halı') - .1, c[5] + .1, (1700, 1420), 'halı', cam, (150, 90, 60), 46),
                  lambda o, t, cam: ef_etiket(o, t, W('perde') - .1, c[5] + .1, (1660, 380), 'perde', cam, (150, 90, 60), 46),
                  lambda o, t, cam: ef_etiket(o, t, W('yutuyor') - .2, c[5] + .1, (1460, 1000), 'ses yutuldu', cam, KIRMIZI, 50)]))
    # 5) Banyoda fayans, ayna, küvet: sektiriyor.
    P.append(Plan(c[5], c[6], BANYO, [(c[5], 640, 1000, 1.1), (c[6], 640, 980, 1.15)], karakterler=emre_b(c[5], c[5] + 1.0),
        efektler=[lambda o, t, cam: dus(o, t, cam),
                  lambda o, t, cam: sekenler(o, t, W('fayans') - .2, c[6] + .2, mb, cam, n_isin=3, n_sek=3, hiz=900),
                  lambda o, t, cam: ef_etiket(o, t, W('fayans') - .1, c[6] + .1, (640, 330), 'fayans', cam, MAVI, 46),
                  lambda o, t, cam: ef_etiket(o, t, W('sektiriyor') - .2, c[6] + .1, (820, 1240), 'geri seker', cam, (30, 140, 150), 52)]))
    # 6) Sesin defalarca geri dönüyor: çok sayıda sekme.
    P.append(Plan(c[6], c[7], BANYO, [(c[6], 640, 960, 1.1), (c[7], 640, 960, 1.2)], karakterler=emre_b(c[6], c[6] + .8),
        efektler=[lambda o, t, cam: sekenler(o, t, c[6], c[7] + .2, mb, cam, n_isin=5, n_sek=9, hiz=1900),
                  lambda o, t, cam: ef_etiket(o, t, W('defalarca') - .2, c[7] + .1, (640, 330), 'tekrar, tekrar, tekrar', cam, KOYU, 46)]))
    # 7) Yankı notaları bağlar, falsoyu yumuşatır: grafik panel.
    P.append(Plan(c[7], c[8], BANYO, [(c[7], 640, 800, 1.15), (c[8], 640, 800, 1.2)],
        efektler=[lambda o, t, cam: grafik(o, t, c[7], c[8] + .2, cam, W('falsoları') - .2),
                  lambda o, t, cam: ef_etiket(o, t, c[7] + .2, c[8] + .1, (640, 470), 'yankısız', cam, KIRMIZI, 44),
                  lambda o, t, cam: ef_etiket(o, t, W('yankı') - .1, c[8] + .1, (640, 860), 'yankılı', cam, (30, 140, 150), 44),
                  lambda o, t, cam: ef_etiket(o, t, W('falsoları') - .1, c[8] + .1, (920, 690), 'falso', cam, KIRMIZI, 38)]))
    # 8) Dar oda kalın notaları güçlendiriyor: duran dalga.
    P.append(Plan(c[8], c[9], BANYO, [(c[8], 640, 1000, 1.12), (c[9], 640, 980, 1.18)], karakterler=emre_b(c[8], c[8] + 1.0),
        efektler=[lambda o, t, cam: duran(o, t, W('kalın') - .2, c[9] + .2, cam, 760),
                  lambda o, t, cam: ef_etiket(o, t, W('kalın') - .1, c[9] + .1, (640, 520), 'kalın notalar güçlenir', cam, KOYU, 44)]))
    # 9) Dene: sesini kalınlaştır, banyo uğuldar.
    t_ug = W('uğuldayabilir') - .3
    P.append(Plan(c[9], c[10], BANYO, [(c[9], 560, 1080, 1.3), (c[10], 600, 1000, 1.15)], karakterler=emre_b(c[9], c[10]),
        efektler=[lambda o, t, cam: dus(o, t, cam),
                  lambda o, t, cam: notalar(o, t, c[9], t_ug, mb, cam, .9, SARI, 3),
                  lambda o, t, cam: ugultu(o, t, t_ug, c[10] + .2, cam),
                  lambda o, t, cam: ef_etiket(o, t, c[9] + .1, c[10] + .1, (760, 420), 'dene!', cam, (200, 60, 120), 60),
                  lambda o, t, cam: ef_etiket(o, t, t_ug + .1, c[10] + .1, (800, 640), 'uuuuu', cam, KOYU, 56)]))
    # 10) Tıpkı stüdyodaki yankı efekti.
    P.append(Plan(c[10], c[11], STUDYO, [(c[10], 640, 1150, 1.12), (c[11], 640, 1180, 1.2)],
        efektler=[lambda o, t, cam: surgu(o, t, W('yankı', 2) - .3, cam),
                  lambda o, t, cam: dalgalar(o, t, W('yankı', 2) - .1, c[11] + .2, (640, 640), cam, 0, 500, TURKUAZ, 180),
                  lambda o, t, cam: ef_etiket(o, t, W('yankı', 2) - .2, c[11] + .1, (640, 960), 'yankı efekti', cam, (30, 140, 150), 52)]))
    # 11) Döngü: fayanslar alkışlıyor, kamera kanca kadrajına döner.
    P.append(Plan(c[11], son, BANYO, [(c[11], 640, 1000, 1.1), (son - .8, 560, 1120, 1.35), (son, 560, 1120, 1.35)],
        karakterler=[K('emre', [(c[11], 'havlu'), (W('fayanslar') - .1, 'saskin')], *EB, hareket='nefes')],
        efektler=[lambda o, t, cam: dus(o, t, cam),
                  lambda o, t, cam: alkis(o, t, W('alkışı') - .1, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('fayanslar') - .2, son, (700, 820), 'bravo fayanslar', cam, MAVI, 50)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:12]]
    cues.append({'t': round(W('konserdesin') - .2, 3), 'type': 'shimmer'})
    cues.append({'t': round(t_ug, 3), 'type': 'boom'})
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'sesin neden', 'dev': 'duşta', 'alt': 'güzel çıkıyor?', 'until': 1.45, 'y': .15},
        'sarsinti': [(t_ug + .1, 12), (t_ug + .6, 8)],
        'kartlar': [(c[10] + .15, c[11] - .05, 'Kaynak: Trevor Cox', 'akustik profesörü, Salford Üniversitesi', .47)],
        'altyazi_y': .71,
        'cues': cues,
    }
