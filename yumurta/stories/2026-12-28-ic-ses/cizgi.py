# Okurken kafanın içinde neden bir ses duyarsın? (28 Aralık 2026, 19:00) : çizgi stili, kalıp A (izleyici dener).
# Zeminler: salon-aksam ve defter-zemin (kadrodan); kişiler: emre (eller, saskin), teyze (ciddi), görüntü olarak çizilir.
# Kitap, kafadaki ses dalgaları, beyin, elektrot, kelime kartları, düşünce balonu, ses çubukları kodla çizilir.
# Tıbbi tavsiye yok; hastalar yalnızca çalışmanın yöntemi olarak anılır.
import math, os
import numpy as np, cv2
from motor import Plan, ef_ok, _fade, ease, etiket_img
from yardimci import ef_etiket

SALON, DEFTER = 'salon-aksam.png', 'defter-zemin.png'
KOYU, KIRMIZI, MAVI, SARI, TURUNCU, YESIL, MOR = (30, 22, 44), (226, 62, 52), (40, 120, 220), (255, 214, 64), (255, 140, 50), (60, 170, 90), (150, 90, 200)
BEYAZ, PEMBE, PEMBE2, KITAP, KAGIT = (250, 250, 252), (240, 160, 170), (206, 110, 130), (200, 70, 60), (252, 246, 228)
KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')
_IMG = {}
EX, EY, EH = 1900, 2350, 1650           # salonda Emre: x, ayak, boy (yarım boy, okuyor)


def _sc(cam):
    q = cam(np.array([[0, 0], [100, 0]], np.float32)); return (q[1, 0] - q[0, 0]) / 100


def _harman(o, mask, renk, A):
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


def _yay(o, cam, xy, r, a0, a1, renk, kal, A=255):
    q = cam(np.array([xy], np.float32))[0]; k = _sc(cam); R = max(2, int(r * k))
    m = np.zeros(o.shape[:2], np.uint8); cv2.ellipse(m, (int(q[0]), int(q[1])), (R, R), 0, a0, a1, 255, max(2, int((kal + 8) * k)), cv2.LINE_AA); _harman(o, m, KOYU, A)
    m = np.zeros(o.shape[:2], np.uint8); cv2.ellipse(m, (int(q[0]), int(q[1])), (R, R), 0, a0, a1, 255, max(2, int(kal * k)), cv2.LINE_AA); _harman(o, m, renk, A)


def _yapistir(o, img, x, y):
    h, w = img.shape[:2]
    X0, Y0, X1, Y1 = max(0, x), max(0, y), min(o.shape[1], x + w), min(o.shape[0], y + h)
    if X1 <= X0 or Y1 <= Y0: return
    src = img[Y0 - y:Y1 - y, X0 - x:X1 - x].astype(np.float32); dst = o[Y0:Y1, X0:X1].astype(np.float32)
    a = src[:, :, 3:4] / 255
    out = dst.copy(); out[:, :, :3] = src[:, :, :3] * a + dst[:, :, :3] * (1 - a)
    out[:, :, 3:4] = np.maximum(dst[:, :, 3:4], a * 255)
    o[Y0:Y1, X0:X1] = out.astype(np.uint8)


