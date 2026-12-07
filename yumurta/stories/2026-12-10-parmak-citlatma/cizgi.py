# Parmağını çıtlatınca çıkan ses ne? (10 Aralık 2026, 19:00) : çizgi stili, kalıp A (izleyici dener), ANALIZ.md DEVAM kararı.
# Görseller: arkaplan/eklem-kesit.png, karakter/emre/citlat.png (gorsel/istek/11-kopru-parmak.json); arkaplan/eklem-mr.png
# eklem kesitinin gri tonlu (MR görünümlü) kopyası, kodla üretildi; oturma-odasi.png yeniden kullanıldı.
# Eklemde açılan boşluk kodla çizilir (koyu elips). Gerçek kişi ve gerçek MR görüntüsü kullanılmadı.
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, etiket_img, over_paste, _fade, ease

EKLEM, MR, ODA = 'eklem-kesit.png', 'eklem-mr.png', 'oturma-odasi.png'
ARA = (763, 989)                          # iki kemiğin arası (eklem boşluğu)
SIVI = (650, 750, 870, 1230)
SOL_KEMIK, SAG_KEMIK = (560, 989), (980, 989)
KIRMIZI, YESIL, SARI, KOYU = (226, 62, 52), (46, 160, 92), (255, 214, 64), (30, 22, 44)


def ef_etiket(o, t, t0, t1, xy, yazi, cam, zemin=KOYU, size=60):
    a = _fade(t, t0, t1, .18)
    if a <= 0: return
    q = cam(np.array([xy], np.float32))[0]
    img = etiket_img(yazi, size, (255, 255, 255), zemin)
    k = 1 + .18 * (1 - ease((t - t0) / .2))
    if k > 1.005: img = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR)
    over_paste(o, img, q[0], q[1], a)


def ef_bosluk(o, t, t0, t1, cam, kuculme=None, renk=(14, 18, 40)):
    """Eklemde aniden açılan gaz boşluğu: t0'da 0,15 sn'de büyür; kuculme=(ta, tb) verilirse yavaşça küçülür."""
    if not (t0 <= t <= t1 + .2): return
    g = ease(min(1, (t - t0) / .15))
    if kuculme and t > kuculme[0]:
        g *= max(.15, 1 - (t - kuculme[0]) / (kuculme[1] - kuculme[0]) * .85)
    a = 1 if t <= t1 else 1 - (t - t1) / .2
    q = cam(np.array([ARA, (ARA[0] + 100, ARA[1])], np.float32))
    s = np.linalg.norm(q[1] - q[0]) / 100
    c = (int(q[0][0]), int(q[0][1])); ax = (max(1, int(55 * g * s)), max(1, int(105 * g * s)))
    A = int(255 * a)
    cv2.ellipse(o, c, (ax[0] + 6, ax[1] + 6), 0, 0, 360, (255, 255, 255, int(A * .8)), -1, cv2.LINE_AA)
    cv2.ellipse(o, c, ax, 0, 0, 360, renk + (A,), -1, cv2.LINE_AA)


