# Gözlerin kapalıyken tek ayak üstünde neden duramazsın? (27 Aralık 2026, 19:00) : çizgi stili, kalıp A (izleyici dener).
# Zeminler: oturma-odasi, ic-kulak-kanallar (kadrodan), mikrodalga-zemin (kodla, 24 Aralık); karakter: emre (dur, tek-ayak,
# tek-ayak-kapali; son ikisi dur.png'den kodla türetildi). Beyin, üç haberci, sallantı çizgileri, destek tabanı bu dosyada kodla çizilir.
# Tavsiye ve teşhis yok; denemeyi güvenli yerde yapma uyarısı açıklamada.
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_ok, _fade, ease, etiket_img, over_paste
from yardimci import ef_etiket, ef_yol_akis

ODA, KULAK, ZEMIN = 'oturma-odasi.png', 'ic-kulak-kanallar.png', 'mikrodalga-zemin.png'
KOYU, KIRMIZI, MAVI, SARI, TURUNCU, YESIL, MOR = (30, 22, 44), (226, 62, 52), (40, 120, 220), (255, 214, 64), (255, 140, 50), (60, 170, 90), (150, 90, 200)
BEYAZ, PEMBE, PEMBE2, TEN = (250, 250, 252), (240, 150, 170), (214, 110, 136), (246, 196, 160)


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


def _ell(o, cam, xy, rx, ry, renk, A=255, kont=5):
    q = cam(np.array([xy], np.float32))[0]; k = _sc(cam)
    cv2.ellipse(o, (int(q[0]), int(q[1])), (max(2, int(rx * k)), max(2, int(ry * k))), 0, 0, 360, renk + (A,), -1, cv2.LINE_AA)
    if kont: cv2.ellipse(o, (int(q[0]), int(q[1])), (max(2, int(rx * k)), max(2, int(ry * k))), 0, 0, 360, KOYU + (A,), max(2, int(kont * k)), cv2.LINE_AA)


def sallanti(o, cam, cx, cy, h, t, A=1.0):
    """Karakterin iki yanında kıpırdayan yay çizgileri (sallanıyor)."""
    if A <= 0: return
    a = int(255 * A)
    for side in (-1, 1):
        for j in range(2):
            ph = math.sin(t * 9 + j + side)
            x = cx + side * (h * .30 + j * 46)
            pts = [(x + side * 18 * math.sin(u * math.pi) + ph * 6, cy - h * .55 + u * h * .22) for u in np.linspace(0, 1, 12)]
            _line(o, cam, pts, KOYU, 16, a); _line(o, cam, pts, BEYAZ, 9, a)


def sway(x, y, t0, t1, amp, per=.9):
    """Sağa sola salınan yol (x, y ayak hizası)."""
    out = []; t = t0; i = 0
    while t <= t1 + per:
        out.append((t, x + (amp if i % 2 else -amp) * (1 if i else 0), y)); t += per / 2; i += 1
    return out


def goz_ikon(o, cam, xy, s, A=255, kapali=False):
    x, y = xy
    _poly(o, cam, [(x - 90 * s, y), (x - 40 * s, y - 50 * s), (x + 40 * s, y - 50 * s), (x + 90 * s, y), (x + 40 * s, y + 50 * s), (x - 40 * s, y + 50 * s)], BEYAZ, A, 6 * s)
    if kapali:
        _line(o, cam, [(x - 80 * s, y), (x + 80 * s, y)], KOYU, 10 * s, A)
    else:
        _circ(o, cam, (x, y), 34 * s, MAVI, A, 5 * s); _circ(o, cam, (x, y), 15 * s, KOYU, A, 0)


def kulak_ikon(o, cam, xy, s, A=255):
    x, y = xy
    for i, (rx, ry, ang) in enumerate([(60, 34, 0), (60, 34, 60), (60, 34, 120)]):
        q = cam(np.array([[x, y - 20 * s]], np.float32))[0]; k = _sc(cam)
        cv2.ellipse(o, (int(q[0]), int(q[1])), (int(rx * s * k), int(ry * s * k)), ang, 0, 360, KOYU + (A,), max(2, int(18 * s * k)), cv2.LINE_AA)
        cv2.ellipse(o, (int(q[0]), int(q[1])), (int(rx * s * k), int(ry * s * k)), ang, 0, 360, (110, 190, 240) + (A,), max(2, int(10 * s * k)), cv2.LINE_AA)
    _circ(o, cam, (x, y + 50 * s), 34 * s, (110, 190, 240), A, 6 * s)


