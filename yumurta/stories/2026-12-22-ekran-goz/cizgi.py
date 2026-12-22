# Ekrana uzun bakınca gözün neden kurur? (22 Aralık 2026, 19:00) : çizgi stili, kalıp A (izleyici dener: kaç kez kırptın?).
# Ten ve kesit zeminleri kodla (arkaplan_ciz.py); kadrodan: yatak-odasi-gece, salon-aksam, emre.
# Göz (kapak, iris, ekran yansıması, kızarma), gözyaşı tabakası kesiti, telefon, kitap ve sayaç bu dosyada kodla çizilir.
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, _fade, ease, etiket_img, over_paste
from yardimci import ef_etiket

TEN, KESIT, ODA, SALON = 'goz-ten.png', 'goz-kesit-zemin.png', 'yatak-odasi-gece.png', 'salon-aksam.png'
KOYU, KIRMIZI, MAVI, SARI, TURUNCU, YESIL = (30, 22, 44), (226, 62, 52), (40, 120, 220), (255, 214, 64), (255, 140, 50), (60, 160, 90)
TENR, GOZYASI = (238, 190, 156), (120, 200, 255)
GX, GY, GR = 640, 1000, 330     # yakın plandaki gözün merkezi ve yarı genişliği


def _sc(cam):
    q = cam(np.array([[0, 0], [100, 0]], np.float32)); return (q[1, 0] - q[0, 0]) / 100


def _q(cam, pts):
    return cam(np.array(pts, np.float32)).astype(np.int32)


def _badem(cx, cy, R, ust=.62, alt=.5, n=24):
    """Badem biçimli göz açıklığı: üst ve alt yay."""
    xs = np.linspace(-1, 1, n)
    up = [(cx + R * x, cy - R * ust * (1 - x * x) ** .8) for x in xs]
    dn = [(cx + R * x, cy + R * alt * (1 - x * x) ** .9) for x in xs[::-1]]
    return up, dn


