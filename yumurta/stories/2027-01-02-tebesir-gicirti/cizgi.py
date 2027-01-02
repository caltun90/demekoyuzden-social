# Tebeşirin gıcırtısı neden tüylerini ürpertir? (2 Ocak 2027, 19:00) : çizgi stili, kalıp A (izleyici kendini tanır).
# Zemin: beyaz (kodla sınıf, kara tahta, tebeşir, ses dalgaları, frekans şeridi, kulak kanalı, beyin, hoparlör, deri grafiği); kişi: emre (irkil, kulak-tut, saskin, kasin).
# Tavsiye yok. Marka yok.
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
DUVAR, DUVAR2, TAHTA, TAHTA2, TEB, ZEMIN = (150, 190, 200), (120, 160, 172), (46, 92, 70), (36, 74, 56), (248, 248, 240), (190, 150, 110)
PEMBE, PEMBE2, AMIG, CILT = (244, 170, 180), (214, 130, 146), (230, 50, 50), (240, 196, 160)


def sinif(o, cam, t, yazi=0.0, gicir=0.0):
    """Sınıf: duvar, kara tahta, tebeşirle yazan el; gicir 0-1 kırmızı zikzak ses dalgaları."""
    _poly(o, cam, [(-400, -400), (1700, -400), (1700, 1500), (-400, 1500)], DUVAR, 255, 0)
    _poly(o, cam, [(-400, 1500), (1700, 1500), (1700, 2400), (-400, 2400)], ZEMIN, 255, 0)
    _line(o, cam, [(-400, 1500), (1700, 1500)], KOYU, 6)
    _poly(o, cam, [(70, 360), (1210, 360), (1210, 1100), (70, 1100)], (150, 100, 60), 255, 8)
    _poly(o, cam, [(100, 390), (1180, 390), (1180, 1070), (100, 1070)], TAHTA, 255, 4)
    _poly(o, cam, [(120, 1080), (1160, 1080), (1160, 1110), (120, 1110)], (170, 120, 80), 255, 5)
    # tahtadaki eski yazılar (soluk çizgiler)
    for i, (x0, y0, x1) in enumerate(((160, 470, 520), (160, 560, 430), (160, 650, 600))):
        _line(o, cam, [(x0, y0), (x1, y0)], (120, 150, 130), 10, 200)
    # tebeşir yazısı: dalgalı çizgi, ucu tebeşirde
    n = max(2, int(40 * yazi)); pts = [(620 + i * 12, 820 + 20 * math.sin(i * .7)) for i in range(n)]
    _line(o, cam, pts, TEB, 12)
    ex, ey = pts[-1]
    # el ve tebeşir
    _poly(o, cam, [(ex - 6, ey - 4), (ex + 10, ey - 12), (ex + 60, ey + 60), (ex + 44, ey + 68)], TEB, 255, 4)
    _circ(o, cam, (ex + 75, ey + 90), 46, CILT, 255, 5)
    _poly(o, cam, [(ex + 80, ey + 110), (ex + 130, ey + 80), (ex + 360, ey + 420), (ex + 300, ey + 460)], (120, 90, 160), 255, 6)
    if gicir > 0:
        A = int(255 * min(1, gicir))
        for k in range(3):
            f = (t * 2.2 + k / 3) % 1; r = 60 + 330 * f
            for s in (-1, 1):
                zz = [(ex + s * (r * math.cos(a)), ey + r * math.sin(a) + (14 if j % 2 else -14)) for j, a in enumerate(np.linspace(-1.0, 1.0, 11))]
                _line(o, cam, zz, KIRMIZI, 9, int(A * (1 - f)))


