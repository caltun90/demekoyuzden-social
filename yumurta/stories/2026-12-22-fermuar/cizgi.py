# Fermuar dişleri nasıl kilitleniyor? (22 Aralık 2026, 12:00) : çizgi stili, kalıp B (gündelik mühendislik).
# Mont kumaşı zemini kodla (arkaplan_ciz.py); kadrodan: durak-kis, asfalt-ust, emre.
# Fermuar dişleri, sürgü (kesit: Y kanal ve kama), dişlerin yandan görünüşü ve şerit birleşen yol bu dosyada kodla çizilir.
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, ef_patlama, _fade, ease
from yardimci import ef_etiket

MONT, DURAK, YOL = 'mont-kumas.png', 'durak-kis.png', 'asfalt-ust.png'
KOYU, KIRMIZI, MAVI, SARI, TURUNCU, YESIL = (30, 22, 44), (226, 62, 52), (40, 120, 220), (255, 214, 64), (255, 140, 50), (60, 160, 90)
ALTIN, ALTIN2, BANT = (236, 186, 70), (250, 150, 60), (34, 42, 70)
CX, P = 640, 64            # fermuar ekseni ve diş aralığı (dünya)
Y0, Y1 = -200, 2200        # diş sırasının boyu


def _sc(cam):
    q = cam(np.array([[0, 0], [100, 0]], np.float32)); return (q[1, 0] - q[0, 0]) / 100


def _poly(o, cam, pts, renk, A=255, kont=6):
    q = cam(np.array(pts, np.float32)).astype(np.int32)
    cv2.fillPoly(o, [q], renk + (A,), cv2.LINE_AA)
    if kont: cv2.polylines(o, [q], True, KOYU + (A,), max(2, int(kont * _sc(cam))), cv2.LINE_AA)


def _rr(x0, y0, x1, y1, r, n=6):
    pts = []
    for (cx, cy, a0) in [(x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)]:
        for a in np.linspace(a0, a0 + 90, n): pts.append((cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))))
    return pts


def dis(o, cam, x, y, yon, renk=ALTIN, A=255):
    """Üstten diş: (x, y) bant kenarı, yon +1 sağa (soldaki sıra), -1 sola. Başında tümsek (açık daire)."""
    k = _sc(cam)
    x0, x1 = (x - 10, x + 92) if yon > 0 else (x - 92, x + 10)
    _poly(o, cam, _rr(x0, y - 15, x1, y + 15, 12), renk, A, 5)
    hx = x + yon * 66
    q = cam(np.array([(hx, y)], np.float32))[0]
    cv2.circle(o, (int(q[0]), int(q[1])), max(2, int(9 * k)), (255, 240, 190, A), -1, cv2.LINE_AA)
    cv2.circle(o, (int(q[0]), int(q[1])), max(2, int(9 * k)), KOYU + (A,), max(1, int(3 * k)), cv2.LINE_AA)


def fermuar(o, cam, ayrik, eksik=(), A=255):
    """ayrik(y) -> iki sıranın merkezden uzaklığı (0 = kilitli). Soldaki dişler y = Y0 + iP, sağdakiler yarım diş kaymış."""
    for side in (-1, 1):
        ys = np.arange(Y0, Y1, 16, dtype=np.float32)
        xs = np.array([CX + side * (40 + ayrik(y)) for y in ys])
        bant = [(x + side * 70, y) for x, y in zip(xs, ys)]
        q = cam(np.array(bant, np.float32)).astype(np.int32)
        k = _sc(cam)
        cv2.polylines(o, [q], False, KOYU + (A,), max(4, int(152 * k)), cv2.LINE_AA)
        cv2.polylines(o, [q], False, BANT + (A,), max(3, int(140 * k)), cv2.LINE_AA)
        # bant dikişi
        q2 = cam(np.array([(x + side * 95, y) for x, y in zip(xs, ys)], np.float32)).astype(np.int32)
        for j in range(0, len(q2) - 1, 2):
            cv2.line(o, tuple(q2[j]), tuple(q2[j + 1]), (120, 140, 190, A), max(1, int(4 * k)), cv2.LINE_AA)
    for i in range(int((Y1 - Y0) / P)):
        for side, off, renk in ((-1, 0, ALTIN), (1, P / 2, ALTIN)):
            if (side, i) in eksik: continue
            y = Y0 + i * P + off
            dis(o, cam, CX + side * (40 + ayrik(y)), y, -side, renk, A)


