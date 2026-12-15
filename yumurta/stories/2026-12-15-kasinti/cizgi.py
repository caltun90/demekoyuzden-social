# Kaşıdıkça neden daha çok kaşınır? (15 Aralık 2026, 19:00) : çizgi stili, kalıp A (beden).
# Görseller: arkaplan/balkon-gece.png, sinir-yol.png, lab-masa.png (yeni, gorsel/istek/2026-12-15-denizalti-kasinti.json);
# karakter/emre/kasin.png, dur.png; karakter/sivrisinek/ucus.png; karakter/fare/dur.png (yeni).
# Kaşıntı çizgileri, tırnak izleri, sinir sinyalleri ve serotonin parçacıkları kodla çizilir.
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, ef_patlama, _fade, ease, nokta
from yardimci import ef_etiket, ef_yol_akis, ef_donen_yay

BALKON, SINIR, LAB = 'balkon-gece.png', 'sinir-yol.png', 'lab-masa.png'
SARI, KIRMIZI, YESIL, KOYU, MAVI, TURUNCU = (255, 214, 64), (226, 62, 52), (46, 160, 92), (30, 22, 44), (40, 130, 220), (255, 140, 40)
CIZGI = (52, 34, 30)

# Emre balkonda (dünya 2880x1920); kasin.png'de ısırık yeri (650, 690), bbox merkez x 503, alt 1529, boy 1523.
EX, EY, EH = 1400, 1880, 1500
_s = EH / 1523
ISIRIK = (EX + (650 - 503) * _s, EY + (690 - 1529) * _s)
DY = 220                   # yakın planlarda Emre aşağıda durur (kafası kapak yazısının altına insin)
ISIRIK2 = (ISIRIK[0], ISIRIK[1] + DY)

# sinir-yol.png (dünya 2880x1920)
YOL_KASINTI = [(430, 1000), (600, 1160), (900, 1420), (1380, 1585), (1900, 1450), (2230, 1265), (2270, 1100), (2280, 800), (2140, 560)]
YOL_ACI = [(520, 1060), (720, 1260), (1000, 1470), (1380, 1550), (1900, 1370), (2260, 1240), (2310, 1050), (2310, 800), (2270, 560)]
OMURILIK = (2290, 1180)
BEYIN = (2330, 380)
KOL_IZ = (760, 1190)       # tırnak izleri (önkol)

# lab-masa.png (dünya 1280x1920): tezgâh üstü
MASA_Y = 1380


def ef_kasinti(o, t, t0, t1, xy, cam, guc=1.0):
    """Kaşıntı: kırmızı kabarcık ve çevresinde titreşen zikzak çizgiler; guc büyüdükçe çizgiler uzar."""
    a = _fade(t, t0, t1, .15)
    if a <= 0: return
    A = int(255 * a)
    c = cam(np.array([xy], np.float32))[0]
    z = float(np.linalg.norm(cam(np.array([(xy[0] + 100, xy[1])], np.float32))[0] - c)) / 100
    nab = 1 + .12 * math.sin(t * 14)
    cv2.circle(o, (int(c[0]), int(c[1])), int(26 * z * nab * (.8 + .2 * guc)), CIZGI + (A,), -1, cv2.LINE_AA)
    cv2.circle(o, (int(c[0]), int(c[1])), int(20 * z * nab * (.8 + .2 * guc)), (236, 90, 80, A), -1, cv2.LINE_AA)
    for k in range(7):
        ang = k * 2 * math.pi / 7 + .3
        r0, r1 = 45 * z, (45 + 70 * guc * (.85 + .15 * math.sin(t * 11 + k))) * z
        pts = []
        for i in range(7):
            u = i / 6; r = r0 + (r1 - r0) * u; off = (12 * z if i % 2 else -12 * z)
            pts.append((c[0] + math.cos(ang) * r - math.sin(ang) * off, c[1] + math.sin(ang) * r + math.cos(ang) * off))
        q = np.array(pts, np.int32)
        cv2.polylines(o, [q], False, CIZGI + (A,), int(12 * z) + 2, cv2.LINE_AA)
        cv2.polylines(o, [q], False, (255, 90, 70, A), max(2, int(6 * z)), cv2.LINE_AA)


