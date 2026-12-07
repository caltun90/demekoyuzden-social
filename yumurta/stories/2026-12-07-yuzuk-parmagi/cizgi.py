# Yüzük parmağını neden tek başına kaldıramazsın? (7 Aralık 2026, 19:00) : çizgi stili, kalıp A (izleyici dener).
# El görselleri (parmak-el-duz, parmak-el-uc) indirildikten sonra 200 piksel yukarı kaydırıldı (altyazı parmakları kapatmasın).
import math
import numpy as np, cv2
from motor import Plan, ef_ok, ef_vurgu, etiket_img, over_paste, _fade, ease

DUZ, UC, KESIT, KIVRIK, KOSU = ('parmak-el-duz.png', 'parmak-el-uc.png', 'parmak-kesit.png',
                                'parmak-kesit-kivrik.png', 'parmak-kosucular.png')
# el görselleri (dünya pikseli)
YUZUK_UC, YUZUK_ORTA, YUZUK_KOK = (230, 1120), (340, 1005), (470, 870)
BOGUM = (600, 990)                                   # içe kıvrılmış orta parmağın boğumu
ISARET_UC, BAS_UC, SERCE_UC = (730, 1190), (1130, 1120), (130, 910)
# kesit görseli
KAS = (505, 1130, 775, 1640)
BANT = (650, 495, 900, 625)
YESIL, KIRMIZI, SARI, KOYU = (46, 160, 92), (226, 62, 52), (255, 214, 64), (30, 22, 44)


def ef_etiket(o, t, t0, t1, xy, yazi, cam, zemin=KOYU, size=60):
    """Dünya noktasında hafifçe büyüyerek beliren etiket."""
    a = _fade(t, t0, t1, .18)
    if a <= 0: return
    q = cam(np.array([xy], np.float32))[0]
    img = etiket_img(yazi, size, (255, 255, 255), zemin)
    k = 1 + .18 * (1 - ease((t - t0) / .2))
    if k > 1.005: img = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR)
    over_paste(o, img, q[0], q[1], a)


def ef_zorla(o, t, t0, t1, uc, kok, cam):
    """Kalkmaya çalışıp kalkamayan parmak: iki yanda titreyen çizgiler, uçan ter damlaları, büyüyüp sönen yukarı ok."""
    a = _fade(t, t0, t1, .15)
    if a <= 0: return
    A = int(255 * a)
    u, k = np.array(uc, np.float32), np.array(kok, np.float32)
    eks = (k - u) / np.linalg.norm(k - u); dik = np.array([-eks[1], eks[0]])
    for side in (-1, 1):
        for i in range(3):
            c = u + eks * (40 + i * 85) + dik * side * (78 + 10 * math.sin(t * 34 + i * 2 + side))
            p = cam(np.stack([c - eks * 26, c + eks * 26]))
            cv2.line(o, tuple(p[0].astype(int)), tuple(p[1].astype(int)), (20, 14, 30, A), 16, cv2.LINE_AA)
            cv2.line(o, tuple(p[0].astype(int)), tuple(p[1].astype(int)), (255, 255, 255, A), 9, cv2.LINE_AA)
    for i in range(3):                                # ter damlaları
        ph = ((t - t0) * 1.6 + i / 3) % 1
        c = u + eks * 150 + np.array([-70 + i * 70, -90 - ph * 170], np.float32)
        q = cam(np.array([c], np.float32))[0]
        al = int(A * (1 - ph)); r = 21
        cv2.circle(o, (int(q[0]), int(q[1])), r + 4, (20, 14, 30, al), -1, cv2.LINE_AA)
        cv2.circle(o, (int(q[0]), int(q[1])), r, (120, 200, 255, al), -1, cv2.LINE_AA)
    ph = ((t - t0) * 2.2) % 1                         # yukarı ok: büyür, geri düşer
    boy = 230 * (ease(ph / .6) if ph < .6 else 1 - ease((ph - .6) / .4))
    if boy > 22:
        b = u + eks * 60 + np.array([0, -70], np.float32)
        p = cam(np.stack([b, b + np.array([0, -boy], np.float32)]))
        cv2.arrowedLine(o, tuple(p[0].astype(int)), tuple(p[1].astype(int)), (20, 14, 30, A), 38, cv2.LINE_AA, tipLength=.45)
        cv2.arrowedLine(o, tuple(p[0].astype(int)), tuple(p[1].astype(int)), KIRMIZI + (A,), 24, cv2.LINE_AA, tipLength=.45)


