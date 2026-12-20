# Buzdolabı içini nasıl soğutuyor? (20 Aralık 2026, 12:00) : çizgi stili, kalıp B (gündelik mühendislik).
# OpenAI görsel kredisi yok; buzdolabı kesiti kodla (arkaplan_ciz.py -> arkaplan/buzdolabi-kesit.png). Kadrodan: oturma-odasi.
# Soğutucu akışkanın döngüsü (renkli noktalar), ısı dalgaları, açık kapak, kolonya damlaları bu dosyada kodla çizilir. Kadro: emre.
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_vurgu, ef_koku, _fade, ease, keyed
from yardimci import ef_etiket, yol_nokta

BG, ODA = 'buzdolabi-kesit.png', 'oturma-odasi.png'
OY = -260
KOYU, KIRMIZI, MAVI, SARI, TURUNCU = (30, 22, 44), (226, 62, 52), (40, 120, 220), (255, 214, 64), (255, 140, 50)

# soğutucu akışkanın yolu: vana -> buharlaştırıcı (içeride) -> emme borusu -> kompresör -> yoğuşturucu (arkada) -> vana
EV = [(700, 690), (700, 760), (690, 760)]
for i in range(6):
    y = 760 + i * 36
    EV += [(630, y + 18), (690, y + 36)]
SUC = [(690, 976), (760, 976), (760, 1680), (792, 1680), (850, 1660)]
DIS = [(880, 1602), (880, 1578), (790, 1578), (790, 1560)]
CON = []
for i in range(12):
    y = 1560 - i * 70
    CON += [(830, y - 35), (790, y - 70)]
CON = CON[:-1] + [(790, 720), (790, 680), (760, 680)]
VANA = [(735, 680), (700, 680)]
YOL = EV + SUC + DIS + CON + VANA
_P = np.array(YOL, np.float32); _seg = np.linalg.norm(_P[1:] - _P[:-1], axis=1); _cum = np.concatenate([[0], np.cumsum(_seg)]) / _seg.sum()
U_KOMP = _cum[len(EV) + len(SUC) - 1]          # kompresör çıkışı
U_VANA = _cum[len(YOL) - 2]                    # vana girişi


def _sc(cam):
    q = cam(np.array([[0, 0], [100, 0]], np.float32)); return (q[1, 0] - q[0, 0]) / 100


def renk_u(u):
    if u < U_KOMP - .02: return (90, 190, 255)
    if u < U_KOMP: return (200, 120, 200)
    if u < U_VANA:   # sıcak: kırmızıdan turuncuya soğur
        k = (u - U_KOMP) / (U_VANA - U_KOMP); return (int(240 + 10 * k), int(60 + 120 * k), int(50 + 40 * k))
    return (120, 210, 255)


def akis(o, t, t0, t1, cam, n=34, hiz=.075, r=13, A=1.0):
    a = _fade(t, t0, t1, .25) * A
    if a <= 0: return
    k = _sc(cam); AA = int(255 * a)
    for i in range(n):
        u = ((t - t0) * hiz + i / n) % 1
        q = cam(np.array([yol_nokta(YOL, u)], np.float32))[0]
        rr = max(3, int(r * k))
        cv2.circle(o, (int(q[0]), int(q[1])), rr + max(2, int(5 * k)), (20, 14, 30, AA), -1, cv2.LINE_AA)
        cv2.circle(o, (int(q[0]), int(q[1])), rr, renk_u(u) + (AA,), -1, cv2.LINE_AA)


def isi(o, t, t0, t1, cam, x0=850, y0=760, y1=1560, guc=1.0, n=5):
    """Arka borulardan mutfağa doğru (sağa) akan sıcak dalgalar."""
    a = _fade(t, t0, t1, .3)
    if a <= 0: return
    k = _sc(cam)
    for j in range(n):
        y = y0 + (j + .5) * (y1 - y0) / n
        for m in range(2):
            u = ((t - t0) * .55 + j * .23 + m * .5) % 1
            xs = np.linspace(0, 1, 16)
            pts = [(x0 + 30 + u * 260 * guc + v * 120, y + math.sin(v * 7 + t * 6 + j) * 14) for v in xs]
            q = cam(np.array(pts, np.float32)).astype(np.int32)
            A = int(230 * a * math.sin(math.pi * u))
            cv2.polylines(o, [q], False, (20, 14, 30, A), max(3, int(18 * k)), cv2.LINE_AA)
            cv2.polylines(o, [q], False, (255, 120 + 40 * m, 60, A), max(2, int(10 * k)), cv2.LINE_AA)


