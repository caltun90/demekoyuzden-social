# Gözünü ovunca gördüğün renkler neden? Fosfen (18 Aralık 2026, 19:00) : çizgi stili, kalıp A (herkesin bildiği an).
# OpenAI görsel kredisi yok; mekânlar kadrodan: yatak-odasi-gece, goz-retina, goz-koni, sinir-yol, ev-giris.
# Fosfen desenleri, parmak baskısı, retina gerilmesi, sinyal akışı, ölçüm ekranı, kapı zili ve dirsek bu dosyada kodla çizilir.
# Kadro: emre (burun: gözler kapalı, eli yüzünde). Tavsiye yok: gözünü ovmayı ya da bastırmayı önermez.
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, _fade, ease, keyed
from yardimci import ef_etiket, ef_yol_akis

ODA, RETINA, KONI, SINIR, KAPI = 'yatak-odasi-gece.png', 'goz-retina.png', 'goz-koni.png', 'sinir-yol.png', 'ev-giris.png'
KOYU, KIRMIZI, MAVI, SARI, YESIL = (30, 22, 44), (226, 62, 52), (40, 120, 220), (255, 214, 64), (46, 200, 92)
TEN, KAPUSON = (240, 196, 160), (232, 168, 48)
RENKLER = [(255, 80, 200), (90, 230, 120), (255, 220, 60), (80, 200, 255), (180, 110, 255), (255, 140, 60)]
EX, EY, EH = 1500, 1880, 1500          # Emre yatak odasında (burun pozu)
YUZ = (EX - 20, 605)                   # yüz/göz bölgesi (dünya)


def _sc(cam):
    q = cam(np.array([[0, 0], [100, 0]], np.float32)); return (q[1, 0] - q[0, 0]) / 100


def fosfen(o, t, t0, t1, merkez, R, cam, guc=1.0, seed=0):
    """Fosfen: yanıp sönen renkli lekeler, dönen sarmallar ve titreşen nokta ızgarası (merkez çevresinde, R yarıçap)."""
    a = _fade(t, t0, t1, .25) * guc
    if a <= 0: return
    q = cam(np.array([merkez], np.float32))[0]; k = _sc(cam); RR = R * k
    rng = np.random.default_rng(seed)
    base = rng.uniform(0, 2 * math.pi, (16, 3))
    for i in range(16):
        ang = base[i, 0] + t * (.4 + .3 * math.sin(i))
        rad = RR * (.25 + .7 * (.5 + .5 * math.sin(base[i, 1] + t * .9)))
        x, y = q[0] + math.cos(ang) * rad, q[1] + math.sin(ang) * rad * .8
        puls = .5 + .5 * math.sin(t * 5 + base[i, 2] * 3)
        r = int(RR * (.06 + .07 * puls))
        renk = RENKLER[i % len(RENKLER)]
        for kk, al in ((1.8, .25), (1.25, .45), (1.0, .85)):
            cv2.circle(o, (int(x), int(y)), max(1, int(r * kk)), renk + (int(255 * a * al * (.4 + .6 * puls)),), -1, cv2.LINE_AA)
    for j in range(3):          # sarmallar
        pts = []
        c0 = (q[0] + math.cos(j * 2.1 + t * .3) * RR * .45, q[1] + math.sin(j * 2.1 + t * .3) * RR * .35)
        for u in np.linspace(0, 1, 50):
            th = u * 4 * math.pi + t * (2 + j) * (1 if j % 2 else -1)
            rr = u * RR * .28
            pts.append((c0[0] + math.cos(th) * rr, c0[1] + math.sin(th) * rr))
        cv2.polylines(o, [np.array(pts, np.int32)], False, RENKLER[(j + 2) % 6] + (int(220 * a),), max(2, int(7 * k)), cv2.LINE_AA)
    for gx in range(-4, 5):     # titreşen dama noktaları
        for gy in range(-4, 5):
            if (gx + gy + int(t * 6)) % 3: continue
            x, y = q[0] + gx * RR * .2, q[1] + gy * RR * .2
            if (x - q[0]) ** 2 + (y - q[1]) ** 2 > RR * RR: continue
            cv2.circle(o, (int(x), int(y)), max(1, int(RR * .025)), (255, 255, 255, int(200 * a)), -1, cv2.LINE_AA)


