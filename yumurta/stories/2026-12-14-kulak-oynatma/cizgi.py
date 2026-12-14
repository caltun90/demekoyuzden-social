# Kulaklarını neden oynatamazsın? (14 Aralık 2026, 19:00) : çizgi stili, kalıp A (izleyici videoda dener).
# Görseller: arkaplan/ayna-lavabo.png, kedi-kulak.png, kulak-kaslar.png (gorsel/istek/2026-12-14-gokdelen-kulak-a.json);
# karakter/emre/saskin.png, dur.png. Ses halkaları, kas nabzı, sensörler ve ölçüm grafiği kodla çizilir.
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_vurgu, _fade, ease
from yardimci import ef_etiket

AYNA, KEDI, KAS = 'ayna-lavabo.png', 'kedi-kulak.png', 'kulak-kaslar.png'
KASLAR = [(840, 590, 75, 150, -8), (560, 845, 90, 60, -10), (1010, 930, 110, 55, 15)]   # üst, ön, arka: (x, y, rx, ry, açı)
KULAK = (850, 930)
SARI, KIRMIZI, YESIL, KOYU, MAVI = (255, 214, 64), (226, 62, 52), (46, 160, 92), (30, 22, 44), (40, 110, 200)


def ef_ses(o, t, t0, t1, src, cam, yon=180, renk=(255, 255, 255), n=3, boy=330):
    """Kaynaktan bir yöne yayılan ses halkaları (yay parçaları)."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    q = cam(np.array([src, (src[0] + 100, src[1])], np.float32))
    c = tuple(q[0].astype(int)); k = abs(q[1][0] - q[0][0]) / 100
    for i in range(n):
        u = ((t - t0) * .9 + i / n) % 1
        r = int((40 + u * boy) * k); A = int(240 * a * (1 - u))
        cv2.ellipse(o, c, (r, r), 0, yon - 35, yon + 35, KOYU + (A,), 22, cv2.LINE_AA)
        cv2.ellipse(o, c, (r, r), 0, yon - 35, yon + 35, renk + (A,), 11, cv2.LINE_AA)


def ef_kas(o, t, t0, t1, cam, renk=(255, 60, 60), nabiz=True, hangi=(0, 1, 2), guc=1.0):
    """Kulak kaslarının üstünde atan kırmızı parıltı (kasılma)."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    p = (.55 + .45 * abs(math.sin(t * 7))) if nabiz else 1
    for i in hangi:
        x, y, rx, ry, ang = KASLAR[i]
        q = cam(np.array([(x, y), (x + rx, y), (x, y + ry)], np.float32))
        c = tuple(q[0].astype(int)); ax = (int(abs(q[1][0] - q[0][0])), int(abs(q[2][1] - q[0][1])))
        cv2.ellipse(o, c, ax, ang, 0, 360, renk + (int(120 * a * p * guc),), -1, cv2.LINE_AA)
        cv2.ellipse(o, c, ax, ang, 0, 360, renk + (int(230 * a * p),), 8, cv2.LINE_AA)


def ef_soluk(o, t, t0, t1, cam):
    """Körelen kaslar: üstlerine gri bir örtü."""
    a = _fade(t, t0, t1, .3) * ease(min(1, max(0, (t - t0) / .8)))
    if a <= 0: return
    for x, y, rx, ry, ang in KASLAR:
        q = cam(np.array([(x, y), (x + rx, y), (x, y + ry)], np.float32))
        c = tuple(q[0].astype(int)); ax = (int(abs(q[1][0] - q[0][0])), int(abs(q[2][1] - q[0][1])))
        cv2.ellipse(o, c, ax, ang, 0, 360, (150, 150, 150, int(170 * a)), -1, cv2.LINE_AA)