def goz(o, cam, kapak=0.0, kizar=0.0, ekran=0.0, kuru_alt=0.0, cx=GX, cy=GY, R=GR, A=255):
    """kapak 0 açık - 1 kapalı. ekran: irise ve göze düşen mavi telefon ışığı. kuru_alt: alt yarıda kızarık kuru bölge."""
    k = _sc(cam)
    up, dn = _badem(cx, cy, R)
    acik = up + dn
    tmp = np.zeros_like(o)
    cv2.fillPoly(tmp, [_q(cam, acik)], (252, 250, 246, 255), cv2.LINE_AA)
    # kızarma: kenarlardan merkeze kılcal damarlar
    if kizar > .01:
        rng = np.random.default_rng(3)
        for i in range(14):
            side = -1 if i % 2 else 1
            y0 = cy + rng.uniform(-.25, .25) * R
            pts = [(cx + side * R * (.95 - .08 * j), y0 + rng.uniform(-10, 10) + 6 * j * math.sin(i + j)) for j in range(7)]
            cv2.polylines(tmp, [_q(cam, pts)], False, (226, 70, 70, int(255 * min(1, kizar))), max(1, int(5 * k)), cv2.LINE_AA)
    if kuru_alt > .01:
        lay = tmp.copy()
        cv2.ellipse(lay, tuple(_q(cam, [(cx, cy + R * .38)])[0]), (int(R * .95 * k), int(R * .22 * k)), 0, 0, 360, (240, 120, 110, 255), -1, cv2.LINE_AA)
        tmp = cv2.addWeighted(lay, .55 * kuru_alt, tmp, 1 - .55 * kuru_alt, 0)
    # iris, göz bebeği, ışık
    ic = tuple(_q(cam, [(cx, cy)])[0])
    ri = int(R * .42 * k)
    iris = tuple(int(a * (1 - .35 * ekran) + b * .35 * ekran) for a, b in zip((120, 78, 44), (70, 120, 220)))
    cv2.circle(tmp, ic, ri, iris + (255,), -1, cv2.LINE_AA)
    cv2.circle(tmp, ic, int(ri * .72), tuple(int(v * .8) for v in iris) + (255,), max(2, int(6 * k)), cv2.LINE_AA)
    cv2.circle(tmp, ic, int(ri * .45), (18, 14, 22, 255), -1, cv2.LINE_AA)
    cv2.circle(tmp, ic, ri, KOYU + (255,), max(2, int(6 * k)), cv2.LINE_AA)
    if ekran > .01:   # irisde telefon ekranının yansıması
        x0, y0 = ic[0] - int(ri * .55), ic[1] - int(ri * .62)
        cv2.rectangle(tmp, (x0, y0), (x0 + int(ri * .34), y0 + int(ri * .56)), (200, 230, 255, int(255 * ekran)), -1, cv2.LINE_AA)
    else:
        cv2.circle(tmp, (ic[0] - int(ri * .4), ic[1] - int(ri * .4)), int(ri * .18), (255, 255, 255, 255), -1, cv2.LINE_AA)
    # açıklık dışında kalanları kırp
    m = np.zeros(o.shape[:2], np.uint8); cv2.fillPoly(m, [_q(cam, acik)], 255, cv2.LINE_AA)
    tmp[:, :, 3] = (tmp[:, :, 3].astype(np.float32) * m / 255).astype(np.uint8)
    # üst göz kapağı: açıklığın üst yayından alt yaya doğru iner
    if kapak > .01:
        lid = [(x, yu + (yd - yu) * kapak) for (x, yu), (_, yd) in zip(up, dn[::-1])]
        cv2.fillPoly(tmp, [_q(cam, up[::-1] + lid)], TENR + (255,), cv2.LINE_AA)
        cv2.polylines(tmp, [_q(cam, lid)], False, KOYU + (255,), max(3, int(12 * k)), cv2.LINE_AA)
    sel = tmp[:, :, 3] > 0
    al = tmp[:, :, 3:4].astype(np.float32) / 255 * A / 255
    o[sel, :3] = (tmp[sel, :3] * al[sel] + o[sel, :3] * (1 - al[sel])).astype(np.uint8)
    o[sel, 3] = np.maximum(o[sel, 3], (tmp[sel, 3].astype(np.float32) * A / 255).astype(np.uint8))
    # dış çizgi ve kirpikler
    lid_line = [(x, yu + (yd - yu) * kapak) for (x, yu), (_, yd) in zip(up, dn[::-1])]
    cv2.polylines(o, [_q(cam, lid_line)], False, KOYU + (A,), max(3, int(14 * k)), cv2.LINE_AA)
    cv2.polylines(o, [_q(cam, dn)], False, KOYU + (A,), max(2, int(9 * k)), cv2.LINE_AA)
    for j in range(3, 22, 3):
        x, y = lid_line[j]
        u = (j - 11.5) / 11.5
        cv2.line(o, tuple(_q(cam, [(x, y)])[0]), tuple(_q(cam, [(x + 40 * u, y - 55 + 15 * abs(u))])[0]), KOYU + (A,), max(2, int(9 * k)), cv2.LINE_AA)


def kirp_egri(t, kirpmalar, d=.22):
    """Kırpma anlarının listesinden kapak değeri (0-1-0)."""
    v = 0.0
    for t0 in kirpmalar:
        u = (t - t0) / d
        if 0 <= u <= 1: v = max(v, math.sin(math.pi * u))
    return v


