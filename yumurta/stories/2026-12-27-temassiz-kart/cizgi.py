# Temassız kart pili olmadan nasıl ödeme yapıyor? (27 Aralık 2026, 12:00) : çizgi stili, kalıp B (gündelik mühendislik).
# Zeminler: kilit-zemin (kodla, 23 Aralık), firin-sokak (kadrodan); karakter: emre (uzanir, saskin).
# Kart kesiti (tel halka, çip), okuyucu, mıknatıs alanı halkaları, akım noktaları ve dinamo bu dosyada kodla çizilir.
# Marka, logo ve kart numarası yok; güvenlik açığı anlatılmaz.
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_ok, _fade, ease, etiket_img, over_paste
from yardimci import ef_etiket, yol_nokta

ZEMIN, FIRIN = 'kilit-zemin.png', 'firin-sokak.png'
KOYU, KIRMIZI, MAVI, SARI, TURUNCU, YESIL = (30, 22, 44), (226, 62, 52), (40, 120, 220), (255, 214, 64), (255, 140, 50), (60, 170, 90)
BEYAZ, KART, KART2, BAKIR, ALTIN, GRI, GRI2, EKRAN, ALAN = (250, 250, 252), (52, 148, 168), (34, 112, 132), (214, 120, 60), (236, 186, 72), (88, 92, 108), (60, 62, 76), (24, 40, 52), (120, 200, 255)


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


def _rrect(cx, cy, w, h, r, n=6):
    """Yuvarlak köşeli dikdörtgen noktaları."""
    pts = []
    for (qx, qy, a0) in [(cx + w / 2 - r, cy - h / 2 + r, -90), (cx + w / 2 - r, cy + h / 2 - r, 0), (cx - w / 2 + r, cy + h / 2 - r, 90), (cx - w / 2 + r, cy - h / 2 + r, 180)]:
        for a in np.linspace(a0, a0 + 90, n):
            pts.append((qx + r * math.cos(math.radians(a)), qy + r * math.sin(math.radians(a))))
    return pts


def halka_yolu(cx, cy, s, i):
    """Kartın kenarını dolaşan i. tel sarımı (dıştan içe), kapalı yol."""
    d = 46 + i * 26
    return _rrect(cx, cy, (860 - 2 * d) * s, (540 - 2 * d) * s, max(8, (40 - i * 6)) * s, 4) + [None]


