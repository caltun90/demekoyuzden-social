# Stadyumun çatısı neden çökmüyor? (31 Aralık 2026, 12:00) : çizgi stili, kalıp B (büyük yapı).
# Zemin: beyaz (kodla tribün kesiti, bisiklet tekerleği, üstten halka çatı); kişi: emre (saskin, irkil, kasin, dur).
# Çatı, kiriş, tekerlek, basınç ve çekme halkaları, halatlar kodla çizilir. Marka yok.
import math, os
import numpy as np, cv2
from motor import Plan, _fade, ease
from yardimci import ef_etiket

STUD, MAVIZ, ODA, FILM = 'termos-zemin.png', 'goz-kesit-zemin.png', 'oturma-odasi.png', 'film-zemin.png'
KOYU, KIRMIZI, MAVI, SARI, TURUNCU, YESIL = (30, 22, 44), (226, 62, 52), (40, 120, 220), (255, 214, 64), (255, 140, 50), (60, 170, 90)
BEYAZ, GRI, CAM = (250, 250, 252), (170, 174, 186), (226, 238, 248)
KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')
_IMG = {}


def _sc(cam):
    q = cam(np.array([[0, 0], [100, 0]], np.float32)); return (q[1, 0] - q[0, 0]) / 100


def _harman(o, mask, renk, A):
    """mask (0-255) bölgesine renk'i A saydamlığıyla öncekilerin üstüne karıştırır."""
    x, y, w, h = cv2.boundingRect(mask)
    if w == 0 or h == 0: return
    m = mask[y:y + h, x:x + w].astype(np.float32)[..., None] / 255 * (A / 255)
    d = o[y:y + h, x:x + w].astype(np.float32)
    d[:, :, :3] = np.array(renk, np.float32) * m + d[:, :, :3] * (1 - m)
    d[:, :, 3:4] = m * 255 + d[:, :, 3:4] * (1 - m)
    o[y:y + h, x:x + w] = d.astype(np.uint8)


def _poly(o, cam, pts, renk, A=255, kont=6):
    q = cam(np.array(pts, np.float32)).astype(np.int32)
    m = np.zeros(o.shape[:2], np.uint8); cv2.fillPoly(m, [q], 255, cv2.LINE_AA); _harman(o, m, renk, A)
    if kont:
        m = np.zeros(o.shape[:2], np.uint8); cv2.polylines(m, [q], True, 255, max(2, int(kont * _sc(cam))), cv2.LINE_AA); _harman(o, m, KOYU, A)


def _line(o, cam, pts, renk, kal, A=255):
    q = cam(np.array(pts, np.float32)).astype(np.int32)
    m = np.zeros(o.shape[:2], np.uint8); cv2.polylines(m, [q], False, 255, max(2, int(kal * _sc(cam))), cv2.LINE_AA); _harman(o, m, renk, A)


def _circ(o, cam, xy, r, renk, A=255, kont=0):
    q = cam(np.array([xy], np.float32))[0]; k = _sc(cam)
    m = np.zeros(o.shape[:2], np.uint8); cv2.circle(m, (int(q[0]), int(q[1])), max(2, int(r * k)), 255, -1, cv2.LINE_AA); _harman(o, m, renk, A)
    if kont:
        m = np.zeros(o.shape[:2], np.uint8); cv2.circle(m, (int(q[0]), int(q[1])), max(2, int(r * k)), 255, max(2, int(kont * k)), cv2.LINE_AA); _harman(o, m, KOYU, A)


def _kirp(cam, x0, y0, x1, y1):
    q = cam(np.array([[x0, y0], [x1, y1]], np.float32)); return int(q[0, 0]), int(q[0, 1]), int(q[1, 0]), int(q[1, 1])


def _yapistir(o, img, x, y, clip=None):
    """RGBA img'yi o'ya (x, y sol üst, ekran) yapıştırır; clip ekran dikdörtgeni."""
    h, w = img.shape[:2]
    X0, Y0, X1, Y1 = 0, 0, o.shape[1], o.shape[0]
    if clip: X0, Y0, X1, Y1 = max(X0, clip[0]), max(Y0, clip[1]), min(X1, clip[2]), min(Y1, clip[3])
    X0, Y0, X1, Y1 = max(X0, x), max(Y0, y), min(X1, x + w), min(Y1, y + h)
    if X1 <= X0 or Y1 <= Y0: return
    src = img[Y0 - y:Y1 - y, X0 - x:X1 - x].astype(np.float32); dst = o[Y0:Y1, X0:X1].astype(np.float32)
    a = src[:, :, 3:4] / 255
    out = dst.copy(); out[:, :, :3] = src[:, :, :3] * a + dst[:, :, :3] * (1 - a)
    out[:, :, 3:4] = np.maximum(dst[:, :, 3:4], a * 255)
    o[Y0:Y1, X0:X1] = out.astype(np.uint8)


