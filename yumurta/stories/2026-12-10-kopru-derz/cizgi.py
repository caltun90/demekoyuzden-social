# Köprüler yazın neden uzar? (10 Aralık 2026, 12:00) : çizgi stili, kalıp B (gündelik mühendislik).
# Görseller: arkaplan/kopru-yaz.png, kopru-kambur.png (komik an: kamburlaşan köprü), kopru-derz.png, kopru-mesnet.png
# (gorsel/istek/11-kopru-parmak.json). Yatay görseller dünyada 2880x1920.
import math
import numpy as np, cv2
from motor import Plan, ef_ok, ef_vurgu, etiket_img, over_paste, _fade, ease

YAZ, KAMBUR, DERZ, MESNET = 'kopru-yaz.png', 'kopru-kambur.png', 'kopru-derz.png', 'kopru-mesnet.png'
TABLIYE_Y = 1015                         # kopru-yaz: yol hizası
KAMBUR_YUZ, CATLAK_SOL, CATLAK_SAG = (1392, 930), (232, 1189), (2611, 1189)
DISLER = (0, 1040, 1280, 1300)           # kopru-derz: dişli derz satırı
TEKER = (364, 900)
MESNET_DIS, MAKARA = (755, 781), (573, 1302)
SARI, KIRMIZI, YESIL, KOYU = (255, 214, 64), (226, 62, 52), (46, 160, 92), (30, 22, 44)


def ef_etiket(o, t, t0, t1, xy, yazi, cam, zemin=KOYU, size=60):
    a = _fade(t, t0, t1, .18)
    if a <= 0: return
    q = cam(np.array([xy], np.float32))[0]
    img = etiket_img(yazi, size, (255, 255, 255), zemin)
    k = 1 + .18 * (1 - ease((t - t0) / .2))
    if k > 1.005: img = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR)
    over_paste(o, img, q[0], q[1], a)


