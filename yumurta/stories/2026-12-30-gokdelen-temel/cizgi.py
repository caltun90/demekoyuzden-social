# Gökdelen yumuşak toprakta neden batmaz? (30 Aralık 2026, 12:00) : çizgi stili, kalıp B (büyük yapı).
# Zeminler: beyaz (kodla gökyüzü ve toprak kesiti), gokdelen-sehir (Burj Halife planı); kişi: emre (saskin, irkil, kasin, uzanir, dur).
# Kule, toprak katmanları, kazıklar, sürtünme okları, kum ve parmak kodla çizilir. Marka yok.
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
BOS, SEHIR = 'beyaz.png', 'gokdelen-sehir.png'
GOK, CIM, CAMUR, CAMUR2, KAYA, KAYA2 = (150, 206, 240), (110, 180, 80), (150, 104, 66), (118, 80, 50), (128, 130, 142), (98, 100, 112)
BETON, BETON2, CAMB = (196, 196, 204), (160, 160, 172), (120, 190, 230)


def ok(o, cam, p0, p1, renk, kal=16, A=1.0):
    """Uçlu ok p0 -> p1."""
    if A <= .01: return
    x0, y0 = p0; x1, y1 = p1; a = math.atan2(y1 - y0, x1 - x0); L = 2.4 * kal
    uc = [(x1, y1), (x1 - L * math.cos(a - .5), y1 - L * math.sin(a - .5)), (x1 - L * math.cos(a + .5), y1 - L * math.sin(a + .5))]
    _line(o, cam, [p0, p1], KOYU, kal + 10, int(255 * A)); _line(o, cam, [p0, p1], renk, kal, int(255 * A))
    _poly(o, cam, uc, renk, int(255 * A), 5)


def gok(o, cam, y1, t=0.0):
    _poly(o, cam, [(-200, -200), (1480, -200), (1480, y1), (-200, y1)], GOK, 255, 0)
    for bx, by, s in ((220, 300, 1.0), (1000, 420, .8), (640, 180, .6)):
        bx = bx + 12 * math.sin(t * .4 + bx)
        for dx, dy, r in ((0, 0, 60), (55, -20, 70), (115, 0, 55), (60, 20, 60)): _circ(o, cam, (bx + dx * s, by + dy * s), r * s, BEYAZ, 255)


def toprak(o, cam, zy, ky, x0=-200, x1=1480, A=255, t=0.0):
    """Toprak kesiti: zy çim hizası, ky kaya başlangıcı (çamur zy..ky, kaya ky..2200)."""
    _poly(o, cam, [(x0, zy), (x1, zy), (x1, ky), (x0, ky)], CAMUR, A, 0)
    for i in range(40):
        px = x0 + ((i * 197) % max(1, int(x1 - x0))); py = zy + 40 + ((i * 131) % max(1, int(ky - zy - 60)))
        _circ(o, cam, (px, py), 10 + (i % 3) * 6, CAMUR2, int(A * .8))
    _poly(o, cam, [(x0, ky), (x1, ky), (x1, 2300), (x0, 2300)], KAYA, A, 0)
    for i in range(10):
        px = x0 + ((i * 263) % max(1, int(x1 - x0)))
        _line(o, cam, [(px, ky + 50 + (i % 3) * 30), (px + 55, ky + 75 + (i % 2) * 40), (px + 95, ky + 60 + (i % 3) * 25)], KAYA2, 7, A)
    _line(o, cam, [(x0, ky), (x1, ky)], KOYU, 7, A)
    _poly(o, cam, [(x0, zy - 18), (x1, zy - 18), (x1, zy + 8), (x0, zy + 8)], CIM, A, 0)
    _line(o, cam, [(x0, zy + 8), (x1, zy + 8)], KOYU, 6, A)


