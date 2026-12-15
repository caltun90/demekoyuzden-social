# Denizaltı nasıl batıp çıkar? (15 Aralık 2026, 12:00) : çizgi stili, kalıp B (mühendislik).
# Görseller: arkaplan/deniz-kesit-dikey.png, karakter/denizalti/yan.png, karakter/emre/yuzuyor.png
# (gorsel/istek/2026-12-15-denizalti-kasinti.json). Balast tanklarının kesiti, su seviyesi, hava kabarcıkları kodla çizilir.
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, ef_hiz_cizgileri, _fade, ease, keyed
from yardimci import ef_etiket

DENIZ = 'deniz-kesit-dikey.png'
YUZEY = 370                       # su yüzeyi (dünya y)
DIP = 1760                        # kum
SARI, KIRMIZI, YESIL, KOYU, MAVI = (255, 214, 64), (226, 62, 52), (46, 160, 92), (30, 22, 44), (40, 130, 220)
CIZGI = (52, 34, 30)
SU = (70, 150, 230)
HAVA = (236, 244, 250)

# denizalti/yan.png: bbox (25, 93)-(1510, 916), merkez (767.5, 504.5), boy 823
BX, BY, BH = 767.5, 504.5, 823.0
TANKLAR = [(280, 725, 640, 880), (930, 725, 1330, 880)]   # resim pikseli: arka ve ön balast tankı
TRIM = (680, 760, 880, 860)                                 # küçük ayar tankı (ortada)
SUB_H = 460


def sp(px, py, pos, h=SUB_H):
    """Denizaltı resmindeki noktayı dünyaya çevirir (pos: merkez x, y)."""
    k = h / BH
    return (pos[0] + (px - BX) * k, pos[1] + (py - BY) * k)


