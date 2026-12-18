# Trafik ışığı arabanın geldiğini nasıl anlıyor? (18 Aralık 2026, 12:00) : çizgi stili, kalıp B (gündelik mühendislik).
# OpenAI görsel kredisi yok; mekânlar kodla: kavsak-kesit (yandan kavşak + asfalt kesiti), asfalt-ust (üstten halka kesiği),
# arkaplan_ciz.py. Kadrodan: deniz (kumsal). Araba, bisiklet, tel halka, akım, manyetik alan, girdap akımları, gösterge,
# metal dedektörü bu dosyada kodla çizilir. Kadro: emre (saskin).
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, _fade, ease, keyed
from yardimci import ef_etiket, ef_yol_akis

KESIT, UST, KUMSAL = 'kavsak-kesit.png', 'asfalt-ust.png', 'deniz.png'
KOYU, KIRMIZI, MAVI, SARI, YESIL = (30, 22, 44), (226, 62, 52), (40, 120, 220), (255, 214, 64), (46, 200, 92)
TURUNCU = (240, 150, 60)
YOL = 1100                       # yol yüzeyi (kesit dünyası)
LX0, LX1 = 420, 900              # halka yuvaları (kesitte)
LAMBA = {'kirmizi': (1111, 480), 'sari': (1111, 565), 'yesil': (1111, 650)}
HALKA = [(300, 640), (780, 640), (840, 700), (840, 1380), (780, 1440), (300, 1440), (240, 1380), (240, 700)]


def _sc(cam):
    q = cam(np.array([[0, 0], [100, 0]], np.float32)); return (q[1, 0] - q[0, 0]) / 100


def poly(o, pts, renk, cam, A=255, cizgi=True, kalin=5):
    q = cam(np.array(pts, np.float32)).astype(np.int32)
    cv2.fillPoly(o, [q], renk + (A,), cv2.LINE_AA)
    if cizgi: cv2.polylines(o, [q], True, KOYU + (A,), max(2, int(kalin * _sc(cam))), cv2.LINE_AA)


def kutu(o, x0, y0, x1, y1, renk, cam, A=255, cizgi=True, kalin=5):
    poly(o, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], renk, cam, A, cizgi, kalin)


def daire(o, xy, r, renk, cam, A=255, cizgi=True, kalin=4):
    q = cam(np.array([xy], np.float32))[0].astype(int); k = _sc(cam)
    cv2.circle(o, tuple(q), max(1, int(r * k)), renk + (A,), -1, cv2.LINE_AA)
    if cizgi: cv2.circle(o, tuple(q), max(1, int(r * k)), KOYU + (A,), max(2, int(kalin * k)), cv2.LINE_AA)


def isik(o, t, cam, yesil_t=None):
    """Trafik ışığı: yesil_t'den önce kırmızı, sonra yeşil yanar (parıltılı)."""
    ad = 'yesil' if (yesil_t is not None and t >= yesil_t) else 'kirmizi'
    renk = YESIL if ad == 'yesil' else (255, 60, 50)
    x, y = LAMBA[ad]
    pop = 1 + .25 * (1 - ease(min(1, (t - yesil_t) / .2))) if (ad == 'yesil' and t - yesil_t < .2) else 1
    q = cam(np.array([(x, y)], np.float32))[0].astype(int); k = _sc(cam)
    for i, a in enumerate((50, 90, 140)):
        cv2.circle(o, tuple(q), int((70 - i * 14) * k * pop), renk + (a,), -1, cv2.LINE_AA)
    daire(o, (x, y), 33 * pop, renk, cam, 255, True, 3)
    cv2.circle(o, (int(q[0] - 10 * k), int(q[1] - 10 * k)), int(9 * k), (255, 255, 255, 220), -1, cv2.LINE_AA)


