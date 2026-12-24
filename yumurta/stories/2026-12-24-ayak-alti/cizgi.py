# Elinle 6 yazınca ayağın neden yön değiştirir? (24 Aralık 2026, 19:00) : çizgi stili, kalıp A (izleyici dener).
# Zeminler kodla (arkaplan_ciz.py: oda-seftali, defter-zemin); kadrodan: emre.
# Bacak ve ayakkabı, daire izleri, 6 izi, işaret parmağı, dansçılar bu dosyada kodla çizilir.
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, _fade, ease
from yardimci import ef_etiket, ef_donen_yay

ODA, DEFTER = 'oda-seftali.png', 'defter-zemin.png'
KOYU, KIRMIZI, MAVI, SARI, TURUNCU, YESIL = (30, 22, 44), (226, 62, 52), (40, 120, 220), (255, 214, 64), (255, 140, 50), (60, 170, 90)
KOT, TEN, BEYAZ = (92, 100, 64), (246, 200, 160), (250, 250, 252)


def _sc(cam):
    q = cam(np.array([[0, 0], [100, 0]], np.float32)); return (q[1, 0] - q[0, 0]) / 100


def _poly(o, cam, pts, renk, A=255, kont=6):
    q = cam(np.array(pts, np.float32)).astype(np.int32)
    cv2.fillPoly(o, [q], renk + (A,), cv2.LINE_AA)
    if kont: cv2.polylines(o, [q], True, KOYU + (A,), max(2, int(kont * _sc(cam))), cv2.LINE_AA)


def _line(o, cam, pts, renk, kal, A=255):
    q = cam(np.array(pts, np.float32)).astype(np.int32)
    cv2.polylines(o, [q], False, renk + (A,), max(2, int(kal * _sc(cam))), cv2.LINE_AA)


def _circ(o, cam, xy, r, renk, A=255, kont=5):
    q = cam(np.array([xy], np.float32))[0]; k = _sc(cam)
    c = (int(q[0]), int(q[1])); R = max(2, int(r * k))
    cv2.circle(o, c, R, renk + (A,), -1, cv2.LINE_AA)
    if kont: cv2.circle(o, c, R, KOYU + (A,), max(2, int(kont * k)), cv2.LINE_AA)


def bacak(o, cam, diz, bilek, olcek=1.0, A=255):
    """Dizden bileğe kot paça ve yandan spor ayakkabı (burun sağa)."""
    d = np.array(bilek, np.float32) - np.array(diz, np.float32)
    n = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-6)
    w = 62 * olcek
    p = [tuple(np.array(diz) + n * w), tuple(np.array(diz) - n * w), tuple(np.array(bilek) - n * w * .8), tuple(np.array(bilek) + n * w * .8)]
    _poly(o, cam, p, KOT, A, 6)
    bx, by = bilek
    s = olcek
    ayakkabi = [(-70, -40), (40, -50), (120, -10), (190, 20), (200, 60), (-80, 60), (-90, 10)]
    _poly(o, cam, [(bx + x * s, by + y * s) for x, y in ayakkabi], BEYAZ, A, 6)
    _poly(o, cam, [(bx - 85 * s, by + 40 * s), (bx + 200 * s, by + 40 * s), (bx + 200 * s, by + 62 * s), (bx - 82 * s, by + 62 * s)], KIRMIZI, A, 5)
    _line(o, cam, [(bx - 10 * s, by - 20 * s), (bx + 80 * s, by + 10 * s)], KIRMIZI, 10 * s, A)


def daire_iz(o, cam, mer, r, A=255, renk=SARI, kesik=True):
    q = cam(np.array([mer], np.float32))[0]; k = _sc(cam)
    R = int(r * k)
    for a in range(0, 360, 20 if kesik else 360):
        cv2.ellipse(o, (int(q[0]), int(q[1])), (R, R), 0, a, a + (12 if kesik else 360), renk + (int(A * .8),), max(2, int(8 * k)), cv2.LINE_AA)


