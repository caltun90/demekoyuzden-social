# Uçakta kulağımız neden tıkanır? (11 Aralık 2026, 19:00) : çizgi stili, kalıp A (izleyici videoda yutkunur).
# Görseller: arkaplan/ucak-kabin.png, kulak-kesit.png; karakter/emre/kulak-tut.png (sandalyesi kodla silindi)
# (gorsel/istek/12-metro-kulak.json). Hava akışı, basınç okları ve zarın gerilmesi kodla çizilir.
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, etiket_img, over_paste, _fade, ease

KABIN, KESIT = 'ucak-kabin.png', 'kulak-kesit.png'
PENCERE = (171, 704)
ZAR, ORTA, KANAL = (512, 896), (640, 832), (299, 896)
ORTA_KUTU = (560, 700, 780, 980)
BORU = [(700, 950), (790, 1010), (850, 1150), (900, 1320), (980, 1500)]   # östaki borusu: orta kulaktan boğaza
BORU_YUKARI = BORU[::-1]
SARI, KIRMIZI, YESIL, KOYU, MAVI = (255, 214, 64), (226, 62, 52), (46, 160, 92), (30, 22, 44), (120, 200, 255)


def ef_etiket(o, t, t0, t1, xy, yazi, cam, zemin=KOYU, size=60):
    a = _fade(t, t0, t1, .18)
    if a <= 0: return
    q = cam(np.array([xy], np.float32))[0]
    img = etiket_img(yazi, size, (255, 255, 255), zemin)
    k = 1 + .18 * (1 - ease((t - t0) / .2))
    if k > 1.005: img = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR)
    over_paste(o, img, q[0], q[1], a)


def _yol(P, u):
    P = np.array(P, np.float32); seg = np.linalg.norm(P[1:] - P[:-1], axis=1); cum = np.concatenate([[0], np.cumsum(seg)])
    d = u * cum[-1]; j = int(np.clip(np.searchsorted(cum, d) - 1, 0, len(seg) - 1))
    return P[j] + (P[j + 1] - P[j]) * ((d - cum[j]) / max(seg[j], 1e-6))


def ef_hava(o, t, t0, t1, yol, cam, n=7, hiz=.8, renk=MAVI):
    """Yol boyunca akan hava kabarcıkları."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    A = int(255 * a)
    for i in range(n):
        q = cam(np.array([_yol(yol, ((t - t0) * hiz + i / n) % 1)], np.float32))[0]
        cv2.circle(o, (int(q[0]), int(q[1])), 22, (20, 14, 30, A), 5, cv2.LINE_AA)
        cv2.circle(o, (int(q[0]), int(q[1])), 18, renk + (int(A * .8),), -1, cv2.LINE_AA)


def ef_boru(o, t, t0, t1, cam, renk=SARI):
    """Östaki borusunu boydan boya parlatan çizgi."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    g = ease(min(1, (t - t0) / .6))
    pts = [_yol(BORU, u * g) for u in np.linspace(0, 1, 40)]
    q = cam(np.array(pts, np.float32)).astype(np.int32); A = int(220 * a)
    cv2.polylines(o, [q], False, (20, 14, 30, A), 30, cv2.LINE_AA)
    cv2.polylines(o, [q], False, renk + (A,), 16, cv2.LINE_AA)


def ef_carpi(o, t, t0, t1, xy, cam):
    a = _fade(t, t0, t1, .15)
    if a <= 0: return
    q = cam(np.array([xy], np.float32))[0].astype(int); A = int(255 * a); r = 40
    for d in ((-r, -r, r, r), (-r, r, r, -r)):
        p0, p1 = (q[0] + d[0], q[1] + d[1]), (q[0] + d[2], q[1] + d[3])
        cv2.line(o, p0, p1, (20, 14, 30, A), 26, cv2.LINE_AA); cv2.line(o, p0, p1, KIRMIZI + (A,), 14, cv2.LINE_AA)