def parmak(o, t, t0, t1, uc, cam, bastir=0.0):
    """Yukarıdan gelen kalın parmak; uc: parmak ucunun dünya noktası, bastir 0-1 aşağı iner."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    A = int(255 * a); k = _sc(cam)
    x, y = uc[0], uc[1] - 90 * (1 - bastir)
    q0 = cam(np.array([(x - 40, y - 900)], np.float32))[0].astype(int)
    q1 = cam(np.array([(x, y)], np.float32))[0].astype(int)
    w = int(110 * k)
    cv2.line(o, tuple(q0), tuple(q1), KOYU + (A,), w + int(12 * k), cv2.LINE_AA)
    cv2.line(o, tuple(q0), tuple(q1), TEN + (A,), w, cv2.LINE_AA)
    cv2.ellipse(o, (int(q1[0]), int(q1[1] - 30 * k)), (int(36 * k), int(26 * k)), 0, 0, 360, (250, 225, 210, A), -1, cv2.LINE_AA)


def gerilme(o, t, t0, t1, cam, merkez=(975, 990), r=700):
    """Retinanın göz arkasındaki yayı: sarı, dalgalanan gerilme çizgisi."""
    a = _fade(t, t0, t1, .25)
    if a <= 0: return
    k = _sc(cam); pts = []
    for u in np.linspace(-.75, .75, 60):
        rr = r + math.sin(u * 12 + t * 14) * 10 * min(1, (t - t0) / .4)
        pts.append((merkez[0] + math.cos(u) * rr, merkez[1] + math.sin(u) * rr))
    q = cam(np.array(pts, np.float32)).astype(np.int32)
    cv2.polylines(o, [q], False, KOYU + (int(255 * a),), max(4, int(20 * k)), cv2.LINE_AA)
    cv2.polylines(o, [q], False, SARI + (int(255 * a),), max(2, int(11 * k)), cv2.LINE_AA)


def kivilcim(o, t, t0, t1, noktalar, cam):
    a = _fade(t, t0, t1, .15)
    if a <= 0: return
    k = _sc(cam)
    for i, p in enumerate(noktalar):
        u = (t * 2.2 + i * .37) % 1
        q = cam(np.array([p], np.float32))[0].astype(int)
        r = int((14 + 40 * u) * k)
        for j in range(8):
            th = j * math.pi / 4
            p0 = (int(q[0] + math.cos(th) * r * .4), int(q[1] + math.sin(th) * r * .4))
            p1 = (int(q[0] + math.cos(th) * r), int(q[1] + math.sin(th) * r))
            cv2.line(o, p0, p1, SARI + (int(255 * a * (1 - u)),), max(2, int(6 * k)), cv2.LINE_AA)


def osilo(o, t, t0, t1, cam, kutu, ates_t):
    """Ölçüm ekranı: ates_t'den önce düz çizgi, sonra sık sinir atımları."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    A = int(255 * a); k = _sc(cam)
    x0, y0, x1, y1 = kutu
    P = cam(np.array([(x0, y0), (x1, y1)], np.float32)).astype(int)
    cv2.rectangle(o, tuple(P[0]), tuple(P[1]), (20, 30, 34, A), -1, cv2.LINE_AA)
    cv2.rectangle(o, tuple(P[0]), tuple(P[1]), KOYU + (A,), max(3, int(8 * k)), cv2.LINE_AA)
    w = P[1][0] - P[0][0]; my = (P[0][1] + P[1][1]) // 2; h = P[1][1] - P[0][1]
    pts = []
    for i in range(160):
        u = i / 159; tt = t - (1 - u) * 2.0          # ekran 2 sn geçmişi gösterir
        sp = 0
        if tt > ates_t:
            ph = (tt * 9.0) % 1
            sp = -.38 if ph < .06 else (.12 if ph < .1 else 0)
        else:
            ph = (tt * 1.5) % 1
            sp = -.3 if ph < .03 else 0
        pts.append((P[0][0] + u * w, my + sp * h))
    cv2.polylines(o, [np.array(pts, np.int32)], False, (110, 255, 140, A), max(2, int(6 * k)), cv2.LINE_AA)


