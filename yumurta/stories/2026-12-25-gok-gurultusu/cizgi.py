# Gök gürültüsü neden şimşekten sonra gelir? (25 Aralık 2026, 19:00) : çizgi stili, kalıp A (izleyici sayar).
# Zeminler kodla (arkaplan_ciz.py: firtina-balkon, gece-ova); kadrodan: emre (dur, irkil, saskin, eller).
# Şimşek, parlama, ses halkaları, termometre, hava molekülleri, uzaklık cetveli ve sayaçlar bu dosyada kodla çizilir.
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_ok, _fade, ease, etiket_img, over_paste
from yardimci import ef_etiket

BALKON, OVA = 'firtina-balkon.png', 'gece-ova.png'
KOYU, KIRMIZI, MAVI, SARI, TURUNCU, YESIL = (30, 22, 44), (226, 62, 52), (40, 120, 220), (255, 214, 64), (255, 140, 50), (60, 170, 90)
BEYAZ, PARLA, HAVA = (250, 250, 252), (200, 226, 255), (214, 236, 255)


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


def zikzak(x0, y0, x1, y1, n, sap, seed):
    rng = np.random.default_rng(seed)
    pts = [(x0, y0)]
    for i in range(1, n):
        u = i / n
        pts.append((x0 + (x1 - x0) * u + rng.uniform(-sap, sap), y0 + (y1 - y0) * u + rng.uniform(-sap * .3, sap * .3)))
    pts.append((x1, y1)); return pts


def simsek(o, cam, x0, y0, x1, y1, A=255, kal=22, seed=1, dal=True):
    """Zikzak şimşek: geniş mavi parıltı, beyaz çekirdek, iki yan dal."""
    ana = zikzak(x0, y0, x1, y1, 9, abs(y1 - y0) * .08 + 20, seed)
    yollar = [(ana, 1.0)]
    if dal:
        for k, j in enumerate((3, 5)):
            px, py = ana[j]; s = 1 if k else -1
            yollar.append((zikzak(px, py, px + s * abs(y1 - y0) * .25, py + abs(y1 - y0) * .22, 4, 25, seed + j), .55))
    for p, w in yollar: _line(o, cam, p, PARLA, kal * 2.6 * w, int(A * .35))
    for p, w in yollar: _line(o, cam, p, (255, 250, 210), kal * w, A)
    for p, w in yollar: _line(o, cam, p, BEYAZ, kal * .45 * w, A)


def parlama(o, a):
    if a <= 0: return
    o[:, :, :3] = np.maximum(o[:, :, :3], 0)
    over = np.zeros_like(o); over[:, :, :3] = 255; over[:, :, 3] = int(150 * a)
    m = over[:, :, 3:4].astype(np.float32) / 255
    o[:, :, :3] = (o[:, :, :3] * (1 - m) + 255 * m).astype(np.uint8)
    o[:, :, 3] = np.maximum(o[:, :, 3], over[:, :, 3])


def halka(o, cam, cx, cy, r, A=255, renk=SARI, kal=12):
    q = cam(np.array([(cx, cy)], np.float32))[0]; k = _sc(cam)
    R = max(2, int(r * k)); c = (int(q[0]), int(q[1]))
    for s, kk in ((-1, 1), ):
        pass
    cv2.circle(o, c, R, KOYU + (A,), max(3, int((kal + 8) * k)), cv2.LINE_AA)
    cv2.circle(o, c, R, renk + (A,), max(2, int(kal * k)), cv2.LINE_AA)


def halkalar(o, cam, cx, cy, t, t0, hiz, rmax, n=3, aralik=.35, kal=12, renk=SARI):
    for i in range(n):
        u = t - t0 - i * aralik
        if u <= 0: continue
        r = 40 + hiz * u
        if r > rmax: continue
        halka(o, cam, cx, cy, r, int(255 * (1 - .6 * r / rmax)), renk, kal)


