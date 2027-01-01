# Başını okşarken karnını neden çeviremezsin? (1 Ocak 2027, 19:00) : çizgi stili, kalıp A (izleyici dener).
# Zemin: oturma-odasi, beyaz (kodla beyin, sinir köprüsü, eldivenli eller, iki oda); kişi: emre (eller, dur, saskin).
# Eller, beyin yarıları, köprüdeki sinyaller, kesik köprü ve iki komşu odası kodla çizilir. Marka yok.
import math, os
import numpy as np, cv2
from motor import Plan, _fade, ease
from yardimci import ef_etiket, ef_donen_yay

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
BOS, ODA = 'beyaz.png', 'oturma-odasi.png'
PEMBE, PEMBE2, SOLR, SAGR = (246, 178, 186), (214, 130, 146), (70, 140, 230), (255, 140, 50)
EX, EY, EH = 640, 1690, 900


def ok(o, cam, p0, p1, renk, kal=16, A=1.0):
    if A <= .01: return
    x0, y0 = p0; x1, y1 = p1; a = math.atan2(y1 - y0, x1 - x0); L = 2.4 * kal
    uc = [(x1, y1), (x1 - L * math.cos(a - .5), y1 - L * math.sin(a - .5)), (x1 - L * math.cos(a + .5), y1 - L * math.sin(a + .5))]
    _line(o, cam, [p0, p1], KOYU, kal + 10, int(255 * A)); _line(o, cam, [p0, p1], renk, kal, int(255 * A))
    _poly(o, cam, uc, renk, int(255 * A), 5)


def eldiven(o, cam, x, y, r=58, renk=BEYAZ, A=255):
    _circ(o, cam, (x, y), r, renk, A, 6)
    _circ(o, cam, (x - r * .85, y - r * .2), r * .36, renk, A, 5)
    for i in (-1, 0, 1): _line(o, cam, [(x + i * r * .3, y - r * .75), (x + i * r * .3, y - r * .35)], KOYU, 4, A)


def hareket(kip, t, faz=0.0):
    """kip: 'pat' (aşağı yukarı), 'daire', 'kaos'. (dx, dy) döndürür."""
    if kip == 'pat': return 0, 34 * abs(math.sin(t * 5.5 + faz))
    if kip == 'daire': return 70 * math.cos(t * 5 + faz), 50 * math.sin(t * 5 + faz)
    return 60 * math.sin(t * 13.1 + faz) + 30 * math.sin(t * 7.3), 50 * math.cos(t * 11.7 + faz * 2)


def emre_eller(o, cam, t, bas='pat', karin='daire', poz='eller', hiz=1.0):
    kisi(o, cam, 'emre', poz, EX, EY, EH, t)
    hx, hy = EX + 10, EY - EH * .93
    bx, by = EX + 10, EY - EH * .55
    dx, dy = hareket(bas, t * hiz)
    eldiven(o, cam, hx + dx, hy - 40 + dy)
    dx, dy = hareket(karin, t * hiz, 1.3)
    eldiven(o, cam, bx + dx, by + dy)
    return (hx, hy), (bx, by)


def beyin(o, cam, t, cx=640, cy=820, kopru=1.0, vurgu=0.0, kesik=0.0, A=255):
    """Üstten beyin: sol yarı (ekran solu) mavi tonlu, sağ yarı turuncu tonlu; ortada sinir köprüsü."""
    for s, renk in ((-1, (190, 210, 246)), (1, (255, 214, 180))):
        m = np.zeros(o.shape[:2], np.uint8)
        q = cam(np.array([[cx + s * 150, cy]], np.float32))[0]; k = _sc(cam)
        cv2.ellipse(m, (int(q[0]), int(q[1])), (int(140 * k), int(250 * k)), 0, 0, 360, 255, -1, cv2.LINE_AA)
        _harman(o, m, renk, A)
        m2 = np.zeros(o.shape[:2], np.uint8)
        cv2.ellipse(m2, (int(q[0]), int(q[1])), (int(140 * k), int(250 * k)), 0, 0, 360, 255, max(2, int(7 * k)), cv2.LINE_AA)
        _harman(o, m2, KOYU, A)
        for j in range(5):   # kıvrımlar
            yy = cy - 180 + j * 90
            _line(o, cam, [(cx + s * 60, yy), (cx + s * 120, yy - 25), (cx + s * 190, yy + 10), (cx + s * 240, yy - 15)], PEMBE2, 6, A)
    if kopru > 0:
        renk = SARI if vurgu > .5 else PEMBE
        if kesik < .5:
            _poly(o, cam, [(cx - 60, cy - 50), (cx + 60, cy - 50), (cx + 60, cy + 50), (cx - 60, cy + 50)], renk, int(A * kopru), 5)
        else:
            for s in (-1, 1): _poly(o, cam, [(cx + s * 60, cy - 50), (cx + s * 18, cy - 50), (cx + s * 18, cy + 50), (cx + s * 60, cy + 50)], renk, int(A * kopru), 5)
            _line(o, cam, [(cx - 40, cy - 90), (cx + 40, cy + 90)], KIRMIZI, 14, A); _line(o, cam, [(cx + 40, cy - 90), (cx - 40, cy + 90)], KIRMIZI, 14, A)


