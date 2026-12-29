# Gözünü kırpınca dünya neden bir an kararmaz? (29 Aralık 2026, 19:00) : çizgi stili, kalıp A (izleyici dener), göz ve görme.
# Zeminler kadrodan: goz-ten, goz-retina, film-zemin, oturma-odasi, lab-masa, goz-kesit-zemin; kişi: emre (dur, saskin).
# Göz ve kapak, gözlük, ışık lifi, beyin, karanlık top, film şeridi kodla çizilir. Gerçek kişi, marka yok.
import math, os
import numpy as np, cv2
from motor import Plan, _fade, ease
from yardimci import ef_etiket

TEN, RETINA, FILM, ODA, LAB, MAVIZ = 'goz-ten.png', 'goz-retina.png', 'film-zemin.png', 'oturma-odasi.png', 'lab-masa.png', 'goz-kesit-zemin.png'
KOYU, KIRMIZI, MAVI, SARI, TURUNCU, YESIL = (30, 22, 44), (226, 62, 52), (40, 120, 220), (255, 214, 64), (255, 140, 50), (60, 170, 90)
BEYAZ, GECE, DERI = (250, 250, 252), (18, 22, 48), (243, 201, 169)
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




def emre_nokta(px, py, x, y, h):
    """emre/dur.png pikselinin dünyadaki yeri (kisi() ile aynı yerleşim: x orta, y ayak, h boy)."""
    k = h / 1521.0
    return (x - 465 * k / 2 + (px - 252) * k, y - h + (py - 9) * k)


def kirpis(t, anlar, d=.22):
    """Göz kapağının kapalılığı 0-1: anlar listesindeki her saniyede d süren kırpış."""
    u = 0.0
    for a in anlar:
        if a - d / 2 <= t <= a + d / 2: u = max(u, 1 - abs(t - a) / (d / 2))
    return min(1.0, u * 1.4)