def ef_sensor(o, t, t0, t1, cam):
    """Kaslara yapışık beyaz sensörler ve aşağı inen kablolar."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    A = int(255 * a)
    for i, (x, y, *_r) in enumerate(KASLAR):
        u = ease(min(1, max(0, (t - t0 - i * .15) / .3)))
        if u <= 0: continue
        q = cam(np.array([(x, y), (x + 30 + i * 60, 1700), (x + 34, y)], np.float32)).astype(int)
        r = max(6, int(abs(q[2][0] - q[0][0]) * u))
        cv2.line(o, tuple(q[0]), tuple(q[1]), KOYU + (A,), 7, cv2.LINE_AA)
        cv2.circle(o, tuple(q[0]), r + 6, KOYU + (A,), -1, cv2.LINE_AA)
        cv2.circle(o, tuple(q[0]), r, (250, 250, 250, A), -1, cv2.LINE_AA)


def ef_grafik(o, t, t0, t1, t_spike, cam, kutu=(340, 340, 720, 540)):
    """Ölçüm ekranı: düz çizgi, kasılma anında sivri tepe."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    A = int(255 * a)
    q = cam(np.array([kutu[:2], kutu[2:]], np.float32)).astype(int)
    cv2.rectangle(o, tuple(q[0] - 8), tuple(q[1] + 8), KOYU + (A,), -1, cv2.LINE_AA)
    cv2.rectangle(o, tuple(q[0]), tuple(q[1]), (245, 245, 240, A), -1, cv2.LINE_AA)
    x0, y0, x1, y1 = q[0][0], q[0][1], q[1][0], q[1][1]
    ym = (y0 + y1) // 2; n = 80; pts = []
    ilerle = min(1, (t - t0) / max(.1, t1 - t0))
    for i in range(n + 1):
        u = i / n
        if u > ilerle: break
        tt = t0 + u * (t1 - t0)
        h = 0
        if tt > t_spike: h = (y1 - y0) * .38 * math.exp(-((tt - t_spike - .35) / .25) ** 2) * math.sin(u * 90)
        pts.append((x0 + 14 + u * (x1 - x0 - 28), ym + h + 3 * math.sin(u * 40)))
    if len(pts) > 1:
        cv2.polylines(o, [np.array(pts, np.int32)], False, (220, 40, 40, A), 6, cv2.LINE_AA)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]

    def emre(poz='saskin', **kw):
        d = dict(x=640, y=1880, h=1500, hareket='nefes'); d.update(kw)
        return K('emre', poz, d.pop('x'), d.pop('y'), d.pop('h'), **d)

    P = []
    # 0) KANCA: aynanın önünde Emre, elleri kulaklarında, yüze yakın plan. Kapak gövdede.
    P.append(Plan(c[0], c[1], AYNA, [(0, 640, 760, 1.75), (c[1], 640, 720, 1.95)], karakterler=[emre(hareket='titre')]))

    # 1) Çoğumuzun kulağı hiç kımıldamıyor.
    P.append(Plan(c[1], c[2], AYNA, [(c[1], 640, 960, 1.15), (c[2], 640, 900, 1.25)], karakterler=[emre('dur')],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('kımıldamıyor') - .1, c[2] + .1, (640, 330), 'kımıldamıyor', cam, KIRMIZI, 64)]))

    # 2) Kedi sesi duyunca kulağını o yana çevirir: sağdan ses halkaları.
    P.append(Plan(c[2], c[3], KEDI, [(c[2], 700, 800, 1.15), (c[3], 760, 700, 1.35)],
        efektler=[lambda o, t, cam: ef_ses(o, t, W('ses') - .2, c[3] + .1, (1290, 560), cam),
                  lambda o, t, cam: ef_etiket(o, t, W('ses') - .05, c[3] + .1, (1080, 380), 'ses', cam, MAVI, 60),
                  lambda o, t, cam: ef_vurgu(o, t, W('kulağını') - .1, c[3] + .1, (430, 420, 1000, 740), cam)]))

    # 3) Bizde de üç küçük kas var: kesitte üç kas sırayla parlar.
    P.append(Plan(c[3], c[4], KAS, [(c[3], 760, 900, 1.15), (c[4], 820, 820, 1.35)],
        efektler=[lambda o, t, cam: ef_kas(o, t, W('üç') - .05, c[4] + .1, cam, nabiz=False, hangi=(0,), guc=.6),
                  lambda o, t, cam: ef_kas(o, t, W('küçük') - .05, c[4] + .1, cam, nabiz=False, hangi=(1,), guc=.6),
                  lambda o, t, cam: ef_kas(o, t, W('kas') - .05, c[4] + .1, cam, nabiz=False, hangi=(2,), guc=.6),
                  lambda o, t, cam: ef_etiket(o, t, W('üç') - .1, c[4] + .1, (820, 300), '3 kas', cam, KOYU, 72)]))

    # 4) 25 milyon yıl önce, atalar başını çevirmeye başlayınca kaslar köreldi: kaslar grileşir.
    P.append(Plan(c[4], c[5], KAS, [(c[4], 760, 860, 1.05), (c[5], 700, 900, 1.0)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('25') - .1, c[5] + .1, (640, 260), '25 milyon yıl önce', cam, KOYU, 62),
                  lambda o, t, cam: ef_soluk(o, t, W('köreldi') - .3, c[5] + .1, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('köreldi') - .1, c[5] + .1, (640, 400), 'köreldi', cam, (120, 120, 120), 62)]))

    # 5) Asıl şaşırtan: kaslar hâlâ çalışıyor. Kulağa yakın, kaslar nabız gibi atar.
    P.append(Plan(c[5], c[6], KAS, [(c[5], 860, 820, 1.35), (c[6], 860, 800, 1.55)],
        efektler=[lambda o, t, cam: ef_kas(o, t, W('hâlâ') - .1, c[6] + .1, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('çalışıyor') - .1, c[6] + .1, (860, 330), 'hâlâ çalışıyor', cam, YESIL, 64)]))

    # 6) 2020'de araştırmacılar kulak çevresine sensör yapıştırdı.
    P.append(Plan(c[6], c[7], KAS, [(c[6], 800, 900, 1.15), (c[7], 820, 940, 1.25)],
        efektler=[lambda o, t, cam: ef_sensor(o, t, W('sensör') - .1, c[9] + .1, cam),
                  lambda o, t, cam: ef_etiket(o, t, W("2020'de") - .1, c[7] + .1, (800, 300), '2020', cam, KOYU, 80),
                  lambda o, t, cam: ef_etiket(o, t, W('sensör') - .05, c[7] + .1, (520, 560), 'sensör', cam, MAVI, 60)]))

    # 7) Sağdan ses gelince sağ kulağın kasları kasıldı: ses halkaları, kas parıltısı, grafikte tepe.
    t_k = W('kasıldı') - .15
    P.append(Plan(c[7], c[8], KAS, [(c[7], 760, 1000, 1.1), (c[8], 760, 1020, 1.15)],
        efektler=[lambda o, t, cam: ef_sensor(o, t, c[7] - .1, c[8] + .1, cam),
                  lambda o, t, cam: ef_ses(o, t, W('Sağdan') - .1, c[8] + .1, (1290, 420), cam, yon=160, renk=SARI),
                  lambda o, t, cam: ef_etiket(o, t, W('Sağdan') - .05, c[8] + .1, (980, 300), 'sağdan ses', cam, MAVI, 56),
                  lambda o, t, cam: ef_kas(o, t, t_k, c[8] + .1, cam),
                  lambda o, t, cam: ef_grafik(o, t, c[7], c[8] + .1, t_k, cam)]))

    # 8) Kulak, kedi gibi sese dönmeye çalışıyordu: kedi, ses halkaları.
    P.append(Plan(c[8], c[9], KEDI, [(c[8], 760, 700, 1.35), (c[9], 760, 640, 1.5)],
        efektler=[lambda o, t, cam: ef_ses(o, t, c[8], c[9] + .1, (1290, 560), cam),
                  lambda o, t, cam: ef_etiket(o, t, W('kedi', 2) - .1, c[9] + .1, (760, 260), 'aynı refleks', cam, YESIL, 62)]))

    # 9) Ama hareket çoğu zaman gözle görülmeyecek kadar küçük: aynada Emre, yakın plan.
    P.append(Plan(c[9], c[10], AYNA, [(c[9], 640, 900, 1.3), (c[10], 640, 820, 1.6)], karakterler=[emre('dur')],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('görülmeyecek') - .1, c[10] + .1, (640, 330), 'gözle görülmez', cam, KOYU, 62)]))

    # 10) Döngü: kancadaki kadraj. Kulağın her seste dönmeye çalışıyor.
    P.append(Plan(c[10], son, AYNA, [(c[10], 640, 720, 1.95), (son, 640, 760, 1.75)], karakterler=[emre()],
        efektler=[lambda o, t, cam: ef_ses(o, t, W('seste') - .2, son + 1, (1250, 560), cam, renk=SARI),
                  lambda o, t, cam: ef_etiket(o, t, W('seste') - .1, son + 1, (640, 360), 'her seste dönüyor', cam, YESIL, 58)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:-1]]
    cues += [{'t': round(t_k + .1, 3), 'type': 'boom'}]
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'şu an', 'dev': 'kulağını', 'alt': 'oynatabiliyor musun?', 'until': 1.6, 'y': .52},
        'altyazi_gizle': [(0, 1.6)],
        'sarsinti': [(t_k + .1, 6)],
        'kartlar': [(W("2020'de") - .1, c[8] - .05, 'Strauss ve ark., eLife (2020)', 'kulak kasları sesin geldiği yöne kasılıyor', .56)],
        'altyazi_y': .71,
        'cues': cues,
    }
