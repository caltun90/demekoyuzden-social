# Metro tünelini yerin altında nasıl kazıyorlar? (11 Aralık 2026, 12:00) : çizgi stili, kalıp B (gündelik mühendislik).
# Görseller: arkaplan/metro-sehir-kesit.png, metro-kesici-kafa.png, metro-segment.png, metro-tbm-kesit.png (yatay, 2880x1920)
# (gorsel/istek/12-metro-kulak.json). Kesici kafanın dönüşü kodla çizilen dönen yaylarla gösterilir.
import math, random
import numpy as np, cv2
from motor import Plan, ef_ok, ef_vurgu, etiket_img, over_paste, _fade, ease

SEHIR, KAFA, SEGMENT, TBM = 'metro-sehir-kesit.png', 'metro-kesici-kafa.png', 'metro-segment.png', 'metro-tbm-kesit.png'
SEHIR_KAFA = (1045, 1365)                 # şehir kesitinde kesici kafa
KAFA_MERKEZ, KAFA_R = (629, 939), 640     # önden kesici kafa
PARCA, HALKA = (661, 576), (1180, 1100)   # segment görseli: taşınan parça, tünel ortası
ODA, HELEZON, BANT, PISTON, AYNA = (2154, 939), (1536, 939), (1280, 1195), (405, 939), (2560, 939)
TOPRAK_YOLU = [(2050, 900), (1800, 930), (1550, 930), (1300, 1120), (1050, 1300)]
SARI, KIRMIZI, YESIL, KOYU, KAHVE = (255, 214, 64), (226, 62, 52), (46, 160, 92), (30, 22, 44), (140, 90, 50)


def ef_etiket(o, t, t0, t1, xy, yazi, cam, zemin=KOYU, size=60):
    a = _fade(t, t0, t1, .18)
    if a <= 0: return
    q = cam(np.array([xy], np.float32))[0]
    img = etiket_img(yazi, size, (255, 255, 255), zemin)
    k = 1 + .18 * (1 - ease((t - t0) / .2))
    if k > 1.005: img = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR)
    over_paste(o, img, q[0], q[1], a)


def ef_donen(o, t, t0, t1, mer, r, cam, hiz=1.6):
    """Kesici kafanın çevresinde dönen sarı yaylar (dönüş hissi)."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    q = cam(np.array([mer, (mer[0] + r, mer[1])], np.float32)); c = tuple(q[0].astype(int)); rr = int(np.linalg.norm(q[1] - q[0]))
    A = int(230 * a); b = math.degrees(t * hiz)
    for k in range(4):
        s = b + k * 90
        cv2.ellipse(o, c, (rr, rr), 0, s, s + 40, (20, 14, 30, A), 26, cv2.LINE_AA)
        cv2.ellipse(o, c, (rr, rr), 0, s, s + 40, SARI + (A,), 14, cv2.LINE_AA)
    # ok ucu: yayın sonunda dönüş yönü
    for k in range(4):
        ang = math.radians(b + k * 90 + 40)
        p = (int(c[0] + rr * math.cos(ang)), int(c[1] + rr * math.sin(ang)))
        d = (-math.sin(ang), math.cos(ang))
        tip = (int(p[0] + d[0] * 40), int(p[1] + d[1] * 40))
        cv2.arrowedLine(o, p, tip, SARI + (A,), 14, cv2.LINE_AA, tipLength=1.0)


def ef_tas(o, t, t0, t1, mer, r, cam, n=14):
    """Kesici kafanın kenarından fırlayan küçük taşlar."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    rnd = random.Random(7); A = int(255 * a)
    for i in range(n):
        ang = rnd.uniform(0, 2 * math.pi); sp = rnd.uniform(.6, 1.2); ph = ((t - t0) * sp + rnd.random()) % 1
        d = r * (.92 + .35 * ph)
        p = (mer[0] + math.cos(ang) * d, mer[1] + math.sin(ang) * d - 60 * ph)
        q = cam(np.array([p], np.float32))[0]; s = int(10 + 8 * rnd.random())
        cv2.circle(o, (int(q[0]), int(q[1])), s + 4, (20, 14, 30, int(A * (1 - ph))), -1, cv2.LINE_AA)
        cv2.circle(o, (int(q[0]), int(q[1])), s, KAHVE + (int(A * (1 - ph)),), -1, cv2.LINE_AA)


