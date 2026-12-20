# Soğuk suya girince nefesin neden kesilir? (20 Aralık 2026, 19:00) : çizgi stili, kalıp A (herkesin derdi).
# OpenAI görsel kredisi yok; kadrodaki mekânlar (deniz, deniz-kesit-dikey, cilt-hava-kesit, sinir-yol, termal-govde, salon-aksam)
# ve Emre pozları (yuzuyor, irkil, titre). Kabarcıklar, kova suyu, soğuk alıcıları, sinyal, kalp, termometre ve duman alarmı kodla.
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, ef_yukselen, _fade, ease, keyed
from yardimci import ef_etiket, ef_yol_akis

ALT, PLAJ, CILT, SINIR, TERM, SALON = ('deniz-kesit-dikey.png', 'deniz.png', 'cilt-hava-kesit.png', 'sinir-yol.png',
                                      'termal-govde.png', 'salon-aksam.png')
KOYU, KIRMIZI, MAVI, SARI = (30, 22, 44), (226, 62, 52), (40, 120, 220), (255, 214, 64)
SINIR_YOL = [(450, 950), (560, 1180), (800, 1400), (1100, 1530), (1400, 1560), (1800, 1390), (2150, 1230), (2280, 1100), (2290, 760), (2150, 540)]


def _sc(cam):
    q = cam(np.array([[0, 0], [100, 0]], np.float32)); return (q[1, 0] - q[0, 0]) / 100


def kabarcik(o, t, t0, t1, cam, xy, guc=1.0, n=12):
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    k = _sc(cam)
    for i in range(int(n * guc)):
        u = ((t - t0) * (.8 + .5 * guc) + i / (n * guc)) % 1
        x = xy[0] + math.sin(i * 1.7 + t * 4) * (20 + 50 * u) + (i % 3 - 1) * 20
        y = xy[1] - u * 700
        r = max(3, int((8 + (i % 4) * 5) * k * (.6 + u)))
        q = cam(np.array([(x, y)], np.float32))[0].astype(int)
        cv2.circle(o, tuple(q), r, (235, 250, 255, int(230 * a * (1 - u * .7))), max(2, int(4 * k)), cv2.LINE_AA)


def soguk_halka(o, t, t0, t1, cam, xy):
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    k = _sc(cam)
    for j in range(3):
        u = ((t - t0) * .9 + j / 3) % 1
        q = cam(np.array([xy], np.float32))[0].astype(int)
        cv2.circle(o, tuple(q), int((150 + 380 * u) * k), (150, 215, 255, int(200 * a * (1 - u))), max(3, int(12 * k)), cv2.LINE_AA)


def kova_su(o, t, t0, cam, xy):
    """Yukarıdan dökülen su sütunu ve sıçrayan damlalar."""
    u = t - t0
    if u < 0 or u > 1.6: return
    k = _sc(cam); A = int(255 * min(1, (1.6 - u) / .4))
    top = xy[1] - 900; alt = min(xy[1], top + 2200 * u)
    w = 120
    q = cam(np.array([(xy[0] - w / 2, top), (xy[0] + w / 2, top), (xy[0] + w / 2 + 40, alt), (xy[0] - w / 2 - 40, alt)], np.float32)).astype(np.int32)
    cv2.fillPoly(o, [q], (110, 190, 245, int(A * .85)), cv2.LINE_AA)
    cv2.polylines(o, [q], True, (40, 90, 170, A), max(2, int(5 * k)), cv2.LINE_AA)
    if alt >= xy[1]:
        for i in range(14):
            ang = math.pi + i / 13 * math.pi; v = min(1, (u - .4) * 2.5)
            p = (xy[0] + math.cos(ang) * 260 * v, xy[1] + math.sin(ang) * 160 * v + 200 * v * v)
            qq = cam(np.array([p], np.float32))[0].astype(int)
            cv2.circle(o, tuple(qq), max(3, int(14 * k)), (120, 200, 255, A), -1, cv2.LINE_AA)