def alti_yolu(x0, y0, s=1.0):
    """6 rakamının çizim yolu (saat yönünün tersine): sağ üstten başlar, sola kıvrılır, altta halka yapar."""
    pts = []
    C1 = (x0 + 40 * s, y0 - 10 * s); R1 = 150 * s
    for a in np.linspace(-60, -180, 18):
        pts.append((C1[0] + R1 * math.cos(math.radians(a)), C1[1] + R1 * math.sin(math.radians(a))))
    pts.append((x0 - 110 * s, y0 + 80 * s))
    C2 = (x0, y0 + 80 * s); R2 = 110 * s
    for a in np.linspace(180, -175, 34):
        pts.append((C2[0] + R2 * math.cos(math.radians(a)), C2[1] + R2 * math.sin(math.radians(a))))
    return np.array(pts, np.float32)


def yol_kismi(P, u):
    seg = np.linalg.norm(P[1:] - P[:-1], axis=1); cum = np.concatenate([[0], np.cumsum(seg)])
    d = u * cum[-1]; j = int(np.clip(np.searchsorted(cum, d) - 1, 0, len(seg) - 1))
    uc = P[j] + (P[j + 1] - P[j]) * ((d - cum[j]) / max(seg[j], 1e-6))
    return np.vstack([P[:j + 1], uc[None]]), uc


