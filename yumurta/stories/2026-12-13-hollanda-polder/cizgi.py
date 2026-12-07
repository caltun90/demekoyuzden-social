# Hollanda neden sular altında kalmıyor? (13 Aralık 2026, 12:00) : çizgi stili, kalıp B (yerler).
# Görseller: arkaplan/polder-kesit.png (yatay), polder-degirmen.png, polder-pompa.png (gorsel/istek/14-hollanda-dil.json).
# Deniz seviyesi çizgisi, yağmur, su akışı ve su baskını kodla çizilir.
import numpy as np, cv2
from motor import Plan, ef_ok, ef_vurgu, _fade, ease
from yardimci import ef_etiket, ef_yol_akis, ef_donen_yay

KESIT, DEGIRMEN, POMPA = 'polder-kesit.png', 'polder-degirmen.png', 'polder-pompa.png'
DENIZ_Y, TARLA_Y = 811, 1365
SET = (300, 700, 1290, 1720)
KANAL = (1920, 1088, 2219, 1643)
KANATLAR, CARK = (481, 494), (572, 1404)
CARK_YOL = [(260, 1640), (520, 1650), (640, 1420), (700, 1330), (1200, 1313)]
SARI, KIRMIZI, YESIL, KOYU, MAVI = (255, 214, 64), (226, 62, 52), (46, 160, 92), (30, 22, 44), (90, 190, 255)


def ef_seviye(o, t, t0, t1, cam, x0=250, x1=2700, renk=(255, 255, 255)):
    """Deniz seviyesinden karaya uzanan kesik çizgi."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    g = ease(min(1, (t - t0) / .7)); A = int(230 * a)
    xe = x0 + (x1 - x0) * g
    for xs in np.arange(x0, xe, 90):
        q = cam(np.array([(xs, DENIZ_Y), (min(xs + 55, xe), DENIZ_Y)], np.float32)).astype(int)
        cv2.line(o, tuple(q[0]), tuple(q[1]), (20, 14, 30, A), 18, cv2.LINE_AA)
        cv2.line(o, tuple(q[0]), tuple(q[1]), renk + (A,), 9, cv2.LINE_AA)


def ef_sel(o, t, t0, t1, cam, x0=1000, x1=2880):
    """Setin arkasındaki karayı deniz seviyesine kadar dolduran yarı saydam su."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    g = ease(min(1, (t - t0) / 1.6))
    y = 1720 - (1720 - DENIZ_Y) * g
    q = cam(np.array([(x0, y), (x1, y), (x1, 1720), (x0, 1720)], np.float32)).astype(np.int32)
    cv2.fillPoly(o, [q], (70, 150, 235, int(150 * a)), cv2.LINE_AA)
    cv2.polylines(o, [q[:2]], False, (230, 245, 255, int(230 * a)), 8, cv2.LINE_AA)


