# Kapı kilidi doğru anahtarı nasıl tanıyor? (23 Aralık 2026, 12:00) : çizgi stili, kalıp B (gündelik mühendislik).
# Zeminler kodla (arkaplan_ciz.py: kapi-ahsap, kilit-zemin); kadrodan: emre.
# Pimli silindir kesiti (gövde, göbek, 5 pim çifti, yaylar), anahtarlar ve göbeğin önden görünüşü bu dosyada kodla çizilir.
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, ef_patlama, _fade, ease
from yardimci import ef_etiket

KAPI, ZEMIN = 'kapi-ahsap.png', 'kilit-zemin.png'
KOYU, KIRMIZI, MAVI, SARI, TURUNCU, YESIL = (30, 22, 44), (226, 62, 52), (40, 120, 220), (255, 214, 64), (255, 140, 50), (60, 170, 90)
PIRINC, PIRINC2, GOVDE, GOBEK = (236, 186, 70), (214, 150, 50), (150, 160, 182), (226, 178, 84)
GUMUS = (196, 204, 220)

SH = 900                       # kesme hattı (göbeğin üst kenarı)
XS = [360, 490, 620, 750, 880] # pim eksenleri
LK = [230, 180, 250, 200, 215] # alt pim boyları: doğru anahtar pimin altını SH + LK'ye kaldırır
LD = 120                       # üst pim boyu
REST = 1180                    # anahtar yokken alt pimin ucu
TOP = 560                      # yuva tavanı
PW = 62                        # pim genişliği
KEY_TOP = 1070                 # anahtarın çentiksiz sırtı
TIP = 1010                     # yerine oturmuş anahtarın ucu (x)
KOMSU = [1150, 1050, 1090, 1150, 1080]   # yanlış anahtarın çentik dipleri


def _sc(cam):
    q = cam(np.array([[0, 0], [100, 0]], np.float32)); return (q[1, 0] - q[0, 0]) / 100


def _poly(o, cam, pts, renk, A=255, kont=6):
    q = cam(np.array(pts, np.float32)).astype(np.int32)
    cv2.fillPoly(o, [q], renk + (A,), cv2.LINE_AA)
    if kont: cv2.polylines(o, [q], True, KOYU + (A,), max(2, int(kont * _sc(cam))), cv2.LINE_AA)


def _rect(o, cam, x0, y0, x1, y1, renk, A=255, kont=6):
    _poly(o, cam, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], renk, A, kont)


def _line(o, cam, pts, renk, kal, A=255):
    q = cam(np.array(pts, np.float32)).astype(np.int32)
    cv2.polylines(o, [q], False, renk + (A,), max(2, int(kal * _sc(cam))), cv2.LINE_AA)


def anahtar_profil(dipler):
    """Anahtarın sırt çizgisi (anahtar yerinde, x dünyası): çentiklerin dibi dipler[i]."""
    xs = np.arange(60, TIP + 1, 6, dtype=np.float32)
    ys = np.full_like(xs, KEY_TOP)
    for x, d in zip(XS, dipler):
        v = d - (d - KEY_TOP) * np.clip(np.abs(xs - x) / 52, 0, 1) ** 1.0
        v = np.where(np.abs(xs - x) < 10, d, v)
        ys = np.maximum(ys, v)
    ys = np.where(xs > TIP - 70, ys + (xs - (TIP - 70)) * 1.3, ys)   # uç eğimi
    return xs, ys


def anahtar_y(dipler, dx, x):
    """Anahtar dx kadar geride iken x'teki sırt yüksekliği (yoksa None)."""
    xs, ys = anahtar_profil(dipler)
    u = x - dx
    if u < xs[0] or u > xs[-1]: return None
    return float(np.interp(u, xs, ys))


