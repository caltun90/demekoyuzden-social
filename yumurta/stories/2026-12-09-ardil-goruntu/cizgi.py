# Bir renge bakıp beyaza bakınca neden başka renk görürsün? (9 Aralık 2026, 19:00) : çizgi stili, kalıp A (izleyici dener).
# İzleyici video boyunca ters renkli (turkuaz) çileğin ortasındaki noktaya bakar, "beyaza bak" anında ekran beyaza döner
# ve gözünde kırmızı çilek görür. Bakış sırasında kamera ve görüntü KIPIRDAMAZ (deney bozulmasın).
# Görseller: arkaplan/cilek.png (gorsel/istek/10-ardil.json), cilek-ters.png ve beyaz.png kodla üretildi
# (renk tersine çevrildi, yapraklar mordan pembeye kaydırıldı), goz-koni.png.
import math
import numpy as np, cv2
from motor import Plan, ef_vurgu, etiket_img, over_paste, _fade, ease

TERS, BEYAZ, CILEK, GOZ = 'cilek-ters.png', 'beyaz.png', 'cilek.png', 'goz-koni.png'
NOKTA = (640, 1060)
KAM = [(0, 640, 960, 1.0)]
KIRMIZI_K, YESIL_K, MAVI_K = (270, 1100, 520, 1460), (525, 1100, 785, 1460), (790, 1100, 1045, 1460)
YAPRAK = (130, 330, 1150, 760)
KIRMIZI, YESIL, KOYU = (226, 62, 52), (46, 160, 92), (30, 22, 44)


def ef_etiket(o, t, t0, t1, xy, yazi, cam, zemin=KOYU, size=60):
    a = _fade(t, t0, t1, .18)
    if a <= 0: return
    q = cam(np.array([xy], np.float32))[0]
    img = etiket_img(yazi, size, (255, 255, 255), zemin)
    k = 1 + .18 * (1 - ease((t - t0) / .2))
    if k > 1.005: img = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR)
    over_paste(o, img, q[0], q[1], a)


def ef_nokta(o, t, t0, t1, cam, sayac=None):
    """Bakılacak siyah-beyaz nokta; sayac=(ta, tb) verilirse çevresinde dolan halka."""
    if not (t0 <= t <= t1): return
    q = cam(np.array([NOKTA], np.float32))[0]; c = (int(q[0]), int(q[1]))
    cv2.circle(o, c, 26, (255, 255, 255, 255), -1, cv2.LINE_AA)
    cv2.circle(o, c, 17, (10, 10, 10, 255), -1, cv2.LINE_AA)
    if sayac:
        u = min(1, max(0, (t - sayac[0]) / (sayac[1] - sayac[0])))
        cv2.ellipse(o, c, (58, 58), -90, 0, 360, (255, 255, 255, 70), 6, cv2.LINE_AA)
        if u > 0: cv2.ellipse(o, c, (58, 58), -90, 0, 360 * u, (255, 255, 255, 230), 8, cv2.LINE_AA)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    tb = W('beyaza') - .05                # ekranın beyaza döndüğü an
    P = []

    # 0-6) KANCA ve BAKIŞ: ters renkli çilek, ortada nokta ve dolan halka. Kamera sabit, kesme yok.
    P.append(Plan(0, tb, TERS, KAM,
        efektler=[lambda o, t, cam: ef_nokta(o, t, 0, tb, cam, sayac=(0, tb))]))

    # 6-7) Beyaz ekran: aynı yerde küçük nokta, izleyici ardıl görüntüyü görür. Yazı yok.
    P.append(Plan(tb, c[8], BEYAZ, KAM,
        efektler=[lambda o, t, cam: ef_nokta(o, t, tb, c[8], cam)]))

    # 8) Beynin bu farkı ters renk olarak görür: retinadaki koniler; turkuaza çalışan yeşil ve mavi koniler yorgun,
    #    kırmızı koniler dinlenmiş.
    P.append(Plan(c[8], c[9], GOZ, [(c[8], 660, 1180, 1.1), (c[9], 660, 1200, 1.15)],
        efektler=[lambda o, t, cam: ef_vurgu(o, t, c[8], c[9] + .1, KIRMIZI_K, cam, YESIL),
                  lambda o, t, cam: ef_vurgu(o, t, c[8] + .15, c[9] + .1, (525, 1100, 1045, 1460), cam, KIRMIZI),
                  lambda o, t, cam: ef_etiket(o, t, c[8] + .1, c[9] + .1, (395, 1030), 'dinlenmiş', cam, YESIL, 52),
                  lambda o, t, cam: ef_etiket(o, t, c[8] + .25, c[9] + .1, (785, 1030), 'yorgun', cam, KIRMIZI, 52)]))

    # 9) Turkuaz yerine kırmızı, pembe yerine yeşil: ters çilek, "kırmızı"da gerçek çilek.
    tk = W('kırmızı') - .05
    P.append(Plan(c[9], tk, TERS, [(c[9], 640, 960, 1.0), (tk, 640, 960, 1.02)]))
    P.append(Plan(tk, c[10], CILEK, [(tk, 640, 960, 1.02), (c[10], 640, 960, 1.06)],
        efektler=[lambda o, t, cam: ef_vurgu(o, t, W('yeşil') - .1, c[10] + .1, YAPRAK, cam, YESIL)]))

    # 10) Buna ardıl görüntü denir, birkaç saniyede kaybolur.
    P.append(Plan(c[10], c[11], CILEK, [(c[10], 640, 960, 1.06), (c[11], 640, 980, 1.1)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('ardıl') - .1, c[11] + .1, (640, 220), 'ardıl görüntü', cam, KOYU, 66)]))

    # 11) Döngü: kancadaki ters çilek ve nokta. Kırmızı çilek ekranda hiç olmadı, gözündeydi.
    P.append(Plan(c[11], son, TERS, KAM,
        efektler=[lambda o, t, cam: ef_nokta(o, t, c[11], son + 1, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('gözündeydi') - .1, son + 1, (640, 230), 'gözündeydi', cam, KIRMIZI, 66)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in (tb, c[8], tk, c[11])]
    cues += [{'t': round(tb + .02, 3), 'type': 'boom'}]
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'noktaya bak', 'dev': 'çilek', 'alt': 'neden kırmızıya dönüyor?', 'until': 1.6, 'y': .15},
        'sarsinti': [],
        'kartlar': [(W('denir') - .1, c[11] - .05, 'Emory Üniv. ve All About Vision', 'yorulan koniler ters rengi gösterir', .56)],
        'altyazi_y': .71,
        'cues': cues,
    }
