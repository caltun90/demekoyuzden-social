# Aynada gözünün kaydığını neden göremezsin? (23 Aralık 2026, 19:00) : çizgi stili, kalıp A (izleyici dener: aynada bir gözünden öbürüne bak).
# Ayna yakın planı ve film zemini kodla (arkaplan_ciz.py); kadrodan: ayna-lavabo, emre, teyze.
# Gözler (iris kayması), görüntü kesintisi, zaman şeridi, film şeridi ve telefon bu dosyada kodla çizilir.
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, _fade, ease
from yardimci import ef_etiket

AYNA, FILM, BANYO = 'ayna-yuz.png', 'film-zemin.png', 'ayna-lavabo.png'
KOYU, KIRMIZI, MAVI, SARI, TURUNCU, YESIL = (30, 22, 44), (226, 62, 52), (40, 120, 220), (255, 214, 64), (255, 140, 50), (60, 170, 90)
TENR = (236, 186, 150)
GOZLER = [(430, 930), (850, 930)]
GR = 175


def _sc(cam):
    q = cam(np.array([[0, 0], [100, 0]], np.float32)); return (q[1, 0] - q[0, 0]) / 100


def _q(cam, pts):
    return cam(np.array(pts, np.float32)).astype(np.int32)


def _badem(cx, cy, R, ust=.62, alt=.5, n=24):
    xs = np.linspace(-1, 1, n)
    up = [(cx + R * x, cy - R * ust * (1 - x * x) ** .8) for x in xs]
    dn = [(cx + R * x, cy + R * alt * (1 - x * x) ** .9) for x in xs[::-1]]
    return up, dn


def goz(o, cam, cx, cy, R, ix=0.0, A=255, ten=TENR):
    """Tek göz; ix -1 (sola bakar) .. +1 (sağa bakar): irisin yatay kayması."""
    k = _sc(cam)
    up, dn = _badem(cx, cy, R)
    acik = up + dn
    tmp = np.zeros_like(o)
    cv2.fillPoly(tmp, [_q(cam, acik)], (252, 250, 246, 255), cv2.LINE_AA)
    ic = tuple(_q(cam, [(cx + ix * R * .48, cy + 4)])[0])
    ri = int(R * .44 * k)
    iris = (110, 74, 44)
    cv2.circle(tmp, ic, ri, iris + (255,), -1, cv2.LINE_AA)
    cv2.circle(tmp, ic, int(ri * .72), (88, 58, 34, 255), max(2, int(5 * k)), cv2.LINE_AA)
    cv2.circle(tmp, ic, int(ri * .46), (18, 14, 22, 255), -1, cv2.LINE_AA)
    cv2.circle(tmp, ic, ri, KOYU + (255,), max(2, int(5 * k)), cv2.LINE_AA)
    cv2.circle(tmp, (ic[0] - int(ri * .4), ic[1] - int(ri * .4)), int(ri * .2), (255, 255, 255, 255), -1, cv2.LINE_AA)
    m = np.zeros(o.shape[:2], np.uint8); cv2.fillPoly(m, [_q(cam, acik)], 255, cv2.LINE_AA)
    tmp[:, :, 3] = (tmp[:, :, 3].astype(np.float32) * m / 255).astype(np.uint8)
    sel = tmp[:, :, 3] > 0
    al = tmp[:, :, 3:4].astype(np.float32) / 255 * A / 255
    o[sel, :3] = (tmp[sel, :3] * al[sel] + o[sel, :3] * (1 - al[sel])).astype(np.uint8)
    o[sel, 3] = np.maximum(o[sel, 3], (tmp[sel, 3].astype(np.float32) * A / 255).astype(np.uint8))
    cv2.polylines(o, [_q(cam, up)], False, KOYU + (A,), max(3, int(14 * R / 175 * k)), cv2.LINE_AA)
    cv2.polylines(o, [_q(cam, dn)], False, KOYU + (A,), max(2, int(8 * R / 175 * k)), cv2.LINE_AA)
    for j in range(3, 22, 3):
        x, y = up[j]
        u = (j - 11.5) / 11.5
        cv2.line(o, tuple(_q(cam, [(x, y)])[0]), tuple(_q(cam, [(x + 30 * u * R / 175, y - 42 * R / 175)])[0]), KOYU + (A,), max(2, int(8 * R / 175 * k)), cv2.LINE_AA)