def ekran_isigi(o, cam, guc, cx=GX, cy=GY + 700):
    """Aşağıdan gelen mavi telefon ışığı."""
    if guc <= 0: return
    H, W = o.shape[:2]
    f = 8
    lay = np.zeros((H // f + 1, W // f + 1, 4), np.uint8)
    q = _q(cam, [(cx, cy)])[0] / f
    cv2.ellipse(lay, (int(q[0]), int(q[1])), (int(W * .8 / f), int(H * .45 / f)), 0, 0, 360, (120, 180, 255, int(90 * guc)), -1, cv2.LINE_AA)
    lay = cv2.resize(cv2.GaussianBlur(lay, (0, 0), 60 / f), (W, H), interpolation=cv2.INTER_LINEAR)
    m = lay[:, :, 3] > 0
    al = lay[:, :, 3:4].astype(np.float32) / 255
    o[m, :3] = (lay[m, :3] * al[m] + o[m, :3] * (1 - al[m])).astype(np.uint8)
    o[m, 3] = np.maximum(o[m, 3], lay[m, 3])


def sayac(o, t, t0, t1, cam, xy, ust, sayi, renk=KOYU, A=1.0):
    a = _fade(t, t0, t1, .18) * A
    if a <= 0: return
    q = cam(np.array([xy], np.float32))[0]
    over_paste(o, etiket_img(ust, 46, (255, 255, 255), renk), q[0], q[1] - 70, a)
    over_paste(o, etiket_img(sayi, 96, (255, 255, 255), renk), q[0], q[1] + 30, a)


def telefon(o, cam, x, y, s=1.0, soru=0.0, A=255):
    k = _sc(cam)
    w, h, r = 230 * s, 440 * s, 46 * s
    def rr(x0, y0, x1, y1, r):
        pts = []
        for (cx, cy, a0) in [(x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)]:
            for a in np.linspace(a0, a0 + 90, 6): pts.append((cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))))
        return pts
    cv2.fillPoly(o, [_q(cam, rr(x - w, y - h, x + w, y + h, r))], (40, 40, 54, A), cv2.LINE_AA)
    cv2.polylines(o, [_q(cam, rr(x - w, y - h, x + w, y + h, r))], True, KOYU + (A,), max(2, int(8 * k)), cv2.LINE_AA)
    cv2.fillPoly(o, [_q(cam, rr(x - w + 24 * s, y - h + 40 * s, x + w - 24 * s, y + h - 40 * s, 20 * s))], (186, 220, 255, A), cv2.LINE_AA)
    for j in range(6):   # yazı satırları
        yy = y - h + 110 * s + j * 90 * s
        cv2.line(o, tuple(_q(cam, [(x - w + 70 * s, yy)])[0]), tuple(_q(cam, [(x + w - (70 + 60 * (j % 3)) * s, yy)])[0]), (110, 150, 200, A), max(2, int(22 * s * k)), cv2.LINE_AA)
    if soru > 0:
        q = cam(np.array([(x, y)], np.float32))[0]
        over_paste(o, etiket_img('?', int(260 * s * k * 1.5), KIRMIZI), q[0], q[1], soru)


def kitap(o, cam, x, y, s=1.0, A=255):
    k = _sc(cam)
    for side in (-1, 1):
        pts = [(x, y - 260 * s), (x + side * 420 * s, y - 300 * s), (x + side * 420 * s, y + 260 * s), (x, y + 300 * s)]
        cv2.fillPoly(o, [_q(cam, pts)], (250, 244, 226, A), cv2.LINE_AA)
        cv2.polylines(o, [_q(cam, pts)], True, KOYU + (A,), max(2, int(8 * k)), cv2.LINE_AA)
        for j in range(7):
            yy = y - 190 * s + j * 66 * s
            cv2.line(o, tuple(_q(cam, [(x + side * 60 * s, yy)])[0]), tuple(_q(cam, [(x + side * (360 - 50 * (j % 2)) * s, yy - side * 0)])[0]), (150, 140, 130, A), max(2, int(14 * s * k)), cv2.LINE_AA)