def _kaynak(ad, poz):
    k = (ad, poz)
    if k not in _IMG:
        im = cv2.imread(os.path.join(KOK, 'karakter', ad, poz + '.png'), cv2.IMREAD_UNCHANGED)
        im = cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA)
        ys, xs = np.where(im[:, :, 3] > 20)
        _IMG[k] = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return _IMG[k]


def kisi(o, cam, ad, poz, x, y, h, t=0.0, flip=False, A=1.0, kar=0.0, clip=None, nefes=True):
    """Kişi görüntüsü: x orta, y ayak (dünya), h boy. kar 0-1: gece mavisine karartma. clip dünya dikdörtgeni."""
    if A <= 0.01: return
    im = _kaynak(ad, poz)
    k = _sc(cam); sy = 1 + (.01 * math.sin(t * 2.2 + x) if nefes else 0)
    H = max(4, int(h * k * sy)); Wd = max(4, int(im.shape[1] * H / im.shape[0]))
    r = cv2.resize(im, (Wd, H), interpolation=cv2.INTER_AREA)
    if flip: r = r[:, ::-1]
    r = r.astype(np.float32)
    if kar > 0: r[:, :, :3] = r[:, :, :3] * (1 - kar) + np.array(GECE, np.float32) * kar
    r[:, :, 3] *= A
    q = cam(np.array([[x, y]], np.float32))[0]
    _yapistir(o, r.astype(np.uint8), int(q[0] - Wd / 2), int(q[1] - H), _kirp(cam, *clip) if clip else None)




GECE = (40, 50, 90)
BOS = 'beyaz.png'
GOK, CIM, CIM2, BETON, BETON2, TRIBUN = (150, 206, 240), (110, 180, 80), (90, 160, 66), (196, 196, 204), (150, 152, 166), (226, 92, 80)
ZAR = (246, 246, 250)


def ok(o, cam, p0, p1, renk, kal=16, A=1.0):
    if A <= .01: return
    x0, y0 = p0; x1, y1 = p1; a = math.atan2(y1 - y0, x1 - x0); L = 2.4 * kal
    uc = [(x1, y1), (x1 - L * math.cos(a - .5), y1 - L * math.sin(a - .5)), (x1 - L * math.cos(a + .5), y1 - L * math.sin(a + .5))]
    _line(o, cam, [p0, p1], KOYU, kal + 10, int(255 * A)); _line(o, cam, [p0, p1], renk, kal, int(255 * A))
    _poly(o, cam, uc, renk, int(255 * A), 5)


ZY = 1340                       # saha zemini
KX, KU, KA = 150, 800, 940      # arka kolon x, dış halkanın üst ve alt noktası
TX, TY = 1040, 880              # çatının ucu (iç halka)


def kesit_zemin(o, cam, t):
    _poly(o, cam, [(-200, -200), (1480, -200), (1480, ZY), (-200, ZY)], GOK, 255, 0)
    for bx, by, s in ((300, 260, .8), (980, 420, .7), (700, 140, .6)):
        bx = bx + 12 * math.sin(t * .4 + bx)
        for dx, dy, r in ((0, 0, 60), (55, -20, 70), (115, 0, 55), (60, 20, 60)): _circ(o, cam, (bx + dx * s, by + dy * s), r * s, BEYAZ, 255)
    _poly(o, cam, [(-200, ZY), (1480, ZY), (1480, 2300), (-200, 2300)], CIM2, 255, 0)
    for i in range(8): _poly(o, cam, [(500 + i * 120, ZY), (560 + i * 120, ZY), (560 + i * 120, 2300), (500 + i * 120, 2300)], CIM, 255, 0)
    _line(o, cam, [(-200, ZY), (1480, ZY)], KOYU, 6)
    # tribün basamakları ve arka kolon
    pts = [(KX, ZY), (KX, KA + 60)]
    for i in range(7):
        x = KX + 50 + i * 50; y = KA + 60 + i * (ZY - KA - 60) / 7
        pts += [(x, y), (x, y + (ZY - KA - 60) / 7)]
    pts += [(520, ZY)]
    _poly(o, cam, pts, BETON, 255, 6)
    for i in range(7):
        x = KX + 50 + i * 50; y = KA + 60 + i * (ZY - KA - 60) / 7
        _circ(o, cam, (x - 18, y - 16), 15, TRIBUN, 255, 3)
    _poly(o, cam, [(KX - 40, ZY), (KX, ZY), (KX, KU - 30), (KX - 40, KU - 30)], BETON2, 255, 6)