def zil(o, t, cam, xy, t_bas, dirsek=True):
    """Duvarda kapı zili; t_bas'ta dirsek basar, zil çalar (ses halkaları)."""
    k = _sc(cam)
    q = cam(np.array([xy], np.float32))[0].astype(int)
    cv2.rectangle(o, (int(q[0] - 55 * k), int(q[1] - 80 * k)), (int(q[0] + 55 * k), int(q[1] + 80 * k)), (245, 240, 230, 255), -1, cv2.LINE_AA)
    cv2.rectangle(o, (int(q[0] - 55 * k), int(q[1] - 80 * k)), (int(q[0] + 55 * k), int(q[1] + 80 * k)), KOYU + (255,), max(2, int(6 * k)), cv2.LINE_AA)
    bas = t >= t_bas
    cv2.circle(o, tuple(q), int(34 * k), ((255, 200, 60) if bas else (210, 200, 180)) + (255,), -1, cv2.LINE_AA)
    cv2.circle(o, tuple(q), int(34 * k), KOYU + (255,), max(2, int(5 * k)), cv2.LINE_AA)
    if dirsek:      # sağdan gelen kapüşonlu kol, dirsek zile değer
        u = ease(min(1, max(0, (t - (t_bas - .6)) / .6)))
        ex = xy[0] + 95 + 260 * (1 - u)
        P = cam(np.array([(ex + 420, xy[1] + 420), (ex, xy[1]), (ex + 420, xy[1] - 260)], np.float32)).astype(np.int32)
        for kal, renk in ((int(100 * k) + int(14 * k), KOYU), (int(100 * k), KAPUSON)):
            cv2.polylines(o, [P], False, renk + (255,), kal, cv2.LINE_AA)
    if bas:
        uu = t - t_bas
        for i in range(3):
            r = ((uu * 1.3 + i / 3) % 1)
            for s in (-1, 1):
                cv2.ellipse(o, (int(q[0] + s * 30 * k), int(q[1])), (int((60 + 160 * r) * k), int((80 + 200 * r) * k)), 0,
                            -50 if s > 0 else 130, 50 if s > 0 else 230, SARI + (int(255 * (1 - r)),), max(2, int(10 * k)), cv2.LINE_AA)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    P = []
    YAKIN = [(0, EX, 640, 2.0), (.8, EX, 655, 2.15), (c[1], EX, 660, 2.25)]
    emre = lambda: [K('emre', 'burun', EX, EY, EH, hareket='nefes')]
    # 0) KANCA: karanlık odada Emre gözlerini ovuyor, yüzünün önünde renkli desenler.
    P.append(Plan(c[0], c[1], ODA, YAKIN, karakterler=emre(), karart=.45,
        efektler=[lambda o, t, cam: fosfen(o, t, -1, c[1] + .1, YUZ, 330, cam)]))
    # 1) Gözler kapalı, odada ışık yok: içeriden görünüş, kapkaranlıkta desenler.
    P.append(Plan(c[1], c[2], ODA, [(c[1], 1440, 960, 1.0), (c[2], 1440, 960, 1.1)], karart=.94,
        efektler=[lambda o, t, cam: fosfen(o, t, c[1] - .1, c[3] + .1, (1440, 900), 600, cam, guc=min(1, max(.15, (t - W('renkli') + .2) / .5)), seed=3),
                  lambda o, t, cam: ef_etiket(o, t, W('kapalı') - .1, W('renkli') - .1, (1440, 560), 'gözler kapalı', cam, KOYU, 50),
                  lambda o, t, cam: ef_etiket(o, t, W('yok') - .1, W('renkli') - .1, (1440, 1260), 'ışık yok', cam, KOYU, 50)]))
    # 2) Bunun adı fosfen: kart.
    P.append(Plan(c[2], c[3], ODA, [(c[2], 1440, 960, 1.1), (c[3], 1440, 960, 1.2)], karart=.94,
        efektler=[lambda o, t, cam: fosfen(o, t, c[2] - .1, c[3] + .1, (1440, 900), 600, cam, seed=3)]))
    # 3) Retina: ışığı elektrik sinyaline çeviren ince tabaka.
    t_ret = W('retina') - .1
    P.append(Plan(c[3], c[4], RETINA, [(c[3], 1300, 990, 1.25), (W('ışığı') - .1, 1450, 960, 1.3), (c[4], 2200, 800, 1.7)],
        efektler=[lambda o, t, cam: gerilme(o, t, t_ret, W('ışığı') + .2, cam) if False else None,
                  lambda o, t, cam: ef_vurgu(o, t, t_ret, W('ışığı'), (1480, 700, 1720, 1280), cam=cam),
                  lambda o, t, cam: ef_etiket(o, t, t_ret, W('ışığı') + .1, (1450, 620), 'retina', cam, KIRMIZI, 54),
                  lambda o, t, cam: ef_etiket(o, t, W('elektrik') - .1, c[4] + .1, (2170, 330), 'ışığı elektriğe çevirir', cam, KOYU, 40)]))
    # 4) Göz küresine baskı gelince retina hafifçe gerilir: parmak üstten bastırır.
    t_bk = W('baskı') - .2
    P.append(Plan(c[4], c[5], RETINA, [(c[4], 1150, 960, 1.0), (c[5], 1200, 980, 1.05)],
        efektler=[lambda o, t, cam: parmak(o, t, c[4] - .1, c[5] + .1, (1000, 250), cam, bastir=ease(min(1, max(0, (t - t_bk) / .4)))),
                  lambda o, t, cam: gerilme(o, t, W('gerilir') - .4, c[5] + .2, cam),
                  lambda o, t, cam: ef_etiket(o, t, t_bk, c[5] + .1, (1000, 560), 'baskı', cam, KOYU, 52),
                  lambda o, t, cam: ef_etiket(o, t, W('gerilir') - .3, c[5] + .1, (1350, 1420), 'retina gerilir', cam, (200, 150, 20), 46)]))
    # 5) Gerilen hücreler, ışık gelmiş gibi beyne sinyal yollar: hücrelerde kıvılcım, sinyal akışı.
    HUC = [(450, 1250), (560, 1230), (680, 1240), (790, 1260)]
    P.append(Plan(c[5], c[6], KONI, [(c[5], 640, 1250, 1.6), (c[6], 640, 1150, 1.5)],
        efektler=[lambda o, t, cam: kivilcim(o, t, W('gerilen') - .05, c[6] + .1, HUC, cam),
                  lambda o, t, cam: ef_yol_akis(o, t, W('sinyal') - .4, c[6] + .1, [(620, 1560), (760, 1500), (900, 1100), (1000, 700)], cam, n=6, hiz=1.1, renk=SARI, r=16),
                  lambda o, t, cam: ef_etiket(o, t, W('beyne') - .1, c[6] + .1, (680, 820), 'beyne sinyal', cam, KOYU, 46)]))
    # 6) 1989 deneyi: karanlıkta bastırınca hücreler ateşlendi (ölçüm ekranı + kaynak kartı).
    t_bs = W('bastırılınca') - .05
    P.append(Plan(c[6], c[7], KONI, [(c[6], 640, 1000, 1.15), (c[7], 640, 980, 1.25)], karart=.35,
        efektler=[lambda o, t, cam: osilo(o, t, c[6], c[7] + .1, cam, (200, 380, 1080, 720), t_bs),
                  lambda o, t, cam: kivilcim(o, t, t_bs, c[7] + .1, HUC, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('karanlıkta') - .1, c[7] + .1, (640, 300), 'karanlıkta ölçüm', cam, KOYU, 44)]))
    # 7) Beyin sinyalin nereden geldiğini bilmez: beyin, düşünce balonunda ışık.
    t_ner, t_isk = W('nereden') - .1, W('ışıktır') - .2
    P.append(Plan(c[7], c[8], SINIR, [(c[7], 2400, 640, 1.55), (c[8], 2400, 620, 1.7)],
        efektler=[lambda o, t, cam: fosfen(o, t, t_isk, c[8] + .1, (2400, 330), 220, cam, seed=5),
                  lambda o, t, cam: ef_etiket(o, t, t_ner, t_isk, (2400, 160), 'nereden geldi?', cam, KOYU, 46),
                  lambda o, t, cam: ef_etiket(o, t, t_isk, c[8] + .1, (2400, 160), 'hepsi ışık', cam, (200, 150, 20), 50)]))
    # 8) Tıpkı kapı ziline dirseğinle bassan da zil aynı çalar.
    t_zil = W('bassan') - .05
    P.append(Plan(c[8], c[9], KAPI, [(c[8], 1000, 900, 1.6), (c[9], 980, 900, 1.8)],
        efektler=[lambda o, t, cam: zil(o, t, cam, (930, 860), t_zil),
                  lambda o, t, cam: ef_etiket(o, t, W('dirseğinle') - .1, c[9] + .1, (1180, 500), 'dirsekle bile', cam, KOYU, 44),
                  lambda o, t, cam: ef_etiket(o, t, t_zil + .2, c[9] + .1, (900, 640), 'ding dong!', cam, (200, 150, 20), 44)]))
    # 9) Döngü: kanca kadrajına dönüş; renkler, ama "baskı".
    P.append(Plan(c[9], son, ODA, [(c[9], EX, 700, 1.7), (son - .6, EX, 640, 2.0), (son, EX, 640, 2.0)], karakterler=emre(), karart=.45,
        efektler=[lambda o, t, cam: fosfen(o, t, c[9] - .2, son + 1, YUZ, 330, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('baskı', 2) - .1, son + 1, (EX, 400), 'baskı', cam, KOYU, 56)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:10]]
    cues.append({'t': round(t_zil, 3), 'type': 'shimmer'})
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'gözünü ovunca', 'dev': 'renkler', 'alt': 'ışık değil', 'until': 1.45, 'y': .15},
        'sarsinti': [],
        'kartlar': [(W('fosfen') - .1, c[3] - .05, 'Fosfen', 'ışık gelmeden görülen ışık', .47),
                    (W('deneyde') - .1, c[7] - .05, 'Grüsser ve ark., 1989', 'bastırınca hücreler karanlıkta ateşlendi', .52)],
        'altyazi_y': .71,
        'cues': cues,
    }