def kart(o, cam, cx, cy, s=1.0, A=255, kesit=0.0, t=0.0, akim=0.0, cip_isik=0.0):
    """Kart (860x540 * s). kesit 0-1: plastik saydamlaşır, tel halka ve çip görünür. akim 0-1: halkada akan sarı noktalar."""
    k = 7 * s
    _poly(o, cam, _rrect(cx, cy, 860 * s, 540 * s, 44 * s), KART, A, k)
    if kesit < 1:
        a2 = int(A * (1 - kesit))
        _poly(o, cam, _rrect(cx, cy - 60 * s, 860 * s, 90 * s, 0), KART2, a2, 0)
        for i in range(3): _line(o, cam, [(cx - 340 * s, cy + (110 + i * 50) * s), (cx + (-60 - i * 70) * s, cy + (110 + i * 50) * s)], (190, 230, 236), 12 * s, a2)
        # temassız simgesi (dört yay)
        for j in range(4):
            r = (26 + j * 22) * s
            q = cam(np.array([[cx + 300 * s, cy + 140 * s]], np.float32))[0]
            R = max(2, int(r * _sc(cam)))
            cv2.ellipse(o, (int(q[0]), int(q[1])), (R, R), 0, -45, 45, BEYAZ + (a2,), max(2, int(8 * s * _sc(cam))), cv2.LINE_AA)
    if kesit > 0:
        a3 = int(A * kesit)
        _poly(o, cam, _rrect(cx, cy, 820 * s, 500 * s, 36 * s), (200, 232, 238), int(a3 * .55), 0)
        for i in range(4):
            yol = halka_yolu(cx, cy, s, i)[:-1]
            _line(o, cam, yol, KOYU, 16 * s, a3, kapali=True)
            _line(o, cam, yol, BAKIR, 9 * s, a3, kapali=True)
        # halkadan çipe giden iki uç
        _line(o, cam, [(cx - 352 * s, cy - 40 * s), (cx - 250 * s, cy - 40 * s)], BAKIR, 9 * s, a3)
        _line(o, cam, [(cx - 274 * s, cy + 40 * s), (cx - 250 * s, cy + 40 * s)], BAKIR, 9 * s, a3)
    # çip (her zaman görünür, altın)
    cxp, cyp = cx - 190 * s, cy
    if cip_isik > 0:
        for r, a in ((130, .25), (100, .4)):
            _circ(o, cam, (cxp, cyp), r * s * (1 + .06 * math.sin(t * 10)), SARI, int(A * a * cip_isik), 0)
    _poly(o, cam, _rrect(cxp, cyp, 130 * s, 104 * s, 16 * s), ALTIN, A, 5 * s)
    for dx in (-22, 22): _line(o, cam, [(cxp + dx * s, cyp - 52 * s), (cxp + dx * s, cyp + 52 * s)], (170, 120, 40), 5 * s, A)
    _line(o, cam, [(cxp - 65 * s, cyp), (cxp + 65 * s, cyp)], (170, 120, 40), 5 * s, A)
    if akim > 0 and kesit > .5:
        for i in range(4):
            yol = halka_yolu(cx, cy, s, i)[:-1]; yol = yol + [yol[0]]
            for j in range(5):
                u = (t * .45 + j / 5 + i * .07) % 1
                p = yol_nokta(yol, u)
                _circ(o, cam, tuple(p), 13 * s, SARI, int(A * akim), 3 * s)


def okuyucu(o, cam, cx, cy, s=1.0, A=255, ekran='', t=0.0):
    """Masa üstü kart okuyucu (gövde 520x700 * s, cy gövde ortası). ekran: '', 'bip', 'tamam'."""
    _poly(o, cam, _rrect(cx, cy, 520 * s, 700 * s, 60 * s), GRI, A, 7 * s)
    _poly(o, cam, _rrect(cx, cy - 170 * s, 400 * s, 250 * s, 24 * s), EKRAN, A, 5 * s)
    for j in range(4):                                          # okuyucu üstündeki temassız simgesi
        r = (22 + j * 20) * s
        q = cam(np.array([[cx - 40 * s, cy - 170 * s]], np.float32))[0]
        R = max(2, int(r * _sc(cam)))
        cv2.ellipse(o, (int(q[0]), int(q[1])), (R, R), 0, -45, 45, (150, 200, 230, A), max(2, int(7 * s * _sc(cam))), cv2.LINE_AA)
    if ekran == 'tamam':
        _circ(o, cam, (cx, cy - 170 * s), 80 * s, YESIL, A, 4 * s)
        _line(o, cam, [(cx - 38 * s, cy - 172 * s), (cx - 8 * s, cy - 140 * s), (cx + 44 * s, cy - 206 * s)], BEYAZ, 18 * s, A)
    for r in range(3):
        for c in range(3):
            _poly(o, cam, _rrect(cx + (c - 1) * 120 * s, cy + (60 + r * 90) * s, 90 * s, 60 * s, 12 * s), (210, 214, 226), A, 4 * s)