def cati(o, cam, sark=0.0, kalin=0.0, A=255, halat=0.0, t=0.0):
    """Konsol çatı: kökü kolonda, ucu (TX, TY) havada. sark ucun aşağı inmesi, kalin alt kenarın kalınlaşması.
    halat 0-1: düz çatı yerine halat kafesi (üst ve alt halat, dikmeler) görünür."""
    n = 24
    ust, alt = [], []
    for i in range(n + 1):
        u = i / n; x = KX + (TX - KX) * u
        yu = KU + (TY - KU) * u + sark * u * u
        th = (KA - KU) * (1 - u) * (1 - halat * .0) + 26 + kalin * (1 - .6 * u)
        if halat > 0: th = (KA - KU) * (1 - u) + 26
        ust.append((x, yu)); alt.append((x, yu + th))
    if halat < 1:
        _poly(o, cam, ust + alt[::-1], (120, 130, 150) if kalin > 0 else ZAR, int(A * (1 - halat)), 7)
        if kalin > 0:
            for i in range(1, 8):
                k = i * 3; _line(o, cam, [ust[k], alt[k]], (90, 96, 116), 5, int(A * (1 - halat)))
    if halat > 0:
        a = int(A * halat)
        _poly(o, cam, ust + [(TX, TY + 26)] + [(KX, KU + 26)], ZAR, int(a * .55), 0)
        for i in range(2, n, 3): _line(o, cam, [ust[i], alt[i]], GRI, 5, a)
        _line(o, cam, ust, KOYU, 12, a); _line(o, cam, ust, SARI, 7, a)
        _line(o, cam, alt, KOYU, 12, a); _line(o, cam, alt, SARI, 7, a)
        _circ(o, cam, (TX, TY + 13), 30, BETON2, a, 5)
    _circ(o, cam, (KX - 20, (KU + KA) / 2), 34, BETON2, A, 5)
    return ust[-1]


def teker(o, cam, cx, cy, R, aci=0.0, A=255, sik=0.0, cek=0.0, tel=0.0, t=0.0):
    _circ(o, cam, (cx, cy), R + 34, (50, 46, 60), A, 0)
    _circ(o, cam, (cx, cy), R + 4, (200, 204, 214), A, 0)
    _circ(o, cam, (cx, cy), R - 14, BEYAZ, A, 0)
    for i in range(24):
        a = aci + i * math.pi / 12; b = aci + (i + (3 if i % 2 else -3)) * math.pi / 12
        p0 = (cx + 46 * math.cos(b), cy + 46 * math.sin(b)); p1 = (cx + (R - 14) * math.cos(a), cy + (R - 14) * math.sin(a))
        _line(o, cam, [p0, p1], SARI if tel > .5 else GRI, 6 if tel > .5 else 4, A)
    _circ(o, cam, (cx, cy), 56, (120, 124, 140), A, 5)
    _circ(o, cam, (cx, cy), 18, KOYU, A)
    if sik > 0:
        for i in range(8):
            a = i * math.pi / 4 + .2
            ok(o, cam, (cx + (R + 150) * math.cos(a), cy + (R + 150) * math.sin(a)), (cx + (R + 44) * math.cos(a), cy + (R + 44) * math.sin(a)), KIRMIZI, 14, sik)
    if cek > 0:
        for i in range(6):
            a = i * math.pi / 3 + .5
            ok(o, cam, (cx + 70 * math.cos(a), cy + 70 * math.sin(a)), (cx + 190 * math.cos(a), cy + 190 * math.sin(a)), MAVI, 12, cek)