def gozler(o, cam, ix, A=255):
    for (x, y) in GOZLER: goz(o, cam, x, y, GR, ix, A)


def sicra(t, t0, a, b, d=.06):
    """t0'da a'dan b'ye hızlı sıçrama (d sn)."""
    return a + (b - a) * ease(min(1, max(0, (t - t0) / d)))


def karart(o, t, t0, t1, guc=.88):
    a = _fade(t, t0, t1, .05)
    if a <= 0: return
    lay = np.zeros_like(o); lay[:] = (8, 8, 14, 255)
    o[:] = (o.astype(np.float32) * (1 - guc * a) + lay.astype(np.float32) * guc * a).astype(np.uint8)


def _rr(x0, y0, x1, y1, r, n=6):
    pts = []
    for (cx, cy, a0) in [(x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)]:
        for a in np.linspace(a0, a0 + 90, n): pts.append((cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))))
    return pts


def _poly(o, cam, pts, renk, A=255, kont=6):
    q = _q(cam, pts)
    cv2.fillPoly(o, [q], renk + (A,), cv2.LINE_AA)
    if kont: cv2.polylines(o, [q], True, KOYU + (A,), max(2, int(kont * _sc(cam))), cv2.LINE_AA)


def mini_yuz(o, cam, cx, cy, s, ix, iz=0.0):
    """Küçük yüz (telefon ekranı / film karesi): ten ovali, saç, iki göz. iz>0 ise irisin arkasında hareket izi."""
    _poly(o, cam, [(cx + 150 * s * math.cos(a), cy + 190 * s * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40)], TENR, 255, 4)
    _poly(o, cam, [(cx + 150 * s * math.cos(a), cy - 40 * s + 160 * s * math.sin(a)) for a in np.linspace(math.pi * 1.02, math.pi * 1.98, 20)] + [(cx + 130 * s, cy - 70 * s), (cx - 130 * s, cy - 70 * s)], (74, 52, 40), 255, 0)
    for dx in (-62, 62):
        if iz > 0:
            for j in range(1, 5):
                goz(o, cam, cx + dx * s, cy, 50 * s, ix - iz * j * .22, int(255 * .18))
        goz(o, cam, cx + dx * s, cy, 50 * s, ix)