def ef_tirnak(o, t, t0, t1, xy, cam):
    """Tırnak izleri: üç paralel çizik, sırayla çizilir."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    A = int(255 * a)
    for k in range(3):
        u = min(1, max(0, (t - t0 - k * .12) / .3))
        if u <= 0: continue
        p0 = np.array((xy[0] - 90 + k * 40, xy[1] - 70 + k * 10)); p1 = p0 + np.array((110, 120)) * u
        q = cam(np.array([p0, p1], np.float32)).astype(int)
        cv2.line(o, tuple(q[0]), tuple(q[1]), CIZGI + (A,), 20, cv2.LINE_AA)
        cv2.line(o, tuple(q[0]), tuple(q[1]), (240, 120, 110, A), 11, cv2.LINE_AA)


def ef_serotonin(o, t, t0, t1, mer, cam, r=330, n=26):
    """Beyinden dışarı yayılan yeşil serotonin parçacıkları."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    A = int(255 * a)
    for i in range(n):
        ang = i * 2.399 + .2
        u = ((t - t0) * .55 + (i * .37) % 1) % 1
        rr = 60 + r * u
        p = (mer[0] + math.cos(ang) * rr, mer[1] + math.sin(ang) * rr * .8)
        q = cam(np.array([p], np.float32))[0].astype(int)
        cv2.circle(o, tuple(q), 22, (20, 14, 30, int(A * (1 - u * .6))), -1, cv2.LINE_AA)
        cv2.circle(o, tuple(q), 16, (90, 220, 110, int(A * (1 - u * .6))), -1, cv2.LINE_AA)