def alicilar(o, t, t0, t1, cam, t_alarm=None, guc=1.0):
    """Derinin altındaki soğuk alıcıları: mavi noktalar; alarmda sarı yanıp sönen halka."""
    a = _fade(t, t0, t1, .25)
    if a <= 0: return
    k = _sc(cam)
    for i, x in enumerate(range(200, 2880, 340)):
        y = 1180 + (i % 2) * 40
        if t < t0 + i * .04: continue
        q = cam(np.array([(x, y)], np.float32))[0].astype(int)
        cv2.circle(o, tuple(q), max(4, int(34 * k)), KOYU + (int(255 * a),), -1, cv2.LINE_AA)
        cv2.circle(o, tuple(q), max(3, int(26 * k)), (90, 190, 255, int(255 * a)), -1, cv2.LINE_AA)
        if t_alarm is not None and t > t_alarm:
            f = (math.sin((t - t_alarm) * 14 + i) + 1) / 2
            cv2.circle(o, tuple(q), int((48 + 30 * f * guc) * k), SARI + (int(230 * a),), max(3, int(8 * k)), cv2.LINE_AA)
            # yukarı fırlayan sinyal çizgileri
            for s in (-1, 1):
                P = cam(np.array([(x + s * 30, y - 40), (x + s * 60, y - 110 - 40 * guc * f)], np.float32)).astype(int)
                cv2.line(o, tuple(P[0]), tuple(P[1]), SARI + (int(230 * a),), max(2, int(8 * k)), cv2.LINE_AA)


def soguk_hava(o, t, t0, t1, cam, hiz=1.0):
    a = _fade(t, t0, t1, .25)
    if a <= 0: return
    k = _sc(cam)
    for j in range(6):
        u = ((t - t0) * .8 * hiz + j / 6) % 1
        y = 300 + u * 650
        xs = np.linspace(0, 2880, 50)
        pts = np.stack([xs, y + np.sin(xs / 120 + t * 5 + j) * 18], 1)
        q = cam(pts.astype(np.float32)).astype(np.int32)
        cv2.polylines(o, [q], False, (230, 248, 255, int(180 * a * math.sin(math.pi * u))), max(2, int(10 * k)), cv2.LINE_AA)


def kalp(o, t, t0, t1, cam, xy, hiz=2.5):
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    k = _sc(cam); s = 70 * (1 + .18 * max(0, math.sin((t - t0) * hiz * 2 * math.pi)) ** 3)
    x, y = xy
    pts = [(x + s * 16 * math.sin(v) ** 3 / 16, y - s * (13 * math.cos(v) - 5 * math.cos(2 * v) - 2 * math.cos(3 * v) - math.cos(4 * v)) / 16) for v in np.linspace(0, 2 * math.pi, 40)]
    q = cam(np.array(pts, np.float32)).astype(np.int32)
    cv2.fillPoly(o, [q], (230, 50, 60, int(255 * a)), cv2.LINE_AA)
    cv2.polylines(o, [q], True, KOYU + (int(255 * a),), max(2, int(7 * k)), cv2.LINE_AA)


def termometre(o, t, t0, t1, cam, xy, dolu=.55):
    a = _fade(t, t0, t1, .25)
    if a <= 0: return
    k = _sc(cam); A = int(255 * a); x, y = xy
    g = ease(min(1, (t - t0) / .8)) * dolu
    for c, e in ((KOYU, 10), ((255, 255, 255), 0)):
        q = cam(np.array([(x - 40 - e, y - 520 - e), (x + 40 + e, y + e)], np.float32)).astype(int)
        cv2.rectangle(o, tuple(q[0]), tuple(q[1]), c + (A,), -1, cv2.LINE_AA)
        b = cam(np.array([(x, y + 60)], np.float32))[0].astype(int)
        cv2.circle(o, tuple(b), int((80 + e) * k), c + (A,), -1, cv2.LINE_AA)
    q = cam(np.array([(x - 20, y - 500 * g), (x + 20, y + 20)], np.float32)).astype(int)
    cv2.rectangle(o, tuple(q[0]), tuple(q[1]), KIRMIZI + (A,), -1, cv2.LINE_AA)
    cv2.circle(o, tuple(b), int(62 * k), KIRMIZI + (A,), -1, cv2.LINE_AA)


