# Yürüyen merdivenin basamakları nereye gidiyor? (16 Aralık 2026, 12:00) : çizgi stili, kalıp B (gündelik mühendislik).
# OpenAI görsel kredisi bittiği için yeni ChatGPT görseli yok: AVM arka planı kodla çizildi (arkaplan_ciz.py ->
# arkaplan/avm-yuruyen.png), yürüyen merdiven, zincir halkası, dişliler, basamaklar, tekerlekler ve raylar bu dosyada
# kodla canlandırılır. Kadro: emre (dur, uzanir).
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, _fade, ease, keyed
from yardimci import ef_etiket, ef_donen_yay

BG = 'avm-yuruyen.png'
CIZGI = (40, 24, 16)
KOYU = (30, 22, 44)
SARI, KIRMIZI, MAVI, TURUNCU, YESIL = (255, 214, 64), (226, 62, 52), (60, 140, 230), (245, 140, 40), (46, 160, 92)
GRI, GRI2, CELIK = (150, 156, 166), (110, 116, 128), (196, 202, 210)

# ---- geometri (dünya pikseli; arka plan 1080x1920)
UST_Y, ALT_Y = 860, 1312            # üst ve alt kat zemini (basamak yüzü)
ZO = 36                             # zincir, basamak yüzünün bu kadar altında
DR = 44                             # dişli yarıçapı
XA, XB, XC, XD = 60, 150, 933, 1010 # alt dişli, eğim başı, eğim sonu, üst dişli
TARAK_UST, TARAK_ALT = 975, 120     # tarak (basamakların girip çıktığı yer)
S = 52                              # basamak aralığı (zincir boyunca)
V1 = 65.0                           # gerçek hız (0,5 m/s)


def _yol():
    """Kapalı zincir halkası: 1 piksellik adımlarla (x, y, tür, tx, ty, nx, ny, açı)."""
    P = []

    def dogru(p0, p1, tur):
        p0, p1 = np.array(p0, float), np.array(p1, float)
        L = np.linalg.norm(p1 - p0); n = max(2, int(L))
        d = (p1 - p0) / L; ang = math.atan2(abs(d[1]), abs(d[0]))
        for u in np.linspace(0, 1, n, endpoint=False):
            q = p0 + (p1 - p0) * u
            if tur == 'ust': P.append((q[0], q[1], 0, 1, 0, 0, -1, ang))
            else: P.append((q[0], q[1], 1, -1, 0, 0, 1, ang))

    def yay(cx, cy, a0, a1):
        n = int(abs(a1 - a0) * DR)
        for u in np.linspace(0, 1, n, endpoint=False):
            a = a0 + (a1 - a0) * u
            nx, ny = math.cos(a), math.sin(a)
            P.append((cx + DR * nx, cy + DR * ny, 2, -ny, nx, nx, ny, 0))

    yu, ya = ALT_Y + ZO, UST_Y + ZO
    dogru((XA, yu), (XB, yu), 'ust'); dogru((XB, yu), (XC, ya), 'ust'); dogru((XC, ya), (XD, ya), 'ust')
    yay(XD, ya + DR, -math.pi / 2, math.pi / 2)
    yd = ya + 2 * DR; yd2 = yu + 2 * DR
    dogru((XD, yd), (XC, yd), 'don'); dogru((XC, yd), (XB, yd2), 'don'); dogru((XB, yd2), (XA, yd2), 'don')
    yay(XA, yu + DR, math.pi / 2, 3 * math.pi / 2)
    return np.array(P, np.float64)