def sinyal(o, cam, t, cx=640, cy=820, A=1.0):
    if A <= .01: return
    for i in range(4):
        u = ((t * 1.4) + i / 4) % 1
        x = cx - 130 + 260 * (u if i % 2 == 0 else 1 - u)
        _circ(o, cam, (x, cy + (i - 1.5) * 20), 14, SARI if i % 2 else BEYAZ, int(255 * A), 4)


def el_ikon(o, cam, x, y, renk, A=255):
    eldiven(o, cam, x, y, 64, renk, A)


def sekil(o, cam, t, t0, t1, cx, cy, tur, renk):
    u = min(1, max(0, (t - t0) / max(t1 - t0, .1)))
    if u <= 0: return
    if tur == 'daire':
        pts = [(cx + 100 * math.cos(a), cy + 100 * math.sin(a)) for a in np.linspace(-math.pi / 2, -math.pi / 2 + 2 * math.pi * u, 40)]
    else:
        P = [(cx - 100, cy - 100), (cx + 100, cy - 100), (cx + 100, cy + 100), (cx - 100, cy + 100), (cx - 100, cy - 100)]
        L = 4 * u; pts = [P[0]]
        for i in range(4):
            if L <= 0: break
            f = min(1, L); pts.append((P[i][0] + (P[i + 1][0] - P[i][0]) * f, P[i][1] + (P[i + 1][1] - P[i][1]) * f)); L -= 1
    _line(o, cam, pts, KOYU, 24); _line(o, cam, pts, renk, 14)
    return pts[-1]