def ef_carpi(o, t, t0, t1, xy, cam, boy=70):
    a = _fade(t, t0, t1, .15)
    if a <= 0: return
    A = int(255 * a); k = 1 + .3 * (1 - ease(min(1, (t - t0) / .2)))
    q = cam(np.array([xy], np.float32))[0]
    d = boy * k
    for s in (1, -1):
        p0 = (int(q[0] - d), int(q[1] - s * d)); p1 = (int(q[0] + d), int(q[1] + s * d))
        cv2.line(o, p0, p1, CIZGI + (A,), 40, cv2.LINE_AA); cv2.line(o, p0, p1, KIRMIZI + (A,), 24, cv2.LINE_AA)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]

    def emre(poz='kasin', hareket='nefes', dy=0, **kw):
        return K('emre', poz, EX, EY + dy, EH, hareket=hareket, **kw)

    kanca_kam = [(0, 1500, 800, 1.2), (c[1], 1505, 820, 1.25)]
    P = []
    # 0) KANCA: Emre kolunu kaşıyor, ısırık yerinde büyüyen kaşıntı çizgileri. Kapak üstte.
    P.append(Plan(c[0], c[1], BALKON, kanca_kam,
        karakterler=[emre(hareket='titre', dy=DY)],
        efektler=[lambda o, t, cam: ef_kasinti(o, t, -1, c[1] + .1, ISIRIK2, cam, guc=.8 + .8 * min(1, t / 1.6))]))

    # 1) Sivrisinek ısırdı, kolun kaşınıyor ve kaşıyorsun: geniş balkon, sivrisinek sağdan gelir, ısırır, Emre kaşır.
    t_isir = W('ısırdı') + .05
    hx, hy = nokta('sivrisinek', 'ucus', 'hortum', 0, 0, 230, ucus=True)
    sv = [(c[1], 2300, 520), (t_isir - .35, ISIRIK[0] + 260, ISIRIK[1] - 160), (t_isir, ISIRIK[0] - hx, ISIRIK[1] - hy),
          (t_isir + .5, ISIRIK[0] - hx + 40, ISIRIK[1] - hy - 30), (c[2], 2500, 400)]
    P.append(Plan(c[1], c[2], BALKON, [(c[1], 1500, 1000, 1.0), (c[2], 1500, 980, 1.08)],
        karakterler=[emre(poz=[(c[1], 'dur'), (W('kaşıyorsun') - .1, 'kasin')]),
                     K('sivrisinek', 'ucus', 0, 0, 230, hareket='uc', ucus=True, z=5, yol=sv)],
        efektler=[lambda o, t, cam: ef_patlama(o, t, t_isir, ISIRIK, 80, cam),
                  lambda o, t, cam: ef_kasinti(o, t, W('kaşınıyor') - .1, c[2] + .1, ISIRIK, cam, guc=1.0)]))

    # 2) İlk anda rahatlıyorsun, çünkü tırnaklar cildi hafifçe acıtıyor: koldaki sinirler, tırnak izleri.
    P.append(Plan(c[2], c[3], SINIR, [(c[2], 720, 1180, 1.45), (c[3], 760, 1200, 1.55)],
        efektler=[lambda o, t, cam: ef_kasinti(o, t, c[2], W('rahatlıyorsun') + .1, KOL_IZ, cam, guc=1.2),
                  lambda o, t, cam: ef_etiket(o, t, W('rahatlıyorsun') - .05, W('tırnakların') - .05, (720, 820), 'oh, rahatladım', cam, YESIL, 62),
                  lambda o, t, cam: ef_tirnak(o, t, W('tırnakların') - .1, c[3] + .1, KOL_IZ, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('acıtıyor') - .1, c[3] + .1, (720, 820), 'hafif acı', cam, TURUNCU, 66)]))

    # 3) Bu küçük acı omurilikte kaşıntı sinyalini bir anlığına susturur: koldan omuriliğe akan iki sinyal.
    t_sus = W('susturur') - .1
    P.append(Plan(c[3], c[4], SINIR, [(c[3], 1250, 1400, 1.0), (W('omurilikte'), 2000, 1250, 1.0), (c[4], 2250, 1200, 1.05)],
        efektler=[lambda o, t, cam: ef_yol_akis(o, t, c[3], t_sus + .05, YOL_KASINTI[:6], cam, n=6, hiz=.55, renk=MAVI, r=20),
                  lambda o, t, cam: ef_yol_akis(o, t, c[3], c[4] + .1, YOL_ACI[:6], cam, n=6, hiz=.55, renk=TURUNCU, r=20),
                  lambda o, t, cam: ef_etiket(o, t, c[3] + .1, c[4] + .1, (1400, 1720), 'acı', cam, TURUNCU, 58),
                  lambda o, t, cam: ef_etiket(o, t, c[3] + .1, t_sus, (1380, 1420), 'kaşıntı', cam, MAVI, 58),
                  lambda o, t, cam: ef_vurgu(o, t, W('omurilikte') - .1, c[4] + .1, (2120, 1020, 2470, 1360), cam),
                  lambda o, t, cam: ef_carpi(o, t, t_sus, c[4] + .1, (2180, 1290), cam),
                  lambda o, t, cam: ef_etiket(o, t, t_sus + .1, c[4] + .1, (2120, 900), 'kaşıntı sustu', cam, KOYU, 60)]))

    # 4) Ama beyin acıyı dindirmek için serotonin salgılar: beyne yakın, yeşil parçacıklar.
    P.append(Plan(c[4], c[5], SINIR, [(c[4], 2300, 520, 1.45), (c[5], 2300, 480, 1.6)],
        efektler=[lambda o, t, cam: ef_serotonin(o, t, W('serotonin') - .25, c[5] + .1, BEYIN, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('serotonin') - .05, c[5] + .1, (2300, 860), 'serotonin', cam, YESIL, 70)]))

    # 5) Serotonin omuriliğe iner ve kaşıntı sinirlerini uyarır: beyinden omuriliğe yeşil akış, sonra kaşıntı sinyali güçlenir.
    t_uyar = W('uyarır') - .25
    P.append(Plan(c[5], c[6], SINIR, [(c[5], 2290, 760, 1.0), (c[6], 2290, 860, 1.05)],
        efektler=[lambda o, t, cam: ef_yol_akis(o, t, c[5], c[6] + .1, [(2330, 560), (2300, 800), (2290, 1150)], cam, n=6, hiz=.8, renk=(90, 220, 110), r=20),
                  lambda o, t, cam: ef_vurgu(o, t, W('kaşıntı') - .1, c[6] + .1, (2120, 1020, 2470, 1360), cam, renk=MAVI),
                  lambda o, t, cam: ef_yol_akis(o, t, t_uyar, c[6] + .1, YOL_KASINTI[5:], cam, n=8, hiz=1.3, renk=MAVI, r=30),
                  lambda o, t, cam: ef_etiket(o, t, W('kaşıntı') - .05, c[6] + .1, (2240, 1520), 'kaşıntı sinirleri', cam, MAVI, 60),
                  lambda o, t, cam: ef_etiket(o, t, t_uyar, c[6] + .1, (2000, 760), 'uyarıldı!', cam, KIRMIZI, 64)]))

    # 6) Kaşıntı eskisinden güçlü geri gelir, sen yine kaşırsın: balkon, daha büyük kaşıntı, dönen döngü okları.
    P.append(Plan(c[6], c[7], BALKON, [(c[6], 1500, 1040, 1.4), (c[7], 1510, 1080, 1.5)],
        karakterler=[emre(hareket='titre', dy=DY)],
        efektler=[lambda o, t, cam: ef_kasinti(o, t, c[6], c[7] + .1, ISIRIK2, cam, guc=1.4 + .6 * min(1, (t - c[6]) / 1.5)),
                  lambda o, t, cam: ef_etiket(o, t, W('güçlü') - .1, c[7] + .1, (1500, 1510), 'daha güçlü', cam, KIRMIZI, 64),
                  lambda o, t, cam: ef_donen_yay(o, t, W('yine') - .1, c[7] + .1, ISIRIK2, 170, 170, cam, hiz=2.2, renk=SARI)]))

    # 7) 2014'te farelerle yapılan bir çalışma: laboratuvar, masada fare.
    P.append(Plan(c[7], c[8], LAB, [(c[7], 640, 1085, 1.15), (c[8], 640, 1085, 1.2)],
        karakterler=[K('fare', 'dur', 640, MASA_Y, 520, giris=('alt', W('döngüyü') - .15))],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('döngüyü') - .1, c[8] + .1, (640, 760), 'kısır döngü', cam, KOYU, 60)]))

    # 8) Serotonin üretemeyen fareler çok daha az kaşındı: iki fare yan yana.
    P.append(Plan(c[8], c[9], LAB, [(c[8], 640, 1085, 1.1), (c[9], 640, 1085, 1.12)],
        karakterler=[K('fare', 'dur', 410, MASA_Y, 460, hareket='titre'),
                     K('fare', 'dur', 880, MASA_Y, 460, flip=True)],
        efektler=[lambda o, t, cam: ef_kasinti(o, t, c[8] + .2, c[9] + .1, (290, MASA_Y - 360), cam, guc=.9),
                  lambda o, t, cam: ef_etiket(o, t, c[8] + .15, c[9] + .1, (410, MASA_Y - 560), 'serotonin var', cam, KOYU, 50),
                  lambda o, t, cam: ef_etiket(o, t, W('üretemeyen') - .1, c[9] + .1, (880, MASA_Y - 560), 'serotonin yok', cam, YESIL, 50),
                  ]))

    # 9) Döngü: kancadaki kadraj; beyin bir sonraki kaşıntıyı hazırlıyor.
    P.append(Plan(c[9], son, BALKON, [(c[9], 1505, 840, 1.25), (son, 1500, 800, 1.2)],
        karakterler=[emre(hareket='titre', dy=DY)],
        efektler=[lambda o, t, cam: ef_kasinti(o, t, c[9], son + 1, ISIRIK2, cam, guc=1.6),
                  lambda o, t, cam: ef_donen_yay(o, t, W('sonraki') - .2, son + 1, ISIRIK2, 170, 170, cam, hiz=2.2, renk=SARI)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:-1]]
    cues += [{'t': round(t_isir, 3), 'type': 'boom'}]
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'kaşıdıkça', 'dev': 'kaşıntı', 'alt': 'neden büyüyor?', 'until': 1.45, 'y': .15},
        'sarsinti': [(t_isir, 8)],
        'kartlar': [(W("2014'te") - .1, W('döngüyü') - .2, 'Washington Üniversitesi, 2014', 'Neuron dergisi, farelerle yapılan çalışma', .5)],
        'altyazi_y': .71,
        'altyazi_gizle': [(0, c[1])],   # kancada kapak yazısı soruyu taşır; altyazı ısırığın üstüne binmesin
        'cues': cues,
    }