def serit(o, cam, t, hz0=None, hz1=None, A=1.0, goster=0.0):
    """Frekans şeridi: 20 Hz - 20.000 Hz logaritmik; hz0-hz1 bandı kırmızı parlar."""
    X0, X1, Y = 120, 1160, 760
    fx = lambda hz: X0 + (X1 - X0) * (math.log10(hz) - math.log10(20)) / 3
    _poly(o, cam, [(-400, -400), (1700, -400), (1700, 2400), (-400, 2400)], (252, 246, 232), 255, 0)
    # renk şeridi (koyu maviden açığa)
    for i in range(40):
        a = X0 + (X1 - X0) * i / 40; b = X0 + (X1 - X0) * (i + 1) / 40
        r = (60 + 4 * i, 110 + 2 * i, 200 - 2 * i)
        _poly(o, cam, [(a, Y - 90), (b, Y - 90), (b, Y + 90), (a, Y + 90)], r, 255, 0)
    _poly(o, cam, [(X0, Y - 90), (X1, Y - 90), (X1, Y + 90), (X0, Y + 90)], (0, 0, 0), 0, 6)
    for hz, ad in ((20, '20'), (200, '200'), (2000, '2 bin'), (20000, '20 bin')):
        x = fx(hz); _line(o, cam, [(x, Y + 90), (x, Y + 130)], KOYU, 6)
    if hz0 and goster > 0:
        a, b = fx(hz0), fx(hz1); A2 = int(255 * goster)
        _poly(o, cam, [(a, Y - 120), (b, Y - 120), (b, Y + 120), (a, Y + 120)], KIRMIZI, int(150 * goster), 0)
        _poly(o, cam, [(a, Y - 120), (b, Y - 120), (b, Y + 120), (a, Y + 120)], (0, 0, 0), 0, 8)
        _line(o, cam, [(a, Y - 120), (b, Y - 120), (b, Y + 120), (a, Y + 120), (a, Y - 120)], KOYU, 10, A2)
    # ses dalgası: şerit üstünde gezinen sinüs (soldan düşük frekans, sağa sıklaşır)
    pts = []
    for i in range(200):
        x = X0 + (X1 - X0) * i / 199
        fr = 2 + 40 * (i / 199) ** 2
        pts.append((x, Y - 300 + 60 * math.sin(fr * i / 199 * 6 + t * 6)))
    _line(o, cam, pts, MAVI, 8)
    return fx


def kanal(o, cam, t, buyut=1.0, vurgu=0.0):
    """Kulak kanalı kesiti: solda kulak kepçesi ağzı, sağa uzanan boru, sonda zar; dalga içeri girerken büyür."""
    _poly(o, cam, [(-400, -400), (1700, -400), (1700, 2400), (-400, 2400)], CILT, 255, 0)
    _poly(o, cam, [(-400, 700), (240, 700), (1060, 860), (1060, 1060), (240, 1220), (-400, 1220)], (120, 60, 60), 255, 8)
    _poly(o, cam, [(-400, 760), (260, 760), (1040, 900), (1040, 1020), (260, 1160), (-400, 1160)], (250, 226, 210), 255, 0)
    _poly(o, cam, [(1040, 860), (1090, 860), (1090, 1060), (1040, 1060)], (200, 120, 120), 255, 6)   # kulak zarı
    if vurgu > 0:
        _poly(o, cam, [(260, 760), (1040, 900), (1040, 1020), (260, 1160)], SARI, int(90 * vurgu), 0)
    for k in range(4):
        f = (t * .9 + k / 4) % 1; x = -100 + 1120 * f
        amp = 30 + 90 * buyut * f
        pts = [(x + 20 * math.sin(a * 3), 960 + amp * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 12)]
        _line(o, cam, pts, KIRMIZI, 10 + int(8 * f * buyut), int(255 * (1 - .3 * f)))


AMX, AMY, KOX, KOY = 700, 1000, 560, 860


def beyin(o, cam, t, alarm=0.0, sinyal=0.0, kor=0.0):
    """Yandan beyin; amigdala (badem) kırmızı alarm, işitme merkezine sinyal oku."""
    _poly(o, cam, [(-400, -400), (1700, -400), (1700, 2400), (-400, 2400)], (40, 44, 70), 255, 0)
    pts = [(640 + 430 * math.cos(a) * (1 + .08 * math.sin(3 * a)), 880 - 330 * math.sin(a) * (1 if math.sin(a) > 0 else .7)) for a in np.linspace(0, 2 * math.pi, 60)]
    _poly(o, cam, pts, PEMBE, 255, 8)
    for i in range(7):
        a0 = .3 + i * .4
        _line(o, cam, [(640 + 300 * math.cos(a0), 880 - 220 * math.sin(a0)), (640 + 190 * math.cos(a0 + .2), 880 - 120 * math.sin(a0 + .2)), (640 + 250 * math.cos(a0 + .4), 880 - 60 * math.sin(a0 + .4))], PEMBE2, 8)
    _poly(o, cam, [(560, 1080), (640, 1080), (660, 1300), (600, 1300)], PEMBE2, 255, 6)        # beyin sapı
    # işitme merkezi (şakak lobunun üstü)
    _poly(o, cam, [(KOX - 150, KOY - 40), (KOX + 150, KOY - 60), (KOX + 160, KOY + 30), (KOX - 140, KOY + 40)], MAVI, int(120 + 120 * kor), 5)
    # amigdala
    p = 1 + .15 * math.sin(t * 14) * alarm
    _circ(o, cam, (AMX, AMY), 54 * p, AMIG if alarm > 0 else PEMBE2, 255, 6)
    if alarm > 0:
        for k in range(2):
            f = (t * 1.8 + k / 2) % 1
            _circ(o, cam, (AMX, AMY), 60 + 200 * f, KIRMIZI, int(140 * (1 - f) * alarm), 0)
    if sinyal > 0:
        u = min(1, sinyal)
        x = AMX + (KOX + 60 - AMX) * u; y = AMY + (KOY + 50 - AMY) * u
        _line(o, cam, [(AMX, AMY), (x, y)], SARI, 16)
        for k in range(3):
            f = (t * 2 + k / 3) % 1 * u
            _circ(o, cam, (AMX + (KOX + 60 - AMX) * f, AMY + (KOY + 50 - AMY) * f), 16, (255, 250, 200), 255)


