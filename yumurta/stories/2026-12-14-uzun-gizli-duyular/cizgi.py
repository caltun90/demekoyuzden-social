# Kaç duyun var? Beş değil: bedeninin gizli duyuları, beş sayıyla (uzun video, 14 Aralık 2026, çizgi stili 16:9).
# Her satır bir plan; bölüm başında başlık kartı + whoosh, her bölümde kaynak kartı ve "BU NEDEN ÖNEMLİ?" kartı.
# Görseller 14 Aralık'ta ChatGPT (Chrome) ile çizildi.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', 'cizgi'))
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, ef_patlama, ef_yukselen, ef_koku
from yardimci import ef_etiket, ef_yol_akis, ef_donen_yay

ASPECT = '16:9'
SALON, ICK, LUNA, PARK = 'salon-aksam.png', 'ic-kulak-kanallar.png', 'lunapark-fincan.png', 'park-yaz.png'
KAS, MERD, UCAK, DAG = 'kas-igcigi.png', 'merdiven-gece.png', 'ucak-ici.png', 'ucak-dag.png'
CILEK, HAYALET, RETINA = 'cilek-masa.png', 'hayalet-cilek.png', 'goz-retina.png'
EVG, BURUN = 'ev-giris.png', 'burun-kesit.png'
YER = 1720                          # ayak hizası (dünya pikseli; 2880x1920)
# Görsellere göre ayarlanan noktalar (dünya pikseli)
KANAL = (1320, 600)                 # ic-kulak: üç kanalın ortası
KANAL_UST, KANAL_ARKA, KANAL_YAN = (1430, 250), (780, 610), (1910, 430)
SIVI_YOL = [(1250, 730), (1130, 250), (1430, 110), (1670, 370), (1550, 850)]
ZAR, ORTA, BORU = (260, 1160), (565, 1090), (300, 1780)       # ic-kulak solu: kulak zarı, orta kulak, boru (aşağı)
SALYANGOZ = (2090, 1390)
IGCIK, TENDON = (1000, 830), (1980, 1500)                  # kas-igcigi
CILEK_N = (1420, 1000)              # çileğin ortası
HAYALET_N = (1420, 800)
KONI = (2270, 760)                  # retina büyütme dairesi
GOZ_ISIK = [(0, 1000), (560, 1000), (1100, 1000), (1570, 1000)]
KOKU_YOL = [(160, 1550), (530, 1310), (890, 1060), (1250, 880)]
KOKU_HUC, BEYIN = (1430, 730), (1790, 370)
KAHVE = (2330, 600)                # ev-giris: mutfaktaki cezve/kahve