def surgu_ayrik(sy, aci=.42, bas=0):
    """Sürgü boğazı sy'de: altı kilitli, üstü V gibi açık."""
    def f(y):
        d = sy - 40 - y
        return bas + (max(0.0, d) * aci if d > 0 else 0.0)
    return f


def surgu(o, cam, sy, aci=.42, kesit=0.0, kama=0.0, A=255):
    """Sürgü gövdesi: boğaz sy, ağız sy-260. kesit>0 ise gövde yarı saydam ve Y kanal çizgisi görünür."""
    k = _sc(cam)
    top = sy - 260
    wt = 40 + (sy - 40 - top) * aci + 150
    govde = [(CX - wt, top), (CX + wt, top), (CX + 170, sy + 10), (CX + 150, sy + 60), (CX - 150, sy + 60), (CX - 170, sy + 10)]
    a_g = int(A * (1 - .62 * kesit))
    _poly(o, cam, govde, (170, 178, 196), a_g, 8)
    _poly(o, cam, [(CX - wt + 40, top + 10), (CX - wt + 90, top + 10), (CX - 120, sy + 20), (CX - 150, sy + 20)], (214, 220, 232), a_g, 0)
    # çekme kulpu
    _poly(o, cam, _rr(CX - 50, sy + 40, CX + 50, sy + 290, 40), (150, 158, 176), A, 7)
    _poly(o, cam, _rr(CX - 22, sy + 170, CX + 22, sy + 260, 18), (60, 66, 84), A, 0)
    if kesit > 0:
        AA = int(A * kesit)
        for side in (-1, 1):   # Y kanalın kolları ve sapı
            pts = [(CX + side * (40 + (sy - 40 - top) * aci), top), (CX + side * 40, sy - 40), (CX + side * 40, sy + 60)]
            q = cam(np.array(pts, np.float32)).astype(np.int32)
            cv2.polylines(o, [q], False, (255, 255, 255, AA), max(3, int(14 * k)), cv2.LINE_AA)
            cv2.polylines(o, [q], False, (255, 120, 80, AA), max(2, int(7 * k)), cv2.LINE_AA)
    if kama > 0:   # ortadaki kama (ayırıcı)
        kh = 150
        _poly(o, cam, [(CX, sy - 60), (CX + 34, sy - 60 - kh * .55), (CX, top - 10), (CX - 34, sy - 60 - kh * .55)], (255, 90, 70), int(A * kama), 6)


def yan_dis(o, cam, x, y, renk=ALTIN, s=1.0, A=255):
    """Dişin yandan görünüşü: üstte tümsek, altta çukur (merkez x, y; genişlik 180s, yükseklik 64s)."""
    w, h, r = 90 * s, 32 * s, 24 * s
    pts = [(x - w, y + h)]
    pts += [(x - r * math.cos(a), y + h - r * math.sin(a)) for a in np.linspace(0, math.pi, 12)]   # alttaki çukur
    pts += [(x + w, y + h), (x + w, y - h)]
    pts += [(x + r * math.cos(a), y - h - r * math.sin(a)) for a in np.linspace(0, math.pi, 12)]   # üstteki tümsek
    pts += [(x - w, y - h)]
    _poly(o, cam, pts, renk, A, 6)
    q = cam(np.array([(x - w * .6, y - h * .4)], np.float32))[0]; k = _sc(cam)
    cv2.ellipse(o, (int(q[0]), int(q[1])), (int(w * .25 * k), int(h * .22 * k)), 0, 0, 360, (255, 244, 210, int(A * .8)), -1, cv2.LINE_AA)