def duman(o, t, t0, t1, cam, xy):
    a = _fade(t, t0, t1, .25)
    if a <= 0: return
    k = _sc(cam)
    for i in range(7):
        u = ((t - t0) * .45 + i / 7) % 1
        p = (xy[0] + math.sin(u * 6 + i) * 40, xy[1] - u * 420)
        q = cam(np.array([p], np.float32))[0].astype(int)
        cv2.circle(o, tuple(q), int((30 + 50 * u) * k), (90, 90, 100, int(210 * a * (1 - u))), -1, cv2.LINE_AA)


def alarm(o, t, t0, t1, cam, xy, t_cal):
    a = _fade(t, t0, t1, .25)
    if a <= 0: return
    k = _sc(cam); A = int(255 * a)
    q = cam(np.array([xy], np.float32))[0].astype(int)
    cv2.rectangle(o, (q[0] - int(30 * k), 0), (q[0] + int(30 * k), q[1]), KOYU + (A,), -1)
    cv2.circle(o, tuple(q), int(130 * k), KOYU + (A,), -1, cv2.LINE_AA)
    cv2.circle(o, tuple(q), int(120 * k), (245, 245, 240, A), -1, cv2.LINE_AA)
    for j in (-50, -25, 25, 50):
        cv2.line(o, (q[0] - int(80 * k), q[1] + int(j * k)), (q[0] + int(80 * k), q[1] + int(j * k)), (170, 170, 176, A), max(2, int(6 * k)), cv2.LINE_AA)
    on = t > t_cal and int((t - t_cal) * 6) % 2 == 0
    cv2.circle(o, (q[0], q[1] + int(10 * k)), int(22 * k), ((255, 40, 40) if on else (120, 40, 40)) + (A,), -1, cv2.LINE_AA)
    if t > t_cal:
        for j in range(3):
            u = ((t - t_cal) * 1.5 + j / 3) % 1
            for s in (-1, 1):
                cv2.ellipse(o, tuple(q), (int((200 + 300 * u) * k), int((90 + 200 * u) * k)), 0, 90 - s * 60 - 25, 90 - s * 60 + 25,
                            KIRMIZI + (int(230 * a * (1 - u)),), max(3, int(12 * k)), cv2.LINE_AA)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    P = []
    AGIZ0 = (650, 1060)     # yüzen Emre'nin ağzı (kanca kadrajı)
    HOOK = [(0, 640, 1060, 1.1), (1.0, 640, 1080, 1.22), (c[1], 640, 1090, 1.26)]
    yuz = lambda t0: K('emre', 'yuzuyor', 640, 1700, 820, hareket='nefes')
    # 0) KANCA: su altında şişkin yanaklı Emre, ağzından kabarcıklar fışkırıyor, soğuk halkalar.
    P.append(Plan(c[0], c[1], ALT, HOOK, karakterler=[yuz(0)],
        efektler=[lambda o, t, cam: soguk_halka(o, t, -.5, c[1] + .3, cam, (640, 1250)),
                  lambda o, t, cam: kabarcik(o, t, -.6, c[1] + .3, cam, AGIZ0, guc=1.6)]))
    # 1) Plajda üstüne bir kova soğuk su: irkilir.
    t_kova = W('kova') - .1
    P.append(Plan(c[1], c[2], PLAJ, [(c[1], 1500, 1180, 1.3), (c[2], 1510, 1200, 1.38)],
        karakterler=[K('emre', [(c[1], 'dur'), (t_kova + .45, 'irkil')], 1500, 1640, 760, hareket='nefes')],
        efektler=[lambda o, t, cam: kova_su(o, t, t_kova, cam, (1500, 960)),
                  lambda o, t, cam: ef_etiket(o, t, W('kocaman') - .1, c[2] + .1, (1250, 820), 'hah!', cam, MAVI, 70)]))
    # 2) Denize dalıyorsun, nefes hızlanıyor, tutamıyorsun.
    P.append(Plan(c[2], c[3], ALT, [(c[2], 640, 900, 1.15), (c[3], 640, 1160, 1.2)],
        karakterler=[K('emre', 'yuzuyor', 640, 1300, 760, yol=[(c[2], 640, 1300), (c[3], 640, 1750)], hareket='nefes')],
        efektler=[lambda o, t, cam: kabarcik(o, t, W('hızlanıyor') - .2, c[3] + .3, cam,
                                             (660, keyed([(c[2], 1300), (c[3], 1750)], t)[0] - 690), guc=2.0),
                  lambda o, t, cam: ef_etiket(o, t, W('tutamıyorsun') - .2, c[3] + .1, (640, keyed([(c[2], 1300), (c[3], 1750)], t)[0] - 1000), 'tutamıyorsun', cam, KIRMIZI, 56)]))
    # 3) Peki bu nefesi kim aldırıyor? Termal beden.
    P.append(Plan(c[3], c[4], TERM, [(c[3], 1440, 960, 1.05), (c[4], 1440, 900, 1.12)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('kim') - .2, c[4] + .1, (1440, 180), 'kim?', cam, KOYU, 80)]))
    # 4) Derinin altında soğuk sinir uçları.
    P.append(Plan(c[4], c[5], CILT, [(c[4], 1440, 1050, 1.3), (c[5], 1460, 1070, 1.38)],
        efektler=[lambda o, t, cam: alicilar(o, t, W('sinir') - .3, c[5] + .3, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('sinir') - .1, c[5] + .1, (1440, 1400), 'soğuk sinir uçları', cam, MAVI, 56)]))
    # 5) Ten soğuyunca beyne alarm: önce derinin üstüne soğuk dalga, sonra sinir yolunda sinyal beyne koşar.
    t_sin = W('beyne') - .3
    P.append(Plan(c[5], t_sin, CILT, [(c[5], 1460, 1000, 1.3), (t_sin, 1460, 1000, 1.36)],
        efektler=[lambda o, t, cam: soguk_hava(o, t, c[5], t_sin + .3, cam, 1.5),
                  lambda o, t, cam: alicilar(o, t, c[5] - 1, t_sin + .3, cam, t_alarm=W('soğuyunca') + .1)]))
    P.append(Plan(t_sin, c[6], SINIR, [(t_sin, 1300, 1150, 1.0), (c[6] - .5, 2250, 760, 1.05), (c[6], 2260, 740, 1.06)],
        efektler=[lambda o, t, cam: ef_yol_akis(o, t, t_sin, c[6] + .3, SINIR_YOL, cam, n=6, hiz=.9, renk=SARI, r=24),
                  lambda o, t, cam: ef_etiket(o, t, W('alarm') - .1, c[6] + .1, (2150, 170), 'ALARM!', cam, KIRMIZI, 72)]))
    # 6) Beyin sormadan derin nefes, sonra nefes ve kalp hızlanır.
    P.append(Plan(c[6], c[7], TERM, [(c[6], 1440, 760, 1.4), (c[7], 1440, 780, 1.5)],
        efektler=[lambda o, t, cam: ef_ok(o, t, W('derin') - .1, c[7] + .1, (1180, 380), (1380, 640), None, cam, (150, 215, 255), kalin=22),
                  lambda o, t, cam: ef_ok(o, t, W('derin') - .1, c[7] + .1, (1700, 380), (1500, 640), None, cam, (150, 215, 255), kalin=22),
                  lambda o, t, cam: ef_etiket(o, t, W('derin') - .1, c[7] + .1, (1440, 300), 'derin nefes', cam, MAVI, 56),
                  lambda o, t, cam: kalp(o, t, W('kalbi') - .2, c[7] + .2, cam, (1490, 720), 3.5),
                  lambda o, t, cam: ef_etiket(o, t, W('kalbi') - .1, c[7] + .1, (1440, 920), 'nefes ve kalp hızlanır', cam, KIRMIZI, 50)]))
    # 7) Bunun adı soğuk şok tepkisi: plajda titreyen Emre.
    P.append(Plan(c[7], c[8], PLAJ, [(c[7], 1500, 1150, 1.3), (c[8], 1500, 1130, 1.36)],
        karakterler=[K('emre', 'titre', 1500, 1640, 760, hareket='titre')],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('şok') - .3, c[8] + .1, (1500, 680), 'soğuk şok tepkisi', cam, KOYU, 62)]))
    # 8) Ten ne kadar hızlı soğursa tepki o kadar büyük.
    P.append(Plan(c[8], c[9], CILT, [(c[8], 1440, 1000, 1.25), (c[9], 1440, 980, 1.32)],
        efektler=[lambda o, t, cam: soguk_hava(o, t, c[8], c[9] + .3, cam, 2.6),
                  lambda o, t, cam: alicilar(o, t, c[8] - 1, c[9] + .3, cam, t_alarm=c[8], guc=1.0 + 1.5 * min(1, max(0, (t - c[8]) / (c[9] - c[8])))),
                  lambda o, t, cam: ef_etiket(o, t, W('büyük') - .3, c[9] + .1, (1440, 1420), 'hızlı soğuma = büyük tepki', cam, KIRMIZI, 48)]))
    # 9) 25 derecelik yaz denizinde bile.
    P.append(Plan(c[9], c[10], PLAJ, [(c[9], 1150, 1000, 1.05), (c[10], 1170, 1010, 1.1)],
        efektler=[lambda o, t, cam: termometre(o, t, W('yirmi') - .2, c[10] + .2, cam, (1170, 1180)),
                  lambda o, t, cam: ef_etiket(o, t, W('derecelik') - .2, c[10] + .1, (1170, 520), '25 °C su', cam, KIRMIZI, 70)]))
    # 10) Tıpkı tek bir dumanla bütün binayı çaldıran yangın alarmı.
    t_cal = W('çaldıran') - .1
    P.append(Plan(c[10], c[11], SALON, [(c[10], 1440, 960, 1.0), (c[11], 1440, 960, 1.06)],
        efektler=[lambda o, t, cam: duman(o, t, W('dumanla') - .3, c[11] + .3, cam, (1440, 1120)),
                  lambda o, t, cam: alarm(o, t, c[10], c[11] + .3, cam, (1440, 230), t_cal),
                  lambda o, t, cam: ef_etiket(o, t, W('dumanla') - .1, c[11] + .1, (1440, 880), 'tek duman', cam, KOYU, 58),
                  lambda o, t, cam: ef_etiket(o, t, t_cal + .2, c[11] + .1, (1440, 470), 'bütün bina', cam, KIRMIZI, 60)]))
    # 11) Döngü: kanca kadrajına dön.
    P.append(Plan(c[11], son, ALT, [(c[11], 640, 1150, 1.35), (son - .9, 640, 1060, 1.1), (son, 640, 1060, 1.1)],
        karakterler=[yuz(0)],
        efektler=[lambda o, t, cam: soguk_halka(o, t, c[11], son + .3, cam, (640, 1250)),
                  lambda o, t, cam: kabarcik(o, t, c[11], son + .3, cam, AGIZ0, guc=1.6)]))

    cues = [{'t': round(p.t0, 3), 'type': 'whoosh'} for p in P[1:]]
    cues.append({'t': round(t_kova + .45, 3), 'type': 'boom'})
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'soğuk suda', 'dev': 'nefesin', 'alt': 'neden kesilir?', 'until': 1.35, 'y': .15},
        'sarsinti': [(t_kova + .45, 9)],
        'kartlar': [(c[8] + .2, c[9] - .05, 'Kaynak: Tipton ve ark., 2017', 'Experimental Physiology', .47)],
        'altyazi_y': .71,
        'cues': cues,
    }
