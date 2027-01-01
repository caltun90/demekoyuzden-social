# Asma köprünün kalın halatı neden tek parça değil? (1 Ocak 2027, 12:00) : çizgi stili, kalıp B (büyük yapı).
# Zemin: beyaz (kodla köprü, halat kesiti, vinç, çubuk, tekerlek); kişi: emre (saskin, dur, irkil, kasin).
# Halat kesiti, teller, vinç, tekerlekle tel çekme ve çubuk demeti kodla çizilir. Marka yok.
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
GOK, DENIZ, DENIZ2, CELIK, CELIK2, KULE = (170, 214, 244), (70, 140, 200), (50, 112, 176), (150, 156, 172), (110, 116, 134), (214, 88, 60)
TEL, TEL2, AHSAP = (206, 210, 222), (120, 126, 144), (196, 140, 80)


def ok(o, cam, p0, p1, renk, kal=16, A=1.0):
    if A <= .01: return
    x0, y0 = p0; x1, y1 = p1; a = math.atan2(y1 - y0, x1 - x0); L = 2.4 * kal
    uc = [(x1, y1), (x1 - L * math.cos(a - .5), y1 - L * math.sin(a - .5)), (x1 - L * math.cos(a + .5), y1 - L * math.sin(a + .5))]
    _line(o, cam, [p0, p1], KOYU, kal + 10, int(255 * A)); _line(o, cam, [p0, p1], renk, kal, int(255 * A))
    _poly(o, cam, uc, renk, int(255 * A), 5)


def _hex(R, r):
    """R yarıçaplı daireye r yarıçaplı telleri altıgen dizer."""
    P = []; d = 2 * r; j = 0
    y = -R
    while y <= R:
        x0 = -R + (r if j % 2 else 0)
        x = x0
        while x <= R:
            if x * x + y * y <= (R - r) ** 2: P.append((x, y))
            x += d
        y += d * .866; j += 1
    return P


_HEX = {}


def kesit(o, cam, cx, cy, R=235, r=13, A=255, dolu=0.0, say=1.0, kirik=None, vurgu=0.0, tek=None, t=0.0):
    """Halat kesiti. dolu 1: tek parça gri çelik; 0: teller görünür. say 0-1: görünen tel oranı.
    kirik: kırmızı olan telin sırası; vurgu 0-1: komşular sarı parlar. tek: sarı vurgulanan tek tel."""
    k = (R, r)
    if k not in _HEX:
        P = _hex(R, r); P.sort(key=lambda p: p[0] * p[0] + p[1] * p[1]); _HEX[k] = P
    P = _HEX[k]
    _circ(o, cam, (cx, cy), R + 26, KOYU, A)
    _circ(o, cam, (cx, cy), R + 14, (230, 232, 238), A)
    _circ(o, cam, (cx, cy), R, (70, 74, 90), A)
    n = int(len(P) * say)
    kx = P[kirik] if kirik is not None else None
    for i, (x, y) in enumerate(P[:n]):
        renk = TEL
        if kx is not None and vurgu > 0 and (x - kx[0]) ** 2 + (y - kx[1]) ** 2 < (2.3 * r) ** 2 and i != kirik: renk = SARI
        if kirik is not None and i == kirik: renk = KIRMIZI
        if tek is not None and i == tek: renk = SARI
        _circ(o, cam, (cx + x, cy + y), r - 2, renk, A)
    if dolu > 0:
        _circ(o, cam, (cx, cy), R, CELIK, int(A * dolu))
        _circ(o, cam, (cx - R * .3, cy - R * .3), R * .35, (190, 196, 210), int(A * dolu * .6))


