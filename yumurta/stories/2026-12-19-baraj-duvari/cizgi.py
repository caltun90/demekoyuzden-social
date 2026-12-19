# Baraj duvarı neden altta kalın, üstte ince? (19 Aralık 2026, 12:00) : çizgi stili, kalıp B (gündelik mühendislik).
# OpenAI görsel kredisi yok; baraj kesiti kodla (arkaplan_ciz.py -> arkaplan/baraj-kesit.png). Kadrodan: lab-masa, deniz-kesit-dikey.
# Basınç okları, şişe deneyi, ölçü çizgileri, derinlik cetveli, su şeridi ve üçgen vurgusu bu dosyada kodla çizilir. Kadro: emre.
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, _fade, ease, keyed, etiket_img, over_paste
from yardimci import ef_etiket

KESIT, LAB, DENIZ = 'baraj-kesit.png', 'lab-masa.png', 'deniz-kesit-dikey.png'
KOYU, KIRMIZI, MAVI, SARI = (30, 22, 44), (226, 62, 52), (40, 120, 220), (255, 214, 64)
GOL_Y, DIP = 600, 1500
GOVDE = [(694, 520), (726, 520), (730, 600), (1060, 1420), (1085, 1500), (672, 1500), (690, 600)]


def _sc(cam):
    q = cam(np.array([[0, 0], [100, 0]], np.float32)); return (q[1, 0] - q[0, 0]) / 100


def yuz_x(y):  # memba yüzünün x'i
    return 690 - (y - 600) * 18 / 900


def oklar(o, t, t0, cam, n=6, A=1.0, uzun=1.0, t1=None):
    """Memba yüzüne basınç okları: derinlikle uzar, üstten alta sırayla belirir."""
    if t < t0 or (t1 is not None and t > t1 + .3): return
    for i in range(n):
        y = GOL_Y + 60 + i * (DIP - GOL_Y - 110) / (n - 1)
        L = (40 + (y - GOL_Y) * .42) * uzun
        ta = t0 + i * .09
        if t < ta: continue
        g = ease(min(1, (t - ta) / .3))
        x1 = yuz_x(y) - 8; x0 = x1 - L * g
        a = A * (_fade(t, ta, t1, .25) if t1 is not None else 1)
        P = cam(np.array([(x0, y), (x1, y)], np.float32)).astype(int); k = _sc(cam)
        cv2.arrowedLine(o, tuple(P[0]), tuple(P[1]), KOYU + (int(255 * a),), max(4, int(26 * k)), cv2.LINE_AA, tipLength=.35)
        cv2.arrowedLine(o, tuple(P[0]), tuple(P[1]), (255, 90, 70, int(255 * a)), max(2, int(14 * k)), cv2.LINE_AA, tipLength=.35)


def olcu(o, t, t0, t1, x0, x1, y, yazi, cam, renk=SARI, size=44, dy=-60):
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    g = ease(min(1, (t - t0) / .4)); xm = (x0 + x1) / 2
    P = cam(np.array([(xm - (xm - x0) * g, y), (xm + (x1 - xm) * g, y)], np.float32)).astype(int); k = _sc(cam); A = int(255 * a)
    for c, w in ((KOYU, 14), (renk, 7)):
        cv2.line(o, tuple(P[0]), tuple(P[1]), c + (A,), max(2, int(w * k)), cv2.LINE_AA)
        for p in P: cv2.line(o, (p[0], int(p[1] - 22 * k)), (p[0], int(p[1] + 22 * k)), c + (A,), max(2, int(w * k)), cv2.LINE_AA)
    if g > .6: ef_etiket(o, t, t0 + .25, t1, (xm, y + dy), yazi, cam, KOYU, size)


def cetvel(o, t, t0, t1, cam):
    """Gölün içinde derinlik cetveli: her basamakta +1 atm."""
    a = _fade(t, t0, t1, .25)
    if a <= 0: return
    x = 150; k = _sc(cam); A = int(255 * a)
    P = cam(np.array([(x, GOL_Y), (x, DIP - 40)], np.float32)).astype(int)
    cv2.line(o, tuple(P[0]), tuple(P[1]), (255, 255, 255, A), max(2, int(8 * k)), cv2.LINE_AA)
    for i, lab in enumerate(['10 m: +1 atm', '20 m: +2 atm', '30 m: +3 atm']):
        ta = t0 + .35 + i * .45
        if t < ta: continue
        y = GOL_Y + 230 * (i + 1)
        q = cam(np.array([(x, y)], np.float32))[0].astype(int)
        cv2.line(o, (int(q[0] - 26 * k), q[1]), (int(q[0] + 26 * k), q[1]), (255, 255, 255, A), max(2, int(8 * k)), cv2.LINE_AA)
        ef_etiket(o, t, ta, t1, (x + 190, y), lab, cam, (40, 90, 170), 40)