def kesit(o, t, cam, film=1.0, kapak=0.0, buhar=0.0, kuru=0.0):
    """Gözün yandan kesiti (göz küresi sağa bakar). film: gözyaşı tabakası kalınlığı 0-1; kapak: üst kapağın ön yüzde inişi."""
    k = _sc(cam)
    cx, cy, R = 600, 980, 290
    cv2.circle(o, tuple(_q(cam, [(cx, cy)])[0]), int(R * k), (250, 248, 244, 255), -1, cv2.LINE_AA)
    cv2.circle(o, tuple(_q(cam, [(cx, cy)])[0]), int(R * k), KOYU + (255,), max(3, int(10 * k)), cv2.LINE_AA)
    # kornea çıkıntısı ve iris
    cv2.ellipse(o, tuple(_q(cam, [(cx + R - 30, cy)])[0]), (int(90 * k), int(190 * k)), 0, -90, 90, (236, 246, 255, 255), -1, cv2.LINE_AA)
    cv2.ellipse(o, tuple(_q(cam, [(cx + R - 30, cy)])[0]), (int(90 * k), int(190 * k)), 0, -90, 90, KOYU + (255,), max(3, int(9 * k)), cv2.LINE_AA)
    cv2.line(o, tuple(_q(cam, [(cx + R - 40, cy - 170)])[0]), tuple(_q(cam, [(cx + R - 40, cy + 170)])[0]), (120, 78, 44, 255), max(4, int(26 * k)), cv2.LINE_AA)
    # gözyaşı tabakası: kornea önünde mavi şerit
    if film > .01:
        th = 26 * film
        cv2.ellipse(o, tuple(_q(cam, [(cx + R - 30, cy)])[0]), (int((90 + th) * k), int((190 + th) * k)), 0, -88, 88, GOZYASI + (235,), max(3, int(th * 1.6 * k)), cv2.LINE_AA)
    if kuru > .01:   # kuru lekeler
        for j, a in enumerate((-50, -10, 30, 60)):
            p = (cx + R - 30 + 100 * math.cos(math.radians(a)), cy + 200 * math.sin(math.radians(a)))
            cv2.circle(o, tuple(_q(cam, [p])[0]), int(22 * k * kuru), KIRMIZI + (int(255 * kuru),), -1, cv2.LINE_AA)
    if buhar > .01:
        for j in range(5):
            u = ((t * .7) + j / 5) % 1
            pts = [(cx + R + 90 + 260 * u + 14 * math.sin(v * 7 + t * 5 + j), cy - 160 + j * 80 - 30 * v) for v in np.linspace(0, 1, 10)]
            cv2.polylines(o, [_q(cam, pts)], False, (200, 230, 255, int(220 * buhar * math.sin(math.pi * u))), max(2, int(10 * k)), cv2.LINE_AA)
    # üst göz kapağı: kornea önünde yay boyunca aşağı iner (kapak 0 -> üstte durur, 1 -> alta kadar örter)
    a1 = -95 + 190 * max(.06, kapak)
    mer = tuple(_q(cam, [(cx + R - 30, cy)])[0])
    ax = (int((90 + 70) * k), int((190 + 70) * k))
    cv2.ellipse(o, mer, ax, 0, -100, a1, KOYU + (255,), max(6, int(96 * k)), cv2.LINE_AA)
    cv2.ellipse(o, mer, ax, 0, -100, a1, TENR + (255,), max(4, int(80 * k)), cv2.LINE_AA)
    # kirpik ucu
    e = (cx + R - 30 + 160 * math.cos(math.radians(a1)), cy + 260 * math.sin(math.radians(a1)))
    cv2.line(o, tuple(_q(cam, [e])[0]), tuple(_q(cam, [(e[0] + 70, e[1] + 10)])[0]), KOYU + (255,), max(3, int(12 * k)), cv2.LINE_AA)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    P = []
    yuk = lambda t, t0, t1: ease(min(1, max(0, (t - t0) / max(t1 - t0, .1))))

    # 0) KANCA: kocaman bir göz, irisinde telefon ekranı, mavi ışık; kırpmıyor.
    P.append(Plan(c[0], c[1], TEN, [(0, 640, 1060, 1.15), (1.0, 640, 1040, 1.32), (c[1], 640, 1030, 1.38)],
        efektler=[lambda o, t, cam: ekran_isigi(o, cam, 1.0),
                  lambda o, t, cam: goz(o, cam, kapak=kirp_egri(t, [1.15]), ekran=1.0)]))

    # 1) Gece telefona bakıyorsun, gözlerin kuruyup yanıyor: yatak odasında Emre, yüzünde mavi ışık.
    P.append(Plan(c[1], c[2], ODA, [(c[1], 1440, 1150, 1.25), (c[2], 1440, 1120, 1.38)],
        karakterler=[K('emre', [(c[1], 'dur'), (W('kuruyup') - .2, 'kasin')], 1440, 1860, 980, hareket='nefes')],
        efektler=[lambda o, t, cam: ekran_isigi(o, cam, .9, 1440, 1400),
                  lambda o, t, cam: telefon(o, cam, 1440, 1330, .42),
                  lambda o, t, cam: ef_etiket(o, t, W('kuruyup') - .05, c[2] + .1, (1180, 700), 'kuru', cam, KIRMIZI, 60),
                  lambda o, t, cam: ef_etiket(o, t, W('yanmaya') - .05, c[2] + .1, (1720, 760), 'yanma', cam, TURUNCU, 60)]))

    # 2) Normalde dakikada 15-20 kez kırparsın: göz sık sık kırpar, sayaç.
    k2 = [c[2] + .35 + .55 * i for i in range(7)]
    P.append(Plan(c[2], c[3], TEN, [(c[2], 640, 1120, 1.05), (c[3], 640, 1100, 1.12)],
        efektler=[lambda o, t, cam: goz(o, cam, kapak=kirp_egri(t, k2)),
                  lambda o, t, cam: sayac(o, t, W('dakikada') - .1, c[3] + .1, cam, (640, 1560), 'normalde dakikada', '15-20 kırpma', YESIL)]))

    # 3) Ekrana dalınca beşte birine düşüyor: mavi ışık, göz kırpmıyor, sayaç düşer.
    P.append(Plan(c[3], c[4], TEN, [(c[3], 640, 1100, 1.12), (c[4], 640, 1060, 1.3)],
        efektler=[lambda o, t, cam: ekran_isigi(o, cam, yuk(t, c[3], c[3] + .5)),
                  lambda o, t, cam: goz(o, cam, kapak=kirp_egri(t, [c[3] + .3]), ekran=yuk(t, c[3], c[3] + .5)),
                  lambda o, t, cam: sayac(o, t, W('beşte') - .15, c[4] + .1, cam, (640, 1500), 'ekrana dalınca', '5\'te 1\'ine kadar', KIRMIZI)]))

    # 4) Her kırpma ince bir gözyaşı tabakası sürüyor: yandan kesit, kapak iner, mavi tabaka yayılır.
    t_sur = W('sürüyor') - .5
    def ef4(o, t, cam):
        u = (t - t_sur) / .5
        kap = math.sin(math.pi * min(1, max(0, u))) if 0 <= u <= 1 else 0
        film = .35 + .65 * yuk(t, t_sur + .25, t_sur + .6)
        kesit(o, t, cam, film=film, kapak=kap)
    P.append(Plan(c[4], c[5], KESIT, [(c[4], 700, 980, 1.05), (c[5], 720, 980, 1.12)],
        efektler=[ef4,
                  lambda o, t, cam: ef_etiket(o, t, W('gözyaşı') - .1, c[5] + .1, (760, 500), 'gözyaşı tabakası', cam, MAVI, 56),
                  lambda o, t, cam: ef_ok(o, t, W('gözyaşı') - .1, c[5] + .1, (980, 560), (960, 760), cam=cam, renk=GOZYASI)]))

    # 5) Kırpmayınca tabaka buharlaşıyor: kesitte buhar, tabaka incelir, kuru lekeler.
    t_buh = W('buharlaşıyor') - .3
    P.append(Plan(c[5], c[6], KESIT, [(c[5], 720, 980, 1.12), (c[6], 740, 980, 1.2)],
        efektler=[lambda o, t, cam: kesit(o, t, cam, film=1 - yuk(t, t_buh, t_buh + 1.4), buhar=yuk(t, t_buh, t_buh + .3), kuru=yuk(t, W('açıkta') - .2, W('açıkta') + .2)),
                  lambda o, t, cam: ef_etiket(o, t, t_buh, c[6] + .1, (820, 560), 'buharlaşıyor', cam, TURUNCU, 56),
                  lambda o, t, cam: ef_etiket(o, t, W('açıkta') - .1, c[6] + .1, (1010, 720), 'göz açıkta', cam, KIRMIZI, 56)]))

    # 6) Peki suçlu ekran mı? Büyük telefon, soru işareti.
    P.append(Plan(c[6], c[7], ODA, [(c[6], 1440, 1000, 1.5), (c[7], 1440, 1000, 1.6)],
        efektler=[lambda o, t, cam: ekran_isigi(o, cam, .8, 1440, 1100),
                  lambda o, t, cam: telefon(o, cam, 1440, 980, 1.0, soru=yuk(t, W('suçlu') - .1, W('suçlu') + .2))]))

    # 7) Kâğıttan okuyanlar da o kadar az kırptı: kitap ve telefon yan yana, eşit sayaç.
    P.append(Plan(c[7], c[8], KESIT, [(c[7], 640, 1000, 1.0), (c[8], 640, 1000, 1.05)],
        efektler=[lambda o, t, cam: kitap(o, cam, 330, 980, .62),
                  lambda o, t, cam: telefon(o, cam, 960, 980, .62),
                  lambda o, t, cam: ef_etiket(o, t, W('kâğıttan') - .15, c[8] + .1, (330, 680), 'kâğıt', cam, KOYU, 60),
                  lambda o, t, cam: ef_etiket(o, t, W('kâğıttan') - .15, c[8] + .1, (960, 620), 'ekran', cam, KOYU, 60),
                  lambda o, t, cam: ef_etiket(o, t, W('az') - .15, c[8] + .1, (640, 980), '=', cam, SARI, 110),
                  lambda o, t, cam: ef_etiket(o, t, W('kırptı') - .2, c[8] + .1, (640, 1380), 'ikisinde de az kırpma', cam, KIRMIZI, 54)]))

    # 8) Kırpmayı azaltan ekran değil, dikkat: göz dar odaklanmış, hedef halkaları.
    def odak(o, t, cam):
        a = yuk(t, W('dikkatin') - .3, W('dikkatin') + .1)
        if a <= 0: return
        k = _sc(cam)
        for j in range(3):
            r = (120 + 110 * j) * (1 + .06 * math.sin(t * 6 - j))
            cv2.circle(o, tuple(_q(cam, [(GX, GY)])[0]), int(r * 1.6 * k), (255, 214, 64, int(230 * a)), max(3, int(10 * k)), cv2.LINE_AA)
    P.append(Plan(c[8], c[9], TEN, [(c[8], 640, 1060, 1.2), (c[9], 640, 1040, 1.4)],
        efektler=[lambda o, t, cam: goz(o, cam, kapak=.18, ekran=.6), odak,
                  lambda o, t, cam: ef_etiket(o, t, W('dikkatin') - .2, c[9] + .1, (640, 1420), 'dikkat', cam, SARI and (200, 140, 20), 66)]))

    # 9) Tıpkı heyecanlı bir sahnede nefesini tutman gibi: salonda Emre, ekran ışığında şaşkın.
    P.append(Plan(c[9], c[10], SALON, [(c[9], 1440, 1180, 1.3), (c[10], 1440, 1150, 1.42)],
        karakterler=[K('emre', 'saskin', 1440, 1860, 950, hareket='nefes')],
        efektler=[lambda o, t, cam: ekran_isigi(o, cam, .5 + .3 * abs(math.sin(t * 7)), 1440, 1300),
                  lambda o, t, cam: ef_etiket(o, t, W('nefesini') - .1, c[10] + .1, (1440, 640), 'nefesini tutarsın', cam, KOYU, 56)]))

    # 10) Kırpmalar daha sık yarım kalıyor: kapak yarıdan döner, alt kısım kurur.
    k10 = [c[10] + .3 + .75 * i for i in range(5)]
    P.append(Plan(c[10], c[11], TEN, [(c[10], 640, 1060, 1.25), (c[11], 640, 1080, 1.35)],
        efektler=[lambda o, t, cam: ekran_isigi(o, cam, .8),
                  lambda o, t, cam: goz(o, cam, kapak=.5 * kirp_egri(t, k10, .3), ekran=.8, kuru_alt=yuk(t, W('yarım') - .2, W('yarım') + .6), kizar=.6 * yuk(t, W('yarım'), W('yarım') + .8)),
                  lambda o, t, cam: ef_etiket(o, t, W('yarım') - .15, c[11] + .1, (640, 560), 'yarım kırpma', cam, KIRMIZI, 60),
                  lambda o, t, cam: ef_ok(o, t, W('yarım') + .1, c[11] + .1, (960, 1360), (860, 1150), cam=cam, renk=KIRMIZI)]))

    # 11) Döngü: kanca kadrajına dön; göz kocaman, irisinde ekran.
    P.append(Plan(c[11], son, TEN, [(c[11], 640, 1030, 1.38), (son - .5, 640, 1060, 1.15), (son, 640, 1060, 1.15)],
        efektler=[lambda o, t, cam: ekran_isigi(o, cam, 1.0),
                  lambda o, t, cam: goz(o, cam, kapak=kirp_egri(t, [W('kırptın') - .1]), ekran=1.0)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:12]]
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'bu videoda kaç kez', 'dev': 'göz', 'alt': 'kırpacaksın?', 'until': 1.45, 'y': .15},
        'sarsinti': [],
        'kartlar': [(c[7] + .3, W('az') - .25, 'Kaynak: Chu ve ark., 2014', 'Ekranda ve kâğıtta kırpma aynı', .5),
                    (c[3] + .2, W('beşte') - .25, 'Kaynak: Patel ve ark., 1991', 'Ekranda kırpma 5 kat azaldı', .5)],
        'altyazi_y': .71,
        'cues': cues,
    }