def anahtar(o, cam, dipler, dx, renk=GUMUS, A=255):
    xs, ys = anahtar_profil(dipler)
    xs = xs + dx
    pts = list(zip(xs, ys)) + [(TIP + dx, 1215), (60 + dx, 1225)]
    _poly(o, cam, pts, renk, A, 6)
    _line(o, cam, [(60 + dx, 1160), (TIP - 90 + dx, 1160)], (150, 158, 176), 5, A)   # oluk
    # baş (gövdenin solunda)
    _poly(o, cam, [(60 + dx, 1080), (60 + dx, 1220), (-40 + dx, 1250), (-40 + dx, 1050)], renk, A, 6)
    q = cam(np.array([(-190 + dx, 1150)], np.float32))[0]; k = _sc(cam)
    cv2.circle(o, (int(q[0]), int(q[1])), int(165 * k), renk + (A,), -1, cv2.LINE_AA)
    cv2.circle(o, (int(q[0]), int(q[1])), int(165 * k), KOYU + (A,), max(2, int(6 * k)), cv2.LINE_AA)
    cv2.circle(o, (int(q[0] - 60 * k), int(q[1])), int(40 * k), (58, 74, 104, A), -1, cv2.LINE_AA)
    cv2.circle(o, (int(q[0] - 60 * k), int(q[1])), int(40 * k), KOYU + (A,), max(2, int(5 * k)), cv2.LINE_AA)


def kilit(o, cam, alt, sarsinti=0.0, kirmizi=(), yaylar=True, cizgi=0.0, A=255):
    """Pimli silindir kesiti. alt[i]: i. alt pimin ucunun y'si. cizgi>0 ise kesme hattı sarı parlar."""
    k = _sc(cam)
    sx = sarsinti
    # gövde (üst yarı) ve göbek (alt yarı)
    _rect(o, cam, 180, 500, 1080, SH, GOVDE, A, 7)
    _rect(o, cam, 180 + sx, SH, 1080 + sx, 1250, GOBEK, A, 7)
    _rect(o, cam, 180 + sx, 1060, 1080 + sx, 1236, (70, 60, 70), A, 0)          # anahtar yuvası
    _rect(o, cam, 120, 500, 180, 1250, (120, 130, 150), A, 6)                    # ön flanş
    for i, x in enumerate(XS):
        _rect(o, cam, x - PW / 2 - 4, TOP, x + PW / 2 + 4, SH, (96, 104, 124), A, 0)   # yuva (gövde)
        _rect(o, cam, x - PW / 2 - 4 + sx, SH, x + PW / 2 + 4 + sx, 1062, (176, 132, 60), A, 0)  # yuva (göbek)
    if cizgi > 0:
        _line(o, cam, [(150, SH), (1110, SH)], SARI, 22, int(A * cizgi))
    for i, x in enumerate(XS):
        yb = alt[i]; yt = yb - LK[i]; yd = yt - LD
        kr = i in kirmizi
        # yay
        if yaylar:
            n = 7; pts = []
            for j in range(n * 2 + 1):
                pts.append((x + (22 if j % 2 else -22), TOP + (yd - TOP) * j / (n * 2)))
            _line(o, cam, pts, (230, 236, 246), 7, A)
            _line(o, cam, pts, (90, 96, 116), 3, A)
        # üst pim (gümüş) ve alt pim (pirinç, ucu sivri)
        _poly(o, cam, [(x - PW / 2, yd), (x + PW / 2, yd), (x + PW / 2, yt), (x - PW / 2, yt)], (210, 214, 226) if not kr else (255, 150, 140), A, 5)
        _poly(o, cam, [(x - PW / 2, yt), (x + PW / 2, yt), (x + PW / 2, yb - 24), (x, yb), (x - PW / 2, yb - 24)], PIRINC if not kr else (255, 120, 90), A, 5)
        if kr and int(A) > 0:
            q = cam(np.array([(x, SH)], np.float32))[0]
            cv2.circle(o, (int(q[0]), int(q[1])), int(58 * k), KIRMIZI + (A,), max(3, int(9 * k)), cv2.LINE_AA)