def kule(o, cam, x, zy, w, h, batma=0.0, egim=0.0):
    """Gökdelen: x orta, zy taban, w genişlik, h boy; batma aşağı kayma, egim derece."""
    y0 = zy + batma
    a = math.radians(egim)
    def R(px, py):
        dx, dy = px - x, py - y0
        return (x + dx * math.cos(a) - dy * math.sin(a), y0 + dx * math.sin(a) + dy * math.cos(a))
    _poly(o, cam, [R(x - w / 2, y0), R(x + w / 2, y0), R(x + w / 2, y0 - h), R(x - w / 2, y0 - h)], (150, 170, 196), 255, 7)
    _poly(o, cam, [R(x - w * .3, y0 - h), R(x + w * .3, y0 - h), R(x + w * .2, y0 - h - 60), R(x - w * .2, y0 - h - 60)], (130, 150, 180), 255, 6)
    _line(o, cam, [R(x, y0 - h - 60), R(x, y0 - h - 170)], KOYU, 8)
    nx, ny = 4, max(3, int(h / 70))
    for i in range(nx):
        for j in range(ny):
            cx = x - w / 2 + w * (i + .5) / nx; cy = y0 - h + 30 + j * (h - 60) / ny
            _poly(o, cam, [R(cx - w * .08, cy), R(cx + w * .08, cy), R(cx + w * .08, cy + 34), R(cx - w * .08, cy + 34)], CAMB, 255, 0)


def kaziklar(o, cam, x, zy, w, boy, u=1.0, A=255, n=5, tabla=50):
    """Kulenin altındaki tabla ve kazıklar: u 0-1 kazıkların uzaması."""
    _poly(o, cam, [(x - w / 2 - 40, zy), (x + w / 2 + 40, zy), (x + w / 2 + 40, zy + tabla), (x - w / 2 - 40, zy + tabla)], BETON, A, 6)
    if u <= 0: return []
    uclar = []
    for i in range(n):
        px = x - w / 2 - 10 + (w + 20) * i / (n - 1)
        y1 = zy + tabla + boy * u
        _poly(o, cam, [(px - 18, zy + tabla), (px + 18, zy + tabla), (px + 18, y1), (px - 18, y1)], BETON2, A, 5)
        uclar.append((px, y1))
    return uclar


def surtunme(o, cam, uclar, y0, t, A=1.0):
    """Kazık yanlarında yukarı itilen küçük oklar (sürtünme)."""
    if A <= .01: return
    for px, y1 in uclar:
        for k in range(3):
            yy = y0 + 60 + (y1 - y0 - 120) * (k + .5) / 3 + 10 * math.sin(t * 5 + k)
            for sx in (-1, 1): ok(o, cam, (px + sx * 34, yy + 40), (px + sx * 34, yy - 30), SARI, 9, A)


