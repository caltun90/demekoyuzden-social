# Gökdelenin tepesinde neden dev bir top var? (14 Aralık 2026, 12:00) : çizgi stili, kalıp B (mühendislik).
# Görseller: arkaplan/gokdelen-kesit.png, gokdelen-sehir.png, gokdelen-ofis.png (gorsel/istek/2026-12-14-gokdelen-kulak-a.json);
# karakter/emre/basi-donen.png. Dev top (sarkaç), halatları, salınımı, rüzgâr ve ısı kodla çizilir.
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, ef_hiz_cizgileri, ef_yukselen, _fade, ease
from yardimci import ef_etiket

KESIT, SEHIR, OFIS = 'gokdelen-kesit.png', 'gokdelen-sehir.png', 'gokdelen-ofis.png'
ASKI_Y = 470                   # çelik çerçevenin alt kenarı (halatlar buradan iner)
TOP_X, TOP_Y, TOP_R = 640, 1020, 215
PISTON = (420, 1300, 870, 1720)
KULE_X, KULE_TEPE = 640, 300
SARI, KIRMIZI, YESIL, KOYU, MAVI, TURUNCU = (255, 214, 64), (226, 62, 52), (46, 160, 92), (30, 22, 44), (40, 110, 200), (255, 140, 40)
CIZGI = (52, 34, 30)


def top_ciz(o, cam, dx, a=1.0, olcek=1.0):
    """Dev çelik top: halatlar, altın gövde, kat bantları, gölge ve parlama. dx: asılı noktaya göre yatay kayma (dünya)."""
    if a <= 0: return
    A = int(255 * a)
    cx, cy, r = TOP_X + dx, TOP_Y, TOP_R * olcek
    for ax in (470, 570, 710, 810):
        bx = cx + (ax - TOP_X) * .45
        q = cam(np.array([(ax, ASKI_Y), (bx, cy - r * .82)], np.float32)).astype(int)
        cv2.line(o, tuple(q[0]), tuple(q[1]), CIZGI + (A,), 16, cv2.LINE_AA)
        cv2.line(o, tuple(q[0]), tuple(q[1]), (150, 150, 160, A), 7, cv2.LINE_AA)
    q = cam(np.array([(cx, cy), (cx + r, cy)], np.float32))
    c = tuple(q[0].astype(int)); R = int(abs(q[1][0] - q[0][0]))
    cv2.circle(o, c, R + 9, CIZGI + (A,), -1, cv2.LINE_AA)
    cv2.circle(o, c, R, (236, 182, 58, A), -1, cv2.LINE_AA)
    # sağ alt gölge (tek ton)
    m = np.zeros(o.shape[:2], np.uint8)
    cv2.circle(m, c, R, 255, -1, cv2.LINE_AA); cv2.circle(m, (c[0] - int(R * .22), c[1] - int(R * .22)), int(R * 1.02), 0, -1, cv2.LINE_AA)
    o[m > 0] = (198, 138, 40, A)
    # kat bantları (kaynaklı çelik plakalar)
    for k in range(-3, 4):
        yy = c[1] + int(k * R * .26)
        w = int(math.sqrt(max(0, R * R - (yy - c[1]) ** 2)))
        if w > 8: cv2.line(o, (c[0] - w + 6, yy), (c[0] + w - 6, yy), (168, 112, 34, A), 4, cv2.LINE_AA)
    cv2.ellipse(o, (c[0] - int(R * .42), c[1] - int(R * .45)), (int(R * .22), int(R * .12)), -35, 0, 360, (255, 246, 210, A), -1, cv2.LINE_AA)


def salinim(t, genlik=60, periyot=2.2, faz=0.0):
    return genlik * math.sin(2 * math.pi * t / periyot + faz)