def ef_bag(o, t, t0, t1, p0, p1, cam, renk=KIRMIZI):
    """İki nokta arasında gerilen bağ (p0'dan p1'e uzar, hafifçe titreşir)."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    g = ease((t - t0) / .4)
    P = cam(np.array([p0, p1], np.float32))
    e = P[0] + (P[1] - P[0]) * g
    A = int(255 * a)
    cv2.line(o, tuple(P[0].astype(int)), tuple(e.astype(int)), (20, 14, 30, A), 34, cv2.LINE_AA)
    cv2.line(o, tuple(P[0].astype(int)), tuple(e.astype(int)), renk + (A,), 20, cv2.LINE_AA)
    for q in (P[0], e):
        cv2.circle(o, tuple(q.astype(int)), 24, (20, 14, 30, A), -1, cv2.LINE_AA)
        cv2.circle(o, tuple(q.astype(int)), 15, (255, 255, 255, A), -1, cv2.LINE_AA)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    P = []

    # 0) KANCA: masadaki el, orta parmak kıvrık; yüzük parmağı kalkmaya çalışıyor, kalkamıyor. Kapak yazısı.
    P.append(Plan(c[0], c[1], DUZ, [(0, 560, 960, 1.0), (c[1], 545, 960, 1.12)],
        efektler=[lambda o, t, cam: ef_zorla(o, t, -.25, c[1] + .2, YUZUK_UC, YUZUK_KOK, cam)]))

    # 1) Dene: elini masaya koy, orta parmağını içe kıvır.
    P.append(Plan(c[1], c[2], DUZ, [(c[1], 560, 960, 1.0), (W('orta') - .15, 560, 960, 1.04), (W('içe'), 600, 1000, 1.45), (c[2], 600, 1000, 1.5)],
        efektler=[lambda o, t, cam: ef_ok(o, t, W('orta') - .1, c[2], (600, 790), (600, 925), 'orta parmak kıvrık', cam,
                                          renk=SARI, yazi_yeri=(600, 735))]))

    # 2) Şimdi öbür parmaklarını sırayla kaldır: dört parmağın ucunda sırayla beliren yukarı oklar.
    sira = [(BAS_UC, 0), (ISARET_UC, 1), (YUZUK_UC, 2), (SERCE_UC, 3)]
    t2 = W('öbür')
    P.append(Plan(c[2], c[3], DUZ, [(c[2], 600, 990, 1.3), (W('öbür'), 560, 960, 1.0), (c[3], 555, 960, 1.04)],
        efektler=[(lambda p, i: (lambda o, t, cam: ef_ok(o, t, t2 + i * .28, c[3], (p[0], p[1] - 40), (p[0], p[1] - 200), cam=cam,
                                                         renk=SARI, kalin=18)))(p, i) for p, i in sira]))

    # 3) Başparmak kalkar, işaret parmağı kalkar, serçe parmak da kalkar: kamera sırayla her birine gider.
    tb, ti, ts_ = W('Başparmak'), W('işaret'), W('serçe')
    P.append(Plan(c[3], c[4], UC, [(c[3], 1000, 930, 1.5), (ti - .25, 1000, 930, 1.55), (ti + .15, 700, 1080, 1.5),
                                   (ts_ - .25, 700, 1080, 1.55), (ts_ + .15, 330, 700, 1.4), (c[4], 330, 700, 1.45)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('kalkar') - .05, ti - .2, (1010, 720), 'başparmak: kalktı', cam, YESIL),
                  lambda o, t, cam: ef_etiket(o, t, W('kalkar', 2) - .05, ts_ - .2, (700, 860), 'işaret parmağı: kalktı', cam, YESIL),
                  lambda o, t, cam: ef_etiket(o, t, W('kalkar', 3) - .05, c[4], (420, 400), 'serçe parmak: kalktı', cam, YESIL)]))

    # 4) Yüzük parmağıysa masaya yapışmış gibi kalır: komik an, parmak zorlanıyor.
    P.append(Plan(c[4], c[5], UC, [(c[4], 560, 960, 1.05), (W('masaya', 2), 420, 1000, 1.45), (c[5], 400, 1010, 1.55)],
        efektler=[lambda o, t, cam: ef_zorla(o, t, c[4] + .1, c[5], (230, 1130), (470, 880), cam),
                  lambda o, t, cam: ef_etiket(o, t, W('yapışmış') - .1, c[5], (430, 790), 'yüzük parmağı: kalkmadı', cam, KIRMIZI)]))

    # 5) Peki onu tutan ne? Elin sırtına hızlı yaklaşma (kesite geçiş).
    P.append(Plan(c[5], c[6], DUZ, [(c[5], 560, 960, 1.0), (c[6], 620, 880, 2.3)],
        efektler=[lambda o, t, cam: ef_vurgu(o, t, W('tutan') - .1, c[6], (430, 760, 800, 1010), cam)]))

    # 6) KESİT: kas ön kolda durur, ele uzun tendonlarla iner. Kamera kastan parmaklara çıkar.
    P.append(Plan(c[6], c[7], KESIT, [(c[6], 640, 1280, 1.45), (W('durur', end=True), 640, 1280, 1.5), (W('uzun') + .5, 640, 640, 1.2), (c[7], 640, 600, 1.25)],
        efektler=[lambda o, t, cam: ef_vurgu(o, t, W('kas') - .15, W('ele'), KAS, cam),
                  lambda o, t, cam: ef_ok(o, t, W('kas') - .15, W('ele'), (930, 1300), (790, 1350), 'kas', cam, yazi_yeri=(900, 1215)),
                  lambda o, t, cam: ef_ok(o, t, W('tendonlarla') - .1, c[7], (930, 810), (760, 770), 'tendon', cam,
                                          renk=(120, 190, 255), yazi_yeri=(915, 735))]))

    # 7) İşaret ve serçe parmağın birer kası daha var (turuncu), yüzük parmağının yok.
    P.append(Plan(c[7], c[8], KESIT, [(c[7], 640, 690, 1.15), (c[8], 640, 650, 1.2)],
        efektler=[lambda o, t, cam: ef_ok(o, t, W('İşaret', 2) - .1, c[8], (300, 760), (465, 700), '+1 kas', cam, renk=(255, 150, 40), yazi_yeri=(300, 830)),
                  lambda o, t, cam: ef_ok(o, t, W('serçe', 2) - .1, c[8], (1010, 700), (850, 720), '+1 kas', cam, renk=(255, 150, 40), yazi_yeri=(1000, 770)),
                  lambda o, t, cam: ef_etiket(o, t, W('yüzük', 3) - .1, c[8], (790, 215), 'yüzük parmağı: yok', cam, KIRMIZI, 50)]))

    # 8) Üstelik tendonu iki komşusuna ince bantlarla bağlı: bantlara yakın plan.
    P.append(Plan(c[8], c[9], KESIT, [(c[8], 700, 520, 1.5), (W('bantlarla'), 760, 560, 2.2), (c[9], 765, 560, 2.3)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('tendonu') - .1, W('ince'), (800, 330), 'yüzük', cam, KOYU, 56),
                  lambda o, t, cam: ef_etiket(o, t, W('iki') - .1, W('ince'), (585, 330), 'orta', cam, KOYU, 56),
                  lambda o, t, cam: ef_etiket(o, t, W('komşusuna') - .1, W('ince'), (985, 520), 'serçe', cam, KOYU, 56),
                  lambda o, t, cam: ef_vurgu(o, t, W('bantlarla') - .2, c[9], BANT, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('bantlarla'), c[9], (775, 660), 'bant', cam, KOYU, 50)]))

    # 9) Orta parmak kıvrılınca bant gerilir, yüzük parmağını aşağıda tutar.
    tk = W('kıvrılınca') + .15
    P.append(Plan(c[9], tk, KESIT, [(c[9], 640, 560, 1.3), (tk, 640, 540, 1.36)]))
    P.append(Plan(tk, c[10], KIVRIK, [(tk, 640, 540, 1.36), (W('bant'), 700, 540, 1.6), (W('gerilir') + .3, 760, 570, 2.1), (W('yüzük', 4), 760, 560, 2.1),
                                      (W('aşağıda'), 780, 420, 1.5), (c[10], 780, 400, 1.55)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('gerilir'), W('yüzük', 4), (770, 690), 'bant gerildi', cam, KIRMIZI, 46),
                  lambda o, t, cam: ef_ok(o, t, W('aşağıda') - .1, c[10], (735, 130), (735, 340), 'kalkamıyor', cam, renk=KIRMIZI,
                                          yazi_yeri=(570, 235), kalin=22)]))

    # 10) Tıpkı ayakları birbirine bağlı iki koşucu gibi: biri çömelirse öbürü zıplayamaz.
    P.append(Plan(c[10], c[11], KOSU, [(c[10], 640, 960, 1.0), (W('birbirine') - .2, 640, 980, 1.05), (W('bağlı', 2) + .2, 640, 1355, 1.7),
                                       (W('biri') - .15, 640, 1355, 1.75), (W('biri') + .3, 500, 1190, 1.4), (W('öbürü') - .15, 500, 1180, 1.45),
                                       (W('öbürü') + .3, 820, 640, 1.35), (c[11], 820, 620, 1.4)]))

    # 11) Döngü: kancadaki kadraja dön. Yüzük parmağı güçsüz değil, komşusuna bağlı.
    P.append(Plan(c[11], son, DUZ, [(c[11], 545, 960, 1.12), (son, 560, 960, 1.0)],
        efektler=[lambda o, t, cam: ef_bag(o, t, W('hiç') - .15, son + 1, (430, 900), (585, 965), cam),
                  lambda o, t, cam: ef_zorla(o, t, c[11], son + 1, YUZUK_UC, YUZUK_KOK, cam)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:-1]] + [{'t': round(tk, 3), 'type': 'whoosh'}]
    vur = [W('koy') + .1, W('gerilir') + .1]
    cues += [{'t': round(t, 3), 'type': 'boom'} for t in vur]
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'yüzük', 'dev': 'parmağın', 'alt': 'neden tek başına kalkmıyor?', 'until': 1.6, 'y': .15},
        'sarsinti': [(vur[0], 14), (vur[1], 12)],
        'kartlar': [(W('birer') - .1, c[8] - .05, 'StatPearls (NCBI)', 'işaret ve serçe parmağın ek kası var', .56)],
        'altyazi_y': .71,
        'cues': cues,
    }