def hoparlor(o, cam0, t, ac=0.0):
    """Hoparlör ve ses düğmesi; ac 0-1 düğme döner, dalgalar büyür. Gizli el düğmeyi çevirir."""
    cam = lambda P: cam0(np.asarray(P, np.float32) - np.array([0, 260], np.float32))
    _poly(o, cam, [(-400, -400), (1700, -400), (1700, 2400), (-400, 2400)], (252, 240, 220), 255, 0)
    _poly(o, cam, [(300, 560), (760, 560), (760, 1360), (300, 1360)], (70, 60, 80), 255, 8)
    _circ(o, cam, (530, 800), 150 + 8 * ac * math.sin(t * 30), (30, 28, 40), 255, 8)
    _circ(o, cam, (530, 800), 50, (120, 110, 130), 255, 6)
    _circ(o, cam, (530, 1170), 100, (30, 28, 40), 255, 8)
    # düğme
    KX, KY = 530, 1430
    _circ(o, cam, (KX, KY), 60, (200, 200, 210), 255, 6)
    a = math.radians(-220 + 260 * ac)
    _line(o, cam, [(KX, KY), (KX + 50 * math.cos(a), KY + 50 * math.sin(a))], KIRMIZI, 10)
    for k in range(int(1 + 5 * ac)):
        r = 220 + k * 70 + 20 * math.sin(t * 8 + k)
        _line(o, cam, [(530 + r * math.cos(x), 800 + r * math.sin(x)) for x in np.linspace(-.6, .6, 12)], KIRMIZI, 10, int(255 * (1 - k / 7)))
    # gizli el (sağ alttan)
    _circ(o, cam, (KX + 80, KY + 70), 46, CILT, 255, 5)
    _poly(o, cam, [(KX + 100, KY + 90), (KX + 140, KY + 60), (KX + 420, KY + 340), (KX + 370, KY + 380)], (40, 40, 48), 255, 6)