def _yol(P, u):
    P = np.array(P, np.float32); seg = np.linalg.norm(P[1:] - P[:-1], axis=1); cum = np.concatenate([[0], np.cumsum(seg)])
    d = u * cum[-1]; j = int(np.clip(np.searchsorted(cum, d) - 1, 0, len(seg) - 1))
    return P[j] + (P[j + 1] - P[j]) * ((d - cum[j]) / max(seg[j], 1e-6))


def ef_akis(o, t, t0, t1, yol, cam, n=8, hiz=.7):
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    A = int(255 * a)
    for i in range(n):
        q = cam(np.array([_yol(yol, ((t - t0) * hiz + i / n) % 1)], np.float32))[0]
        cv2.circle(o, (int(q[0]), int(q[1])), 30, (20, 14, 30, A), -1, cv2.LINE_AA)
        cv2.circle(o, (int(q[0]), int(q[1])), 23, KAHVE + (A,), -1, cv2.LINE_AA)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    P = []

    # 0) KANCA: şehir kesiti, yerin altında dönen kesici kafa. Kapak binaların üstünde.
    P.append(Plan(c[0], c[1], SEHIR, [(0, 640, 1080, 1.05), (c[1], 760, 1180, 1.2)],
        efektler=[lambda o, t, cam: ef_donen(o, t, -.3, c[1] + .2, SEHIR_KAFA, 190, cam, hiz=2.2),
                  lambda o, t, cam: ef_tas(o, t, -.3, c[1] + .2, SEHIR_KAFA, 180, cam, n=8)]))

    # 1) Önden bakınca tünel genişliğinde dönen kesici kafa.
    P.append(Plan(c[1], c[2], KAFA, [(c[1], 629, 939, 1.25), (c[2], 629, 939, 1.05)],
        efektler=[lambda o, t, cam: ef_donen(o, t, c[1], c[2] + .1, KAFA_MERKEZ, KAFA_R, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('kesici') - .1, c[2] + .1, (629, 1720), 'kesici kafa', cam, KOYU, 60)]))

    # 2) Dişler toprağı ve kayayı kazır: kenardaki dişlere yakın plan, fırlayan taşlar.
    P.append(Plan(c[2], c[3], KAFA, [(c[2], 629, 939, 1.05), (W('dişler'), 980, 600, 1.8), (c[3], 1000, 580, 1.9)],
        efektler=[lambda o, t, cam: ef_donen(o, t, c[2], c[3] + .1, KAFA_MERKEZ, KAFA_R, cam),
                  lambda o, t, cam: ef_tas(o, t, W('dişler') - .2, c[3] + .1, KAFA_MERKEZ, KAFA_R, cam)]))

    # 3) Asıl sorun tünelin çökmemesi: şehir kesitinde yüzeyden tünele kırmızı oklar.
    P.append(Plan(c[3], c[4], SEHIR, [(c[3], 640, 900, 1.1), (c[4], 700, 1000, 1.15)],
        efektler=[lambda o, t, cam: ef_ok(o, t, W('çökmemesi') - .3, c[4] + .1, (430, 760), (430, 1120), cam=cam, renk=KIRMIZI, kalin=22),
                  lambda o, t, cam: ef_ok(o, t, W('çökmemesi') - .2, c[4] + .1, (850, 760), (850, 1120), cam=cam, renk=KIRMIZI, kalin=22),
                  lambda o, t, cam: ef_etiket(o, t, W('çökmemesi') - .1, c[4] + .1, (640, 920), 'çökmemeli', cam, KIRMIZI, 62)]))

    # 4) Kazdığı toprağı önünde basınçla tutar: yan kesitte basınç odası.
    P.append(Plan(c[4], c[5], TBM, [(c[4], 2200, 960, 1.05), (W('basınçla'), 2250, 940, 1.25), (c[5], 2260, 940, 1.3)],
        efektler=[lambda o, t, cam: ef_vurgu(o, t, W('toprağı') - .1, c[5] + .1, (1960, 480, 2350, 1400), cam),
                  lambda o, t, cam: ef_ok(o, t, W('basınçla') - .1, c[5] + .1, (2200, 940), (2470, 940), 'basınç', cam, renk=SARI,
                                          yazi_yeri=(2200, 1520), kalin=22)]))

    # 5) Kazılan toprak helezon ve bantla arkaya taşınır.
    P.append(Plan(c[5], c[6], TBM, [(c[5], 2000, 960, 1.15), (W('bantla'), 1500, 1000, 1.1), (c[6], 1350, 1050, 1.15)],
        efektler=[lambda o, t, cam: ef_akis(o, t, c[5], c[6] + .1, TOPRAK_YOLU, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('helezonla') - .1, c[6] + .1, (1540, 540), 'helezon', cam, KOYU, 56),
                  lambda o, t, cam: ef_etiket(o, t, W('bantla') - .1, c[6] + .1, (1250, 1450), 'bant', cam, KOYU, 56)]))

    # 6) Robot kol kavisli beton parçaları yerleştirir.
    P.append(Plan(c[6], c[7], SEGMENT, [(c[6], 640, 900, 1.05), (W('kavisli') - .1, 680, 640, 1.5), (c[7], 680, 620, 1.6)],
        efektler=[lambda o, t, cam: ef_vurgu(o, t, W('beton') - .1, c[7] + .1, (480, 480, 860, 700), cam),
                  lambda o, t, cam: ef_etiket(o, t, W('beton') - .05, c[7] + .1, (680, 860), 'beton parça', cam, KOYU, 56)]))

    # 7) Parçalar halka olur, halkalar dizilip tüneli örer: tünelin derinine bakış.
    P.append(Plan(c[7], c[8], SEGMENT, [(c[7], 680, 700, 1.3), (c[8], 1050, 1050, 1.15)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('halka') - .1, c[8] + .1, (1050, 640), 'halka halka tünel', cam, KOYU, 56)]))

    # 8) Halkalara pistonlarla dayanıp kendini ileri iter.
    P.append(Plan(c[8], c[9], TBM, [(c[8], 500, 960, 1.05), (W('pistonlarla') - .1, 420, 940, 1.3), (c[9], 560, 940, 1.15)],
        efektler=[lambda o, t, cam: ef_vurgu(o, t, W('pistonlarla') - .1, c[9] + .1, (300, 600, 520, 1280), cam),
                  lambda o, t, cam: ef_ok(o, t, W('ileri') - .15, c[9] + .1, (620, 1460), (1000, 1460), 'ileri', cam, renk=YESIL,
                                          yazi_yeri=(810, 1560), kalin=22)]))

    # 9) Kazar, örer, iter; sonra baştan: hızlı üç kesme.
    t_or, t_it = W('örer', 2) - .05, W('iter', 2) - .05
    P.append(Plan(c[9], t_or, KAFA, [(c[9], 629, 939, 1.15), (t_or, 629, 939, 1.2)],
        efektler=[lambda o, t, cam: ef_donen(o, t, c[9], t_or + .1, KAFA_MERKEZ, KAFA_R, cam, hiz=3)]))
    P.append(Plan(t_or, t_it, SEGMENT, [(t_or, 680, 640, 1.4), (t_it, 680, 640, 1.45)]))
    P.append(Plan(t_it, c[10], TBM, [(t_it, 1300, 960, 1.0), (c[10], 1500, 960, 1.0)],
        efektler=[lambda o, t, cam: ef_ok(o, t, t_it, c[10] + .1, (900, 1460), (1500, 1460), cam=cam, renk=YESIL, kalin=22)]))

    # 10) Döngü: kancadaki kadraj. Tüneli kazan makine, arkasında tüneli de kendisi örüyor.
    P.append(Plan(c[10], son, SEHIR, [(c[10], 760, 1180, 1.2), (son, 640, 1080, 1.05)],
        efektler=[lambda o, t, cam: ef_donen(o, t, c[10], son + 1, SEHIR_KAFA, 190, cam, hiz=2.2),
                  lambda o, t, cam: ef_etiket(o, t, W('örüyor') - .3, son + 1, (520, 1560), 'tüneli de kendisi örüyor', cam, YESIL, 54)]))

    vur = [W('kazır') + .05, t_or, t_it]
    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:-1]] + [{'t': round(t_or, 3), 'type': 'whoosh'}, {'t': round(t_it, 3), 'type': 'whoosh'}]
    cues += [{'t': round(W('kazır') + .05, 3), 'type': 'boom'}]
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'yerin altında', 'dev': 'metro', 'alt': 'nasıl kazılıyor?', 'until': 1.6, 'y': .15},
        'sarsinti': [(W('kazır') + .05, 10), (t_it, 8)],
        'kartlar': [(W('basınçla') - .3, c[5] - .05, 'Metrolinx', 'zeminle eşit basınçla toprağı tutar', .56)],
        'altyazi_y': .71,
        'cues': cues,
    }