def kopru(o, cam, t, tel=0.0, teker=None, kalin=0.0, emre=None):
    """Yandan asma köprü: iki kule, sarkan ana halat, askılar, tabliye, deniz. teker (x) tekerlek konumu."""
    _poly(o, cam, [(-300, -300), (1580, -300), (1580, 1480), (-300, 1480)], GOK, 255, 0)
    for bx, by, s in ((260, 330, .8), (1000, 250, .7)):
        bx = bx + 12 * math.sin(t * .4 + bx)
        for dx, dy, r in ((0, 0, 60), (55, -20, 70), (115, 0, 55), (60, 20, 60)): _circ(o, cam, (bx + dx * s, by + dy * s), r * s, BEYAZ, 255)
    _poly(o, cam, [(-300, 1480), (1580, 1480), (1580, 2300), (-300, 2300)], DENIZ, 255, 0)
    for i in range(6):
        y = 1560 + i * 110; dx = 40 * math.sin(t * 1.2 + i)
        _line(o, cam, [(100 + dx + i * 60, y), (260 + dx + i * 60, y)], DENIZ2, 8)
        _line(o, cam, [(760 - dx, y + 40), (920 - dx, y + 40)], DENIZ2, 8)
    T1, T2, TY, DY = 230, 1050, 640, 1250
    yol = lambda x: (DY - 90) - (DY - 90 - TY) * ((x - 640) / 410.0) ** 2 if T1 <= x <= T2 else TY + (abs(x - 640) - 410) * 1.1
    # askılar
    for x in range(T1 + 40, T2, 45): _line(o, cam, [(x, yol(x)), (x, DY)], KOYU, 4)
    # tabliye
    _poly(o, cam, [(-300, DY), (1580, DY), (1580, DY + 50), (-300, DY + 50)], KULE, 255, 6)
    # kuleler
    for X in (T1, T2):
        _poly(o, cam, [(X - 34, TY - 60), (X + 34, TY - 60), (X + 40, 1500), (X - 40, 1500)], KULE, 255, 6)
        for yy in (TY + 80, TY + 330, DY + 120): _poly(o, cam, [(X - 38, yy), (X + 38, yy), (X + 38, yy + 24), (X - 38, yy + 24)], (170, 60, 44), 255, 0)
    xs = list(range(-300, 1581, 20))
    pts = [(x, yol(x)) for x in xs]
    _line(o, cam, pts, KOYU, 16 + kalin)
    _line(o, cam, pts, KULE if tel <= 0 else (200, 90, 64), 9 + kalin)
    if tel > 0:
        a = int(255 * tel); _line(o, cam, pts, SARI, 4, a)
    if teker is not None:
        x = teker; y = yol(x)
        _circ(o, cam, (x, y - 28), 30, (60, 60, 76), 255, 5)
        _line(o, cam, [(x - 22, y - 28), (x + 22, y - 28)], SARI, 5)
        _line(o, cam, [(x, y - 50), (x, y - 6)], SARI, 5)
    if emre: kisi(o, cam, 'emre', emre, 470, DY + 8, 260, t)
    return yol


def yakin(o, cam, t):
    """Tabliyede Emre ve yanından geçen ana halat: kalınlığı boyunun yarısı."""
    _poly(o, cam, [(-300, -300), (1580, -300), (1580, 2300), (-300, 2300)], GOK, 255, 0)
    _poly(o, cam, [(-300, 1500), (1580, 1500), (1580, 2300), (-300, 2300)], (150, 150, 160), 255, 6)
    # halat: eğik kalın bant (kalınlık 200 = Emre boyu 400'ün yarısı)
    a0, a1 = (-200, 1500), (1500, 820)
    nx, ny = .37, .93
    th = 200
    pts = [(a0[0] - nx * th / 2, a0[1] - ny * th / 2 + 60), (a1[0] - nx * th / 2, a1[1] - ny * th / 2 + 60),
           (a1[0] + nx * th / 2, a1[1] + ny * th / 2 + 60), (a0[0] + nx * th / 2, a0[1] + ny * th / 2 + 60)]
    _poly(o, cam, pts, KULE, 255, 8)
    for i in range(1, 12):
        u = i / 12; x = a0[0] + (a1[0] - a0[0]) * u; y = a0[1] + (a1[1] - a0[1]) * u + 60
        _line(o, cam, [(x - nx * th / 2, y - ny * th / 2), (x + nx * th / 2, y + ny * th / 2)], (170, 60, 44), 5)
    # korkuluk
    _line(o, cam, [(-300, 1380), (1580, 1380)], KOYU, 14); _line(o, cam, [(-300, 1380), (1580, 1380)], KULE, 8)
    for x in range(-260, 1580, 120): _line(o, cam, [(x, 1380), (x, 1500)], KOYU, 8)
    kisi(o, cam, 'emre', 'saskin', 380, 1510, 400, t)
    return pts