def kur(s):
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .6
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    from motor import tr_lower

    def WL(i, kelime):                                          # i. satırdaki kelimenin başlangıcı
        a, b = s.lines[i]['start'] - .05, s.lines[i]['end'] + .05
        for w in s.words:
            if a <= w['start'] <= b and tr_lower(w['word']).strip('.,:;!?"\'') .startswith(tr_lower(kelime)): return w['start']
        raise KeyError(f'{i}: {kelime}')
    P, kartlar, cues, sars = [], [], [], []

    def emre(poz='dur', x=1440, h=900, y=YER, **kw):
        return K('emre', poz, x=x, y=y, h=h, **kw)

    def gen(cx=1440, cy=960, z0=1.0, z1=1.07, dx=0):            # geniş plan, yavaş itme
        return lambda a, b: [(a, cx, cy, z0), (b, cx + dx, cy, z1)]

    def yak(p, z0=1.5, z1=1.7, dy=0):                          # yakın plan: noktaya it
        return lambda a, b: [(a, p[0], p[1] + dy, z0), (b, p[0], p[1] + dy, z1)]

    def kay(p0, p1, z=1.4):                                     # bir noktadan ötekine kaydır
        return lambda a, b: [(a, p0[0], p0[1], z), (b, p1[0], p1[1], z)]

    def plan(i, bg, kam, ch=(), ef=(), karart=0.0, t0=None, t1=None, j=None):
        a = c[i] if t0 is None else t0; b = c[(j or i) + 1] if t1 is None else t1
        P.append(Plan(a, b, bg, kam(a, b), karakterler=list(ch), efektler=list(ef), karart=karart))

    def et(i, xy, yazi, d=.3, t0=None, size=58, j=None):
        a = (c[i] + d) if t0 is None else t0
        return lambda o, t, cam: ef_etiket(o, t, a, c[(j or i) + 1] - .05, xy, yazi, cam, size=size)

    def baslik(i, bas, alt):
        kartlar.append((c[i] + .1, min(c[i + 1] + 1.5, c[i] + 3.4) - .05, bas, alt, .24)); cues.append({'t': round(c[i], 3), 'type': 'whoosh'})

    def kaynak(i, bas, alt, j=None):
        kartlar.append((c[i] + .3, c[(j or i) + 1] - .08, bas, alt, .08))

    def onem(i, alt):                                           # "Bu neden önemli?" satırı i, cevabı i+1
        kartlar.append((c[i] + .05, c[i + 2] - .08, 'BU NEDEN ÖNEMLİ?', alt, .10)); cues.append({'t': round(c[i], 3), 'type': 'whoosh'})

    def akis(i, yol, renk=(90, 190, 255), hiz=.8, n=7, r=20, d=.2, j=None):
        return lambda o, t, cam: ef_yol_akis(o, t, c[i] + d, c[(j or i) + 1] - .05, yol, cam, n=n, hiz=hiz, renk=renk, r=r)

    def ok(i, p0, p1, yazi=None, renk=(255, 90, 70), t0=None, yy=None, kalin=16):
        a = (c[i] + .25) if t0 is None else t0
        return lambda o, t, cam: ef_ok(o, t, a, c[i + 1] - .05, p0, p1, yazi, cam, renk=renk, yazi_yeri=yy, kalin=kalin)

    def vurgu(i, kutu, renk=(255, 214, 64), t0=None, j=None):
        a = (c[i] + .3) if t0 is None else t0
        return lambda o, t, cam: ef_vurgu(o, t, a, c[(j or i) + 1] - .05, kutu, cam, renk=renk)

    def don(i, mer, rx=420, ry=150, hiz=2.2, renk=(255, 214, 64), j=None):
        return lambda o, t, cam: ef_donen_yay(o, t, c[i] + .1, c[(j or i) + 1] - .05, mer, rx, ry, cam, hiz=hiz, renk=renk)

    def koku(i, pts, renk=(170, 220, 90)):
        return lambda o, t, cam: ef_koku(o, t, pts, c[i] + .2, c[i + 1] - .1, renk=renk, cam=cam)

    def kutu(p, w=300, h=220):
        return (p[0] - w, p[1] - h, p[0] + w, p[1] + h)

    MAVI, SARI, KIRMIZI, YESIL = (90, 190, 255), (255, 214, 64), (255, 90, 70), (120, 220, 120)
    # ---------------------------------------------------------------- GİRİŞ (0-8)
    bs = WL(0, 'çok')
    P.append(Plan(0, c[1], SALON, [(0, 1440, 1000, 1.25), (bs, 1440, 990, 1.32), (c[1], 1440, 980, 1.36)],
                  karakterler=[emre([(0, 'burun'), (bs, 'saskin')], x=1440, h=860, hareket='nefes')],
                  efektler=[lambda o, t, cam: ef_patlama(o, t, bs, (1440, 900), 90, cam)]))
    sars.append((bs, 18)); cues.append({'t': round(bs, 3), 'type': 'boom'})
    sek = [WL(1, w) - .05 for w in ('görme', 'işitme', 'koklama', 'tatma', 'dokunma')]
    plan(1, SALON, gen(1440, 1000, 1.05, 1.12), [emre('dur', x=1000)],
         [et(1, (1500 + 260 * (k % 2), 520 + 190 * k), w, t0=sek[k], size=56) for k, w in enumerate(['görme', 'işitme', 'koklama', 'tatma', 'dokunma'])])
    plan(2, SALON, yak((1440, 1100), 1.5, 1.7), [emre('burun', x=1440, h=900)])
    plan(3, SALON, yak((1440, 900), 1.9, 2.1), [emre('burun', x=1440, h=900)], [et(3, (1800, 700), '?', size=90)])
    plan(4, SALON, gen(1440, 1000, 1.2, 1.28), [emre('kasin', x=1440)],
         [et(4, (1000 + 300 * k, 500), w + '', t0=WL(4, w), size=50) for k, w in enumerate(['görmedin', 'duymadın', 'koklamadın', 'tatmadın'])])
    plan(5, SALON, yak((1440, 900), 1.8, 2.0), [emre('burun', x=1440)], [vurgu(5, (1300, 640, 1600, 860), YESIL)])
    plan(6, SALON, gen(1440, 1000, 1.05, 1.1), [emre('saskin', x=1440)])
    kartlar.append((c[6] + .3, c[7] - .1, '5 sayı', 'bedeninin gizli duyuları', .10))
    m = [WL(7, w) - .05 for w in ('üç', 'sıfır', 'iki', 'otuz', 'birkaç')] + [c[8]]
    for bg, cam, a, b in zip([ICK, KAS, DAG, CILEK, BURUN], [(1260, 600, 1.2), (1440, 900, 1.1), (1440, 960, 1.05), (1440, 1000, 1.2), (1300, 800, 1.1)], m, m[1:]):
        P.append(Plan(a if a > c[7] else c[7], b, bg, [(a, cam[0], cam[1], cam[2]), (b, cam[0], cam[1], cam[2] + .08)]))
        cues.append({'t': round(a, 3), 'type': 'whoosh'})
    P[-5].t0 = c[7]
    plan(8, SALON, gen(1440, 1000, 1.1, 1.18), [emre('dur', x=1440)])

    # ---------------------------------------------------------------- 1. ÜÇ (9-27)
    baslik(9, '1. sayı: 3', 'iç kulaktaki üç kanal')
    plan(9, PARK, gen(1440, 960, 1.0, 1.06))
    plan(10, PARK, gen(1440, 1000, 1.1, 1.18), [emre('basi-donen', x=1440, hareket='uc')], [don(10, (1440, 800), 380, 120)])
    plan(11, SALON, gen(1440, 1000, 1.1, 1.0), [emre('basi-donen', x=1440)], [don(11, (1440, 650), 900, 260, 1.2, MAVI)])
    plan(12, SALON, gen(1440, 960, 1.0, 1.05), [], [et(12, (1440, 500), 'duvarlar yerinde')])
    plan(13, ICK, gen(1260, 700, 1.0, 1.1), [], [vurgu(13, (KANAL[0] - 520, KANAL[1] - 420, KANAL[0] + 520, KANAL[1] + 380))])
    ka = [WL(14, w) for w in ('sallamayı', 'eğmeyi', 'çevirmeyi')]
    plan(14, ICK, yak(KANAL, 1.35, 1.45), [], [vurgu(14, kutu(p, 220, 160), r, t0=a) for p, r, a in zip([KANAL_UST, KANAL_ARKA, KANAL_YAN], [SARI, MAVI, KIRMIZI], ka)])
    plan(15, ICK, yak(KANAL, 1.5, 1.65), [], [akis(15, SIVI_YOL, MAVI, .5, 8)])
    plan(16, ICK, yak(KANAL, 1.65, 1.8), [], [akis(16, SIVI_YOL, MAVI, .9, 8), et(16, (KANAL[0], KANAL[1] + 420), 'sıvı geride kalır')])
    plan(17, ICK, gen(1260, 700, 1.1, 1.18), [], [et(17, (KANAL[0], 250), '"dönüyorum"', size=64)])
    plan(18, PARK, gen(1440, 1000, 1.15, 1.25), [emre('basi-donen', x=1440, hareket='uc')], [don(18, (1440, 800), 380, 120, 3.0)])
    du = WL(19, 'durursun')
    plan(19, PARK, yak((1440, 1000), 1.4, 1.5), [emre([(0, 'basi-donen'), (du, 'saskin')], x=1440)],
         [lambda o, t, cam: ef_patlama(o, t, du, (1440, 800), 80, cam)])
    sars.append((du, 16)); cues.append({'t': round(du, 3), 'type': 'boom'})
    plan(20, ICK, yak(KANAL, 1.5, 1.7), [], [akis(20, SIVI_YOL[::-1], MAVI, .9, 8), et(20, (KANAL[0], KANAL[1] + 420), 'sıvı hâlâ akıyor', d=.8)])
    plan(21, SALON, yak((1440, 900), 1.6, 1.8), [emre('basi-donen', x=1440)],
         [et(21, (1100, 600), 'göz: duruyoruz', t0=c[21] + .2), et(21, (1800, 800), 'kulak: dönüyoruz', t0=WL(21, 'iç'))])
    plan(22, SALON, gen(1440, 1000, 1.2, 1.1), [emre('basi-donen', x=1440)], [don(22, (1440, 650), 900, 260, 1.6, MAVI)])
    plan(23, ICK, gen(1260, 700, 1.0, 1.06), [], [et(23, (KANAL[0], 250), 'iki doğru ölçüm çarpışıyor', size=54)])
    plan(24, LUNA, gen(1440, 960, 1.0, 1.08), [emre('basi-donen', x=2300, h=850, hareket='uc')], [don(24, (1300, 900), 600, 200, 2.4)])
    plan(25, ICK, gen(1260, 700, 1.05, 1.15))
    kaynak(25, 'denge duyusu (vestibüler sistem)', 'Live Science; Cleveland Clinic')
    plan(26, MERD, gen(1440, 960, 1.0, 1.06), karart=.0)
    plan(27, MERD, gen(1440, 960, 1.06, 1.14), [emre('dur', x=1100, h=880)])
    onem(26, 'düşmeden yürümeni üç kanal sağlar')

    # ---------------------------------------------------------------- 2. SIFIR (28-46)
    baslik(28, '2. sayı: 0', 'burnunu bulurken kullandığın göz')
    plan(28, SALON, gen(1440, 1000, 1.05, 1.12), [emre('burun', x=1440)])
    plan(29, SALON, yak((1440, 820), 2.0, 2.2), [emre('burun', x=1440)], [et(29, (1750, 650), '0 göz', size=70)])
    plan(30, SALON, yak((1440, 1000), 1.5, 1.6), [emre('burun', x=1440)], [et(30, (1800, 700), '?', size=90)])
    plan(31, KAS, gen(1440, 900, 1.0, 1.08), [], [vurgu(31, kutu(IGCIK, 380, 200))])
    plan(32, KAS, yak(IGCIK, 1.5, 1.7), [], [et(32, (IGCIK[0], IGCIK[1] - 330), 'kas iğciği: uzunluk + hız')])
    plan(33, KAS, yak(TENDON, 1.5, 1.7), [], [et(33, (TENDON[0], TENDON[1] - 330), 'kirişteki algılayıcı: kuvvet')])
    plan(34, KAS, gen(1440, 900, 1.05, 1.15), [], [akis(34, [IGCIK, (1600, 600), (2000, 300)], SARI, .9, 7), akis(34, [TENDON, (2300, 700), (2100, 300)], SARI, .9, 5)])
    plan(35, SALON, gen(1440, 1000, 1.1, 1.2), [emre('burun', x=1440)])
    kaynak(35, 'propriosepsiyon', 'vücut konumu duyusu')
    plan(36, SALON, gen(1440, 1000, 1.15, 1.25), [emre('eller', x=1440)])
    plan(37, KAS, gen(1440, 900, 1.0, 1.06))
    kaynak(37, 'Charles Sherrington', '1900\'lerin başı, terimi koydu')
    plan(38, MERD, gen(1440, 960, 1.0, 1.06), karart=.1)
    plan(39, MERD, gen(1440, 960, 1.06, 1.12), [emre('titre', x=1440, hareket='titre')], karart=.1)
    kaynak(39, 'Tuthill ve Azim, Washington Üniv.', 'propriosepsiyon özeti')
    plan(40, MERD, yak((1440, 1100), 1.4, 1.5), [emre('titre', x=1440, hareket='titre')], karart=.1)
    plan(41, SALON, gen(1440, 1000, 1.05, 1.12), [emre('kasin', x=1440)], [et(41, (1440, 450), 'her hareketi gözle izleyerek')])
    so = WL(42, 'sönünce')
    plan(42, MERD, gen(1440, 960, 1.1, 1.18), [emre('titre', x=1440, hareket='titre')], karart=.1)
    P.append(Plan(so, c[43], MERD, [(so, 1440, 960, 1.18), (c[43], 1440, 960, 1.2)], karakterler=[emre('titre', x=1440, hareket='titre')], karart=.55))
    P[-2].t1 = so
    plan(43, MERD, gen(1440, 960, 1.0, 1.08), [emre('dur', x=1100, h=880)], karart=.35)
    ca, ay, pa = [WL(45, w) - .05 for w in ('çatal', 'ayağın', 'parmağın')]
    plan(44, SALON, gen(1440, 1000, 1.05, 1.1), [emre('dur', x=1440)])
    plan(45, SALON, gen(1440, 1000, 1.1, 1.16), [emre('dur', x=1440)], t1=ay)
    plan(45, MERD, gen(1440, 960, 1.1, 1.16), [emre('dur', x=1100, h=880)], t0=ay, t1=pa)
    plan(45, SALON, yak((1440, 820), 1.8, 2.0), [emre('burun', x=1440)], t0=pa)
    onem(44, 'çatal ağzına bu sessiz duyuyla ulaşır')
    plan(46, DAG, gen(1440, 1100, 1.1, 1.0))
    cues.append({'t': round(c[46], 3), 'type': 'whoosh'})

    # ---------------------------------------------------------------- 3. 2.400 METRE (47-63)
    baslik(47, '3. sayı: 2.400 metre', 'uçaktaki kabin basıncı')
    plan(47, DAG, gen(1440, 960, 1.0, 1.08))
    plan(48, DAG, kay((900, 900), (1900, 900), 1.3), [], [et(48, (900, 600), '~10 km', size=64)])
    plan(49, DAG, yak((2000, 700), 1.3, 1.45), [], [et(49, (2000, 500), 'seyrek hava')])
    plan(50, UCAK, gen(1440, 960, 1.0, 1.08), [emre('kulak-tut', x=1700, h=880)])
    plan(51, DAG, yak((2000, 650), 1.2, 1.35), [], [et(51, (2000, 380), 'en fazla ~2.400 m (8.000 ft)', size=56)])
    kaynak(51, 'ABD havacılık kuralı 14 CFR 25.841', 'kabin basınç irtifası en fazla 8.000 ft')
    plan(52, UCAK, gen(1440, 960, 1.08, 1.16), [emre('kulak-tut', x=1700, h=880)])
    plan(53, ICK, yak(ORTA, 1.6, 1.8), [], [vurgu(53, kutu(ORTA, 200, 180), SARI)])
    plan(54, ICK, kay(ORTA, BORU, 1.5), [], [et(54, (BORU[0] + 300, BORU[1] - 100), 'östaki borusu', d=.8)])
    plan(55, ICK, yak(ZAR, 1.7, 1.9), [], [ok(55, (ZAR[0] + 300, ZAR[1] - 260), (ZAR[0] + 40, ZAR[1] - 40), 'basınç', KIRMIZI)])
    plan(56, ICK, yak(BORU, 1.5, 1.6), [], [vurgu(56, kutu(BORU, 160, 160), KIRMIZI)])
    plan(57, UCAK, yak((1700, 900), 1.5, 1.7), [emre('kulak-tut', x=1700, h=880)])
    pi = WL(58, 'pıt')
    plan(58, ICK, yak(BORU, 1.4, 1.55), [], [akis(58, [BORU, ORTA], MAVI, 1.0, 6), lambda o, t, cam: ef_patlama(o, t, pi, ORTA, 70, cam)])
    cues.append({'t': round(pi, 3), 'type': 'boom'})
    plan(59, ICK, yak(ZAR, 1.4, 1.5), [], [et(59, (ZAR[0], ZAR[1] - 330), 'iki taraf eşit')])
    plan(60, UCAK, gen(1440, 960, 1.1, 1.18), [emre('kulak-tut', x=1700, h=880)])
    plan(61, UCAK, gen(1440, 960, 1.0, 1.06), [emre('kulak-tut', x=1700, h=880)])
    plan(62, UCAK, yak((1700, 900), 1.3, 1.45), [emre('kulak-tut', x=1700, h=880)])
    onem(61, 'yutkunmak boruyu açmanın en kolay yolu')
    plan(63, HAYALET, gen(1440, 960, 1.0, 1.08))
    cues.append({'t': round(c[63], 3), 'type': 'whoosh'})

    # ---------------------------------------------------------------- 4. OTUZ SANİYE (64-83)
    baslik(64, '4. sayı: 30 saniye', 'gözün yorulunca ne görür?')
    plan(64, CILEK, gen(1440, 1000, 1.0, 1.06))
    plan(65, CILEK, yak(CILEK_N, 1.4, 1.9), [], [et(65, (CILEK_N[0] + 520, CILEK_N[1] + 150), '30 saniye bak', size=60)])
    cv = WL(66, 'beyaz')
    plan(66, CILEK, yak(CILEK_N, 1.9, 2.0), [], t1=cv)
    plan(66, HAYALET, gen(1440, 960, 1.0, 1.04), [], t0=cv)
    cues.append({'t': round(cv, 3), 'type': 'whoosh'})
    plan(67, HAYALET, yak(HAYALET_N, 1.2, 1.4))
    plan(68, HAYALET, kay((1240, 960), (1640, 960), 1.2))
    plan(69, HAYALET, gen(1440, 960, 1.0, 1.08), [emre('saskin', x=2350, h=850)])
    plan(70, RETINA, gen(1440, 960, 1.0, 1.06), [], [akis(70, GOZ_ISIK, SARI, .8, 6)])
    ko = [WL(71, w) for w in ('kırmızıya', 'yeşile', 'maviye')]
    plan(71, RETINA, yak(KONI, 1.4, 1.55), [], [et(71, (KONI[0] - 300 + 300 * k, KONI[1] - 380), w, t0=a, size=50) for k, (w, a) in enumerate(zip(['kırmızı', 'yeşil', 'mavi'], ko))])
    kaynak(71, 'retinada üç tür koni', 'Science News Explores; Science Buddies')
    plan(72, RETINA, yak(KONI, 1.6, 1.75), [], [vurgu(72, kutu(KONI, 260, 200), KIRMIZI), et(72, (KONI[0], KONI[1] - 300), 'kırmızı koniler yoruldu')])
    plan(73, CILEK, yak(CILEK_N, 1.3, 1.4), [], [et(73, (CILEK_N[0], CILEK_N[1] - 420), 'beyaz ışık = bütün renkler')])
    plan(74, HAYALET, yak(HAYALET_N, 1.3, 1.45), [], [et(74, (HAYALET_N[0], HAYALET_N[1] - 420), 'kırmızısız beyaz = mavi yeşil', size=54)])
    plan(75, HAYALET, gen(1440, 960, 1.05, 1.12))
    kaynak(75, 'ardıl görüntü', 'koni yorgunluğu')
    plan(76, HAYALET, gen(1440, 960, 1.12, 1.18), [], [et(76, (1440, 500), 'yeşil yaprak = pembe mor', size=56)])
    plan(77, HAYALET, gen(1440, 960, 1.18, 1.05), karart=.0)
    sn = [WL(78, w) - .05 for w in ('beş', 'on', 'otuz', 'altmış')]
    plan(78, CILEK, gen(1440, 1000, 1.05, 1.12), [], [et(78, (900 + 380 * k, 450), w, t0=a, size=56) for k, (w, a) in enumerate(zip(['5 sn', '10 sn', '30 sn', '60 sn'], sn))])
    plan(79, HAYALET, gen(1440, 960, 1.0, 1.1))
    plan(80, CILEK, gen(1440, 1000, 1.0, 1.06))
    plan(81, HAYALET, gen(1440, 960, 1.05, 1.12), [emre('kasin', x=2350, h=850)])
    onem(80, 'gördüğün renk gözünün yorgunluğuna da bağlı')
    plan(82, RETINA, gen(1440, 960, 1.05, 1.0))
    plan(83, EVG, gen(1440, 960, 1.0, 1.08))
    cues.append({'t': round(c[83], 3), 'type': 'whoosh'})

    # ---------------------------------------------------------------- 5. BİRKAÇ NEFES (84-99)
    baslik(84, '5. sayı: birkaç nefes', 'kendi evinin kokusu')
    plan(84, EVG, gen(1440, 960, 1.0, 1.06))
    plan(85, EVG, gen(1440, 1000, 1.05, 1.12), [emre('saskin', x=900, h=880)], [koku(85, [KAHVE, (1800, 800), (1300, 700), (1000, 650)])])
    plan(86, SALON, gen(1440, 1000, 1.05, 1.12), [emre('kasin', x=1440)])
    plan(87, SALON, gen(1440, 1000, 1.12, 1.18), [emre('kasin', x=1440)], [koku(87, [(400, 1200), (800, 900), (1200, 700), (1600, 600)], (200, 200, 150))])
    plan(88, BURUN, gen(1300, 900, 1.0, 1.08), [], [akis(88, KOKU_YOL, YESIL, .6, 7), vurgu(88, kutu(KOKU_HUC, 220, 150), YESIL, t0=c[88] + .8)])
    plan(89, BURUN, yak(BEYIN, 1.4, 1.55), [], [et(89, (BEYIN[0], BEYIN[1] + 380), 'değişmiyor: önemsiz')])
    plan(90, BURUN, gen(1300, 900, 1.08, 1.15), [], [akis(90, KOKU_YOL, YESIL, .3, 4)])
    kaynak(90, 'koku alışması birkaç nefeste', 'Mental Floss; Healthline')
    plan(91, SALON, gen(1440, 1000, 1.1, 1.18), [emre('burun', x=1440)], [et(91, (1440, 450), 'burun körlüğü', size=64)])
    plan(92, BURUN, yak(KOKU_HUC, 1.4, 1.5), [], [akis(92, KOKU_YOL, YESIL, .25, 3)])
    plan(93, BURUN, gen(1300, 900, 1.05, 1.12))
    kaynak(93, 'Pamela Dalton', 'koku araştırmacısı')
    du2 = WL(94, 'kahve')
    plan(94, EVG, yak(KAHVE, 1.4, 1.55), [], [et(94, (KAHVE[0] - 300, KAHVE[1] - 380), 'duman: yeni!', t0=c[94] + .2, size=56),
                                            et(94, (KAHVE[0], KAHVE[1] - 230), 'kahve: hep aynı', t0=du2, size=50)])
    plan(95, EVG, gen(1440, 1000, 1.0, 1.08), [emre('saskin', x=900, h=880)])
    plan(96, BURUN, yak(KOKU_HUC, 1.3, 1.45), [], [akis(96, KOKU_YOL, YESIL, .9, 8)])
    plan(97, SALON, gen(1440, 1000, 1.05, 1.12), [emre('kasin', x=1440)], [koku(97, [(1440, 900), (1700, 750), (2100, 700)], (230, 170, 230))])
    plan(98, EVG, gen(1440, 1000, 1.0, 1.06))
    plan(99, EVG, gen(1440, 1000, 1.06, 1.12), [emre('saskin', x=900, h=880)])
    onem(98, 'fark etmediğin koku yok demek değil')

    # ---------------------------------------------------------------- KAPANIŞ (100-112)
    cues.append({'t': round(c[100], 3), 'type': 'whoosh'})
    plan(100, SALON, gen(1440, 1000, 1.0, 1.06), [emre('dur', x=1440)])
    kartlar.append((c[100] + .2, c[101] - .05, 'kaç duyun var?', 'sayalım', .10))
    plan(101, SALON, gen(1440, 1000, 1.06, 1.1), [emre('dur', x=1000)],
         [et(101, (1500 + 260 * (k % 2), 520 + 190 * k), w, t0=WL(101, w), size=56) for k, w in enumerate(['görme', 'işitme', 'koklama', 'tatma', 'dokunma'])])
    plan(102, ICK, gen(1260, 700, 1.0, 1.08), [], [et(102, (1260, 250), '+ denge (6)', size=64)])
    plan(103, KAS, gen(1440, 900, 1.0, 1.08), [], [et(103, (1440, 300), '+ vücut konumu (7)', size=64)])
    plan(104, SALON, gen(1440, 1000, 1.08, 1.14), [emre('dur', x=1440)], [et(104, (1440, 450), '+ sıcaklık (8)  + ağrı (9)', size=60)])
    plan(105, SALON, gen(1440, 1000, 1.14, 1.2), [emre('saskin', x=1440)])
    kaynak(105, 'John M. Henshaw', 'A Tour of the Senses, JHU Press: 9 duyu')
    plan(106, SALON, gen(1440, 1000, 1.2, 1.25), [emre('saskin', x=1440)], [et(106, (1440, 450), '20+', size=90)])
    plan(107, SALON, gen(1440, 1000, 1.25, 1.3), [emre('kasin', x=1440)], [et(107, (1440, 450), 'açlık · susuzluk · kalp atışı', size=54)])
    plan(108, SALON, gen(1440, 1000, 1.1, 1.05), [emre('dur', x=1440)])
    plan(109, SALON, yak((1440, 900), 1.6, 1.8), [emre('saskin', x=1440)], [et(109, (1800, 600), '5', size=90)])
    m = [WL(110, w) - .05 for w in ('dengeyi', 'konumu', 'basıncı', 'değişimi')] + [c[111]]
    for bg, cam, a, b in zip([ICK, KAS, UCAK, BURUN], [(1260, 600, 1.1), (1440, 900, 1.1), (1440, 960, 1.05), (1300, 900, 1.05)], [c[110]] + m[1:4], m[1:]):
        P.append(Plan(a, b, bg, [(a, cam[0], cam[1], cam[2]), (b, cam[0], cam[1], cam[2] + .08)]))
        cues.append({'t': round(a, 3), 'type': 'whoosh'})
    plan(111, SALON, yak((1440, 1000), 1.3, 1.5), [emre('burun', x=1440)])
    plan(112, SALON, lambda a, b: [(a, 1440, 1000, 1.5), (b, 1440, 1000, 1.3)], [emre('dur', x=1440)])

    P.sort(key=lambda p: p.t0)
    cues = sorted({round(q['t'], 2): q for q in cues if q['t'] > .5}.values(), key=lambda q: q['t'])
    return {
        'aspect': ASPECT,
        'planlar': P,
        'sure': son,
        'kapak': {'dev': '5 değil', 'alt': 'kaç duyun var?', 'until': 1.9, 'y': .10},
        'sarsinti': sars,
        'kartlar': kartlar,
        'altyazi_y': .86,
        'cues': cues,
    }