def ef_cift_ok(o, t, t0, t1, mer, yari, cam, renk=(255, 255, 255)):
    """Yatay çift başlı ok (sallanma genliği); yari: dünya pikseli, sabit ya da fonksiyon(t)."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    h = yari(t) if callable(yari) else yari
    q = cam(np.array([(mer[0] - h, mer[1]), (mer[0] + h, mer[1])], np.float32)).astype(int)
    A = int(255 * a)
    for p0, p1 in ((q[0], q[1]), (q[1], q[0])):
        m = ((p0 + p1) / 2).astype(int)
        cv2.arrowedLine(o, tuple(m), tuple(p1), KOYU + (A,), 28, cv2.LINE_AA, tipLength=.35)
        cv2.arrowedLine(o, tuple(m), tuple(p1), renk + (A,), 16, cv2.LINE_AA, tipLength=.35)


def ef_su(o, t, t0, t1, xy, cam):
    """Bardaktaki suyun çalkalanması: bardağın üstünde sallanan dalga çizgileri."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    A = int(255 * a)
    for k in range(2):
        pts = [(xy[0] - 70 + i * 10, xy[1] - 40 - k * 34 + 12 * math.sin(t * 9 + i * .6 + k)) for i in range(15)]
        q = cam(np.array(pts, np.float32)).astype(np.int32)
        cv2.polylines(o, [q], False, KOYU + (A,), 14, cv2.LINE_AA)
        cv2.polylines(o, [q], False, (120, 200, 255, A), 7, cv2.LINE_AA)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]

    def kam_salinim(t0, t1, x, y, z, genlik, periyot=2.4):
        n = max(2, int((t1 - t0) / .1))
        return [(t0 + (t1 - t0) * i / n, x + salinim(t0 + (t1 - t0) * i / n, genlik, periyot), y, z) for i in range(n + 1)]

    P = []
    # 0) KANCA: atriumda sallanan dev top, tek büyük nesne. Kapak üstte.
    P.append(Plan(c[0], c[1], KESIT, [(0, 640, 1000, 1.22), (c[1], 640, 980, 1.3)],
        efektler=[lambda o, t, cam: top_ciz(o, cam, salinim(t, 55))]))

    # 1) Rüzgâr ve deprem binayı yana iter, tepe salınır: kule sallanır (kamera), rüzgâr çizgileri, çift ok.
    P.append(Plan(c[1], c[2], SEHIR, kam_salinim(c[1], c[2], 640, 760, 1.15, 14),
        efektler=[lambda o, t, cam: [ef_hiz_cizgileri(o, t, p, 1, cam, n=3) for p in ((300, 500), (260, 900), (1000, 700), (980, 1100))],
                  lambda o, t, cam: ef_etiket(o, t, W('Rüzgâr') - .05, c[2] + .1, (330, 640), 'rüzgâr', cam, MAVI, 60),
                  lambda o, t, cam: ef_etiket(o, t, W('deprem') - .05, c[2] + .1, (950, 1000), 'deprem', cam, KIRMIZI, 60),
                  lambda o, t, cam: ef_cift_ok(o, t, W('tepesi') - .1, c[2] + .1, (KULE_X, KULE_TEPE + 120), 190, cam, SARI)]))

    # 2) Bina dayanır ama üst katta su çalkalanır, insanın başı döner: ofiste başı dönen Emre, çalkalanan bardak.
    P.append(Plan(c[2], c[3], OFIS, [(c[2], 820, 1250, 1.25), (c[3], 800, 1220, 1.3)],
        karakterler=[K('emre', 'basi-donen', 600, 1840, 1200, hareket='titre')],
        efektler=[lambda o, t, cam: ef_su(o, t, W('bardaktaki') - .2, c[3] + .1, (1180, 1190), cam),
                  lambda o, t, cam: ef_etiket(o, t, W('dayanır') - .1, c[3] + .1, (700, 560), 'bina dayanır', cam, YESIL, 58),
                  lambda o, t, cam: ef_etiket(o, t, W('başı') - .1, c[3] + .1, (700, 690), 'ama baş döner', cam, KIRMIZI, 58)]))

    # 3) Çözüm: tepeye asılmış dev bir sarkaç. Geniş kesit, top büyüyerek belirir.
    P.append(Plan(c[3], c[4], KESIT, [(c[3], 640, 960, 1.0), (c[4], 640, 980, 1.08)],
        efektler=[lambda o, t, cam: top_ciz(o, cam, salinim(t, 40), a=ease(min(1, max(0, (t - W('tepeye')) / .35))),
                                            olcek=.85 + .15 * ease(min(1, max(0, (t - W('tepeye')) / .35)))),
                  lambda o, t, cam: ef_etiket(o, t, W('sarkaç') - .1, c[4] + .1, (640, 330), 'dev sarkaç', cam, KOYU, 66)]))

    # 4) Taipei 101'deki top 660 ton: topa yakın plan, rakam etiketi.
    P.append(Plan(c[4], c[5], KESIT, [(c[4], 640, 1000, 1.25), (c[5], 640, 1020, 1.45)],
        efektler=[lambda o, t, cam: top_ciz(o, cam, salinim(t, 35)),
                  lambda o, t, cam: ef_etiket(o, t, W('Taipei') - .1, c[5] + .1, (640, 700), 'Taipei 101', cam, MAVI, 58),
                  lambda o, t, cam: ef_etiket(o, t, W('660') - .1, c[5] + .1, (640, 1020), '660 ton', cam, KIRMIZI, 84)]))

    # 5) Bina bir yana yatınca top öbür yana sallanır ve binayı geri çeker: kamera binayı sola kaydırır, top sağa kalır.
    t_yat, t_obur, t_geri = W('yatınca') - .1, W('öbür') - .1, W('geri') - .1
    def bina_d(t):  # binanın sola kayması (dünya pikseli, + = sola)
        if t < t_yat: return 0
        if t < t_geri: return 70 * ease(min(1, (t - t_yat) / .6))
        return 70 * (1 - ease(min(1, (t - t_geri) / .8)))
    def top_d(t):   # topun bina içindeki yeri: bina sola gidince sağa
        if t < t_obur: return 0
        if t < t_geri: return 110 * ease(min(1, (t - t_obur) / .5))
        return 110 * (1 - ease(min(1, (t - t_geri) / .8)))
    kam5 = [(c[5] + (c[6] - c[5]) * i / 40, 640 + bina_d(c[5] + (c[6] - c[5]) * i / 40), 1000, 1.08) for i in range(41)]
    P.append(Plan(c[5], c[6], KESIT, kam5,
        efektler=[lambda o, t, cam: top_ciz(o, cam, top_d(t)),
                  lambda o, t, cam: ef_ok(o, t, t_yat, t_geri, (1010, 300), (760, 300), cam=cam, renk=KIRMIZI, kalin=22),
                  lambda o, t, cam: ef_etiket(o, t, t_yat + .1, t_geri, (1010, 200), 'bina', cam, KIRMIZI, 54),
                  lambda o, t, cam: ef_ok(o, t, t_obur, c[6] + .1, (640, 720), (900, 720), cam=cam, renk=SARI, kalin=22),
                  lambda o, t, cam: ef_etiket(o, t, t_obur + .1, c[6] + .1, (770, 630), 'top', cam, KOYU, 54),
                  lambda o, t, cam: ef_etiket(o, t, t_geri, c[6] + .1, (640, 300), 'geri çeker', cam, YESIL, 60)]))

    # 6) Altındaki pistonlar salınımı frenleyip enerjisini ısıya çevirir: pistonlara yakın, ısı dalgaları.
    P.append(Plan(c[6], c[7], KESIT, [(c[6], 640, 1300, 1.3), (c[7], 640, 1420, 1.5)],
        efektler=[lambda o, t, cam: top_ciz(o, cam, salinim(t, 25)),
                  lambda o, t, cam: ef_vurgu(o, t, W('pistonlar') - .1, c[7] + .1, PISTON, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('pistonlar') - .05, c[7] + .1, (640, 1780), 'pistonlar', cam, KOYU, 58),
                  lambda o, t, cam: ef_yukselen(o, t, [(495, 1340), (640, 1310), (790, 1340)], W('ısıya') - .3, c[7] + .1, guc=1.0, renk=TURUNCU, cam=cam, boy=200),
                  lambda o, t, cam: ef_etiket(o, t, W('ısıya') - .1, c[7] + .1, (640, 1240), 'ısı', cam, TURUNCU, 70)]))

    # 7) Yapımcısına göre sallanma yüzde 40'a kadar azalıyor: kule, küçülen çift ok.
    t_az = W('azalıyor') - .2
    P.append(Plan(c[7], c[8], SEHIR, kam_salinim(c[7], c[8], 640, 640, 1.2, 6, 2.6),
        efektler=[lambda o, t, cam: ef_cift_ok(o, t, c[7] + .1, c[8] + .1, (KULE_X, KULE_TEPE + 160),
                                               lambda tt: 200 - 80 * ease(min(1, max(0, (tt - t_az) / .6))), cam, SARI),
                  lambda o, t, cam: ef_etiket(o, t, W('kırka') - .1, c[8] + .1, (KULE_X, 220), "%40'a kadar az", cam, YESIL, 62)]))

    # 8) Döngü: kancadaki kadraj. Top süs değil, denge ağırlığı.
    P.append(Plan(c[8], son, KESIT, [(c[8], 640, 980, 1.3), (son, 640, 1000, 1.22)],
        efektler=[lambda o, t, cam: top_ciz(o, cam, salinim(t, 55)),
                  lambda o, t, cam: ef_etiket(o, t, W('denge') - .2, son + 1, (640, 1420), 'denge ağırlığı', cam, YESIL, 64)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:-1]]
    cues += [{'t': round(W('deprem') + .05, 3), 'type': 'boom'}]
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'gökdelenin tepesinde', 'dev': 'top', 'alt': 'neden asılı?', 'until': 1.75, 'y': .15},
        'sarsinti': [(W('deprem') + .05, 10)],
        'kartlar': [(W('660') - .1, c[5] - .05, 'Guinness Dünya Rekorları', 'dünyanın en büyük sönümleyici sarkacı', .56),
                    (W('Yapımcısına') - .1, c[8] - .05, 'A+H (sönümleyicinin üreticisi)', "binanın hareketi %40'a kadar azalıyor", .56)],
        'altyazi_y': .71,
        'cues': cues,
    }