def alan(o, cam, cx, cy, t, A=1.0, guc=1.0, menzil=900, hiz=1.4, renk=ALAN, yukari=True, n=5, kal=12):
    """Okuyucudan yayılan mıknatıs alanı halkaları (yarım elipsler, uzaklaştıkça solar)."""
    if A <= 0: return
    for i in range(n):
        u = (t * hiz + i / n) % 1
        r = 80 + u * menzil
        a = int(255 * A * (1 - u) ** (1.6 / max(guc, .2)))
        if a < 4: continue
        q = cam(np.array([[cx, cy]], np.float32))[0]; k = _sc(cam)
        a0, a1 = (180, 360) if yukari else (0, 180)
        cv2.ellipse(o, (int(q[0]), int(q[1])), (int(r * 1.2 * k), int(r * .7 * k)), 0, a0, a1, KOYU + (a,), max(2, int((kal + 8) * k)), cv2.LINE_AA)
        cv2.ellipse(o, (int(q[0]), int(q[1])), (int(r * 1.2 * k), int(r * .7 * k)), 0, a0, a1, renk + (a,), max(2, int(kal * k)), cv2.LINE_AA)


def pil_yok(o, cam, xy, s, A=1.0):
    if A <= 0: return
    x, y = xy; a = int(255 * A)
    _poly(o, cam, _rrect(x, y, 220 * s, 110 * s, 14 * s), (90, 200, 110), a, 6 * s)
    _poly(o, cam, _rrect(x + 125 * s, y, 26 * s, 50 * s, 6 * s), (90, 200, 110), a, 5 * s)
    _line(o, cam, [(x - 150 * s, y - 100 * s), (x + 150 * s, y + 100 * s)], KIRMIZI, 22 * s, a)
    _line(o, cam, [(x - 150 * s, y + 100 * s), (x + 150 * s, y - 100 * s)], KIRMIZI, 22 * s, a)