def ayak_ikon(o, cam, xy, s, A=255):
    x, y = xy
    pts = []
    for a in np.linspace(0, 2 * math.pi, 40):
        pts.append((x + 46 * s * math.cos(a) * (1 - .25 * math.sin(a)), y + 90 * s * math.sin(a)))
    _poly(o, cam, pts, TEN, A, 6 * s)
    for i, (dx, r) in enumerate([(-30, 16), (-6, 13), (14, 12), (30, 10), (42, 9)]):
        _circ(o, cam, (x + dx * s, y - 110 * s + abs(dx) * .3 * s), r * s, TEN, A, 4 * s)


def beyin(o, cam, xy, s, A=255, t=0.0, parla=0.0):
    x, y = xy
    if parla > 0: _ell(o, cam, (x, y), 230 * s, 170 * s, SARI, int(A * .25 * parla), 0)
    _ell(o, cam, (x, y), 190 * s, 130 * s, PEMBE, A, 8 * s)
    for i in range(5):
        xx = x + (-140 + i * 70) * s
        pts = [(xx + 18 * s * math.sin(u * 6), y - 100 * s + u * 200 * s) for u in np.linspace(0, 1, 14)]
        _line(o, cam, pts, PEMBE2, 8 * s, A)
    _line(o, cam, [(x, y - 125 * s), (x, y + 125 * s)], PEMBE2, 8 * s, A)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    PL = []
    yuk = lambda t, t0, t1: ease(min(1, max(0, (t - t0) / max(t1 - t0, .1))))
    EX, EY, EH = 660, 1800, 1150         # Emre oturma odasında, halının üstünde
    EH0 = 860                            # kanca ve döngü planında (kapak yazısının altında kalsın)

    # 0) KANCA: tek büyük karakter, gözü kapalı tek ayak, sallanıyor; iki yanda sallantı çizgileri
    PL.append(Plan(c[0], c[1], ODA, [(0, 640, 1150, 1.0), (1.45, 650, 1170, 1.06), (c[1], 660, 1200, 1.12)],
        karakterler=[K('emre', 'tek-ayak-kapali', EX, EY, EH0, hareket='titre', yol=sway(EX, EY, 0, c[1], 18, .7))],
        efektler=[lambda o, t, cam: sallanti(o, cam, EX, EY, EH0, t, 1.0)]))

    # 1) Hemen dene: ayağa kalk ve bir ayağını kaldır: Emre düz durur, "kaldır"da tek ayağa geçer; "dene!" etiketi
    t_ka = W('kaldır') - .15
    PL.append(Plan(c[1], c[2], ODA, [(c[1], 640, 1180, 1.0), (c[2], 650, 1200, 1.06)],
        karakterler=[K('emre', [(c[1], 'dur'), (t_ka, 'tek-ayak')], EX, EY, EH, hareket='nefes')],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('dene') - .15, c[2] + .1, (EX, 520), 'sen de dene!', cam, TURUNCU, 64)]))

    # 2) Gözlerin açıkken rahatça duruyorsun: sabit, yeşil onay
    def ef2(o, t, cam):
        a = _fade(t, W('rahatça') - .2, c[3] + .1, .2)
        if a > 0:
            _circ(o, cam, (EX + 230, 700), 70, YESIL, int(255 * a), 6)
            _line(o, cam, [(EX + 196, 700), (EX + 222, 730), (EX + 270, 668)], BEYAZ, 16, int(255 * a))
    PL.append(Plan(c[2], c[3], ODA, [(c[2], 650, 1100, 1.25), (c[3], 650, 1090, 1.32)],
        karakterler=[K('emre', 'tek-ayak', EX, EY, EH, hareket='nefes')],
        efektler=[ef2, lambda o, t, cam: ef_etiket(o, t, W('açıkken') - .2, c[3] + .1, (EX, 520), 'gözler açık', cam, YESIL, 60)]))

    # 3) Şimdi gözlerini kapat... ve sallanmaya başladın: "kapat"ta gözler kapanır, sallantı büyür (komik an)
    t_kp, t_sl = W('kapat') - .1, W('sallanmaya', 2) - .2
    PL.append(Plan(c[3], c[4], ODA, [(c[3], 650, 1100, 1.3), (t_sl, 655, 1160, 1.18), (c[4], 660, 1200, 1.1)],
        karakterler=[K('emre', [(c[3], 'tek-ayak'), (t_kp, 'tek-ayak-kapali')], EX, EY, EH,
                       hareket=[(c[3], 'nefes'), (t_sl, 'titre')], yol=[(c[3], EX, EY)] + sway(EX, EY, t_sl, c[4], 30, .6))],
        efektler=[lambda o, t, cam: sallanti(o, cam, EX, EY, EH, t, yuk(t, t_sl, t_sl + .3)),
                  lambda o, t, cam: ef_etiket(o, t, t_kp, c[4] + .1, (EX, 520), 'gözler kapalı', cam, KIRMIZI, 60)]))

    # 4) Beynin dengeyi üç haberciyi dinleyerek kurar: beyin üstte, üç ikon altta, oklar beyne akar
    B = (640, 560)
    HB = [((300, 1060), 'göz'), ((640, 1100), 'iç kulak'), ((980, 1060), 'ayak')]
    def ikonlar(o, t, cam, t0, sus=None):
        for i, ((x, y), ad) in enumerate(HB):
            a = int(255 * yuk(t, t0 + i * .15, t0 + i * .15 + .25))
            if a <= 0: continue
            _circ(o, cam, (x, y), 120, BEYAZ, a, 7)
            if i == 0: goz_ikon(o, cam, (x, y), 1.0, a, kapali=(sus is not None and t > sus))
            elif i == 1: kulak_ikon(o, cam, (x, y), 1.0, a)
            else: ayak_ikon(o, cam, (x, y + 20), .8, a)
    def ef4(o, t, cam):
        t_ha = W('haberciyi') - .3
        beyin(o, cam, B, 1.0, t=t, parla=yuk(t, W('kurar') - .2, W('kurar')))
        ikonlar(o, t, cam, c[4] + .1)
        for i, ((x, y), ad) in enumerate(HB):
            ef_ok(o, t, t_ha + i * .12, c[5] + .1, (x + (640 - x) * .18, y - 130), (B[0] + (x - 640) * .35, B[1] + 150), cam=cam, renk=SARI, kalin=14)
    PL.append(Plan(c[4], c[5], ZEMIN, [(c[4], 640, 1000, 1.05), (c[5], 640, 990, 1.1)],
        efektler=[ef4,
                  lambda o, t, cam: ef_etiket(o, t, W('üç') - .2, c[5] + .1, (640, 320), '3 haberci', cam, KOYU, 62),
                  lambda o, t, cam: ef_etiket(o, t, W('dengeyi') - .2, c[5] + .1, (640, 770), 'beyin', cam, PEMBE2, 48)]))

    # 5) Gözlerin odaya göre ne kadar eğildiğini görür: oda, Emre eğik; pencere çizgisi (yatay) ve gövde ekseni arası açı
    t_eg = W('eğildiğini') - .3
    def ef5(o, t, cam):
        u = yuk(t, t_eg, t_eg + .4)
        a = int(255 * u)
        if a <= 0: return
        _line(o, cam, [(120, 470), (1160, 470)], BEYAZ, 10, a)                    # pencere pervazı: yatay referans
        tilt = math.radians(8 * math.sin(t * 2.2))
        top = (EX + math.sin(tilt) * 1100, EY - math.cos(tilt) * 1100)
        _line(o, cam, [(EX, EY - 40), top], SARI, 12, a)
        _line(o, cam, [(EX, EY - 40), (EX, EY - 1140)], BEYAZ, 6, int(a * .7))
    PL.append(Plan(c[5], c[6], ODA, [(c[5], 650, 1150, 1.1), (c[6], 650, 1140, 1.16)],
        karakterler=[K('emre', 'tek-ayak', EX, EY, EH, hareket='nefes', yol=sway(EX, EY, c[5], c[6], 14, 1.1))],
        efektler=[ef5, lambda o, t, cam: ef_etiket(o, t, W('gözlerin', 2) - .2, c[6] + .1, (EX, 620), '1  göz', cam, MAVI, 62)]))

    # 6) İç kulaktaki sıvı dolu kanallar dönüşü ve eğimi algılar: iç kulak kesiti, kanallarda akan sıvı
    t_sv, t_do = W('sıvı') - .3, W('dönüşünü') - .3
    K1 = [(1180, 520), (1260, 300), (1420, 220), (1560, 320), (1560, 560), (1450, 760), (1300, 800)]
    K2 = [(1480, 860), (1520, 600), (1700, 440), (1880, 520), (1900, 760), (1760, 900)]
    def ef6(o, t, cam):
        ef_yol_akis(o, t, t_sv, c[7] + .1, K1, cam, n=6, hiz=.55, renk=(60, 140, 240), r=20)
        ef_yol_akis(o, t, t_do, c[7] + .1, K2, cam, n=5, hiz=.6, renk=(60, 140, 240), r=20)
    PL.append(Plan(c[6], c[7], KULAK, [(c[6], 1560, 760, 1.15), (c[7], 1580, 740, 1.24)],
        efektler=[ef6,
                  lambda o, t, cam: ef_etiket(o, t, W('iç') - .1, c[7] + .1, (1580, 330), '2  iç kulak', cam, MAVI, 62),
                  lambda o, t, cam: ef_etiket(o, t, t_sv + .2, c[7] + .1, (1580, 430), 'sıvı dolu kanallar', cam, KOYU, 46)]))

    # 7) Ayak tabanı ve eklemler ağırlığın kaydığını hisseder: yakın plan ayak; taban altında basınç noktaları kayar
    t_ky = W('kaydığını') - .3
    FY = 1450
    def ef7(o, t, cam):
        a = _fade(t, W('tabanın') - .2, c[8] + .1, .2)
        if a <= 0: return
        sh = 60 * math.sin(t * 2.4) * yuk(t, t_ky, t_ky + .3)
        for i in range(5):
            x = EX - 210 + i * 70
            r = 22 + 18 * max(0, 1 - abs(x - (EX - 70 + sh)) / 160)
            _circ(o, cam, (x, FY + 14), r, KIRMIZI, int(220 * a), 4)
        ef_ok(o, t, t_ky, c[8] + .1, (EX - 140, FY - 120), (EX + 20, FY - 120), cam=cam, renk=SARI, kalin=12)
    PL.append(Plan(c[7], c[8], ODA, [(c[7], EX - 60, 1400, 2.0), (c[8], EX - 60, 1390, 2.12)],
        karakterler=[K('emre', 'tek-ayak', EX, FY, EH, hareket='nefes')],
        efektler=[ef7,
                  lambda o, t, cam: ef_etiket(o, t, W('tabanın') - .2, c[8] + .1, (EX - 60, FY - 330), '3  ayak tabanı', cam, TURUNCU, 54),
                  lambda o, t, cam: ef_etiket(o, t, W('eklemlerin') - .2, c[8] + .1, (EX - 60, FY - 250), 've eklemler', cam, KOYU, 44)]))

    # 8) Tek ayakta taban daralır: üstten görünüm, iki ayak izi geniş taban → tek ayak dar taban; ağırlık noktası gezer
    t_da, t_dz = W('daralır') - .3, W('düzeltmek') - .3
    def iz(o, cam, x, y, A, s=1.0):
        _ell(o, cam, (x, y), 70 * s, 150 * s, TEN, A, 6)
        for j, (dx, r) in enumerate([(-36, 20), (-8, 17), (16, 15), (36, 13), (52, 11)]):
            _circ(o, cam, (x + dx * s, y - 175 * s + abs(dx) * .4 * s), r * s, TEN, A, 4)
    def ef8(o, t, cam):
        u = yuk(t, t_da, t_da + .5)
        a2 = int(255 * (1 - u))
        x0, x1 = 420 + 150 * u, 860 - 150 * u
        _poly(o, cam, [(x0, 830), (x1, 830), (x1, 1260), (x0, 1260)], YESIL if u < .5 else (255, 190, 80), 110, 0)
        if a2 > 3: iz(o, cam, 520, 1060, a2)
        iz(o, cam, 760 - 120 * u, 1060, 255)
        # ağırlık noktası (gezinen), dar tabanda sık düzeltme
        ph = t * (2.2 + 3 * yuk(t, t_dz, t_dz + .4))
        gx = 640 + (60 + 30 * (1 - u)) * math.sin(ph) * (1 if u > .5 else 1.6)
        gy = 1040 + 80 * math.sin(ph * 1.3)
        _circ(o, cam, (gx, gy), 30, KIRMIZI, 255, 6)
    PL.append(Plan(c[8], c[9], ZEMIN, [(c[8], 640, 1000, 1.05), (c[9], 640, 1000, 1.12)],
        efektler=[ef8,
                  lambda o, t, cam: ef_etiket(o, t, c[8] + .1, t_da + .1, (640, 650), 'iki ayak: geniş taban', cam, YESIL, 50),
                  lambda o, t, cam: ef_etiket(o, t, t_da + .2, c[9] + .1, (640, 650), 'tek ayak: dar taban', cam, TURUNCU, 50),
                  lambda o, t, cam: ef_etiket(o, t, t_dz, c[9] + .1, (640, 1380), 'sürekli düzeltme', cam, KIRMIZI, 46)]))

    # 9) Gözünü kapatınca habercilerden birini susturuyorsun: beyin + ikonlar; göz kapanır, ok kırmızı çarpıyla kesilir
    t_su = W('susturuyorsun') - .3
    t_zo = W('zorlaşır') - .3
    def ef9(o, t, cam):
        beyin(o, cam, B, 1.0, t=t)
        ikonlar(o, t, cam, c[9] - .6, sus=W('kapatınca', 2) - .1)
        for i, ((x, y), ad) in enumerate(HB):
            p0, p1 = (x + (640 - x) * .18, y - 130), (B[0] + (x - 640) * .35, B[1] + 150)
            if i == 0:
                if t < t_su: ef_ok(o, t, c[9], t_su, p0, p1, cam=cam, renk=SARI, kalin=14)
                else:
                    a = int(255 * _fade(t, t_su, c[10] + .1, .15))
                    m = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
                    _line(o, cam, [(m[0] - 50, m[1] - 50), (m[0] + 50, m[1] + 50)], KIRMIZI, 20, a)
                    _line(o, cam, [(m[0] - 50, m[1] + 50), (m[0] + 50, m[1] - 50)], KIRMIZI, 20, a)
            else:
                ef_ok(o, t, c[9], c[10] + .1, p0, p1, cam=cam, renk=SARI if t < t_zo else TURUNCU, kalin=14 if t < t_zo else 22)
        if t > t_zo:                                   # kalan iki haberci terliyor (zorlanıyor)
            a = int(255 * _fade(t, t_zo, c[10] + .1, .2))
            for (x, y), _ in HB[1:]:
                for j in range(2):
                    _ell(o, cam, (x + 110 + j * 26, y - 120 + 30 * ((t * 2 + j * .5) % 1)), 12, 18, (120, 200, 255), a, 3)
    PL.append(Plan(c[9], c[10], ZEMIN, [(c[9], 640, 990, 1.1), (c[10], 640, 1000, 1.05)],
        efektler=[ef9, lambda o, t, cam: ef_etiket(o, t, t_zo, c[10] + .1, (640, 320), 'kalan ikisi zorlanır', cam, TURUNCU, 54)]))

    # 10) DÖNGÜ: "aç"ta gözler açılır ve sallantı durur, "kapat"ta yeniden başlar; son kadraj kanca kadrajı
    t_ac, t_kp2 = W('aç') - .1, W('kapat', 2) - .1
    PL.append(Plan(c[10], son, ODA, [(c[10], 660, 1200, 1.12), (son, 640, 1150, 1.0)],
        karakterler=[K('emre', [(c[10], 'tek-ayak-kapali'), (t_ac, 'tek-ayak'), (t_kp2, 'tek-ayak-kapali')], EX, EY, EH0,
                       hareket=[(c[10], 'titre'), (t_ac, 'nefes'), (t_kp2, 'titre')],
                       yol=sway(EX, EY, c[10], t_ac, 18, .7) + [(t_ac + .2, EX, EY), (t_kp2, EX, EY)] + sway(EX, EY, t_kp2 + .05, son, 18, .7)[1:])],
        efektler=[lambda o, t, cam: sallanti(o, cam, EX, EY, EH0, t, 1.0 if (t < t_ac or t > t_kp2) else 0.0)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:11]]
    return {
        'planlar': PL,
        'sure': son,
        'kapak': {'ust': 'gözün kapalıyken', 'dev': 'denge', 'alt': 'neden kayboluyor?', 'until': 1.45, 'y': .15},
        'sarsinti': [],
        'kartlar': [(c[6] + .3, c[7] - .1, 'Kaynak: NIH NIDCD', 'Denge: göz, iç kulak, kas ve eklemler', .52)],
        'altyazi_y': .71,
        'cues': cues,
    }
