# Bir noktaya uzun bakınca kenardaki şeyler neden kaybolur? Troxler etkisi (16 Aralık 2026, 19:00) : çizgi stili, kalıp A.
# İzleyici deneyi videonun içinde yapar: ilk 8 sn kamera durur, ekran değişmez (deney bozulmasın diye kaydırma yok).
# Deney görseli kodla üretildi (arkaplan/troxler-lekeler.png); diğer mekânlar kadrodan: goz-retina, oturma-odasi, lab-masa.
# OpenAI görsel kredisi bittiği için yeni ChatGPT görseli yok.
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, _fade, ease, keyed
from yardimci import ef_etiket

LEKE = 'troxler-lekeler.png'
NOKTA = (540, 980)
KOYU, KIRMIZI, YESIL, MAVI, SARI = (30, 22, 44), (226, 62, 52), (46, 160, 92), (40, 120, 220), (255, 214, 64)
KREM = (236, 230, 220)


def ef_kenar_sil(o, t, t0, t1, cam, guc_t):
    """Çizim: kenarlardan merkeze doğru krem renkle silinme (yalnızca anlatım planında, deneyde değil)."""
    if not (t0 <= t <= t1): return
    g = guc_t(t)
    if g <= 0: return
    H, W = o.shape[:2]
    q = cam(np.array([NOKTA], np.float32))[0]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - q[0]) / (W * .5)) ** 2 + ((yy - q[1]) / (H * .5)) ** 2)
    a = np.clip((d - (1.35 - g * 1.0)) / .25, 0, 1) * g
    a[np.sqrt((xx - q[0]) ** 2 + (yy - q[1]) ** 2) < 40] = 0
    o[..., :3] = KREM; o[..., 3] = (a * 255).astype(np.uint8)


def ef_goz_kirp(o, t, at, cam, d=.32):
    """Göz kapağı: üstten ve alttan kapanıp açılan koyu perde."""
    u = (t - at) / d
    if not (0 <= u <= 1): return
    k = math.sin(math.pi * u)
    H, W = o.shape[:2]
    h = int(H / 2 * k)
    o[:h] = (20, 14, 30, 255); o[H - h:] = (20, 14, 30, 255)


