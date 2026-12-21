# Kuru temizleme suyla yıkamıyorsa nasıl temizliyor? (21 Aralık 2026, 12:00) : çizgi stili, kalıp B (gündelik mühendislik).
# OpenAI görsel kredisi yok; dükkân ve yün teli zemini kodla (arkaplan_ciz.py). Kadrodan: ayna-lavabo, lab-masa, emre.
# Kazak, tambur içindeki sıvı, yün teli, kir lekeleri, oje ve borulardaki akış bu dosyada kodla çizilir.
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_vurgu, _fade, ease
from yardimci import ef_etiket, ef_yol_akis

DUK, YUN, EV, LAB = 'kuru-temizleme-dukkan.png', 'yun-yakin.png', 'ayna-lavabo.png', 'lab-masa.png'
KOYU, KIRMIZI, MAVI, SARI, TURUNCU, YESIL = (30, 22, 44), (226, 62, 52), (40, 120, 220), (255, 214, 64), (255, 140, 50), (60, 160, 90)
KAZAK = (214, 64, 74)
TAM = (470, 1200, 205)     # tambur camı: merkez ve yarıçap (dünya)
COZ = (190, 170, 240)      # çözücü rengi (açık lila)

KZ = np.array([(-40, -100), (40, -100), (95, -85), (150, -40), (175, 70), (135, 82), (100, -5), (95, 120),
               (-95, 120), (-100, -5), (-135, 82), (-175, 70), (-150, -40), (-95, -85)], np.float32)


def _sc(cam):
    q = cam(np.array([[0, 0], [100, 0]], np.float32)); return (q[1, 0] - q[0, 0]) / 100


def _loc(pts, cx, cy, s, rot):
    c, si = math.cos(rot), math.sin(rot)
    p = np.asarray(pts, np.float32) * s
    return np.stack([p[:, 0] * c - p[:, 1] * si + cx, p[:, 0] * si + p[:, 1] * c + cy], 1)


def kazak(o, cam, cx, cy, s, rot=0.0, islak=0.0, A=255):
    k = _sc(cam)
    renk = tuple(int(v * (1 - .38 * islak)) for v in KAZAK)
    koyu = tuple(int(v * .72) for v in renk)
    q = cam(_loc(KZ, cx, cy, s, rot)).astype(np.int32)
    cv2.fillPoly(o, [q], renk + (A,), cv2.LINE_AA)
    lw = max(2, int(7 * s * k))
    for yy in (95, 108):   # bel lastiği
        ln = cam(_loc([(-93, yy), (93, yy)], cx, cy, s, rot)).astype(np.int32)
        cv2.polylines(o, [ln], False, koyu + (A,), max(2, int(4 * s * k)), cv2.LINE_AA)
    for xx in (-38, 38):   # örgü desen
        pts = [(xx + 12 * math.sin(v * 1.3), -70 + v * 18) for v in range(10)]
        ln = cam(_loc(pts, cx, cy, s, rot)).astype(np.int32)
        cv2.polylines(o, [ln], False, koyu + (A,), max(2, int(6 * s * k)), cv2.LINE_AA)
    boyun = cam(_loc([(-40, -100), (-20, -86), (20, -86), (40, -100)], cx, cy, s, rot)).astype(np.int32)
    cv2.polylines(o, [boyun], False, KOYU + (A,), lw, cv2.LINE_AA)
    cv2.polylines(o, [q], True, KOYU + (A,), lw, cv2.LINE_AA)


