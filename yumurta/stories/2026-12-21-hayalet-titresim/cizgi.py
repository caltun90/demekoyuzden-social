# Telefonun titrediğini neden titremediği hâlde hissedersin? Hayalet titreşim (21 Aralık 2026, 19:00) : çizgi stili, kalıp A.
# OpenAI görsel kredisi yok; kot cebi kodla (arkaplan_ciz.py -> arkaplan/kot-cep.png). Kadrodan: otobus-kis, sinir-yol,
# beyin-termostat, banyo, emre. Telefon, titreşim çizgileri, oran ızgarası, gösterge ibresi ve hayalet telefon kodla çizilir.
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_vurgu, _fade, ease
from yardimci import ef_etiket, ef_yol_akis

CEP, OTOBUS, SINIR, TERMO, BANYO = 'kot-cep.png', 'otobus-kis.png', 'sinir-yol.png', 'beyin-termostat.png', 'banyo.png'
KOYU, KIRMIZI, MAVI, SARI, TURUNCU, YESIL, MOR = (30, 22, 44), (226, 62, 52), (40, 120, 220), (255, 214, 64), (255, 140, 50), (60, 160, 90), (130, 90, 200)


def _sc(cam):
    q = cam(np.array([[0, 0], [100, 0]], np.float32)); return (q[1, 0] - q[0, 0]) / 100


def agiz_y(x):
    u = min(1, max(0, (x - 180) / 900)); return 640 + 120 * math.sin(u * math.pi) - 40 * u


