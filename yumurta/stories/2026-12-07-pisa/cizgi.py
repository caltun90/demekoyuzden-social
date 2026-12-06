# Pisa Kulesi nasıl hâlâ ayakta? (7 Aralık 2026, 12:00) : çizgi stili, açıklayıcı anlatım (Cem 6 Aralık 2026:
# "videoda sürekli birinin gülmesi gerekmiyor, daha açıklayıcı, güzel, sürükleyici olmalı").
from motor import Karakter as K, Plan, ef_dalga, ef_aci, ef_ok, ef_vurgu

MEYDAN, INSAAT, MUZ, KESIT = 'pisa-meydan.png', 'pisa-insaat.png', 'pisa-muz.png', 'pisa-kesit.png'
YER = 1840
KULE_TABAN, KULE_TEPE = (645, 1270), (735, 140)        # pisa-meydan.png kule ekseni (dünya pikseli)
INS_TABAN, INS_TEPE = (930, 1270), (975, 430)          # pisa-insaat.png
KIL = (30, 990, 1250, 1350)                            # pisa-kesit.png kil tabakası


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]

    def emre(poz='tutuyor', **kw):
        d = dict(x=310, y=YER, h=830); d.update(kw); return K('emre', poz, **d)

    def rehber(poz='dur', **kw):
        d = dict(x=1060, y=YER + 10, h=790); d.update(kw); return K('rehber', poz, **d)

    P = []
    # 0) KANCA: kuleyi "tutan" Emre, kapak yazısı.
    P.append(Plan(c[0], c[1], MEYDAN, [(0, 640, 960, 1.0), (c[1], 640, 990, 1.06)], karakterler=[emre(), rehber()]))

    # 1) İkinci kat yapılırken eğilmeye başladı: inşaat yılları, eğim göstergesi.
    P.append(Plan(c[1], c[2], INSAAT, [(c[1], 640, 1000, 1.0), (c[2], 880, 860, 1.3)],
        efektler=[lambda o, t, cam: ef_aci(o, t, W('eğilmeye') - .1, c[2], INS_TABAN, INS_TEPE, 'eğim', cam)]))

    # 2) 3 metrelik temel ve yumuşak kil: kesit, ok ve vurgu.
    P.append(Plan(c[2], c[3], KESIT, [(c[2], 640, 960, 1.0), (c[3], 640, 1000, 1.08)],
        efektler=[lambda o, t, cam: ef_ok(o, t, W('metrelik') - .2, c[3], (640, 900), (640, 715), '3 m temel', cam, yazi_yeri=(640, 950)),
                  lambda o, t, cam: ef_vurgu(o, t, W('kil') - .25, c[3], KIL, cam),
                  lambda o, t, cam: ef_ok(o, t, W('kil') - .25, c[3], (640, 1500), (640, 1360), 'yumuşak kil', cam, renk=(120, 190, 255), yazi_yeri=(640, 1560))]))

    # 3) Savaşlar yüzünden inşaat yaklaşık 90 yıl durdu: yarım kalan şantiye, akşam.
    P.append(Plan(c[3], c[4], INSAAT, [(c[3], 760, 1000, 1.12), (c[4], 700, 1020, 1.04)], karart=.3))

    # 4) Mola kuleyi kurtardı: inşaat sürseydi zemin yükü taşıyamayacaktı.
    yuk = W('yükü') - .25
    P.append(Plan(c[4], c[5], KESIT, [(c[4], 640, 1000, 1.05), (c[5], 640, 1060, 1.15)],
        efektler=[(lambda x, i: (lambda o, t, cam: ef_ok(o, t, yuk + i * .12, c[5], (x, 380), (x, 650), cam=cam, renk=(255, 80, 60), kalin=20)))(x, i)
                  for i, x in enumerate((420, 690, 960))] +
                 [lambda o, t, cam: ef_vurgu(o, t, yuk + .3, c[5], KIL, cam, renk=(255, 80, 60)),
                  lambda o, t, cam: ef_ok(o, t, yuk, c[5], (690, 330), (690, 331), 'yük', cam, renk=(255, 80, 60), yazi_yeri=(690, 300))]))

    # 5) Üst katların bir yanını kısa yaptılar: kule hafifçe kıvrıldı.
    P.append(Plan(c[5], c[6], MUZ, [(c[5], 600, 760, 1.35), (W('kıvrıldı'), 620, 960, 1.0), (c[6], 640, 990, 1.04)]))

    # 6) 1990'da eğim 5 dereceyi aşınca kule kapatıldı.
    P.append(Plan(c[6], c[7], MEYDAN, [(c[6], 690, 860, 1.2), (c[7], 690, 900, 1.12)],
        karakterler=[emre('dur', x=330), rehber(x=1080)],
        efektler=[lambda o, t, cam: ef_aci(o, t, W('eğim') - .1, c[7], KULE_TABAN, KULE_TEPE, '5°', cam)]))

    # 7) Kuzey tarafın altından azar azar toprak çekildi: kule 44 santim doğruldu.
    P.append(Plan(c[7], c[8], KESIT, [(c[7], 640, 960, 1.0), (c[8], 560, 940, 1.12)],
        efektler=[(lambda y, k: (lambda o, t, cam: ef_ok(o, t, W('kuzey') + k * .35, c[8], (330, y), (90, y + 60), cam=cam, renk=(140, 220, 120), kalin=14)))(y, k)
                  for k, y in enumerate((760, 840, 920))] +
                 [lambda o, t, cam: ef_ok(o, t, W('kuzey'), c[8], (200, 650), (201, 650), 'kuzey', cam, yazi_yeri=(220, 600))]))

    # 8) Peki dört büyük depreme nasıl dayandı?
    vur = [W('dört'), W('büyük'), W('depreme')]
    P.append(Plan(c[8], c[9], MEYDAN, [(c[8], 640, 990, 1.1), (c[9], 640, 1000, 1.12)],
        karakterler=[emre('saskin', hareket='titre'), rehber('sok', h=880, hareket='titre')]))

    # 9) Yumuşak toprak titreşimi değiştiriyor: kule depremle aynı ritimde sallanmıyor.
    P.append(Plan(c[9], c[10], KESIT, [(c[9], 640, 1060, 1.0), (W('kule', 5), 640, 1000, 1.12), (c[10], 640, 960, 1.05)],
        efektler=[lambda o, t, cam: ef_dalga(o, t, c[9] + .1, c[10], 1820, 700, 30, 1250, renk=(255, 236, 120), cam=cam,
                                             hiz=420 if t < W('kule', 5) else 200)]))

    # 10) Döngü: kancadaki kadraja dön.
    P.append(Plan(c[10], c[11], MEYDAN, [(c[10], 640, 990, 1.06), (c[11], 640, 960, 1.0)], karakterler=[emre(), rehber()]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:-1]]
    cues += [{'t': round(t, 3), 'type': 'boom'} for t in vur]
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'dev': 'pisa', 'alt': 'kulesi nasıl hâlâ ayakta?', 'until': 1.7, 'y': .15},
        'sarsinti': [(t, 26) for t in vur],
        'kartlar': [(W('yaklaşık') - .2, c[4] - .05, 'İnşaat durdu', 'Pisa savaştayken yaklaşık 90 yıl', .45),
                    (W('kapatıldı') - .3, c[7] - .05, '1990', 'kule 11 yıl ziyarete kapalı kaldı', .52),
                    (W('44') - .2, c[8] - .05, '44 santim doğruldu', 'kurtarma çalışması 1990-2001', .47),
                    (c[9] + .3, c[10] - .1, 'Bristol Üniversitesi, 2018', 'Roma Tre ile 16 mühendisin araştırması', .47)],
        'altyazi_y': .71,
        'cues': cues,
    }