def araba(o, cam, x, y=YOL, renk=(40, 160, 170), A=255, girdap=0.0, t=0.0):
    """Yandan araba; x orta nokta, y yol. girdap 0-1: alt gövdede dönen girdap akımı halkaları."""
    poly(o, [(x - 215, y - 40), (x - 215, y - 115), (x - 150, y - 130), (x - 95, y - 200), (x + 90, y - 200), (x + 150, y - 130),
             (x + 215, y - 118), (x + 215, y - 40)], renk, cam, A)
    poly(o, [(x - 82, y - 188), (x - 8, y - 188), (x - 8, y - 132), (x - 132, y - 132)], (170, 220, 240), cam, A, True, 3)
    poly(o, [(x + 8, y - 188), (x + 80, y - 188), (x + 130, y - 132), (x + 8, y - 132)], (170, 220, 240), cam, A, True, 3)
    kutu(o, x + 190, y - 108, x + 215, y - 90, SARI, cam, A, True, 2)
    kutu(o, x - 215, y - 108, x - 198, y - 90, KIRMIZI, cam, A, True, 2)
    for wx in (x - 130, x + 130):
        daire(o, (wx, y - 30), 32, (40, 40, 46), cam, A)
        daire(o, (wx, y - 30), 13, (190, 190, 196), cam, A, True, 2)
    if girdap > 0:
        k = _sc(cam)
        for i, gx in enumerate((x - 120, x - 40, x + 40, x + 120)):
            q = cam(np.array([(gx, y - 46)], np.float32))[0].astype(int)
            r = int(22 * k * (.6 + .4 * girdap))
            st = (t * 540 + i * 90) % 360
            cv2.ellipse(o, tuple(q), (r, int(r * .55)), 0, st, st + 280, SARI + (int(255 * girdap),), max(2, int(6 * k)), cv2.LINE_AA)


def bisiklet(o, cam, x, y=YOL, A=255, girdap=0.0, t=0.0):
    k = _sc(cam)
    for wx in (x - 95, x + 95):
        q = cam(np.array([(wx, y - 62)], np.float32))[0].astype(int)
        cv2.circle(o, tuple(q), int(60 * k), KOYU + (A,), max(2, int(8 * k)), cv2.LINE_AA)
        for j in range(6):
            a = j * math.pi / 3 + t * 2
            cv2.line(o, tuple(q), (int(q[0] + math.cos(a) * 56 * k), int(q[1] + math.sin(a) * 56 * k)), (150, 150, 160, A), max(1, int(2 * k)), cv2.LINE_AA)
    fr = [(x - 95, y - 62), (x - 20, y - 62), (x + 50, y - 150), (x - 40, y - 150), (x - 95, y - 62)]
    q = cam(np.array(fr, np.float32)).astype(np.int32)
    cv2.polylines(o, [q], False, KIRMIZI + (A,), max(2, int(9 * k)), cv2.LINE_AA)
    for a, b in [((x - 20, y - 62), (x - 50, y - 170)), ((x + 50, y - 150), (x + 95, y - 62)), ((x + 50, y - 150), (x + 40, y - 190))]:
        P = cam(np.array([a, b], np.float32)).astype(int)
        cv2.line(o, tuple(P[0]), tuple(P[1]), KIRMIZI + (A,), max(2, int(9 * k)), cv2.LINE_AA)
    kutu(o, x - 80, y - 182, x - 25, y - 166, KOYU, cam, A, False)
    kutu(o, x + 20, y - 198, x + 64, y - 188, KOYU, cam, A, False)
    if girdap > 0:
        q = cam(np.array([(x, y - 62)], np.float32))[0].astype(int)
        st = (t * 540) % 360
        cv2.ellipse(o, tuple(q), (int(14 * k), int(8 * k)), 0, st, st + 280, SARI + (int(255 * girdap),), max(2, int(4 * k)), cv2.LINE_AA)