def ef_cit(o, t, at, cam):
    """Çıt anında boşluğun çevresinde kısa süreli patlama çizgileri."""
    u = (t - at) / .35
    if not (0 <= u <= 1): return
    q = cam(np.array([ARA, (ARA[0] + 100, ARA[1])], np.float32)); s = np.linalg.norm(q[1] - q[0]) / 100
    c = q[0]; A = int(255 * (1 - u))
    for i in range(10):
        ang = i * math.pi / 5
        r0, r1 = (130 + 60 * u) * s, (190 + 110 * u) * s
        p0 = (int(c[0] + math.cos(ang) * r0), int(c[1] + math.sin(ang) * r0))
        p1 = (int(c[0] + math.cos(ang) * r1), int(c[1] + math.sin(ang) * r1))
        cv2.line(o, p0, p1, (20, 14, 30, A), 18, cv2.LINE_AA)
        cv2.line(o, p0, p1, SARI + (A,), 10, cv2.LINE_AA)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    P = []

    # 0) KANCA: eklem kesiti, "çıtlat" kelimesinde boşluk açılır ve çıt patlaması. Kapak üstte (lacivert zemin).
    t0 = W('çıtlat') + .15
    P.append(Plan(c[0], c[1], EKLEM, [(0, 760, 1000, 1.15), (c[1], 760, 990, 1.3)],
        efektler=[lambda o, t, cam: ef_bosluk(o, t, t0, c[1] + .05, cam),
                  lambda o, t, cam: ef_cit(o, t, t0, cam),
                  lambda o, t, cam: ef_etiket(o, t, t0, c[1] + .1, (760, 1530), 'çıt!', cam, KIRMIZI, 80)]))

    # 1) İkinci seferde ses çıkmıyor: Emre ikinci kez dener, olmuyor (komik an).
    P.append(Plan(c[1], c[2], ODA, [(c[1], 640, 900, 1.45), (c[2], 650, 860, 1.6)],
        karakterler=[K('emre', [(c[1], 'citlat'), (W('çıkmıyor'), 'saskin')], 640, 1790, 1400,
                       hareket=[(c[1], 'titre'), (W('çıkmıyor'), 'nefes')])],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('çıkmıyor') - .05, c[2] + .1, (650, 1180), '... sessiz', cam, KOYU, 58)]))

    # 2) Çoğu kişi sesin kemiklerden geldiğini sanır.
    P.append(Plan(c[2], c[3], EKLEM, [(c[2], 760, 990, 1.1), (c[3], 760, 990, 1.25)],
        efektler=[lambda o, t, cam: ef_vurgu(o, t, W('kemiklerden') - .1, c[3] + .1, (300, 760, 690, 1230), cam, KIRMIZI),
                  lambda o, t, cam: ef_vurgu(o, t, W('kemiklerden') - .1, c[3] + .1, (840, 760, 1240, 1230), cam, KIRMIZI),
                  lambda o, t, cam: ef_etiket(o, t, W('kemiklerden') - .05, c[3] + .1, (760, 640), 'kemikler mi?', cam, KIRMIZI, 60)]))

    # 3) Ama kemikler birbirine hiç çarpmaz: aradaki boşluğa yakınlaşma.
    P.append(Plan(c[3], c[4], EKLEM, [(c[3], 760, 990, 1.25), (c[4], 763, 990, 1.9)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('çarpmaz') - .1, c[4] + .1, (763, 1340), 'çarpmıyorlar', cam, YESIL, 54)]))

    # 4) Eklemin içi kaygan bir sıvıyla dolu: sıvı vurgusu.
    P.append(Plan(c[4], c[5], EKLEM, [(c[4], 763, 990, 1.6), (c[5], 763, 990, 1.4)],
        efektler=[lambda o, t, cam: ef_vurgu(o, t, W('sıvıyla') - .1, c[5] + .1, SIVI, cam, SARI),
                  lambda o, t, cam: ef_etiket(o, t, W('sıvıyla') - .05, c[5] + .1, (763, 660), 'eklem sıvısı', cam, KOYU, 56)]))

    # 5) Parmağı çekince kemikler ayrılır, basınç düşer: iki yöne çekme okları.
    P.append(Plan(c[5], c[6], EKLEM, [(c[5], 763, 990, 1.3), (c[6], 763, 990, 1.2)],
        efektler=[lambda o, t, cam: ef_ok(o, t, W('çekince') - .1, c[6] + .1, (520, 620), (300, 620), cam=cam, renk=SARI, kalin=22),
                  lambda o, t, cam: ef_ok(o, t, W('çekince') - .1, c[6] + .1, (1000, 620), (1220, 620), cam=cam, renk=SARI, kalin=22),
                  lambda o, t, cam: ef_etiket(o, t, W('basıncı') - .1, c[6] + .1, (763, 1500), 'basınç düşer', cam, KOYU, 56)]))

    # 6) Çözünmüş gaz bir anda boşluk açar: çıt sesi.
    tb = W('boşluk') - .05
    P.append(Plan(c[6], c[7], EKLEM, [(c[6], 763, 990, 1.2), (tb, 763, 990, 1.5), (c[7], 763, 990, 1.6)],
        efektler=[lambda o, t, cam: ef_bosluk(o, t, tb, c[7] + .1, cam),
                  lambda o, t, cam: ef_cit(o, t, tb, cam),
                  lambda o, t, cam: ef_etiket(o, t, tb + .1, c[7] + .1, (763, 640), 'gaz boşluğu', cam, KOYU, 56)]))

    # 7) 2015'te bir ekip parmağı MR'da filme aldı: gri tonlu MR görünümü.
    P.append(Plan(c[7], c[8], MR, [(c[7], 760, 990, 1.05), (c[8], 763, 990, 1.3)]))

    # 8) Boşluk ses çıktığı anda oluştu ve sonra da kaldı.
    tm = W('oluştu') - .1
    P.append(Plan(c[8], c[9], MR, [(c[8], 763, 990, 1.3), (c[9], 763, 990, 1.5)],
        efektler=[lambda o, t, cam: ef_bosluk(o, t, tm, c[9] + .1, cam, renk=(5, 5, 5)),
                  lambda o, t, cam: ef_etiket(o, t, W('kaldı') - .1, c[9] + .1, (763, 640), 'boşluk kaldı', cam, KOYU, 56)]))

    # 9) İkinci kez çıtlatamaman bundan: gazın sıvıya geri karışması zaman alır. Boşluk yavaşça küçülür.
    P.append(Plan(c[9], c[10], EKLEM, [(c[9], 763, 990, 1.5), (c[10], 763, 990, 1.3)],
        efektler=[lambda o, t, cam: ef_bosluk(o, t, c[9] - .3, c[10] + .1, cam, kuculme=(W('geri') - .2, c[10])),
                  lambda o, t, cam: ef_etiket(o, t, W('zaman') - .1, c[10] + .1, (763, 640), 'biraz beklemek gerek', cam, KOYU, 54)]))

    # 10) Döngü: kancadaki kadraj. Ses kırılan bir şey değil, açılan bir boşluk.
    P.append(Plan(c[10], son, EKLEM, [(c[10], 760, 990, 1.3), (son, 760, 1000, 1.15)],
        efektler=[lambda o, t, cam: ef_bosluk(o, t, W('açılan') - .05, son + 1, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('açılan') + .1, son + 1, (760, 1530), 'açılan boşluk', cam, YESIL, 64)]))

    vur = [t0, tb, W('açılan')]
    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:-1]]
    cues += [{'t': round(t, 3), 'type': 'boom'} for t in vur]
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'çıtlatınca', 'dev': 'parmak', 'alt': 'neden ses çıkarır?', 'until': 1.6, 'y': .15},
        'sarsinti': [(t0, 12), (tb, 12)],
        'kartlar': [(W('ekip') - .2, c[8] - .05, 'Kawchuk ve ark., PLOS ONE (2015)', 'gerçek zamanlı MR ile eklem çıtlaması', .56)],
        'altyazi_y': .71,
        'cues': cues,
    }