def goz(o, cam, x, y, w, kapak=0.0, A=255, bak=0.0):
    """Büyük çizgi göz: (x, y) merkez, w genişlik, kapak 0 açık - 1 kapalı."""
    h = .36 * w
    n = 30
    ust = [(x - w / 2 + w * i / n, y - h * math.sin(math.pi * i / n) * 1.0) for i in range(n + 1)]
    alt = [(x - w / 2 + w * i / n, y + h * .75 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    _poly(o, cam, ust + alt[::-1], BEYAZ, A, 7)
    ix = x + bak * w * .12
    tmp = np.zeros_like(o)
    _circ(tmp, cam, (ix, y - h * .05), w * .23, (122, 82, 50), 255, 6)
    _circ(tmp, cam, (ix, y - h * .05), w * .15, (90, 58, 36), 255)
    _circ(tmp, cam, (ix, y - h * .05), w * .1, (20, 16, 20), 255)
    _circ(tmp, cam, (ix - w * .07, y - h * .25), w * .045, BEYAZ, 255)
    m = np.zeros(o.shape[:2], np.uint8)
    cv2.fillPoly(m, [cam(np.array(ust + alt[::-1], np.float32)).astype(np.int32)], 255, cv2.LINE_AA)
    tmp[:, :, 3] = (tmp[:, :, 3].astype(np.uint16) * m // 255 * A // 255).astype(np.uint8)
    _yapistir(o, tmp, 0, 0)
    _line(o, cam, alt, (150, 90, 70), 8, A)
    kenar = [(px, py + (alt[i][1] - py) * kapak) for i, (px, py) in enumerate(ust)]
    if kapak > 0.02:
        _poly(o, cam, ust + kenar[::-1], (226, 176, 146), A, 0)
        _line(o, cam, ust, (190, 130, 104), 6, A)
    _line(o, cam, kenar, KOYU, 14, A)
    for i in range(4, n - 3, 4):                                   # kirpikler
        px, py = kenar[i]
        dx = (i - n / 2) / n
        _line(o, cam, [(px, py), (px + dx * 60, py - 38 + 30 * kapak)], KOYU, 7, A)


def gozluk(o, cam, x, y, h, A=255):
    """Emre'nin gözlerine ışık geçirmez siyah gözlük (emre/dur pozu)."""
    g1, g2 = emre_nokta(500, 255, x, y, h), emre_nokta(593, 253, x, y, h)
    r = 62 * h / 1521
    for g in (g1, g2): _circ(o, cam, g, r, (24, 24, 30), A, 4)
    _line(o, cam, [g1, g2], (24, 24, 30), 14 * h / 1000, A)
    a, b = emre_nokta(445, 240, x, y, h), emre_nokta(420, 262, x, y, h)
    _line(o, cam, [(g1[0] - r, g1[1]), a, b], (24, 24, 30), 12 * h / 1000, A)


def lif(o, cam, x, y, h, t, parla=1.0):
    """Ağızdan çıkan ışık lifi: masanın sağından gelen ince kablo, ucu parlar."""
    m = emre_nokta(552, 352, x, y, h)
    pts = [(m[0] + 10, m[1]), (m[0] + 120, m[1] + 60), (m[0] + 260, m[1] + 300), (1300, m[1] + 520)]
    _line(o, cam, pts, KOYU, 16, 255); _line(o, cam, pts, (120, 200, 255), 8, 255)
    if parla > 0:
        p = .75 + .25 * math.sin(t * 9)
        for rr, a in ((70, .25), (40, .45), (16, .9)): _circ(o, cam, m, rr * h / 1000, (180, 230, 255), int(255 * a * p * parla))
    return m


def beyin(o, cam, x, y, s, gorme=1.0, t=0.0):
    """Yandan beyin (sola bakar): arkada (sağda) görme bölgesi parlar; gorme 0-1."""
    def elips(cx, cy, rx, ry, n=48): return [(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n)]
    _poly(o, cam, [(x + 60 * s, y + 150 * s), (x + 110 * s, y + 150 * s), (x + 110 * s, y + 330 * s), (x + 70 * s, y + 330 * s)], (226, 140, 140), 255, 6)
    _poly(o, cam, elips(x + 190 * s, y + 170 * s, 120 * s, 75 * s), (222, 128, 138), 255, 6)
    _poly(o, cam, elips(x, y, 340 * s, 230 * s), (244, 166, 172), 255, 8)
    for k, (a0, yy) in enumerate([(-260, -120), (-300, 0), (-240, 110), (-80, -170), (40, -60), (-60, 90)]):
        pts = [(x + (a0 + 30 * i) * s, y + (yy + 22 * math.sin(i * 1.3 + k)) * s) for i in range(8)]
        _line(o, cam, pts, (190, 100, 112), 7, 255)
    if gorme > 0:
        for rr, a in ((150, .3), (95, .5), (60, .9)): _circ(o, cam, (x + 250 * s, y + 20 * s), rr * s, SARI, int(255 * a * gorme))


def film(o, cam, t, x0=360, x1=920):
    """Dikey akan film şeridi: kareler arasında siyah aralar."""
    _poly(o, cam, [(x0, -20), (x1, -20), (x1, 1960), (x0, 1960)], (28, 26, 32), 255, 8)
    off = (t * 700) % 380
    for k in range(-1, 7):
        yy = k * 380 + off - 380
        for sx in (x0 + 22, x1 - 52):
            for j in range(4): _poly(o, cam, [(sx, yy + 30 + 90 * j), (sx + 30, yy + 30 + 90 * j), (sx + 30, yy + 70 + 90 * j), (sx, yy + 70 + 90 * j)], (210, 210, 220), 255, 0)
        fx0, fx1, fy0, fy1 = x0 + 80, x1 - 80, yy + 40, yy + 320
        _poly(o, cam, [(fx0, fy0), (fx1, fy0), (fx1, fy1), (fx0, fy1)], (150, 210, 240), 255, 5)
        _poly(o, cam, [(fx0, fy1 - 90), (fx0 + 160, fy1 - 150), (fx1 - 100, fy1 - 110), (fx1, fy1 - 140), (fx1, fy1), (fx0, fy1)], (110, 180, 90), 255, 4)
        _circ(o, cam, (fx1 - 110 + 6 * k, fy0 + 80), 40, SARI, 255, 4)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    PL = []
    yuk = lambda t, t0, t1: ease(min(1, max(0, (t - t0) / max(t1 - t0, .1))))

    # 0) KANCA: dev göz, "kırp" sözünde kırpar; ekran kararmaz
    k0 = [W('kırp') + .15, W('kararmadı') + .05]
    def ef0(o, t, cam): goz(o, cam, 640, 900, 760, kirpis(t, k0), bak=.2 * math.sin(t * 1.5))
    PL.append(Plan(c[0], c[1], TEN, [(0, 640, 960, 1.12), (1.4, 640, 960, 1.02), (c[1], 640, 960, 1.0)], efektler=[ef0]))

    # 1) Kapak kapanınca ışık kesilir: retina zemininde gelen ışığın önüne kapak iner, göz kararır
    t_ka, t_ke = W('kapandığı') - .2, W('kesilir') - .4
    def ef1(o, t, cam):
        u = yuk(t, t_ka, t_ka + .4)
        if u > 0:
            _poly(o, cam, [(470, 560), (600, 560), (600, 560 + 820 * u), (470, 560 + 820 * u)], (236, 188, 156), 255, 8)
        v = yuk(t, t_ke, t_ke + .4)
        if v > 0: _poly(o, cam, [(600, 200), (2880, 200), (2880, 1720), (600, 1720)], GECE, int(170 * v), 0)
    PL.append(Plan(c[1], c[2], RETINA, [(c[1], 900, 960, 1.0), (c[2], 920, 960, 1.06)],
        efektler=[ef1,
                  lambda o, t, cam: ef_etiket(o, t, t_ka + .3, c[2] + .1, (535, 470), 'kapak', cam, KOYU, 56),
                  lambda o, t, cam: ef_etiket(o, t, t_ke + .3, c[2] + .1, (1050, 420), 'ışık kesildi', cam, GECE, 56)]))

    # 2) Zamanın yüzde 3-8'i kapalı göz: gün çizelgesinde kırpışlar birikir
    t_yu = W('yüzde') - .2
    def ef2(o, t, cam):
        _poly(o, cam, [(140, 620), (1140, 620), (1140, 740), (140, 740)], BEYAZ, 255, 8)
        u = yuk(t, c[2], c[3] - .3)
        rng = np.random.default_rng(7)
        xs = sorted(rng.uniform(150, 1120, 60))
        for i, xx in enumerate(xs):
            if i / 60 < u: _poly(o, cam, [(xx, 626), (xx + 9, 626), (xx + 9, 734), (xx, 734)], GECE, 255, 0)
    PL.append(Plan(c[2], c[3], FILM, [(c[2], 640, 960, 1.0), (c[3], 640, 960, 1.04)],
        efektler=[ef2,
                  lambda o, t, cam: ef_etiket(o, t, c[2] + .2, c[3] + .1, (640, 540), 'uyanık geçen gün', cam, KOYU, 50),
                  lambda o, t, cam: ef_etiket(o, t, t_yu, c[3] + .1, (640, 820), '%3-8 kapalı göz', cam, GECE, 62)]))

    # 3) Her gün dakikalarca karanlık: salonda Emre, oda kırpışlarda kararır
    k3 = [c[3] + .5, c[3] + 1.2, W('karanlıkta') + .1, c[4] - .4]
    def ef3(o, t, cam):
        kisi(o, cam, 'emre', 'dur', 640, 1820, 1000, t)
        u = kirpis(t, k3, .3)
        if u > 0: _poly(o, cam, [(-50, -50), (1330, -50), (1330, 1970), (-50, 1970)], (8, 8, 16), int(240 * u), 0)
    PL.append(Plan(c[3], c[4], ODA, [(c[3], 640, 1100, 1.05), (c[4], 640, 1080, 1.12)],
        efektler=[ef3, lambda o, t, cam: ef_etiket(o, t, W('dakikalarca') - .2, c[4] + .1, (640, 560), 'her gün dakikalarca', cam, GECE, 54)]))

    # 4) Peki neden fark etmiyorsun?: Emre şaşkın
    def ef4(o, t, cam): kisi(o, cam, 'emre', 'saskin', 640, 1820, 1000, t)
    PL.append(Plan(c[4], c[5], ODA, [(c[4], 640, 1000, 1.25), (c[5], 640, 980, 1.35)],
        efektler=[ef4, lambda o, t, cam: ef_etiket(o, t, W('fark') - .2, c[5] + .1, (900, 700), '?', cam, MAVI, 96)]))

    # 5) Komik an: laboratuvarda gönüllü Emre, siyah gözlük ve ağzında ışık lifi
    t_gl, t_li = W('gönüllülerin') - .2, W('fiber') - .3
    EX, EY, EH = 560, 1840, 1050
    def ef5(o, t, cam):
        kisi(o, cam, 'emre', 'dur', EX, EY, EH, t)
        if t > t_gl: gozluk(o, cam, EX, EY, EH, int(255 * yuk(t, t_gl, t_gl + .25)))
        if t > t_li: lif(o, cam, EX, EY, EH, t)
    PL.append(Plan(c[5], c[6], LAB, [(c[5], 640, 1150, 1.05), (c[6], 620, 1000, 1.3)],
        efektler=[ef5,
                  lambda o, t, cam: ef_etiket(o, t, t_gl + .3, c[6] + .1, (560, 560), 'ışık geçirmez gözlük', cam, KOYU, 46),
                  lambda o, t, cam: ef_etiket(o, t, t_li + .3, c[6] + .1, (900, 1180), 'ağızda ışık', cam, MAVI, 50)]))

    # 6) Kırpsa da göze ışık gider: ağızdan gözlere içeriden ışık yolu
    t_de = W('devam') - .4
    def ef6(o, t, cam):
        kisi(o, cam, 'emre', 'dur', EX, EY, EH, t)
        gozluk(o, cam, EX, EY, EH); m = lif(o, cam, EX, EY, EH, t)
        u = yuk(t, c[6] + .2, t_de)
        for g in ((500, 255), (593, 253)):
            e = emre_nokta(*g, EX, EY, EH)
            p = (m[0] + (e[0] - m[0]) * u, m[1] + (e[1] + 20 - m[1]) * u)
            _line(o, cam, [m, p], (255, 236, 140), 12, 220)
            if u >= 1: _circ(o, cam, e, 40, (255, 236, 140), int(150 + 60 * math.sin(t * 8)))
    PL.append(Plan(c[6], c[7], LAB, [(c[6], 560, 1090, 2.0), (c[7], 560, 1090, 2.1)],
        efektler=[ef6, lambda o, t, cam: ef_etiket(o, t, t_de, c[7] + .1, (560, 700), 'ışık içeriden', cam, (200, 150, 20), 52)]))

    # 7) Beyin taramasında her kırpışta görme bölgesi susar
    t_kp = W('kırpışta')
    k7 = [t_kp + .1, t_kp + 1.1, t_kp + 2.1]
    def ef7(o, t, cam):
        k = kirpis(t, k7, .4)
        beyin(o, cam, 720, 640, 1.0, 1 - .9 * k, t)
        goz(o, cam, 225, 620, 180, k)
    PL.append(Plan(c[7], c[8], MAVIZ, [(c[7], 640, 960, 1.0), (c[8], 640, 960, 1.05)],
        efektler=[ef7,
                  lambda o, t, cam: ef_etiket(o, t, W('görme') - .2, c[8] + .1, (860, 360), 'görme bölgesi', cam, (200, 150, 20), 50),
                  lambda o, t, cam: ef_etiket(o, t, W('sustuğu') - .1, c[8] + .1, (700, 1130), 'kırpışta susar', cam, GECE, 52)]))

    # 8) Saklayan göz değil, beyin
    def ef8(o, t, cam):
        beyin(o, cam, 720, 640, 1.0, 1.0, t)
        goz(o, cam, 225, 620, 180, 0)
        if t > W('değil') - .2:
            a = int(255 * yuk(t, W('değil') - .2, W('değil')))
            _line(o, cam, [(120, 540), (280, 700)], KIRMIZI, 22, a); _line(o, cam, [(120, 700), (280, 540)], KIRMIZI, 22, a)
    PL.append(Plan(c[8], c[9], MAVIZ, [(c[8], 640, 960, 1.05), (c[9], 640, 960, 1.1)],
        efektler=[ef8,
                  lambda o, t, cam: ef_etiket(o, t, W('göz') - .2, c[9] + .1, (240, 800), 'göz değil', cam, KIRMIZI, 48),
                  lambda o, t, cam: ef_etiket(o, t, W('beynin') - .2, c[9] + .1, (700, 300), 'beyin', cam, YESIL, 60)]))

    # 9) Kısa karanlık sana ulaşmaz: karanlık top gözden beyne gider, duvara çarpıp söner
    t_ka9, t_ul = W('karanlık') - .3, W('ulaşmaz') - .3
    def ef9(o, t, cam):
        beyin(o, cam, 720, 640, 1.0, 1.0, t)
        goz(o, cam, 225, 620, 180, kirpis(t, [t_ka9]))
        _line(o, cam, [(348, 470), (348, 790)], (120, 220, 255), 18, 255)
        u = yuk(t, t_ka9, t_ul)
        bx = 225 + 90 * u
        a = 1 - yuk(t, t_ul, t_ul + .4)
        if t > t_ka9 and a > 0: _circ(o, cam, (bx, 620), 50, (10, 10, 20), int(255 * a), 5)
    PL.append(Plan(c[9], c[10], MAVIZ, [(c[9], 640, 960, 1.0), (c[10], 620, 960, 1.05)],
        efektler=[ef9,
                  lambda o, t, cam: ef_etiket(o, t, t_ka9 + .2, c[10] + .1, (240, 800), 'karanlık', cam, GECE, 48),
                  lambda o, t, cam: ef_etiket(o, t, t_ul + .2, c[10] + .1, (640, 290), 'ulaşmaz', cam, KIRMIZI, 58)]))

    # 10) Sinemada kareler arasındaki karanlık: akan film şeridi
    def ef10(o, t, cam): film(o, cam, t)
    PL.append(Plan(c[10], c[11], FILM, [(c[10], 640, 960, 1.0), (c[11], 640, 960, 1.06)],
        efektler=[ef10, lambda o, t, cam: ef_etiket(o, t, W('kareler') - .2, c[11] + .1, (640, 300), 'kareler arası karanlık', cam, GECE, 48)]))

    # 11) DÖNGÜ: kanca kadrajı, dev göz yine kırpar
    k11 = [W('kırp', 2) + .15]
    def ef11(o, t, cam): goz(o, cam, 640, 900, 760, kirpis(t, k11), bak=.2 * math.sin(t * 1.5))
    PL.append(Plan(c[11], son, TEN, [(c[11], 640, 960, 1.0), (son, 640, 960, 1.1)],
        efektler=[ef11]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:12]]
    cues.append({'t': round(t_li + .05, 3), 'type': 'shimmer'})
    return {
        'planlar': PL,
        'sure': son,
        'kapak': {'dev': 'kararmadı', 'alt': 'kırpınca dünya neden?', 'until': 1.4, 'y': .15},
        'sarsinti': [],
        'kartlar': [(W('yüzde') + .6, c[4] - .1, 'Kaynak: Rochester Üniversitesi', 'uyanıkken zamanın %3-8\'i kapalı göz', .5),
                    (W('beyin') + .2, c[9] - .1, 'Kaynak: UCL, Current Biology 2005', 'kırpışta görme bölgeleri susar', .5)],
        'altyazi_y': .71,
        'cues': cues,
    }
