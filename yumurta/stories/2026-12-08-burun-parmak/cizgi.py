# Gözün kapalıyken burnuna nasıl dokunabiliyorsun? (8 Aralık 2026, 19:00) : çizgi stili, kalıp A (izleyici dener).
# Görseller: arkaplan/oturma-odasi.png, kol-kesit.png, beyin-harita.png; karakter/emre/burun.png, uzun-burun.png
# (gorsel/istek/08-burun-parmak.json). Komik an: Pinokyo yanılsaması (burnu uzayan Emre).
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, etiket_img, over_paste, _fade, ease

ODA, KOL, BEYIN = 'oturma-odasi.png', 'kol-kesit.png', 'beyin-harita.png'
YER = 1790
BURUN = (660, 640)                                     # Emre'nin burnu/parmak ucu (x=640, h=1400 iken)
IGCIK = (675, 840, 835, 1260)                          # kol-kesit: kas iğcikleri
SINIR = [(745, 960), (860, 700), (990, 420), (1110, 160), (1190, 0)]   # mavi sinir, omuza
DIRSEK = (430, 1420, 780, 1800)
BICEPS = (720, 1060)
SINIR_B = [(551, 1900), (551, 1700), (551, 1450)]     # beyin-harita: alttan gelen sinirler
HARITA = (380, 60, 720, 1000)
SARI, KIRMIZI, YESIL, KOYU, MAVI = (255, 214, 64), (226, 62, 52), (46, 160, 92), (30, 22, 44), (90, 200, 255)


def ef_etiket(o, t, t0, t1, xy, yazi, cam, zemin=KOYU, size=60):
    a = _fade(t, t0, t1, .18)
    if a <= 0: return
    q = cam(np.array([xy], np.float32))[0]
    img = etiket_img(yazi, size, (255, 255, 255), zemin)
    k = 1 + .18 * (1 - ease((t - t0) / .2))
    if k > 1.005: img = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR)
    over_paste(o, img, q[0], q[1], a)