def telefon(o, cam, x, y, s, ekran):
    _poly(o, cam, _rr(x - 230 * s, y - 440 * s, x + 230 * s, y + 440 * s, 60 * s), (40, 44, 60), 255, 7)
    _poly(o, cam, _rr(x - 200 * s, y - 380 * s, x + 200 * s, y + 380 * s, 30 * s), (210, 230, 240), 255, 0)
    q = _q(cam, [(x, y - 410 * s)])[0]; k = _sc(cam)
    cv2.circle(o, (int(q[0]), int(q[1])), max(2, int(12 * s * k)), (90, 110, 150, 255), -1, cv2.LINE_AA)   # ön kamera
    ekran(o, cam)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    PL = []

    # 0) KANCA: aynadaki gözler, iki sıçrama; gözler hiç kaymadan yer değiştiriyor (tek büyük nesne: göz çifti).
    def ix0(t): return sicra(t, .75, -1, 1) if t < 1.35 else sicra(t, 1.35, 1, -1)
    PL.append(Plan(c[0], c[1], AYNA, [(0, 640, 960, 1.0), (c[1], 640, 960, 1.08)],
        efektler=[lambda o, t, cam: gozler(o, cam, ix0(t))]))

    # 1) Şimdi dene: sol gözüne bak, sonra sağ gözüne. Hedef halkaları.
    t_sol, t_sag = W('sol'), W('sağ')
    def ix1(t): return sicra(t, t_sag - .05, -1, 1) if t > t_sol - .1 else 0
    PL.append(Plan(c[1], c[2], AYNA, [(c[1], 640, 960, 1.1), (c[2], 640, 960, 1.18)],
        efektler=[lambda o, t, cam: gozler(o, cam, ix1(t)),
                  lambda o, t, cam: ef_etiket(o, t, c[1] + .1, c[2] + .1, (640, 560), 'şimdi dene!', cam, TURUNCU, 64),
                  lambda o, t, cam: ef_vurgu(o, t, t_sol - .1, c[2] + .1, (250, 820, 610, 1040), cam),
                  lambda o, t, cam: ef_etiket(o, t, t_sol - .1, c[2] + .1, (430, 1130), '1', cam, KOYU, 60),
                  lambda o, t, cam: ef_vurgu(o, t, t_sag - .1, c[2] + .1, (670, 820, 1030, 1040), cam),
                  lambda o, t, cam: ef_etiket(o, t, t_sag - .1, c[2] + .1, (850, 1130), '2', cam, KOYU, 60)]))

    # 2) Bakış atladı ama gözler kıpırdamamış gibi: yakın plan, iris anında yer değiştirir.
    t_at = W('atladı') - .05
    PL.append(Plan(c[2], c[3], AYNA, [(c[2], 640, 930, 1.35), (c[3], 640, 930, 1.45)],
        efektler=[lambda o, t, cam: gozler(o, cam, sicra(t, t_at, -1, 1, .01)),
                  lambda o, t, cam: ef_etiket(o, t, W('kıpırdamamış') - .1, c[3] + .1, (640, 700), 'kıpırdamadı mı?', cam, KIRMIZI, 60)]))

    # 3) Yanındaki biri gözlerinin oynadığını açıkça görür: banyoda Emre ve teyze.
    PL.append(Plan(c[3], c[4], BANYO, [(c[3], 640, 1120, 1.05), (c[4], 640, 1100, 1.12)],
        karakterler=[K('emre', 'dur', 470, 1900, 1080), K('teyze', 'dur', 960, 1920, 1000, flip=True)],
        efektler=[lambda o, t, cam: ef_ok(o, t, W('oynadığını') - .2, c[4] + .1, (900, 900), (560, 960), cam=cam, renk=SARI),
                  lambda o, t, cam: ef_etiket(o, t, W('açıkça') - .1, c[4] + .1, (960, 640), 'o görüyor!', cam, YESIL, 60)]))

    # 4) Göz sıçrarken beyin görüntüyü kapatıyor: iris yavaşça kayarken ekran kararır.
    t_s = W('sıçrarken') - .1
    t_k0, t_k1 = W('beyin') - .1, c[5] + .1
    def ix4(t): return -1 + 2 * ease(min(1, max(0, (t - t_k0) / (t_k1 - t_k0))))
    PL.append(Plan(c[4], c[5], AYNA, [(c[4], 640, 940, 1.2), (c[5], 640, 940, 1.28)],
        efektler=[lambda o, t, cam: gozler(o, cam, ix4(t) if t > t_s else -1),
                  lambda o, t, cam: ef_ok(o, t, t_s, t_k0 + .1, (330, 1180), (530, 1180), cam=cam, renk=SARI),
                  lambda o, t, cam: ef_ok(o, t, t_s, t_k0 + .1, (750, 1180), (950, 1180), cam=cam, renk=SARI),
                  lambda o, t, cam: karart(o, t, t_k0 + .15, t_k1, .8),
                  lambda o, t, cam: ef_etiket(o, t, t_k0 + .3, t_k1, (640, 640), 'görüntü kapalı', cam, KIRMIZI, 66)]))

    # 5) Kesinti saniyenin onda biri: zaman şeridinde kara boşluklar.
    BOS = [(.18, .23), (.47, .52), (.74, .79)]
    def ef5(o, t, cam):
        x0, x1, y = 170, 1110, 820
        u = min(1, (t - c[5]) / max(c[6] - c[5] - .2, .1))
        xe = x0 + (x1 - x0) * u
        _poly(o, cam, _rr(x0 - 12, y - 72, x1 + 12, y + 72, 30), (30, 40, 52), 255, 6)
        _poly(o, cam, [(x0, y - 55), (xe, y - 55), (xe, y + 55), (x0, y + 55)], SARI, 255, 0)
        for a, b in BOS:
            xa, xb = x0 + (x1 - x0) * a, x0 + (x1 - x0) * b
            if xa < xe: _poly(o, cam, [(xa, y - 55), (min(xb, xe), y - 55), (min(xb, xe), y + 55), (xa, y + 55)], (14, 12, 20), 255, 0)
        q = _q(cam, [(xe, y)])[0]; k = _sc(cam)
        cv2.circle(o, (int(q[0]), int(q[1])), int(22 * k), (255, 255, 255, 255), -1, cv2.LINE_AA)
    xb = 170 + 940 * .495
    PL.append(Plan(c[5], c[6], FILM, [(c[5], 640, 960, 1.0), (c[6], 640, 960, 1.05)],
        efektler=[ef5,
                  lambda o, t, cam: ef_etiket(o, t, c[5] + .1, c[6] + .1, (640, 640), 'gördüklerin', cam, KOYU, 56),
                  lambda o, t, cam: ef_ok(o, t, W('onda') - .2, c[6] + .1, (xb, 1060), (xb, 910), cam=cam, renk=KIRMIZI),
                  lambda o, t, cam: ef_etiket(o, t, W('onda') - .2, c[6] + .1, (xb, 1110), '0,1 sn', cam, KIRMIZI, 64)]))

    # 6) Bu sayede dünya her bakışta sarsılmıyor: banyoda Emre; sarsıntı önce gelir, sonra durur.
    t_h = W('her') - .05
    PL.append(Plan(c[6], c[7], BANYO, [(c[6], 640, 1000, 1.15), (c[7], 640, 1000, 1.2)],
        karakterler=[K('emre', 'dur', 640, 1900, 1080)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, t_h, W('sarsılmıyor') - .1, (640, 520), 'kesinti olmasa', cam, KIRMIZI, 54),
                  lambda o, t, cam: ef_etiket(o, t, W('sarsılmıyor') - .05, c[7] + .1, (640, 520), 'dünya sabit', cam, YESIL, 60)]))

    # 7) Film montajındaki kesme: üç kare, ortadaki (kayış) kesilip atılır.
    t_m = W('kesme') - .1
    def ef7(o, t, cam):
        k = _sc(cam)
        _poly(o, cam, [(110, 640), (1170, 640), (1170, 1080), (110, 1080)], (24, 22, 30), 255, 6)
        for x in range(140, 1170, 70):
            for y in (668, 1052):
                _poly(o, cam, _rr(x - 16, y - 12, x + 16, y + 12, 5), (220, 220, 210), 255, 0)
        sil = ease(min(1, max(0, (t - t_m - .3) / .35)))
        for i, (x, ix) in enumerate([(310, -1), (640, 0), (970, 1)]):
            dy = -260 * sil if i == 1 else 0
            A = int(255 * (1 - sil)) if i == 1 else 255
            if A <= 0: continue
            _poly(o, cam, [(x - 150, 710 + dy), (x + 150, 710 + dy), (x + 150, 1010 + dy), (x - 150, 1010 + dy)], (200, 214, 206), A, 4)
            mini_yuz(o, cam, x, 870 + dy, .66, ix, .6 if i == 1 else 0)
            if i == 1 and t > t_m:
                for a, b in (((x - 150, 720 + dy), (x + 150, 1000 + dy)), ((x + 150, 720 + dy), (x - 150, 1000 + dy))):
                    cv2.line(o, tuple(_q(cam, [a])[0]), tuple(_q(cam, [b])[0]), KIRMIZI + (A,), max(3, int(18 * k)), cv2.LINE_AA)
    PL.append(Plan(c[7], c[8], FILM, [(c[7], 640, 900, 1.02), (c[8], 640, 900, 1.08)],
        efektler=[ef7,
                  lambda o, t, cam: ef_etiket(o, t, t_m, c[8] + .1, (640, 520), 'kayış: kesildi', cam, KIRMIZI, 56)]))

    # 8) Telefonun ön kamerasında gözün kaydığı görünür: telefon ekranında yüz, iris izli kayar.
    t_f = W('kaydığını') - .1
    def ekran8(o, cam, t):
        u = ease(min(1, max(0, (t - t_f) / .45)))
        mini_yuz(o, cam, 640, 940, 1.15, -1 + 2 * u, .7 if 0 < u < 1 else 0)
    PL.append(Plan(c[8], c[9], FILM, [(c[8], 640, 960, 1.0), (c[9], 640, 950, 1.06)],
        efektler=[lambda o, t, cam: telefon(o, cam, 640, 960, 1.05, lambda o2, cam2: ekran8(o2, cam2, t)),
                  lambda o, t, cam: ef_etiket(o, t, t_f + .2, c[9] + .1, (640, 420), 'görünüyor!', cam, YESIL, 60)]))

    # 9) Kamera birazcık geç gösteriyor: iki şerit, göz hareketi ve ekrandaki hareket (gecikmeli).
    t_g = W('geç') - .2
    def ef9(o, t, cam):
        for (y, ad, gec) in ((700, 'göz', 0.0), (980, 'ekran', .5)):
            _poly(o, cam, _rr(160, y - 50, 1120, y + 50, 26), (30, 40, 52), 255, 5)
            u = ease(min(1, max(0, (t - t_g - gec) / .35)))
            xs = 300 + 500 * gec
            if t > t_g + gec - .02:
                _poly(o, cam, _rr(xs, y - 36, xs + 260 * max(u, .05), y + 36, 18), TURUNCU if gec else SARI, 255, 0)
        ef_etiket(o, t, c[9] + .1, c[10] + .1, (300, 600), 'gözün', cam, KOYU, 48)
        ef_etiket(o, t, c[9] + .1, c[10] + .1, (300, 880), 'telefon', cam, KOYU, 48)
    PL.append(Plan(c[9], c[10], FILM, [(c[9], 640, 900, 1.0), (c[10], 640, 900, 1.05)],
        efektler=[ef9,
                  lambda o, t, cam: ef_ok(o, t, t_g + .3, c[10] + .1, (430, 1110), (700, 1110), cam=cam, renk=KIRMIZI),
                  lambda o, t, cam: ef_etiket(o, t, t_g + .3, c[10] + .1, (900, 1110), 'gecikme', cam, KIRMIZI, 56)]))

    # 10) Döngü: aynadaki gözlere dön, sıçrama anı kararıp geri gelir.
    t_kp = W('kesip') - .1
    def ix10(t): return sicra(t, t_kp + .05, -1, 1, .01)
    PL.append(Plan(c[10], son, AYNA, [(c[10], 640, 960, 1.08), (son - .6, 640, 960, 1.01), (son, 640, 960, 1.0)],
        efektler=[lambda o, t, cam: gozler(o, cam, ix10(t)),
                  lambda o, t, cam: karart(o, t, t_kp, t_kp + .12, .95)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:11]]
    cues.append({'t': round(t_m + .3, 3), 'type': 'boom'})
    return {
        'planlar': PL,
        'sure': son,
        'kapak': {'ust': 'aynada kendi', 'dev': 'gözünü', 'alt': 'kayarken neden göremezsin?', 'until': 1.45, 'y': .15},
        'sarsinti': [(t_h + .1, 14), (t_h + .45, 14)],
        'kartlar': [(c[5] + .3, c[6] - .05, 'Kaynak: Freiburg Üniv. (M. Bach)', 'Kesinti yaklaşık 0,1 saniye', .6)],
        'altyazi_y': .71,
        'cues': cues,
    }
