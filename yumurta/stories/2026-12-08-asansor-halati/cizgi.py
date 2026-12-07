# Asansörün halatı koparsa ne olur? (8 Aralık 2026, 12:00) : çizgi stili, kalıp B (gündelik mühendislik).
# Görseller: arkaplan/asansor-*.png (gorsel/istek/07-asansor.json). Dünya koordinatı: 1024x1536 -> 1280x1920, 1536x1024 -> 2880x1920.
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, etiket_img, over_paste, _fade, ease

KOPUK, KUYU, REG, FREN, ESKI, KABIN = ('asansor-kopuk.png', 'asansor-kuyu.png', 'asansor-regulator.png',
                                       'asansor-fren.png', 'asansor-1854.png', 'asansor-kabin.png')
# asansor-kopuk: kopuk halat uçları ve raya kenetlenen frenler
KLEMP_SOL, KLEMP_SAG = (110, 1060, 290, 1330), (975, 1060, 1160, 1330)
# asansor-kuyu: halat demeti, regülatör makarası, regülatör halatı, kabin
HALATLAR = (470, 230, 620, 990)
REG_MAKARA = (832, 224)
# asansor-regulator: makara merkezi, ağırlıklar, kilit dili
REG_MERKEZ, AGIRLIK_SOL, AGIRLIK_SAG = (1431, 894), (894, 660), (1899, 660)
KILIT = (1590, 1110, 2060, 1390)
# asansor-fren: kol ucu (halatın bağlandığı yer), pabuçlar
KOL_UCU = (1024, 715)
PABUCLAR = (470, 1220, 900, 1560)
# asansor-1854: kesik halat, platform, dişli raylar, balta
KESIK = (523, 275)
PLATFORM = (523, 560)
BALTA = (743, 1700)
SARI, KIRMIZI, YESIL, KOYU = (255, 214, 64), (226, 62, 52), (46, 160, 92), (30, 22, 44)