def ef_sinyal(o, t, t0, t1, yol, cam, renk=MAVI, n=4, hiz=.9):
    """Sinir boyunca akan parlak sinyal noktaları (yolun başından sonuna)."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    P = np.array(yol, np.float32)
    seg = np.linalg.norm(P[1:] - P[:-1], axis=1); cum = np.concatenate([[0], np.cumsum(seg)]); L = cum[-1]
    for i in range(n):
        u = ((t - t0) * hiz + i / n) % 1
        d = u * L; j = min(np.searchsorted(cum, d) - 1, len(seg) - 1); j = max(j, 0)
        p = P[j] + (P[j + 1] - P[j]) * ((d - cum[j]) / max(seg[j], 1e-6))
        q = cam(np.array([p], np.float32))[0]
        A = int(255 * a)
        cv2.circle(o, (int(q[0]), int(q[1])), 30, renk + (int(A * .35),), -1, cv2.LINE_AA)
        cv2.circle(o, (int(q[0]), int(q[1])), 16, (255, 255, 255, A), -1, cv2.LINE_AA)


def ef_titresim(o, t, t0, t1, xy, cam, r=170):
    """Bir noktanın iki yanında titreyen zikzak çizgiler (titreşim cihazı)."""
    a = _fade(t, t0, t1, .15)
    if a <= 0: return
    A = int(255 * a)
    for side in (-1, 1):
        for k in range(3):
            x0 = xy[0] + side * (r + k * 55)
            pts = [(x0 + 14 * math.sin(t * 60 + i + k) * (1 if i % 2 else -1), xy[1] - 120 + i * 40) for i in range(7)]
            q = cam(np.array(pts, np.float32)).astype(np.int32)
            cv2.polylines(o, [q], False, (20, 14, 30, A), 16, cv2.LINE_AA)
            cv2.polylines(o, [q], False, SARI + (A,), 8, cv2.LINE_AA)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]

    def emre(poz='burun', **kw):
        d = dict(x=640, y=YER, h=1400); d.update(kw); return K('emre', poz, **d)

    P = []
    # 0) KANCA: gözü kapalı Emre burnuna dokunuyor. Kapak göğsünün üstünde, kanca altyazısı kapakla çakışmasın diye gizli.
    P.append(Plan(c[0], c[1], ODA, [(0, 640, 820, 1.6), (c[1], 650, 780, 1.75)], karakterler=[emre()]))

    # 1) Göremediğin halde parmağın burnunu buldu: yüze yakınlaşma, "tam isabet".
    P.append(Plan(c[1], c[2], ODA, [(c[1], 650, 780, 1.75), (W('burnunu') - .1, 660, 700, 2.4), (c[2], 660, 690, 2.5)],
        karakterler=[emre()],
        efektler=[lambda o, t, cam: ef_vurgu(o, t, W('burnunu') - .15, c[2] + .1, (560, 560, 760, 720), cam, YESIL),
                  lambda o, t, cam: ef_etiket(o, t, W('buldu') - .1, c[2] + .1, (660, 760), 'tam isabet', cam, YESIL, 54)]))

    # 2) Kaslarının içinde minicik sensörler: kol kesiti, iğciklere yakınlaşma.
    P.append(Plan(c[2], c[3], KOL, [(c[2], 640, 960, 1.0), (W('minicik') - .1, 680, 1000, 1.2), (W('iğcikleri') + .1, 720, 1050, 1.8),
                                     (c[3], 720, 1050, 1.85)],
        efektler=[lambda o, t, cam: ef_vurgu(o, t, W('minicik') - .1, c[3] + .1, IGCIK, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('kas') - .1, c[3] + .1, (720, 1350), 'kas iğciği', cam, KOYU, 56)]))

    # 3) Uzayıp kısaldıkça beynine sinyal yollar: sinir boyunca akan sinyaller, kamera omuza çıkar.
    P.append(Plan(c[3], c[4], KOL, [(c[3], 720, 1050, 1.85), (W('beynine') - .2, 820, 760, 1.5), (c[4], 1000, 420, 1.45)],
        efektler=[lambda o, t, cam: ef_sinyal(o, t, W('iğcikler') - .1, c[4] + .1, SINIR, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('sinyal') - .1, c[4] + .1, (860, 420), 'beyne sinyal', cam, KOYU, 56)]))

    # 4) Tendonlar ve eklemler de ne kadar gerildiğini bildirir: dirsek.
    P.append(Plan(c[4], c[5], KOL, [(c[4], 700, 1400, 1.3), (W('eklemlerin'), 610, 1560, 1.6), (c[5], 610, 1580, 1.65)],
        efektler=[lambda o, t, cam: ef_vurgu(o, t, W('eklemlerin') - .15, c[5] + .1, DIRSEK, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('Tendonların') - .05, c[5] + .1, (610, 1320), 'tendon ve eklem', cam, KOYU, 54)]))

    # 5) Beynin bunları birleştirip kolunun haritasını çıkarır: sinirlerden beyne, üstte kol haritası.
    P.append(Plan(c[5], c[6], BEYIN, [(c[5], 600, 1450, 1.3), (W('haritasını') - .2, 580, 900, 1.15), (c[6], 560, 700, 1.3)],
        efektler=[lambda o, t, cam: ef_sinyal(o, t, c[5], W('haritasını'), SINIR_B, cam, n=3, hiz=1.4),
                  lambda o, t, cam: ef_vurgu(o, t, W('haritasını') - .1, c[6] + .1, HARITA, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('haritasını'), c[6] + .1, (560, 1110), 'kolunun haritası', cam, KOYU, 56)]))

    # 6) Bu duyuya altıncı his denir: propriosepsiyon.
    P.append(Plan(c[6], c[7], BEYIN, [(c[6], 560, 700, 1.3), (c[7], 600, 900, 1.05)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('altıncı') - .1, c[7] + .1, (560, 800), 'altıncı his', cam, KOYU, 64),
                  lambda o, t, cam: ef_etiket(o, t, W('propriosepsiyon') - .2, c[7] + .1, (560, 920), 'propriosepsiyon', cam, YESIL, 64)]))

    # 7) Peki bu sensörleri kandırırsan ne olur?
    P.append(Plan(c[7], c[8], KOL, [(c[7], 700, 1000, 1.4), (c[8], 720, 1050, 1.8)],
        efektler=[lambda o, t, cam: ef_vurgu(o, t, W('sensörleri') - .1, c[8] + .1, IGCIK, cam, KIRMIZI),
                  lambda o, t, cam: ef_etiket(o, t, W('kandırırsan') - .1, c[8] + .1, (720, 1360), 'kandırırsan?', cam, KIRMIZI, 60)]))

    # 8) Pazı kası titreştirilince kolun uzadığını sanıyor: kesitte titreşim, ön kol boyunca "uzuyor" oku.
    P.append(Plan(c[8], c[9], KOL, [(c[8], 700, 1000, 1.35), (W('kollarının') - .1, 520, 900, 1.05), (c[9], 520, 880, 1.0)],
        efektler=[lambda o, t, cam: ef_titresim(o, t, W('titreştirilince') - .1, c[9] + .1, BICEPS, cam),
                  lambda o, t, cam: ef_ok(o, t, W('uzadığını') - .15, c[9] + .1, (420, 1350), (180, 500), 'uzuyor sanılır', cam,
                                          renk=SARI, yazi_yeri=(330, 400), kalin=20)]))

    # 9) Parmak burundayken yapılınca burnunun uzadığını hissediyor: komik an, burnu uzayan Emre.
    tu = W('burnunun') - .1
    P.append(Plan(c[9], c[10], ODA, [(c[9], 640, 900, 1.35), (tu, 660, 760, 1.6), (c[10], 700, 740, 1.75)],
        karakterler=[K('emre', [(c[9], 'burun'), (tu, 'uzun-burun')], 640, YER, 1400, hareket=[(c[9], 'nefes'), (tu, 'titre')])],
        efektler=[lambda o, t, cam: ef_etiket(o, t, tu + .3, c[10] + .1, (660, 1080), 'Pinokyo yanılsaması', cam, KIRMIZI, 54)]))

    # 10) Döngü: kancadaki kadraja dön. Burnunu gözlerin değil, kasların buluyor.
    P.append(Plan(c[10], son, ODA, [(c[10], 650, 780, 1.75), (son, 640, 820, 1.6)], karakterler=[emre()],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('kasların') - .1, son + 1, (640, 900), 'kasların buluyor', cam, YESIL, 60)]))

    vur = [W('buldu') + .05, tu + .1]
    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:-1]]
    cues += [{'t': round(t, 3), 'type': 'boom'} for t in vur]
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'gözün kapalıyken', 'dev': 'burnunu', 'alt': 'nasıl buluyorsun?', 'until': 1.6, 'y': .5},
        'altyazi_gizle': [(0, 1.6)],
        'sarsinti': [(vur[0], 8), (vur[1], 12)],
        'kartlar': [(W('bazıları') - .1, c[10] - .05, 'Lackner (1988), Brain', 'Pinokyo yanılsaması', .56)],
        'altyazi_y': .71,
        'cues': cues,
    }