def _kaynak(ad, poz):
    k = (ad, poz)
    if k not in _IMG:
        im = cv2.cvtColor(cv2.imread(os.path.join(KOK, 'karakter', ad, poz + '.png'), cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA)
        ys, xs = np.where(im[:, :, 3] > 20)
        _IMG[k] = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return _IMG[k]


def kisi(o, cam, ad, poz, x, y, h, t=0.0, flip=False, A=1.0):
    if A <= 0.01: return
    im = _kaynak(ad, poz)
    k = _sc(cam); sy = 1 + .01 * math.sin(t * 2.2 + x)
    H = max(4, int(h * k * sy)); Wd = max(4, int(im.shape[1] * H / im.shape[0]))
    r = cv2.resize(im, (Wd, H), interpolation=cv2.INTER_AREA)
    if flip: r = r[:, ::-1]
    r = r.astype(np.float32); r[:, :, 3] *= A
    q = cam(np.array([[x, y]], np.float32))[0]
    _yapistir(o, r.astype(np.uint8), int(q[0] - Wd / 2), int(q[1] - H))


def kitap(o, cam, cx, cy, s=1.0, A=255, alinti=0.0):
    """Açık kitap (yaklaşık 520x300 * s). alinti 0-1: sayfada tırnak işaretli konuşma balonu belirir."""
    _poly(o, cam, [(cx - 270 * s, cy - 150 * s), (cx + 270 * s, cy - 150 * s), (cx + 280 * s, cy + 160 * s), (cx - 280 * s, cy + 160 * s)], KITAP, A, 7 * s)
    _poly(o, cam, [(cx - 250 * s, cy - 140 * s), (cx - 6 * s, cy - 120 * s), (cx - 6 * s, cy + 140 * s), (cx - 255 * s, cy + 125 * s)], KAGIT, A, 5 * s)
    _poly(o, cam, [(cx + 6 * s, cy - 120 * s), (cx + 250 * s, cy - 140 * s), (cx + 255 * s, cy + 125 * s), (cx + 6 * s, cy + 140 * s)], KAGIT, A, 5 * s)
    for side in (-1, 1):
        for i in range(5):
            y = cy - 80 * s + i * 45 * s
            x0, x1 = cx + side * 40 * s, cx + side * (200 - (i % 2) * 40) * s
            _line(o, cam, [(x0, y), (x1, y)], (150, 140, 130), 9 * s, A)
    if alinti > 0:
        a = int(A * alinti); bx, by = cx + 130 * s, cy - 10 * s
        _poly(o, cam, [(bx - 100 * s, by - 60 * s), (bx + 100 * s, by - 60 * s), (bx + 100 * s, by + 40 * s), (bx - 20 * s, by + 40 * s), (bx - 60 * s, by + 80 * s), (bx - 50 * s, by + 40 * s), (bx - 100 * s, by + 40 * s)], (255, 236, 160), a, 5 * s)
        for dx in (-15,):
            _circ(o, cam, (bx + dx * s, by - 15 * s), 14 * s, KOYU, a); _line(o, cam, [(bx + dx * s + 10 * s, by - 10 * s), (bx + dx * s - 2 * s, by + 18 * s)], KOYU, 8 * s, a)
            _circ(o, cam, (bx + (dx + 30) * s, by - 15 * s), 14 * s, KOYU, a); _line(o, cam, [(bx + (dx + 30) * s + 10 * s, by - 10 * s), (bx + (dx + 30) * s - 2 * s, by + 18 * s)], KOYU, 8 * s, a)


def dalgalar(o, cam, xy, t, A=1.0, n=3, r0=60, r1=260, renk=TURUNCU, hiz=1.2, a0=-60, a1=60, kal=12):
    """Bir noktadan yayılan ses dalgası yayları."""
    if A <= 0: return
    for i in range(n):
        u = (t * hiz + i / n) % 1
        _yay(o, cam, xy, r0 + (r1 - r0) * u, a0, a1, renk, kal, int(255 * A * (1 - u)))


def emre_okur(o, cam, t, poz='eller', ic_ses=1.0, kitap_A=255, alinti=0.0):
    """Salonda kitap okuyan Emre (yarım boy) ve kafasının içinde dalgalar."""
    kisi(o, cam, 'emre', poz, EX, EY, EH, t)
    hx, hy = EX + 10, EY - EH * .86                                 # baş merkezi
    if ic_ses > 0:                                                   # kafanın içinde: dalgalar başın ortasından iki yana
        dalgalar(o, cam, (hx, hy - 40), t, A=ic_ses, r0=290, r1=470, a0=-40, a1=25)
        dalgalar(o, cam, (hx, hy - 40), t, A=ic_ses, r0=290, r1=470, a0=155, a1=220)
    kitap(o, cam, EX + 20, EY - EH * .45, .95, kitap_A, alinti)


def beyin(o, cam, cx, cy, s=1.0, t=0.0, bolge=0.0, elektrot=0.0):
    """Yandan beyin: pembe kıvrımlı kütle; bolge 0-1: kulak üstündeki ses duyma bölgesi turuncu parlar."""
    pts = [(cx + 420 * s * math.cos(a) * (1 + .08 * math.sin(3 * a)), cy + 280 * s * math.sin(a) * (1 + .05 * math.cos(5 * a))) for a in np.linspace(0, 2 * math.pi, 60)]
    _poly(o, cam, pts, PEMBE, 255, 8 * s)
    for (x0, y0, x1, y1, x2, y2) in [(-300, -100, -150, -200, 0, -120), (0, -120, 150, -220, 300, -90), (-320, 60, -160, -10, -20, 60),
                                     (60, 40, 200, -40, 340, 60), (-200, 180, -60, 120, 100, 190), (-100, -230, -40, -60, 40, 20)]:
        P = [(cx + (x0 + (x1 - x0) * u * 2 if u < .5 else x1 + (x2 - x1) * (u - .5) * 2) * s,
              cy + (y0 + (y1 - y0) * u * 2 if u < .5 else y1 + (y2 - y1) * (u - .5) * 2) * s) for u in np.linspace(0, 1, 9)]
        _line(o, cam, P, PEMBE2, 12 * s)
    _poly(o, cam, [(cx + 150 * s, cy + 220 * s), (cx + 260 * s, cy + 200 * s), (cx + 240 * s, cy + 380 * s), (cx + 190 * s, cy + 400 * s)], PEMBE2, 255, 6 * s)  # beyin sapı
    if bolge > 0:                                                    # şakak lobu üst kısmı (ses duyma bölgesi)
        bx, by = cx - 40 * s, cy + 120 * s
        for rr, a in ((150, .35), (100, .6)):
            _circ(o, cam, (bx, by), rr * s * (1 + .06 * math.sin(t * 9)), TURUNCU, int(255 * a * bolge))
        dalgalar(o, cam, (bx, by), t, A=bolge, r0=110 * s, r1=330 * s, renk=SARI, a0=60, a1=170, kal=10)
    if elektrot > 0:
        a = int(255 * elektrot)
        for i, (ex, ey) in enumerate([(-60, 100), (0, 140), (60, 110), (-120, 150)]):
            p = (cx + ex * s, cy + ey * s)
            _line(o, cam, [p, (p[0] - 300 * s + i * 40 * s, cy + 520 * s)], (90, 96, 120), 8 * s, a)
            _circ(o, cam, p, 16 * s, (120, 220, 255) if math.sin(t * 8 + i) > 0 else (60, 90, 120), a, 4 * s)


def kelime_kart(o, cam, x, y, yazi, A=1.0, size=64):
    if A <= 0: return
    q = cam(np.array([[x, y]], np.float32))[0]
    img = etiket_img(yazi, int(size * _sc(cam)), KOYU, (252, 246, 228))
    from motor import over_paste
    over_paste(o, img, q[0], q[1], A)


def balon(o, cam, xy, r, A=1.0):
    """Düşünce balonu (bulut) ve başa giden küçük daireler."""
    if A <= 0: return
    a = int(255 * A); x, y = xy
    for dx, dy, rr in [(-.55, .1, .55), (.55, .1, .55), (0, -.35, .62), (0, .35, .55), (-.35, -.25, .5), (.35, -.25, .5)]:
        _circ(o, cam, (x + dx * r, y + dy * r), rr * r, BEYAZ, a, 6)
    for dx, dy, rr in [(-.55, .1, .5), (.55, .1, .5), (0, -.35, .57), (0, .35, .5), (-.35, -.25, .45), (.35, -.25, .45)]:
        _circ(o, cam, (x + dx * r, y + dy * r), rr * r, BEYAZ, a, 0)


def ses_cubugu(o, cam, x, y, seviye, A=1.0, t=0.0):
    """Ses seviyesi çubukları (5 çubuk), seviye 0-1."""
    if A <= 0: return
    a = int(255 * A)
    for i in range(5):
        h = 40 + i * 30; on = (i + 1) / 5 <= seviye + .01
        oyn = 1 + (.12 * math.sin(t * 10 + i) if on else 0)
        _poly(o, cam, [(x + i * 44, y), (x + i * 44 + 32, y), (x + i * 44 + 32, y - h * oyn), (x + i * 44, y - h * oyn)], YESIL if on else (200, 200, 210), a, 4)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    PL = []
    yuk = lambda t, t0, t1: ease(min(1, max(0, (t - t0) / max(t1 - t0, .1))))
    HY = EY - EH * .86

    # 0) KANCA: Emre kitap okuyor, ağzı kapalı; kafasının içinden ses dalgaları
    def kanca(o, t, cam): emre_okur(o, cam, t)
    PL.append(Plan(c[0], c[1], SALON, [(0, EX, 1060, 1.0), (1.45, EX, 1040, 1.06), (c[1], EX, 1020, 1.12)], efektler=[kanca]))

    # 1) Ağzın kapalı, odada ses yok, ama kafanın içinde biri konuşuyor: sessiz hoparlör simgesi, sonra içteki dalgalar
    t_ka, t_ic = W('kapalı') - .3, W('içinde') - .3
    def ef1(o, t, cam):
        emre_okur(o, cam, t, ic_ses=yuk(t, t_ic, t_ic + .3))
        if t < t_ic + .2:                                            # sessizlik simgesi: üstü çizili hoparlör
            a = int(255 * _fade(t, W('ses') - .2, t_ic + .2, .15)); x, y = EX - 330, HY - 300
            if a > 0:
                _poly(o, cam, [(x - 60, y - 30), (x - 20, y - 30), (x + 30, y - 75), (x + 30, y + 75), (x - 20, y + 30), (x - 60, y + 30)], (220, 224, 236), a, 6)
                _line(o, cam, [(x + 70, y - 50), (x + 150, y + 50)], KIRMIZI, 16, a); _line(o, cam, [(x + 70, y + 50), (x + 150, y - 50)], KIRMIZI, 16, a)
    PL.append(Plan(c[1], c[2], SALON, [(c[1], EX, 900, 1.25), (c[2], EX, 880, 1.35)],
        efektler=[ef1,
                  lambda o, t, cam: ef_etiket(o, t, t_ka, c[2] + .1, (EX - 280, HY + 150), 'ağız kapalı', cam, KOYU, 46),
                  lambda o, t, cam: ef_etiket(o, t, t_ic + .2, c[2] + .1, (EX + 20, HY - 300), 'ama içeride ses var', cam, TURUNCU, 46)]))

    # 2) Fransız araştırmacılar bu sesi beynin içinden dinledi: defter zemininde beyin, kulaklık gibi kablolar
    t_be = W('beynin') - .3
    def ef2(o, t, cam):
        u = yuk(t, c[2], c[2] + .4)
        beyin(o, cam, 640, 980, .95 * (.85 + .15 * u), t, elektrot=yuk(t, t_be, t_be + .3))
    PL.append(Plan(c[2], c[3], DEFTER, [(c[2], 640, 960, 1.0), (c[3], 640, 960, 1.05)],
        efektler=[ef2, lambda o, t, cam: ef_etiket(o, t, W('fransız') - .1, c[3] + .1, (640, 520), 'Fransa, 2012', cam, MAVI, 56)]))

    # 3) Elektrotlu hastalar sessizce kelime okudu: beyin altta, üstte kelime kartları sırayla
    t_ke = W('kelime') - .3
    def ef3(o, t, cam):
        beyin(o, cam, 640, 1060, .85, t, elektrot=1.0)
        for i, (yz, x) in enumerate([('masa', 360), ('kedi', 640), ('bulut', 920)]):
            kelime_kart(o, cam, x, 560, yz, _fade(t, t_ke + i * .3, c[4] + .1, .15))
    PL.append(Plan(c[3], c[4], DEFTER, [(c[3], 640, 960, 1.05), (c[4], 640, 960, 1.08)],
        efektler=[ef3, lambda o, t, cam: ef_etiket(o, t, W('sessizce') - .2, c[4] + .1, (640, 420), 'sessiz okuma', cam, KOYU, 50)]))

    # 4) Ses duyma bölgeleri çalıştı: beyin büyük, kulak üstü bölge turuncu parlar, sarı dalgalar
    t_du = W('duyma') - .3
    def ef4(o, t, cam):
        beyin(o, cam, 640, 1000, 1.05, t, bolge=yuk(t, t_du, t_du + .4), elektrot=.6)
        kelime_kart(o, cam, 640, 450, 'kedi', 1.0)
    PL.append(Plan(c[4], c[5], DEFTER, [(c[4], 640, 960, 1.0), (c[5], 620, 980, 1.08)],
        efektler=[ef4, lambda o, t, cam: ef_etiket(o, t, t_du + .3, c[5] + .1, (640, 610), 'ses duyma bölgesi', cam, TURUNCU, 50)]))

    # 5) Beynin her kelimeyi seslendiriyor: kelime kartı -> ok -> beyin -> dalga
    t_se = W('seslendiriyor') - .4
    def ef5(o, t, cam):
        beyin(o, cam, 700, 1120, .7, t, bolge=yuk(t, t_se, t_se + .3))
        kelime_kart(o, cam, 360, 560, 'okuduğun', 1.0)
    PL.append(Plan(c[5], c[6], DEFTER, [(c[5], 640, 960, 1.05), (c[6], 640, 960, 1.1)],
        efektler=[ef5,
                  lambda o, t, cam: ef_ok(o, t, W('kelimeyi') - .2, c[6] + .1, (440, 640), (620, 880), cam=cam, renk=MAVI),
                  lambda o, t, cam: ef_etiket(o, t, t_se + .2, c[6] + .1, (900, 620), 'yazıdan sese', cam, TURUNCU, 54)]))

    # 6) Şimdi dene: kızgın öğretmen sesi: Emre okuyor, başının üstünde düşünce balonunda sert öğretmen
    t_og = W('öğretmen') - .3
    BX, BY = EX - 280, HY - 420
    def ef6(o, t, cam):
        emre_okur(o, cam, t, ic_ses=.5)
        a = yuk(t, t_og - .2, t_og + .1)
        balon(o, cam, (BX, BY), 230, a)
        for i, rr in enumerate((40, 26)): _circ(o, cam, (EX - 120 - i * 70, HY - 200 + i * 60), rr, BEYAZ, int(255 * a), 5)
        kisi(o, cam, 'teyze', 'ciddi', BX, BY + 190, 360, t, A=a)
    PL.append(Plan(c[6], c[7], SALON, [(c[6], EX - 120, 820, 1.2), (c[7], EX - 130, 800, 1.27)],
        efektler=[ef6, lambda o, t, cam: ef_etiket(o, t, W('dene') - .2, c[7] + .1, (EX + 100, HY - 520), 'dene!', cam, KIRMIZI, 60)]))

    # 7) Ses değişti, çünkü o sesi sen üretiyorsun: balondaki öğretmen gider, yerine Emre'nin kendisi; Emre şaşkın
    t_ur = W('üretiyorsun') - .4
    def ef7(o, t, cam):
        emre_okur(o, cam, t, poz='saskin' if t < t_ur else 'eller', ic_ses=1.0, kitap_A=255 if t >= t_ur else 0)
        balon(o, cam, (BX, BY), 230, 1.0)
        for i, rr in enumerate((40, 26)): _circ(o, cam, (EX - 120 - i * 70, HY - 200 + i * 60), rr, BEYAZ, 255, 5)
        u = yuk(t, t_ur, t_ur + .3)
        kisi(o, cam, 'teyze', 'ciddi', BX, BY + 190, 360, t, A=1 - u)
        kisi(o, cam, 'emre', 'dur', BX, BY + 200, 380, t, A=u)
    PL.append(Plan(c[7], c[8], SALON, [(c[7], EX - 130, 800, 1.27), (c[8], EX - 120, 820, 1.2)],
        efektler=[ef7, lambda o, t, cam: ef_etiket(o, t, t_ur + .2, c[8] + .1, (EX + 100, HY - 520), 'ses senin', cam, YESIL, 56)]))

    # 8) Hikâyede biri konuşunca ses daha güçlü: kitap büyük, sayfada tırnak balonu, dalgalar büyür
    t_ko, t_gu = W('konuşunca') - .3, W('güçlü') - .3
    def ef8(o, t, cam):
        kitap(o, cam, 640, 1100, 1.6, 255, alinti=yuk(t, t_ko, t_ko + .3))
        g = yuk(t, t_gu, t_gu + .3)
        dalgalar(o, cam, (850, 1060), t, A=.4 + .6 * g, r0=120, r1=260 + 220 * g, renk=SARI, a0=-80, a1=-10, kal=10 + 6 * g)
    PL.append(Plan(c[8], c[9], DEFTER, [(c[8], 640, 980, 1.0), (c[9], 680, 980, 1.08)],
        efektler=[ef8, lambda o, t, cam: ef_etiket(o, t, t_gu + .1, c[9] + .1, (640, 560), 'konuşma = daha güçlü ses', cam, TURUNCU, 46)]))

    # 9) Bazı insanlar bu sesi çok az duyduğunu söylüyor: üç kişi, ses çubukları farklı
    t_az = W('az') - .3
    def ef9(o, t, cam):
        for i, (x, sv) in enumerate([(300, 1.0), (640, .6), (980, .2)]):
            a = yuk(t, c[9] + i * .2, c[9] + i * .2 + .3)
            kisi(o, cam, 'emre', 'dur', x, 1250, 560, t + i, A=a)
            ses_cubugu(o, cam, x - 100, 640, sv if t > t_az - .4 or i < 2 else 1.0, a, t)
    PL.append(Plan(c[9], c[10], DEFTER, [(c[9], 640, 960, 1.0), (c[10], 640, 960, 1.04)],
        efektler=[ef9, lambda o, t, cam: ef_etiket(o, t, t_az + .1, c[10] + .1, (640, 380), 'herkeste farklı', cam, MOR, 52)]))

    # 10) DÖNGÜ: kanca kadrajı, dalgalar; "konuşturan sen"
    t_sen = W('sensin') - .3
    def ef10(o, t, cam): emre_okur(o, cam, t)
    PL.append(Plan(c[10], son, SALON, [(c[10], EX, 1020, 1.12), (son, EX, 1060, 1.0)],
        efektler=[ef10, lambda o, t, cam: ef_etiket(o, t, t_sen, son + 1, (EX, 420), 'konuşturan sensin', cam, TURUNCU, 50)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:11]]
    cues.append({'t': round(t_du + .05, 3), 'type': 'shimmer'})
    return {
        'planlar': PL,
        'sure': son,
        'kapak': {'ust': 'okurken duyduğun', 'dev': 'ses', 'alt': 'kimin sesi?', 'until': 1.45, 'y': .15},
        'sarsinti': [],
        'kartlar': [(t_du + .4, c[5] - .1, 'Kaynak: J. Neuroscience, 2012', 'beyin içi kayıt, sessiz okuma', .47)],
        'altyazi_y': .71,
        'cues': cues,
    }