def ef_cift_ok(o, t, t0, t1, p0, p1, cam, renk=SARI, nabiz=True):
    """İki uçlu ok (uzunluk farkı); nabız gibi hafifçe uzayıp kısalır."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    c = (np.array(p0, np.float32) + np.array(p1, np.float32)) / 2
    k = 1 + (.05 * math.sin(t * 6) if nabiz else 0)
    P = cam(np.array([c + (np.array(p0) - c) * k, c + (np.array(p1) - c) * k], np.float32)).astype(int)
    A = int(255 * a)
    for u, v in ((P[0], P[1]), (P[1], P[0])):
        m = ((u + v) // 2)
        cv2.arrowedLine(o, tuple(m), tuple(v), (20, 14, 30, A), 32, cv2.LINE_AA, tipLength=.25)
        cv2.arrowedLine(o, tuple(m), tuple(v), renk + (A,), 18, cv2.LINE_AA, tipLength=.25)


def ef_sicak(o, t, t0, t1, xs, y, cam):
    """Tabliyeden yükselen sıcaklık dalgaları."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    A = int(200 * a)
    for i, x in enumerate(xs):
        ph = ((t - t0) * .8 + i * .3) % 1
        pts = [(x + 18 * math.sin(k * .9 + t * 5 + i), y - 40 - ph * 160 - k * 22) for k in range(8)]
        q = cam(np.array(pts, np.float32)).astype(np.int32)
        cv2.polylines(o, [q], False, (255, 150, 60, int(A * (1 - ph))), 9, cv2.LINE_AA)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    P = []

    # 0) KANCA: güneşte çelik köprü, tabliye boyunca nabız gibi atan "+48 cm" oku. Kapak gökyüzünde.
    P.append(Plan(c[0], c[1], YAZ, [(0, 1440, 1040, 1.0), (c[1], 1500, 1020, 1.05)],
        efektler=[lambda o, t, cam: ef_cift_ok(o, t, -.3, c[1] + .2, (1000, TABLIYE_Y + 165), (1980, TABLIYE_Y + 165), cam),
                  lambda o, t, cam: ef_etiket(o, t, .9, c[1] + .2, (1490, TABLIYE_Y + 545), 'yazın +48 cm', cam, KOYU, 64)]))

    # 1) Çelik ısınınca genleşir: kafes kirişe yakınlaşma, sıcaklık dalgaları.
    P.append(Plan(c[1], c[2], YAZ, [(c[1], 1500, 1000, 1.1), (W('genleşir'), 1650, 900, 1.5), (c[2], 1680, 880, 1.6)],
        efektler=[lambda o, t, cam: ef_sicak(o, t, c[1], c[2] + .1, [1450, 1620, 1790, 1960], 760, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('genleşir') - .1, c[2] + .1, (1700, 1240), 'çelik ısınınca uzar', cam, KIRMIZI, 54)]))

    # 2) Bir kilometrelik köprüde toplanır: köprü boyunca soldan sağa kayan kamera.
    P.append(Plan(c[2], c[3], YAZ, [(c[2], 620, 1000, 1.0), (c[3], 2260, 1000, 1.0)],
        efektler=[lambda o, t, cam: ef_cift_ok(o, t, W('kilometrelik') - .2, c[3] + .1, (120, 1180), (2760, 1180), cam, nabiz=False),
                  lambda o, t, cam: ef_etiket(o, t, W('kilometrelik') - .1, c[3] + .1, (1440, 1560), '1 km çelik köprü', cam, KOYU, 60)]))

    # 3) 40 derecelik fark, yaklaşık 48 santim.
    P.append(Plan(c[3], c[4], YAZ, [(c[3], 2260, 1000, 1.0), (c[4], 2200, 1050, 1.1)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('derecelik') - .3, c[4] + .1, (2200, 560), 'kıştan yaza 40 °C', cam, KOYU, 60),
                  lambda o, t, cam: ef_etiket(o, t, W('santim') - .3, c[4] + .1, (2200, 1560), 'yaklaşık 48 cm uzar', cam, KIRMIZI, 76)]))

    # 4) İki ucu sımsıkı sabit olsaydı? Kamburlaşmış köprünün sabit ucu, duvar.
    P.append(Plan(c[4], c[5], KAMBUR, [(c[4], 520, 1050, 1.35), (c[5], 480, 1080, 1.45)],
        efektler=[lambda o, t, cam: ef_vurgu(o, t, W('sabit') - .2, c[5] + .1, (60, 1000, 420, 1380), cam, KIRMIZI),
                  lambda o, t, cam: ef_etiket(o, t, W('sabit') - .1, c[5] + .1, (300, 820), 'uçlar sabit', cam, KOYU, 56)]))

    # 5) Uzayan çelik itecek yer bulamaz, köprü kamburlaşır ya da çatlar (komik an).
    tk = W('kamburlaşır')
    P.append(Plan(c[5], c[6], KAMBUR, [(c[5], 600, 1060, 1.2), (tk - .1, 1392, 960, 1.05), (W('çatlar') - .1, 1392, 960, 1.0),
                                        (c[6], 1392, 960, 1.0)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, tk, c[6] + .1, (1392, 560), 'kamburlaştı!', cam, KIRMIZI, 64),
                  lambda o, t, cam: ef_vurgu(o, t, W('çatlar') - .1, c[6] + .1, (60, 1000, 420, 1380), cam, KIRMIZI),
                  lambda o, t, cam: ef_vurgu(o, t, W('çatlar') - .1, c[6] + .1, (2460, 1000, 2820, 1380), cam, KIRMIZI)]))

    # 6) Köprünün ucunda demir dişler: genleşme derzi (kesitte köprü ucu).
    P.append(Plan(c[6], c[7], MESNET, [(c[6], 640, 1000, 1.05), (W('dişler') - .1, 720, 860, 1.5), (c[7], 740, 820, 1.7)],
        efektler=[lambda o, t, cam: ef_vurgu(o, t, W('dişler') - .1, c[7] + .1, (640, 700, 880, 860), cam),
                  lambda o, t, cam: ef_etiket(o, t, W('genleşme') - .2, c[7] + .1, (740, 1010), 'genleşme derzi', cam, KOYU, 56)]))

    # 7) Dişler iç içe geçer; yazın yaklaşır, kışın açılır (üstten görünüm).
    P.append(Plan(c[7], c[8], DERZ, [(c[7], 640, 1170, 1.25), (c[8], 660, 1170, 1.35)],
        efektler=[lambda o, t, cam: ef_ok(o, t, W('yaklaşır') - .15, W('kışın'), (640, 820), (640, 1060), 'yazın', cam, renk=KIRMIZI,
                                          yazi_yeri=(640, 760), kalin=20),
                  lambda o, t, cam: ef_ok(o, t, W('kışın') - .05, c[8] + .1, (640, 1060), (640, 820), 'kışın', cam, renk=(90, 190, 255),
                                          yazi_yeri=(640, 760), kalin=20)]))

    # 8) Köprü kayabilen mesnetlere oturur: makaralı mesnet.
    P.append(Plan(c[8], c[9], MESNET, [(c[8], 640, 1150, 1.3), (W('mesnetlere') - .1, 580, 1290, 1.75), (c[9], 575, 1300, 1.8)],
        efektler=[lambda o, t, cam: ef_cift_ok(o, t, W('kayabilen') - .1, c[9] + .1, (380, 1160), (770, 1160), cam),
                  lambda o, t, cam: ef_etiket(o, t, W('mesnetlere') - .1, c[9] + .1, (575, 1480), 'kayan mesnet', cam, KOYU, 52)]))

    # 9) Üstünden geçerken duyduğun tak tak sesi: tekerlek dişlerin üstünde.
    tt = W('tak')
    P.append(Plan(c[9], c[10], DERZ, [(c[9], 560, 1000, 1.3), (tt - .1, 420, 1000, 1.6), (c[10], 420, 1010, 1.65)],
        efektler=[lambda o, t, cam: ef_vurgu(o, t, tt - .1, c[10] + .1, (40, 1060, 760, 1300), cam),
                  lambda o, t, cam: ef_etiket(o, t, tt - .05, c[10] + .1, (560, 760), 'tak tak!', cam, KIRMIZI, 72)]))

    # 10) Döngü: kancadaki kadraj. O boşluk kusur değil, köprünün nefes payı.
    P.append(Plan(c[10], son, YAZ, [(c[10], 1500, 1020, 1.05), (son, 1440, 1040, 1.0)],
        efektler=[lambda o, t, cam: ef_cift_ok(o, t, c[10], son + 1, (1000, TABLIYE_Y + 165), (1980, TABLIYE_Y + 165), cam),
                  lambda o, t, cam: ef_etiket(o, t, W('nefes') - .2, son + 1, (1490, TABLIYE_Y + 545), 'nefes payı', cam, YESIL, 64)]))

    vur = [tk + .05, tt + .05, W('tak', 2) + .05]
    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:-1]]
    cues += [{'t': round(t, 3), 'type': 'boom'} for t in vur]
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'yazın uzuyor', 'dev': 'köprü', 'alt': 'neden dişli?', 'until': 1.6, 'y': .15},
        'sarsinti': [(vur[0], 14), (vur[1], 8), (vur[2], 8)],
        'kartlar': [(W('milimetrenin') - .3, c[2] - .05, 'Iowa DOT köprü kılavuzu', 'çelik: metre başına, derece başına ~0,012 mm', .56)],
        'altyazi_y': .71,
        'cues': cues,
    }