def vinc(o, cam, t, bukul=0.0, kaldir=0.0, emre=None):
    """Vinç dev çelik çubuğu kaldırmaya çalışır; bukul 0-1 kolun eğilmesi."""
    ZY = 1480
    _poly(o, cam, [(-300, -300), (1580, -300), (1580, ZY), (-300, ZY)], GOK, 255, 0)
    _poly(o, cam, [(-300, ZY), (1580, ZY), (1580, 2300), (-300, 2300)], (200, 186, 150), 255, 0)
    _line(o, cam, [(-300, ZY), (1580, ZY)], KOYU, 6)
    # kule
    _poly(o, cam, [(140, ZY), (220, ZY), (220, 520), (140, 520)], SARI, 255, 6)
    for y in range(560, ZY, 80):
        _line(o, cam, [(140, y), (220, y + 80)], KOYU, 4); _line(o, cam, [(220, y), (140, y + 80)], KOYU, 4)
    # kol: kökü (180, 540), ucu bukul ile aşağı iner
    ux, uy = 1120, 540 + 520 * bukul
    mx, my = 650, 540 + 180 * bukul
    _line(o, cam, [(180, 540), (mx, my), (ux, uy)], KOYU, 44)
    _line(o, cam, [(180, 540), (mx, my), (ux, uy)], SARI, 30)
    _poly(o, cam, [(60, 500), (180, 500), (180, 590), (60, 590)], CELIK2, 255, 6)
    # çubuk
    cy = ZY - 110 - 90 * kaldir
    _line(o, cam, [(ux, uy), (ux, cy - 110)], KOYU, 6)
    _poly(o, cam, [(-200, cy - 110), (1480, cy - 110), (1480, cy + 110), (-200, cy + 110)], CELIK, 255, 8)
    _poly(o, cam, [(-200, cy - 90), (1480, cy - 90), (1480, cy - 60), (-200, cy - 60)], (196, 200, 214), 255, 0)
    if emre: kisi(o, cam, 'emre', emre, 300, ZY + 420, 380, t)
    return cy


def cubuk_kir(o, cam, t, cy, kir=0.0, catlak=0.0):
    """Çubukta çatlak belirir (catlak), sonra ikiye ayrılır (kir)."""
    ZY = 1480
    _poly(o, cam, [(-300, -300), (1580, -300), (1580, ZY), (-300, ZY)], GOK, 255, 0)
    _poly(o, cam, [(-300, ZY), (1580, ZY), (1580, 2300), (-300, 2300)], (200, 186, 150), 255, 0)
    _line(o, cam, [(-300, ZY), (1580, ZY)], KOYU, 6)
    d = 70 * kir; a = .25 * kir
    for s in (-1, 1):
        x0 = 640 + s * d
        cxp = 640 + s * (d + 840)
        yy = lambda x: cy + abs(x - 640) * math.sin(a) * 1.0
        pts = [(x0, cy - 110), (cxp, yy(cxp) - 110), (cxp, yy(cxp) + 110), (x0, cy + 110)]
        _poly(o, cam, pts, CELIK, 255, 8)
    if catlak > 0 and kir < .05:
        zz = [(640, cy - 110), (620, cy - 60), (660, cy - 20), (625, cy + 30), (655, cy + 80), (640, cy + 110)]
        n = max(2, int(len(zz) * catlak)); _line(o, cam, zz[:n], KIRMIZI, 10)