def ef_sicrama(o, t, t0, t1, cam, dur_t):
    """Mikro sıçramalar: noktanın çevresinde küçük zıplayan halka ve iz."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    A = int(255 * a)
    j = 0 if t > dur_t else 1
    ph = int(t * 2.2)
    dx = j * (18 * math.sin(ph * 2.3)); dy = j * (14 * math.cos(ph * 1.7))
    q = cam(np.array([(NOKTA[0] + dx, NOKTA[1] + dy)], np.float32))[0].astype(int)
    cv2.circle(o, tuple(q), 46, (20, 14, 30, A), 10, cv2.LINE_AA)
    cv2.circle(o, tuple(q), 46, SARI + (A,), 5, cv2.LINE_AA)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    DENEY = [(0, 540, 980, 1.14), (.8, 540, 980, 1.0), (c[3], 540, 980, 1.0)]
    P = []
    # 0-2) KANCA + DENEY: ortadaki noktaya bak. Kamera ilk 0,8 sn içeri iner, sonra hiç kıpırdamaz.
    P.append(Plan(c[0], c[3], LEKE, DENEY,
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('beynin') - .1, c[3] + .1, (540, 1160), 'silen: beynin', cam, KOYU, 46)]))
    # 3) Göz hücreleri değişmeyeni haber vermeyi bırakır: retinadaki koniler.
    P.append(Plan(c[3], c[4], 'goz-retina.png', [(c[3], 2150, 800, 1.25), (c[4], 2240, 780, 1.4)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('hücreler') - .05, c[4] + .1, (2240, 380), 'göz hücreleri', cam, KOYU, 54),
                  lambda o, t, cam: ef_etiket(o, t, W('değişmeyen') - .1, c[4] + .1, (2240, 1260), 'değişmiyor = haber yok', cam, KIRMIZI, 50)]))
    # 4) Tıpkı üstündeki tişörtü hissetmemen gibi.
    P.append(Plan(c[4], c[5], 'oturma-odasi.png', [(c[4], 640, 1150, 1.25), (c[5], 640, 1120, 1.35)],
        karakterler=[K('emre', 'dur', 640, 1700, 1050, hareket='nefes')],
        efektler=[lambda o, t, cam: ef_ok(o, t, W('tişörtü') - .1, c[5] + .1, (380, 820), (560, 1000), cam=cam, renk=SARI, kalin=14),
                  lambda o, t, cam: ef_etiket(o, t, W('hissetmemen') - .1, c[5] + .1, (420, 740), 'hissetmiyorsun', cam, KOYU, 50)]))
    # 5) Gözün saniyede bir iki kez minik sıçramalar yapar: noktanın çevresinde zıplayan halka.
    t_kil = W('kilitlenince') - .05
    P.append(Plan(c[5], c[6], LEKE, [(c[5], 540, 980, 1.3), (c[6], 540, 980, 1.45)],
        efektler=[lambda o, t, cam: ef_sicrama(o, t, W('minik') - .2, c[6] + .1, cam, 1e9),
                  lambda o, t, cam: ef_etiket(o, t, W('sıçramalar') - .1, c[6] + .1, (540, 760), 'saniyede 1-2 sıçrama', cam, KOYU, 46)]))
    # 6) Sıçramalar görüntüyü tazeler; kilitlenince azalır: halka durur.
    P.append(Plan(c[6], c[7], LEKE, [(c[6], 540, 980, 1.45), (c[7], 540, 980, 1.55)],
        efektler=[lambda o, t, cam: ef_sicrama(o, t, c[6], c[7] + .1, cam, t_kil),
                  lambda o, t, cam: ef_etiket(o, t, W('tazeler') - .1, t_kil, (540, 790), 'görüntü tazelenir', cam, YESIL, 46),
                  lambda o, t, cam: ef_etiket(o, t, t_kil, c[7] + .1, (540, 790), 'kilitlenince: azalır', cam, KIRMIZI, 46)]))
    # 7) En önce kenardaki bulanık şeyler silinir: çizimle kenardan içeri silinme (anlatım).
    t7 = W('silinir') - .4
    P.append(Plan(c[7], c[8], LEKE, [(c[7], 540, 980, 1.0), (c[8], 540, 980, 1.0)],
        efektler=[lambda o, t, cam: ef_kenar_sil(o, t, c[7], c[8] + .1, cam, lambda t: ease((t - c[7] - .2) / max(t7 - c[7] + .6, .5)) * .85),
                  lambda o, t, cam: ef_etiket(o, t, W('kenardaki') - .1, c[8] + .1, (540, 1160), 'önce kenarlar', cam, KOYU, 50)]))
    # 8) 1804'te İsviçreli bir hekim, Troxler fark etti: kaynak kartı.
    P.append(Plan(c[8], c[9], 'lab-masa.png', [(c[8], 640, 1000, 1.15), (c[9], 640, 980, 1.25)]))
    # 9) Şimdi gözünü kırp, lekeler geri geldi: göz kapağı kapanıp açılır.
    t_kirp = W('kırp') - .05
    P.append(Plan(c[9], c[10], LEKE, [(c[9], 540, 980, 1.0), (c[10], 540, 980, 1.0)],
        efektler=[lambda o, t, cam: ef_goz_kirp(o, t, t_kirp, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('geri') - .1, c[10] + .1, (540, 1160), 'geri geldi', cam, YESIL, 50)]))
    # 10) Döngü: kancadaki kadraj, yine ortadaki noktaya bak.
    P.append(Plan(c[10], son, LEKE, [(c[10], 540, 980, 1.14), (c[10] + .8, 540, 980, 1.0), (son, 540, 980, 1.0)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in (c[3], c[4], c[5], c[7], c[8], c[9], c[10])]
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'ortadaki', 'dev': 'noktaya', 'alt': 'bak, gözünü kırpma', 'until': 1.45, 'y': .15},
        'sarsinti': [],
        'kartlar': [(W('1804\'te') - .1 if False else c[8] + .1, c[9] - .05, 'Ignaz Troxler, 1804', 'İsviçreli hekim, görme üzerine', .48)],
        'altyazi_y': .71,
        'cues': cues,
    }