def halka_cati(o, cam, cx, cy, A=255, sik=0.0, cek=0.0, n=40, vurgu=0.0, say=1.0, t=0.0):
    """Üstten stadyum: dış basınç halkası, iç çekme halkası, aralarında n halat ve çatı örtüsü."""
    RX, RY, rx, ry = 500, 600, 250, 330
    _circ(o, cam, (cx, cy), 10, KOYU, 0)
    m = np.zeros(o.shape[:2], np.uint8)
    q = cam(np.array([[cx, cy]], np.float32))[0]; k = _sc(cam)
    cv2.ellipse(m, (int(q[0]), int(q[1])), (int(RX * k), int(RY * k)), 0, 0, 360, 255, -1, cv2.LINE_AA)
    _harman(o, m, TRIBUN, A)
    m = np.zeros(o.shape[:2], np.uint8); cv2.ellipse(m, (int(q[0]), int(q[1])), (int((rx + 40) * k), int((ry + 40) * k)), 0, 0, 360, 255, -1, cv2.LINE_AA)
    _harman(o, m, CIM, A)
    _poly(o, cam, [(cx - 120, cy - 190), (cx + 120, cy - 190), (cx + 120, cy + 190), (cx - 120, cy + 190)], CIM, int(A * .0), 0)
    _line(o, cam, [(cx - 120, cy - 190), (cx + 120, cy - 190), (cx + 120, cy + 190), (cx - 120, cy + 190), (cx - 120, cy - 190)], BEYAZ, 6, A)
    _line(o, cam, [(cx - 120, cy), (cx + 120, cy)], BEYAZ, 5, A)
    # örtü (yarı saydam) halkalar arası
    m = np.zeros(o.shape[:2], np.uint8)
    cv2.ellipse(m, (int(q[0]), int(q[1])), (int(RX * k), int(RY * k)), 0, 0, 360, 255, -1, cv2.LINE_AA)
    cv2.ellipse(m, (int(q[0]), int(q[1])), (int(rx * k), int(ry * k)), 0, 0, 360, 0, -1, cv2.LINE_AA)
    _harman(o, m, ZAR, int(A * .55))
    nn = max(1, int(n * say))
    for i in range(nn):
        a = i * 2 * math.pi / n - math.pi / 2
        _line(o, cam, [(cx + RX * math.cos(a), cy + RY * math.sin(a)), (cx + rx * math.cos(a), cy + ry * math.sin(a))], SARI if vurgu > .5 else GRI, 6 if vurgu > .5 else 4, A)
    for (ax, ay, renk, kal) in ((RX, RY, (130, 134, 150), 30), (rx, ry, (90, 96, 116), 20)):
        m = np.zeros(o.shape[:2], np.uint8); cv2.ellipse(m, (int(q[0]), int(q[1])), (int(ax * k), int(ay * k)), 0, 0, 360, 255, max(2, int((kal + 10) * k)), cv2.LINE_AA)
        _harman(o, m, KOYU, A)
        m = np.zeros(o.shape[:2], np.uint8); cv2.ellipse(m, (int(q[0]), int(q[1])), (int(ax * k), int(ay * k)), 0, 0, 360, 255, max(2, int(kal * k)), cv2.LINE_AA)
        _harman(o, m, renk, A)
    if sik > 0:
        for i in range(8):
            a = i * math.pi / 4 + .2
            ok(o, cam, (cx + (RX + 130) * math.cos(a), cy + (RY + 130) * math.sin(a)), (cx + (RX + 30) * math.cos(a), cy + (RY + 30) * math.sin(a)), KIRMIZI, 14, sik)
    if cek > 0:
        for i in range(6):
            a = i * math.pi / 3 + .5
            ok(o, cam, (cx + (rx - 10) * math.cos(a), cy + (ry - 10) * math.sin(a)), (cx + (rx + 110) * math.cos(a), cy + (ry + 110) * math.sin(a)), MAVI, 12, cek)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    PL = []
    yuk = lambda t, t0, t1: ease(min(1, max(0, (t - t0) / max(t1 - t0, .1))))
    CX, CY = 640, 1000

    def sahne(o, t, cam, sark=0.0, kalin=0.0, halat=0.0, emre=None, ex=820, carpi=0.0):
        kesit_zemin(o, cam, t)
        tip = cati(o, cam, sark, kalin, halat=halat, t=t)
        if carpi > 0:   # olmayan direk: kesik çizgi ve kırmızı çarpı
            a = int(255 * carpi)
            for yy in range(int(tip[1] + 60), ZY - 10, 70): _line(o, cam, [(TX - 60, yy), (TX - 60, yy + 36)], KOYU, 8, a)
            _line(o, cam, [(TX - 130, 1040), (TX + 10, 1180)], KIRMIZI, 18, a); _line(o, cam, [(TX + 10, 1040), (TX - 130, 1180)], KIRMIZI, 18, a)
        if emre: kisi(o, cam, 'emre', emre, ex, ZY + 8, 380, t)
        return tip

    # 0) KANCA: tribün ve havada duran çatı ucu; Emre sahadan bakıyor
    PL.append(Plan(c[0], c[1], BOS, [(0, 640, 1040, 1.1), (1.4, 640, 1000, 1.0), (c[1], 640, 1000, 1.0)],
        efektler=[lambda o, t, cam: sahne(o, t, cam, emre='saskin', ex=760, carpi=yuk(t, .9, 1.2))]))

    # 1) Tribündesin: Emre tribünde, önünde direk yok
    PL.append(Plan(c[1], c[2], BOS, [(c[1], 520, 1000, 1.35), (c[2], 560, 1000, 1.45)],
        efektler=[lambda o, t, cam: sahne(o, t, cam, emre='dur', ex=380, carpi=1.0),
                  lambda o, t, cam: ef_etiket(o, t, W('direk', 2) - .2, c[2] + .1, (TX - 60, 1250), 'direk yok', cam, KIRMIZI, 56)]))

    # 2) KOMİK AN 1: yalnızca kenarından tutturulan çatının ucu sarkar
    t_sa = W('sarkar') - .7
    PL.append(Plan(c[2], c[3], BOS, [(c[2], 640, 1000, 1.05), (c[3], 660, 1040, 1.1)],
        efektler=[lambda o, t, cam: sahne(o, t, cam, sark=330 * yuk(t, t_sa, t_sa + .7), emre='irkil' if t > t_sa + .4 else 'dur', ex=860),
                  lambda o, t, cam: ef_etiket(o, t, W('kenarından') - .1, c[3] + .1, (430, 690), 'yalnız kenardan', cam, KOYU, 52),
                  lambda o, t, cam: ef_etiket(o, t, t_sa + .6, c[3] + .1, (TX - 80, 1240), 'sarkar!', cam, KIRMIZI, 64)]))

    # 3) KOMİK AN 2: kalın kiriş, ağırlığı yine çatıyı indirir
    t_ka = W('kalınlaştırırsan') - .3
    t_bo = W('boğuşur') - .8
    PL.append(Plan(c[3], c[4], BOS, [(c[3], 640, 1000, 1.05), (c[4], 640, 1020, 1.1)],
        efektler=[lambda o, t, cam: sahne(o, t, cam, kalin=260 * yuk(t, t_ka, t_ka + .6), sark=200 * yuk(t, t_bo, t_bo + .8), emre='kasin', ex=880),
                  lambda o, t, cam: ef_etiket(o, t, t_ka + .4, c[4] + .1, (600, 690), 'kalın kiriş', cam, KOYU, 56),
                  lambda o, t, cam: ef_etiket(o, t, t_bo + .5, c[4] + .1, (600, 1240), 'kendi ağırlığı', cam, KIRMIZI, 56)]))

    # 4) İşin sırrı: bisiklet tekerleği döner
    PL.append(Plan(c[4], c[5], BOS, [(c[4], CX, CY, 1.0), (c[5], CX, CY, 1.12)],
        efektler=[lambda o, t, cam: teker(o, cam, CX, CY, 420, aci=-(t - c[4]) * 2.2, t=t),
                  lambda o, t, cam: ef_etiket(o, t, W('bisiklet') - .1, c[5] + .1, (CX, 440), 'bisiklet tekerleği', cam, MAVI, 60)]))

    # 5) Jant sıkışır, göbek çekilir, teller gergin
    t_s, t_c, t_t = W('sıkışır') - .2, W('çekilir') - .2, W('teller') - .1
    PL.append(Plan(c[5], c[6], BOS, [(c[5], CX, CY, 1.0), (c[6], CX, CY, 1.04)],
        efektler=[lambda o, t, cam: teker(o, cam, CX, CY, 400, aci=-.3, sik=yuk(t, t_s, t_s + .3), cek=yuk(t, t_c, t_c + .3), tel=yuk(t, t_t, t_t + .2), t=t),
                  lambda o, t, cam: ef_etiket(o, t, t_s + .1, c[6] + .1, (CX, 1590), 'jant: sıkışır', cam, KIRMIZI, 54),
                  lambda o, t, cam: ef_etiket(o, t, t_c + .1, c[6] + .1, (CX, 420), 'göbek: çekilir', cam, MAVI, 54),
                  lambda o, t, cam: ef_etiket(o, t, t_t + .1, c[6] + .1, (CX + 200, 830), 'teller', cam, (200, 150, 20), 50)]))

    # 6) Tekerlek stadyuma dönüşür: dış halka sıkışır, iç halka çekilir
    t_d, t_i = W('dışta') - .2, W('içte') - .2
    def ef6(o, t, cam):
        u = yuk(t, c[6], c[6] + .7)
        if u < 1: teker(o, cam, CX, CY, 400, aci=-.3, A=int(255 * (1 - u)), t=t)
        halka_cati(o, cam, CX, CY, A=int(255 * u), sik=yuk(t, t_d, t_d + .3), cek=yuk(t, t_i, t_i + .3), t=t)
    PL.append(Plan(c[6], c[7], BOS, [(c[6], CX, CY, 1.0), (c[7], CX, CY, 1.03)],
        efektler=[ef6,
                  lambda o, t, cam: ef_etiket(o, t, t_d + .1, c[7] + .1, (CX, 300), 'dış halka: sıkışır', cam, KIRMIZI, 52),
                  lambda o, t, cam: ef_etiket(o, t, t_i + .1, c[7] + .1, (CX, 1000), 'iç halka: çekilir', cam, MAVI, 50)]))

    # 7) Çelik halatlar parlar, davul derisi gibi gergin
    t_h = W('halatlar') - .2
    PL.append(Plan(c[7], c[8], BOS, [(c[7], CX, CY, 1.03), (c[8], CX, CY - 60, 1.2)],
        efektler=[lambda o, t, cam: halka_cati(o, cam, CX, CY, vurgu=yuk(t, t_h, t_h + .2), t=t),
                  lambda o, t, cam: ef_etiket(o, t, t_h + .1, c[8] + .1, (CX, 1000), 'çelik halatlar', cam, (200, 150, 20), 52),
                  lambda o, t, cam: ef_etiket(o, t, W('davul') - .1, c[8] + .1, (CX, 1700), 'davul derisi gibi', cam, KOYU, 52)]))

    # 8) Stuttgart: 40 halat sayılarak belirir
    t_k = W('halat') - .9
    PL.append(Plan(c[8], c[9], BOS, [(c[8], CX, CY, 1.0), (c[9], CX, CY, 1.06)],
        efektler=[lambda o, t, cam: halka_cati(o, cam, CX, CY, vurgu=1, say=.05 + .95 * yuk(t, t_k, t_k + 1.2), t=t),
                  lambda o, t, cam: ef_etiket(o, t, t_k + .9, c[9] + .1, (CX, 560), '40 halat', cam, (200, 150, 20), 66)]))

    # 9) DÖNGÜ: kanca kadrajı; bu kez çatının içindeki halatlar görünür ve gergin
    t_ce = W('çekişmesi') - .6
    def ef9(o, t, cam):
        sahne(o, t, cam, halat=yuk(t, c[9], c[9] + .6), emre='dur', ex=760)
        a = yuk(t, t_ce, t_ce + .3)
        if a > 0:
            ok(o, cam, (TX - 60, TY + 10), (TX - 260, TY - 50), MAVI, 12, a)
            ok(o, cam, (KX + 120, KU - 10), (KX + 20, KU - 10), KIRMIZI, 12, a)
    PL.append(Plan(c[9], son, BOS, [(c[9], 640, 1000, 1.0), (son, 640, 1000, 1.06)],
        efektler=[ef9, lambda o, t, cam: ef_etiket(o, t, t_ce + .2, son + 1, (600, 690), 'halatların çekişmesi', cam, KOYU, 52)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:10]]
    cues.append({'t': round(t_sa + .6, 3), 'type': 'boom'})
    return {
        'planlar': PL,
        'sure': son,
        'kapak': {'ust': 'ucunda direk yok', 'dev': 'çökmüyor', 'alt': 'bu çatı neden düşmez?', 'until': 1.4, 'y': .15},
        'sarsinti': [(t_sa + .6, 10)],
        'kartlar': [(W('Stuttgart\'taki') + .1, c[9] - .1, 'Kaynak: sbp mühendislik', 'Stuttgart: 40 halat, 2 halka', .5)],
        'altyazi_y': .71,
        'cues': cues,
    }