def demet(o, cam, t, kir1=0.0, bas2=0.0):
    """Solda tek çubuk (kir1 ile kırılır), sağda demet (bas2 ile zorlanır ama kırılmaz)."""
    _poly(o, cam, [(-300, -300), (1580, -300), (1580, 2300), (-300, 2300)], (250, 246, 236), 255, 0)
    cx, cy = 360, 1050; a = .9 * kir1
    for s in (-1, 1):
        ang = s * a
        p0 = (cx + s * 8, cy); p1 = (cx + s * 8 + s * 220 * math.cos(ang), cy + 220 * math.sin(a))
        _line(o, cam, [p0, p1], KOYU, 34); _line(o, cam, [p0, p1], AHSAP, 22)
    if kir1 > .5:
        for i in range(5):
            aa = i * 1.2; _line(o, cam, [(cx + 30 * math.cos(aa), cy + 30 * math.sin(aa)), (cx + 70 * math.cos(aa), cy + 70 * math.sin(aa))], KIRMIZI, 6)
    bx, by = 900, 1050; e = 40 * bas2
    for j in range(7):
        oy = (j - 3) * 22
        pts = [(bx - 220, by + oy), (bx, by + oy + e), (bx + 220, by + oy)]
        _line(o, cam, pts, KOYU, 30); _line(o, cam, pts, AHSAP, 18)
    for xx in (bx - 110, bx + 110): _line(o, cam, [(xx, by - 80), (xx, by + 80 + e * .5)], KIRMIZI, 14)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    PL = []
    yuk = lambda t, t0, t1: ease(min(1, max(0, (t - t0) / max(t1 - t0, .1))))
    CX, CY = 640, 1010

    # 0) KANCA: halatın kesiti, içi tel dolu; önce tek parça gibi görünür, hemen tellere ayrılır
    PL.append(Plan(c[0], c[1], BOS, [(0, CX, CY - 60, 1.0), (1.5, CX, CY - 80, 1.06), (c[1], CX, CY - 80, 1.06)],
        efektler=[lambda o, t, cam: kesit(o, cam, CX, CY, dolu=1 - yuk(t, .35, .9), t=t),
                  lambda o, t, cam: ef_etiket(o, t, 1.5, c[1] + .1, (CX, CY - 310), 'binlerce tel', cam, KOYU, 58)]))

    # 1) Köprüdesin: geniş plan, sonra Emre'nin yanındaki halata yaklaş
    t_yk = W('boyunun') - .1
    PL.append(Plan(c[1], c[2], BOS, [(c[1], 640, 1000, 1.0), (t_yk - .01, 640, 1020, 1.05), (t_yk, 640, 1150, 1.0), (c[2], 640, 1150, 1.05)],
        efektler=[lambda o, t, cam: kopru(o, cam, t, emre='dur', kalin=0) if t < t_yk else yakin(o, cam, t),
                  lambda o, t, cam: ok(o, cam, (900, 1060), (900, 1260), SARI, 12, yuk(t, t_yk + .3, t_yk + .5)) if t >= t_yk else None,
                  lambda o, t, cam: ef_etiket(o, t, t_yk + .4, c[2] + .1, (900, 960), '92 cm', cam, KOYU, 56)]))

    # 2) KOMİK AN 1: tek parça çelik çubuğu kaldırmaya çalışan vinç eğilir
    t_k = W('kaldırman') - .3
    PL.append(Plan(c[2], c[3], BOS, [(c[2], 640, 1000, 1.0), (c[3], 640, 1040, 1.06)],
        efektler=[lambda o, t, cam: vinc(o, cam, t, bukul=.9 * yuk(t, t_k, t_k + .8), kaldir=.15 * math.sin(min(1, yuk(t, t_k - .3, t_k + .4)) * math.pi),
                                          emre='irkil' if t > t_k + .6 else 'saskin'),
                  lambda o, t, cam: ef_etiket(o, t, W('binlerce') - .1, c[3] + .1, (760, 1000), 'binlerce ton', cam, KIRMIZI, 60)]))

    # 3) KOMİK AN 2: çatlak belirir, çubuk ikiye kopar
    t_c, t_kp = W('çatlak') - .2, W('kopardı') - .3
    PL.append(Plan(c[3], c[4], BOS, [(c[3], 640, 1100, 1.15), (c[4], 640, 1130, 1.3)],
        efektler=[lambda o, t, cam: cubuk_kir(o, cam, t, 1120, kir=yuk(t, t_kp, t_kp + .35), catlak=yuk(t, t_c, t_c + .4)),
                  lambda o, t, cam: ef_etiket(o, t, t_c + .3, c[4] + .1, (640, 850), 'tek çatlak', cam, KIRMIZI, 60)]))

    # 4) İşin sırrı: kesit, tek tel sarı, 5 mm
    PL.append(Plan(c[4], c[5], BOS, [(c[4], CX, CY - 80, 1.0), (c[5], CX + 40, CY - 20, 1.5)],
        efektler=[lambda o, t, cam: kesit(o, cam, CX, CY, tek=70 if t > W('ince') - .2 else None, t=t),
                  lambda o, t, cam: ef_etiket(o, t, W('beş') - .1, c[5] + .1, (CX + 80, CY - 90), '5 mm', cam, (200, 150, 20), 50)]))

    # 5) Tekerlek tek teli karşıya taşır, geri döner
    t5a, t5b = c[5] + .3, W('geri') - .1
    def tx5(t):
        if t < t5b: return -100 + 1480 * yuk(t, t5a, t5b)
        return 1380 - 900 * yuk(t, t5b, c[6])
    PL.append(Plan(c[5], c[6], BOS, [(c[5], 640, 1000, 1.0), (c[6], 640, 980, 1.04)],
        efektler=[lambda o, t, cam: kopru(o, cam, t, tel=yuk(t, t5a, t5a + .4), teker=tx5(t)),
                  lambda o, t, cam: ef_etiket(o, t, W('tekerlek') - .1, c[6] + .1, (640, 480), 'tekerlek: tek tel', cam, KOYU, 56)]))

    # 6) Aylarca: tekerlek hızla gidip gelir, halat kalınlaşır
    def tx6(t):
        u = (t - c[6]) * 1.3; f = u - math.floor(u)
        return -100 + 1480 * (f * 2 if f < .5 else 2 - f * 2)
    PL.append(Plan(c[6], c[7], BOS, [(c[6], 640, 980, 1.04), (c[7], 640, 980, 1.0)],
        efektler=[lambda o, t, cam: kopru(o, cam, t, tel=1, teker=tx6(t), kalin=14 * yuk(t, c[6], c[7])),
                  lambda o, t, cam: ef_etiket(o, t, W('aylarca') - .1, c[7] + .1, (640, 480), '6 ay', cam, (200, 150, 20), 66)]))

    # 7) Golden Gate: tel sayacı
    t7 = W('halatında') - .2
    def ef7(o, t, cam):
        u = yuk(t, c[7], W('var') - .2)
        kesit(o, cam, CX, 620, say=max(.03, u), t=t)
        n = int(27572 * u); ef_etiket(o, t, c[7] + .1, c[8] + .1, (CX, 330), f'{n:,}'.replace(',', '.') + ' tel', cam, KOYU, 66)
    PL.append(Plan(c[7], c[8], BOS, [(c[7], CX, 900, 1.0), (c[8], CX, 880, 1.03)], efektler=[ef7]))

    # 8) Biri koparsa: kırmızı tel, komşular sarı parlar
    t8, t8b = W('koparsa') - .2, W('komşu') - .2
    PL.append(Plan(c[8], c[9], BOS, [(c[8], CX, CY - 80, 1.0), (c[9], CX + 20, CY - 30, 1.5)],
        efektler=[lambda o, t, cam: kesit(o, cam, CX, CY, kirik=90 if t > t8 else None, vurgu=yuk(t, t8b, t8b + .2), t=t),
                  lambda o, t, cam: ef_etiket(o, t, t8b + .2, c[9] + .1, (CX, CY - 290), 'yükü paylaşırlar', cam, (200, 150, 20), 44)]))

    # 9) Tıpkı: tek çubuk kırılır, demet direnir
    t9a, t9b = W('kolay') - .3, W('zor') - .3
    PL.append(Plan(c[9], c[10], BOS, [(c[9], 640, 1050, 1.0), (c[10], 640, 1050, 1.05)],
        efektler=[lambda o, t, cam: demet(o, cam, t, kir1=yuk(t, t9a, t9a + .25), bas2=math.sin(min(1, yuk(t, t9b, t9b + .8)) * math.pi)),
                  lambda o, t, cam: kisi(o, cam, 'emre', 'kasin', 640, 1890, 380, t),
                  lambda o, t, cam: ef_etiket(o, t, t9a + .2, c[10] + .1, (360, 820), 'tek: çat!', cam, KIRMIZI, 56),
                  lambda o, t, cam: ef_etiket(o, t, t9b + .2, c[10] + .1, (900, 820), 'demet: sağlam', cam, YESIL, 56)]))

    # 10) DÖNGÜ: kanca kadrajı, teller sarı parlar ("el ele")
    t10 = W('ele') - .4
    PL.append(Plan(c[10], son, BOS, [(c[10], CX, CY - 60, 1.0), (c[10] + 1.5, CX, CY - 80, 1.06), (son, CX, CY - 80, 1.06)],
        efektler=[lambda o, t, cam: kesit(o, cam, CX, CY, t=t, vurgu=0),
                  lambda o, t, cam: ef_etiket(o, t, c[10] + .6, t10, (CX, CY - 310), 'binlerce tel', cam, KOYU, 58),
                  lambda o, t, cam: ef_etiket(o, t, t10, son + 1, (CX, CY - 310), 'el ele', cam, (200, 150, 20), 66)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:11]]
    cues.append({'t': round(t_kp + .2, 3), 'type': 'boom'})
    cues.append({'t': round(t9a + .2, 3), 'type': 'boom'})
    return {
        'planlar': PL,
        'sure': son,
        'kapak': {'ust': 'köprünün kalın', 'dev': 'halatı', 'alt': 'aslında tek parça değil', 'until': 1.5, 'y': .15},
        'sarsinti': [(t_kp + .2, 10), (t9a + .2, 6)],
        'kartlar': [(W('Golden') + .1, c[8] - .1, 'Kaynak: Golden Gate resmî verisi', 'her halatta 27.572 tel, 92 cm', .55)],
        'altyazi_y': .71,
        'cues': cues,
    }
