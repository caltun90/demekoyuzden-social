# Panama Kanalı'nda gemiler dağı nasıl aşıyor? (12 Aralık 2026, 12:00) : çizgi stili, kalıp B (gündelik mühendislik).
# Görseller: arkaplan/panama-kilit.png, panama-profil.png (yatay), panama-havuz-kesit.png (yatay) (gorsel/istek/13-panama-donme.json).
from motor import Plan, ef_ok, ef_vurgu
from yardimci import ef_etiket, ef_yol_akis

KILIT, PROFIL, HAVUZ = 'panama-kilit.png', 'panama-profil.png', 'panama-havuz-kesit.png'
GEMI, KAPILAR = (616, 1362), (560, 620, 930, 960)
GOL = (960, 700, 1940, 930)
BASAMAK = [(508, 1170), (783, 1010), (1059, 850)]
ROTA = [(174, 1290), (508, 1160), (783, 1000), (1059, 840), (1450, 800), (1828, 840), (2132, 1000), (2408, 1160), (2727, 1290)]
H_GEMI = (1392, 1073)
OLUK = [(2620, 800), (2620, 1560), (2000, 1600), (1363, 1600), (1363, 1380)]
SARI, KIRMIZI, YESIL, KOYU, MAVI = (255, 214, 64), (226, 62, 52), (46, 160, 92), (30, 22, 44), (90, 190, 255)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    P = []

    # 0) KANCA: kilit havuzundaki gemi, yanında yukarı ok. Kapak gökyüzünde.
    P.append(Plan(c[0], c[1], KILIT, [(0, 640, 1080, 1.05), (c[1], 640, 1180, 1.2)],
        efektler=[lambda o, t, cam: ef_ok(o, t, .2, c[1] + .2, (1080, 1500), (1080, 1100), cam=cam, renk=SARI, kalin=26)]))

    # 1) Kanalın ortası deniz seviyesinden 26 metre yüksekte: profil, denizden göle dikey ok.
    P.append(Plan(c[1], c[2], PROFIL, [(c[1], 700, 1050, 1.05), (c[2], 1250, 960, 1.0)],
        efektler=[lambda o, t, cam: ef_ok(o, t, W('26') - .3, c[2] + .1, (1250, 1300), (1250, 830),
                                          '26 metre', cam, renk=SARI, yazi_yeri=(1250, 700), kalin=24)]))

    # 2) Ortada dev bir göl: Gatun Gölü.
    P.append(Plan(c[2], c[3], PROFIL, [(c[2], 1250, 960, 1.0), (c[3], 1450, 860, 1.3)],
        efektler=[lambda o, t, cam: ef_vurgu(o, t, W('göl') - .1, c[3] + .1, GOL, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('Gatun') - .1, c[3] + .1, (1450, 600), 'Gatun Gölü', cam, KOYU, 60)]))

    # 3) Basamak basamak dev havuzlarla çıkar.
    P.append(Plan(c[3], c[4], PROFIL, [(c[3], 950, 960, 1.15), (c[4], 800, 1020, 1.3)],
        efektler=[(lambda i, p: (lambda o, t, cam: ef_etiket(o, t, W('basamak') - .1 + i * .3, c[4] + .1, (p[0], p[1] - 170),
                                                             f'{i + 1}. havuz', cam, KOYU, 48)))(i, p) for i, p in enumerate(BASAMAK)]))

    # 4) Gemi havuza girer, arkasındaki kapılar kapanır.
    P.append(Plan(c[4], c[5], KILIT, [(c[4], 680, 1000, 1.15), (W('kapılar') - .1, 746, 820, 1.5), (c[5], 746, 820, 1.55)],
        efektler=[lambda o, t, cam: ef_vurgu(o, t, W('kapılar') - .1, c[5] + .1, KAPILAR, cam, KIRMIZI),
                  lambda o, t, cam: ef_etiket(o, t, W('kapanır') - .1, c[5] + .1, (746, 1050), 'kapılar kapandı', cam, KOYU, 52)]))

    # 5) Havuza göldeki su dolar, gemi suyla birlikte yükselir.
    P.append(Plan(c[5], c[6], HAVUZ, [(c[5], 1392, 1150, 1.15), (c[6], 1300, 1050, 1.25)],
        efektler=[lambda o, t, cam: ef_ok(o, t, W('yükselir') - .2, c[6] + .1, (1100, 1350), (1100, 920), 'yükselir', cam, renk=YESIL,
                                          yazi_yeri=(1100, 820), kalin=24)]))

    # 6) Ön kapı açılır, gemi bir üst havuza geçer.
    P.append(Plan(c[6], c[7], PROFIL, [(c[6], 800, 1000, 1.5), (c[7], 900, 960, 1.55)],
        efektler=[lambda o, t, cam: ef_ok(o, t, W('geçer') - .4, c[7] + .1, (720, 990), (1020, 830), 'üst havuz', cam, renk=SARI,
                                          yazi_yeri=(880, 720), kalin=22)]))

    # 7) Üç basamakta göle çıkar, gölü geçer, öbür yanda iner: kırmızı gemi noktası rotayı izler.
    P.append(Plan(c[7], c[8], PROFIL, [(c[7], 540, 1000, 1.0), (c[8], 2340, 1000, 1.0)],
        efektler=[lambda o, t, cam: ef_yol_akis(o, t, c[7], c[8], ROTA, cam, renk=KIRMIZI, r=30, tek_tur=True)]))

    # 8) Tek bir pompa çalışmaz.
    P.append(Plan(c[8], c[9], HAVUZ, [(c[8], 1440, 1000, 1.0), (c[9], 1440, 1050, 1.05)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('pompa') - .1, c[9] + .1, (1440, 560), 'pompa yok', cam, KIRMIZI, 72)]))

    # 9) Su yukarıdaki gölden yer çekimiyle kendiliğinden akar: oluk boyunca akış.
    P.append(Plan(c[9], c[10], HAVUZ, [(c[9], 2200, 1200, 1.2), (W('yer') - .1, 2000, 1300, 1.15), (c[10], 1500, 1250, 1.1)],
        efektler=[lambda o, t, cam: ef_yol_akis(o, t, c[9], c[10] + .1, OLUK, cam, n=9, hiz=.9),
                  lambda o, t, cam: ef_etiket(o, t, W('yer') - .1, c[10] + .1, (2100, 900), 'yer çekimi', cam, YESIL, 60)]))

    # 10) Döngü: kancadaki kadraj. Gemiyi kaldıran makine değil, dağdaki bir göl.
    P.append(Plan(c[10], son, KILIT, [(c[10], 640, 1180, 1.2), (son, 640, 1080, 1.05)],
        efektler=[lambda o, t, cam: ef_ok(o, t, c[10], son + 1, (1080, 1500), (1080, 1100), cam=cam, renk=SARI, kalin=26),
                  lambda o, t, cam: ef_etiket(o, t, W('göl', 2) - .2, son + 1, (640, 760), 'gölün suyu kaldırıyor', cam, YESIL, 54)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:-1]]
    cues += [{'t': round(W('kapanır') + .05, 3), 'type': 'boom'}]
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'dağı aşan', 'dev': 'gemi', 'alt': 'nasıl tırmanıyor?', 'until': 1.6, 'y': .15},
        'sarsinti': [(W('kapanır') + .05, 10)],
        'kartlar': [(W('pompa') - .1, c[9] - .05, 'ASME ve Britannica', 'havuzlar pompasız, yer çekimiyle dolar', .56)],
        'altyazi_y': .71,
        'cues': cues,
    }
