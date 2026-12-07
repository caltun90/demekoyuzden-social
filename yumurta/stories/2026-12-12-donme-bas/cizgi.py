# Dönünce başımız neden döner? (12 Aralık 2026, 19:00) : çizgi stili, kalıp A (izleyici çay bardağıyla dener).
# Görseller: arkaplan/lunapark.png, ickulak-kanallar.png, cay-bardak.png; karakter/emre/basi-donen.png (koyu hale kodla silindi)
# (gorsel/istek/13-panama-donme.json). Dönüş yayları, sıvı akışı ve oklar kodla çizilir.
import math
from motor import Karakter as K, Plan, ef_ok, ef_vurgu
from yardimci import ef_etiket, ef_yol_akis, ef_donen_yay

PARK, KULAK, CAY = 'lunapark.png', 'ickulak-kanallar.png', 'cay-bardak.png'
DOLAP = (1039, 459)
KANAL_UST, KANAL_SOL, KANAL_SAG = (832, 256, 1003, 512), (619, 405, 768, 640), (1003, 448, 1216, 683)
AMPUL = (865, 580)
HALKA = [(917 + 85 * math.cos(a), 384 + 128 * math.sin(a)) for a in [i * 2 * math.pi / 24 for i in range(25)]]
BARDAK, CAY_YUZ = (640, 1060), (640, 760)
KAFA = (640, 530)
SARI, KIRMIZI, YESIL, KOYU, MAVI = (255, 214, 64), (226, 62, 52), (46, 160, 92), (30, 22, 44), (90, 190, 255)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]

    def emre(**kw):
        d = dict(ad='emre', poz='basi-donen', x=640, y=1880, h=1350, hareket='nefes'); d.update(kw)
        return K(d.pop('ad'), d.pop('poz'), d.pop('x'), d.pop('y'), d.pop('h'), **d)

    P = []
    # 0) KANCA: lunaparkta başı dönen Emre, başının çevresinde dönen yaylar. Kapak gövdede.
    P.append(Plan(c[0], c[1], PARK, [(0, 640, 1000, 1.1), (c[1], 640, 960, 1.2)], karakterler=[emre()],
        efektler=[lambda o, t, cam: ef_donen_yay(o, t, -.3, c[1] + .1, KAFA, 310, 85, cam)]))

    # 1) Dönme dolaptan inince dünya neden dönmeye devam eder?
    P.append(Plan(c[1], c[2], PARK, [(c[1], 800, 800, 1.2), (c[2], DOLAP[0] - 80, DOLAP[1] + 150, 1.7)],
        efektler=[lambda o, t, cam: ef_donen_yay(o, t, c[1] + .2, c[2] + .1, DOLAP, 250, 250, cam, hiz=2.2)]))

    # 2) İç kulakta sıvı dolu üç küçük halka.
    P.append(Plan(c[2], c[3], KULAK, [(c[2], 640, 960, 1.0), (W('halka') - .3, 900, 520, 1.9), (c[3], 900, 520, 1.95)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('halka') - .2, c[3] + .1, (900, 170), '3 halka', cam, KOYU, 60)]))

    # 3) Her biri bir yöne bakar: halkalar sırayla yanar.
    hb = [c[3] + .1, c[3] + .7, c[3] + 1.3]
    P.append(Plan(c[3], c[4], KULAK, [(c[3], 900, 520, 1.95), (c[4], 900, 520, 2.0)],
        efektler=[(lambda k, t0: (lambda o, t, cam: ef_vurgu(o, t, t0, c[4] + .1, k, cam, SARI)))(k, t0)
                  for k, t0 in zip((KANAL_UST, KANAL_SOL, KANAL_SAG), hb)]
                 + [lambda o, t, cam: ef_etiket(o, t, W('yöne') - .1, c[4] + .1, (900, 170), 'her biri bir yön', cam, KOYU, 62)]))

    # 4) Halkaların içinde sıvıyla eğilen minik tüyler.
    P.append(Plan(c[4], c[5], KULAK, [(c[4], 900, 540, 2.0), (c[5], AMPUL[0], AMPUL[1], 2.9)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('tüyler') - .1, c[5] + .1, (AMPUL[0], 470), 'minik tüyler', cam, KOYU, 58)]))

    # 5) Dönmeye başlayınca sıvı geride kalır, tüyler eğilir, beyin "dönüyoruz" der.
    P.append(Plan(c[5], c[6], KULAK, [(c[5], AMPUL[0], AMPUL[1], 2.9), (c[6], AMPUL[0], AMPUL[1] - 40, 2.5)],
        efektler=[lambda o, t, cam: ef_ok(o, t, W('geride') - .2, c[6] + .1, (1010, 560), (900, 560), 'sıvı', cam, renk=MAVI,
                                          yazi_yeri=(1010, 500), kalin=14),
                  lambda o, t, cam: ef_etiket(o, t, W('dönüyoruz') - .2, c[6] + .1, (AMPUL[0], 440), 'beyin: dönüyoruz!', cam, KIRMIZI, 54)]))

    # 6) Ama durunca sıvı hemen durmaz, birkaç saniye daha akar: halkada dönen sıvı.
    P.append(Plan(c[6], c[7], KULAK, [(c[6], 900, 480, 2.0), (c[7], 900, 470, 2.1)],
        efektler=[lambda o, t, cam: ef_yol_akis(o, t, c[6] + .1, c[7] + .1, HALKA, cam, n=6, hiz=.5, r=14),
                  lambda o, t, cam: ef_etiket(o, t, W('durmaz') - .1, c[7] + .1, (917, 190), 'sıvı hâlâ akıyor', cam, KIRMIZI, 60)]))

    # 7) Tüyler öbür yöne eğilir (ters ok), beyin hâlâ döndüğünü sanır (başı dönen Emre).
    tb = W('beynin') - .1
    P.append(Plan(c[7], tb, KULAK, [(c[7], AMPUL[0], AMPUL[1] - 40, 2.5), (tb, AMPUL[0], AMPUL[1] - 40, 2.7)],
        efektler=[lambda o, t, cam: ef_ok(o, t, W('öbür') - .2, tb + .1, (870, 560), (990, 560), 'öbür yöne', cam, renk=KIRMIZI,
                                          yazi_yeri=(930, 470), kalin=14)]))
    P.append(Plan(tb, c[8], PARK, [(tb, 640, 900, 1.35), (c[8], 640, 940, 1.25)], karakterler=[emre()],
        efektler=[lambda o, t, cam: ef_donen_yay(o, t, tb, c[8] + .1, KAFA, 310, 85, cam, hiz=-1.8)]))

    # 8) Bir çay bardağıyla dene: çevir, sonra aniden durdur.
    tc, td = W('çevir') - .1, W('durdur') - .05
    P.append(Plan(c[8], c[9], CAY, [(c[8], 640, 1000, 1.1), (c[9], 640, 980, 1.2)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, c[8] + .1, tc, (640, 450), 'dene!', cam, YESIL, 70),
                  lambda o, t, cam: ef_donen_yay(o, t, tc, td, BARDAK, 400, 130, cam, hiz=3.2),
                  lambda o, t, cam: ef_etiket(o, t, tc, td, (640, 450), 'çevir', cam, KOYU, 64),
                  lambda o, t, cam: ef_etiket(o, t, td, c[9] + .1, (640, 450), 'dur!', cam, KIRMIZI, 72)]))

    # 9) Bardak durur, içindeki çay dönmeye devam eder.
    P.append(Plan(c[9], c[10], CAY, [(c[9], 640, 980, 1.2), (c[10], 640, 880, 1.7)],
        efektler=[lambda o, t, cam: ef_donen_yay(o, t, W('çay') - .2, c[10] + .1, CAY_YUZ, 230, 55, cam, hiz=2.4, renk=MAVI, kalin=10),
                  lambda o, t, cam: ef_etiket(o, t, W('çay') - .1, c[10] + .1, (640, 560), 'çay hâlâ dönüyor', cam, KOYU, 62)]))

    # 10) Kulağındaki sıvı da tam böyle davranır.
    P.append(Plan(c[10], c[11], KULAK, [(c[10], 900, 520, 1.7), (c[11], 900, 480, 2.0)],
        efektler=[lambda o, t, cam: ef_yol_akis(o, t, c[10] + .1, c[11] + .1, HALKA, cam, n=6, hiz=.5, r=14),
                  lambda o, t, cam: ef_etiket(o, t, W('böyle') - .2, c[11] + .1, (917, 180), 'aynı çay gibi', cam, KOYU, 62)]))

    # 11) Döngü: kancadaki kadraj. Dönen dünya değil, kulağındaki sıvı.
    P.append(Plan(c[11], son, PARK, [(c[11], 640, 960, 1.2), (son, 640, 1000, 1.1)], karakterler=[emre()],
        efektler=[lambda o, t, cam: ef_donen_yay(o, t, c[11], son + 1, KAFA, 310, 85, cam),
                  lambda o, t, cam: ef_etiket(o, t, W('sıvı', 6) - .2, son + 1, (640, 420), 'dönen şey: sıvı', cam, KIRMIZI, 54)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:-1]] + [{'t': round(tb, 3), 'type': 'whoosh'}]
    cues += [{'t': round(td + .05, 3), 'type': 'boom'}]
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'dönünce', 'dev': 'başın', 'alt': 'neden dönüyor?', 'until': 1.6, 'y': .5},
        'altyazi_gizle': [(0, 1.6)],
        'sarsinti': [(td + .05, 8)],
        'kartlar': [(W('akar') - .3, c[7] - .05, 'Live Science', 'durunca sıvı birkaç saniye daha akar', .58)],
        'altyazi_y': .71,
        'cues': cues,
    }