def deney(o, cam, t, u1=0.0, u2=0.0):
    """Solda rahatsızlık çubuğu (müzik denince iner), sağda deri tepkisi grafiği (yine sıçrar)."""
    _poly(o, cam, [(-400, -400), (1700, -400), (1700, 2400), (-400, 2400)], (252, 246, 232), 255, 0)
    # rahatsızlık çubuğu
    _poly(o, cam, [(200, 620), (380, 620), (380, 1260), (200, 1260)], (230, 230, 236), 255, 6)
    h = 600 * (1 - .45 * u1)
    _poly(o, cam, [(206, 1254 - h), (374, 1254 - h), (374, 1254), (206, 1254)], KIRMIZI, 255, 0)
    # nota
    if u1 > 0:
        A = int(255 * min(1, u1 * 2))
        _circ(o, cam, (290, 440), 30, KOYU, A); _line(o, cam, [(318, 440), (318, 330), (360, 350)], KOYU, 10, A)
    # grafik
    _poly(o, cam, [(520, 620), (1120, 620), (1120, 1260), (520, 1260)], BEYAZ, 255, 6)
    n = int(120 * u2) + 2
    pts = []
    for i in range(n):
        x = 540 + 560 * i / 120
        y = 1150 - (260 * math.exp(-((i - 60) / 10) ** 2) if i > 40 else 0) - 8 * math.sin(i * .9)
        pts.append((x, y))
    _line(o, cam, pts, YESIL, 10)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    PL = []
    yuk = lambda t, t0, t1: ease(min(1, max(0, (t - t0) / max(t1 - t0, .1))))

    # 0) KANCA: tahtada gıcırtı, Emre irkilir (ürperme çizgileri)
    PL.append(Plan(c[0], c[1], BOS, [(0, 640, 1050, 1.15), (1.6, 640, 1080, 1.28), (c[1], 640, 1080, 1.3)],
        efektler=[lambda o, t, cam: sinif(o, cam, t, yazi=.5 + .5 * yuk(t, 0, c[1]), gicir=1),
                  lambda o, t, cam: kisi(o, cam, 'emre', 'irkil', 360, 1760, 820, t),
                  lambda o, t, cam: ef_etiket(o, t, 1.6, c[1] + .1, (900, 1240), 'ıııık!', cam, KIRMIZI, 64)]))

    # 1) Sınıf: geniş plan, tebeşir çığlık atar
    t1 = W('çığlık') - .2
    PL.append(Plan(c[1], c[2], BOS, [(c[1], 640, 960, 1.0), (c[2], 700, 900, 1.12)],
        efektler=[lambda o, t, cam: sinif(o, cam, t, yazi=yuk(t, c[1], c[2]), gicir=yuk(t, t1, t1 + .2)),
                  lambda o, t, cam: ef_etiket(o, t, t1 + .2, c[2] + .1, (640, 300), 'gıcııırt', cam, KIRMIZI, 64)]))

    # 2) Emre sırada kulaklarını kapatır (komik an: yüzü buruşuk)
    PL.append(Plan(c[2], c[3], BOS, [(c[2], 640, 1100, 1.1), (c[3], 640, 1120, 1.2)],
        efektler=[lambda o, t, cam: sinif(o, cam, t, yazi=1, gicir=1),
                  lambda o, t, cam: kisi(o, cam, 'emre', 'kulak-tut', 640, 1760, 780, t),
                  lambda o, t, cam: _poly(o, cam, [(300, 1480), (980, 1480), (980, 1540), (300, 1540)], (170, 120, 80), 255, 6),
                  lambda o, t, cam: _poly(o, cam, [(330, 1540), (950, 1540), (950, 1900), (330, 1900)], (150, 104, 70), 255, 6)]))

    # 3-4) Frekans şeridi; bant 2.000-5.000 Hz
    t4 = W('bin') - .3
    PL.append(Plan(c[3], c[4], BOS, [(c[3], 640, 900, 1.0), (c[4], 640, 900, 1.04)],
        efektler=[lambda o, t, cam: serit(o, cam, t),
                  lambda o, t, cam: ef_etiket(o, t, c[3] + .2, c[4] + .1, (240, 960), 'kalın', cam, (40, 120, 200), 50),
                  lambda o, t, cam: ef_etiket(o, t, c[3] + .5, c[4] + .1, (1040, 960), 'ince', cam, (40, 120, 200), 50),
                  lambda o, t, cam: ef_etiket(o, t, c[3] + .2, c[4] + .1, (640, 300), 'sesin perdesi', cam, KOYU, 56)]))
    PL.append(Plan(c[4], c[5], BOS, [(c[4], 640, 900, 1.04), (c[5], 700, 900, 1.1)],
        efektler=[lambda o, t, cam: serit(o, cam, t, 2000, 5000, goster=yuk(t, t4, t4 + .4)),
                  lambda o, t, cam: ef_etiket(o, t, t4 + .3, c[5] + .1, (760, 330), '2.000 - 5.000 Hz', cam, KIRMIZI, 56)]))

    # 5) Kulak kanalı bu aralığı yükseltir
    t5 = W('yükseltiyor') - .3
    PL.append(Plan(c[5], c[6], BOS, [(c[5], 560, 960, 1.0), (c[6], 620, 960, 1.08)],
        efektler=[lambda o, t, cam: kanal(o, cam, t, buyut=.3 + 1.2 * yuk(t, t5, t5 + .5), vurgu=yuk(t, t5, t5 + .3)),
                  lambda o, t, cam: ef_etiket(o, t, c[5] + .3, c[6] + .1, (300, 620), 'kulak kanalı', cam, KOYU, 56),
                  lambda o, t, cam: ef_etiket(o, t, t5 + .2, c[6] + .1, (820, 700), 'biraz büyür', cam, (200, 150, 20), 56)]))

    # 6) Amigdala alarmı
    t6 = W('amigdala') - .2
    PL.append(Plan(c[6], c[7], BOS, [(c[6], 640, 960, 1.0), (c[7], 680, 980, 1.2)],
        efektler=[lambda o, t, cam: beyin(o, cam, t, alarm=yuk(t, t6, t6 + .2)),
                  lambda o, t, cam: ef_etiket(o, t, t6 + .1, c[7] + .1, (640, 440), 'amigdala: alarm', cam, KIRMIZI, 52)]))

    # 7) İşitme merkezine sinyal: "bunu duy!"
    t7 = W('işitme') - .1
    PL.append(Plan(c[7], c[8], BOS, [(c[7], 680, 980, 1.2), (c[8], 640, 940, 1.25)],
        efektler=[lambda o, t, cam: beyin(o, cam, t, alarm=1, sinyal=yuk(t, t7, t7 + .6), kor=yuk(t, t7 + .5, t7 + .8)),
                  lambda o, t, cam: ef_etiket(o, t, t7 + .1, c[8] + .1, (KOX, KOY - 180), 'işitme merkezi', cam, (40, 120, 200), 48),
                  lambda o, t, cam: ef_etiket(o, t, W('duy') - .1, c[8] + .1, (KOX + 140, KOY - 300), 'bunu duy!', cam, (200, 150, 20), 60)]))

    # 8) Hoparlör: biri sesi gizlice açar
    t8 = W('açmış') - .4
    PL.append(Plan(c[8], c[9], BOS, [(c[8], 640, 1000, 1.0), (c[9], 620, 1000, 1.08)],
        efektler=[lambda o, t, cam: hoparlor(o, cam, t, ac=yuk(t, t8, t8 + .6))]))

    # 9) Deney: müzik denince rahatsızlık iner, deri tepkisi yine sıçrar
    t9a, t9b = W('müzik') - .2, W('derileri') - .4
    PL.append(Plan(c[9], c[10], BOS, [(c[9], 640, 950, 1.0), (c[10], 640, 950, 1.04)],
        efektler=[lambda o, t, cam: deney(o, cam, t, u1=yuk(t, t9a, t9a + .8), u2=yuk(t, t9b - .6, t9b + .6)),
                  lambda o, t, cam: ef_etiket(o, t, c[9] + .2, c[10] + .1, (290, 560), 'rahatsızlık', cam, KIRMIZI, 44),
                  lambda o, t, cam: ef_etiket(o, t, c[9] + .2, c[10] + .1, (820, 560), 'deri tepkisi', cam, YESIL, 44),
                  lambda o, t, cam: ef_etiket(o, t, t9a + .3, c[10] + .1, (290, 250), '"müzik"', cam, KOYU, 50),
                  lambda o, t, cam: ef_etiket(o, t, t9b + .2, c[10] + .1, (820, 760), 'yine sıçradı', cam, (200, 150, 20), 50)]))

    # 10) DÖNGÜ: kanca kadrajı, "ortak alarm"
    t10 = W('alarmı') - .5
    PL.append(Plan(c[10], son, BOS, [(c[10], 640, 1050, 1.15), (c[10] + 1.6, 640, 1080, 1.28), (son, 640, 1080, 1.3)],
        efektler=[lambda o, t, cam: sinif(o, cam, t, yazi=.5 + .5 * yuk(t, c[10], son), gicir=1),
                  lambda o, t, cam: kisi(o, cam, 'emre', 'irkil', 360, 1760, 820, t),
                  lambda o, t, cam: ef_etiket(o, t, c[10] + .3, t10, (900, 1240), 'ıııık!', cam, KIRMIZI, 64),
                  lambda o, t, cam: ef_etiket(o, t, t10, son + 1, (900, 1240), 'ortak alarm', cam, (200, 150, 20), 60)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:11]]
    cues.append({'t': round(t1 + .2, 3), 'type': 'boom'})
    return {
        'planlar': PL,
        'sure': son,
        'kapak': {'ust': 'tahtadaki', 'dev': 'gıcırtı', 'alt': 'neden ürpertir?', 'until': 1.5, 'y': .15},
        'sarsinti': [(t1 + .2, 6)],
        'kartlar': [(W('ölçtü') - .1, c[5] - .1, 'Kaynak: Kumar ve ark., 2012', 'en rahatsız sesler: 2.000-5.000 Hz', .55)],
        'altyazi_y': .71,
        'cues': cues,
    }
