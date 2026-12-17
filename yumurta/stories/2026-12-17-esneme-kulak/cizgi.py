# Esnerken kulağının içinde neden gürültü olur? (17 Aralık 2026, 19:00) : çizgi stili, kalıp A (izleyici dener).
# OpenAI görsel kredisi bittiği için yeni ChatGPT görseli yok. Mekânlar kadrodan: salon-aksam, kulak-kesit, kulak-kaslar.
# Tensör timpani kası, kulak zarı gerilmesi, ses dalgaları, gümbürtü ve davul bu dosyada kodla çizilir.
# Kadro: emre (kulak-tut, saskin, dur).
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, _fade, ease, keyed, etiket_img, over_paste
from yardimci import ef_etiket

SALON, KESIT, KAS = 'salon-aksam.png', 'kulak-kesit.png', 'kulak-kaslar.png'
KOYU, KIRMIZI, MAVI, SARI, YESIL = (30, 22, 44), (226, 62, 52), (40, 120, 220), (255, 214, 64), (46, 160, 92)
KAS_R, KAS_R2 = (214, 70, 70), (170, 40, 50)
ZAR = (512, 890)            # kulak zarı (kulak-kesit dünyası)
CEKIC = (588, 860)          # çekiç kemiği sapı, kasın tendonunun tuttuğu yer


def _sc(cam):
    q = cam(np.array([[0, 0], [100, 0]], np.float32)); return (q[1, 0] - q[0, 0]) / 100


def ef_gumbur(o, t, t0, t1, merkez, cam, r0=90, guc=1.0, renk=(255, 214, 64)):
    """Kulak çevresinde titreyen, büyüyen gümbürtü halkaları."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    q = cam(np.array([merkez], np.float32))[0]; k = _sc(cam)
    for i in range(3):
        u = ((t * 1.6 + i / 3) % 1)
        r = (r0 + u * 160 * guc) * k
        A = int(255 * a * (1 - u))
        pts = []
        for j in range(60):
            ang = -math.pi * .55 + j / 59 * math.pi * 1.1
            rr = r + math.sin(j * 1.3 + t * 40) * 6 * k * guc
            pts.append((q[0] + math.cos(ang) * rr, q[1] + math.sin(ang) * rr))
        p = np.array(pts, np.int32)
        cv2.polylines(o, [p], False, (20, 14, 30, A), int(16 * k) + 2, cv2.LINE_AA)
        cv2.polylines(o, [p], False, renk + (A,), int(8 * k) + 1, cv2.LINE_AA)
        p2 = np.stack([2 * q[0] - p[:, 0], p[:, 1]], 1).astype(np.int32)
        cv2.polylines(o, [p2], False, (20, 14, 30, A), int(16 * k) + 2, cv2.LINE_AA)
        cv2.polylines(o, [p2], False, renk + (A,), int(8 * k) + 1, cv2.LINE_AA)


def ef_kas(o, t, t0, t1, cam, kasil=lambda t: 0.0):
    """Tensör timpani: kırmızı çizgili kas iğciği ve çekiç kemiğine giden tendon. kasil 0-1: kısalıp kalınlaşır."""
    a = _fade(t, t0, t1, .25)
    if a <= 0: return
    A = int(255 * a); k = _sc(cam); g = kasil(t)
    c = np.array([720, 985]); boy = 120 * (1 - .25 * g); kal = 34 * (1 + .35 * g)
    ang = math.radians(28)
    q = cam(np.array([c], np.float32))[0].astype(int)
    ax = (int(boy * k), int(kal * k))
    cv2.ellipse(o, tuple(q), ax, math.degrees(ang), 0, 360, KAS_R + (A,), -1, cv2.LINE_AA)
    for s in (-.5, 0, .5):
        p0 = c + np.array([-boy * .8 * math.cos(ang), -boy * .8 * math.sin(ang)]) + np.array([-math.sin(ang), math.cos(ang)]) * kal * s
        p1 = c + np.array([boy * .8 * math.cos(ang), boy * .8 * math.sin(ang)]) + np.array([-math.sin(ang), math.cos(ang)]) * kal * s
        P = cam(np.array([p0, p1], np.float32)).astype(int)
        cv2.line(o, tuple(P[0]), tuple(P[1]), KAS_R2 + (A,), max(2, int(4 * k)), cv2.LINE_AA)
    cv2.ellipse(o, tuple(q), ax, math.degrees(ang), 0, 360, KOYU + (A,), max(2, int(5 * k)), cv2.LINE_AA)
    uc = c - np.array([boy * math.cos(ang), boy * math.sin(ang)])
    tend = np.array(CEKIC) + np.array([-14, 4]) * g
    P = cam(np.array([uc, tend], np.float32)).astype(int)
    cv2.line(o, tuple(P[0]), tuple(P[1]), (250, 240, 220, A), max(3, int(9 * k)), cv2.LINE_AA)
    cv2.line(o, tuple(P[0]), tuple(P[1]), KOYU + (A,), max(1, int(3 * k)), cv2.LINE_AA)


def ef_dalga_gir(o, t, t0, t1, cam, guc=lambda t: 1.0):
    """Kulak kanalından zara doğru gelen ses dalgaları (guc küçülünce sönükleşir)."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    k = _sc(cam)
    for i in range(4):
        u = ((t * .9 + i / 4) % 1)
        x = 160 + u * 330
        g = guc(t) if x > 420 else 1.0
        A = int(255 * a * min(1, (1 - u) * 3))
        P = cam(np.array([(x, 890)], np.float32))[0].astype(int)
        cv2.ellipse(o, tuple(P), (int(26 * k), int(100 * k * (.4 + .6 * g))), 0, -70, 70, (20, 14, 30, A), int(14 * k) + 2, cv2.LINE_AA)
        cv2.ellipse(o, tuple(P), (int(26 * k), int(100 * k * (.4 + .6 * g))), 0, -70, 70, (90, 190, 255, A), int(7 * k) + 1, cv2.LINE_AA)