def soguk_ic(o, t, t0, t1, cam):
    """Yiyeceklerden buharlaştırıcıya akan ısı izleri."""
    for i, (src, dst) in enumerate([((480, 1150), (650, 900)), ((620, 1330), (660, 940)), ((410, 1470), (640, 960))]):
        mid = ((src[0] + dst[0]) / 2 - 60, (src[1] + dst[1]) / 2)
        ef_koku(o, t, [src, mid, dst], t0 + i * .2, t1, renk=(255, 120, 60), kalinlik=12, cam=cam)


def kabarcik(o, t, t0, t1, cam):
    a = _fade(t, t0, t1, .25)
    if a <= 0: return
    k = _sc(cam)
    for i in range(14):
        u = ((t - t0) * .9 + i / 14) % 1
        p = yol_nokta(EV, (i * .137) % 1)
        q = cam(np.array([(p[0] + math.sin(i + t * 3) * 10, p[1] - u * 70)], np.float32))[0]
        cv2.circle(o, (int(q[0]), int(q[1])), max(2, int((5 + 7 * u) * k)), (255, 255, 255, int(220 * a * (1 - u))), max(2, int(3 * k)), cv2.LINE_AA)


def kapak_acik(o, t, t0, cam):
    if t < t0: return
    g = ease(min(1, (t - t0) / .45))
    xl = 250 - 95 * g
    q = cam(np.array([(250, 1015), (xl, 1050), (xl, 1700), (250, 1735)], np.float32)).astype(np.int32)
    k = _sc(cam)
    cv2.fillPoly(o, [q], (214, 220, 226, 255), cv2.LINE_AA)
    cv2.polylines(o, [q], True, KOYU + (255,), max(2, int(7 * k)), cv2.LINE_AA)
    if g > .6:   # dışarı dökülen soğuk hava
        for j in range(4):
            u = ((t - t0) * .7 + j * .25) % 1
            pts = [(240 - v * 120 * (.4 + u), 1600 + j * 30 + v * 120 + math.sin(v * 6 + t * 5) * 10) for v in np.linspace(0, 1, 14)]
            qq = cam(np.array(pts, np.float32)).astype(np.int32)
            cv2.polylines(o, [qq], False, (150, 215, 255, int(200 * math.sin(math.pi * u))), max(2, int(10 * k)), cv2.LINE_AA)