def akim(o, t, cam, A=1.0):
    """Yuvalardaki tel turlarında yön değiştiren akım: turuncu-mavi yanıp söner, ok yönü döner."""
    yon = math.sin(t * 2 * math.pi * 1.6)
    renk = SARI if yon > 0 else (90, 190, 255)
    for x in (LX0, LX1):
        for kk in range(3):
            daire(o, (x, YOL + 38 + kk * 18), 9, renk, cam, int(255 * A), True, 2)


def alan(o, t, t0, t1, cam, guc=1.0, ezik=0.0):
    """Halkanın üstünde manyetik alan çizgileri: iki yuva arasında kemerler (nabız atar)."""
    a = _fade(t, t0, t1, .3)
    if a <= 0: return
    k = _sc(cam); cx = (LX0 + LX1) / 2
    for i in range(4):
        rx = (LX1 - LX0) / 2 * (.55 + i * .18)
        ry = (90 + i * 55) * (1 - .35 * ezik) * (.9 + .1 * math.sin(t * 6 + i))
        q = cam(np.array([(cx, YOL + 20)], np.float32))[0].astype(int)
        A = int(255 * a * (.9 - i * .15) * guc)
        cv2.ellipse(o, tuple(q), (int(rx * k), int(ry * k)), 0, 180, 360, (20, 14, 30, A), max(3, int(11 * k)), cv2.LINE_AA)
        cv2.ellipse(o, tuple(q), (int(rx * k), int(ry * k)), 0, 180, 360, (120, 200, 255, A), max(2, int(6 * k)), cv2.LINE_AA)


def gosterge(o, t, cam, xy, deger, A=255, esik=None, r=120):
    """Kadranlı gösterge: deger 0 (ortada) ile 1 (sağa) arası; esik verilirse kırmızı eşik çizgisi."""
    k = _sc(cam)
    daire(o, xy, r, (250, 248, 240), cam, A, True, 6)
    q = cam(np.array([xy], np.float32))[0].astype(int)
    cv2.ellipse(o, tuple(q), (int(r * .82 * k), int(r * .82 * k)), 0, 200, 340, (120, 120, 130, A), max(2, int(8 * k)), cv2.LINE_AA)
    if esik is not None:
        a = math.radians(270 + 70 * esik)
        p0 = (q[0] + math.cos(a) * r * .62 * k, q[1] + math.sin(a) * r * .62 * k)
        p1 = (q[0] + math.cos(a) * r * .98 * k, q[1] + math.sin(a) * r * .98 * k)
        cv2.line(o, tuple(int(v) for v in p0), tuple(int(v) for v in p1), KIRMIZI + (A,), max(3, int(10 * k)), cv2.LINE_AA)
    a = math.radians(270 + 70 * deger)
    p1 = (q[0] + math.cos(a) * r * .78 * k, q[1] + math.sin(a) * r * .78 * k)
    cv2.line(o, tuple(q), tuple(int(v) for v in p1), KOYU + (A,), max(3, int(9 * k)), cv2.LINE_AA)
    cv2.circle(o, tuple(q), int(14 * k), KOYU + (A,), -1, cv2.LINE_AA)


def halka_cizgi(o, t, t0, cam, tur=3, renk=TURUNCU):
    """Üstten: kesiğin içine birkaç tur tel döşenir (yol boyunca ilerleyerek)."""
    if t < t0: return
    u = min(1, (t - t0) / 1.4)
    P = np.array(HALKA + [HALKA[0]], np.float32)
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    k = _sc(cam)
    for j in range(tur):
        uu = min(1, max(0, u * tur - j))
        if uu <= 0: continue
        L = seg[-1] * uu; pts = [P[0]]
        for i in range(1, len(P)):
            if seg[i] <= L: pts.append(P[i])
            else:
                f = (L - seg[i - 1]) / (seg[i] - seg[i - 1]); pts.append(P[i - 1] + (P[i] - P[i - 1]) * f); break
        off = (j - 1) * 7
        q = cam(np.array(pts, np.float32) + np.array([off, off], np.float32)).astype(np.int32)
        cv2.polylines(o, [q], False, renk + (255,), max(2, int(5 * k)), cv2.LINE_AA)