def onden(o, cam, mer, r, aci, renk_hal=None, A=255):
    """Göbeğin önden görünüşü: dış halka (gövde), iç daire (göbek) ve anahtar yarığı; aci derece döner."""
    k = _sc(cam)
    q = cam(np.array([mer], np.float32))[0]
    R = int(r * k)
    cv2.circle(o, (int(q[0]), int(q[1])), int(R * 1.35), GOVDE + (A,), -1, cv2.LINE_AA)
    cv2.circle(o, (int(q[0]), int(q[1])), int(R * 1.35), KOYU + (A,), max(2, int(6 * k)), cv2.LINE_AA)
    cv2.circle(o, (int(q[0]), int(q[1])), R, GOBEK + (A,), -1, cv2.LINE_AA)
    cv2.circle(o, (int(q[0]), int(q[1])), R, (renk_hal or KOYU) + (A,), max(3, int((12 if renk_hal else 6) * k)), cv2.LINE_AA)
    a = math.radians(aci)
    d = np.array([math.sin(a), -math.cos(a)]); n = np.array([math.cos(a), math.sin(a)])
    c = np.array(q)
    pts = [c + d * R * .7 + n * R * .1, c + d * R * .7 - n * R * .1, c - d * R * .55 - n * R * .14, c - d * R * .55 + n * R * .14]
    cv2.fillPoly(o, [np.array(pts, np.int32)], (70, 60, 70, A), cv2.LINE_AA)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    PL = []
    yuk = lambda t, t0, t1: ease(min(1, max(0, (t - t0) / max(t1 - t0, .1))))
    DOGRU = [SH + l for l in LK]

    def pimler(dipler, dx):
        out = []
        for x in XS:
            y = anahtar_y(dipler, dx, x)
            out.append(REST if y is None else min(REST, y))
        return out

    def sahne(o, cam, dipler, dx, renk=GUMUS, **kw):
        kilit(o, cam, pimler(dipler, dx) if dipler else [REST] * 5, **kw)
        if dipler: anahtar(o, cam, dipler, dx, renk)

    CAM0 = [(0, 640, 950, 1.0), (1.0, 640, 960, 1.04)]

    # 0) KANCA: kesitte doğru anahtar kayarak giriyor, pimler yükseliyor (tek büyük nesne).
    dx0 = lambda t: -700 * (1 - yuk(t, 0, c[1] - .1))
    PL.append(Plan(c[0], c[1], ZEMIN, CAM0 + [(c[1], 640, 965, 1.06)],
        efektler=[lambda o, t, cam: sahne(o, cam, DOGRU, dx0(t))]))

    # 1) Anahtarı sokuyorsun, çeviriyorsun, kapı açılıyor: ahşap kapı, pirinç plaka, anahtar döner.
    t_cev, t_ac = W('çeviriyorsun') - .05, W('açılıyor') - .1
    def ef1(o, t, cam):
        aci = 90 * yuk(t, t_cev, t_cev + .45)
        onden(o, cam, (960, 1110), 44, aci, YESIL if t > t_ac else None)
    PL.append(Plan(c[1], c[2], KAPI, [(c[1], 760, 1080, 1.1), (c[2], 800, 1070, 1.22)],
        karakterler=[K('emre', 'dur', 500, 1900, 1050)],
        efektler=[ef1,
                  lambda o, t, cam: ef_etiket(o, t, t_ac, c[2] + .1, (960, 1330), 'tık!', cam, YESIL, 64)]))

    # 2) İçeride beş pim, iki parça, üstünde yay: anahtarsız kesit, etiketler.
    PL.append(Plan(c[2], c[3], ZEMIN, [(c[2], 640, 970, 1.0), (c[3], 640, 975, 1.06)],
        efektler=[lambda o, t, cam: sahne(o, cam, None, 0),
                  lambda o, t, cam: ef_etiket(o, t, W('beş') - .05, c[3] + .1, (640, 420), '5 pim', cam, KOYU, 60),
                  lambda o, t, cam: ef_ok(o, t, W('parça') - .3, c[3] + .1, (1180, 1240), (920, 1110), cam=cam, renk=SARI),
                  lambda o, t, cam: ef_etiket(o, t, W('parça') - .3, c[3] + .1, (1110, 1300), 'alt pim', cam, PIRINC2, 50),
                  lambda o, t, cam: ef_ok(o, t, W('parça') - .1, c[3] + .1, (1180, 760), (920, 870), cam=cam, renk=GUMUS),
                  lambda o, t, cam: ef_etiket(o, t, W('parça') - .1, c[3] + .1, (1110, 700), 'üst pim', cam, KOYU, 50),
                  lambda o, t, cam: ef_ok(o, t, W('yay') - .2, c[3] + .1, (180, 420), (340, 600), cam=cam, renk=MAVI),
                  lambda o, t, cam: ef_etiket(o, t, W('yay') - .2, c[3] + .1, (200, 380), 'yay', cam, MAVI, 54)]))

    # 3) Anahtar yokken yaylar pimleri aşağı iter, göbek dönemez: üst pimler çizgiyi kesiyor, önden görünüş titrer.
    t_it = W('iter') - .3
    def ef3(o, t, cam):
        u = t - t_it
        alt = [REST - (120 * math.exp(-max(0, u) * 4) * abs(math.cos(max(0, u) * 9)) if u > 0 else 120) for _ in XS]
        kilit(o, cam, alt, kirmizi=range(5) if t > W('göbek') - .1 else (), cizgi=.6 if t > W('göbek') - .1 else 0)
        sal = 6 * math.sin(t * 50) if t > W('dönemez') - .1 else 0
        onden(o, cam, (640, 330), 70, sal, KIRMIZI if t > W('dönemez') - .1 else None)
    PL.append(Plan(c[3], c[4], ZEMIN, [(c[3], 640, 960, 1.0), (c[4], 640, 965, 1.05)],
        efektler=[ef3,
                  lambda o, t, cam: ef_etiket(o, t, W('göbek') - .1, c[4] + .1, (1000, 1180), 'göbek', cam, PIRINC2, 56),
                  lambda o, t, cam: ef_etiket(o, t, W('dönemez') - .05, c[4] + .1, (900, 330), 'dönmüyor', cam, KIRMIZI, 52)]))

    # 4) Komşunun anahtarını denersen: mavi yanlış anahtar girer, pimler yanlış yükseklikte, kırmızı daireler.
    dx4 = lambda t: -700 * (1 - yuk(t, c[4] + .1, W('fazla') - .1))
    yanlis = lambda t: [i for i, (a, b) in enumerate(zip(KOMSU, DOGRU)) if abs(a - b) > 15] if t > W('fazla') else []
    PL.append(Plan(c[4], c[5], ZEMIN, [(c[4], 640, 970, 1.02), (c[5], 640, 975, 1.08)],
        efektler=[lambda o, t, cam: sahne(o, cam, KOMSU, dx4(t), (150, 190, 236), kirmizi=yanlis(t), cizgi=.6 if t > W('fazla') else 0),
                  lambda o, t, cam: ef_etiket(o, t, W('komşunun') - .05, c[5] + .1, (640, 420), 'komşunun anahtarı', cam, MAVI, 52),
                  lambda o, t, cam: ef_etiket(o, t, W('fazla') - .05, c[5] + .1, (490, 1420), 'fazla', cam, KIRMIZI, 50),
                  lambda o, t, cam: ef_etiket(o, t, W('eksik') - .05, c[5] + .1, (880, 1420), 'eksik', cam, KIRMIZI, 50)]))

    # 5) Göbek kıpırdamaz bile: kapıda Emre zorlar, anahtar titrer (komik an).
    t_k = W('kıpırdamaz') - .1
    PL.append(Plan(c[5], c[6], KAPI, [(c[5], 760, 1060, 1.15), (c[6], 780, 1060, 1.22)],
        karakterler=[K('emre', 'kasin', 480, 1900, 1080, hareket='titre')],
        efektler=[lambda o, t, cam: onden(o, cam, (960, 1110), 34, 8 * math.sin(t * 45) if t > t_k else 0, KIRMIZI if t > t_k else None),
                  lambda o, t, cam: ef_etiket(o, t, t_k, c[6] + .1, (960, 1330), 'kıpırdamıyor!', cam, KIRMIZI, 58)]))

    # 6) Doğru anahtarın her çentiği bir pimi tam gereken yüksekliğe kaldırır: anahtar yavaş girer.
    dx6 = lambda t: -700 * (1 - yuk(t, c[6] + .1, W('kaldırır') + .2))
    PL.append(Plan(c[6], c[7], ZEMIN, [(c[6], 640, 975, 1.04), (c[7], 640, 975, 1.1)],
        efektler=[lambda o, t, cam: sahne(o, cam, DOGRU, dx6(t)),
                  lambda o, t, cam: ef_ok(o, t, W('çentiği') - .1, c[7] + .1, (620, 1460), (620, 1250), cam=cam, renk=SARI),
                  lambda o, t, cam: ef_etiket(o, t, W('çentiği') - .1, c[7] + .1, (620, 1520), 'çentik', cam, KOYU, 54),
                  lambda o, t, cam: ef_etiket(o, t, W('doğru') - .05, c[7] + .1, (640, 430), 'doğru anahtar', cam, YESIL, 54)]))

    # 7) Beş pimin ek yeri tek çizgiye dizilir: kesme hattı parlar, ek yerleri vurgulanır.
    PL.append(Plan(c[7], c[8], ZEMIN, [(c[7], 640, 975, 1.1), (c[8], 640, 960, 1.18)],
        efektler=[lambda o, t, cam: sahne(o, cam, DOGRU, 0, cizgi=yuk(t, W('çizgiye') - .4, W('çizgiye'))),
                  lambda o, t, cam: ef_vurgu(o, t, W('ek') - .1, c[8] + .1, (310, SH - 40, 930, SH + 40), cam),
                  lambda o, t, cam: ef_etiket(o, t, W('çizgiye') - .1, c[8] + .1, (640, 440), 'tek çizgi', cam, TURUNCU, 58)]))

    # 8) Her pim minik bir sürgü: 3. pim biraz fazla kalkar, çizgiyi geçer, göbek kilitli.
    t_g = W('geçse') - .2
    def ef8(o, t, cam):
        alt = list(DOGRU)
        u = yuk(t, t_g, t_g + .3)
        alt[2] = DOGRU[2] - 70 * u
        kilit(o, cam, alt, kirmizi=(2,) if u > .5 else (), cizgi=.7)
        anahtar(o, cam, DOGRU, 0)
        sal = 6 * math.sin(t * 50) if u > .5 else 0
        onden(o, cam, (640, 330), 70, sal, KIRMIZI if u > .5 else None)
    PL.append(Plan(c[8], c[9], ZEMIN, [(c[8], 640, 950, 1.0), (c[9], 640, 955, 1.05)],
        efektler=[ef8,
                  lambda o, t, cam: ef_etiket(o, t, W('sürgü') - .1, c[9] + .1, (640, 1440), 'her pim bir sürgü', cam, KOYU, 54),
                  lambda o, t, cam: ef_etiket(o, t, W('kilitli') - .1, c[9] + .1, (900, 330), 'kilitli', cam, KIRMIZI, 52)]))

    # 9) Kilit anahtarını tanımıyor, beş yüksekliği ölçüyor: yükseklik çubukları, göbek döner (yeşil).
    t_o = W('ölçüyor') - .2
    def ef9(o, t, cam):
        kilit(o, cam, DOGRU, cizgi=1.0)
        anahtar(o, cam, DOGRU, 0)
        onden(o, cam, (640, 330), 70, 90 * yuk(t, t_o, t_o + .5), YESIL if t > t_o else None)
        for i, x in enumerate(XS):
            a = _fade(t, W('beş', 3) - .1 + i * .08, c[10] + .1, .15)
            if a <= 0: continue
            _line(o, cam, [(x + 48, 1232), (x + 48, DOGRU[i])], TURUNCU, 12, int(255 * a)); _line(o, cam, [(x + 34, DOGRU[i]), (x + 62, DOGRU[i])], TURUNCU, 10, int(255 * a))
    PL.append(Plan(c[9], c[10], ZEMIN, [(c[9], 640, 950, 1.0), (c[10], 640, 955, 1.05)],
        efektler=[ef9,
                  lambda o, t, cam: ef_etiket(o, t, W('beş', 3) - .1, c[10] + .1, (640, 420), '5 yükseklik', cam, TURUNCU, 54)]))

    # 10) Döngü: kanca kadrajına dön, anahtar yine kayarak girer.
    dx10 = lambda t: -700 * (1 - yuk(t, c[10], son - .3))
    PL.append(Plan(c[10], son, ZEMIN, [(c[10], 640, 965, 1.06), (son - .6, 640, 955, 1.02), (son, 640, 950, 1.0)],
        efektler=[lambda o, t, cam: sahne(o, cam, DOGRU, dx10(t), cizgi=.5 * yuk(t, son - 1.2, son - .3))]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:11]]
    cues.append({'t': round(t_k, 3), 'type': 'boom'})
    return {
        'planlar': PL,
        'sure': son,
        'kapak': {'ust': 'bu kilidin içinde', 'dev': 'kilit', 'alt': 'anahtarı nasıl tanıyor?', 'until': 1.45, 'y': .15},
        'sarsinti': [(t_k, 9)],
        'kartlar': [(c[2] + .2, c[3] - .1, 'Kaynak: Explain That Stuff', 'Çoğu kapı kilidinde 5-6 pim', .5)],
        'altyazi_y': .71,
        'cues': cues,
    }