def termometre(o, cam, x, y, h, dolu, A=255):
    _poly(o, cam, [(x - 34, y - h), (x + 34, y - h), (x + 34, y), (x - 34, y)], BEYAZ, A, 7)
    _circ(o, cam, (x, y + 30), 62, KIRMIZI, A, 7)
    _poly(o, cam, [(x - 18, y - (h - 20) * dolu), (x + 18, y - (h - 20) * dolu), (x + 18, y + 10), (x - 18, y + 10)], KIRMIZI, A, 0)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    PL = []
    yuk = lambda t, t0, t1: ease(min(1, max(0, (t - t0) / max(t1 - t0, .1))))

    # kanca ve döngü: dev şimşek yakın planı, ses halkaları aynı anda doğuyor (tek büyük nesne)
    def kanca_ef(o, t, cam, t0=0.0, flash=True):
        titr = 1 if (t * 12) % 1 < .8 else .6
        simsek(o, cam, 560, 300, 700, 1600, int(255 * titr), 30, seed=4)
        halkalar(o, cam, 640, 980, t, t0 - .5, 520, 900, n=4, aralik=.45, kal=14)
        tf = t0 + .15
        if flash: parlama(o, max(0, 1 - (t - tf) / .35) if t >= tf else 0)
    CAMK = [(0, 640, 960, 1.18), (c[1], 640, 960, 1.05)]
    PL.append(Plan(c[0], c[1], BALKON, CAMK, efektler=[lambda o, t, cam: kanca_ef(o, t, cam)]))

    # 1) Bir dahaki şimşekte ışığı görünce saymaya başla: balkonda Emre, uzakta şimşek çakıyor.
    t_is, t_say = W('ışığı') - .1, W('saymaya') - .1
    def ef1(o, t, cam):
        if t > t_is:
            a = 1 if t - t_is < .45 else max(0, 1 - (t - t_is - .45) / .3)
            simsek(o, cam, 1000, 380, 920, 1250, int(255 * a), 14, seed=9)
            parlama(o, max(0, 1 - (t - t_is) / .3) * .8)
    PL.append(Plan(c[1], c[2], BALKON, [(c[1], 640, 1150, 1.25), (c[2], 660, 1160, 1.32)],
        karakterler=[K('emre', 'dur', 400, 1900, 900, hareket='nefes')],
        efektler=[ef1, lambda o, t, cam: ef_etiket(o, t, t_say, c[2] + .1, (400, 880), 'say!', cam, SARI, 66)]))

    # 2) Bir, iki, üç... ve gürültü geliyor: sayaç, sonra gürültü; Emre irkilir.
    t1, t2, t3, t_gu = W('bir', 2) - .05, W('iki') - .05, W('üç') - .05, W('gürültü') - .1
    def ef2(o, t, cam):
        for k, (tt, yazi) in enumerate(((t1, '1'), (t2, '2'), (t3, '3'))):
            ef_etiket(o, t, tt, c[3] + .1, (620 + k * 150, 900), yazi, cam, KOYU, 110)
        halkalar(o, cam, 1000, 700, t, t_gu - .4, 900, 1400, n=3, aralik=.25, kal=14)
    PL.append(Plan(c[2], c[3], BALKON, [(c[2], 700, 1160, 1.32), (c[3], 700, 1160, 1.4)],
        karakterler=[K('emre', [(c[2], 'dur'), (t_gu, 'irkil')], 400, 1900, 900, hareket=[(c[2], 'nefes'), (t_gu, 'titre')])],
        efektler=[ef2, lambda o, t, cam: ef_etiket(o, t, t_gu, c[3] + .1, (840, 1130), 'GÜM!', cam, KIRMIZI, 80)]))

    # 3) Şimşek havayı güneşin yüzeyinden beş kat sıcak yapar: kanal yakın planı ve termometre.
    t_gn = W('güneşin') - .2
    def ef3(o, t, cam):
        simsek(o, cam, 470, 200, 520, 1700, 255, 34, seed=12, dal=False)
        termometre(o, cam, 960, 820, 600, yuk(t, c[3] + .2, t_gn + .8))
    PL.append(Plan(c[3], c[4], OVA, [(c[3], 640, 960, 1.0), (c[4], 640, 960, 1.05)],
        efektler=[ef3, lambda o, t, cam: ef_etiket(o, t, t_gn, c[4] + .1, (900, 140), 'güneşin 5 katı', cam, KIRMIZI, 54)]))

    # 4) Isınan hava patlar gibi genişler; o patlamanın sesi gök gürültüsüdür: moleküller dışa fırlar, şok halkaları.
    t_ge, t_pa = W('genişler') - .3, W('patlamanın') - .1
    def ef4(o, t, cam):
        simsek(o, cam, 620, 200, 660, 1700, 255, 30, seed=14, dal=False)
        p = yuk(t, t_ge, t_ge + .6)
        rng = np.random.default_rng(5)
        for i in range(30):
            y = rng.uniform(300, 1600); s = 1 if i % 2 else -1
            d = rng.uniform(60, 160) + p * rng.uniform(200, 420)
            _circ(o, cam, (640 + s * d, y), 18, HAVA, 255, 4)
            if p > .05: _line(o, cam, [(640 + s * (d - 50 * p), y), (640 + s * (d - 110 * p), y)], BEYAZ, 5, int(200 * p))
        halkalar(o, cam, 640, 950, t, t_pa, 900, 1300, n=3, aralik=.22, kal=16)
    PL.append(Plan(c[4], c[5], OVA, [(c[4], 640, 960, 1.0), (c[5], 640, 960, 1.06)],
        efektler=[ef4, lambda o, t, cam: ef_etiket(o, t, t_pa, c[5] + .1, (640, 330), 'gök gürültüsü', cam, KIRMIZI, 56)]))

    # 5-8) uzaklık şeması: solda şimşek, sağda Emre; ışık anında, ses yavaş; cetvel 0-3 km
    BX, EX, ZY = 210, 1060, 1380
    km = lambda k: BX + (EX - BX) * k / 3
    def sema(o, t, cam, ses_t0=None, ses_sure=9.0, cetvel=True, sn=None):
        simsek(o, cam, BX + 30, 200, BX, ZY, 255, 16, seed=21)
        if cetvel:
            _line(o, cam, [(BX, ZY + 120), (EX, ZY + 120)], BEYAZ, 8)
            for k in range(4):
                _line(o, cam, [(km(k), ZY + 95), (km(k), ZY + 145)], BEYAZ, 8)
                lbl(o, cam, (km(k), ZY + 200), f'{k} km', 40, KOYU)
        if ses_t0 is not None and t > ses_t0:
            u = min(1, (t - ses_t0) / ses_sure)
            for i in range(3):
                r = (EX - BX) * max(0, u - i * .05)
                if r > 10: halka(o, cam, BX, ZY - 200, r, int(220 * (1 - .4 * i)), SARI, 10)
            if sn: lbl(o, cam, (km(3 * u), ZY + 290), f'{3 * u * 3:.0f} sn', 48, TURUNCU)
    EMRE_K = lambda poz='dur': K('emre', poz, EX, ZY + 20, 380, hareket='nefes', flip=True)

    t_ul = W('ulaşır') - .3
    def ef5(o, t, cam):
        sema(o, t, cam, cetvel=False)
        a = _fade(t, t_ul - .1, c[6] + .1, .05)
        if a > 0:
            _line(o, cam, [(BX + 20, ZY - 260), (EX - 60, ZY - 260)], (255, 250, 200), 14, int(255 * a))
    PL.append(Plan(c[5], c[6], OVA, [(c[5], 640, 1100, 1.0), (c[6], 640, 1100, 1.03)],
        karakterler=[EMRE_K()],
        efektler=[ef5, lambda o, t, cam: ef_etiket(o, t, t_ul, c[6] + .1, (640, 1000), 'ışık: anında', cam, SARI, 56)]))

    t_ya = W('yavaştır') - .2
    PL.append(Plan(c[6], c[7], OVA, [(c[6], 640, 1100, 1.0), (c[7], 640, 1100, 1.03)],
        karakterler=[EMRE_K()],
        efektler=[lambda o, t, cam: sema(o, t, cam, ses_t0=t_ya, ses_sure=9.0),
                  lambda o, t, cam: ef_etiket(o, t, W('kilometreyi') - .1, c[7] + .1, (640, 800), '1 km ≈ 3 saniye', cam, TURUNCU, 56)]))

    t_bo = W('böl') - .2
    PL.append(Plan(c[7], c[8], OVA, [(c[7], 640, 1100, 1.0), (c[8], 640, 1090, 1.08)],
        karakterler=[EMRE_K()],
        efektler=[lambda o, t, cam: sema(o, t, cam),
                  lambda o, t, cam: ef_etiket(o, t, t_bo, c[8] + .1, (640, 760), 'saniye ÷ 3 = km', cam, KOYU, 74)]))

    t_do = W('dokuz') - .1
    PL.append(Plan(c[8], c[9], OVA, [(c[8], 640, 1090, 1.08), (c[9], 640, 1100, 1.0)],
        karakterler=[K('emre', [(c[8], 'dur'), (W('kilometre', 2) - .1, 'saskin')], EX, ZY + 20, 380, hareket='nefes', flip=True)],
        efektler=[lambda o, t, cam: sema(o, t, cam, ses_t0=t_do, ses_sure=max(1.0, W('kilometre', 2) - t_do), sn=True),
                  lambda o, t, cam: ef_etiket(o, t, W('kilometre', 2) - .1, c[9] + .1, (640, 760), '9 sn → 3 km', cam, YESIL, 74)]))

    # 9) Tıpkı uzaktaki birinin el çırptığını sesini duymadan önce görmen gibi: uzakta Emre el çırpar, ışık patlar, ses sonra gelir.
    t_ci, t_du = W('çırptığını') - .1, W('duymadan') - .1
    def ef9(o, t, cam):
        hx, hy = 850, 1180
        if t > t_ci:
            a = max(0, 1 - (t - t_ci) / .5)
            for k in range(8):
                ang = k * math.pi / 4
                _line(o, cam, [(hx + 30 * math.cos(ang), hy + 30 * math.sin(ang)), (hx + 90 * math.cos(ang), hy + 90 * math.sin(ang))], SARI, 10, int(255 * a))
        halkalar(o, cam, hx, hy, t, t_ci, 260, 900, n=3, aralik=.3, kal=10)
    PL.append(Plan(c[9], c[10], OVA, [(c[9], 640, 1200, 1.15), (c[10], 640, 1200, 1.22)],
        karakterler=[K('emre', 'eller', 850, ZY + 40, 380, hareket='nefes')],
        efektler=[ef9,
                  lambda o, t, cam: ef_etiket(o, t, t_ci, c[10] + .1, (850, 900), 'gördün', cam, SARI, 54),
                  lambda o, t, cam: ef_etiket(o, t, t_du + .3, c[10] + .1, (400, 1500), 'şak! (sonra)', cam, TURUNCU, 54)]))

    # 10) DÖNGÜ: kanca kadrajı; şimşek ve halkalar aynı anda doğar, son kare ilk kareye döner.
    t_dg = W('doğdu') - .2
    PL.append(Plan(c[10], son, BALKON, [(c[10], 640, 960, 1.05), (son - .5, 640, 960, 1.14), (son, 640, 960, 1.18)],
        efektler=[lambda o, t, cam: kanca_ef(o, t, cam, t0=t_dg)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:11] if abs(t - t_gu) > .3]
    cues += [{'t': round(t_gu + .1, 3), 'type': 'boom'}, {'t': round(t_pa + .1, 3), 'type': 'boom'}]
    cues.sort(key=lambda x: x['t'])
    return {
        'planlar': PL,
        'sure': son,
        'kapak': {'dev': 'gürültü', 'alt': 'neden geç gelir?', 'until': 1.45, 'y': .15},
        'sarsinti': [(t_gu + .1, 10), (t_pa + .1, 7)],
        'kartlar': [(c[3] + .4, c[4] - .1, 'Kaynak: NOAA, NWS', 'Şimşek kanalı yaklaşık 30.000 °C', .56),
                    (c[6] + .4, c[7] - .1, 'Sesin hızı: saniyede ~343 m', "1 km'yi yaklaşık 3 saniyede gider", .56)],
        'altyazi_y': .71,
        'cues': cues,
    }
