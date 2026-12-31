# Karanlık odaya girince gözün neden bir süre görmez? (31 Aralık 2026, 19:00) : çizgi stili, kalıp A, göz ve görme.
# Zeminler kadrodan: yatak-odasi-gece, kapi-ahsap, goz-retina, beyaz; kişi: emre (saskin, dur, kasin, irkil).
# Karanlık, koni ve çubuk hücreler, rodopsin, ışık, dolum çubuğu ve telefon kodla çizilir. Tavsiye yok, marka yok.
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
ODA, KAPI, RETINA, BOS = 'yatak-odasi-gece.png', 'kapi-ahsap.png', 'goz-retina.png', 'beyaz.png'
MOR, MOR2, SOLUK, KARA = (150, 70, 170), (110, 50, 130), (236, 220, 236), (8, 8, 18)


def ok(o, cam, p0, p1, renk, kal=16, A=1.0):
    if A <= .01: return
    x0, y0 = p0; x1, y1 = p1; a = math.atan2(y1 - y0, x1 - x0); L = 2.4 * kal
    uc = [(x1, y1), (x1 - L * math.cos(a - .5), y1 - L * math.sin(a - .5)), (x1 - L * math.cos(a + .5), y1 - L * math.sin(a + .5))]
    _line(o, cam, [p0, p1], KOYU, kal + 10, int(255 * A)); _line(o, cam, [p0, p1], renk, kal, int(255 * A))
    _poly(o, cam, uc, renk, int(255 * A), 5)


def karanlik(o, a):
    """Ekranın tamamını a (0-1) kadar karartır."""
    if a <= .01: return
    m = np.full(o.shape[:2], 255, np.uint8); _harman(o, m, KARA, int(255 * min(1, a)))


def hucreler(o, cam, t, boya=1.0, koni_renk=1.0, isik=0.0, susar=0.0, A=255, y0=560, y1=1180):
    """Retina şeridi: dönüşümlü çubuk (uzun, mor diskli) ve koni (kısa, renkli uçlu) hücreler.
    boya 0-1 çubuklardaki rodopsin miktarı, koni_renk 0-1 koni renginin canlılığı, isik üstten gelen parlak ışık."""
    _poly(o, cam, [(-200, y1), (1480, y1), (1480, y1 + 220), (-200, y1 + 220)], (226, 120, 110), A, 6)
    renkler = [KIRMIZI, YESIL, MAVI]
    k = 0
    for i in range(9):
        x = 150 + i * 122
        if i % 2 == 0:   # çubuk
            _poly(o, cam, [(x - 34, y0), (x + 34, y0), (x + 34, y1), (x - 34, y1)], (240, 226, 214), A, 6)
            for j in range(9):
                yy = y0 + 30 + j * 44
                rk = tuple(int(SOLUK[c] + (MOR[c] - SOLUK[c]) * boya) for c in range(3))
                _poly(o, cam, [(x - 26, yy), (x + 26, yy), (x + 26, yy + 28), (x - 26, yy + 28)], rk, A, 3)
            if susar > 0:
                _line(o, cam, [(x - 16, y0 - 60), (x + 16, y0 - 60), (x - 16, y0 - 30), (x + 16, y0 - 30)], KOYU, 7, int(A * susar))
        else:            # koni
            yk = y0 + 200
            r = renkler[k % 3]; k += 1
            g = tuple(int(150 + (r[c] - 150) * koni_renk) for c in range(3))
            _poly(o, cam, [(x - 38, y1), (x + 38, y1), (x + 38, yk + 120), (x, yk), (x - 38, yk + 120)], g, A, 6)
    if isik > 0:
        for i in range(7):
            x = 120 + i * 170 + 20 * math.sin(t * 3 + i)
            _poly(o, cam, [(x - 30, -100), (x + 30, -100), (x + 60, y0 - 20), (x - 60, y0 - 20)], SARI, int(A * .55 * isik), 0)


def dolum(o, cam, x, y, w, u, renk=MOR, A=255):
    _poly(o, cam, [(x, y), (x + w, y), (x + w, y + 70), (x, y + 70)], BEYAZ, A, 6)
    if u > .01: _poly(o, cam, [(x + 8, y + 8), (x + 8 + (w - 16) * u, y + 8), (x + 8 + (w - 16) * u, y + 62), (x + 8, y + 62)], renk, A, 0)