def serit(o, t, t0, cam):
    """Göl daralır: sol taraf kayayla dolar, duvarın önünde ince su şeridi kalır."""
    if t < t0: return
    g = ease(min(1, (t - t0) / .9)); xe = 560 * g
    if xe < 2: return
    q = cam(np.array([(-20, 380), (xe, 380), (xe, DIP), (-20, DIP)], np.float32)).astype(np.int32)
    cv2.fillPoly(o, [q], (214, 140, 96, 255), cv2.LINE_AA)
    for y in range(640, DIP, 120):
        P = cam(np.array([(0, y), (xe, y + 20)], np.float32)).astype(int)
        cv2.line(o, tuple(P[0]), tuple(P[1]), (186, 112, 76, 255), max(2, int(5 * _sc(cam))), cv2.LINE_AA)
    cv2.polylines(o, [q], True, KOYU + (255,), max(2, int(6 * _sc(cam))), cv2.LINE_AA)


def ucgen(o, t, t0, cam):
    if t < t0: return
    g = ease(min(1, (t - t0) / .8))
    P = np.array(GOVDE + [GOVDE[0]], np.float32)
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = seg[-1] * g; pts = [P[0]]
    for i in range(1, len(P)):
        if seg[i] <= L: pts.append(P[i])
        else:
            f = (L - seg[i - 1]) / (seg[i] - seg[i - 1]); pts.append(P[i - 1] + (P[i] - P[i - 1]) * f); break
    q = cam(np.array(pts, np.float32)).astype(np.int32); k = _sc(cam)
    cv2.polylines(o, [q], False, KOYU + (255,), max(4, int(24 * k)), cv2.LINE_AA)
    cv2.polylines(o, [q], False, SARI + (255,), max(2, int(12 * k)), cv2.LINE_AA)


# şişe deneyi (lab-masa üstünde)
SX, SY = 720, 1330          # şişenin tabanı (masa)
SH, SW = 420, 150           # boy, genişlik
SU_Y = SY - SH + 70         # su yüzeyi
DELIK = [SY - 300, SY - 190, SY - 80]


def sise(o, t, cam, t_del, t_jet, A=255):
    k = _sc(cam)
    x0, x1, y0 = SX - SW / 2, SX + SW / 2, SY - SH
    # su
    q = cam(np.array([(x0 + 6, SU_Y), (x1 - 6, SU_Y), (x1 - 6, SY - 6), (x0 + 6, SY - 6)], np.float32)).astype(np.int32)
    cv2.fillPoly(o, [q], (110, 190, 245, 200), cv2.LINE_AA)
    # gövde ve boyun
    body = [(x0, y0 + 70), (x0 + 30, y0 + 20), (SX - 26, y0 + 10), (SX - 26, y0 - 30), (SX + 26, y0 - 30), (SX + 26, y0 + 10),
            (x1 - 30, y0 + 20), (x1, y0 + 70), (x1, SY), (x0, SY)]
    q = cam(np.array(body, np.float32)).astype(np.int32)
    cv2.polylines(o, [q], True, KOYU + (A,), max(2, int(7 * k)), cv2.LINE_AA)
    q2 = cam(np.array([(SX - 30, y0 - 50), (SX + 30, y0 - 50), (SX + 30, y0 - 26), (SX - 30, y0 - 26)], np.float32)).astype(np.int32)
    cv2.fillPoly(o, [q2], (60, 170, 90, A), cv2.LINE_AA); cv2.polylines(o, [q2], True, KOYU + (A,), max(2, int(5 * k)), cv2.LINE_AA)
    for i, y in enumerate(DELIK):
        if t < t_del + i * .3: continue
        p = cam(np.array([(x1, y)], np.float32))[0].astype(int)
        cv2.circle(o, tuple(p), max(2, int(9 * k)), KOYU + (A,), -1, cv2.LINE_AA)
    if t_jet is None or t < t_jet: return
    for i, y in enumerate(DELIK):
        h = y - SU_Y; v = math.sqrt(h) * 15          # Torricelli: hız ~ kök(derinlik)
        u = min(1, (t - t_jet - i * .08) / .5)
        if u <= 0: continue
        pts = []
        for s in np.linspace(0, 1.1 * u, 30):
            pts.append((x1 + v * s, y + 520 * s * s))
        q = cam(np.array(pts, np.float32)).astype(np.int32)
        w = max(2, int((6 + 3 * i) * k))
        cv2.polylines(o, [q], False, KOYU + (A,), w + max(2, int(6 * k)), cv2.LINE_AA)
        cv2.polylines(o, [q], False, (120, 200, 255, A), w, cv2.LINE_AA)