def ef_yagmur(o, t, t0, t1, cam, xs=(1350, 1550, 1750, 2050, 2350), y0=350, y1=1250):
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    A = int(230 * a)
    for i, x in enumerate(xs):
        for k in range(3):
            u = ((t - t0) * 1.1 + k / 3 + i * .17) % 1
            yy = y0 + (y1 - y0) * u
            q = cam(np.array([(x + k * 40, yy), (x + k * 40 - 12, yy + 60)], np.float32)).astype(int)
            cv2.line(o, tuple(q[0]), tuple(q[1]), (20, 14, 30, A), 14, cv2.LINE_AA)
            cv2.line(o, tuple(q[0]), tuple(q[1]), MAVI + (A,), 7, cv2.LINE_AA)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    P = []

    # 0) KANCA: denizin yüzeyi tarlalardan yüksekte. Kesik çizgi deniz seviyesi, kırmızı ok tarlaya iner. Kapak gökte.
    P.append(Plan(c[0], c[1], KESIT, [(0, 850, 960, 1.0), (c[1], 900, 980, 1.05)],
        efektler=[lambda o, t, cam: ef_seviye(o, t, -.3, c[1] + .1, cam),
                  lambda o, t, cam: ef_ok(o, t, .3, c[1] + .1, (1380, DENIZ_Y + 20), (1380, TARLA_Y - 40), cam=cam, renk=KIRMIZI, kalin=24)]))

    # 1) Hollanda'nın yaklaşık dörtte biri deniz seviyesinin altında.
    P.append(Plan(c[1], c[2], KESIT, [(c[1], 900, 980, 1.05), (c[2], 1500, 960, 1.0)],
        efektler=[lambda o, t, cam: ef_seviye(o, t, c[1] - .1, c[2] + .1, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('dörtte') - .1, c[2] + .1, (1500, 520), 'yaklaşık dörtte bir', cam, KOYU, 62),
                  lambda o, t, cam: ef_etiket(o, t, W('seviyesinin') - .1, c[2] + .1, (1250, 720), 'deniz seviyesi', cam, (40, 110, 200), 48)]))

    # 2) Peki deniz neden buraları basmıyor?
    P.append(Plan(c[2], c[3], KESIT, [(c[2], 900, 960, 1.0), (c[3], 600, 900, 1.3)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('basmıyor') - .2, c[3] + .1, (700, 450), '?', cam, KIRMIZI, 110)]))

    # 3) Önce setler, dev toprak duvarlar.
    P.append(Plan(c[3], c[4], KESIT, [(c[3], 600, 900, 1.3), (c[4], 800, 1150, 1.2)],
        efektler=[lambda o, t, cam: ef_vurgu(o, t, W('setler') - .1, c[4] + .1, SET, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('setler') - .05, c[4] + .1, (840, 560), 'set', cam, KOYU, 70),
                  lambda o, t, cam: ef_etiket(o, t, W('toprak') - .1, c[4] + .1, (840, 1300), 'toprak duvar', cam, KOYU, 52)]))

    # 4) Ama set yetmez: yağmur ve sızan su içeride birikir.
    P.append(Plan(c[4], c[5], KESIT, [(c[4], 1900, 1050, 1.05), (c[5], 2050, 1150, 1.2)],
        efektler=[lambda o, t, cam: ef_yagmur(o, t, W('yağmur') - .2, c[5] + .1, cam),
                  lambda o, t, cam: ef_vurgu(o, t, W('birikir') - .2, c[5] + .1, KANAL, cam, MAVI),
                  lambda o, t, cam: ef_etiket(o, t, W('birikir') - .1, c[5] + .1, (2070, 800), 'su birikir', cam, (40, 110, 200), 60)]))

    # 5) Suyu dışarı atmak için yüzyıllarca yel değirmenleri.
    P.append(Plan(c[5], c[6], DEGIRMEN, [(c[5], 640, 900, 1.0), (c[6], 560, 800, 1.15)],
        efektler=[lambda o, t, cam: ef_donen_yay(o, t, W('değirmenleri') - .3, c[6] + .1, KANATLAR, 420, 420, cam, hiz=1.4),
                  lambda o, t, cam: ef_etiket(o, t, W('yüzyıllarca') - .1, c[6] + .1, (560, 1500), 'yüzyıllarca', cam, KOYU, 58)]))

    # 6) Değirmen alçaktaki suyu kanallara, oradan denize aktardı: çarktan yukarı akan su.
    P.append(Plan(c[6], c[7], DEGIRMEN, [(c[6], 640, 1300, 1.25), (c[7], 640, 1380, 1.3)],
        efektler=[lambda o, t, cam: ef_yol_akis(o, t, c[6] + .1, c[7] + .1, CARK_YOL, cam, n=8, hiz=.8, r=18),
                  lambda o, t, cam: ef_etiket(o, t, W('alçaktaki') - .1, c[7] + .1, (380, 1560), 'alçak', cam, KIRMIZI, 52),
                  lambda o, t, cam: ef_etiket(o, t, W('kanallara') - .1, c[7] + .1, (900, 1200), 'yüksek kanal', cam, YESIL, 52)]))

    # 7) Göl dibinden kuru tarlalar: polder.
    P.append(Plan(c[7], c[8], KESIT, [(c[7], 1700, 1000, 1.0), (c[8], 1650, 1100, 1.15)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('kuru') - .1, W('polder') - .1, (1650, 700), 'eskiden göl', cam, (40, 110, 200), 56),
                  lambda o, t, cam: ef_etiket(o, t, W('polder') - .1, c[8] + .1, (1650, 700), 'polder', cam, YESIL, 90)]))

    # 8) Bugün aynı işi elektrikli pompa istasyonları yapıyor.
    P.append(Plan(c[8], c[9], POMPA, [(c[8], 640, 960, 1.0), (c[9], 640, 880, 1.2)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('pompa') - .1, c[9] + .1, (640, 260), 'pompa istasyonu', cam, KOYU, 62),
                  lambda o, t, cam: ef_ok(o, t, W('işi') - .1, c[9] + .1, (330, 1450), (330, 1180), cam=cam, renk=SARI, kalin=22)]))

    # 9) Setler ve pompalar olmasa ülkenin yarıdan fazlası su altında: kara deniz seviyesine kadar dolar.
    P.append(Plan(c[9], c[10], KESIT, [(c[9], 1500, 960, 1.0), (c[10], 1650, 960, 1.0)],
        efektler=[lambda o, t, cam: ef_seviye(o, t, c[9], c[10] + .1, cam),
                  lambda o, t, cam: ef_sel(o, t, W('olmasa') - .1, c[10] + .1, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('yarıdan') - .1, c[10] + .1, (1650, 560), 'yarıdan fazlası', cam, KIRMIZI, 64)]))

    # 10) Döngü: kancadaki kadraj. Hollanda'yı kuru tutan, durmadan çalışan pompalar.
    P.append(Plan(c[10], son, KESIT, [(c[10], 900, 980, 1.05), (son, 850, 960, 1.0)],
        efektler=[lambda o, t, cam: ef_seviye(o, t, c[10], son + 1, cam),
                  lambda o, t, cam: ef_ok(o, t, c[10] + .2, son + 1, (1380, DENIZ_Y + 20), (1380, TARLA_Y - 40), cam=cam, renk=KIRMIZI, kalin=24),
                  lambda o, t, cam: ef_etiket(o, t, W('durmadan') - .2, son + 1, (850, 520), 'durmayan pompalar', cam, YESIL, 58)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:-1]]
    cues += [{'t': round(W('olmasa') + .1, 3), 'type': 'boom'}]
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'denizden alçak', 'dev': 'ülke', 'alt': 'neden batmıyor?', 'until': 1.6, 'y': .15},
        'sarsinti': [(W('olmasa') + .1, 8)],
        'kartlar': [(W('yarıdan') - .2, c[10] - .05, 'Flevolands Geheugen', 'setler olmasa ülkenin yaklaşık %65\'i su altında', .58)],
        'altyazi_y': .71,
        'cues': cues,
    }
