# Pisa Kulesi nasıl hâlâ ayakta? (7 Aralık 2026, 12:00) : çizgi stili.
from motor import Karakter as K, Plan, ef_dalga

MEYDAN, INSAAT, MUZ, KESIT = 'pisa-meydan.png', 'pisa-insaat.png', 'pisa-muz.png', 'pisa-kesit.png'
YER = 1840


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]   # plan sınırları: satır başları

    def emre(poz='tutuyor', **kw):
        d = dict(x=310, y=YER, h=830); d.update(kw); return K('emre', poz, **d)

    def rehber(poz='dur', **kw):
        d = dict(x=1000, y=YER + 10, h=790); d.update(kw); return K('rehber', poz, **d)

    planlar = []
    # 0) KANCA: kuleyi "tutan" Emre, kapak yazısı.
    hook_cam = [(0, 640, 960, 1.0), (c[1], 640, 990, 1.06)]
    planlar.append(Plan(c[0], c[1], MEYDAN, hook_cam, karakterler=[emre(), rehber(x=1060)]))

    # 1) Kurulum: poz veriyorsun, rehber yanında.
    planlar.append(Plan(c[1], c[2], MEYDAN, [(c[1], 600, 1080, 1.12), (c[2], 680, 1080, 1.18)],
        karakterler=[emre(poz=[(c[1], 'dur'), (W('poz'), 'tutuyor')]), rehber()]))

    # 2) Rehber gülüyor: "Daha üçüncü kata gelmeden yamulmuş!" (inşaat yıllarına dönüş)
    q1 = (W('daha'), W('yamulmuş', end=True))
    planlar.append(Plan(c[2], c[3], INSAAT, [(c[2], 560, 1250, 1.35), (c[3], 640, 1180, 1.25)],
        karakterler=[rehber(x=330, flip=True, poz=[(c[2], 'kahkaha'), (q1[0] - .06, 'dur')],
                            hareket=[(c[2], 'kahkaha'), (q1[0] - .06, 'nefes')], konus=[q1])]))

    # 3a) Ustalar düzeltmeye çalışmış: kamera inşaattaki kulenin tepesine çıkar.
    kule1 = W('kule') - .05
    planlar.append(Plan(c[3], kule1, INSAAT, [(c[3], 760, 1100, 1.05), (kule1, 880, 640, 1.5)]))
    # 3b) Kule muz gibi kıvrılmış.
    planlar.append(Plan(kule1, c[4], MUZ, [(kule1, 640, 900, 1.08), (c[4], 640, 960, 1.0)],
        karakterler=[emre('saskin', x=300, h=780)]))

    # 4) Rehber kahkahayı basıyor: "Bir deprem gelse biter!"
    q2 = (W('bir'), W('biter', end=True))
    planlar.append(Plan(c[4], c[5], MEYDAN, [(c[4], 980, 1360, 1.55), (c[5], 980, 1340, 1.65)],
        karakterler=[rehber(poz=[(c[4], 'kahkaha'), (q2[0] - .05, 'dur')], hareket='kahkaha', konus=[q2])]))

    # 5) Dört büyük deprem: her vuruşta sarsıntı; kule hiç hasar görmemiş.
    vur = [W('dört'), W('büyük'), W('deprem', 2), W('gelmiş')]
    planlar.append(Plan(c[5], c[6], MEYDAN, [(c[5], 640, 980, 1.08), (W('hasar'), 640, 980, 1.08), (c[6], 640, 1000, 1.12)],
        karakterler=[emre(poz=[(c[5], 'saskin'), (W('hasar'), 'tutuyor')], hareket=[(c[5], 'titre'), (W('hasar'), 'nefes')]),
                     rehber(poz='kahkaha', hareket=[(c[5], 'titre'), (W('hasar'), 'nefes')])]))

    # 6) Rehber bu sefer susuyor.
    planlar.append(Plan(c[6], c[7], MEYDAN, [(c[6], 990, 1330, 1.5), (c[7], 990, 1330, 1.7)],
        karakterler=[rehber('sok', h=880, hareket='nefes')]))

    # 7-8) KESİT: yumuşak toprak deprem dalgasını değiştiriyor; kule depremle aynı ritimde sallanmıyor.
    planlar.append(Plan(c[7], c[9], KESIT, [(c[7], 640, 1060, 1.0), (c[8], 640, 1000, 1.12), (c[9], 640, 960, 1.05)],
        efektler=[lambda o, t, cam: ef_dalga(o, t, c[7] + .2, c[9], 1820, 700, 30, 1250, renk=(255, 236, 120), cam=cam,
                                             hiz=420 if t < c[8] else 220)]))

    # 9) Döngü: kancadaki kadraja dön.
    planlar.append(Plan(c[9], c[10], MEYDAN, [(c[9], 640, 990, 1.06), (c[10], 640, 960, 1.0)],
        karakterler=[emre(), rehber(x=1060, poz='sok', h=880)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:-1]] + [{'t': round(kule1, 3), 'type': 'whoosh'}]
    cues += [{'t': round(t, 3), 'type': 'boom'} for t in vur]
    return {
        'planlar': planlar,
        'sure': son,
        'kapak': {'dev': 'pisa', 'alt': 'kulesi nasıl hâlâ ayakta?', 'until': 1.9, 'y': .15},
        'sarsinti': [(t, 26) for t in vur],
        'kartlar': [(W('çünkü'), c[8] + .1, 'Bristol Üniversitesi, 2018', 'Roma Tre ile 16 mühendisin araştırması', .47)],
        'altyazi_y': .71,
        'cues': cues,
    }