def ef_davul(o, t, t0, t1, cam, el_t, xy=(1440, 1080)):
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    A = int(255 * a); k = _sc(cam)
    q = cam(np.array([xy], np.float32))[0].astype(int)
    w, h, d = int(260 * k), int(70 * k), int(220 * k)
    cv2.rectangle(o, (q[0] - w, q[1]), (q[0] + w, q[1] + d), (210, 60, 60, A), -1, cv2.LINE_AA)
    cv2.ellipse(o, (q[0], q[1] + d), (w, h), 0, 0, 180, (210, 60, 60, A), -1, cv2.LINE_AA)
    cv2.ellipse(o, (q[0], q[1] + d), (w, h), 0, 0, 180, KOYU + (A,), int(7 * k), cv2.LINE_AA)
    for j in range(7):
        x0 = q[0] - w + j * 2 * w // 6
        x1 = int(q[0] - w + (j + .5) * 2 * w / 6) if j < 6 else int(x0)
        cv2.line(o, (int(x0), int(q[1] + 10)), (x1, int(q[1] + d)), (255, 230, 150, A), max(1, int(5 * k)), cv2.LINE_AA)
    cv2.line(o, (q[0] - w, q[1]), (q[0] - w, q[1] + d), KOYU + (A,), int(7 * k), cv2.LINE_AA)
    cv2.line(o, (q[0] + w, q[1]), (q[0] + w, q[1] + d), KOYU + (A,), int(7 * k), cv2.LINE_AA)
    bas = t > el_t
    tit = 0 if bas else math.sin(t * 60) * 5 * k
    cv2.ellipse(o, (q[0], int(q[1] + tit)), (w, h), 0, 0, 360, (245, 232, 205, A), -1, cv2.LINE_AA)
    cv2.ellipse(o, (q[0], int(q[1] + tit)), (w, h), 0, 0, 360, KOYU + (A,), int(7 * k), cv2.LINE_AA)
    # ses çizgileri: el basınca küçülür
    g = .25 if bas else 1.0
    for s in (-1, 1):
        for i in range(3):
            r = int((90 + i * 60) * k * g + 40 * k)
            cv2.ellipse(o, (q[0] + s * (w + int(30 * k)), q[1]), (r // 3, r), 0, -60 if s > 0 else 120, 60 if s > 0 else 240,
                        (20, 14, 30, A), int(8 * k), cv2.LINE_AA)
    if bas:   # el (avuç) derinin üstünde
        u = ease((t - el_t) / .25)
        y = int(q[1] - 160 * k * (1 - u) - 20 * k)
        cv2.ellipse(o, (q[0], y), (int(120 * k), int(48 * k)), 0, 0, 360, (240, 196, 160, A), -1, cv2.LINE_AA)
        cv2.ellipse(o, (q[0], y), (int(120 * k), int(48 * k)), 0, 0, 360, KOYU + (A,), int(6 * k), cv2.LINE_AA)
        for fx in (-80, -35, 10, 55):
            cv2.ellipse(o, (q[0] + int(fx * k) + int(20 * k), y - int(40 * k)), (int(20 * k), int(40 * k)), 0, 0, 360, (240, 196, 160, A), -1, cv2.LINE_AA)
            cv2.ellipse(o, (q[0] + int(fx * k) + int(20 * k), y - int(40 * k)), (int(20 * k), int(40 * k)), 0, 0, 360, KOYU + (A,), int(5 * k), cv2.LINE_AA)
        cv2.rectangle(o, (q[0] - int(70 * k), y - int(260 * k)), (q[0] + int(40 * k), y - int(40 * k)), (230, 150, 60, A), -1, cv2.LINE_AA)
        cv2.rectangle(o, (q[0] - int(70 * k), y - int(260 * k)), (q[0] + int(40 * k), y - int(40 * k)), KOYU + (A,), int(6 * k), cv2.LINE_AA)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    P = []
    EX, EY, EH = 1440, 1880, 1250      # Emre (kulak-tut) salonda, yakın plan
    KULAK = (EX - 205, EY - EH * .80)
    YAKIN = [(0, EX, 990, 2.0), (.6, EX, 1010, 1.8), (c[1], EX, 1030, 1.75)]
    # 0) KANCA: Emre kulaklarını tutuyor, kafasının içinde gümbürtü halkaları.
    P.append(Plan(c[0], c[1], SALON, YAKIN,
        karakterler=[K('emre', 'kulak-tut', EX, EY, EH, hareket='titre')],
        efektler=[lambda o, t, cam: ef_gumbur(o, t, 0, c[1] + .1, (EX, EY - EH * .80), cam, r0=260, guc=1.2)]))
    # 1) Şimdi esnemeye çalış ya da gözlerini sıkıca yum: deney etiketi.
    P.append(Plan(c[1], c[2], SALON, [(c[1], EX, 1150, 1.5), (c[2], EX, 1120, 1.6)],
        karakterler=[K('emre', 'kulak-tut', EX, EY, EH, hareket='nefes')],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('esnemeye') - .1, c[2] + .1, (EX - 210, 600), 'esne', cam, KOYU, 52),
                  lambda o, t, cam: ef_etiket(o, t, W('gözlerini') - .1, c[2] + .1, (EX + 200, 600), 'gözünü sık', cam, KOYU, 52)]))
    # 2) Kulağının içinde boğuk bir gümbürtü: kesitte orta kulak titrer.
    P.append(Plan(c[2], c[3], KESIT, [(c[2], 640, 900, 1.05), (c[3], 600, 900, 1.3)],
        efektler=[lambda o, t, cam: ef_gumbur(o, t, W('boğuk') - .1, c[3] + .1, (640, 880), cam, r0=90, guc=1.0),
                  lambda o, t, cam: ef_etiket(o, t, W('gümbürtü') - .1, c[3] + .1, (640, 560), 'gümbür gümbür', cam, KOYU, 54)]))
    # 3) Minicik bir kasın sesi: kas belirir ve vurgulanır.
    t_kas = W('kasın') - .15
    P.append(Plan(c[3], c[4], KESIT, [(c[3], 620, 920, 1.6), (c[4], 650, 930, 2.0)],
        efektler=[lambda o, t, cam: ef_kas(o, t, t_kas, c[4] + .2, cam),
                  lambda o, t, cam: ef_vurgu(o, t, t_kas + .2, c[4] + .1, (580, 900, 860, 1070), cam=cam)]))
    # 4) Zarın hemen arkasında, adı tensör timpani.
    P.append(Plan(c[4], c[5], KESIT, [(c[4], 650, 930, 2.0), (c[5], 640, 930, 2.1)],
        efektler=[lambda o, t, cam: ef_kas(o, t, c[4] - .2, c[5] + .2, cam),
                  lambda o, t, cam: ef_ok(o, t, W('zarının') - .1, c[5] + .1, (420, 720), (500, 840), cam=cam, renk=SARI, kalin=12),
                  lambda o, t, cam: ef_etiket(o, t, W('zarının') - .1, c[5] + .1, (430, 690), 'kulak zarı', cam, KOYU, 34),
                  lambda o, t, cam: ef_etiket(o, t, W('timpani') - .35, c[5] + .1, (800, 720), 'tensör timpani', cam, KIRMIZI, 38)]))
    # 5) Kasılınca zarı içeri çekip geriyor.
    t_ks = W('kasılınca') - .05
    kasil = lambda t: min(1, max(0, (t - t_ks) / .6)) if t < c[8] else 0.0
    P.append(Plan(c[5], c[6], KESIT, [(c[5], 620, 900, 2.0), (c[6], 600, 900, 2.2)],
        efektler=[lambda o, t, cam: ef_kas(o, t, c[5] - .2, c[6] + .2, cam, kasil),
                  lambda o, t, cam: ef_ok(o, t, W('çekip') - .1, c[6] + .1, (540, 790), (600, 800), cam=cam, renk=KIRMIZI, kalin=10),
                  lambda o, t, cam: ef_etiket(o, t, W('geriyor') - .1, c[6] + .1, (520, 720), 'zar gerilir', cam, KOYU, 34)]))
    # 6) Gerilen zar daha az titrer, sesler boğuklaşır.
    t_az = W('titrer') - .1
    P.append(Plan(c[6], c[7], KESIT, [(c[6], 420, 900, 1.5), (c[7], 460, 900, 1.6)],
        efektler=[lambda o, t, cam: ef_kas(o, t, c[6] - .2, c[7] + .2, cam, lambda t: 1.0),
                  lambda o, t, cam: ef_dalga_gir(o, t, c[6], c[7] + .1, cam, lambda t: .25 if t > t_az else 1.0),
                  lambda o, t, cam: ef_etiket(o, t, W('boğuklaşır') - .2, c[7] + .1, (400, 660), 'sesler kısılır', cam, KOYU, 44)]))
    # 7) Tıpkı çalan bir davulun derisine elini bastırman gibi.
    t_el = W('elini') - .05
    P.append(Plan(c[7], c[8], SALON, [(c[7], 1440, 1080, 1.5), (c[8], 1440, 1080, 1.65)], bulanik=9,
        efektler=[lambda o, t, cam: ef_davul(o, t, c[7] - .1, c[8] + .1, cam, t_el)]))
    # 8) Çiğnerken, yutkunurken, esnerken kendiliğinden kasılır.
    P.append(Plan(c[8], c[9], KESIT, [(c[8], 640, 950, 1.5), (c[9], 640, 950, 1.6)],
        efektler=[lambda o, t, cam: ef_kas(o, t, c[8] - .2, c[9] + .2, cam, lambda t: .5 + .5 * math.sin(t * 9)),
                  lambda o, t, cam: ef_etiket(o, t, W('çiğnerken') - .1, c[9] + .1, (420, 560), 'çiğnerken', cam, KOYU, 46),
                  lambda o, t, cam: ef_etiket(o, t, W('yutkunurken') - .1, c[9] + .1, (860, 560), 'yutkunurken', cam, KOYU, 46),
                  lambda o, t, cam: ef_etiket(o, t, W('esnerken') - .1, c[9] + .1, (640, 1230), 'esnerken', cam, KOYU, 46)]))
    # 9) Bazı insanlar istediği an kasabiliyor: Emre şaşkın.
    P.append(Plan(c[9], c[10], SALON, [(c[9], 1100, 1150, 1.4), (c[10], 1100, 1120, 1.55)],
        karakterler=[K('emre', 'saskin', 1100, 1880, 1250, hareket='nefes')],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('istediği') - .1, c[10] + .1, (1100, 560), 'istediği an', cam, KOYU, 56),
                  lambda o, t, cam: ef_gumbur(o, t, W('kasabiliyor') - .1, c[10] + .1, (1100 - 190, 1880 - 1250 * .79), cam, r0=80, guc=.6)]))
    # 10) 2021 anketi: yüzde 43 (kaynak kartı, kas haritalı kafa).
    P.append(Plan(c[10], c[11], KAS, [(c[10], 640, 820, 1.2), (c[11], 640, 800, 1.3)]))
    # 11) Döngü: kanca kadrajı, bir daha esne ve dinle.
    P.append(Plan(c[11], son, SALON, [(c[11], EX, 1030, 1.75), (son, EX, 990, 2.0)],
        karakterler=[K('emre', 'kulak-tut', EX, EY, EH, hareket='titre')],
        efektler=[lambda o, t, cam: ef_gumbur(o, t, W('dinle') - .3, son + 1, (EX, EY - EH * .80), cam, r0=260, guc=1.2)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:12]]
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'esnerken', 'dev': 'kulağındaki', 'alt': 'gürültü ne?', 'until': 1.45, 'y': .15},
        'sarsinti': [],
        'kartlar': [(c[10] + .1, c[11] - .05, 'EarRumble çalışması, 2021', 'ankettekilerin %43\'ü "yapabiliyorum" dedi', .50)],
        'altyazi_y': .71,
        'cues': cues,
    }
