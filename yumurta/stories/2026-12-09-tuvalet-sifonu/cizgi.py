# Tuvalet sifonu suyu nasıl tek seferde çeker? (9 Aralık 2026, 12:00) : çizgi stili, kalıp B (gündelik mühendislik).
# Görseller: arkaplan/banyo.png, klozet-kesit.png, rezervuar-kesit.png; karakter/emre/bardak.png, kova.png
# (gorsel/istek/09-tuvalet.json). Komik an: bardak bardak döken Emre, hiçbir şey olmuyor.
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, ef_yukselen, etiket_img, over_paste, _fade, ease

BANYO, KESIT, REZ = 'banyo.png', 'klozet-kesit.png', 'rezervuar-kesit.png'
# klozet-kesit: klozetten ters U boruya, oradan gidere giden yol (dünya pikseli)
YOL = [(400, 1250), (470, 1420), (560, 1400), (640, 1260), (680, 1130), (780, 1090), (870, 1150), (905, 1300), (910, 1550), (935, 1700)]
TEPE = (780, 1090)                       # ters U'nun tepesi
SOL_BACAK = [(560, 1400), (640, 1260), (690, 1125)]
SAG_BACAK = [(880, 1170), (905, 1350), (920, 1600)]
KILIT_SU = (400, 1350, 720, 1490)        # kıvrımda duran su
U_KUTU = (540, 1030, 990, 1730)
GIDER = (935, 1720)
# rezervuar-kesit
TIPA, SELALE = (681, 1060), (681, 1500)
MAVI, SARI, KIRMIZI, YESIL, KOYU = (90, 190, 255), (255, 214, 64), (226, 62, 52), (46, 160, 92), (30, 22, 44)


def ef_etiket(o, t, t0, t1, xy, yazi, cam, zemin=KOYU, size=60):
    a = _fade(t, t0, t1, .18)
    if a <= 0: return
    q = cam(np.array([xy], np.float32))[0]
    img = etiket_img(yazi, size, (255, 255, 255), zemin)
    k = 1 + .18 * (1 - ease((t - t0) / .2))
    if k > 1.005: img = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR)
    over_paste(o, img, q[0], q[1], a)


def _yol_nokta(P, u):
    P = np.array(P, np.float32)
    seg = np.linalg.norm(P[1:] - P[:-1], axis=1); cum = np.concatenate([[0], np.cumsum(seg)])
    d = u * cum[-1]; j = int(np.clip(np.searchsorted(cum, d) - 1, 0, len(seg) - 1))
    return P[j] + (P[j + 1] - P[j]) * ((d - cum[j]) / max(seg[j], 1e-6))