def telefon(o, cam, x, y, u, t, acik=0.0):
    _poly(o, cam, [(x - 190, y - 360), (x + 190, y - 360), (x + 190, y + 360), (x - 190, y + 360)], (40, 40, 54), 255, 8)
    sc = (int(20 + 200 * acik), int(24 + 200 * acik), int(40 + 190 * acik))
    _poly(o, cam, [(x - 160, y - 320), (x + 160, y - 320), (x + 160, y + 300), (x - 160, y + 300)], sc, 255, 0)
    # pil simgesi
    _poly(o, cam, [(x - 80, y - 60), (x + 70, y - 60), (x + 70, y + 60), (x - 80, y + 60)], (40, 40, 54), 255, 8)
    _poly(o, cam, [(x + 70, y - 22), (x + 92, y - 22), (x + 92, y + 22), (x + 70, y + 22)], GRI, 255, 5)
    if u > .01: _poly(o, cam, [(x - 70, y - 50), (x - 70 + 130 * u, y - 50), (x - 70 + 130 * u, y + 50), (x - 70, y + 50)], YESIL if u > .3 else KIRMIZI, 255, 0)
    # kablo ve fiş
    _line(o, cam, [(x, y + 360), (x, y + 470), (x + 300, y + 560), (x + 320, y + 720)], KOYU, 16)
    _poly(o, cam, [(x + 270, y + 700), (x + 370, y + 700), (x + 370, y + 790), (x + 270, y + 790)], BEYAZ, 255, 6)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    PL = []
    yuk = lambda t, t0, t1: ease(min(1, max(0, (t - t0) / max(t1 - t0, .1))))
    EX, EY, EH = 1250, 1960, 1150

    def oda(o, t, cam, kar, poz='saskin', emre=True):
        karanlik(o, kar)
        if emre: kisi(o, cam, 'emre', poz, EX, EY, EH, t, kar=min(.88, kar * .95))

    # 0) KANCA: lamba sönük, oda simsiyah; Emre'nin silueti zor seçiliyor
    PL.append(Plan(c[0], c[1], ODA, [(0, 1020, 1000, 1.14), (1.5, 1020, 980, 1.0), (c[1], 1020, 980, 1.0)],
        efektler=[lambda o, t, cam: oda(o, t, cam, .25 + .67 * yuk(t, .15, .45))]))

    # 1) Lamba açık, söndürünce karanlık
    t_so = W('söndürüyorsun') - .1
    PL.append(Plan(c[1], c[2], ODA, [(c[1], 700, 900, 1.25), (c[2], 820, 940, 1.15)],
        efektler=[lambda o, t, cam: oda(o, t, cam, .92 * yuk(t, t_so + .3, t_so + .5), 'dur'),
                  lambda o, t, cam: ef_etiket(o, t, W('simsiyah') - .1, c[2] + .1, (900, 520), 'simsiyah', cam, KOYU, 60)]))

    # 2) Üç vuruş: kapı, eşyalar, halının deseni (karanlık her vuruşta biraz açılır)
    t_k, t_e, t_h = W('kapıyı') - .1, W('eşyaları') - .1, W('desenini') - .3
    def ef2(o, t, cam):
        if t < t_e:   # kapı yakın plan, çok karanlık
            karanlik(o, .78)
        else:
            oda(o, t, cam, .62 - .32 * yuk(t, t_h - .5, t_h + .2), 'kasin', emre=t < t_h - .3)
    PL.append(Plan(c[2], t_e, KAPI, [(c[2], 760, 900, 1.25), (t_e - .01, 760, 900, 1.3)],
        efektler=[ef2, lambda o, t, cam: ef_etiket(o, t, t_k + .1, t_e, (760, 1080), 'kapı', cam, KOYU, 60)]))
    PL.append(Plan(t_e, t_h - .3, ODA, [(t_e, 1300, 1000, 1.0), (t_h - .3, 1300, 1000, 1.05)],
        efektler=[ef2, lambda o, t, cam: ef_etiket(o, t, t_e + .1, t_h, (1500, 520), 'eşyalar', cam, KOYU, 60)]))
    PL.append(Plan(t_h - .3, c[3], ODA, [(t_h - .3, 760, 1720, 1.6), (c[3], 760, 1720, 1.7)],
        efektler=[ef2, lambda o, t, cam: ef_etiket(o, t, t_h + .1, c[3] + .1, (760, 1790), 'yarım saat sonra: halı', cam, MOR2, 48)]))

    # 3) Gözün arkası: retina ve iki tür hücre
    PL.append(Plan(c[3], c[4], RETINA, [(c[3], 1700, 900, 1.0), (c[4], 2250, 760, 1.55)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('iki') - .1, c[4] + .1, (2250, 380), 'iki tür hücre', cam, KOYU, 50)]))

    # 4) Koni: renkler; loşta solar
    t_lo = W('loşta') - .2
    PL.append(Plan(c[4], c[5], BOS, [(c[4], 640, 1000, 1.0), (c[5], 640, 1040, 1.06)],
        efektler=[lambda o, t, cam: hucreler(o, cam, t, koni_renk=1 - .85 * yuk(t, t_lo, t_lo + .4)),
                  lambda o, t, cam: karanlik(o, .45 * yuk(t, t_lo, t_lo + .4)),
                  lambda o, t, cam: ef_etiket(o, t, W('koni') - .1, c[5] + .1, (640, 400), 'koni: renkler', cam, MAVI, 56)]))

    # 5) Çubuk: loş ışık uzmanı, rodopsin boyası
    t_ro = W('rodopsin') - .2
    PL.append(Plan(c[5], c[6], BOS, [(c[5], 640, 1000, 1.0), (c[6], 520, 1000, 1.35)],
        efektler=[lambda o, t, cam: hucreler(o, cam, t, koni_renk=.15),
                  lambda o, t, cam: ef_etiket(o, t, W('çubuk') - .1, c[6] + .1, (640, 400), 'çubuk: loş ışık', cam, MOR2, 56),
                  lambda o, t, cam: ef_etiket(o, t, t_ro + .1, c[6] + .1, (520, 1560), 'rodopsin', cam, MOR, 56)]))

    # 6) Parlak ışık boyayı ağartır, çubuklar susar
    t_ag = W('ağartır') - .4
    PL.append(Plan(c[6], c[7], BOS, [(c[6], 640, 1000, 1.0), (c[7], 640, 1000, 1.04)],
        efektler=[lambda o, t, cam: hucreler(o, cam, t, boya=1 - yuk(t, t_ag, t_ag + .6), isik=yuk(t, c[6], c[6] + .3), susar=yuk(t, W('susar') - .1, W('susar') + .1)),
                  lambda o, t, cam: ef_etiket(o, t, t_ag + .4, c[7] + .1, (640, 1560), 'ağardı', cam, KOYU, 60)]))

    # 7) Işık sönünce boya yeniden dolar: yaklaşık yarım saat
    t_ya = W('yapılır') - .3
    def ef7(o, t, cam):
        u = .05 + .95 * yuk(t, t_ya, c[8] - .2)
        hucreler(o, cam, t, boya=u, koni_renk=.15)
        dolum(o, cam, 240, 330, 800, u)
    PL.append(Plan(c[7], c[8], BOS, [(c[7], 640, 1000, 1.0), (c[8], 640, 980, 1.06)],
        efektler=[lambda o, t, cam: karanlik(o, .35), ef7,
                  lambda o, t, cam: ef_etiket(o, t, W('yarım', 2) - .1, c[8] + .1, (640, 260), 'yaklaşık 30 dakika', cam, MOR2, 54)]))

    # 8) Tıpkı şarjı biten telefon: prize takınca hemen açılmaz
    t_pr = W('prize') - .2
    PL.append(Plan(c[8], c[9], BOS, [(c[8], 640, 960, 1.0), (c[9], 640, 940, 1.08)],
        efektler=[lambda o, t, cam: telefon(o, cam, 640, 860, .02 + .25 * yuk(t, t_pr, c[9]), t),
                  lambda o, t, cam: ef_etiket(o, t, W('açılmaz') - .2, c[9] + .1, (640, 300), 'hemen açılmaz', cam, KIRMIZI, 56)]))

    # 9) KOMİK AN: tam dolmuşken bir an parlak ışık, boya yeniden ağarır
    t_pa = W('parlak', 2) - .2
    def ef9(o, t, cam):
        u = 1 - yuk(t, t_pa + .15, t_pa + .45)
        hucreler(o, cam, t, boya=u, koni_renk=.15, isik=_fade(t, t_pa, t_pa + .6, .1))
        dolum(o, cam, 240, 330, 800, max(.03, u))
    PL.append(Plan(c[9], c[10], BOS, [(c[9], 640, 1000, 1.0), (c[10], 640, 1000, 1.05)],
        efektler=[lambda o, t, cam: karanlik(o, .35 * (1 - _fade(t, t_pa, t_pa + .6, .1))), ef9,
                  lambda o, t, cam: ef_etiket(o, t, W('dolduğunda') - .2, c[10] + .1, (640, 240), 'tam dolu', cam, MOR2, 54),
                  lambda o, t, cam: ef_etiket(o, t, t_pa + .5, c[10] + .1, (640, 1560), 'yeniden ağardı!', cam, KIRMIZI, 58)]))

    # 10) DÖNGÜ: kanca kadrajı, karanlık yavaşça açılır; göz hazırlanıyor
    PL.append(Plan(c[10], son, ODA, [(c[10], 1020, 980, 1.0), (son, 1020, 980, 1.08)],
        efektler=[lambda o, t, cam: oda(o, t, cam, .9 - .4 * yuk(t, c[10], son), 'dur'),
                  lambda o, t, cam: ef_etiket(o, t, W('hazırlanıyor') - .3, son + 1, (1020, 520), 'göz hazırlanıyor', cam, MOR2, 56)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:11]]
    cues.append({'t': round(t_pa + .1, 3), 'type': 'boom'})
    return {
        'planlar': PL,
        'sure': son,
        'kapak': {'ust': 'ışığı kapatınca', 'dev': 'kör', 'alt': 'gibi oluyorsun, neden?', 'until': 1.5, 'y': .17},
        'sarsinti': [(t_pa + .1, 8)],
        'kartlar': [(W('yaklaşık') + .1, c[8] - .1, 'Kaynak: Purves, Neuroscience (NCBI)', 'çubuklar karanlığa en geç uyar', .5)],
        'altyazi_y': .71,
        'cues': cues,
    }