def tank_ciz(o, cam, pos, seviye, a=1.0, h=SUB_H, kutular=TANKLAR, dalga_t=0.0):
    """Kesit: tankın içi görünür; altta su (seviye 0-1), üstte hava."""
    if a <= 0: return
    A = int(255 * a)
    for (x0, y0, x1, y1) in kutular:
        p0 = cam(np.array([sp(x0, y0, pos, h)], np.float32))[0]; p1 = cam(np.array([sp(x1, y1, pos, h)], np.float32))[0]
        X0, Y0, X1, Y1 = int(p0[0]), int(p0[1]), int(p1[0]), int(p1[1])
        r = max(6, (Y1 - Y0) // 4)
        m = np.zeros(o.shape[:2], np.uint8)
        cv2.rectangle(m, (X0 + r, Y0), (X1 - r, Y1), 255, -1); cv2.rectangle(m, (X0, Y0 + r), (X1, Y1 - r), 255, -1)
        for cx, cy in ((X0 + r, Y0 + r), (X1 - r, Y0 + r), (X0 + r, Y1 - r), (X1 - r, Y1 - r)): cv2.circle(m, (cx, cy), r, 255, -1, cv2.LINE_AA)
        hava = np.zeros_like(o); hava[:] = HAVA + (A,)
        o[m > 0] = hava[m > 0]
        sv = max(0.0, min(1.0, seviye))
        if sv > 0:
            yl = Y1 - (Y1 - Y0) * sv
            su = np.zeros(o.shape[:2], np.uint8)
            xs = np.arange(X0, X1 + 1)
            top = yl + 5 * np.sin(xs / 18 + dalga_t * 6) * (1 if sv < .98 else 0)
            pts = np.concatenate([np.stack([xs, top], 1), [[X1, Y1 + 2], [X0, Y1 + 2]]]).astype(np.int32)
            cv2.fillPoly(su, [pts], 255)
            su &= m
            o[su > 0] = SU + (A,)
            # ince parlama
            o[(su > 0) & (np.abs(np.arange(o.shape[0])[:, None] - (yl + 10)) < 3)] = (150, 205, 250, A)
        cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(o, cnts, -1, CIZGI + (A,), max(4, (Y1 - Y0) // 14), cv2.LINE_AA)


def kabarcik(o, t, t0, t1, kaynak, cam, yon=-1, boy=320, n=10, r=16, renk=HAVA, yayil=60):
    """Kaynaktan yukarı (yon=-1) ya da aşağı akan kabarcıklar."""
    a = _fade(t, t0, t1, .15)
    if a <= 0: return
    A = int(255 * a)
    for i in range(n):
        u = ((t - t0) * 1.4 + i / n) % 1
        x = kaynak[0] + math.sin(i * 2.1 + u * 6) * yayil * u + (i % 3 - 1) * 14
        y = kaynak[1] + yon * boy * u
        q = cam(np.array([(x, y)], np.float32))[0].astype(int)
        rr = int(r * (.6 + .6 * u))
        cv2.circle(o, tuple(q), rr + 4, CIZGI + (int(A * (1 - u * .7)),), -1, cv2.LINE_AA)
        cv2.circle(o, tuple(q), rr, renk + (int(A * (1 - u * .7)),), -1, cv2.LINE_AA)


def akis_ok(o, t, t0, t1, p0, p1, cam, renk=SU):
    """Akan su/hava oku: tekrar tekrar ilerleyen kısa oklar."""
    a = _fade(t, t0, t1, .15)
    if a <= 0: return
    A = int(255 * a)
    for i in range(2):
        u = ((t - t0) * 1.6 + i / 2) % 1
        a0 = np.array(p0) + (np.array(p1) - np.array(p0)) * u * .6
        a1 = a0 + (np.array(p1) - np.array(p0)) * .4
        q = cam(np.array([a0, a1], np.float32)).astype(int)
        cv2.arrowedLine(o, tuple(q[0]), tuple(q[1]), CIZGI + (A,), 26, cv2.LINE_AA, tipLength=.45)
        cv2.arrowedLine(o, tuple(q[0]), tuple(q[1]), renk + (A,), 14, cv2.LINE_AA, tipLength=.45)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    SUB_YUZEY = YUZEY - 30        # yüzerken merkez (kule ve gövde üstü suyun üstünde)
    ORTA = (640, 1000)

    def sub(yol, z=2):
        return K('denizalti', 'yan', yol[0][1], yol[0][2], SUB_H, hareket='sabit', ucus=True, yol=yol, z=z)

    def tank(yol, sev, kutular=TANKLAR):
        return lambda o, t, cam: tank_ciz(o, cam, keyed(yol, t), sev(t) if callable(sev) else sev, kutular=kutular, dalga_t=t)

    def lin(t, t0, t1, a, b):
        return a + (b - a) * ease(min(1, max(0, (t - t0) / max(t1 - t0, .01))))

    def alt_delik(yol, t, i):   # tankın alt ortası (dünya)
        x0, y0, x1, y1 = TANKLAR[i]
        return sp((x0 + x1) / 2, y1, keyed(yol, t))

    def ust_delik(yol, t, i):
        x0, y0, x1, y1 = TANKLAR[i]
        return sp((x0 + x1) / 2, y0, keyed(yol, t))

    P = []
    # 0) KANCA: su altında tek büyük denizaltı, kesitte tanklara deniz suyu doluyor (içiyor). Kapak üstte.
    y0 = [(0, ORTA[0], 1060), (c[1], ORTA[0], 1080)]
    P.append(Plan(c[0], c[1], DENIZ, [(0, 640, 1060, 1.12), (c[1], 640, 1070, 1.18)],
        karakterler=[sub(y0)],
        efektler=[tank(y0, lambda t: .15 + .55 * min(1, t / 1.8)),
                  lambda o, t, cam: [akis_ok(o, t, 0, c[1] + .1, (alt_delik(y0, t, i)[0], alt_delik(y0, t, i)[1] + 160), alt_delik(y0, t, i), cam) for i in (0, 1)]]))

    # 1) İki yanında dev tanklar var, yüzerken içleri hava dolu: yüzeyde denizaltı, tanklar vurgulu, boş.
    y1 = [(c[1], 640, SUB_YUZEY), (c[2], 640, SUB_YUZEY + 6)]
    P.append(Plan(c[1], c[2], DENIZ, [(c[1], 640, 520, 1.25), (c[2], 640, 520, 1.3)],
        karakterler=[sub(y1)],
        efektler=[tank(y1, 0.0),
                  lambda o, t, cam: [ef_vurgu(o, t, W('tanklar') - .1, c[2] + .1,
                                              (*sp(TANKLAR[i][0] - 20, TANKLAR[i][1] - 20, keyed(y1, t)), *sp(TANKLAR[i][2] + 20, TANKLAR[i][3] + 20, keyed(y1, t))), cam) for i in (0, 1)],
                  lambda o, t, cam: ef_etiket(o, t, W('tanklar') - .05, c[2] + .1, (640, 660), 'balast tankları', cam, KOYU, 58),
                  lambda o, t, cam: ef_etiket(o, t, W('havayla') - .1, c[2] + .1, (640, 770), 'içi hava dolu', cam, (120, 140, 160), 56)]))

    # 2) Üstteki kapaklar açılır, hava kaçar: yüzeyde, tank üstlerinden fışkıran hava.
    y2 = [(c[2], 640, SUB_YUZEY + 6), (c[3], 640, SUB_YUZEY + 20)]
    t_kac = W('kaçar') - .4
    P.append(Plan(c[2], c[3], DENIZ, [(c[2], 640, 520, 1.25), (c[3], 640, 500, 1.3)],
        karakterler=[sub(y2)],
        efektler=[tank(y2, lambda t: lin(t, t_kac, c[3] + .5, 0, .2)),
                  lambda o, t, cam: [kabarcik(o, t, W('kapaklar') + .1, c[3] + .1, ust_delik(y2, t, i), cam, boy=360, n=9, r=18) for i in (0, 1)],
                  lambda o, t, cam: ef_etiket(o, t, W('kapaklar') - .05, c[3] + .1, (640, 660), 'kapaklar açık', cam, KOYU, 58),
                  lambda o, t, cam: ef_etiket(o, t, t_kac, c[3] + .1, (640, 770), 'hava kaçar', cam, (120, 140, 160), 58)]))

    # 3) Alttaki deliklerden içeri deniz suyu dolar: oklar alttan içeri, seviye yükselir.
    y3 = [(c[3], 640, SUB_YUZEY + 20), (c[4], 640, SUB_YUZEY + 40)]
    P.append(Plan(c[3], c[4], DENIZ, [(c[3], 640, 560, 1.25), (c[4], 640, 600, 1.25)],
        karakterler=[sub(y3)],
        efektler=[tank(y3, lambda t: lin(t, W('deliklerden') - .1, c[4], .2, .85)),
                  lambda o, t, cam: [akis_ok(o, t, W('deliklerden') - .1, c[4] + .1, (alt_delik(y3, t, i)[0], alt_delik(y3, t, i)[1] + 170), alt_delik(y3, t, i), cam) for i in (0, 1)],
                  lambda o, t, cam: [kabarcik(o, t, c[3], c[4] + .1, ust_delik(y3, t, i), cam, boy=260, n=6, r=14) for i in (0, 1)],
                  lambda o, t, cam: ef_etiket(o, t, W('deniz', 2) - .1, c[4] + .1, (640, 820), 'deniz suyu', cam, MAVI, 60)]))

    # 4) Ağırlaşır ve batmaya başlar: denizaltı yüzeyden aşağı iner, kamera takip eder.
    y4 = [(c[4], 640, SUB_YUZEY + 40), (W('batmaya') - .2, 640, SUB_YUZEY + 120), (c[5], 640, 900)]
    P.append(Plan(c[4], c[5], DENIZ, [(c[4], 640, 620, 1.2), (W('batmaya'), 640, 700, 1.2), (c[5], 640, 980, 1.2)],
        karakterler=[sub(y4)],
        efektler=[tank(y4, lambda t: lin(t, c[4], W('batmaya'), .85, .97)),
                  lambda o, t, cam: ef_ok(o, t, W('batmaya') - .1, c[5] + .1, (980, keyed(y4, t)[1] - 120), (980, keyed(y4, t)[1] + 180), cam=cam, renk=MAVI, kalin=22),
                  lambda o, t, cam: ef_etiket(o, t, W('ağırlaşır') - .1, c[5] + .1, (640, keyed(y4, t)[1] - 260), 'ağırlaştı', cam, KOYU, 60)]))

    # 5) Fazla su alırsa taş gibi dibe gider: komik düşüş, dibe çarpma (sarsıntı).
    t_dip = W('gider') - .15
    y5 = [(c[5], 640, 900), (W('taş') - .1, 640, 1000), (t_dip, 640, DIP - 190), (c[6], 640, DIP - 185)]
    P.append(Plan(c[5], c[6], DENIZ, [(c[5], 640, 1000, 1.15), (t_dip, 640, 1380, 1.15), (c[6], 640, 1400, 1.18)],
        karakterler=[sub(y5)],
        efektler=[tank(y5, 1.0),
                  lambda o, t, cam: ef_hiz_cizgileri(o, t, (640, keyed(y5, t)[1] - 330), -1, cam, n=5) if W('taş') - .1 < t < t_dip else None,
                  lambda o, t, cam: ef_etiket(o, t, W('fazla') - .1, c[6] + .1, (640, keyed(y5, t)[1] - 300), 'fazla su!', cam, KIRMIZI, 62),
                  lambda o, t, cam: kabarcik(o, t, t_dip, c[6] + .1, (360, DIP - 40), cam, boy=200, n=8, r=20, renk=(230, 205, 150), yayil=120)]))

    # 6) Küçük tanklarla ince ayar, suda asılı kalır: ortada denizaltı, küçük trim tankı, kesikli denge çizgisi.
    y6 = [(c[6], 640, 1000), (c[7], 640, 1000)]
    P.append(Plan(c[6], c[7], DENIZ, [(c[6], 640, 1000, 1.2), (W('asılı'), 640, 1000, 1.25), (c[7], 640, 990, 1.28)],
        karakterler=[sub(y6)],
        efektler=[tank(y6, .55),
                  lambda o, t, cam: tank_ciz(o, cam, keyed(y6, t), .5 + .12 * math.sin(t * 3), kutular=[TRIM], dalga_t=t) if t > W('küçük') - .1 else None,
                  lambda o, t, cam: ef_vurgu(o, t, W('küçük') - .1, W('asılı') - .1, (*sp(TRIM[0] - 20, TRIM[1] - 20, (640, 1000)), *sp(TRIM[2] + 20, TRIM[3] + 20, (640, 1000))), cam),
                  lambda o, t, cam: ef_etiket(o, t, W('küçük') - .05, W('asılı') - .1, (640, 690), 'ince ayar', cam, KOYU, 58),
                  lambda o, t, cam: ef_etiket(o, t, W('asılı') - .1, c[7] + .1, (640, 690), 'ne batar ne çıkar', cam, YESIL, 58)]))

    # 7) Çıkmak için tanklara basınçlı hava üflenir: tank üstlerinden içeri beyaz hava okları.
    y7 = [(c[7], 640, 1000), (c[8], 640, 990)]
    P.append(Plan(c[7], c[8], DENIZ, [(c[7], 640, 1040, 1.35), (c[8], 640, 1050, 1.42)],
        karakterler=[sub(y7)],
        efektler=[tank(y7, lambda t: lin(t, W('üflenir') - .2, c[8] + .5, .97, .8)),
                  lambda o, t, cam: [akis_ok(o, t, W('basınçlı') - .2, c[8] + .1, (ust_delik(y7, t, i)[0], ust_delik(y7, t, i)[1] - 170), (ust_delik(y7, t, i)[0], ust_delik(y7, t, i)[1] + 30), cam, renk=HAVA) for i in (0, 1)],
                  lambda o, t, cam: ef_etiket(o, t, W('basınçlı') - .1, c[8] + .1, (640, 760), 'basınçlı hava', cam, (120, 140, 160), 60)]))

    # 8) Hava suyu dışarı iter, hafifler, yüzeye çıkar: su alttan fışkırır, seviye düşer, denizaltı yükselir.
    t_cik = W('yüzeye') - .3
    y8 = [(c[8], 640, 990), (W('hafifler') - .1, 640, 960), (c[9] - .1, 640, SUB_YUZEY + 20)]
    P.append(Plan(c[8], c[9], DENIZ, [(c[8], 640, 1050, 1.2), (W('hafifler'), 640, 960, 1.2), (c[9], 640, 560, 1.2)],
        karakterler=[sub(y8)],
        efektler=[tank(y8, lambda t: lin(t, c[8], W('hafifler') + .3, .8, .02)),
                  lambda o, t, cam: [akis_ok(o, t, c[8], W('hafifler') + .4, alt_delik(y8, t, i), (alt_delik(y8, t, i)[0], alt_delik(y8, t, i)[1] + 200), cam) for i in (0, 1)],
                  lambda o, t, cam: ef_ok(o, t, W('hafifler') - .1, c[9] + .1, (980, keyed(y8, t)[1] + 160), (980, keyed(y8, t)[1] - 140), cam=cam, renk=YESIL, kalin=22),
                  lambda o, t, cam: ef_etiket(o, t, W('hafifler') - .1, c[9] + .1, (640, keyed(y8, t)[1] + 330), 'hafifledi', cam, YESIL, 60)]))

    # 9) Tıpkı ciğerini havayla doldurunca yüzmen, nefesini verince batman: Emre yüzeyde, nefes verince biraz batar.
    t_nef = W('nefesini') - .05
    EM = [(c[9], 640, 1480), (t_nef, 640, 1480), (t_nef + 1.0, 640, 1640), (c[10], 640, 1650)]
    P.append(Plan(c[9], c[10], DENIZ, [(c[9], 640, 820, 1.2), (c[10], 640, 900, 1.2)],
        karakterler=[K('emre', 'yuzuyor', 640, 1480, 1250, hareket='nefes', yol=EM)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('ciğerini') - .1, t_nef, (640, 250), 'nefes dolu: yüzer', cam, YESIL, 58),
                  lambda o, t, cam: kabarcik(o, t, t_nef, c[10] + .1, (keyed(EM, t)[0] + 30, keyed(EM, t)[1] - 1030), cam, boy=320, n=8, r=16),
                  lambda o, t, cam: ef_etiket(o, t, t_nef + .1, c[10] + .1, (640, 250), 'nefes ver: batar', cam, MAVI, 58)]))

    # 10) Döngü: kancadaki kadraj; su içer batar, hava üfler çıkar.
    y10 = [(c[10], ORTA[0], 1080), (son, ORTA[0], 1060)]
    P.append(Plan(c[10], son, DENIZ, [(c[10], 640, 1070, 1.18), (son, 640, 1060, 1.12)],
        karakterler=[sub(y10)],
        efektler=[tank(y10, lambda t: .5 + .2 * math.sin((t - c[10]) * 2)),
                  lambda o, t, cam: ef_etiket(o, t, W('su', 2) - .1, son + 1, (450, 760), 'su: batar', cam, MAVI, 60),
                  lambda o, t, cam: ef_etiket(o, t, W('hava', 4) - .1, son + 1, (840, 760), 'hava: çıkar', cam, (120, 140, 160), 60)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:-1]]
    cues += [{'t': round(t_dip, 3), 'type': 'boom'}]
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'bu dev', 'dev': 'denizaltı', 'alt': 'nasıl batıp çıkıyor?', 'until': 1.45, 'y': .15},
        'sarsinti': [(t_dip, 12)],
        'kartlar': [],
        'altyazi_y': .71,
        'cues': cues,
    }