def kulak_bas(o, t, t0, cam, xy, guc):
    if t < t0: return
    k = _sc(cam)
    for j, ang in enumerate(range(0, 360, 45)):
        a = math.radians(ang); r0 = 150 + 30 * math.sin(t * 8 + j); r1 = r0 - 50 - 50 * guc
        p0 = (xy[0] + math.cos(a) * r0, xy[1] + math.sin(a) * r0); p1 = (xy[0] + math.cos(a) * r1, xy[1] + math.sin(a) * r1)
        P = cam(np.array([p0, p1], np.float32)).astype(int)
        cv2.arrowedLine(o, tuple(P[0]), tuple(P[1]), KOYU + (230,), max(3, int((12 + 10 * guc) * k)), cv2.LINE_AA, tipLength=.4)
        cv2.arrowedLine(o, tuple(P[0]), tuple(P[1]), (255, 255, 255, 230), max(2, int((6 + 6 * guc) * k)), cv2.LINE_AA, tipLength=.4)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    P = []
    KANCA = [(0, 820, 1060, 1.25), (1.0, 800, 1080, 1.32), (c[1], 790, 1090, 1.36)]
    # 0) KANCA: tek nesnenin kesiti, basınç okları dibe doğru uzuyor.
    P.append(Plan(c[0], c[1], KESIT, KANCA, efektler=[lambda o, t, cam: oklar(o, t, -.6, cam)]))
    # 1) Barajın tepesindesin: tepe yakın plan, Emre korkulukta.
    P.append(Plan(c[1], c[2], KESIT, [(c[1], 710, 470, 3.2), (c[2], 710, 480, 3.4)],
        karakterler=[K('emre', 'dur', 712, 521, 120, hareket='nefes')],
        efektler=[lambda o, t, cam: olcu(o, t, W('birkaç') - .1, c[2] + .1, 694, 726, 545, 'birkaç adım', cam, SARI, 30, 40)]))
    # 2) Aşağı indikçe kalınlaşıyor: kamera tepeden dibe iner, iki ölçü.
    P.append(Plan(c[2], c[3], KESIT, [(c[2], 740, 640, 1.7), (W('dipte') - .5, 750, 660, 1.6), (W('dipte') + .2, 870, 1250, 1.42), (c[3], 875, 1270, 1.4)],
        efektler=[lambda o, t, cam: olcu(o, t, W('tepede') - .1, c[3] + .1, 694, 726, 480, 'tepede 14 m', cam, SARI, 44, -55),
                  lambda o, t, cam: olcu(o, t, W('dipte') - .1, c[3] + .1, 672, 1085, 1560, 'dipte 200 m', cam, SARI, 50, 70)]))
    # 3) Pet şişe deneyi: üç delik.
    t_del = W('delip') - .3
    P.append(Plan(c[3], c[4], LAB, [(c[3], 600, 1100, 1.3), (c[4], 620, 1110, 1.36)],
        karakterler=[K('emre', 'dur', 420, 1500, 640, hareket='nefes')],
        efektler=[lambda o, t, cam: sise(o, t, cam, t_del, None)]))
    # 4) En alttaki delikten en hızlı: jetler, en alttaki Emre'yi değil masayı aşıp uzağa.
    t_jet = c[4] + .1
    P.append(Plan(c[4], c[5], LAB, [(c[4], 640, 1150, 1.25), (c[5], 660, 1170, 1.28)],
        karakterler=[K('emre', [(c[4], 'dur'), (W('fışkırıyor') - .1, 'saskin')], 420, 1500, 640, hareket='nefes')],
        efektler=[lambda o, t, cam: sise(o, t, cam, -9, t_jet),
                  lambda o, t, cam: ef_etiket(o, t, W('hızlı') - .2, c[5] + .1, (930, 1450), 'en hızlı', cam, MAVI, 50)]))
    # 5) Basınç derinlikle artar: göle dön, derinlik cetveli.
    P.append(Plan(c[5], c[6], KESIT, [(c[5], 420, 1050, 1.25), (c[6], 440, 1060, 1.3)],
        efektler=[lambda o, t, cam: cetvel(o, t, W('derinlikle') - .2, c[6] + .2, cam)]))
    # 6) Dibi tepesinden kat kat sert itiliyor: oklar büyür.
    P.append(Plan(c[6], c[7], KESIT, [(c[6], 640, 1020, 1.4), (c[7], 650, 1040, 1.45)],
        efektler=[lambda o, t, cam: oklar(o, t, c[6] + .05, cam, uzun=1.25),
                  lambda o, t, cam: ef_etiket(o, t, W('dibi') - .1, c[7] + .1, (480, 1130), 'dipte en sert', cam, KIRMIZI, 50),
                  lambda o, t, cam: ef_etiket(o, t, W('dibi') - .1, c[7] + .1, (560, 700), 'tepede hafif', cam, (40, 90, 170), 44)]))
    # 7) Göl daralır, ince şerit kalır; oklar aynı.
    t_ser = W('ince') - .3
    P.append(Plan(c[7], c[8], KESIT, [(c[7], 640, 1050, 1.2), (c[8], 660, 1080, 1.28)],
        efektler=[lambda o, t, cam: serit(o, t, t_ser, cam),
                  lambda o, t, cam: oklar(o, t, c[7], cam),
                  lambda o, t, cam: ef_etiket(o, t, W('genişliği') - .1, t_ser + .1, (330, 800), 'dev göl', cam, MAVI, 50),
                  lambda o, t, cam: ef_etiket(o, t, W('aynı') - .1, c[8] + .1, (560, 760), 'aynı itiş', cam, KIRMIZI, 50)]))
    # 8) Duvar derinliğe göre kalınlaşır, kesit üçgen.
    P.append(Plan(c[8], c[9], KESIT, [(c[8], 860, 1050, 1.3), (c[9], 860, 1020, 1.36)],
        efektler=[lambda o, t, cam: oklar(o, t, c[8], cam, A=.8),
                  lambda o, t, cam: ucgen(o, t, W('üçgene') - .4, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('üçgene') - .1, c[9] + .1, (880, 860), 'üçgen kesit', cam, KOYU, 52)]))
    # 9) Tıpkı havuzun dibine inince kulaklar: Emre dalar, basınç okları büyür.
    EY = lambda t: keyed([(c[9], 1150), (c[10], 1700)], t)[0]
    P.append(Plan(c[9], c[10], DENIZ, [(c[9], 640, 960, 1.2), (c[10], 640, 1400, 1.2)],
        karakterler=[K('emre', 'yuzuyor', 640, 1150, 520, yol=[(c[9], 640, 1150), (c[10], 640, 1700)], hareket='nefes')],
        efektler=[lambda o, t, cam: kulak_bas(o, t, W('kulaklarının') - .3, cam, (640, EY(t) - 430), min(1, max(0, (t - c[9]) / (c[10] - c[9])))),
                  lambda o, t, cam: ef_etiket(o, t, W('basınç') - .2, c[10] + .1, (640, EY(t) - 680), 'derin = daha çok basınç', cam, MAVI, 44)]))
    # 10) Döngü: kanca kadrajına dön, oklar yeniden.
    P.append(Plan(c[10], son, KESIT, [(c[10], 640, 1100, 1.4), (son - .8, 820, 1060, 1.25), (son, 820, 1060, 1.25)],
        efektler=[lambda o, t, cam: oklar(o, t, c[10] + .1, cam)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:11]]
    cues.append({'t': round(t_jet + .05, 3), 'type': 'boom'})
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'bu duvar', 'dev': 'baraj', 'alt': 'neden dipte bu kadar kalın?', 'until': 1.45, 'y': .15},
        'sarsinti': [(t_jet, 10)],
        'kartlar': [(c[5] + .15, c[6] - .05, 'Her 10 metre: +1 atmosfer', 'su basıncı derinlikle artar', .47),
                    (c[2] + .6, c[3] - .05, 'Kaynak: ABD Islah Dairesi (USBR)', 'Hoover Barajı, 1936', .47)],
        'altyazi_y': .71,
        'cues': cues,
    }