def mercek(o, t, t0, t1, cam_ekran, ciz, mer=(.5, .36), r=.3, ic=(640, 1100, 1.0)):
    """Ekranda yuvarlak büyüteç; içine fermuar dünyası (ic: dünya merkezi x, y ve ölçek) çizilir."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    H, W = o.shape[:2]
    mx, my, R = W * mer[0], H * mer[1], W * r * (.85 + .15 * ease(min(1, (t - t0) / .25)))
    kk = R / 420 * ic[2]
    cam2 = lambda Pp: (np.asarray(Pp, np.float32) - np.array(ic[:2], np.float32)) * kk + np.array([mx, my], np.float32)
    tmp = np.zeros_like(o)
    cv2.circle(tmp, (int(mx), int(my)), int(R), (70, 104, 160, 255), -1, cv2.LINE_AA)
    ciz(tmp, cam2)
    m = np.zeros(o.shape[:2], np.uint8); cv2.circle(m, (int(mx), int(my)), int(R), 255, -1, cv2.LINE_AA)
    al = (tmp[:, :, 3].astype(np.float32) * m / 255 * a).astype(np.uint8)
    sel = al > 0
    o[sel, :3] = tmp[sel, :3]; o[sel, 3] = np.maximum(o[sel, 3], al[sel])
    cv2.circle(o, (int(mx), int(my)), int(R), (120, 96, 70, int(255 * a)), max(6, int(R * .07)), cv2.LINE_AA)
    cv2.circle(o, (int(mx), int(my)), int(R * 1.035), KOYU + (int(255 * a),), max(3, int(R * .02)), cv2.LINE_AA)


def araba(o, cam, x, y, renk, A=255):
    _poly(o, cam, _rr(x - 62, y - 105, x + 62, y + 105, 30), renk, A, 6)
    _poly(o, cam, _rr(x - 46, y - 60, x + 46, y - 8, 14), (190, 220, 240), A, 4)
    _poly(o, cam, _rr(x - 46, y + 40, x + 46, y + 78, 12), (170, 200, 222), A, 4)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    PL = []
    yuk = lambda t, t0, t1: ease(min(1, max(0, (t - t0) / max(t1 - t0, .1))))

    # 0) KANCA: sürgü kesiti yukarı kayarken iki sıra dişi kilitliyor (gösteren kanca, tek büyük nesne).
    sy0 = lambda t: 1500 - 260 * yuk(t, 0, c[1] + .4)
    def kanca(o, t, cam):
        sy = sy0(t)
        fermuar(o, cam, surgu_ayrik(sy)); surgu(o, cam, sy, kesit=.85)
    PL.append(Plan(c[0], c[1], MONT, [(0, 640, 1180, 1.25), (1.0, 640, 1160, 1.38), (c[1], 640, 1150, 1.42)], efektler=[kanca]))

    # 1) Montunun fermuarını çekiyorsun: durakta üşüyen Emre, büyüteçte fermuar kapanıyor.
    sy1 = lambda t: 1500 - 500 * yuk(t, c[1] + .3, c[2])
    def ciz1(tmp, cam2):
        t = ciz1.t; sy = sy1(t)
        fermuar(tmp, cam2, surgu_ayrik(sy)); surgu(tmp, cam2, sy)
    def ef1(o, t, cam):
        ciz1.t = t
        mercek(o, t, W('fermuarını') - .2, c[2] + .1, cam, ciz1, mer=(.5, .22), r=.22, ic=(640, 1150, .9))
    PL.append(Plan(c[1], c[2], DURAK, [(c[1], 1440, 1180, 1.25), (c[2], 1460, 1190, 1.32)],
        karakterler=[K('emre', 'titre', 1440, 1840, 760, hareket='titre')],
        efektler=[ef1, lambda o, t, cam: ef_etiket(o, t, W('tık') - .05, c[2] + .1, (1700, 1250), 'tık tık tık', cam, KOYU, 60)]))

    # 2) Her dişin üstünde tümsek, altında çukur: tek dişin yandan görünüşü.
    def ef2(o, t, cam):
        g = ease(min(1, (t - c[2]) / .4))
        yan_dis(o, cam, 640, 900, ALTIN, 3.6 * (.7 + .3 * g))
    PL.append(Plan(c[2], c[3], MONT, [(c[2], 640, 980, 1.05), (c[3], 640, 980, 1.12)],
        efektler=[ef2,
                  lambda o, t, cam: ef_ok(o, t, W('tümsek') - .15, c[3] + .1, (930, 560), (720, 690), cam=cam, renk=SARI),
                  lambda o, t, cam: ef_etiket(o, t, W('tümsek') - .1, c[3] + .1, (940, 520), 'tümsek', cam, TURUNCU, 64),
                  lambda o, t, cam: ef_ok(o, t, W('çukur') - .15, c[3] + .1, (330, 1180), (560, 1020), cam=cam, renk=MAVI),
                  lambda o, t, cam: ef_etiket(o, t, W('çukur') - .1, c[3] + .1, (300, 1220), 'çukur', cam, MAVI, 64)]))

    # 3) Sağdaki dişler soldakilerin tam arasına denk geliyor: açık iki sıra, kaymayı gösteren oklar.
    acik3 = lambda t: 150 - 40 * yuk(t, c[3], c[4])
    def ef3(o, t, cam):
        a = acik3(t); fermuar(o, cam, lambda y: a)
    PL.append(Plan(c[3], c[4], MONT, [(c[3], 640, 960, 1.3), (c[4], 640, 960, 1.4)],
        efektler=[ef3,
                  lambda o, t, cam: ef_vurgu(o, t, W('arasına') - .2, c[4] + .1, (CX + 120, 920 - 20, CX + 330, 920 + 50), cam),
                  lambda o, t, cam: ef_ok(o, t, W('arasına') - .1, c[4] + .1, (CX + 430, 952), (CX + 170, 952), cam=cam, renk=SARI),
                  lambda o, t, cam: ef_etiket(o, t, W('sağdaki') - .1, c[4] + .1, (CX + 220, 700), 'sağ sıra', cam, KOYU, 54),
                  lambda o, t, cam: ef_etiket(o, t, W('soldakilerin') - .1, c[4] + .1, (CX - 220, 700), 'sol sıra', cam, KOYU, 54),
                  lambda o, t, cam: ef_etiket(o, t, W('arasına') - .05, c[4] + .1, (640, 1160), 'yarım diş kaymış', cam, TURUNCU, 56)]))

    # 4) Kapanınca tümsek çukura oturuyor: yandan görünüşte dişler sırayla üst üste oturur.
    def ef4(o, t, cam):
        for j in range(5):
            t0 = c[4] + .25 + j * .32
            u = ease(min(1, max(0, (t - t0) / .35)))
            side = -1 if j % 2 == 0 else 1
            y = 1360 - j * 112
            x = 640 + side * (260 * (1 - u)) + side * 30
            yan_dis(o, cam, x, y - 90 * (1 - u), ALTIN if side < 0 else ALTIN2, 1.75, int(255 * min(1, (t - t0 + .2) / .2)) if t > t0 - .2 else 0)
    PL.append(Plan(c[4], c[5], MONT, [(c[4], 640, 1120, 1.05), (c[5], 640, 1100, 1.1)],
        efektler=[ef4,
                  lambda o, t, cam: ef_etiket(o, t, W('oturuyor') - .2, c[5] + .1, (640, 560), 'tümsek çukura oturur', cam, YESIL, 56)]))

    # 5) Kendi hâline bırakırsan oturmaz: iki sıra itilir, çarpışır, geri seker (komik an).
    t_it = W('bırakırsan') - .2
    def acik5(t):
        if t < t_it: return 150
        u = t - t_it
        return 6 + 144 * abs(math.cos(u * 4.2)) * math.exp(-u * .9) if u > .37 else 150 - 144 * ease(u / .37)
    def ef5(o, t, cam):
        a = acik5(t)
        sh = 18 * math.sin(t * 40) if a < 30 else 0
        fermuar(o, lambda Pp: cam(np.asarray(Pp, np.float32) + np.array([0, sh], np.float32)), lambda y, a=a: a + 0 * y)
    PL.append(Plan(c[5], c[6], MONT, [(c[5], 640, 980, 1.3), (c[6], 640, 990, 1.4)],
        efektler=[ef5,
                  lambda o, t, cam: ef_patlama(o, t, t_it + .37, (640, 900), 110, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('oturmaz') - .3, c[6] + .1, (640, 620), 'oturmuyor!', cam, KIRMIZI, 64)]))

    # 6) İşi yapan sürgü: kesitte Y kanal.
    SY6 = 1240
    PL.append(Plan(c[6], c[7], MONT, [(c[6], 640, 1080, 1.45), (c[7], 640, 1090, 1.6)],
        efektler=[lambda o, t, cam: (fermuar(o, cam, surgu_ayrik(SY6)), surgu(o, cam, SY6, kesit=ease(min(1, max(0, (t - W('kanal') + .5) / .4))))),
                  lambda o, t, cam: ef_etiket(o, t, W('sürgü') - .1, c[7] + .1, (640, 1430), 'sürgü', cam, KOYU, 60),
                  lambda o, t, cam: ef_etiket(o, t, W('Y') - .1, c[7] + .1, (640, 800), 'Y kanal', cam, (220, 90, 60), 64)]))

    # 7) Yukarı çekince kanal iki sırayı eğik açıyla sıkıştırıyor.
    sy7 = lambda t: 1300 - 300 * yuk(t, c[7] + .2, c[8])
    PL.append(Plan(c[7], c[8], MONT, [(c[7], 640, 1120, 1.3), (c[8], 640, 900, 1.3)],
        efektler=[lambda o, t, cam: (fermuar(o, cam, surgu_ayrik(sy7(t))), surgu(o, cam, sy7(t), kesit=.85)),
                  lambda o, t, cam: ef_ok(o, t, W('eğik') - .2, c[8] + .1, (CX - 330, sy7(t) - 330), (CX - 120, sy7(t) - 90), cam=cam, renk=SARI),
                  lambda o, t, cam: ef_ok(o, t, W('eğik') - .2, c[8] + .1, (CX + 330, sy7(t) - 330), (CX + 120, sy7(t) - 90), cam=cam, renk=SARI),
                  lambda o, t, cam: ef_etiket(o, t, W('yukarı') - .1, c[8] + .1, (640, sy7(t) - 560), 'yukarı = kapat', cam, YESIL, 56)]))

    # 8) Tıpkı trafikte iki şeridin sırayla tek şeride girmesi: Y biçimli yol, arabalar fermuar gibi sıralanır.
    YOLL = [(250, -200), (250, 700), (540, 1150), (540, 2200)]
    YOLR = [(830, -200), (830, 700), (540, 1150), (540, 2200)]
    def yol_nokta(Pp, d):
        Pp = np.array(Pp, np.float32); seg = np.linalg.norm(Pp[1:] - Pp[:-1], axis=1); cum = np.concatenate([[0], np.cumsum(seg)])
        j = int(np.clip(np.searchsorted(cum, d) - 1, 0, len(seg) - 1))
        return Pp[j] + (Pp[j + 1] - Pp[j]) * ((d - cum[j]) / max(seg[j], 1e-6))
    def ef8(o, t, cam):
        k = _sc(cam)
        for Pp in (YOLL, YOLR):
            q = cam(np.array(Pp, np.float32)).astype(np.int32)
            cv2.polylines(o, [q], False, (210, 210, 200, 255), max(4, int(300 * k)), cv2.LINE_AA)
            cv2.polylines(o, [q], False, (70, 72, 80, 255), max(3, int(270 * k)), cv2.LINE_AA)
        for Pp in (YOLL, YOLR):
            q = cam(np.array(Pp[:2], np.float32)).astype(np.int32)
            for j in range(0, 18):
                a = q[0] + (q[1] - q[0]) * (j / 18); b = q[0] + (q[1] - q[0]) * ((j + .5) / 18)
        v = (t - c[8]) * 420
        for i in range(10):
            side = i % 2
            d = v + 2000 - 1200 - i * 260 + (130 if side else 0)
            d = d - 0
            if d < 0: continue
            x, y = yol_nokta(YOLR if side else YOLL, d)
            araba(o, cam, x, y, ALTIN if side == 0 else ALTIN2)
    PL.append(Plan(c[8], c[9], YOL, [(c[8], 540, 980, 1.0), (c[9], 540, 1000, 1.05)],
        efektler=[ef8,
                  lambda o, t, cam: ef_etiket(o, t, W('sırayla') - .1, c[9] + .1, (540, 1500), 'biri sağdan, biri soldan', cam, KOYU, 52)]))

    # 9) Aşağı çekince kama dişleri tek tek ayırıyor.
    sy9 = lambda t: 1000 + 320 * yuk(t, c[9] + .2, c[10])
    PL.append(Plan(c[9], c[10], MONT, [(c[9], 640, 960, 1.35), (c[10], 640, 1180, 1.35)],
        efektler=[lambda o, t, cam: (fermuar(o, cam, surgu_ayrik(sy9(t))), surgu(o, cam, sy9(t), kesit=.85, kama=ease(min(1, max(0, (t - W('kama') + .3) / .3))))),
                  lambda o, t, cam: ef_etiket(o, t, W('kama') - .1, c[10] + .1, (CX + 200, sy9(t) - 360), 'kama', cam, (220, 70, 50), 64),
                  lambda o, t, cam: ef_etiket(o, t, W('aşağı') - .1, c[10] + .1, (640, sy9(t) - 560), 'aşağı = aç', cam, KOYU, 56)]))

    # 10) Tek bir diş kırılırsa mont oradan açılıveriyor: kilitli fermuarda eksik diş, sıralar oradan ayrılır.
    YK = 1000
    t_ac = W('açılıveriyor') - .25
    def ayrik10(t):
        u = ease(min(1, max(0, (t - t_ac) / .35)))
        return lambda y: 120 * u * math.exp(-((y - YK) / 260) ** 2)
    def ef10(o, t, cam):
        fermuar(o, cam, ayrik10(t), eksik={(1, 15)})
        if W('kırılırsa') - .15 < t < t_ac + .2:
            q = cam(np.array([(CX - 40, YK - 25)], np.float32))[0]; k = _sc(cam)
            cv2.circle(o, (int(q[0]), int(q[1])), int(60 * k), (226, 62, 52, 255), max(3, int(10 * k)), cv2.LINE_AA)
    PL.append(Plan(c[10], c[11], MONT, [(c[10], 640, 1000, 1.3), (c[11], 640, 1000, 1.38)],
        efektler=[ef10,
                  lambda o, t, cam: ef_etiket(o, t, W('kırılırsa') - .1, t_ac, (640, 660), 'kırık diş', cam, KIRMIZI, 58),
                  lambda o, t, cam: ef_etiket(o, t, t_ac + .1, c[11] + .1, (640, 660), 'açıldı!', cam, KIRMIZI, 66)]))

    # 11) Döngü: kanca kadrajına dön, sürgü yine yukarı kayıyor.
    sy11 = lambda t: 1500 - 260 * yuk(t, c[11], son - .2)
    PL.append(Plan(c[11], son, MONT, [(c[11], 640, 1150, 1.42), (son - .6, 640, 1180, 1.25), (son, 640, 1180, 1.25)],
        efektler=[lambda o, t, cam: (fermuar(o, cam, surgu_ayrik(sy11(t))), surgu(o, cam, sy11(t), kesit=.85))]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:12]]
    cues.append({'t': round(t_it + .37, 3), 'type': 'boom'})
    cues.append({'t': round(t_ac, 3), 'type': 'boom'})
    return {
        'planlar': PL,
        'sure': son,
        'kapak': {'ust': 'bu minicik parça', 'dev': 'fermuar', 'alt': 'dişleri nasıl kilitliyor?', 'until': 1.45, 'y': .15},
        'sarsinti': [(t_it + .37, 10), (t_ac + .05, 12)],
        'kartlar': [(c[3] + .2, W('arasına') - .35, 'Kaynak: Indiana Public Media', 'Her diş bir tümsek ve bir çukur', .5)],
        'altyazi_y': .71,
        'cues': cues,
    }