def damla(o, cam, x, y, r, renk=(110, 190, 250), A=255):
    k = _sc(cam)
    pts = [(x, y - r * 1.8)] + [(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(-.5, math.pi + .5, 14)]
    q = cam(np.array(pts, np.float32)).astype(np.int32)
    cv2.fillPoly(o, [q], renk + (A,), cv2.LINE_AA)
    cv2.polylines(o, [q], True, KOYU + (A,), max(2, int(5 * k)), cv2.LINE_AA)


def tambur(o, t, t0, t1, cam, sivi=1.0, spin=0.0, kuru=0.0, sicak=0.0, islak=1.0):
    """Cam kapağın içi: dönen kazak, çözücü sıvı, kabarcıklar, sıcak hava. sivi/spin/kuru/sicak sabit ya da t->değer."""
    a = _fade(t, t0, t1, .15)
    if a <= 0: return
    f = lambda v: v(t) if callable(v) else v
    sv, sp, sc, isl = f(sivi), f(spin), f(sicak), f(islak)
    k = _sc(cam); cx, cy, r = TAM
    tmp = np.zeros_like(o)
    hiz = 1.1 + 9 * sp
    ang = (t * hiz) if sp < .05 else (t * 1.1 + (t - t0) * 9 * sp)
    px, py = cx + 55 * math.sin(ang), cy + 40 + 30 * math.cos(ang * 1.3)
    kazak(tmp, cam, px, py, .78, ang * .6, islak=isl)
    if sv > .01:   # sıvı: dalgalı yüzey, saydam lila
        lv = cy + r - sv * (r + 40)
        pts = [(x, lv + 14 * math.sin(x / 40 + t * 4)) for x in np.linspace(cx - r - 10, cx + r + 10, 30)]
        pts += [(cx + r + 10, cy + r + 20), (cx - r - 10, cy + r + 20)]
        q = cam(np.array(pts, np.float32)).astype(np.int32)
        lay = np.zeros_like(o); cv2.fillPoly(lay, [q], COZ + (150,), cv2.LINE_AA)
        cv2.polylines(lay, [q[:30]], False, (240, 236, 255, 230), max(2, int(6 * k)), cv2.LINE_AA)
        m = lay[:, :, 3] > 0
        al = lay[:, :, 3:4].astype(np.float32) / 255
        tmp[m, :3] = (lay[m, :3] * al[m] + tmp[m, :3] * (1 - al[m])).astype(np.uint8)
        tmp[m, 3] = np.maximum(tmp[m, 3], lay[m, 3])
        for i in range(10):   # kabarcık
            u = ((t - t0) * .7 + i / 10) % 1
            bx = cx - r + 40 + (i * 53) % (2 * r - 80)
            by = cy + r - 10 - u * (cy + r - lv)
            qq = cam(np.array([(bx + 8 * math.sin(t * 5 + i), by)], np.float32))[0]
            cv2.circle(tmp, (int(qq[0]), int(qq[1])), max(2, int((6 + 6 * u) * k)), (255, 255, 255, 220), max(2, int(3 * k)), cv2.LINE_AA)
    if sp > .3:   # hız çizgileri
        for j in range(3):
            a0 = (t * 600 + j * 120) % 360
            q = cam(np.array([(cx, cy)], np.float32))[0]
            cv2.ellipse(tmp, (int(q[0]), int(q[1])), (int((r - 30) * k), int((r - 30) * k)), 0, a0, a0 + 60, (255, 255, 255, 200), max(2, int(8 * k)), cv2.LINE_AA)
    if sc > .01:   # sıcak hava dalgaları
        for j in range(4):
            u = ((t - t0) * .8 + j * .25) % 1
            pts = [(cx - r + 30 + v * (2 * r - 60), cy + 120 - u * 260 + 12 * math.sin(v * 9 + t * 6 + j)) for v in np.linspace(0, 1, 16)]
            q = cam(np.array(pts, np.float32)).astype(np.int32)
            cv2.polylines(tmp, [q], False, (255, 150, 60, int(230 * sc * math.sin(math.pi * u))), max(2, int(9 * k)), cv2.LINE_AA)
    q = cam(np.array([(cx, cy)], np.float32))[0]
    mask = np.zeros(o.shape[:2], np.uint8)
    cv2.circle(mask, (int(q[0]), int(q[1])), int(r * k), 255, -1, cv2.LINE_AA)
    al = (tmp[:, :, 3].astype(np.float32) * mask / 255 * a).astype(np.uint8)
    m = al > 0
    o[m, :3] = tmp[m, :3]; o[m, 3] = np.maximum(o[m, 3], al[m])
    # cam parlaması
    cv2.ellipse(o, (int(q[0] - 70 * k), int(q[1] - 80 * k)), (int(110 * k), int(40 * k)), -40, 0, 360, (255, 255, 255, int(70 * a)), -1, cv2.LINE_AA)


# ---- yün teli (yakın plan, YUN zemini): x 200-1080, y 980
def tel(o, t, cam, sis=0.0, kir=0.0, A=255):
    """sis 0-1: telin içi şişer (kalınlaşır), boyu kısalır. kir: yüzeydeki yağlı lekelerin görünürlüğü."""
    k = _sc(cam)
    L = 880 * (1 - .24 * sis); R = 88 * (1 + .6 * sis); cx, cy = 640, 980
    x0, x1 = cx - L / 2, cx + L / 2
    ust = [(x, cy - R - 6 * math.sin((x - x0) / 55)) for x in np.linspace(x0, x1, 40)]
    alt = [(x, cy + R + 6 * math.sin((x - x0) / 55 + 1)) for x in np.linspace(x1, x0, 40)]
    q = cam(np.array(ust + alt, np.float32)).astype(np.int32)
    ic = (int(236 - 40 * sis), int(214 - 30 * sis), int(170 + 40 * sis))
    cv2.fillPoly(o, [q], ic + (A,), cv2.LINE_AA)
    # pullar (çatı kiremidi gibi)
    n = 9
    for i in range(n + 1):
        x = x0 + i * L / n
        pts = [(x + 26 * math.sin(v * math.pi), cy + (v * 2 - 1) * (R + 4)) for v in np.linspace(0, 1, 14)]
        qq = cam(np.array(pts, np.float32)).astype(np.int32)
        cv2.polylines(o, [qq], False, (170, 140, 104, A), max(2, int(5 * k)), cv2.LINE_AA)
    cv2.polylines(o, [q], True, KOYU + (A,), max(2, int(8 * k)), cv2.LINE_AA)
    if kir > .01:
        for i, (u, dy, r) in enumerate([(.18, -1, 34), (.42, 1, 28), (.63, -1, 38), (.85, 1, 26)]):
            x = x0 + u * L; y = cy + dy * (R + 8)
            qq = cam(np.array([(x, y)], np.float32))[0]
            rr = max(2, int(r * k * kir))
            cv2.ellipse(o, (int(qq[0]), int(qq[1])), (int(rr * 1.4), rr), 0, 0, 360, (120, 84, 40, int(A * min(1, kir * 1.5))), -1, cv2.LINE_AA)
            cv2.ellipse(o, (int(qq[0]), int(qq[1])), (int(rr * 1.4), rr), 0, 0, 360, KOYU + (int(A * min(1, kir * 1.5)),), max(2, int(4 * k)), cv2.LINE_AA)
    return x0, x1, R


def su_giris(o, t, t0, t1, cam):
    """Su damlaları tele girip içinde kaybolur."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    for i in range(7):
        u = ((t - t0) * .8 + i / 7) % 1
        x = 300 + i * 110; side = -1 if i % 2 else 1
        y = 980 + side * (300 - 250 * u)
        damla(o, cam, x, y, 30 * (1 - .5 * u), A=int(255 * a * (1 - u ** 3)))


def cozucu(o, t, t0, t1, cam, R):
    """Çözücü tanecikleri telin yüzeyine çarpıp geri seker; içeri girmez."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    k = _sc(cam)
    for i in range(12):
        u = ((t - t0) * .9 + i / 12) % 1
        side = -1 if i % 2 else 1
        d = R + 30 + 220 * abs(1 - 2 * u)
        x = 260 + i * 70 + 40 * u
        q = cam(np.array([(x, 980 + side * d)], np.float32))[0]
        cv2.circle(o, (int(q[0]), int(q[1])), max(3, int(16 * k)), COZ + (int(255 * a),), -1, cv2.LINE_AA)
        cv2.circle(o, (int(q[0]), int(q[1])), max(3, int(16 * k)), KOYU + (int(255 * a),), max(2, int(4 * k)), cv2.LINE_AA)


def kir_ucar(o, t, t0, t1, cam):
    """Çözülen kir lekeleri telden uzaklaşıp sıvıya karışır."""
    a = _fade(t, t0, t1, .2)
    if a <= 0 or t < t0: return
    k = _sc(cam); u = ease(min(1, (t - t0) / 1.6))
    for i, (ux, dy) in enumerate([(.18, -1), (.42, 1), (.63, -1), (.85, 1)]):
        x = 305 + ux * 670 + 40 * u * math.sin(i); y = 980 + dy * (90 + 260 * u)
        q = cam(np.array([(x, y)], np.float32))[0]
        r = max(2, int(26 * k * (1 - .6 * u)))
        cv2.circle(o, (int(q[0]), int(q[1])), r, (120, 84, 40, int(255 * a * (1 - u * .7))), -1, cv2.LINE_AA)


# ---- oje benzetmesi (lab masası üstünde iki büyük parmak ucu)
def parmak(o, t, cam, x, y, oje=1.0, A=255):
    k = _sc(cam)
    ten = (246, 200, 170)
    cv2.ellipse(o, tuple(cam(np.array([(x, y)], np.float32))[0].astype(int)), (int(120 * k), int(170 * k)), 0, 0, 360, ten + (A,), -1, cv2.LINE_AA)
    cv2.ellipse(o, tuple(cam(np.array([(x, y)], np.float32))[0].astype(int)), (int(120 * k), int(170 * k)), 0, 180, 360, KOYU + (A,), max(2, int(7 * k)), cv2.LINE_AA)
    q = cam(np.array([(x, y)], np.float32))[0].astype(int)
    cv2.rectangle(o, (int(q[0] - 120 * k), int(q[1])), (int(q[0] + 120 * k), int(q[1] + 380 * k)), ten + (A,), -1)
    for sx in (-1, 1):
        p0 = cam(np.array([(x + sx * 120, y), (x + sx * 120, y + 380)], np.float32)).astype(int)
        cv2.line(o, tuple(p0[0]), tuple(p0[1]), KOYU + (A,), max(2, int(7 * k)))
    tirnak = (int(250 - 18 * oje), int(214 - 170 * oje), int(206 - 160 * oje))
    c = tuple(cam(np.array([(x, y - 50)], np.float32))[0].astype(int))
    cv2.ellipse(o, c, (int(72 * k), int(95 * k)), 0, 0, 360, tirnak + (A,), -1, cv2.LINE_AA)
    cv2.ellipse(o, c, (int(72 * k), int(95 * k)), 0, 0, 360, KOYU + (A,), max(2, int(6 * k)), cv2.LINE_AA)
    cv2.ellipse(o, (int(c[0] - 28 * k), int(c[1] - 40 * k)), (int(12 * k), int(30 * k)), 20, 0, 360, (255, 255, 255, int(A * .7)), -1, cv2.LINE_AA)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    P = []
    HOOK = [(0, 470, 1050, 1.7), (1.0, 470, 1065, 1.82), (c[1], 470, 1075, 1.88)]
    # 0) KANCA: cam kapağın ardında sıvının içinde dönen kazak.
    P.append(Plan(c[0], c[1], DUK, HOOK, efektler=[lambda o, t, cam: tambur(o, t, -1, c[1] + .3, cam, sivi=.62)]))
    # 1) Evde suyla yıkarsan çeker: lavabo başında Emre, elindeki ıslak kazak küçülür.
    t_cek = W('çeker') - .05
    def kazak_ev(o, t, cam):
        u = ease(min(1, max(0, (t - t_cek) / .45)))
        kazak(o, cam, 640, 1290 - 40 * u, 1.35 - .9 * u, .0, islak=1 - .4 * u)
        if t < t_cek + .3:
            for i in range(4):
                v = ((t * 1.4) + i / 4) % 1
                damla(o, cam, 560 + i * 55, 1470 + v * 220, 12, A=int(230 * (1 - v)))
    P.append(Plan(c[1], c[2], EV, [(c[1], 640, 1240, 1.3), (c[2], 640, 1250, 1.38)],
        karakterler=[K('emre', [(c[1], 'eller'), (W('bebek') - .15, 'saskin')], 640, 1880, 1050, hareket='nefes')],
        efektler=[kazak_ev,
                  lambda o, t, cam: ef_etiket(o, t, W('bebek') - .05, c[2] + .1, (640, 660), 'bebek kazağı!', cam, KIRMIZI, 60)]))
    # 2) Su yün telinin içine girip şişirir (büyüteç altında).
    t_sis = W('şişiriyor') - .35
    sis2 = lambda t: .5 * ease(min(1, max(0, (t - t_sis) / .8)))
    P.append(Plan(c[2], c[3], YUN, [(c[2], 640, 980, 1.05), (c[3], 640, 980, 1.12)],
        efektler=[lambda o, t, cam: tel(o, t, cam, sis=sis2(t)),
                  lambda o, t, cam: su_giris(o, t, W('su') - .1, c[3] + .1, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('yünün') - .1, c[3] + .1, (640, 560), 'yün teli', cam, KOYU, 60),
                  lambda o, t, cam: ef_etiket(o, t, t_sis + .2, c[3] + .1, (640, 1400), 'su girer, içi şişer', cam, MAVI, 56)]))
    # 3) İçi şişen tel boyuna kısalır, kazak küçülür.
    t_kis = W('kısalıyor') - .3
    sis3 = lambda t: .5 + .5 * ease(min(1, max(0, (t - t_kis) / .7)))
    def kucuk_kazak(o, t, cam):
        if t < W('kazak') - .2: return
        u = ease(min(1, (t - W('kazak') + .2) / .5))
        kazak(o, cam, 640, 1530, .9 - .45 * u, 0, islak=.5)
    P.append(Plan(c[3], c[4], YUN, [(c[3], 640, 1060, 1.12), (c[4], 640, 1080, 1.16)],
        efektler=[lambda o, t, cam: tel(o, t, cam, sis=sis3(t)),
                  lambda o, t, cam: ef_etiket(o, t, t_kis + .2, c[4] + .1, (640, 600), 'boyu kısalır', cam, KIRMIZI, 60),
                  kucuk_kazak]))
    # 4) Kuru temizlemeci makineye su koymaz: dükkân geniş plan, kapakta üstü çizili damla.
    def su_yok(o, t, cam):
        t0 = W('su', 2) - .2
        a = _fade(t, t0, c[5] + .1, .15)
        if a <= 0: return
        damla(o, cam, 470, 1215, 70, A=int(255 * a))
        k = _sc(cam)
        p = cam(np.array([(370, 1080), (570, 1330)], np.float32)).astype(int)
        cv2.line(o, tuple(p[0]), tuple(p[1]), KIRMIZI + (int(255 * a),), max(4, int(26 * k)), cv2.LINE_AA)
    P.append(Plan(c[4], c[5], DUK, [(c[4], 640, 1100, 1.0), (c[5], 620, 1110, 1.05)],
        efektler=[su_yok,
                  lambda o, t, cam: ef_etiket(o, t, W('su', 2) - .1, c[5] + .1, (470, 870), 'su yok', cam, KIRMIZI, 64)]))
    # 5) Su yerine özel bir sıvı: tambur sıvıyla dolar.
    t_dol = W('sıvıyla') - .35
    dol = lambda t: .62 * ease(min(1, max(0, (t - t_dol) / .9)))
    P.append(Plan(c[5], c[6], DUK, [(c[5], 470, 1150, 1.55), (c[6], 470, 1160, 1.65)],
        efektler=[lambda o, t, cam: tambur(o, t, c[5] - 1, c[6] + .3, cam, sivi=dol, islak=lambda t: min(1, dol(t) * 1.6)),
                  lambda o, t, cam: ef_etiket(o, t, W('sıvıyla') - .1, c[6] + .1, (470, 860), 'özel sıvı: çözücü', cam, (120, 90, 200), 54)]))
    # 6) Sıvı yağlı kiri çözer ama telin içine girmez.
    t_coz = W('çözüyor') - .2
    P.append(Plan(c[6], c[7], YUN, [(c[6], 640, 980, 1.05), (c[7], 640, 990, 1.1)],
        efektler=[lambda o, t, cam: tel(o, t, cam, sis=0, kir=1 - ease(min(1, max(0, (t - t_coz) / .5)))),
                  lambda o, t, cam: kir_ucar(o, t, t_coz, c[7] + .1, cam),
                  lambda o, t, cam: cozucu(o, t, c[6], c[7] + .1, cam, 88),
                  lambda o, t, cam: ef_etiket(o, t, W('yağlı') - .1, c[7] + .1, (640, 560), 'yağlı kir çözülür', cam, (140, 96, 50), 54),
                  lambda o, t, cam: ef_etiket(o, t, W('girmiyor') - .35, c[7] + .1, (640, 1400), 'tel şişmez', cam, YESIL, 60)]))
    # 7) Tıpkı oje: suyla çıkmaz, asetonla çıkar.
    t_ase = W('asetonla') - .1
    def oje(o, t, cam):
        parmak(o, t, cam, 400, 980, oje=1.0)
        u = ease(min(1, max(0, (t - t_ase - .25) / .6)))
        parmak(o, t, cam, 880, 980, oje=1 - u)
        v = ((t - c[7]) * 1.2) % 1
        if t < t_ase + .4: damla(o, cam, 400, 700 + 200 * v, 26, A=int(255 * (1 - v)))
        if t > t_ase:   # pamuk
            x = 880 + 70 * math.sin((t - t_ase) * 9)
            q = cam(np.array([(x, 880)], np.float32))[0]; kk = _sc(cam)
            for dx, dy in ((-30, 0), (30, 0), (0, -25), (0, 20)):
                cv2.circle(o, (int(q[0] + dx * kk), int(q[1] + dy * kk)), int(45 * kk), (255, 255, 255, 255), -1, cv2.LINE_AA)
    P.append(Plan(c[7], c[8], LAB, [(c[7], 640, 1100, 1.05), (c[8], 640, 1110, 1.1)],
        efektler=[oje,
                  lambda o, t, cam: ef_etiket(o, t, W('suyla', 2) - .1, c[8] + .1, (400, 640), 'su: çıkmaz', cam, MAVI, 54),
                  lambda o, t, cam: ef_etiket(o, t, t_ase, c[8] + .1, (880, 640), 'aseton: çıkar', cam, YESIL, 54)]))
    # 8) Makine sıvıyı sıkar, sıcak havayla kurutur.
    t_sik, t_sic = W('sıkıyor') - .3, W('sıcak') - .2
    sivi8 = lambda t: .62 * (1 - ease(min(1, max(0, (t - t_sik) / .8))))
    spin8 = lambda t: 1.0 if t_sik <= t < t_sic else .0
    sic8 = lambda t: ease(min(1, max(0, (t - t_sic) / .4)))
    isl8 = lambda t: 1 - ease(min(1, max(0, (t - t_sic) / 1.2)))
    P.append(Plan(c[8], c[9], DUK, [(c[8], 470, 1150, 1.6), (c[9], 470, 1170, 1.7)],
        efektler=[lambda o, t, cam: tambur(o, t, c[8] - 1, c[9] + .3, cam, sivi=sivi8, spin=spin8, sicak=sic8, islak=isl8),
                  lambda o, t, cam: ef_etiket(o, t, t_sik + .2, t_sic - .05, (470, 860), 'sıkma', cam, (120, 90, 200), 60),
                  lambda o, t, cam: ef_etiket(o, t, t_sic, c[9] + .1, (470, 860), 'sıcak hava', cam, TURUNCU, 60)]))
    # 9) Kirlenen sıvı damıtılıp süzülür, geri döner.
    YOL = [(870, 1500), (980, 1500), (980, 980), (980, 930), (1100, 930), (1148, 900), (1148, 690), (800, 690), (800, 760)]
    P.append(Plan(c[9], c[10], DUK, [(c[9], 960, 1120, 1.35), (c[10], 980, 1110, 1.42)],
        efektler=[lambda o, t, cam: ef_yol_akis(o, t, c[9], c[10] + .3, YOL, cam, n=9, hiz=.45, renk=(150, 110, 70), r=18),
                  lambda o, t, cam: ef_vurgu(o, t, W('damıtılıp') - .1, c[10] + .1, (1050, 760, 1245, 1430), cam),
                  lambda o, t, cam: ef_etiket(o, t, W('damıtılıp') - .1, c[10] + .1, (1148, 1250), 'damıtma', cam, TURUNCU, 50),
                  lambda o, t, cam: ef_etiket(o, t, W('süzülüyor') - .1, c[10] + .1, (980, 1460), 'süzgeç', cam, MAVI, 50)]))
    # 10) Döngü: kanca kadrajına dön.
    P.append(Plan(c[10], son, DUK, [(c[10], 470, 1150, 1.5), (son - .9, 470, 1050, 1.7), (son, 470, 1050, 1.7)],
        efektler=[lambda o, t, cam: tambur(o, t, c[10] - 1, son + .3, cam, sivi=.62),
                  lambda o, t, cam: ef_etiket(o, t, W('sudan') - .1, son, (470, 860), 'susuz yıkama', cam, (120, 90, 200), 58)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:11]]
    cues.append({'t': round(t_cek, 3), 'type': 'boom'})
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'kuru temizlemede kazak', 'dev': 'sırılsıklam', 'alt': 'peki neden çekmiyor?', 'until': 1.45, 'y': .15},
        'sarsinti': [(t_cek + .1, 8)],
        'kartlar': [(c[9] + .15, c[10] - .05, 'Kaynak: ABD Çevre Koruma Ajansı', 'Çözücü damıtılıp yeniden kullanılır', .47)],
        'altyazi_y': .71,
        'cues': cues,
    }
