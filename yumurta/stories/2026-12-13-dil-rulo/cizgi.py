# Dil rulo yapmak genetik mi? (13 Aralık 2026, 19:00) : çizgi stili, kalıp A (izleyici videoda dener).
# Görseller: arkaplan/ikizler-dil.png (kurgusal ikizler), oturma-odasi.png; karakter/emre/dil-rulo.png (koyu hale kodla silindi)
# (gorsel/istek/14-hollanda-dil.json). Etiketler ve vurgular kodla çizilir.
from motor import Karakter as K, Plan, ef_vurgu
from yardimci import ef_etiket

IKIZ, ODA = 'ikizler-dil.png', 'oturma-odasi.png'
SOL_YUZ, SAG_YUZ = (290, 300, 560, 660), (740, 300, 1020, 680)
YUZ = (640, 690)
SARI, KIRMIZI, YESIL, KOYU, MAVI = (255, 214, 64), (226, 62, 52), (46, 160, 92), (30, 22, 44), (40, 110, 200)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]

    def emre(**kw):
        d = dict(ad='emre', poz='dil-rulo', x=640, y=1880, h=1500, hareket='nefes'); d.update(kw)
        return K(d.pop('ad'), d.pop('poz'), d.pop('x'), d.pop('y'), d.pop('h'), **d)

    P = []
    # 0) KANCA: dilini rulo yapan Emre, yüze yakın plan. Kapak gövdede.
    P.append(Plan(c[0], c[1], ODA, [(0, 600, 900, 1.5), (c[1], 600, 820, 1.75)], karakterler=[emre()],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('dene') - .1, c[1] + .1, (640, 420), 'şimdi dene!', cam, YESIL, 66)]))

    # 1) Okulda tek bir genle geçtiği anlatılır: tahtada "tek gen".
    P.append(Plan(c[1], c[2], IKIZ, [(c[1], 640, 600, 1.4), (c[2], 640, 640, 1.3)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('genle') - .2, c[2] + .1, (640, 190), 'tek gen', cam, YESIL, 70)]))

    # 2) Annen ya da baban yapabiliyorsa sen de yaparsın, denir.
    P.append(Plan(c[2], c[3], ODA, [(c[2], 640, 1000, 1.15), (c[3], 640, 950, 1.25)], karakterler=[emre()],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('Annen') - .1, c[3] + .1, (640, 300), 'anne baba yapıyorsa', cam, KOYU, 56),
                  lambda o, t, cam: ef_etiket(o, t, W('sen') - .1, c[3] + .1, (640, 430), 'sen de yaparsın?', cam, MAVI, 56)]))

    # 3) 1952'de bir araştırmacı tek yumurta ikizlerine baktı.
    P.append(Plan(c[3], c[4], IKIZ, [(c[3], 640, 960, 1.0), (c[4], 640, 900, 1.1)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W("1952'de") - .1, c[4] + .1, (640, 160), '1952', cam, KOYU, 80),
                  lambda o, t, cam: ef_etiket(o, t, W('ikizlerine') - .1, c[4] + .1, (640, 1180), 'tek yumurta ikizleri', cam, MAVI, 52)]))

    # 4) Bu ikizlerin genleri birbirinin aynısıdır.
    P.append(Plan(c[4], c[5], IKIZ, [(c[4], 640, 900, 1.1), (c[5], 640, 800, 1.25)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('genleri') - .1, c[5] + .1, (640, 200), 'genler aynı', cam, YESIL, 66)]))

    # 5) Yine de 33 çiftin 7'sinde biri yapabiliyor, öbürü yapamıyordu.
    P.append(Plan(c[5], c[6], IKIZ, [(c[5], 640, 800, 1.2), (c[6], 640, 680, 1.3)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('33') - .1, c[6] + .1, (640, 200), "33 çiftin 7'si", cam, KOYU, 64),
                  lambda o, t, cam: ef_vurgu(o, t, W('yapabiliyor') - .1, c[6] + .1, SOL_YUZ, cam, YESIL),
                  lambda o, t, cam: ef_vurgu(o, t, W('öbürü') - .1, c[6] + .1, SAG_YUZ, cam, KIRMIZI)]))

    # 6) Tek bir gen yönetseydi bu imkânsız olurdu.
    P.append(Plan(c[6], c[7], IKIZ, [(c[6], 640, 680, 1.3), (c[7], 640, 640, 1.4)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('imkânsız') - .15, c[7] + .1, (640, 260), 'imkânsız', cam, KIRMIZI, 80)]))

    # 7) Yapamayan anne babaların yapabilen çocukları da bulundu.
    P.append(Plan(c[7], c[8], ODA, [(c[7], 640, 1000, 1.15), (c[8], 640, 900, 1.3)], karakterler=[emre()],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('Yapamayan') - .1, c[8] + .1, (640, 300), 'anne baba: yapamıyor', cam, KIRMIZI, 52),
                  lambda o, t, cam: ef_etiket(o, t, W('yapabilen') - .1, c[8] + .1, (640, 430), 'çocuk: yapıyor', cam, YESIL, 52)]))

    # 8) Biyologlar: basit bir gen özelliği değil.
    P.append(Plan(c[8], c[9], IKIZ, [(c[8], 640, 900, 1.05), (c[9], 640, 960, 1.0)],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('basit') - .1, c[9] + .1, (640, 180), 'basit gen özelliği değil', cam, KOYU, 56)]))

    # 9) Bazı insanlar alıştırmayla öğrenebiliyor.
    P.append(Plan(c[9], c[10], ODA, [(c[9], 640, 960, 1.2), (c[10], 640, 880, 1.4)], karakterler=[emre(hareket='kahkaha')],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('alıştırmayla') - .1, c[10] + .1, (640, 330), 'alıştırma', cam, YESIL, 66)]))

    # 10) Döngü: kancadaki kadraj. Suçu genlerine atma.
    P.append(Plan(c[10], son, ODA, [(c[10], 600, 820, 1.75), (son, 600, 900, 1.5)], karakterler=[emre()],
        efektler=[lambda o, t, cam: ef_etiket(o, t, W('genlerine') - .2, son + 1, (640, 420), 'genlerin suçu yok', cam, MAVI, 58)]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:-1]]
    cues += [{'t': round(W('imkânsız') + .05, 3), 'type': 'boom'}]
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'dil rulo', 'dev': 'genetik', 'alt': 'mi gerçekten?', 'until': 1.6, 'y': .52},
        'altyazi_gizle': [(0, 1.6)],
        'sarsinti': [(W('imkânsız') + .05, 8)],
        'kartlar': [(W('basit') - .3, c[9] - .05, 'PBS NewsHour', 'dil rulo tek genle açıklanamıyor', .58)],
        'altyazi_y': .71,
        'cues': cues,
    }
