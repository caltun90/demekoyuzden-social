# Sivrisinek neden hep seni ısırır? (4 Aralık 2026) : çizgi stili deneme bölümü.
# Ses, kelime saatleri ve müzik yumurta/stories/2026-12-04-sivrisinek'ten (aynı seslendirme, yan yana karşılaştırma için).
from motor import Karakter as K, Plan, nokta, ef_koku, ef_yukselen, ef_patlama, ef_hiz_cizgileri

BALKON, KESIT, FIRIN = 'balkon-gece.png', 'kesit-cilt.png', 'firin-sokak.png'
YER = 1870          # balkon zemini (ayak hizası, dünya pikseli)
EMRE_X, TEYZE_X = 1200, 1720
SIV_H = 230          # uzak plandaki sivrisinek boyu


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines] + [s.dur]
    c = [0.0, 1.70, 4.70, 6.80, 9.30, 12.20, 15.94, 18.96, 22.0, 26.14, 28.0, 31.85, 34.33, s.dur + .5]

    def sivri(**kw):
        d = dict(ad='sivrisinek', poz='ucus', x=0, y=0, h=SIV_H, hareket='uc', ucus=True, z=5)
        d.update(kw)
        return K(**d)

    def emre(poz='dur', **kw):
        d = dict(x=EMRE_X, y=YER, h=1050)
        d.update(kw)
        return K('emre', poz, **d)

    def teyze(poz='dur', **kw):
        d = dict(x=TEYZE_X, y=YER, h=960)
        d.update(kw)
        return K('teyze', poz, **d)

    planlar = []
    # 1) KANCA: önlük takmış sivrisinek, yemeğe hazır. Kapak yazısı üstte.
    hook_cam = [(0, 1450, 1050, 1.30), (c[1], 1450, 1050, 1.42)]
    planlar.append(Plan(c[0], c[1], BALKON, hook_cam, bulanik=7,
                        karakterler=[sivri(x=1450, y=1080, h=470)]))

    # 2) Geniş balkon: sivrisinek sağdan gelir, Emre'yi ısırır.
    bite1 = 4.342
    kol1 = (EMRE_X + 60, 1330)
    planlar.append(Plan(c[1], c[2], BALKON, [(c[1], 1460, 1060, 1.05), (c[2], 1440, 1060, 1.12)],
        karakterler=[emre(poz=[(c[1], 'dur'), (bite1, 'kasin')]),
                     teyze(),
                     sivri(yol=[(c[1], 2400, 700), (W('sivrisinek', 2), 2100, 900), (bite1 - .05, kol1[0] + 120, kol1[1] - 60),
                                (c[2], kol1[0] + 380, 980)])],
        efektler=[lambda o, t, cam: ef_patlama(o, t, bite1, kol1, 80, cam)]))

    # 3) Teyze: "Kanın tatlı senin!"
    q1 = (W('kanın'), W('senin', end=True))
    planlar.append(Plan(c[2], c[3], BALKON, [(c[2], TEYZE_X - 40, 1250, 1.75), (c[3], TEYZE_X - 40, 1240, 1.85)],
        karakterler=[teyze(poz=[(c[2], 'kahkaha'), (q1[0] - .06, 'dur')], hareket=[(c[2], 'kahkaha'), (q1[0] - .06, 'nefes')],
                           konus=[q1])]))

    # 4) Masanın öbür ucuna kaçış, sivrisinek takipte, ikinci ısırık.
    bite2 = 9.105
    kac0, kac1 = W('masanın'), W('kaçıyorsun', end=True)
    planlar.append(Plan(c[3], c[4], BALKON, [(c[3], 1180, 1060, 1.12), (kac0 + .2, 1100, 1060, 1.12), (kac1 + .2, 640, 1060, 1.12)],
        karakterler=[emre(poz=[(c[3], 'saskin'), (bite2, 'kasin')], flip=[(c[3], True), (kac1 + .1, False)],
                          yol=[(kac0, EMRE_X, YER), (kac1, 560, YER)], hop=70, hareket=[(c[3], 'titre'), (kac1, 'nefes')]),
                     sivri(flip=False, yol=[(c[3], 1500, 820), (W('yine') - .1, 1150, 900), (bite2 - .05, 690, 1280), (c[4], 900, 1000)])],
        efektler=[lambda o, t, cam: ef_patlama(o, t, bite2, (630, 1330), 80, cam),
                  lambda o, t, cam: ef_hiz_cizgileri(o, t, (760, 1300), -1, cam) if kac0 < t < kac1 else None]))

    # 5) Teyze kahkahayı basıyor: "Bal gibisin, bal!"
    q2 = (W('bal'), W('bal', 2, end=True))
    planlar.append(Plan(c[4], c[5], BALKON, [(c[4], TEYZE_X - 40, 1300, 1.45), (c[5], TEYZE_X - 40, 1290, 1.6)],
        karakterler=[teyze(poz=[(c[4], 'kahkaha'), (q2[0] - .05, 'dur'), (q2[1] + .05, 'kahkaha')],
                           hareket='kahkaha', konus=[q2])]))

    # 6) Battaniye: bir tek burun açıkta, sivrisinek gelip burna konuyor.
    bx, by, bh = 1000, 1890, 880
    burun = nokta('emre', 'battaniye', 'burun', bx, by, bh)
    kon = 15.537
    sh = 300  # yakın plan sivrisinek boyu
    hx, hy = nokta('sivrisinek', 'ucus', 'hortum', 0, 0, sh, ucus=True)
    land = (burun[0] - hx, burun[1] - hy)
    planlar.append(Plan(c[5], c[6], BALKON, [(c[5], 1000, 1280, 1.25), (W('burnun'), 1000, 1220, 1.5), (kon, burun[0] + 120, burun[1] - 40, 2.1), (c[6], burun[0] + 120, burun[1] - 40, 2.2)],
        karakterler=[K('emre', 'battaniye', bx, by, bh, hareket=[(c[5], 'nefes'), (kon, 'titre')]),
                     sivri(h=sh, yol=[(c[5], 2100, 700), (W('gelip'), 1800, 900), (kon - .05, land[0], land[1]), (c[6], land[0], land[1])],
                           hareket=[(c[5], 'uc'), (kon, 'nefes')])],
        efektler=[lambda o, t, cam: ef_patlama(o, t, kon, burun, 55, cam)]))

    # 7) Teyze bu sefer gülmüyor: sivrisinek ona yaklaşıp koklar, geri döner.
    planlar.append(Plan(c[6], c[7], BALKON, [(c[6], TEYZE_X - 60, 1250, 1.7), (c[7], TEYZE_X - 60, 1250, 1.8)],
        karakterler=[teyze('ciddi'),
                     sivri(h=260, flip=[(c[6], True), (W('sinek') + .2, False)],
                           yol=[(c[6], 1200, 1050), (W('ona'), 1520, 1080), (W('sinek') + .2, 1580, 1060), (c[7], 1150, 900)])]))

    # 8) Sivrisinek seni kokundan buluyor: Emre'den çıkan koku izi.
    k0 = W('kokundan')
    planlar.append(Plan(c[7], c[8], BALKON, [(c[7], 1390, 1080, 1.2), (c[8], 1400, 1080, 1.3)],
        karakterler=[emre(x=1150, poz=[(c[7], 'dur'), (W('buluyor', 2), 'saskin')]),
                     sivri(h=280, x=1640, y=1000)],
        efektler=[lambda o, t, cam: ef_koku(o, t, [(1120, 1250), (1300, 1500), (1450, 900), (1560, 1010)], k0 - .3, c[8], renk=(150, 235, 70), kalinlik=16, cam=cam)]))

    # 9-10) KESİT: en çok ısırılanların cildinde yağ asitleri daha fazla, koku yıllarca değişmiyor.
    gozenek = [(318, 1045), (628, 1030), (930, 1045)]
    fazla = W('fazla')
    planlar.append(Plan(c[8], c[10], KESIT, [(c[8], 640, 1200, 1.25), (c[9], 640, 1200, 1.4), (c[10], 640, 1200, 1.3)],
        efektler=[lambda o, t, cam: ef_yukselen(o, t, gozenek, c[8], c[10], guc=1.0 if t < fazla else 1.9, cam=cam, boy=320)]))

    # 11) Fırından sokağa taşan ekmek kokusu: sivrisinek kokuyu izleyip kapıyı bulur.
    yol_koku = [(160, 1880), (300, 1560), (430, 1330), (620, 1150)]
    planlar.append(Plan(c[10], c[11], FIRIN, [(c[10], 640, 1120, 1.08), (c[11], 600, 1080, 1.22)],
        karakterler=[sivri(h=250, flip=True, yol=[(W('sivrisinek', 4) - .4, 60, 1800), (W('kapını'), 380, 1380), (c[11], 610, 1160)])],
        efektler=[lambda o, t, cam: ef_koku(o, t, list(reversed(yol_koku)), c[10] + .1, c[11], renk=(255, 236, 190), kalinlik=12, cam=cam)]))

    # 12) Kanın tatlı değil, kokun davetiye.
    planlar.append(Plan(c[11], c[12], BALKON, [(c[11], 1300, 1180, 1.35), (c[12], 1300, 1150, 1.5)],
        karakterler=[emre(x=1120, poz=[(c[11], 'dur'), (W('davetiye'), 'saskin')]),
                     sivri(h=280, yol=[(c[11], 1900, 800), (W('kokun'), 1520, 1050), (c[12], 1460, 1060)])],
        efektler=[lambda o, t, cam: ef_koku(o, t, [(1160, 1200), (1250, 900), (1420, 1150), (1500, 1040)], W('kokun') - .2, c[12], renk=(150, 235, 70), kalinlik=16, cam=cam)]))

    # 13) Döngü: kancadaki kadraja dön.
    planlar.append(Plan(c[12], c[13], BALKON, [(c[12], 1450, 1050, 1.42), (c[13], 1450, 1050, 1.30)], bulanik=7,
                        karakterler=[sivri(x=1450, y=1080, h=470)]))

    return {
        'planlar': planlar,
        'sure': 36.67,
        'kapak': {'dev': 'sivrisinek', 'alt': 'neden hep seni ısırır?', 'until': 1.55, 'y': .15},
        'sarsinti': [(bite1, 14), (bite2, 14), (kon, 22)],
        'kartlar': [(W('araştırmalara'), 25.95, 'Cell dergisi, 2022', 'Rockefeller Üniversitesi araştırması', .45)],
        'altyazi_y': .71,
    }