def dinamo(o, cam, cx, cy, t, s=1.0, ac=0.0):
    """Bobin içinde dönen çubuk mıknatıs ve yanan ampul."""
    rot = t * 7
    # bobin (arka yarım)
    for i in range(7):
        x = cx - 210 * s + i * 70 * s
        _line(o, cam, [(x, cy - 210 * s), (x + 30 * s, cy + 210 * s)], KOYU, 22 * s)
        _line(o, cam, [(x, cy - 210 * s), (x + 30 * s, cy + 210 * s)], BAKIR, 14 * s)
    # mıknatıs (kırmızı N, mavi S), dönüyor
    L = 300 * s; w = 70 * s
    ca, sa = math.cos(rot), math.sin(rot) * .35
    def P(u, v): return (cx + u * ca - v * 0, cy + u * sa + v)
    _poly(o, cam, [P(-L / 2, -w / 2), P(0, -w / 2), P(0, w / 2), P(-L / 2, w / 2)], MAVI, 255, 6 * s)
    _poly(o, cam, [P(0, -w / 2), P(L / 2, -w / 2), P(L / 2, w / 2), P(0, w / 2)], KIRMIZI, 255, 6 * s)
    # kablo ve ampul
    bx, by = cx + 420 * s, cy - 420 * s
    _line(o, cam, [(cx + 250 * s, cy + 190 * s), (bx + 40 * s, cy + 190 * s), (bx + 40 * s, by + 120 * s)], KOYU, 10 * s)
    if ac > 0:
        for r, a in ((200, .22), (150, .35)): _circ(o, cam, (bx, by), r * s, SARI, int(255 * a * ac), 0)
    _circ(o, cam, (bx, by), 95 * s, (255, 236, 150) if ac > .5 else (220, 226, 232), 255, 6 * s)
    _poly(o, cam, [(bx - 45 * s, by + 80 * s), (bx + 45 * s, by + 80 * s), (bx + 40 * s, by + 140 * s), (bx - 40 * s, by + 140 * s)], GRI, 255, 5 * s)
    if ac > .5:
        for i in range(8):
            a = math.radians(i * 45 + 20)
            _line(o, cam, [(bx + 130 * s * math.cos(a), by + 130 * s * math.sin(a)), (bx + 175 * s * math.cos(a), by + 175 * s * math.sin(a))], SARI, 12 * s, int(255 * ac))


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    PL = []
    yuk = lambda t, t0, t1: ease(min(1, max(0, (t - t0) / max(t1 - t0, .1))))
    KX, KY, RX, RY = 640, 1065, 640, 1780    # kanca: kart ortası, okuyucu (alt yarısı kadraj dışında)

    # 0) KANCA: tek büyük nesne, şeffaf kart; halkada akım, çip parlıyor; altta okuyucunun alanı; "pil yok" simgesi
    def kanca(o, t, cam):
        alan(o, cam, RX, RY - 280, t, A=1.0, menzil=760)
        okuyucu(o, cam, RX, RY, .8, t=t)
        kart(o, cam, KX, KY, .82, kesit=1.0, t=t, akim=1.0, cip_isik=1.0)
        pil_yok(o, cam, (KX + 140, KY), .75, A=_fade(t, W('pil') - .1, c[1] + .1, .15))
    PL.append(Plan(c[0], c[1], ZEMIN, [(0, 640, 1080, 1.0), (1.45, 640, 1080, 1.05), (c[1], 640, 1080, 1.1)], efektler=[kanca]))

    # 1) Fırından ekmeğini aldın, kartını okuyucuya yaklaştırıyorsun: fırın önü, Emre uzanır, tezgâh üstünde okuyucu
    t_ya = W('yaklaştırıyorsun') - .3
    def ef1(o, t, cam):
        _poly(o, cam, [(820, 1420), (1180, 1420), (1180, 1880), (820, 1880)], (176, 116, 72), 255, 6)
        _poly(o, cam, [(800, 1395), (1200, 1395), (1200, 1440), (800, 1440)], (198, 138, 88), 255, 6)
        okuyucu(o, cam, 1000, 1270, .28, t=t, ekran='tamam' if t > c[2] - .35 else '')
        u = yuk(t, t_ya, t_ya + .6)
        kart(o, cam, 905 + 40 * u, 1150 + 40 * u, .2, t=t)
    PL.append(Plan(c[1], c[2], FIRIN, [(c[1], 760, 1300, 1.32), (c[2], 800, 1290, 1.42)],
        karakterler=[K('emre', 'uzanir', 560, 1900, 1180, hareket='nefes')], efektler=[ef1]))

    # 2) Kartın içinde tel halkası: kart büyük, plastik saydamlaşır, bakır tel ve çip görünür
    t_te = W('tel') - .35
    def ef2(o, t, cam):
        kart(o, cam, 640, 960, 1.0, kesit=yuk(t, t_te, t_te + .5), t=t)
    PL.append(Plan(c[2], c[3], ZEMIN, [(c[2], 640, 1080, 1.05), (c[3], 640, 1070, 1.12)],
        efektler=[ef2,
                  lambda o, t, cam: ef_etiket(o, t, t_te + .4, c[3] + .1, (640, 600), 'tel halka', cam, BAKIR, 58),
                  lambda o, t, cam: ef_etiket(o, t, t_te + .7, c[3] + .1, (450, 1290), 'çip', cam, (170, 120, 40), 54)]))

    # 3) Okuyucu kendi halkasıyla saniyede 13,56 milyon kez titreşen alan yayar: okuyucu yakın, alan halkaları
    t_mi, t_sa = W('mıknatıs') - .3, W('saniyede') - .2
    def ef3(o, t, cam):
        alan(o, cam, 640, 1500, t, A=yuk(t, t_mi - .4, t_mi), menzil=980, hiz=1.8)
        okuyucu(o, cam, 640, 1780, .8, t=t)
    PL.append(Plan(c[3], c[4], ZEMIN, [(c[3], 640, 1080, 1.0), (c[4], 640, 1070, 1.05)],
        efektler=[ef3,
                  lambda o, t, cam: ef_etiket(o, t, t_sa, c[4] + .1, (640, 380), 'saniyede 13,56 milyon', cam, MAVI, 56),
                  lambda o, t, cam: ef_etiket(o, t, t_mi, c[4] + .1, (640, 500), 'mıknatıs alanı', cam, KOYU, 52)]))

    # 4) Alan halkanın içinden geçince telde akım doğar: kart okuyucunun üstüne iner, sarı noktalar halkada akar
    t_ak = W('akımı') - .35
    def ef4(o, t, cam):
        u = yuk(t, c[4], c[4] + .7)
        alan(o, cam, 640, 1500, t, A=1.0, menzil=760)
        okuyucu(o, cam, 640, 1780, .8, t=t)
        kart(o, cam, 640, 760 + 240 * u, .9, kesit=1.0, t=t, akim=yuk(t, t_ak, t_ak + .3))
    PL.append(Plan(c[4], c[5], ZEMIN, [(c[4], 640, 1080, 1.0), (c[5], 640, 1070, 1.06)],
        efektler=[ef4, lambda o, t, cam: ef_etiket(o, t, t_ak + .2, c[5] + .1, (640, 620), 'akım doğdu', cam, (190, 140, 20), 58)]))

    # 5) Tıpkı bisiklet dinamosu gibi: dönen mıknatıs, bobin, ampul yanar
    t_ur = W('üretir') - .4
    def ef5(o, t, cam):
        dinamo(o, cam, 560, 1060, t, 1.0, ac=yuk(t, t_ur, t_ur + .25))
    PL.append(Plan(c[5], c[6], ZEMIN, [(c[5], 640, 1000, 1.08), (c[6], 660, 990, 1.15)],
        efektler=[ef5, lambda o, t, cam: ef_etiket(o, t, W('dinamosu') - .2, c[6] + .1, (560, 500), 'dinamo', cam, KOYU, 60)]))

    # 6) Minicik akım çipi uyandırır: çip yakın plan, parlıyor, kıvılcım çizgileri
    t_uy = W('uyandırmaya') - .3
    def ef6(o, t, cam):
        kart(o, cam, 820, 1000, 1.6, kesit=1.0, t=t, akim=1.0, cip_isik=yuk(t, t_uy, t_uy + .3))
        if t > t_uy:
            a = int(255 * _fade(t, t_uy, c[7] + .1, .2))
            for i in range(10):
                ang = math.radians(i * 36 + t * 30)
                r0, r1 = 150, 210 + 20 * math.sin(t * 9 + i)
                _line(o, cam, [(516 + r0 * math.cos(ang), 1000 + r0 * math.sin(ang)), (516 + r1 * math.cos(ang), 1000 + r1 * math.sin(ang))], SARI, 12, a)
    PL.append(Plan(c[6], c[7], ZEMIN, [(c[6], 560, 1040, 1.45), (c[7], 540, 1040, 1.55)],
        efektler=[ef6, lambda o, t, cam: ef_etiket(o, t, t_uy + .2, c[7] + .1, (516, 790), 'çip uyandı', cam, (190, 140, 20), 50)]))

    # 7) Çip cevabını aynı alanda küçük dalgalanmalarla yollar: okuyucudan yukarı mavi, karttan aşağı turuncu halkalar; ekran onay
    t_dl, t_ge = W('dalgalanmalar') - .3, W('yollar') - .1
    def ef7(o, t, cam):
        alan(o, cam, 640, 1500, t, A=1.0, menzil=760)
        alan(o, cam, 640, 1243, t, A=yuk(t, t_dl, t_dl + .3), menzil=260, hiz=2.6, renk=TURUNCU, yukari=False, n=4, kal=9)
        okuyucu(o, cam, 640, 1780, .8, t=t, ekran='tamam' if t > t_ge else '')
        kart(o, cam, 640, 1000, .9, kesit=1.0, t=t, akim=1.0, cip_isik=1.0)
    PL.append(Plan(c[7], c[8], ZEMIN, [(c[7], 640, 1080, 1.0), (c[8], 640, 1070, 1.06)],
        efektler=[ef7, lambda o, t, cam: ef_etiket(o, t, W('cevabını') - .1, c[8] + .1, (640, 660), 'cevap', cam, TURUNCU, 60)]))

    # 8) Peki neden bu kadar yaklaştırmalısın?: fırın, Emre uzaktan uzanıyor, okuyucu sessiz (komik an)
    def ef8(o, t, cam):
        _poly(o, cam, [(820, 1420), (1180, 1420), (1180, 1880), (820, 1880)], (176, 116, 72), 255, 6)
        _poly(o, cam, [(800, 1395), (1200, 1395), (1200, 1440), (800, 1440)], (198, 138, 88), 255, 6)
        okuyucu(o, cam, 1000, 1270, .28, t=t)
        kart(o, cam, 725, 1150, .2, t=t)
    PL.append(Plan(c[8], c[9], FIRIN, [(c[8], 720, 1300, 1.25), (c[9], 700, 1300, 1.32)],
        karakterler=[K('emre', 'uzanir', 380, 1900, 1180, hareket='nefes')],
        efektler=[ef8, lambda o, t, cam: ef_etiket(o, t, W('yaklaştırman') - .2, c[9] + .1, (1000, 1060), '?', cam, MAVI, 80)]))

    # 9) Alan birkaç santimde zayıflar: okuyucu altta, halkalar hızla solar; yakın kart parlıyor, uzak kart sönük
    t_za = W('zayıflar') - .3
    def ef9(o, t, cam):
        alan(o, cam, 640, 1340, t, A=1.0, menzil=1000, guc=.35)
        okuyucu(o, cam, 640, 1550, .6, t=t)
        kart(o, cam, 640, 1200, .45, kesit=1.0, t=t, akim=1.0, cip_isik=1.0)
        kart(o, cam, 640, 520, .45, kesit=1.0, t=t)
        if t > t_za + .5:
            a = int(255 * _fade(t, t_za + .5, c[10] + .1, .2))
            _line(o, cam, [(860, 460), (980, 580)], KIRMIZI, 16, a); _line(o, cam, [(860, 580), (980, 460)], KIRMIZI, 16, a)
    PL.append(Plan(c[9], c[10], ZEMIN, [(c[9], 640, 1080, 1.0), (c[10], 640, 1070, 1.04)],
        efektler=[ef9,
                  lambda o, t, cam: ef_etiket(o, t, W('santimde') - .2, c[10] + .1, (1010, 1200), 'birkaç cm', cam, YESIL, 50),
                  lambda o, t, cam: ef_etiket(o, t, t_za, c[10] + .1, (640, 820), 'alan zayıf', cam, KIRMIZI, 52)]))

    # 10) DÖNGÜ: kanca kadrajı; kart, alan, okuyucu; "elektrik okuyucudan" oku
    t_ci = W('cihazın') - .2
    def ef10(o, t, cam):
        alan(o, cam, RX, RY - 280, t, A=1.0, menzil=760)
        okuyucu(o, cam, RX, RY, .8, t=t)
        kart(o, cam, KX, KY, .82, kesit=1.0, t=t, akim=1.0, cip_isik=1.0)
    PL.append(Plan(c[10], son, ZEMIN, [(c[10], 640, 1080, 1.1), (son, 640, 1080, 1.0)],
        efektler=[ef10,
                  lambda o, t, cam: ef_etiket(o, t, t_ci, son + 1, (640, 700), 'elektriği okuyucu verir', cam, KOYU, 46)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:11]]
    cues.append({'t': round(t_uy + .05, 3), 'type': 'shimmer'})
    return {
        'planlar': PL,
        'sure': son,
        'kapak': {'ust': 'temassız', 'dev': 'kart', 'alt': 'pili yok, nasıl çalışıyor?', 'until': 1.45, 'y': .15},
        'sarsinti': [],
        'kartlar': [(c[3] + .3, c[4] - .1, 'Kaynak: NFC Forum', '13,56 MHz, yakın alan', .47)],
        'altyazi_y': .71,
        'cues': cues,
    }