def kolonya(o, t, t0, t1, cam, el):
    """Ele düşen damlalar ve elden yükselen serin buhar."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    k = _sc(cam)
    for i in range(8):
        u = ((t - t0) * 1.4 + i / 8) % 1
        q = cam(np.array([(el[0] + math.sin(i * 2.1) * 30, el[1] - 140 - u * 60 + 200 * u)], np.float32))[0]
        if u < .5:
            cv2.circle(o, (int(q[0]), int(q[1])), max(2, int(8 * k)), (170, 230, 255, int(230 * a)), -1, cv2.LINE_AA)
    for i in range(4):
        u = ((t - t0) * .6 + i / 4) % 1
        pts = [(el[0] - 40 + i * 25 + math.sin(v * 6 + t * 4 + i) * 12, el[1] - 20 - v * 200 * (.5 + u)) for v in np.linspace(0, 1, 12)]
        q = cam(np.array(pts, np.float32)).astype(np.int32)
        cv2.polylines(o, [q], False, (220, 245, 255, int(200 * a * math.sin(math.pi * u))), max(2, int(10 * k)), cv2.LINE_AA)


def kompresor_atis(o, t, t0, t1, cam):
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    k = _sc(cam); s = 1 + .06 * abs(math.sin(t * 14))
    c = np.array([857, 1670]); pts = (np.array([(790, 1650), (815, 1610), (880, 1600), (920, 1630), (925, 1740), (790, 1740)], np.float32) - c) * s + c
    q = cam(pts).astype(np.int32)
    cv2.polylines(o, [q], True, (255, 90, 60, int(255 * a)), max(3, int(12 * k)), cv2.LINE_AA)
    for j in range(3):   # titreşim çizgileri
        x = 940 + j * 22
        P = cam(np.array([(x, 1630 + 10 * math.sin(t * 20 + j)), (x, 1700 + 10 * math.sin(t * 20 + j))], np.float32)).astype(int)
        cv2.line(o, tuple(P[0]), tuple(P[1]), KOYU + (int(255 * a),), max(2, int(6 * k)), cv2.LINE_AA)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    P = []
    HOOK = [(0, 560, 934, 1.15), (1.0, 560, 960, 1.22), (c[1], 560, 970, 1.25)]
    # 0) KANCA: kesit buzdolabı, akışkan döner, arkadan sıcak dalgalar çıkar.
    P.append(Plan(c[0], c[1], BG, HOOK, efektler=[lambda o, t, cam: akis(o, t, -1, c[1] + .3, cam),
                                                 lambda o, t, cam: isi(o, t, -.6, c[1] + .3, cam)]))
    # 1) Arkasına elini uzat: Emre sağda, eli arka borulara.
    P.append(Plan(c[1], c[2], BG, [(c[1], 880, 1300, 1.25), (c[2], 890, 1320, 1.3)],
        karakterler=[K('emre', [(c[1], 'uzanir'), (W('hissedersin') - .1, 'saskin')], 1030, 1760, 800, flip=True, hareket='nefes')],
        efektler=[lambda o, t, cam: isi(o, t, c[1], c[2] + .2, cam, guc=.7),
                  lambda o, t, cam: ef_etiket(o, t, W('ılık') - .1, c[2] + .1, (980, 1000), 'ılık!', cam, KIRMIZI, 60)]))
    # 2) Yemeklerden çekilmiş ısı.
    P.append(Plan(c[2], c[3], BG, [(c[2], 520, 1220, 1.55), (c[3], 540, 1200, 1.62)],
        efektler=[lambda o, t, cam: soguk_ic(o, t, W('yemeklerden') - .2, c[3] + .2, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('yemeklerden') - .1, c[3] + .1, (500, 1000), 'yemeklerin ısısı', cam, KIRMIZI, 56)]))
    # 3) Peki ısıyı nasıl taşıyor? Borular vurgulanır.
    P.append(Plan(c[3], c[4], BG, [(c[3], 700, 1150, 1.2), (c[4], 710, 1150, 1.26)],
        efektler=[lambda o, t, cam: ef_vurgu(o, t, c[3] + .1, c[4] + .1, (600, 650, 860, 1760), cam),
                  lambda o, t, cam: ef_etiket(o, t, W('taşıyor', 2) - .3, c[4] + .1, (430, 860), 'borular?', cam, KOYU, 64)]))
    # 4) Soğutucu akışkan dolaşıyor.
    P.append(Plan(c[4], c[5], BG, [(c[4], 680, 1180, 1.3), (c[5], 690, 1160, 1.36)],
        efektler=[lambda o, t, cam: akis(o, t, W('borularda') - .2, c[5] + .3, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('soğutucu') - .1, c[5] + .1, (560, 1050), 'soğutucu akışkan', cam, MAVI, 56)]))
    # 5) Buharlaşırken ısıyı çeker: buharlaştırıcıya yakın.
    P.append(Plan(c[5], c[6], BG, [(c[5], 600, 900, 2.0), (c[6], 610, 920, 2.15)],
        efektler=[lambda o, t, cam: akis(o, t, c[5] - 1, c[6] + .3, cam),
                  lambda o, t, cam: kabarcik(o, t, W('buharlaşıyor') - .1, c[6] + .3, cam),
                  lambda o, t, cam: soguk_ic(o, t, W('etraftaki') - .3, c[6] + .2, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('buharlaşırken') - .1, c[6] + .1, (600, 1050), 'buharlaşırken ısı çeker', cam, MAVI, 50)]))
    # 6) Tıpkı kolonya: oturma odasında Emre eline döker, serinler.
    EL = (640, 1080)
    P.append(Plan(c[6], c[7], ODA, [(c[6], 640, 1180, 1.25), (c[7], 640, 1150, 1.32)],
        karakterler=[K('emre', [(c[6], 'bardak'), (W('serinletmesi') - .15, 'serin')], 640, 1700, 900, hareket='nefes')],
        efektler=[lambda o, t, cam: kolonya(o, t, W('kolonyanın') - .1, c[7] + .2, cam, (770, 1150)),
                  lambda o, t, cam: ef_etiket(o, t, W('uçarken') - .1, c[7] + .1, (640, 640), 'kolonya uçar, el serinler', cam, MAVI, 46)]))
    # 7) Kompresör sıkıştırır ve ısıtır.
    P.append(Plan(c[7], c[8], BG, [(c[7], 820, 1540, 1.8), (c[8], 830, 1560, 1.9)],
        efektler=[lambda o, t, cam: akis(o, t, c[7] - 1, c[8] + .3, cam),
                  lambda o, t, cam: kompresor_atis(o, t, W('kompresör') - .1, c[8] + .2, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('kompresör') - .1, c[8] + .1, (860, 1530), 'kompresör', cam, KOYU, 58),
                  lambda o, t, cam: ef_etiket(o, t, W('ısıtıyor') - .2, c[8] + .1, (760, 1420), 'sıkıştırır = ısıtır', cam, KIRMIZI, 54)]))
    # 8) Arka borularda ısı mutfağa.
    P.append(Plan(c[8], c[9], BG, [(c[8], 860, 1160, 1.4), (c[9], 880, 1140, 1.48)],
        efektler=[lambda o, t, cam: akis(o, t, c[8] - 1, c[9] + .3, cam),
                  lambda o, t, cam: isi(o, t, W('ısısını') - .3, c[9] + .3, cam, guc=1.0),
                  lambda o, t, cam: ef_etiket(o, t, W('mutfağa') - .1, c[9] + .1, (1040, 880), 'ısı mutfağa', cam, KIRMIZI, 58)]))
    # 9) Dar vana: basınç düşer, buz gibi.
    P.append(Plan(c[9], c[10], BG, [(c[9], 730, 760, 2.3), (c[10], 720, 770, 2.45)],
        efektler=[lambda o, t, cam: akis(o, t, c[9] - 1, c[10] + .3, cam),
                  lambda o, t, cam: ef_vurgu(o, t, W('vanadan') - .1, c[10] + .1, (722, 655, 773, 705), cam),
                  lambda o, t, cam: ef_etiket(o, t, W('vanadan') - .1, c[10] + .1, (740, 610), 'vana', cam, KOYU, 54),
                  lambda o, t, cam: ef_etiket(o, t, W('buz') - .1, c[10] + .1, (690, 880), 'basınç düşer: buz gibi', cam, MAVI, 58)]))
    # 10) Kapağı açık bırakırsan mutfak ısınır.
    t_ac = W('açık') - .2
    P.append(Plan(c[10], c[11], BG, [(c[10], 640, 1220, 1.0), (c[11], 650, 1220, 1.04)],
        karakterler=[K('emre', [(c[10], 'serin'), (W('ısınır') - .15, 'yandi')], 960, 1760, 700, flip=True, hareket='nefes')],
        efektler=[lambda o, t, cam: kapak_acik(o, t, t_ac, cam),
                  lambda o, t, cam: akis(o, t, c[10] - 1, c[11] + .3, cam, hiz=.12),
                  lambda o, t, cam: isi(o, t, c[10], c[11] + .3, cam, guc=1.3, n=6),
                  lambda o, t, cam: ef_etiket(o, t, W('ısınır') - .1, c[11] + .1, (640, 640), 'mutfak ısınır', cam, KIRMIZI, 64)]))
    # 11) Döngü: kanca kadrajına dön.
    P.append(Plan(c[11], son, BG, [(c[11], 600, 1100, 1.3), (son - .9, 560, 934, 1.15), (son, 560, 934, 1.15)],
        efektler=[lambda o, t, cam: akis(o, t, c[11] - 1, son + .3, cam),
                  lambda o, t, cam: isi(o, t, c[11], son + .3, cam)]))

    # arka plan 260 px yukarı kaydırıldı (arkaplan_ciz.py OY): BG planlarında dünya koordinatlarını kaydır
    def kay(f):
        return lambda o, t, cam: f(o, t, lambda p: cam(np.asarray(p, np.float32) + np.array([0, OY], np.float32)))
    for pl in P:
        if pl.bg != BG: continue
        pl.kamera = [(a, x, y + OY, z) for (a, x, y, z) in pl.kamera]
        for k in pl.karakterler: k.y += OY
        pl.efektler = [kay(f) for f in pl.efektler]

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:12]]
    cues.append({'t': round(t_ac, 3), 'type': 'boom'})
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'soğuk üretmiyor', 'dev': 'buzdolabı', 'alt': 'içini nasıl soğutuyor?', 'until': 1.45, 'y': .15},
        'sarsinti': [(t_ac + .1, 8)],
        'kartlar': [(c[8] + .15, c[9] - .05, 'Kaynak: Penn State Üniversitesi', 'EGEE 102, Buzdolapları', .47),
                    (c[10] + .4, W('ısınır') - .25, 'Kaynak: Illinois Üniversitesi Fizik', 'Açık buzdolabı odayı ısıtır', .47)],
        'altyazi_y': .71,
        'cues': cues,
    }