def dedektor(o, t, cam, t0, t_bul):
    """Kumsalda metal dedektörü: sağa sola süpürür, para bulununca halkalar ve parıltı."""
    k = _sc(cam)
    para = (1500, 1250)
    sal = math.sin((t - t0) * 3.2) * 120 if t < t_bul else 0
    bx, by = para[0] + sal, para[1] - 40
    P = cam(np.array([(bx + 60, by - 20), (bx + 300, by - 520)], np.float32)).astype(int)
    cv2.line(o, tuple(P[0]), tuple(P[1]), (150, 150, 160, 255), max(3, int(12 * k)), cv2.LINE_AA)
    cv2.line(o, tuple(P[0]), tuple(P[1]), KOYU + (255,), max(1, int(3 * k)), cv2.LINE_AA)
    kutu(o, bx + 250, by - 470, bx + 320, by - 420, (60, 60, 70), cam)
    q = cam(np.array([(bx, by)], np.float32))[0].astype(int)
    cv2.ellipse(o, tuple(q), (int(85 * k), int(24 * k)), 0, 0, 360, (40, 40, 46, 255), max(3, int(14 * k)), cv2.LINE_AA)
    cv2.ellipse(o, tuple(q), (int(85 * k), int(24 * k)), 0, 0, 360, SARI + (255,), max(2, int(5 * k)), cv2.LINE_AA)
    # gömülü para (kesit gibi yarı görünür)
    daire(o, (para[0], para[1] + 70), 26, (250, 200, 70), cam, 255, True, 4)
    if t >= t_bul:
        u = t - t_bul
        for i in range(3):
            r = ((u * 1.4 + i / 3) % 1)
            cv2.ellipse(o, tuple(q), (int((90 + 160 * r) * k), int((30 + 60 * r) * k)), 0, 0, 360, SARI + (int(255 * (1 - r)),), max(2, int(8 * k)), cv2.LINE_AA)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    P = []
    t_hiss = W('hissediyor') - .05
    KANCA = [(0, 1111, 560, 2.2), (.9, 1111, 545, 2.35), (c[1], 1111, 540, 2.45)]
    # 0) KANCA: tek büyük nesne, trafik ışığı yakın plan; "hissediyor" ile yeşile döner.
    P.append(Plan(c[0], c[1], KESIT, KANCA,
        efektler=[lambda o, t, cam: isik(o, t, cam, t_hiss)]))
    # 1) Kırmızıda bekliyorsun, yol bomboş; sen gelince yeşil.
    t_yes = W('yeşile') - .05
    P.append(Plan(c[1], c[2], KESIT, [(c[1], 760, 860, 1.25), (c[2], 720, 880, 1.35)],
        efektler=[lambda o, t, cam: isik(o, t, cam, t_yes),
                  lambda o, t, cam: araba(o, cam, keyed([(c[1], -300), (W('gelince') - .3, 660)], t)[0]),
                  lambda o, t, cam: ef_etiket(o, t, W('bomboş') - .1, c[2] + .1, (640, 760), 'yol bomboş', cam, KOYU, 46)]))
    # 2) Durduğun yerde asfaltta ince, kesik çizgiler: üstten bakış, çizgiler vurgulanır.
    P.append(Plan(c[2], c[3], UST, [(c[2], 540, 1000, 1.05), (c[3], 540, 1040, 1.15)],
        efektler=[lambda o, t, cam: ef_vurgu(o, t, W('çizgiler') - .2, c[3] + .1, (220, 620, 860, 1460), cam=cam),
                  lambda o, t, cam: ef_etiket(o, t, W('kesik') - .1, c[3] + .1, (540, 560), 'asfalta kesilmiş çizgi', cam, KOYU, 40)]))
    # 3) Altlarında birkaç tur döşenmiş tel halka.
    P.append(Plan(c[3], c[4], UST, [(c[3], 540, 1040, 1.15), (c[4], 540, 1040, 1.25)],
        efektler=[lambda o, t, cam: halka_cizgi(o, t, W('birkaç') - .1, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('tel') - .1, c[4] + .1, (540, 1040), 'tel halka', cam, (200, 100, 30), 52)]))
    # 4) Yön değiştiren akım, manyetik alan: kesitte yakın.
    t_ak, t_mag = W('akım') - .2, W('manyetik') - .2
    P.append(Plan(c[4], c[5], KESIT, [(c[4], 660, 1080, 1.7), (c[5], 660, 1060, 1.85)],
        efektler=[lambda o, t, cam: akim(o, t, cam),
                  lambda o, t, cam: alan(o, t, t_mag, c[5] + .3, cam),
                  lambda o, t, cam: ef_etiket(o, t, t_ak, c[5] + .1, (660, 700), 'akım: ileri, geri, ileri', cam, (200, 100, 30), 40),
                  lambda o, t, cam: ef_etiket(o, t, t_mag + .2, c[5] + .1, (660, 790), 'manyetik alan', cam, MAVI, 46)]))
    # 5) Araba alana girince altındaki metalde girdap akımları.
    t_gir, t_gd = W('girince') - .3, W('girdap') - .1
    P.append(Plan(c[5], c[6], KESIT, [(c[5], 660, 1060, 1.6), (c[6], 660, 1040, 1.8)],
        efektler=[lambda o, t, cam: akim(o, t, cam),
                  lambda o, t, cam: alan(o, t, c[5] - .3, c[6] + .3, cam, ezik=min(1, max(0, (t - t_gir) / .8))),
                  lambda o, t, cam: araba(o, cam, keyed([(c[5], -250), (t_gir + .7, 660)], t)[0],
                                          girdap=min(1, max(0, (t - t_gd) / .3)), t=t),
                  lambda o, t, cam: ef_etiket(o, t, t_gd, c[6] + .1, (660, 820), 'girdap akımları', cam, KOYU, 46)]))
    # 6) Halkanın elektrik ayarı bozulur: gösterge iğnesi kayar.
    t_boz = W('bozuyor') - .2
    P.append(Plan(c[6], c[7], KESIT, [(c[6], 780, 860, 1.5), (c[7], 800, 860, 1.6)],
        efektler=[lambda o, t, cam: araba(o, cam, 660, girdap=1.0, t=t),
                  lambda o, t, cam: akim(o, t, cam),
                  lambda o, t, cam: gosterge(o, t, cam, (880, 560), ease(min(1, max(0, (t - t_boz) / .5))) * .9, esik=.5),
                  lambda o, t, cam: ef_etiket(o, t, W('ayarını') - .1, c[7] + .1, (880, 720), 'halkanın ayarı', cam, KOYU, 40)]))
    # 7) Dolap değişimi yakalar, ışığa "biri bekliyor" der: sinyal kablodan dolaba, oradan ışığa.
    t_dl, t_biri = W('dolap') - .1, W('biri') - .1
    yol_sinyal = [(LX1, 1200), (1290, 1200), (1290, 1000), (1305, 900), (1250, 820), (1150, 700)]
    P.append(Plan(c[7], c[8], KESIT, [(c[7], 900, 860, 1.3), (c[8], 900, 820, 1.4)],
        efektler=[lambda o, t, cam: isik(o, t, cam, W('diyor') - .05),
                  lambda o, t, cam: araba(o, cam, 660, girdap=1.0, t=t),
                  lambda o, t, cam: akim(o, t, cam),
                  lambda o, t, cam: ef_yol_akis(o, t, t_dl, c[8] + .1, yol_sinyal, cam, n=6, hiz=1.2, renk=SARI, r=16),
                  lambda o, t, cam: ef_etiket(o, t, t_biri, c[8] + .1, (1000, 820), 'biri bekliyor!', cam, YESIL, 44)]))
    # 8) Peki bisiklet neden bazen fark edilmiyor? Emre bisikletiyle kırmızıda, şaşkın.
    P.append(Plan(c[8], c[9], KESIT, [(c[8], 780, 900, 1.35), (c[9], 760, 920, 1.45)],
        karakterler=[K('emre', 'saskin', 470, YOL + 4, 360, hareket='nefes')],
        efektler=[lambda o, t, cam: isik(o, t, cam, None),
                  lambda o, t, cam: bisiklet(o, cam, 680),
                  lambda o, t, cam: ef_etiket(o, t, W('fark') - .1, c[9] + .1, (680, 820), 'hâlâ kırmızı?', cam, KIRMIZI, 46)]))
    # 9) Az metal: girdap minicik, gösterge eşiğe varmıyor.
    t_az = W('metal') - .2
    P.append(Plan(c[9], c[10], KESIT, [(c[9], 780, 860, 1.45), (c[10], 800, 860, 1.55)],
        efektler=[lambda o, t, cam: bisiklet(o, cam, 680, girdap=1.0, t=t),
                  lambda o, t, cam: akim(o, t, cam),
                  lambda o, t, cam: gosterge(o, t, cam, (880, 560), ease(min(1, max(0, (t - t_az) / .5))) * .25, esik=.5),
                  lambda o, t, cam: ef_etiket(o, t, W('eşiği') - .1, c[10] + .1, (880, 720), 'eşiğe varmıyor', cam, KIRMIZI, 40),
                  lambda o, t, cam: ef_etiket(o, t, t_az, c[10] + .1, (560, 780), 'az metal', cam, KOYU, 46)]))
    # 10) Tıpkı kumsalda bozuk para arayan metal dedektörü.
    t_para = W('para') - .05
    P.append(Plan(c[10], c[11], KUMSAL, [(c[10], 1500, 1200, 1.5), (c[11], 1500, 1180, 1.7)],
        efektler=[lambda o, t, cam: dedektor(o, t, cam, c[10], t_para),
                  lambda o, t, cam: ef_etiket(o, t, W('dedektörü') - .3, c[11] + .1, (1500, 820), 'aynı ilke', cam, KOYU, 46)]))
    # 11) Döngü: yeni bir araba halkaya gelir, kamera kanca kadrajına (ışık yakın plan, kırmızı) döner.
    t_cz = W('çizgiler') - .1
    P.append(Plan(c[11], son, KESIT, [(c[11], 700, 960, 1.3), (c[11] + 1.0, 760, 900, 1.35), (son - .9, 1111, 560, 2.2), (son, 1111, 560, 2.2)],
        efektler=[lambda o, t, cam: araba(o, cam, keyed([(c[11], -300), (c[11] + 1.0, 660)], t)[0], renk=(236, 150, 60)),
                  lambda o, t, cam: akim(o, t, cam),
                  lambda o, t, cam: alan(o, t, c[11], son + 1, cam, ezik=1.0),
                  lambda o, t, cam: isik(o, t, cam, None),
                  lambda o, t, cam: ef_etiket(o, t, t_cz, son - 1.0, (660, 800), 'o çizgiler', cam, (200, 100, 30), 46)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:12]]
    cues.append({'t': round(t_para + .05, 3), 'type': 'shimmer'})
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'bu trafik ışığı', 'dev': 'kör', 'alt': 'ama geldiğini biliyor', 'until': 1.45, 'y': .15},
        'sarsinti': [],
        'kartlar': [(c[6] + .15, c[7] - .05, 'Endüktans düşer', 'araba gelince halkanın ayarı değişir', .46),
                    (c[9] + .15, c[10] - .05, 'Kaynak: ABD Karayolları (FHWA)', 'Trafik Dedektörü El Kitabı', .47)],
        'altyazi_y': .71,
        'cues': cues,
    }