def ef_etiket(o, t, t0, t1, xy, yazi, cam, zemin=KOYU, size=60):
    """Dünya noktasında hafifçe büyüyerek beliren etiket."""
    a = _fade(t, t0, t1, .18)
    if a <= 0: return
    q = cam(np.array([xy], np.float32))[0]
    img = etiket_img(yazi, size, (255, 255, 255), zemin)
    k = 1 + .18 * (1 - ease((t - t0) / .2))
    if k > 1.005: img = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR)
    over_paste(o, img, q[0], q[1], a)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    P = []

    # 0) KANCA: halatlar kopmuş, kabin raylara kenetlenmiş, kıvılcımlar. Kapak yazısı kabinin kapısında.
    P.append(Plan(c[0], c[1], KOPUK, [(0, 640, 1000, 1.0), (c[1], 640, 1020, 1.1)],
        efektler=[lambda o, t, cam: ef_vurgu(o, t, .9, c[1] + .2, KLEMP_SOL, cam),
                  lambda o, t, cam: ef_vurgu(o, t, .9, c[1] + .2, KLEMP_SAG, cam)]))

    # 1) Çünkü asansör tek bir halata asılı değil: kabinde korkmuş Emre, "değil"de rahatlar (komik an).
    P.append(Plan(c[1], c[2], KABIN, [(c[1], 640, 1150, 1.25), (c[2], 640, 1120, 1.1)],
        karakterler=[K('emre', [(c[1], 'saskin'), (W('değil'), 'dur')], 650, 1760, 1180,
                       hareket=[(c[1], 'titre'), (W('değil'), 'nefes')])],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('tek') - .05, c[2], (640, 330), 'tek halat mı?', cam, KIRMIZI, 64)]))

    # 2) Dört ila sekiz çelik halat, her biri dolu kabini tek başına taşır: kesitte halat demetinden kabine iniş.
    P.append(Plan(c[2], c[3], KUYU, [(c[2], 560, 560, 1.7), (W('çelik') + .2, 545, 600, 1.75), (W('her') - .1, 560, 900, 1.45),
                                      (c[3], 565, 1060, 1.5)],
        efektler=[lambda o, t, cam: ef_vurgu(o, t, W('dört') - .15, W('her') - .1, HALATLAR, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('dört') - .05, W('her') - .1, (720, 520), '4-8 çelik halat', cam, KOYU, 56)]))

    # 3) Peki hepsi birden koparsa? Kopuk uçlara hızlı yaklaşma.
    P.append(Plan(c[3], c[4], KOPUK, [(c[3], 640, 700, 1.2), (c[4], 640, 420, 1.7)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('hepsi') - .05, c[4], (640, 640), 'hepsi koparsa?', cam, KIRMIZI, 64)]))

    # 4) Tepede kabinle aynı hızda dönen küçük makara: kesitte kabinden regülatör makarasına çıkış, sonra yakın plan.
    tr = W('regülatörü') - .35
    P.append(Plan(c[4], tr, KUYU, [(c[4], 640, 1100, 1.25), (W('aynı'), 700, 800, 1.3), (W('makara') - .1, 800, 320, 2.0), (tr, 820, 250, 2.3)],
        efektler=[lambda o, t, cam: ef_ok(o, t, W('aynı') - .1, tr, (900, 1100), (900, 450), 'aynı hızda', cam, renk=SARI,
                                          yazi_yeri=(760, 720), kalin=18),
                  lambda o, t, cam: ef_vurgu(o, t, W('makara') - .1, tr, (760, 160, 905, 290), cam)]))
    P.append(Plan(tr, c[5], REG, [(tr, 1431, 900, 1.15), (c[5], 1431, 920, 1.05)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('regülatörü') - .05, c[5], (1431, 1560), 'hız regülatörü', cam, KOYU, 70)]))

    # 5) Fazla hızlanınca ağırlıklar dışa savrulur, makarayı kilitler.
    tk = W('kilitler')
    P.append(Plan(c[5], c[6], REG, [(c[5], 1431, 920, 1.05), (W('ağırlıklar'), 1431, 880, 1.15), (tk - .1, 1500, 900, 1.25),
                                     (tk + .25, 1820, 1220, 1.9), (c[6], 1830, 1230, 2.0)],
        efektler=[lambda o, t, cam: ef_ok(o, t, W('ağırlıklar') - .1, tk, (1250, 800), (980, 640), cam=cam, renk=SARI, kalin=20),
                  lambda o, t, cam: ef_ok(o, t, W('ağırlıklar') - .1, tk, (1610, 800), (1880, 640), cam=cam, renk=SARI, kalin=20),
                  lambda o, t, cam: ef_etiket(o, t, W('dışa') - .05, tk, (1431, 300), 'ağırlıklar dışa', cam, KOYU, 64),
                  lambda o, t, cam: ef_vurgu(o, t, tk - .05, c[6] + .1, KILIT, cam, KIRMIZI),
                  lambda o, t, cam: ef_etiket(o, t, tk, c[6] + .1, (1825, 1030), 'kilit', cam, KIRMIZI, 64)]))

    # 6) Makara durunca paraşüt fren çalışır, pabuçlar raylara kenetlenir.
    tf = W('kenetlenir')
    P.append(Plan(c[6], c[7], FREN, [(c[6], 700, 720, 1.25), (W('fren') - .1, 780, 700, 1.3), (W('pabuçlar') - .1, 690, 1250, 1.35),
                                      (tf + .1, 685, 1400, 1.7), (c[7], 685, 1410, 1.75)],
        efektler=[lambda o, t, cam: ef_ok(o, t, W('durunca') - .1, W('pabuçlar'), (1110, 760), (1110, 420), 'halat çeker', cam,
                                          renk=SARI, yazi_yeri=(930, 330), kalin=20),
                  lambda o, t, cam: ef_etiket(o, t, W('paraşüt') - .05, W('pabuçlar'), (600, 620), 'paraşüt fren', cam, KOYU, 62),
                  lambda o, t, cam: ef_vurgu(o, t, W('pabuçlar') - .1, c[7] + .1, PABUCLAR, cam),
                  lambda o, t, cam: ef_etiket(o, t, tf - .1, c[7] + .1, (685, 1160), 'raya kenetlendi', cam, KIRMIZI, 56)]))

    # 7) 1854, New York: platformun halatı baltayla kesildi (insan çizilmedi). Baltadan kesik halata çıkış.
    P.append(Plan(c[7], c[8], ESKI, [(c[7], 640, 960, 1.0), (W('mucit') - .1, 640, 900, 1.05), (W('baltayla') - .1, 720, 1560, 1.6),
                                      (W('kestirdi'), 560, 500, 1.55), (c[8], 540, 420, 1.7)],
        efektler=[lambda o, t, cam: ef_ok(o, t, W('baltayla') - .05, W('kestirdi'), (930, 1500), (790, 1640), cam=cam, renk=SARI, kalin=18)]))

    # 8) Platform yalnızca birkaç santim düştü ve durdu: dişli raylara takılan platform.
    td = W('durdu')
    P.append(Plan(c[8], c[9], ESKI, [(c[8], 540, 450, 1.7), (W('santim'), 600, 560, 1.45), (c[9], 610, 600, 1.3)],
        efektler=[lambda o, t, cam: ef_ok(o, t, W('birkaç') - .1, td, (770, 430), (770, 560), 'birkaç santim', cam,
                                          renk=SARI, yazi_yeri=(640, 330), kalin=18),
                  lambda o, t, cam: ef_vurgu(o, t, td - .05, c[9] + .1, (330, 500, 445, 760), cam, KIRMIZI),
                  lambda o, t, cam: ef_vurgu(o, t, td - .05, c[9] + .1, (785, 500, 900, 760), cam, KIRMIZI),
                  lambda o, t, cam: ef_etiket(o, t, td, c[9] + .1, (523, 860), 'dişli raylar tuttu', cam, KOYU, 56)]))

    # 9) Döngü: kancadaki kadraja dön. Halat kopsa bile asansörü raylar tutar.
    P.append(Plan(c[9], son, KOPUK, [(c[9], 640, 1020, 1.1), (son, 640, 1000, 1.0)],
        efektler=[lambda o, t, cam: ef_vurgu(o, t, W('raylar') - .15, son + 1, KLEMP_SOL, cam),
                  lambda o, t, cam: ef_vurgu(o, t, W('raylar') - .15, son + 1, KLEMP_SAG, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('raylar') - .05, son + 1, (640, 560), 'raylar tutar', cam, YESIL, 66)]))

    vur = [.05, W('koparsa') + .05, tk + .05, tf + .05, td + .05]
    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:-1]] + [{'t': round(tr, 3), 'type': 'whoosh'}]
    cues += [{'t': round(t, 3), 'type': 'boom'} for t in vur[1:]]
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'halat koptu', 'dev': 'asansör', 'alt': 'neden düşmüyor?', 'until': 1.6, 'y': .34},
        'sarsinti': [(vur[0], 10), (vur[1], 12), (vur[2], 12), (vur[3], 14), (vur[4], 10)],
        'kartlar': [(W('her') - .1, c[3] - .05, 'KONE', 'her halat dolu kabini tek başına taşır', .56),
                    (W('denendi') - .1, W('baltayla') - .1, 'New York, 1854', 'Elisha Otis, Kristal Saray fuarı', .5)],
        'altyazi_y': .71,
        'cues': cues,
    }