def kum_parmak(o, cam, t, u, sik=0.0):
    """Islak kum kutusu ve içine giren dev parmak; u 0-1 parmağın inişi, sik sıkıştırma okları."""
    _poly(o, cam, [(140, 1050), (1140, 1050), (1140, 1700), (140, 1700)], (226, 190, 120), 255, 8)
    for i in range(36): _circ(o, cam, (170 + (i * 173) % 940, 1090 + (i * 97) % 580), 7, (196, 160, 96), 255)
    ty = 1250 + 220 * u
    _poly(o, cam, [(560, 200), (720, 200), (720, ty), (560, ty)], (246, 196, 160), 255, 7)
    _circ(o, cam, (640, ty), 80, (246, 196, 160), 255, 7)
    _poly(o, cam, [(566, 200), (714, 200), (714, ty), (566, ty)], (246, 196, 160), 255, 0)
    _poly(o, cam, [(590, ty - 40), (690, ty - 40), (680, ty + 30), (600, ty + 30)], (255, 226, 214), 255, 4)
    _poly(o, cam, [(140, 1050), (1140, 1050), (1140, 1700), (140, 1700)], (226, 190, 120), 0, 8)
    _poly(o, cam, [(140, 1050), (560, 1050), (560, 1700), (140, 1700)], (226, 190, 120), 120, 0)
    _poly(o, cam, [(720, 1050), (1140, 1050), (1140, 1700), (720, 1700)], (226, 190, 120), 120, 0)
    if sik > 0:
        for k in range(3):
            yy = 1150 + k * 140
            if yy < ty:
                ok(o, cam, (380, yy), (535, yy), SARI, 14, sik); ok(o, cam, (900, yy), (745, yy), SARI, 14, sik)
        surtunme(o, cam, [(640, ty)], 1050, t, sik * .0)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    PL = []
    yuk = lambda t, t0, t1: ease(min(1, max(0, (t - t0) / max(t1 - t0, .1))))
    ZY, KX, KW, KH = 1250, 700, 300, 560

    def kesit(o, t, cam, ky=1720, batma=0.0, egim=0.0, ku=0.0, boy=380, emre=None, ex=230, sur=0.0, perde=0.0):
        gok(o, cam, ZY, t)
        toprak(o, cam, ZY, ky, t=t)
        uc = kaziklar(o, cam, KX, ZY, KW, boy, ku) if ku > 0 else []
        if ku <= 0 and batma <= 0: _poly(o, cam, [(KX - KW / 2 - 40, ZY), (KX + KW / 2 + 40, ZY), (KX + KW / 2 + 40, ZY + 50), (KX - KW / 2 - 40, ZY + 50)], BETON, 255, 6)
        kule(o, cam, KX, ZY, KW, KH, batma, egim)
        if batma > 0:
            _poly(o, cam, [(KX - 400, ZY + 8), (KX + 400, ZY + 8), (KX + 400, ky), (KX - 400, ky)], CAMUR, 255, 0)
            for i in range(10): _circ(o, cam, (KX - 360 + i * 80, ZY + 60 + (i * 53) % 300), 14, CAMUR2, 200)
            _poly(o, cam, [(KX - 400, ZY - 18), (KX + 400, ZY - 18), (KX + 400, ZY + 8), (KX - 400, ZY + 8)], CIM, 255, 0)
            _line(o, cam, [(KX - 400, ZY + 8), (KX + 400, ZY + 8)], KOYU, 6)
        if perde > 0: _poly(o, cam, [(KX - 260, ZY + 60), (KX + 260, ZY + 60), (KX + 260, ky - 10), (KX - 260, ky - 10)], CAMUR, int(255 * perde), 0)
        surtunme(o, cam, uc, ZY + 50, t, sur)
        if emre: kisi(o, cam, 'emre', emre, ex, ZY + 10, 480, t)
        return uc

    # 0) KANCA: çamurun üstünde kule, Emre şaşkın; çamurun içi kapalı (kazıklar gizli)
    PL.append(Plan(c[0], c[1], BOS, [(0, 640, 1100, 1.12), (1.4, 640, 1110, 1.02), (c[1], 640, 1110, 1.0)],
        efektler=[lambda o, t, cam: kesit(o, t, cam, emre='saskin', perde=0),
                  lambda o, t, cam: ef_etiket(o, t, 1.45, c[1] + .1, (700, 1500), 'çamur', cam, CAMUR2, 60)]))

    # 1) Yumuşak toprak ağır binayı taşıyamaz: dev ağırlık oku, toprağa yakın
    t_ag = W('ağır') - .3
    def ef1(o, t, cam):
        kesit(o, t, cam)
        ok(o, cam, (KX, ZY - 520), (KX, ZY - 60), KIRMIZI, 26, yuk(t, t_ag, t_ag + .3))
    PL.append(Plan(c[1], c[2], BOS, [(c[1], 680, 1200, 1.25), (c[2], 690, 1260, 1.4)],
        efektler=[ef1,
                  lambda o, t, cam: ef_etiket(o, t, t_ag + .1, c[2] + .1, (KX + 210, ZY - 380), 'ağır', cam, KIRMIZI, 60),
                  lambda o, t, cam: ef_etiket(o, t, W('toprak') - .2, c[2] + .1, (KX, ZY + 260), 'yumuşak toprak', cam, CAMUR2, 56)]))

    # 2) KOMİK AN: kule doğrudan çamurda, gömülür ve eğilir; Emre irkilir
    t_go = W('gömülür') - .5
    def ef2(o, t, cam):
        u = yuk(t, t_go, t_go + 1.0)
        kesit(o, t, cam, batma=330 * u, egim=-7 * u, emre='irkil' if u > .2 else 'dur', ex=200)
    PL.append(Plan(c[2], c[3], BOS, [(c[2], 640, 1100, 1.05), (c[3], 640, 1180, 1.08)],
        efektler=[ef2, lambda o, t, cam: ef_etiket(o, t, t_go + .4, c[3] + .1, (KX, 500), 'gömülür!', cam, KIRMIZI, 64)]))

    # 3) Peki nasıl duruyor?: kule yine dimdik, Emre düşünür, dev soru işareti
    PL.append(Plan(c[3], c[4], BOS, [(c[3], 600, 1080, 1.1), (c[4], 600, 1080, 1.16)],
        efektler=[lambda o, t, cam: kesit(o, t, cam, emre='kasin', ex=260),
                  lambda o, t, cam: ef_etiket(o, t, c[3] + .15, c[4] + .1, (KX, 480), '?', cam, MAVI, 110)]))

    # 4) Beton kazıklar: kazıklar tabladan aşağı uzar (kesit)
    t_ka = W('kazıklar') - .6
    PL.append(Plan(c[4], c[5], BOS, [(c[4], 680, 1250, 1.1), (c[5], 690, 1380, 1.22)],
        efektler=[lambda o, t, cam: kesit(o, t, cam, ku=yuk(t, t_ka - .3, t_ka + .6), boy=400),
                  lambda o, t, cam: ef_etiket(o, t, t_ka + .4, c[5] + .1, (KX, 1820), 'beton kazıklar', cam, KOYU, 56)]))

    # 5) Kaya yakın: kazık kayaya dayanır, uçlarda aşağı oklar
    t_da = W('dayanır') - .5
    def ef5(o, t, cam):
        uc = kesit(o, t, cam, ky=1560, ku=1.0, boy=260)
        for px, py in uc: ok(o, cam, (px, py - 90), (px, py + 30), KIRMIZI, 10, yuk(t, t_da, t_da + .3))
    PL.append(Plan(c[5], c[6], BOS, [(c[5], 690, 1280, 1.2), (c[6], 690, 1330, 1.28)],
        efektler=[ef5,
                  lambda o, t, cam: ef_etiket(o, t, W('kaya') - .2, c[6] + .1, (KX, 1700), 'sert kaya', cam, KAYA2, 54),
                  lambda o, t, cam: ef_etiket(o, t, t_da, c[6] + .1, (KX, 1000), 'masa ayağı gibi', cam, KOYU, 54)]))

    # 6) Kaya derinde: kazık çamurda biter, yanlarda sürtünme okları
    t_su = W('sürtünmeyle') - .5
    PL.append(Plan(c[6], c[7], BOS, [(c[6], 690, 1380, 1.25), (c[7], 690, 1420, 1.32)],
        efektler=[lambda o, t, cam: kesit(o, t, cam, ky=2100, ku=1.0, boy=420, sur=yuk(t, t_su, t_su + .3)),
                  lambda o, t, cam: ef_etiket(o, t, W('derindeyse') - .3, c[7] + .1, (KX, 1900), 'kaya çok derinde', cam, KAYA2, 52),
                  lambda o, t, cam: ef_etiket(o, t, t_su + .3, c[7] + .1, (KX + 260, 1120), 'sürtünme', cam, (200, 150, 20), 56)]))

    # 7) KIRILMA: ıslak kuma giren parmak, kum her yandan sıkar
    t_pa = W('parmak') - .5
    t_si = W('sıkıca') - .6
    def ef7(o, t, cam):
        gok(o, cam, 1050, t)
        _poly(o, cam, [(-200, 1690), (1480, 1690), (1480, 2300), (-200, 2300)], (196, 160, 96), 255, 0)
        kum_parmak(o, cam, t, yuk(t, t_pa, t_pa + .8), yuk(t, t_si, t_si + .3))
    PL.append(Plan(c[7], c[8], BOS, [(c[7], 640, 1120, 1.08), (c[8], 640, 1250, 1.18)],
        efektler=[ef7,
                  lambda o, t, cam: ef_etiket(o, t, W('kuma') - .2, c[8] + .1, (360, 1780), 'ıslak kum', cam, (170, 120, 50), 54),
                  lambda o, t, cam: ef_etiket(o, t, t_si + .2, c[8] + .1, (920, 1000), 'her yandan', cam, KOYU, 52)]))

    # 8) Burj Halife: gerçek oranlar kartla; altına kodla kesit, tabla ve kazıklar
    def ef8(o, t, cam):
        _poly(o, cam, [(-200, 1560), (1480, 1560), (1480, 2300), (-200, 2300)], CAMUR, 255, 0)
        for i in range(16): _circ(o, cam, (40 + (i * 157) % 1200, 1620 + (i * 71) % 260), 12, CAMUR2, 200)
        _line(o, cam, [(-200, 1560), (1480, 1560)], KOYU, 7)
        u = yuk(t, W('kazıklara') - .8, W('kazıklara') + .2)
        _poly(o, cam, [(470, 1560), (810, 1560), (810, 1600), (470, 1600)], BETON, 255, 6)
        for i in range(7):
            px = 480 + 320 * i / 6
            _poly(o, cam, [(px - 13, 1600), (px + 13, 1600), (px + 13, 1600 + 320 * u), (px - 13, 1600 + 320 * u)], BETON2, 255, 4)
    PL.append(Plan(c[8], c[9], SEHIR, [(c[8], 640, 1100, 1.0), (c[9], 640, 1150, 1.06)],
        efektler=[ef8,
                  lambda o, t, cam: ef_etiket(o, t, W('tablaya') - .3, c[9] + .1, (1000, 1640), '3,7 m tabla', cam, KOYU, 50),
                  lambda o, t, cam: ef_etiket(o, t, W('kazıklara') - .2, c[9] + .1, (1000, 1820), '50 m kazık', cam, KOYU, 50)]))

    # 9) DÖNGÜ: kanca kadrajı; bu kez çamurun içindeki kazıklar görünür
    t_tu = W('tutunuyor') - .5
    PL.append(Plan(c[9], son, BOS, [(c[9], 640, 1080, 1.0), (son, 640, 1060, 1.1)],
        efektler=[lambda o, t, cam: kesit(o, t, cam, ku=1.0, boy=380, emre='dur', sur=yuk(t, t_tu, t_tu + .3)),
                  lambda o, t, cam: ef_etiket(o, t, W('yüzlerce') - .2, son + 1, (KX, 1830), 'yüzlerce kazık', cam, KOYU, 56)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:10]]
    cues.append({'t': round(t_go + .4, 3), 'type': 'boom'})
    return {
        'planlar': PL,
        'sure': son,
        'kapak': {'ust': 'çamura basıyor ama', 'dev': 'batmıyor', 'alt': 'gökdelen nasıl duruyor?', 'until': 1.4, 'y': .15},
        'sarsinti': [(t_go + .4, 10)],
        'kartlar': [(W('Burj') + .1, c[9] - .1, 'Kaynak: Poulos ve Bunce (2008)', 'Burj Halife temeli: tabla ve kazıklar', .5)],
        'altyazi_y': .71,
        'cues': cues,
    }