def odalar(o, cam, t, nota_sol=0.0, nota_sag=0.0):
    _poly(o, cam, [(-300, -300), (1580, -300), (1580, 2300), (-300, 2300)], (250, 246, 236), 255, 0)
    for x0, renk in ((60, (214, 228, 246)), (660, (250, 224, 204))):
        _poly(o, cam, [(x0, 700), (x0 + 560, 700), (x0 + 560, 1560), (x0, 1560)], renk, 255, 8)
        _poly(o, cam, [(x0, 1500), (x0 + 560, 1500), (x0 + 560, 1560), (x0, 1560)], (196, 150, 100), 255, 6)
    _poly(o, cam, [(626, 680), (654, 680), (654, 1580), (626, 1580)], (120, 110, 100), 255, 6)
    _poly(o, cam, [(20, 700), (640, 420), (1260, 700)], KULE if False else (214, 92, 70), 255, 8)
    kisi(o, cam, 'emre', 'dur', 900, 1505, 640, t, flip=True)
    kisi(o, cam, 'emre', 'saskin', 360, 1505, 640, t)
    for i in range(5):
        if nota_sol > 0:
            u = ((t * .8) + i / 5) % 1
            x = 420 + 380 * u; y = 900 - 80 * math.sin(u * 6) - 40 * i % 3
            a = int(255 * nota_sol * (1 - abs(u - .5) * 1.6))
            if a > 0:
                _circ(o, cam, (x, y), 18, MAVI, a, 4); _line(o, cam, [(x + 16, y), (x + 16, y - 60)], KOYU, 6, a)
        if nota_sag > 0 and i < 3:
            u = ((t * .9) + i / 3) % 1
            x = 860 + 60 * math.sin(u * 5); y = 920 - 160 * u
            a = int(255 * nota_sag * (1 - u))
            if a > 0:
                _circ(o, cam, (x, y), 15, TURUNCU, a, 4); _line(o, cam, [(x + 13, y), (x + 13, y - 50)], KOYU, 5, a)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    PL = []
    yuk = lambda t, t0, t1: ease(min(1, max(0, (t - t0) / max(t1 - t0, .1))))
    BX, BY = 640, 820

    # 0) KANCA: Emre başını okşuyor, karnını çeviriyor; ikinci saniyede iki el de daireye kayıyor
    PL.append(Plan(c[0], c[1], BOS, [(0, EX, 1100, 1.0), (1.6, EX, 1100, 1.06), (c[1], EX, 1100, 1.06)],
        efektler=[lambda o, t, cam: emre_eller(o, cam, t, 'pat', 'daire'),
                  lambda o, t, cam: ef_donen_yay(o, t, .2, c[1] + .1, (EX + 10, EY - EH * .55), 120, 90, cam)]))

    # 1) Koltuktasın: oda, etiketler
    PL.append(Plan(c[1], c[2], ODA, [(c[1], 640, 1050, 1.0), (c[2], 640, 1050, 1.06)],
        efektler=[lambda o, t, cam: emre_eller(o, cam, t, 'pat', 'daire'),
                  lambda o, t, cam: ef_etiket(o, t, W('pat') - .1, c[2] + .1, (EX + 260, EY - EH * .97), 'pat pat', cam, SOLR, 56),
                  lambda o, t, cam: ef_etiket(o, t, W('daire') - .1, c[2] + .1, (EX + 280, EY - EH * .55), 'daire', cam, SAGR, 56)]))

    # 2) KOMİK AN 1: iki el de daire
    t2 = W('daire', 2) - .1
    PL.append(Plan(c[2], c[3], ODA, [(c[2], 640, 1050, 1.06), (c[3], 640, 1030, 1.12)],
        efektler=[lambda o, t, cam: emre_eller(o, cam, t, 'daire' if t > t2 else 'pat', 'daire'),
                  lambda o, t, cam: ef_etiket(o, t, t2 + .2, c[3] + .1, (EX, 680), 'ikisi de daire!', cam, KIRMIZI, 60)]))

    # 3) KOMİK AN 2: ikisi birden pat pat
    t3 = W('pat', 3) - .2
    PL.append(Plan(c[3], c[4], ODA, [(c[3], 640, 1030, 1.1), (c[4], 640, 1040, 1.15)],
        efektler=[lambda o, t, cam: emre_eller(o, cam, t, 'pat', 'pat' if t > t3 else 'daire'),
                  lambda o, t, cam: ef_etiket(o, t, t3 + .2, c[4] + .1, (EX, 680), 'ikisi de pat pat!', cam, KIRMIZI, 60)]))

    # 4) Hızlandıkça: kaos
    t4 = W('karışır') - .3
    PL.append(Plan(c[4], c[5], ODA, [(c[4], 640, 1040, 1.05), (c[5], 640, 1020, 1.18)],
        efektler=[lambda o, t, cam: emre_eller(o, cam, t, 'kaos', 'kaos', poz='eller', hiz=1.0 + yuk(t, c[4], c[5])),
                  lambda o, t, cam: ef_etiket(o, t, t4 + .1, c[5] + .1, (EX, 680), 'karıştı!', cam, KIRMIZI, 66)]))

    # 5) Peki neden? Emre şaşkın, soru işareti
    PL.append(Plan(c[5], c[6], BOS, [(c[5], EX, 1150, 1.15), (c[6], EX, 1120, 1.3)],
        efektler=[lambda o, t, cam: kisi(o, cam, 'emre', 'saskin', EX, EY, EH, t),
                  lambda o, t, cam: ef_etiket(o, t, c[5] + .1, c[6] + .1, (EX + 220, 860), '?', cam, MAVI, 130)]))

    # 6) Çapraz yönetim: beyin yarıları ve eller
    t6a, t6b = W('sol') - .1, W('sağ', 2) - .1
    def ef6(o, t, cam):
        beyin(o, cam, t, BX, BY, kopru=0)
        a = yuk(t, t6a, t6a + .3); b = yuk(t, t6b, t6b + .3)
        el_ikon(o, cam, 940, 1500, SOLR, int(255 * max(a, .3)))
        el_ikon(o, cam, 340, 1500, SAGR, int(255 * max(b, .3)))
        if a > 0: _line(o, cam, [(BX - 150, BY + 200), (640, 1200), (940, 1430)], SOLR, 12, int(255 * a))
        if b > 0: _line(o, cam, [(BX + 150, BY + 200), (640, 1200), (340, 1430)], SAGR, 12, int(255 * b))
    PL.append(Plan(c[6], c[7], BOS, [(c[6], 640, 1000, 1.0), (c[7], 640, 1000, 1.04)],
        efektler=[ef6,
                  lambda o, t, cam: ef_etiket(o, t, t6a + .1, c[7] + .1, (BX - 150, BY - 300), 'sol yarı', cam, SOLR, 50),
                  lambda o, t, cam: ef_etiket(o, t, t6b + .1, c[7] + .1, (BX + 150, BY - 300), 'sağ yarı', cam, SAGR, 50),
                  lambda o, t, cam: ef_etiket(o, t, t6a + .3, c[7] + .1, (940, 1620), 'sağ el', cam, SOLR, 46),
                  lambda o, t, cam: ef_etiket(o, t, t6b + .3, c[7] + .1, (340, 1620), 'sol el', cam, SAGR, 46)]))

    # 7) Sinir köprüsü: ortada sarı köprü, sinyaller gidip gelir
    t7 = W('köprüsü') - .4
    PL.append(Plan(c[7], c[8], BOS, [(c[7], 640, 1000, 1.0), (c[8], BX, BY + 180, 1.35)],
        efektler=[lambda o, t, cam: beyin(o, cam, t, BX, BY, kopru=yuk(t, t7, t7 + .3), vurgu=1),
                  lambda o, t, cam: sinyal(o, cam, t, BX, BY, yuk(t, W('durmadan') - .2, W('durmadan') + .1)),
                  lambda o, t, cam: ef_etiket(o, t, t7 + .3, c[8] + .1, (BX, BY + 330), 'sinir köprüsü', cam, (200, 150, 20), 56)]))

    # 8) Plan karışır: sol yarıdaki daire planı köprüden sağa geçer
    t8 = W('geçip') - .2
    def ef8(o, t, cam):
        beyin(o, cam, t, BX, BY, kopru=1, vurgu=1)
        u = yuk(t, t8, t8 + .9)
        # sol yarıda daire planı (sabit), sağ yarıda pat planı (ok), geçen kopya
        _circ(o, cam, (BX - 160, BY - 60), 50, BEYAZ, 255, 0); _line(o, cam, [(BX - 160 + 50 * math.cos(a), BY - 60 + 50 * math.sin(a)) for a in np.linspace(0, 5.5, 30)], SOLR, 10)
        if u < 1: ok(o, cam, (BX + 160, BY - 110), (BX + 160, BY + 10), SAGR, 12, 1 - u)
        x = BX - 160 + 320 * u
        _line(o, cam, [(x + 50 * math.cos(a), BY - 60 + 50 * math.sin(a)) for a in np.linspace(0, 5.5, 30)], SOLR if u < 1 else KIRMIZI, 10, int(255 * (u > 0)))
    PL.append(Plan(c[8], c[9], BOS, [(c[8], BX, BY + 180, 1.35), (c[9], BX, BY + 180, 1.4)],
        efektler=[ef8, lambda o, t, cam: ef_etiket(o, t, W('karışır', 2) - .1, c[9] + .1, (BX, BY + 330), 'planlar karışır', cam, KIRMIZI, 56)]))

    # 9) Köprüsü ayrılmış hastalar: köprü kesik, iki el iki şekil
    t9a, t9b = W('ayrılmış') - .3, W('farklı') - .4
    PL.append(Plan(c[9], c[10], BOS, [(c[9], 640, 1000, 1.0), (c[10], 640, 1000, 1.03)],
        efektler=[lambda o, t, cam: beyin(o, cam, t, BX, 560, kopru=1, kesik=1 if t > t9a else 0),
                  lambda o, t, cam: sekil(o, cam, t, t9b, t9b + 1.8, 430, 1560, 'daire', SAGR),
                  lambda o, t, cam: sekil(o, cam, t, t9b, t9b + 1.8, 850, 1560, 'kare', SOLR),
                  lambda o, t, cam: ef_etiket(o, t, t9a + .2, c[10] + .1, (BX, 900), 'köprü ayrılmış', cam, KIRMIZI, 50)]))

    # 10) Tıpkı ince duvarlı iki komşu
    t10a, t10b = W('şarkı') - .2, W('mırıldanır') - .3
    PL.append(Plan(c[10], c[11], BOS, [(c[10], 640, 1000, 1.0), (c[11], 640, 1040, 1.08)],
        efektler=[lambda o, t, cam: odalar(o, cam, t, yuk(t, t10a, t10a + .3), yuk(t, t10b, t10b + .3)),
                  lambda o, t, cam: ef_etiket(o, t, W('ince') - .1, c[11] + .1, (640, 620), 'ince duvar', cam, KOYU, 52)]))

    # 11) DÖNGÜ: kanca kadrajı
    t11 = W('anlaşıyor') - .5
    PL.append(Plan(c[11], son, BOS, [(c[11], EX, 1100, 1.0), (c[11] + 1.6, EX, 1100, 1.06), (son, EX, 1100, 1.06)],
        efektler=[lambda o, t, cam: emre_eller(o, cam, t, 'pat', 'daire'),
                  lambda o, t, cam: ef_donen_yay(o, t, c[11] + .2, son + 1, (EX + 10, EY - EH * .55), 120, 90, cam),
                  lambda o, t, cam: ef_etiket(o, t, t11, son + 1, (EX, 650), 'fazla iyi anlaşıyor', cam, (200, 150, 20), 54)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:12]]
    cues.append({'t': round(t9a + .2, 3), 'type': 'boom'})
    return {
        'planlar': PL,
        'sure': son,
        'kapak': {'ust': 'başını okşarken', 'dev': 'karnını', 'alt': 'çevirebiliyor musun?', 'until': 1.6, 'y': .15},
        'sarsinti': [(t4 + .1, 5)],
        'kartlar': [(W('çizebildi') - .6, c[10] - .1, 'Kaynak: Franz ve ark., 1996', 'Psychological Science', .5)],
        'altyazi_y': .71,
        'cues': cues,
    }