def _rr(cx, cy, w, h, r, rot=0.0):
    pts = []
    for (ax, ay, a0) in [(w / 2 - r, -h / 2 + r, -90), (w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180)]:
        for a in np.linspace(a0, a0 + 90, 7): pts.append((ax + r * math.cos(math.radians(a)), ay + r * math.sin(math.radians(a))))
    c, s = math.cos(rot), math.sin(rot)
    return np.array([(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts], np.float32)


def telefon(o, cam, cx, cy, s=1.0, rot=0.0, A=255, ekran=(60, 72, 96), hayalet=False):
    k = _sc(cam)
    gov = cam(_rr(cx, cy, 340 * s, 680 * s, 50 * s, rot)).astype(np.int32)
    ekr = cam(_rr(cx, cy, 300 * s, 620 * s, 32 * s, rot)).astype(np.int32)
    if hayalet:
        cv2.fillPoly(o, [gov], (240, 246, 255, int(A * .45)), cv2.LINE_AA)
        cv2.polylines(o, [gov], True, (255, 255, 255, A), max(2, int(8 * k)), cv2.LINE_AA)
        for j in range(2):   # gözler (hayalet)
            q = cam(np.array([(cx - 60 + 120 * j, cy - 60)], np.float32))[0]
            cv2.ellipse(o, (int(q[0]), int(q[1])), (int(22 * k * s), int(34 * k * s)), 0, 0, 360, KOYU + (A,), -1, cv2.LINE_AA)
        return
    cv2.fillPoly(o, [gov], (34, 30, 44, A), cv2.LINE_AA)
    cv2.fillPoly(o, [ekr], ekran + (A,), cv2.LINE_AA)
    cv2.polylines(o, [gov], True, KOYU + (A,), max(2, int(7 * k)), cv2.LINE_AA)
    c, si = math.cos(rot), math.sin(rot)
    def W2(x, y): return cam(np.array([(cx + x * s * c - y * s * si, cy + x * s * si + y * s * c)], np.float32))[0].astype(int)
    # saat çubukları ve kamera deliği
    cv2.circle(o, tuple(W2(0, -290)), max(2, int(9 * k * s)), (20, 18, 26, A), -1, cv2.LINE_AA)
    for i, w in enumerate((150, 90)):
        p0, p1 = W2(-w / 2, -170 + i * 60), W2(w / 2, -170 + i * 60)
        cv2.line(o, tuple(p0), tuple(p1), (220, 230, 246, A), max(2, int((26 - 12 * i) * k * s)), cv2.LINE_AA)


def titresim(o, t, cam, cx, cy, s=1.0, A=255, kirmizi=False):
    k = _sc(cam); renk = KIRMIZI if kirmizi else SARI
    for side in (-1, 1):
        for j in range(3):
            ph = (t * 3 + j * .33) % 1
            x = cx + side * (200 * s + 40 * j * s)
            q = cam(np.array([(x, cy - 90 * s), (x + side * 18 * s, cy), (x, cy + 90 * s)], np.float32)).astype(np.int32)
            cv2.polylines(o, [q], False, KOYU + (int(A * (1 - ph * .5)),), max(3, int(16 * k)), cv2.LINE_AA)
            cv2.polylines(o, [q], False, renk + (int(A * (1 - ph * .5)),), max(2, int(9 * k)), cv2.LINE_AA)


def cepte_telefon(o, t, cam, cx=640, cy=760, rot=0.0, A=255, titre=0.0, ekran=(60, 72, 96)):
    """Cepten yarısı çıkan telefon: cep ağzının altında kalan kısım saydam (röntgen gibi)."""
    if titre > 0:
        cx += math.sin(t * 70) * 9 * titre; rot += math.sin(t * 55) * .03 * titre
    tmp = np.zeros_like(o)
    telefon(tmp, cam, cx, cy, 1.0, rot, 255, ekran)
    xs = np.linspace(170, 1090, 40)
    ust = [(x, agiz_y(x)) for x in xs] + [(1090, -400), (170, -400)]
    m = np.zeros(o.shape[:2], np.uint8)
    cv2.fillPoly(m, [cam(np.array(ust, np.float32)).astype(np.int32)], 255, cv2.LINE_AA)
    al = tmp[:, :, 3].astype(np.float32) * (m / 255 + (1 - m / 255) * .28) * A / 255
    al = al.astype(np.uint8); mm = al > 0
    o[mm, :3] = tmp[mm, :3]; o[mm, 3] = np.maximum(o[mm, 3], al[mm])
    if titre > 0: titresim(o, t, cam, cx, cy - 200, .9, int(A * min(1, titre)))


def izgara(o, t, cam, t0, t1, n_on, t_say):
    """10x10 küçük kişi/telefon ızgarası; t_say'dan sonra n_on tanesi sırayla kırmızılaşır."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    k = _sc(cam); A = int(255 * a)
    say = int(n_on * ease(min(1, max(0, (t - t_say) / 1.1)))) if t >= t_say else 0
    for i in range(100):
        r, c = divmod(i, 10)
        x, y = 388 + c * 56, 250 + r * 68
        q = cam(_rr(x, y, 36, 54, 8)).astype(np.int32)
        on = i < say
        cv2.fillPoly(o, [q], ((236, 80, 70) if on else (232, 236, 244)) + (A,), cv2.LINE_AA)
        cv2.polylines(o, [q], True, KOYU + (A,), max(2, int(4 * k)), cv2.LINE_AA)
    return say


def gosterge(o, t, cam, t0, t1, t_kir):
    """Termostat göstergesinin yüzünü kapatır, ibre maviden kırmızıya döner."""
    a = _fade(t, t0, t1, .1)
    if a <= 0: return
    k = _sc(cam); A = int(255 * a)
    C = (1080, 640); R = 236
    q = cam(np.array([C], np.float32))[0].astype(int)
    cv2.circle(o, tuple(q), int(R * k), (250, 236, 206, A), -1, cv2.LINE_AA)
    cv2.ellipse(o, tuple(q), (int((R - 30) * k), int((R - 30) * k)), 0, 180, 270, (40, 110, 200, A), max(3, int(40 * k)), cv2.LINE_AA)
    cv2.ellipse(o, tuple(q), (int((R - 30) * k), int((R - 30) * k)), 0, 270, 360, (226, 50, 40, A), max(3, int(40 * k)), cv2.LINE_AA)
    u = ease(min(1, max(0, (t - t_kir) / .5)))
    ang = math.radians(-160 + 135 * u + 4 * math.sin(t * 9) * (1 - u))
    tip = cam(np.array([(C[0] + 165 * math.cos(ang), C[1] + 165 * math.sin(ang))], np.float32))[0].astype(int)
    cv2.line(o, tuple(q), tuple(tip), KOYU + (A,), max(3, int(16 * k)), cv2.LINE_AA)
    cv2.circle(o, tuple(q), int(26 * k), (230, 170, 50, A), -1, cv2.LINE_AA)
    cv2.circle(o, tuple(q), int(26 * k), KOYU + (A,), max(2, int(5 * k)), cv2.LINE_AA)


def sesler(o, t, cam, t0, t1, mer):
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    k = _sc(cam); q = cam(np.array([mer], np.float32))[0]
    for j in range(3):
        u = ((t - t0) * .9 + j / 3) % 1
        r = int((60 + 220 * u) * k)
        cv2.ellipse(o, (int(q[0]), int(q[1])), (r, r), 0, -60, 60, (255, 214, 64, int(255 * a * (1 - u))), max(3, int(12 * k)), cv2.LINE_AA)
        cv2.ellipse(o, (int(q[0]), int(q[1])), (r, r), 0, 120, 240, (255, 214, 64, int(255 * a * (1 - u))), max(3, int(12 * k)), cv2.LINE_AA)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    P = []
    HOOK = [(0, 640, 980, 1.25), (1.0, 640, 960, 1.32), (c[1], 640, 950, 1.36)]
    # 0) KANCA: cepten çıkan telefon titriyor.
    P.append(Plan(c[0], c[1], CEP, HOOK, efektler=[lambda o, t, cam: cepte_telefon(o, t, cam, titre=1.0)]))
    # 1) Çıkarıp bakıyorsun: telefon cepten yukarı çıkar, ekran yanar, bildirim yok.
    t_cik = W('çıkarıp') - .1
    def cikar(o, t, cam):
        u = ease(min(1, max(0, (t - t_cik) / .6)))
        yan = (90, 150, 210) if t > W('bakıyorsun') else (60, 72, 96)
        cepte_telefon(o, t, cam, cy=760 - 380 * u, ekran=yan)
    P.append(Plan(c[1], c[2], CEP, [(c[1], 640, 800, 1.2), (c[2], 640, 640, 1.25)],
        efektler=[cikar, lambda o, t, cam: ef_etiket(o, t, W('bildirim') - .1, c[2] + .1, (640, 330), '0 bildirim', cam, KOYU, 66)]))
    # 2) Sağlık çalışanlarının yüzde 68'i (ızgara).
    P.append(Plan(c[2], c[3], CEP, [(c[2], 640, 1050, 1.0), (c[3], 640, 1050, 1.04)], bulanik=10, karart=.15,
        efektler=[lambda o, t, cam: izgara(o, t, cam, c[2], c[3] + .1, 68, W('yüzde') - .1),
                  lambda o, t, cam: ef_etiket(o, t, W('altmış') - .1, c[3] + .1, (640, 1230), '%68 sağlık çalışanı', cam, KIRMIZI, 70)]))
    # 3) Üniversite öğrencilerinde yüzde 89.
    P.append(Plan(c[3], c[4], CEP, [(c[3], 640, 1050, 1.04), (c[4], 640, 1050, 1.08)], bulanik=10, karart=.15,
        efektler=[lambda o, t, cam: izgara(o, t, cam, c[3] - 1, c[4] + .1, 89, W('seksen') - 1.2),
                  lambda o, t, cam: ef_etiket(o, t, W('seksen') - .1, c[4] + .1, (640, 1230), '%89 üniversite öğrencisi', cam, KIRMIZI, 64)]))
    # 4) Peki neden? Emre otobüste, şaşkın.
    P.append(Plan(c[4], c[5], OTOBUS, [(c[4], 1440, 1250, 1.2), (c[5], 1440, 1240, 1.28)],
        karakterler=[K('emre', 'saskin', 1440, 1900, 1050, hareket='nefes')],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('titremeyen') - .1, c[5] + .1, (1440, 560), 'titremedi ki?', cam, MOR, 62)]))
    # 5) Beyin cepten gelen her hissi tartar: sinyaller elden beyne akar, kamera eşlik eder.
    YOL = [(330, 1050), (560, 1350), (800, 1520), (1380, 1580), (1800, 1350), (2100, 1200), (2280, 1150), (2280, 800), (2150, 560)]
    P.append(Plan(c[5], c[6], SINIR, [(c[5], 900, 1200, 1.0), (c[6] - .3, 2000, 900, 1.0), (c[6], 2050, 880, 1.02)],
        efektler=[lambda o, t, cam: ef_yol_akis(o, t, c[5], c[6] + .3, YOL, cam, n=8, hiz=.6, renk=SARI, r=22),
                  lambda o, t, cam: ef_etiket(o, t, W('tartıyor') - .3, c[6] + .1, (2150, 150), 'his mi, telefon mu?', cam, KOYU, 58)]))
    # 6) Kumaş sürtünmesi, kas seğirmesi: cepte küçük hisler.
    def hisler(o, t, cam):
        cepte_telefon(o, t, cam, cy=900)
        kk = _sc(cam)
        if t > W('sürtünmesi') - .2:
            for j in range(3):
                ph = t * 4 + j
                pts = [(300 + v * 680, 1250 + j * 70 + 16 * math.sin(v * 14 + ph)) for v in np.linspace(0, 1, 30)]
                cv2.polylines(o, [cam(np.array(pts, np.float32)).astype(np.int32)], False, (230, 240, 255, 220), max(2, int(8 * kk)), cv2.LINE_AA)
        if t > W('seğirmesi') - .2:
            q = cam(np.array([(880, 1500)], np.float32))[0]
            for a in range(0, 360, 45):
                r0, r1 = 30 + 20 * abs(math.sin(t * 12)), 90 + 20 * abs(math.sin(t * 12))
                p0 = (int(q[0] + r0 * kk * math.cos(math.radians(a))), int(q[1] + r0 * kk * math.sin(math.radians(a))))
                p1 = (int(q[0] + r1 * kk * math.cos(math.radians(a))), int(q[1] + r1 * kk * math.sin(math.radians(a))))
                cv2.line(o, p0, p1, SARI + (255,), max(3, int(12 * kk)), cv2.LINE_AA)
    P.append(Plan(c[6], c[7], CEP, [(c[6], 640, 1150, 1.05), (c[7], 640, 1170, 1.1)],
        efektler=[hisler,
                  lambda o, t, cam: ef_etiket(o, t, W('sürtünmesi') - .1, c[7] + .1, (640, 1150), 'kumaş sürtünmesi', cam, MAVI, 54),
                  lambda o, t, cam: ef_etiket(o, t, W('seğirmesi') - .1, c[7] + .1, (880, 1660), 'kas seğirmesi', cam, TURUNCU, 54)]))
    # 7) Kaçırmamak için şüpheli his = titreşim: gösterge kırmızıya döner.
    t_kir = W('titreşim') - .3
    P.append(Plan(c[7], c[8], TERMO, [(c[7], 1080, 720, 1.25), (c[8], 1080, 700, 1.35)],
        efektler=[lambda o, t, cam: gosterge(o, t, cam, c[7] - 1, c[8] + .3, t_kir),
                  lambda o, t, cam: ef_etiket(o, t, W('şüpheli') - .1, t_kir + .1, (1080, 330), 'şüpheli his', cam, MAVI, 60),
                  lambda o, t, cam: ef_etiket(o, t, t_kir + .2, c[8] + .1, (1080, 330), 'TİTREŞİM!', cam, KIRMIZI, 72)]))
    # 8) Tıpkı duşta her sesi zil sanmak: Emre havluyla, sesler.
    P.append(Plan(c[8], c[9], BANYO, [(c[8], 640, 1150, 1.15), (c[9], 640, 1140, 1.22)],
        karakterler=[K('emre', 'havlu', 500, 1880, 1050, hareket='nefes')],
        efektler=[lambda o, t, cam: sesler(o, t, cam, W('sesi') - .2, c[9] + .2, (980, 900)),
                  lambda o, t, cam: ef_etiket(o, t, W('zil') - .1, c[9] + .1, (980, 640), 'zil mi?', cam, MOR, 64)]))
    # 9) Hayalet titreşim: cepten hayalet telefon süzülür.
    t_hay = W('hayalet') - .2
    def hayalet(o, t, cam):
        if t < t_hay: return
        u = ease(min(1, (t - t_hay) / .8))
        telefon(o, cam, 640 + 40 * math.sin(t * 2.5), 760 - 300 * u, .8, .08 * math.sin(t * 3), int(255 * u), hayalet=True)
    P.append(Plan(c[9], c[10], CEP, [(c[9], 640, 900, 1.15), (c[10], 640, 860, 1.2)],
        efektler=[hayalet,
                  lambda o, t, cam: ef_etiket(o, t, W('hayalet') - .1, c[10] + .1, (640, 960), 'hayalet titreşim', cam, MOR, 62)]))
    # 10) Döngü: kanca kadrajına dön, telefon yine cepte.
    P.append(Plan(c[10], son, CEP, [(c[10], 640, 1050, 1.15), (son - .9, 640, 980, 1.25), (son, 640, 980, 1.25)],
        efektler=[lambda o, t, cam: cepte_telefon(o, t, cam, titre=0.0),
                  lambda o, t, cam: ef_etiket(o, t, W('beklentinde') - .1, son, (640, 1090), 'beklenti', cam, MOR, 64)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:11]]
    cues.append({'t': round(t_kir + .2, 3), 'type': 'boom'})
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'telefon cebinde', 'dev': 'titredi', 'alt': 'mi, emin misin?', 'until': 1.2, 'y': .52},
        'altyazi_gizle': [(0, 1.6)],
        'sarsinti': [(t_kir + .25, 7)],
        'kartlar': [(c[2] + .15, c[3] - .05, 'Kaynak: Rothberg ve ark. 2010, BMJ', 'Baystate Tıp Merkezi anketi', .47),
                    (c[3] + .15, c[4] - .05, 'Kaynak: Drouin ve ark. 2012', 'Computers in Human Behavior, 290 öğrenci', .47)],
        'altyazi_y': .71,
        'cues': cues,
    }