YOL = _yol()
LTOT = len(YOL)
NB = int(LTOT // S)
SS = LTOT / NB                       # basamaklar halkaya tam sığsın


def nokta(a):
    return YOL[int(a) % LTOT]


def ust_iz(x):
    """Basamak yüzünün (üst koşu) x'teki y'si."""
    if x <= XB: return ALT_Y
    if x >= XC: return UST_Y
    return ALT_Y + (UST_Y - ALT_Y) * (x - XB) / (XC - XB)


def don_iz(x):
    if x <= XB: return ALT_Y + ZO + 2 * DR
    if x >= XC: return UST_Y + ZO + 2 * DR
    return ALT_Y + ZO + 2 * DR + (UST_Y - ALT_Y) * (x - XB) / (XC - XB)


def basamak_koseleri(a):
    x, y, tur, tx, ty, nx, ny, ang = nokta(a)
    w = SS * (math.cos(ang) if tur < 2 else .92)
    c = np.array([x, y]); t = np.array([tx, ty]); n = np.array([nx, ny])
    return c, t, n, w, tur


def merdiven(o, t, cam, ofs, kesit=0.0, detay=0.0, isaret=None, zincir_vurgu=0.0, rays=False):
    """Bütün yürüyen merdiven. ofs: zincirin aldığı yol (piksel). kesit 0-1: yan kaplama kalkar, halkanın tamamı görünür."""
    q0, q1 = cam(np.array([[0, 0], [1, 0]], np.float32)); z = float(q1[0] - q0[0])
    P = lambda pts: cam(np.array(pts, np.float32)).astype(np.int32)
    k = lambda v: max(1, int(v * z))
    H_, W_ = o.shape[:2]
    # 1) korkuluk camı ve küpeşte
    xs = np.linspace(TARAK_ALT - 10, TARAK_UST + 10, 60)
    ust = [(x, ust_iz(x) - 120) for x in xs]; alt = [(x, ust_iz(x) - 4) for x in xs[::-1]]
    cv2.fillPoly(o, [P(ust + alt)], (200, 232, 245, 110), cv2.LINE_AA)
    cv2.polylines(o, [P(ust)], False, CIZGI + (255,), k(12), cv2.LINE_AA)
    cv2.polylines(o, [P(ust)], False, (40, 40, 48, 255), k(7), cv2.LINE_AA)
    for (x, y) in (ust[0], ust[-1]):
        c = P([(x, y + 58)])[0]; cv2.ellipse(o, tuple(c), (k(14), k(58)), 0, 0, 360, (40, 40, 48, 255), k(7), cv2.LINE_AA)
    # 2) kesitte çukurlar (makine dairesi), zincir, dişliler, motor
    if kesit > 0:
        A = int(150 * kesit)
        for (x0, y0, x1, y1) in ((XD - 90, UST_Y, 1080, UST_Y + 210), (0, ALT_Y, XB + 50, ALT_Y + 200)):
            pp = P([(x0, y0), (x1, y1)]); cv2.rectangle(o, tuple(pp[0]), tuple(pp[1]), (60, 64, 78, A), -1)
        # kaplamanın içi (kafes kiriş) koyu
        kaf = [(x, ust_iz(x) + 10) for x in np.linspace(XB, XC, 30)] + [(x, don_iz(x) + 44) for x in np.linspace(XC, XB, 30)]
        cv2.fillPoly(o, [P(kaf)], (70, 74, 88, A), cv2.LINE_AA)
        Ak = int(255 * kesit)
        zp = P(YOL[::4, :2]); zp = zp.reshape(-1, 1, 2)
        renk = tuple(int(a + (b - a) * zincir_vurgu) for a, b in zip((90, 90, 100), SARI))
        cv2.polylines(o, [zp], True, CIZGI + (Ak,), k(13), cv2.LINE_AA)
        cv2.polylines(o, [zp], True, renk + (Ak,), k(7), cv2.LINE_AA)
        # zincir baklaları (akan)
        for i in range(0, LTOT, 18):
            p = nokta(i + ofs % 18)
            c = P([(p[0], p[1])])[0]; cv2.circle(o, tuple(c), k(3.2), CIZGI + (Ak,), -1, cv2.LINE_AA)
        ang = ofs / DR
        for (cx, cy) in ((XD, UST_Y + ZO + DR), (XA, ALT_Y + ZO + DR)):
            c = P([(cx, cy)])[0]
            pts = []
            for j in range(32):
                a = ang + j * math.pi / 16; r = DR - 4 if j % 2 else DR + 4
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
            cv2.fillPoly(o, [P(pts)], CELIK + (Ak,), cv2.LINE_AA); cv2.polylines(o, [P(pts)], True, CIZGI + (Ak,), k(3), cv2.LINE_AA)
            for j in range(4):
                a = ang + j * math.pi / 2
                e = P([(cx + (DR - 12) * math.cos(a), cy + (DR - 12) * math.sin(a))])[0]
                cv2.line(o, tuple(c), tuple(e), CIZGI + (Ak,), k(4), cv2.LINE_AA)
            cv2.circle(o, tuple(c), k(9), GRI2 + (Ak,), -1, cv2.LINE_AA); cv2.circle(o, tuple(c), k(9), CIZGI + (Ak,), k(3), cv2.LINE_AA)
        # motor (üst dişlinin yanında, kayışla)
        mc = (1048, UST_Y + 150)
        b = P([(XD, UST_Y + ZO + DR), mc]); cv2.line(o, tuple(b[0]), tuple(b[1]), (40, 40, 48, Ak), k(6), cv2.LINE_AA)
        r0 = P([(mc[0] - 28, mc[1] - 22), (mc[0] + 28, mc[1] + 22)])
        cv2.rectangle(o, tuple(r0[0]), tuple(r0[1]), (70, 120, 190, Ak), -1); cv2.rectangle(o, tuple(r0[0]), tuple(r0[1]), CIZGI + (Ak,), k(3))
        cc = P([mc])[0]
        for j in range(3):
            a = ofs / 9 + j * 2.09
            e = P([(mc[0] + 14 * math.cos(a), mc[1] + 14 * math.sin(a))])[0]
            cv2.line(o, tuple(cc), tuple(e), (255, 255, 255, Ak), k(3), cv2.LINE_AA)
    # 3) yan kaplama (normal görünüm)
    if kesit < 1:
        A = int(255 * (1 - kesit))
        kap = [(x, ust_iz(x) + 8) for x in np.linspace(TARAK_ALT, TARAK_UST, 40)] + [(x, don_iz(x) + 46) for x in np.linspace(TARAK_UST, TARAK_ALT, 40)]
        m = np.zeros((H_, W_), np.uint8); cv2.fillPoly(m, [P(kap)], 255, cv2.LINE_AA)
        yz = int(cam(np.array([[0, ALT_Y]], np.float32))[0][1]); m[max(0, yz):] = 0
        o[m > 0] = CELIK + (A,)
        cnt, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(o, cnt, -1, CIZGI + (A,), k(4), cv2.LINE_AA)
    # 4) basamaklar
    X0 = int(cam(np.array([[TARAK_ALT, 0]], np.float32))[0][0]); X1 = int(cam(np.array([[TARAK_UST, 0]], np.float32))[0][0])
    lay = np.zeros_like(o)
    sira = sorted(range(NB), key=lambda i: (nokta(i * SS + ofs)[2] != 1, nokta(i * SS + ofs)[0]))
    for i in sira:
        a = i * SS + ofs
        c, tt, n, w, tur = basamak_koseleri(a)
        if kesit <= 0 and tur != 0: continue
        isa = isaret is not None and i == isaret
        govde = (KIRMIZI if isa else (120, 126, 138))
        q = P([c + n * ZO, c - tt * w + n * ZO, c - tt * w - n * 5, c - n * 5])
        cv2.fillPoly(lay, [q], govde + (255,), cv2.LINE_AA)
        cv2.polylines(lay, [q], True, CIZGI + (255,), k(3), cv2.LINE_AA)
        # basamak yüzü (oluklu, sarı kenar)
        f0, f1 = c + n * ZO, c - tt * w + n * ZO
        for j in range(1, 5):
            u = j / 5; g0 = c + n * (ZO - 3) - tt * w * u
            g = P([g0, g0 - n * 10]); cv2.line(lay, tuple(g[0]), tuple(g[1]), (80, 84, 96, 255), k(2), cv2.LINE_AA)
        fy = P([f0, f0 - tt * w * .22]); cv2.line(lay, tuple(fy[0]), tuple(fy[1]), SARI + (255,), k(6), cv2.LINE_AA)
        if detay > 0 or kesit >= 1:
            Ad = 255
            on, ar = c, c - tt * w * .85
            for (p, r) in ((on, MAVI), (ar, TURUNCU)):
                pc = P([p])[0]
                cv2.circle(lay, tuple(pc), k(9), r + (Ad,), -1, cv2.LINE_AA); cv2.circle(lay, tuple(pc), k(9), CIZGI + (Ad,), k(3), cv2.LINE_AA)
    if kesit <= 0:
        lay[:, :max(0, X0)] = 0; lay[:, max(0, X1):] = 0
    a = lay[:, :, 3:4].astype(np.float32) / 255
    o[:] = (o * (1 - a) + lay * a).astype(np.uint8)
    # 5) raylar (detay): mavi = ön tekerlek rayı (zincir), turuncu = arka tekerlek rayı
    if rays and detay > 0:
        Ad = int(255 * detay)
        xs = np.linspace(XB - 80, XD, 120)
        on = [(x, ust_iz(x) + ZO) for x in xs]
        ar = [(x - SS * .85 * (math.cos(math.radians(30)) if XB < x - 20 < XC + 40 else 1), ust_iz(x) + ZO) for x in xs]
        for pts, r in ((on, MAVI), (ar, TURUNCU)):
            cv2.polylines(o, [P(pts)], False, CIZGI + (Ad,), k(9), cv2.LINE_AA)
            cv2.polylines(o, [P(pts)], False, r + (Ad,), k(5), cv2.LINE_AA)
    # 6) üst kat döşemesi ve taraklar
    A = int(255 * (1 - .55 * kesit))
    d = P([(TARAK_UST, UST_Y), (1080, UST_Y + 84)])
    cv2.rectangle(o, tuple(d[0]), tuple(d[1]), (214, 200, 184, A), -1); cv2.rectangle(o, tuple(d[0]), tuple(d[1]), CIZGI + (255,), k(4))
    for (x, y, s) in ((TARAK_UST, UST_Y, -1), (TARAK_ALT, ALT_Y, 1)):
        tq = P([(x, y - 2), (x + s * 26, y - 2), (x, y + 6)])
        cv2.fillPoly(o, [tq], (60, 60, 70, 255), cv2.LINE_AA)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    T8 = c[8]
    t_cik = W('çıkıyor')
    # işaretli basamak: 8. satır başında üst düzlükte, taraktan hemen sonra; t_cik anında altta yeniden yüzeye çıkar.
    a_ust = int(np.argmin(np.abs(YOL[:, 0] - (TARAK_UST + 30)) + 1e6 * (YOL[:, 2] != 0)))
    a_alt = int(np.argmin(np.abs(YOL[:, 0] - (TARAK_ALT + 55)) + 1e6 * (YOL[:, 2] != 0)))
    yol_uz = (a_alt - a_ust) % LTOT
    V2 = yol_uz / max(t_cik - T8, 1.0)

    def ofs(t):
        return V1 * t if t < T8 else V1 * T8 + V2 * (t - T8)

    o8 = ofs(T8)
    ISA = int(round(((a_ust - o8) % LTOT) / SS)) % NB

    def esc(kesit=0.0, detay=0.0, isaret=None, zv=0.0, rays=False):
        def f(o, t, cam):
            ks = kesit(t) if callable(kesit) else kesit
            dt = detay(t) if callable(detay) else detay
            zz = zv(t) if callable(zv) else zv
            merdiven(o, t, cam, ofs(t), ks, dt, isaret, zz, rays)
        return f

    def gecis(t0, d=.35):
        return lambda t: min(1, max(0, (t - t0) / d))

    def isa_nokta(t):
        x, y, tur, tx, ty, nx, ny, _ = nokta(ISA * SS + ofs(t))
        return (x + nx * 90, y + ny * 90)

    EMRE = (1036, UST_Y)
    emre = lambda poz='dur', flip=False, h=215: K('emre', poz, EMRE[0], EMRE[1], h, flip=flip, hareket='nefes')
    HOOK = [(0, 835, 760, 2.05), (c[1], 835, 740, 2.2)]
    P = []
    # 0) KANCA: AVM'de merdivenin tepesi, basamaklar tarağın altına gömülüyor; Emre tepede. Kapak üstte.
    P.append(Plan(c[0], c[1], BG, HOOK, karakterler=[emre()],
        efektler=[esc(), lambda o, t, cam: ef_ok(o, t, .35, c[1] + .1, (900, 700), (962, 842), cam=cam, renk=KIRMIZI, kalin=14)]))
    # 1) Tepedesin, basamaklar ayağının dibinde gömülüyor.
    P.append(Plan(c[1], c[2], BG, [(c[1], 700, 900, 1.45), (c[2], 760, 880, 1.6)], karakterler=[emre()],
        efektler=[esc(), lambda o, t, cam: ef_vurgu(o, t, W('gömülüyor') - .1, c[2] + .1, (930, 820, 1000, 885), cam),
                  lambda o, t, cam: ef_etiket(o, t, W('basamaklar') - .05, c[2] + .1, (700, 640), 'basamaklar kayboluyor', cam, KOYU, 50)]))
    # 2) Eğilip baksan da göremezsin: Emre eğilip bakar (komik an), tarak etiketi.
    P.append(Plan(c[2], c[3], BG, [(c[2], 860, 790, 2.3), (c[3], 870, 800, 2.45)],
        karakterler=[K('emre', [(c[2], 'dur'), (W('eğilip') + .15, 'uzanir')], EMRE[0] + 8, EMRE[1], 215, flip=True, hareket='nefes')],
        efektler=[esc(), lambda o, t, cam: ef_etiket(o, t, W('taraklı') - .1, c[3] + .1, (905, 935), 'tarak', cam, KOYU, 46),
                  lambda o, t, cam: ef_ok(o, t, W('altına') - .1, c[3] + .1, (930, 905), (968, 870), cam=cam, renk=SARI, kalin=10)]))
    # 3) Zincir, kapalı halka: kesit açılır, halkanın tamamı.
    P.append(Plan(c[3], c[4], BG, [(c[3], 540, 1130, 1.0), (c[4], 540, 1130, 1.04)], karakterler=[emre(h=200)],
        efektler=[esc(gecis(c[3] + .1), zv=lambda t: .5 + .5 * math.sin(t * 6) if t > W('zincire') - .1 else 0.0),
                  lambda o, t, cam: ef_etiket(o, t, W('zincire') - .05, c[4] + .1, (520, 1520), 'zincir', cam, KOYU, 54),
                  lambda o, t, cam: ef_etiket(o, t, W('halka') - .1, c[4] + .1, (420, 760), 'kapalı halka', cam, (150, 110, 20), 58)]))
    # 4) Motor dişlileri çevirir.
    P.append(Plan(c[4], c[5], BG, [(c[4], 900, 980, 2.1), (c[5], 920, 990, 2.3)], karakterler=[emre(h=200)],
        efektler=[esc(1.0), lambda o, t, cam: ef_donen_yay(o, t, W('dişlileri') - .1, c[5] + .1, (XD, UST_Y + ZO + DR), 64, 64, cam, hiz=2.2, kalin=7),
                  lambda o, t, cam: ef_etiket(o, t, W('motor') - .1, c[5] + .1, (1000, UST_Y + 215), 'motor', cam, (40, 90, 160), 46)]))
    # 5) Düz bant nasıl merdivene dönüşüyor? Altta düzlükten eğime geçiş.
    P.append(Plan(c[5], c[6], BG, [(c[5], 300, 1180, 1.7), (c[6], 330, 1160, 1.8)],
        efektler=[esc(), lambda o, t, cam: ef_etiket(o, t, W('düz') - .1, c[6] + .1, (150, 1240), 'düz', cam, KOYU, 46),
                  lambda o, t, cam: ef_etiket(o, t, W('merdivene') - .1, c[6] + .1, (430, 1020), 'merdiven', cam, KOYU, 46)]))
    # 6) İki çift tekerlek, iki ayrı ray: kesit + tekerlek + raylar, eğimin ortası.
    P.append(Plan(c[6], c[7], BG, [(c[6], 520, 1100, 2.4), (c[7], 540, 1090, 2.55)],
        efektler=[esc(1.0, detay=gecis(c[6] + .2), rays=True),
                  lambda o, t, cam: ef_etiket(o, t, W('tekerleği') - .1, c[7] + .1, (430, 1165), 'ön tekerlek', cam, MAVI, 40),
                  lambda o, t, cam: ef_etiket(o, t, W('tekerleği') + .2, c[7] + .1, (640, 955), 'arka tekerlek', cam, TURUNCU, 40)]))
    # 7) Eğimde raylar ayrı: basamak dikleşir; uçlarda birleşir: düzleşir. Kamera eğimden tepeye kayar.
    t_uc = W('uçlarda') - .1
    P.append(Plan(c[7], c[8], BG, [(c[7], 600, 1060, 2.4), (t_uc, 640, 1030, 2.4), (t_uc + .7, 860, 900, 2.3), (c[8], 870, 900, 2.35)],
        efektler=[esc(1.0, detay=1.0, rays=True),
                  lambda o, t, cam: ef_etiket(o, t, W('ayrılınca') - .1, t_uc + .3, (560, 880), 'raylar ayrı: basamak', cam, KOYU, 40),
                  lambda o, t, cam: ef_etiket(o, t, W('birleşince') - .1, c[8] + .1, (860, 790), 'raylar bir: düz', cam, KOYU, 40)]))
    # 8) Tepede düzleşen basamak ters döner, senin altından aşağı iner: işaretli basamak (kırmızı), hızlandırılmış.
    def kam8(t):
        p = isa_nokta(t); return p
    P.append(Plan(c[8], c[9], BG, [(c[8], 900, 930, 2.0), (W('ters') + .3, 900, 1000, 1.8), (c[9], 560, 1160, 1.05)], karakterler=[emre(h=200)],
        efektler=[esc(1.0, isaret=ISA),
                  lambda o, t, cam: ef_etiket(o, t, W('ters') - .05, c[9] + .1, isa_nokta(t), 'ters döndü', cam, KIRMIZI, 44) if t > W('ters') - .05 else None,
                  lambda o, t, cam: ef_etiket(o, t, c[8] + .2, c[9] + .1, (880, 1440), 'hızlandırılmış', cam, (90, 90, 100), 40)]))
    # 9) Yani tepede kaybolan basamak altta yeniden yere çıkıyor. Sonra kancadaki kadraja dönüş (döngü).
    t_don = t_cik + .45
    P.append(Plan(c[9], t_don, BG, [(c[9], 560, 1160, 1.05), (W('altta') - .2, 300, 1250, 1.7), (t_don, 300, 1250, 1.8)], karakterler=[emre(h=200)],
        efektler=[esc(lambda t: 1 - min(1, max(0, (t - t_cik) / .4)), isaret=ISA),
                  lambda o, t, cam: ef_ok(o, t, t_cik - .3, t_don + .1, (240, 1160), (240, 1060), cam=cam, renk=YESIL, kalin=12)]))
    P.append(Plan(t_don, son, BG, HOOK[::-1] and [(t_don, 835, 740, 2.2), (son, 835, 760, 2.05)], karakterler=[emre()],
        efektler=[esc(isaret=ISA)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:-1]]
    cues.append({'t': round(t_don, 3), 'type': 'whoosh'})
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'yürüyen merdivenin', 'dev': 'basamakları', 'alt': 'nereye gidiyor?', 'until': 1.45, 'y': .15},
        'sarsinti': [],
        'kartlar': [],
        'altyazi_y': .71,
        'cues': cues,
    }