def alti(o, cam, x0, y0, u, s=1.0, renk=MAVI, A=255, parmak=True):
    P = alti_yolu(x0, y0, s)
    yol, uc = yol_kismi(P, max(.001, min(1, u)))
    _line(o, cam, yol, KOYU, 30 * s, A); _line(o, cam, yol, renk, 20 * s, A)
    if parmak:
        _circ(o, cam, tuple(uc), 34 * s, TEN, A, 6)
        _circ(o, cam, (uc[0] + 10 * s, uc[1] - 12 * s), 12 * s, (255, 236, 220), A, 0)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    PL = []
    yuk = lambda t, t0, t1: ease(min(1, max(0, (t - t0) / max(t1 - t0, .1))))

    # büyük bacak (kanca ve döngü): diz üstte, bilek dairede saat yönünde döner
    DIZ, MER, R = (140, 900), (700, 1090), 100

    def bilek_yer(aci):
        return (MER[0] + R * math.cos(aci), MER[1] + R * math.sin(aci))

    def buyuk_bacak(o, t, cam, aci, yon_renk=SARI, ok_hiz=2.4):
        daire_iz(o, cam, MER, R + 40, 255, yon_renk)
        ef_donen_yay(o, t, -1, 99, (MER[0] + 60, MER[1] + 20), R + 130, R + 100, cam, hiz=ok_hiz, renk=yon_renk, n=2, kalin=14)
        bacak(o, cam, DIZ, bilek_yer(aci), 1.3)

    t_din = W('dinlemeyecek') - .2
    def ac0(t):
        if t < t_din: return 7.0 * t
        return 7.0 * t_din - 5.0 * (t - t_din)   # yön değiştirir

    # 0) KANCA: dev bacak saat yönünde daire çiziyor; "dinlemeyecek"te yön döner (kırmızı).
    PL.append(Plan(c[0], c[1], DEFTER, [(0, 640, 960, 1.0), (1.0, 640, 950, 1.05), (c[1], 640, 945, 1.08)],
        efektler=[lambda o, t, cam: buyuk_bacak(o, t, cam, ac0(t), SARI if t < t_din else KIRMIZI, 2.4 if t < t_din else -2.4)]))

    # 1) Otur, sağ ayağını kaldır, saat yönünde daireler çiz: odada Emre, ayağının yanında dönen yay.
    t_s = W('saat') - .1
    PL.append(Plan(c[1], c[2], ODA, [(c[1], 640, 1150, 1.05), (c[2], 660, 1200, 1.15)],
        karakterler=[K('emre', 'dur', 560, 1830, 1150)],
        efektler=[lambda o, t, cam: ef_donen_yay(o, t, t_s, c[2] + .1, (640, 1760), 120, 60, cam, hiz=3.0, renk=SARI, n=2, kalin=12),
                  lambda o, t, cam: ef_etiket(o, t, t_s, c[2] + .1, (900, 1650), 'saat yönü', cam, TURUNCU, 50),
                  lambda o, t, cam: ef_etiket(o, t, W('otur') - .05, c[2] + .1, (640, 520), 'dene!', cam, YESIL, 60)]))

    # 2) Sağ elinle havaya bir altı yaz: defterde parmak 6 çiziyor; altta küçük bacak dönmeye devam.
    t_a2 = W('altı') - .4
    PL.append(Plan(c[2], c[3], DEFTER, [(c[2], 640, 960, 1.0), (c[3], 640, 960, 1.05)],
        efektler=[lambda o, t, cam: alti(o, cam, 640, 700, yuk(t, t_a2, c[3]), 1.3),
                  lambda o, t, cam: ef_etiket(o, t, W('sağ') - .05, c[3] + .1, (640, 360), 'sağ el', cam, MAVI, 56),
                  lambda o, t, cam: bacak(o, cam, (330, 1000), (560 + 60 * math.cos(6 * t), 1140 + 60 * math.sin(6 * t)), .7)]))

    # 3) Ayağın döndü, elinle aynı yöne gitti: Emre şaşkın, ayak yayı tersine döner (komik an).
    t_d = W('döndü') - .15
    PL.append(Plan(c[3], c[4], ODA, [(c[3], 640, 1180, 1.12), (c[4], 640, 1200, 1.2)],
        karakterler=[K('emre', [(c[3], 'dur'), (t_d, 'saskin')], 560, 1830, 1150, hareket=[(c[3], 'nefes'), (t_d, 'titre')])],
        efektler=[lambda o, t, cam: ef_donen_yay(o, t, c[3], c[4] + .1, (640, 1760), 120, 60, cam, hiz=3.0 if t < t_d else -3.0, renk=SARI if t < t_d else KIRMIZI, n=2, kalin=12),
                  lambda o, t, cam: ef_donen_yay(o, t, c[3], c[4] + .1, (880, 1080), 90, 90, cam, hiz=-3.0, renk=MAVI, n=2, kalin=12),
                  lambda o, t, cam: ef_etiket(o, t, t_d, c[4] + .1, (640, 1560), 'ayak döndü!', cam, KIRMIZI, 54)]))

    # 4) Altıyı yazarken elin saatin tersine kıvrılıyor: 6 izi, yön okları.
    t_te = W('tersine') - .3
    def ef4(o, t, cam):
        alti(o, cam, 640, 760, yuk(t, c[4], t_te + .3), 1.5, parmak=True)
        ef_donen_yay(o, t, t_te, c[5] + .1, (640, 880), 300, 300, cam, hiz=-2.2, renk=MAVI, n=2, kalin=14)
    PL.append(Plan(c[4], c[5], DEFTER, [(c[4], 640, 980, 1.0), (c[5], 640, 975, 1.05)],
        efektler=[ef4, lambda o, t, cam: ef_etiket(o, t, t_te, c[5] + .1, (640, 360), 'saatin tersi', cam, MAVI, 56)]))

    # 5) Araştırmacılar buna yön ilkesi diyor: el ve ayak simgesi, ikisinde de aynı yönlü ok; kaynak kartı.
    def ef5(o, t, cam):
        alti(o, cam, 450, 640, 1.0, .8, parmak=False)
        daire_iz(o, cam, (840, 700), 150, 255, SARI, kesik=False)
        bacak(o, cam, (760, 330), (840 + 150 * math.cos(-3 * t), 700 + 150 * math.sin(-3 * t)), .6)
    PL.append(Plan(c[5], c[6], DEFTER, [(c[5], 640, 900, 1.0), (c[6], 640, 900, 1.05)],
        efektler=[ef5, lambda o, t, cam: ef_etiket(o, t, W('yön') - .1, c[6] + .1, (640, 260), 'yön ilkesi', cam, KOYU, 66)]))

    # 6) Aynı taraftaki el ve ayak aynı yöne gitmeyi sever: Emre, el ve ayakta aynı yönlü yeşil yaylar.
    t_ay = W('aynı', 3) - .1
    PL.append(Plan(c[6], c[7], ODA, [(c[6], 640, 1150, 1.05), (c[7], 650, 1160, 1.12)],
        karakterler=[K('emre', 'dur', 560, 1830, 1150)],
        efektler=[lambda o, t, cam: ef_donen_yay(o, t, W('taraftaki') - .2, c[7] + .1, (880, 1080), 90, 90, cam, hiz=2.6, renk=YESIL, n=2, kalin=12),
                  lambda o, t, cam: ef_donen_yay(o, t, W('taraftaki') - .2, c[7] + .1, (640, 1760), 120, 60, cam, hiz=2.6, renk=YESIL, n=2, kalin=12),
                  lambda o, t, cam: ef_etiket(o, t, t_ay, c[7] + .1, (640, 560), 'aynı yön', cam, YESIL, 58)]))

    # 7) Ters yöne gitmeleri ayrı dikkat ister, dikkat altıya gidiyor: dikkat çubuğu el tarafına dolar.
    t_dk = W('dikkat') - .1; t_dk2 = W('altıya') - .3
    def ef7(o, t, cam):
        ef_donen_yay(o, t, c[7], c[8] + .1, (880, 1080), 90, 90, cam, hiz=-2.6, renk=MAVI, n=2, kalin=12)
        ef_donen_yay(o, t, c[7], c[8] + .1, (640, 1760), 120, 60, cam, hiz=2.6, renk=SARI, n=2, kalin=12)
        a = _fade(t, t_dk, c[8] + .1, .2)
        if a <= 0: return
        A = int(255 * a)
        x0, x1, y = 260, 1020, 520
        _poly(o, cam, [(x0, y - 36), (x1, y - 36), (x1, y + 36), (x0, y + 36)], (250, 246, 236), A, 6)
        u = yuk(t, t_dk, t_dk + .6)
        _poly(o, cam, [(x0 + 8, y - 28), (x0 + 8 + (x1 - x0 - 16) * .85 * u, y - 28), (x0 + 8 + (x1 - x0 - 16) * .85 * u, y + 28), (x0 + 8, y + 28)], TURUNCU, A, 0)
        if t > t_dk2:
            ef_ok(o, t, t_dk2, c[8] + .1, (900, 580), (900, 960), cam=cam, renk=TURUNCU)
    PL.append(Plan(c[7], c[8], ODA, [(c[7], 640, 1150, 1.05), (c[8], 650, 1160, 1.1)],
        karakterler=[K('emre', 'kasin', 560, 1830, 1150, hareket='titre')],
        efektler=[ef7,
                  lambda o, t, cam: ef_etiket(o, t, t_dk, c[8] + .1, (640, 430), 'dikkat', cam, TURUNCU, 54),
                  lambda o, t, cam: ef_etiket(o, t, W('ters') - .05, c[8] + .1, (640, 1560), 'ters yön', cam, KIRMIZI, 52)]))

    # 8) Sol elinle yazarsan iş kolaylaşır: defterde sol el 6, sağ ayak daire; yeşil.
    t_sol = W('sol') - .1
    def ef8(o, t, cam):
        alti(o, cam, 400, 700, yuk(t, t_sol, c[9] - .2), .9, renk=YESIL)
        daire_iz(o, cam, (880, 760), 140, 255, YESIL, kesik=True)
        bacak(o, cam, (800, 420), (880 + 140 * math.cos(4 * t), 760 + 140 * math.sin(4 * t)), .55)
    PL.append(Plan(c[8], c[9], DEFTER, [(c[8], 640, 940, 1.0), (c[9], 640, 935, 1.05)],
        efektler=[ef8,
                  lambda o, t, cam: ef_etiket(o, t, t_sol, c[9] + .1, (400, 400), 'sol el', cam, YESIL, 54),
                  lambda o, t, cam: ef_etiket(o, t, t_sol, c[9] + .1, (880, 400), 'sağ ayak', cam, SARI, 54),
                  lambda o, t, cam: ef_etiket(o, t, W('kolaylaşır') - .1, c[9] + .1, (640, 1090), 'kolay', cam, YESIL, 58)]))

    # 9) El ele dans eden iki kişi: iki daire el ele merkezin çevresinde döner, biri dönünce öbürü de.
    t_dn = W('dönünce') - .1
    def ef9(o, t, cam):
        mer = (640, 820)
        aci = 1.2 * (t - c[9]) if t < t_dn else 1.2 * (t_dn - c[9]) - 3.0 * (t - t_dn)
        p1 = (mer[0] + 230 * math.cos(aci), mer[1] + 230 * math.sin(aci))
        p2 = (mer[0] - 230 * math.cos(aci), mer[1] - 230 * math.sin(aci))
        daire_iz(o, cam, mer, 230, 255, SARI)
        _line(o, cam, [p1, p2], KOYU, 22); _line(o, cam, [p1, p2], TEN, 12)
        for p, rr in ((p1, MAVI), (p2, KIRMIZI)):
            _circ(o, cam, p, 95, rr, 255, 7)
            _circ(o, cam, (p[0] - 28, p[1] - 15), 16, BEYAZ, 255, 4); _circ(o, cam, (p[0] + 28, p[1] - 15), 16, BEYAZ, 255, 4)
            _circ(o, cam, (p[0] - 26, p[1] - 13), 7, KOYU, 255, 0); _circ(o, cam, (p[0] + 30, p[1] - 13), 7, KOYU, 255, 0)
    PL.append(Plan(c[9], c[10], DEFTER, [(c[9], 640, 960, 1.0), (c[10], 640, 955, 1.05)],
        efektler=[ef9, lambda o, t, cam: ef_etiket(o, t, W('dans') - .1, c[10] + .1, (640, 400), 'el ele dans', cam, KOYU, 56)]))

    # 10) Döngü: kanca kadrajı; bacak yine saat yönünde döner, "dinlemeyecek"te yön değiştirir.
    t_d2 = W('dinlemeyecek', 2) - .2
    def ac10(t):
        b = 7.0 * (t - c[10])
        return b if t < t_d2 else 7.0 * (t_d2 - c[10]) - 5.0 * (t - t_d2)
    PL.append(Plan(c[10], son, DEFTER, [(c[10], 640, 945, 1.08), (son - .6, 640, 955, 1.03), (son, 640, 960, 1.0)],
        efektler=[lambda o, t, cam: buyuk_bacak(o, t, cam, ac10(t), SARI if t < t_d2 else KIRMIZI, 2.4 if t < t_d2 else -2.4)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:11]]
    cues.append({'t': round(t_d, 3), 'type': 'boom'})
    return {
        'planlar': PL,
        'sure': son,
        'kapak': {'ust': 'elinle 6 yazınca', 'dev': 'ayağın', 'alt': 'neden döner?', 'until': 1.45, 'y': .15},
        'sarsinti': [(t_d, 8)],
        'kartlar': [(c[5] + .3, c[6] - .1, 'Kaynak: Baldissera ve ark. 1982', 'Neuroscience Letters: aynı taraf aynı yön', .52)],
        'altyazi_y': .71,
        'cues': cues,
    }