def ef_bas(o, t, t0, t1, xs, y, cam):
    """Kafanın iki yanından kulaklara bastıran kırmızı oklar (nabız gibi)."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    k = 1 + .08 * math.sin(t * 9)
    for x, yon in xs:
        p0 = (x + yon * 230 * k, y); p1 = (x + yon * 70, y)
        ef_ok(o, t, t0, t1, p0, p1, cam=cam, renk=KIRMIZI, kalin=20)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]

    def emre(**kw):
        d = dict(ad='emre', poz='kulak-tut', x=640, y=1760, h=1400, hareket='titre'); d.update(kw)
        return K(d.pop('ad'), d.pop('poz'), d.pop('x'), d.pop('y'), d.pop('h'), **d)

    P = []
    # 0) KANCA: inişte koltukta kulaklarını tutan Emre; kulaklara bastıran oklar. Kapak üstte.
    P.append(Plan(c[0], c[1], KABIN, [(0, 640, 1000, 1.25), (c[1], 640, 900, 1.45)], karakterler=[emre()],
        efektler=[lambda o, t, cam: ef_bas(o, t, -.3, c[1] + .1, [(470, -1), (800, 1)], 640, cam)]))

    # 1) Kulak zarının arkasında hava dolu oda: orta kulak.
    P.append(Plan(c[1], c[2], KESIT, [(c[1], 640, 960, 1.1), (W('orta') - .1, 640, 860, 1.55), (c[2], 640, 850, 1.6)],
        efektler=[lambda o, t, cam: ef_vurgu(o, t, W('oda') - .1, c[2] + .1, ORTA_KUTU, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('orta') - .05, c[2] + .1, (660, 1080), 'orta kulak', cam, KOYU, 56),
                  lambda o, t, cam: ef_etiket(o, t, W('zarının') - .1, c[2] + .1, (430, 640), 'kulak zarı', cam, KOYU, 50)]))

    # 2) Normalde içerideki basınç dışarıdakiyle eşit: iki yanda eşit oklar.
    P.append(Plan(c[2], c[3], KESIT, [(c[2], 600, 880, 1.6), (c[3], 600, 890, 1.65)],
        efektler=[lambda o, t, cam: ef_ok(o, t, c[2] + .2, c[3] + .1, (360, 896), (470, 896), cam=cam, renk=SARI, kalin=18),
                  lambda o, t, cam: ef_ok(o, t, c[2] + .2, c[3] + .1, (660, 896), (550, 896), cam=cam, renk=SARI, kalin=18),
                  lambda o, t, cam: ef_etiket(o, t, W('eşittir') - .2, c[3] + .1, (512, 1100), 'eşit', cam, YESIL, 60)]))

    # 3) Uçak alçaldıkça kabin basıncı artar: pencerede eğik ufuk.
    P.append(Plan(c[3], c[4], KABIN, [(c[3], 400, 800, 1.3), (c[4], 250, 760, 1.65)],
        efektler=[lambda o, t, cam: ef_ok(o, t, W('alçaldıkça') - .1, c[4] + .1, (380, 520), (380, 860), 'iniş', cam, renk=KIRMIZI,
                                          yazi_yeri=(380, 440), kalin=20),
                  lambda o, t, cam: ef_etiket(o, t, W('basıncı', 2) - .1, c[4] + .1, (300, 1020), 'basınç artıyor', cam, KIRMIZI, 54)]))

    # 4) Dıştaki hava zarı içeri bastırır, içerideki aynı kalır.
    P.append(Plan(c[4], c[5], KESIT, [(c[4], 520, 900, 1.6), (c[5], 520, 900, 1.75)],
        efektler=[lambda o, t, cam: ef_ok(o, t, W('Dıştaki') - .1, c[5] + .1, (240, 896), (470, 896), 'dış hava', cam, renk=KIRMIZI,
                                          yazi_yeri=(330, 760), kalin=28),
                  lambda o, t, cam: ef_ok(o, t, W('içerideki', 2) - .1, c[5] + .1, (660, 896), (580, 896), cam=cam, renk=SARI, kalin=14)]))

    # 5) Zar gerilir: dolgunluk ve boğuk ses. Önce zara yakın plan, sonra kulaklarını tutan Emre.
    td = W('dolgunluk') - .1
    P.append(Plan(c[5], td, KESIT, [(c[5], 512, 896, 1.9), (td, 512, 896, 2.3)],
        efektler=[lambda o, t, cam: ef_vurgu(o, t, W('gerilir') - .1, td + .1, (440, 760, 590, 1030), cam, KIRMIZI),
                  lambda o, t, cam: ef_etiket(o, t, W('gerilir') - .05, td + .1, (512, 1110), 'zar gerildi', cam, KIRMIZI, 52)]))
    P.append(Plan(td, c[6], KABIN, [(td, 640, 760, 1.6), (c[6], 640, 740, 1.75)], karakterler=[emre()]))

    # 6) Orta kulağı boğaza bağlayan ince boru: östaki borusu.
    P.append(Plan(c[6], c[7], KESIT, [(c[6], 700, 960, 1.1), (W('östaki') - .2, 820, 1180, 1.35), (c[7], 830, 1200, 1.4)],
        efektler=[lambda o, t, cam: ef_boru(o, t, W('boğaza') - .2, c[7] + .1, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('östaki') - .1, c[7] + .1, (1050, 1250), 'östaki borusu', cam, KOYU, 52)]))

    # 7) Çoğu zaman kapalı durur, yutkununca bir anlığına açılır.
    ty = W('yutkununca') - .1
    P.append(Plan(c[7], c[8], KESIT, [(c[7], 830, 1200, 1.4), (c[8], 800, 1100, 1.35)],
        efektler=[lambda o, t, cam: ef_carpi(o, t, W('kapalı') - .1, ty, (850, 1150), cam),
                  lambda o, t, cam: ef_etiket(o, t, W('kapalı') - .1, ty, (1050, 1250), 'kapalı', cam, KIRMIZI, 54),
                  lambda o, t, cam: ef_boru(o, t, ty, c[8] + .1, cam, YESIL),
                  lambda o, t, cam: ef_etiket(o, t, ty + .1, c[8] + .1, (1050, 1250), 'açıldı', cam, YESIL, 54)]))

    # 8) Şimdi yutkun: bazıları hafif bir tık duyar (izleyici dener).
    P.append(Plan(c[8], c[9], KESIT, [(c[8], 760, 1000, 1.15), (c[9], 760, 1000, 1.2)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, c[8] + .1, c[9] + .1, (760, 560), 'şimdi yutkun!', cam, KIRMIZI, 80),
                  lambda o, t, cam: ef_boru(o, t, W('tık') - .2, c[9] + .1, cam, YESIL),
                  lambda o, t, cam: ef_etiket(o, t, W('tık') - .05, c[9] + .1, (980, 1500), 'tık', cam, KOYU, 56)]))

    # 9) Bu açılışla hava içeri dolar, basınç eşitlenir.
    P.append(Plan(c[9], c[10], KESIT, [(c[9], 760, 1100, 1.25), (c[10], 650, 900, 1.45)],
        efektler=[lambda o, t, cam: ef_hava(o, t, c[9], c[10] + .1, BORU_YUKARI, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('eşitlenir') - .1, c[10] + .1, (600, 1150), 'basınç eşitlendi', cam, YESIL, 54)]))

    # 10) O pıt sesi, zarın yerine dönmesi.
    tp = W('pıt')
    P.append(Plan(c[10], c[11], KESIT, [(c[10], 512, 896, 2.0), (c[11], 512, 896, 1.8)],
        efektler=[lambda o, t, cam: ef_vurgu(o, t, tp - .05, c[11] + .1, (440, 760, 590, 1030), cam, YESIL),
                  lambda o, t, cam: ef_etiket(o, t, tp - .05, c[11] + .1, (512, 700), 'pıt!', cam, YESIL, 76)]))

    # 11) Döngü: kancadaki kadraj. Kulağını açan şey bir yutkunma.
    P.append(Plan(c[11], son, KABIN, [(c[11], 640, 900, 1.45), (son, 640, 1000, 1.25)], karakterler=[emre()],
        efektler=[lambda o, t, cam: ef_bas(o, t, c[11], W('yutkunma') - .2, [(470, -1), (800, 1)], 640, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('yutkunma') - .2, son + 1, (640, 1560), 'bir yutkunma yeter', cam, YESIL, 56)]))

    vur = [W('gerilir') + .05, tp + .03]
    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:-1]] + [{'t': round(td, 3), 'type': 'whoosh'}]
    cues += [{'t': round(t, 3), 'type': 'boom'} for t in vur]
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'uçak inerken', 'dev': 'kulak', 'alt': 'neden tıkanıyor?', 'until': 1.6, 'y': .52},
        'altyazi_gizle': [(0, 1.6)],
        'sarsinti': [(vur[0], 8), (vur[1], 10)],
        'kartlar': [(W('basıncı', 2) - .2, c[4] - .05, 'Mayo Clinic', 'inişte basınç hızla değişir, boru yetişemez', .56)],
        'altyazi_y': .71,
        'cues': cues,
    }