def ef_akis(o, t, t0, t1, yol, cam, n=6, hiz=.8, renk=MAVI, r=22):
    """Yol boyunca akan su damlaları."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    A = int(255 * a)
    for i in range(n):
        u = ((t - t0) * hiz + i / n) % 1
        q = cam(np.array([_yol_nokta(yol, u)], np.float32))[0]
        cv2.circle(o, (int(q[0]), int(q[1])), r + 6, (20, 14, 30, A), -1, cv2.LINE_AA)
        cv2.circle(o, (int(q[0]), int(q[1])), r, renk + (A,), -1, cv2.LINE_AA)
        cv2.circle(o, (int(q[0] - r * .35), int(q[1] - r * .35)), max(3, r // 4), (255, 255, 255, A), -1, cv2.LINE_AA)


def ef_doldur(o, t, t0, t1, yol, cam, sure=.9):
    """Boru baştan sona maviyle dolar (kalın çizgi yol boyunca uzar)."""
    a = _fade(t, t0, t1, .15)
    if a <= 0: return
    g = ease(min(1, (t - t0) / sure))
    pts = [_yol_nokta(yol, u * g) for u in np.linspace(0, 1, 60)]
    q = cam(np.array(pts, np.float32)).astype(np.int32)
    A = int(220 * a)
    cv2.polylines(o, [q], False, (20, 60, 120, A), 70, cv2.LINE_AA)
    cv2.polylines(o, [q], False, MAVI + (A,), 54, cv2.LINE_AA)


def ef_hava(o, t, t0, t1, yol, cam):
    """Boruya giren hava kabarcıkları (beyaz halkalar)."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    A = int(255 * a)
    for i in range(5):
        u = min(.62, ((t - t0) * .55 + i * .11) % .62)
        p = _yol_nokta(yol, u) + np.array([10 * math.sin(t * 9 + i), 0], np.float32)
        q = cam(np.array([p], np.float32))[0]
        r = 16 + 6 * (i % 3)
        cv2.circle(o, (int(q[0]), int(q[1])), r + 5, (20, 14, 30, A), 4, cv2.LINE_AA)
        cv2.circle(o, (int(q[0]), int(q[1])), r, (255, 255, 255, A), 6, cv2.LINE_AA)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    P = []

    # 0) KANCA: kesitte klozetteki su ters U borudan gidere akıyor. Kapak üstte (rezervuarın üstünde).
    P.append(Plan(c[0], c[1], KESIT, [(0, 640, 1120, 1.05), (c[1], 660, 1160, 1.15)],
        efektler=[lambda o, t, cam: ef_akis(o, t, -.3, c[1] + .2, YOL, cam, n=9, hiz=1.1)]))

    # 1) Ama bardak bardak dökersen hiçbir şey olmaz: banyoda bardakla döken Emre (komik an).
    P.append(Plan(c[1], c[2], BANYO, [(c[1], 640, 1000, 1.12), (W('hiçbir') - .1, 680, 1050, 1.2), (c[2], 690, 1060, 1.22)],
        karakterler=[K('emre', 'bardak', 520, 1560, 1250, hareket='nefes')],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('hiçbir') - .1, c[2] + .1, (830, 820), 'hiçbir şey olmadı', cam, KIRMIZI, 54)]))

    # 2) Fazlası kıvrık borunun üstünden taşıp gider: kesitte yavaş damlalar tepeden aşar.
    P.append(Plan(c[2], c[3], KESIT, [(c[2], 640, 1250, 1.3), (W('kıvrık') - .1, 720, 1250, 1.55), (c[3], 730, 1260, 1.6)],
        efektler=[lambda o, t, cam: ef_akis(o, t, c[2], c[3] + .1, YOL[2:], cam, n=2, hiz=.35, r=18),
                  lambda o, t, cam: ef_vurgu(o, t, W('kıvrık') - .1, c[3] + .1, U_KUTU, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('borunun') - .1, c[3] + .1, (780, 960), 'kıvrık boru', cam, KOYU, 56)]))

    # 3) Ters U: önce yukarı çıkar, sonra aşağı iner.
    P.append(Plan(c[3], c[4], KESIT, [(c[3], 730, 1260, 1.5), (c[4], 740, 1300, 1.4)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('U') - .2, c[4] + .1, (780, 960), 'ters U', cam, KOYU, 64),
                  lambda o, t, cam: ef_ok(o, t, W('yukarı') - .1, c[4] + .1, SOL_BACAK[0], SOL_BACAK[-1], cam=cam, renk=SARI, kalin=20),
                  lambda o, t, cam: ef_ok(o, t, W('aşağı') - .1, c[4] + .1, SAG_BACAK[0], SAG_BACAK[-1], cam=cam, renk=SARI, kalin=20)]))

    # 4) Su yavaş gelirse kıvrımdan azar azar taşar.
    P.append(Plan(c[4], c[5], KESIT, [(c[4], 740, 1300, 1.4), (c[5], 760, 1200, 1.7)],
        efektler=[lambda o, t, cam: ef_akis(o, t, c[4], c[5] + .1, YOL[3:], cam, n=2, hiz=.4, r=18),
                  lambda o, t, cam: ef_etiket(o, t, W('yavaş') - .1, c[5] + .1, (760, 960), 'yavaş: taşar', cam, KOYU, 56)]))

    # 5) Hızlı gelirse boruyu ağzına kadar doldurur: önce kovayla döken Emre, sonra kesitte dolan boru.
    tb = W('boruyu') - .1
    P.append(Plan(c[5], tb, BANYO, [(c[5], 700, 1150, 1.3), (tb, 760, 1150, 1.4)],
        karakterler=[K('emre', 'kova', 576, 1535, 1300, hareket='nefes')]))
    P.append(Plan(tb, c[6], KESIT, [(tb, 700, 1250, 1.2), (c[6], 700, 1280, 1.25)],
        efektler=[lambda o, t, cam: ef_doldur(o, t, tb, c[6] + .2, YOL, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('ağzına') - .1, c[6] + .1, (780, 960), 'hızlı: boru doldu', cam, YESIL, 56)]))

    # 6) Aşağı inen su arkasındaki her şeyi peşinden çeker: sifon. Hızlı akış.
    ts = W('çeker')
    P.append(Plan(c[6], c[7], KESIT, [(c[6], 700, 1280, 1.25), (ts, 700, 1300, 1.15), (c[7], 680, 1250, 1.1)],
        efektler=[lambda o, t, cam: ef_doldur(o, t, c[6] - .9, c[7] + .1, YOL, cam),
                  lambda o, t, cam: ef_akis(o, t, c[6], c[7] + .1, YOL, cam, n=10, hiz=1.6),
                  lambda o, t, cam: ef_ok(o, t, ts - .1, c[7] + .1, (1010, 1300), (1010, 1650), 'çeker', cam, renk=SARI,
                                          yazi_yeri=(1000, 1230), kalin=22),
                  lambda o, t, cam: ef_etiket(o, t, W('sifon') - .1, c[7] + .1, (700, 960), 'sifon', cam, YESIL, 72)]))

    # 7) Rezervuarın işi: bu kovayı yaklaşık üç saniyede boşaltmak.
    P.append(Plan(c[7], c[8], REZ, [(c[7], 680, 900, 1.25), (W('kovayı') - .1, 680, 1100, 1.3), (c[8], 660, 1350, 1.35)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('üç') - .1, c[8] + .1, (360, 1250), 'yaklaşık 3 saniye', cam, KOYU, 56)]))

    # 8) Klozet boşalınca boruya hava girer, çekiş kopar: o son gurultu.
    tg = W('gurultu')
    P.append(Plan(c[8], c[9], KESIT, [(c[8], 640, 1250, 1.3), (W('hava') - .1, 560, 1330, 1.6), (c[9], 620, 1250, 1.45)],
        efektler=[lambda o, t, cam: ef_hava(o, t, W('hava') - .1, c[9] + .1, YOL, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('hava') - .05, c[9] + .1, (420, 1120), 'hava girdi', cam, KOYU, 56),
                  lambda o, t, cam: ef_etiket(o, t, tg - .1, c[9] + .1, (760, 960), 'gurul gurul!', cam, KIRMIZI, 64)]))

    # 9) Kıvrımda kalan su kanalizasyon kokusunu içeri sokmaz: giderden yükselen koku su kilidinde durur.
    P.append(Plan(c[9], c[10], KESIT, [(c[9], 700, 1450, 1.4), (c[10], 690, 1470, 1.5)],
        efektler=[lambda o, t, cam: ef_yukselen(o, t, [GIDER], c[9], c[10] + .1, guc=1.8, renk=(150, 200, 80), cam=cam, boy=340),
                  lambda o, t, cam: ef_vurgu(o, t, W('Kıvrımda') - .1, c[10] + .1, KILIT_SU, cam, MAVI),
                  lambda o, t, cam: ef_etiket(o, t, W('kokusunu') - .1, c[10] + .1, (540, 1260), 'koku geçemez', cam, YESIL, 52)]))

    # 10) Döngü: kancadaki kadraja dön. Asıl sifon düğme değil, o kıvrık boru.
    P.append(Plan(c[10], son, KESIT, [(c[10], 660, 1160, 1.15), (son, 640, 1120, 1.05)],
        efektler=[lambda o, t, cam: ef_akis(o, t, c[10], son + 1, YOL, cam, n=9, hiz=1.1),
                  lambda o, t, cam: ef_vurgu(o, t, W('kıvrık', 2) - .2, son + 1, U_KUTU, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('düğme') - .1, son + 1, (780, 960), 'asıl sifon bu', cam, YESIL, 60)]))

    vur = [W('olmaz') + .05, ts + .05, tg + .05]
    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:-1]] + [{'t': round(tb, 3), 'type': 'whoosh'}]
    cues += [{'t': round(t, 3), 'type': 'boom'} for t in vur]
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'bir kova su', 'dev': 'tuvaleti', 'alt': 'nasıl çeker?', 'until': 1.6, 'y': .15},
        'sarsinti': [(vur[0], 8), (vur[1], 12), (vur[2], 10)],
        'kartlar': [(W('fazlası') - .1, c[3] - .05, 'HowStuffWorks', '25 bardak su bile klozeti çekmez', .56),
                    (W('Rezervuarın') - .1, c[8] - .05, 'HowStuffWorks ve HKU', 'rezervuar suyu yaklaşık 3 saniyede boşaltır', .56)],
        'altyazi_y': .71,
        'cues': cues,
    }
