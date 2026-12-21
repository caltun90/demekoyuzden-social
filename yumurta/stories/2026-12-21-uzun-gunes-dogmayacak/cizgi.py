# Bugün güneş batıyor ve 65 gün doğmayacak: kutup gecesinde vücuduna ne olur? (uzun video, 21 Aralık 2026, çizgi stili 16:9, "sen olsaydın").
# Gündem: 21 Aralık kış gündönümü, yılın en uzun gecesi (Sinop). 8 yeni görsel 21 Aralık'ta ChatGPT (Chrome) ile çizildi,
# ekran yakalama yoluyla alındı; diğer mekânlar arkaplan/ klasöründen yeniden kullanıldı.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', 'cizgi'))
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, ef_patlama, ef_yukselen, ef_dalga
from yardimci import ef_etiket, ef_yol_akis, ef_donen_yay

ASPECT = '16:9'
KAPAK, KASABA, DUNYA, FENER = 'kapak-gunes-dogmayacak.png', 'kutup-kasaba-mavi.png', 'dunya-egiklik.png', 'el-feneri-masa.png'
BEYIN, REN, MEYDAN, DOGUS = 'beyin-saat.png', 'ren-geyigi-gece.png', 'kutup-sehir-mumlar.png', 'kutup-gunes-donus.png'
GOZ, YATAK, SALON, CILT_HAVA = 'goz-retina.png', 'yatak-odasi-gece.png', 'salon-aksam.png', 'cilt-hava-kesit.png'
LAB, SOKAK = 'lab-masa.png', 'kis-sokak.png'
YER = 1800
# Görsellere göre noktalar (dünya pikseli; 1536x1024 görsel = 2880x1920 dünya; lab-masa dikey: 1280x1920)
SON_GUNES, EMRE_YUZ, EMRE_EL = (1850, 1330), (840, 820), (1300, 1260)
GUNES, DUNYA_M, KUTUP = (160, 960), (2020, 960), (2310, 370)
SAAT, EPIFIZ, GOZ_B = (1492, 712), (1780, 660), (840, 1020)
IS_YOL = [(900, 1000), (1150, 990), (1350, 950), (1450, 830), (1492, 760)]
RETINA, ISIN = (2280, 760), (700, 960)
SOL_LEKE, SAG_LEKE = (760, 1100), (2040, 1000)
UFUK, KLAMBA = (1440, 840), (830, 600)
REN_BAS, LIKEN = (1645, 1194), (1727, 1586)
ATES, KIZAK = (1841, 1460), (600, 1400)
DOGAN = (1727, 1217)
PENCERE, ABAJUR = (2280, 360), (340, 520)
SALON_LAMBA = (2708, 440)
LABX = (800, 1000)


def kur(s):
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .6
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    from motor import tr_lower

    def WL(i, kelime):
        a, b = s.lines[i]['start'] - .05, s.lines[i]['end'] + .05
        for w in s.words:
            if a <= w['start'] <= b and tr_lower(w['word']).strip('.,:;!?"\'') .startswith(tr_lower(kelime)): return w['start']
        raise KeyError(f'{i}: {kelime}')
    P, kartlar, cues, sars = [], [], [], []

    def emre(poz='dur', x=1440, h=900, y=YER, **kw):
        return K('emre', poz, x=x, y=y, h=h, **kw)

    def gen(cx=1440, cy=960, z0=1.0, z1=1.07, dx=0):
        return lambda a, b: [(a, cx, cy, z0), (b, cx + dx, cy, z1)]

    def yak(p, z0=1.5, z1=1.7, dy=0):
        return lambda a, b: [(a, p[0], p[1] + dy, z0), (b, p[0], p[1] + dy, z1)]

    def kay(p0, p1, z=1.4):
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

    def varsayim(i, alt, j=None):
        kartlar.append((c[i] + .2, c[(j or i) + 1] - .08, 'VARSAYIM', alt, .08))

    def akis(i, yol, renk=(90, 190, 255), hiz=.8, n=7, r=20, d=.2, j=None):
        return lambda o, t, cam: ef_yol_akis(o, t, c[i] + d, c[(j or i) + 1] - .05, yol, cam, n=n, hiz=hiz, renk=renk, r=r)

    def ok(i, p0, p1, yazi=None, renk=(255, 90, 70), t0=None, yy=None, kalin=16, j=None):
        a = (c[i] + .25) if t0 is None else t0
        return lambda o, t, cam: ef_ok(o, t, a, c[(j or i) + 1] - .05, p0, p1, yazi, cam, renk=renk, yazi_yeri=yy, kalin=kalin)

    def vurgu(i, kutu, renk=(255, 214, 64), t0=None, j=None):
        a = (c[i] + .3) if t0 is None else t0
        return lambda o, t, cam: ef_vurgu(o, t, a, c[(j or i) + 1] - .05, kutu, cam, renk=renk)

    def don(i, mer, rx=420, ry=150, hiz=2.2, renk=(255, 214, 64), j=None):
        return lambda o, t, cam: ef_donen_yay(o, t, c[i] + .1, c[(j or i) + 1] - .05, mer, rx, ry, cam, hiz=hiz, renk=renk)

    def yuksel(i, kaynaklar, renk=(255, 140, 70), guc=1.0, boy=260, j=None):
        return lambda o, t, cam: ef_yukselen(o, t, kaynaklar, c[i] + .2, c[(j or i) + 1] - .1, guc=guc, renk=renk, cam=cam, boy=boy)

    def dalga(i, y_alt, y_ust, x0, x1, renk=(255, 120, 60), j=None):
        return lambda o, t, cam: ef_dalga(o, t, c[i] + .2, c[(j or i) + 1] - .1, y_alt, y_ust, x0, x1, renk=renk, cam=cam)

    def pat(at, xy, r=90):
        sars.append((at, 14)); cues.append({'t': round(at, 3), 'type': 'boom'})
        return lambda o, t, cam: ef_patlama(o, t, at, xy, r, cam)

    def kutu(p, w=300, h=220):
        return (p[0] - w, p[1] - h, p[0] + w, p[1] + h)

    def lab(i, yazi, size=80, t0=None, z0=1.0, z1=1.06):
        plan(i, LAB, gen(640, 960, z0, z1), [], [et(i, LABX, yazi, t0=t0, size=size)])

    MAVI, SARI, KIRMIZI, YESIL, TURUNCU, MOR = (90, 190, 255), (255, 214, 64), (255, 90, 70), (120, 220, 120), (255, 150, 60), (190, 130, 255)

    # ---------------------------------------------------------------- GİRİŞ (0-11)
    b0 = WL(0, 'altmış')
    P.append(Plan(0, c[1], KAPAK, [(0, 2050, 1150, 1.75), (b0, 2000, 1130, 1.6), (c[1], 1950, 1100, 1.5)]))
    cues.append({'t': round(b0, 3), 'type': 'whoosh'})
    plan(1, SOKAK, gen(1440, 960, 1.0, 1.12), [], [et(1, (1440, 800), 'en uzun gece', t0=WL(1, 'Kuzey'), size=80)])
    plan(2, SOKAK, gen(1440, 960, 1.12, 1.2), [], [et(2, (1440, 850), 'Sinop', size=110)])
    kaynak(2, 'NTV; CNN Türk, 21 Aralık 2026', 'en uzun geceyi Sinop yaşıyor')
    plan(3, SOKAK, kay((1100, 960), (1800, 960), 1.2), [], [et(3, (1440, 850), 'birkaç saat sonra doğacak', size=60)])
    plan(4, KAPAK, yak(SON_GUNES, 1.6, 1.9, -100), [], [et(4, (SON_GUNES[0], SON_GUNES[1] - 380), 'ya hiç doğmasaydı?', size=66)])
    plan(5, KASABA, gen(1440, 960, 1.0, 1.08), [emre('dur', x=900, h=820)])
    varsayim(5, 'iş, kasaba hayatı ve haftalar hikâye', j=6)
    plan(6, KASABA, kay((1100, 900), (1800, 900), 1.2), [], [et(6, (1440, 600), 'Utqiağvik, Alaska', size=72),
                                                           et(6, (1440, 1150), '~5.000 kişi', t0=WL(6, 'nüfusu'), size=64)])
    plan(7, KASABA, yak(KLAMBA, 1.3, 1.45, 300), [emre('saskin', x=1300, h=820)])
    plan(8, KAPAK, yak(SON_GUNES, 1.5, 1.7, -100), [], [et(8, (SON_GUNES[0], SON_GUNES[1] - 380), 'sonraki: ocak sonu', t0=WL(8, 'bir'), size=62)])
    kaynak(8, 'AccuWeather; Fox Weather', '~18 Kasım batar, ~22 Ocak doğar')
    plan(9, KASABA, gen(1440, 960, 1.05, 1.15), [], [et(9, (1440, 760), '~65 gün', t0=WL(9, 'altmış'), size=120)], karart=.15)
    plan(10, BEYIN, gen(1440, 960, 1.0, 1.1), [], [don(10, SAAT, 160, 160, 2.6, KIRMIZI), dalga(10, 1900, 300, 0, 2880, KIRMIZI)])
    plan(11, MEYDAN, gen(1440, 960, 1.0, 1.1), [], [et(11, (1440, 760), 'en çok dışarı çıkanlar', t0=WL(11, 'en'), size=64)])

    # ---------------------------------------------------------------- NASIL OLUYOR (12-25)
    baslik(12, 'NASIL OLUYOR?', 'uzaklık mı, eğiklik mi')
    plan(12, DUNYA, gen(1440, 960, 1.0, 1.05))
    plan(13, DUNYA, kay((900, 960), (1900, 960), 1.15), [], [et(13, (1440, 300), 'uzaklaşıyor mu?', size=66)])
    plan(14, DUNYA, yak(DUNYA_M, 1.3, 1.45), [], [et(14, (1500, 450), 'tam tersi', size=96)])
    plan(15, DUNYA, gen(1440, 960, 1.05, 1.12), [], [et(15, (1440, 300), 'ocakta en yakın', t0=WL(15, 'ocak'), size=72)])
    kaynak(15, 'OpenStax Astronomy 2e', 'Dünya Güneş\'e ocak başında en yakın')
    plan(16, SOKAK, gen(1440, 960, 1.1, 1.18), [emre('titre', x=1440, h=1050, hareket='titre')])
    plan(17, DUNYA, yak(DUNYA_M, 1.25, 1.4), [], [et(17, (1450, 450), 'eğiklik', t0=WL(17, 'eğiklik'), size=100)])
    plan(18, DUNYA, yak(DUNYA_M, 1.4, 1.55), [], [et(18, (1450, 450), '23,5°', t0=WL(18, 'yirmi'), size=110)])
    kaynak(18, 'OpenStax Astronomy 2e', 'eksen eğikliği yaklaşık 23,5°')
    plan(19, DUNYA, yak(KUTUP, 1.5, 1.65, 250), [], [vurgu(19, kutu(KUTUP, 260, 140), SARI), et(19, (KUTUP[0] - 200, KUTUP[1] + 520), 'kuzey öteye bakıyor', size=56)])
    plan(20, DUNYA, gen(1100, 960, 1.15, 1.25), [], [akis(20, [(500, 760), (1100, 760), (1750, 760)], SARI, 1.2, 8, 20),
                                                       akis(20, [(500, 1160), (1100, 1160), (1750, 1160)], SARI, 1.2, 8, 20)])
    plan(21, FENER, gen(1440, 960, 1.0, 1.08), [], [vurgu(21, kutu(SOL_LEKE, 260, 220), SARI, t0=WL(21, 'dik'))])
    plan(22, FENER, yak(SAG_LEKE, 1.2, 1.35), [], [vurgu(22, kutu(SAG_LEKE, 520, 360), TURUNCU, t0=WL(22, 'yatık'))])
    plan(23, FENER, gen(1440, 960, 1.08, 1.0), [], [et(23, (1440, 300), 'aynı ışık, daha geniş alan', size=60)])
    plan(24, DUNYA, yak(KUTUP, 1.7, 1.9, 250), [], [et(24, (KUTUP[0] - 150, KUTUP[1] + 500), 'kutup dairesi', size=62)])
    kaynak(24, 'OpenStax Astronomy 2e', 'kutup dairesinde gündönümünde güneş doğmaz')
    plan(25, KASABA, gen(1440, 960, 1.0, 1.1), [emre('dur', x=1000, h=820)])

    # ---------------------------------------------------------------- SON GÜN BATIMI (26-39)
    baslik(26, 'SON GÜN BATIMI', 'kasım ortası')
    plan(26, KAPAK, gen(1440, 1000, 1.05, 1.15))
    plan(27, KAPAK, yak(SON_GUNES, 1.5, 2.0, -100))
    plan(28, YATAK, gen(1440, 960, 1.0, 1.08), [], [pat(WL(28, 'alarmın'), ABAJUR, 100)])
    plan(29, YATAK, yak(PENCERE, 1.5, 1.7, 250), [], [et(29, (PENCERE[0] - 200, PENCERE[1] + 500), 'hâlâ gece', size=72)])
    plan(30, KASABA, gen(1440, 960, 1.0, 1.06), karart=.2)
    plan(31, KASABA, yak(UFUK, 1.2, 1.35))
    plan(32, KASABA, yak(UFUK, 1.35, 1.5), [], [dalga(32, 900, 600, 600, 2300, MAVI), et(32, (1440, 1150), 'soluk mavi aydınlık', t0=WL(32, 'soluk'), size=60)])
    plan(33, KASABA, yak(UFUK, 1.5, 1.6), [], [ok(33, (1440, 1180), (1440, 720), None, SARI, kalin=14), et(33, (1440, 600), 'Güneş ufkun altında', size=58)])
    plan(34, KASABA, gen(1440, 960, 1.1, 1.18), [], [et(34, (1440, 760), 'mavi saat', t0=WL(34, 'mavi'), size=110)])
    kaynak(34, 'Visit Norway; Hurtigruten', 'kutup gecesinde öğle aydınlığı')
    plan(35, KASABA, kay((900, 1000), (2000, 1000), 1.25))
    plan(36, KASABA, gen(1440, 960, 1.15, 1.05), karart=.35)
    plan(37, MEYDAN, yak((1440, 500), 1.3, 1.45, 200))
    plan(38, SOKAK, gen(1440, 960, 1.0, 1.1), [], [et(38, (1440, 820), 'karanlıkta okul', size=66)])
    plan(39, SOKAK, kay((900, 960), (2000, 960), 1.2), [emre('dur', x=1500, h=1050)])

    # ---------------------------------------------------------------- 1. HAFTA: İÇ SAAT (40-60)
    baslik(40, '1. HAFTA', 'iç saat')
    plan(40, YATAK, gen(1440, 960, 1.0, 1.06))
    plan(41, YATAK, gen(1600, 1000, 1.08, 1.15), [emre('battaniye', x=1750, h=900)])
    plan(42, YATAK, gen(1600, 1000, 1.15, 1.2), [emre('kasin', x=1750, h=900)], [et(42, (1750, 650), 'yorgun ama uykusuz', size=58)])
    plan(43, SALON, gen(1440, 960, 1.05, 1.12), [emre('basi-donen', x=1100, h=1150)], [et(43, (1900, 700), 'öğlen uykusu', size=62)])
    plan(44, BEYIN, lambda a, b: [(a, 1440, 960, 1.0), (WL(44, 'minicik'), 1440, 960, 1.0), (b, SAAT[0], SAAT[1] + 100, 1.5)])
    plan(45, BEYIN, yak(SAAT, 1.6, 1.8, 120), [], [et(45, (SAAT[0], SAAT[1] - 330), 'suprakiazmatik çekirdek', size=50)])
    plan(46, BEYIN, yak(SAAT, 1.4, 1.5, 120), [], [et(46, (SAAT[0], SAAT[1] - 330), 'sinyal: sabah ışığı', t0=WL(46, 'sabah'), size=58)])
    plan(47, BEYIN, gen(1300, 900, 1.2, 1.3), [], [akis(47, IS_YOL, SARI, 1.0, 6, 16)])
    plan(48, GOZ, gen(1440, 960, 1.0, 1.08), [], [vurgu(48, kutu(RETINA, 380, 300), SARI, t0=WL(48, 'özel'))])
    plan(49, GOZ, yak(RETINA, 1.4, 1.6), [], [et(49, (RETINA[0] - 100, RETINA[1] - 420), 'melanopsin', t0=WL(49, 'melanopsin'), size=72)])
    kaynak(49, 'Hattar ve ark. 2002, Science', 'melanopsinli hücreler ana saate bağlanır')
    plan(50, BEYIN, gen(1300, 900, 1.15, 1.25), [], [akis(50, IS_YOL, SARI, 1.2, 8, 18), et(50, (SAAT[0], SAAT[1] - 300), '"gündüz oldu"', t0=WL(50, 'gündüz'), size=60)])
    plan(51, GOZ, yak(ISIN, 1.3, 1.45), [], [et(51, (ISIN[0] + 300, ISIN[1] - 380), 'güçlü, mavimsi gün ışığı', size=56)])
    plan(52, SALON, yak(SALON_LAMBA, 1.5, 1.65, 400), [], [et(52, (SALON_LAMBA[0] - 400, SALON_LAMBA[1] + 650), 'lamba: zayıf sinyal', size=58)])
    plan(53, SOKAK, gen(1440, 960, 1.05, 1.12), [], [et(53, (1440, 820), 'bulutlu gün > ev ışığı', size=66)])
    kaynak(53, 'Aydınlatma ölçümleri', 'ev ~100-500 lüks, bulutlu gün 1.000+ lüks')
    plan(54, KASABA, gen(1440, 960, 1.0, 1.06), [], [et(54, (1440, 760), 'sinyal yok', size=90)], karart=.3)
    plan(55, BEYIN, yak(SAAT, 1.5, 1.65, 120), [], [et(55, (SAAT[0], SAAT[1] - 330), 'tam 24 saat değil', size=60)])
    lab(56, '24 sa 11 dk', 96, t0=WL(56, 'yirmi'))
    kaynak(56, 'Czeisler ve ark. 1999, Science', 'insan iç saati ortalama 24 sa 11 dk')
    plan(57, BEYIN, yak(SAAT, 1.4, 1.55, 100), [], [don(57, SAAT, 150, 150, 1.4, TURUNCU)])
    plan(58, GOZ, gen(1440, 960, 1.05, 1.12), [], [akis(58, [(0, 960), (500, 960), (1100, 960), (1560, 960)], SARI, 1.0, 8, 22)])
    plan(59, BEYIN, yak(SAAT, 1.5, 1.7, 100), [], [don(59, SAAT, 150, 150, .7, KIRMIZI)])
    plan(60, YATAK, gen(1600, 1000, 1.1, 1.15), [emre('kasin', x=1750, h=900)], [et(60, (1750, 650), 'uyku saatleri karışır', size=58)])

    # ---------------------------------------------------------------- 3. HAFTA: MELATONİN VE REN GEYİĞİ (61-85)
    baslik(61, '3. HAFTA', 'melatonin')
    plan(61, KASABA, gen(1440, 960, 1.0, 1.06), karart=.35)
    plan(62, BEYIN, yak(EPIFIZ, 1.3, 1.5, 100), [], [vurgu(62, kutu(EPIFIZ, 140, 140), MOR, t0=WL(62, 'melatonin'))])
    plan(63, BEYIN, yak(EPIFIZ, 1.6, 1.8, 120), [], [et(63, (EPIFIZ[0], EPIFIZ[1] - 330), 'epifiz', t0=WL(63, 'epifiz'), size=80)])
    lab(64, 'gece ≥10 kat', 88)
    kaynak(64, 'Society for Endocrinology', 'melatonin gece en az 10 kat yüksek')
    plan(65, YATAK, gen(1440, 960, 1.05, 1.12), [], [et(65, (1440, 700), '"gece oldu, yavaşla"', size=64)])
    plan(66, GOZ, gen(1440, 960, 1.1, 1.05), [], [et(66, (1440, 300), 'ışık gelince susar', size=62)])
    plan(67, BEYIN, yak(EPIFIZ, 1.4, 1.5, 100), [], [don(67, EPIFIZ, 140, 140, 1.0, MOR)])
    plan(68, SALON, gen(1440, 960, 1.08, 1.15), [emre('basi-donen', x=1100, h=1150)], [et(68, (1900, 700), 'gündüz uykulu, gece uyanık', size=56)])
    plan(69, REN, kay((1100, 960), (1700, 1100), 1.15))
    plan(70, REN, yak(REN_BAS, 1.4, 1.55, -100))
    plan(71, REN, gen(1440, 960, 1.05, 1.12))
    lab(72, '2010', 110)
    kaynak(72, 'Lu ve ark. 2010, Current Biology', 'Manchester ve Tromsø üniversiteleri')
    plan(73, REN, yak(REN_BAS, 1.3, 1.45, -100), [], [et(73, (REN_BAS[0], REN_BAS[1] - 520), 'melatonin = sadece ışık', size=60)])
    plan(74, REN, gen(1440, 960, 1.1, 1.18), [], [et(74, (1440, 400), 'hücre saati: döngü yok', size=60)])
    plan(75, REN, yak(REN_BAS, 1.5, 1.7, -100), [], [et(75, (REN_BAS[0], REN_BAS[1] - 520), 'saat kapalı', t0=WL(75, 'kapatıyor'), size=80)])
    plan(76, REN, yak(LIKEN, 1.4, 1.6, -200))
    plan(77, BEYIN, yak(SAAT, 1.4, 1.55, 100), [], [don(77, SAAT, 150, 150, 1.8, KIRMIZI), et(77, (SAAT[0], SAAT[1] - 330), 'pusula kayıp', t0=WL(77, 'pusulasını'), size=64)])
    plan(78, CILT_HAVA, gen(1440, 960, 1.0, 1.06))
    plan(79, CILT_HAVA, gen(1440, 800, 1.05, 1.12), [], [ok(79, (900, 120), (900, 880), None, SARI, kalin=14), ok(79, (1440, 120), (1440, 880), None, SARI, kalin=14),
                                                         ok(79, (1980, 120), (1980, 880), None, SARI, kalin=14), et(79, (1440, 1250), 'UVB → D vitamini', t0=WL(79, 'morötesi'), size=64)])
    plan(80, CILT_HAVA, gen(1440, 800, 1.12, 1.18), [], [ok(80, (200, 150), (1300, 620), None, TURUNCU, kalin=12), ok(80, (900, 150), (2000, 620), None, TURUNCU, kalin=12),
                                                          et(80, (1440, 1250), 'yatık ışık: UVB tükenir', size=60)])
    lab(81, 'Boston: kasım-şubat', 64)
    kaynak(81, 'Webb, Kline, Holick 1988', 'Boston (42°K): deride D vitamini yok', j=82)
    lab(82, 'Boston ≈ İstanbul enlemi', 58, z0=1.06, z1=1.12)
    lab(83, 'Edmonton: ekim-mart', 64)
    kaynak(83, 'Webb, Kline, Holick 1988', 'Edmonton (52°K): ekimden marta')
    plan(84, KASABA, gen(1440, 960, 1.05, 1.12), [], [et(84, (1440, 760), 'güneşten D vitamini yok', size=64)], karart=.25)
    plan(85, MEYDAN, gen(1440, 960, 1.0, 1.06), [], [et(85, (1440, 760), 'balık ve deniz ürünleri', size=62)])

    # ---------------------------------------------------------------- 6. HAFTA: KIŞ HÜZNÜ VE TROMSØ (86-101)
    baslik(86, '6. HAFTA', 'en zor kısım')
    plan(86, KASABA, gen(1440, 960, 1.0, 1.06), karart=.4)
    plan(87, KASABA, gen(1440, 1000, 1.1, 1.18), [emre('battaniye', x=1440, h=880)], karart=.3)
    plan(88, SOKAK, gen(1440, 960, 1.05, 1.12), [emre('kasin', x=1000, h=1050)], [et(88, (1900, 800), 'kış hüznü', t0=WL(88, 'kış'), size=72)])
    plan(89, MEYDAN, gen(1440, 960, 1.0, 1.06))
    plan(90, MEYDAN, kay((1100, 900), (1700, 900), 1.15), [], [et(90, (1440, 420), 'Tromsø, Norveç', size=72)])
    plan(91, MEYDAN, yak(ATES, 1.3, 1.45, -200), [], [et(91, (ATES[0], ATES[1] - 600), 'beklenenden az kış hüznü', size=56)])
    kaynak(91, 'The Local Norway, 2016', 'Tromsø\'da beklenenden az mevsimsel sıkıntı')
    lab(92, '10 ay, Tromsø', 80)
    kaynak(92, 'Leibowitz ve Vittersø 2020', 'kışa bakış ölçümü, pilot çalışma')
    plan(93, MEYDAN, gen(1440, 960, 1.05, 1.12), [], [et(93, (1440, 420), 'ceza değil, mevsim', size=72)])
    plan(94, MEYDAN, kay(KIZAK, (ATES[0], ATES[1] - 100), 1.35), [], [et(94, (1200, 900), 'kayak, kızak, mum', size=64)])
    lab(95, 'pilot çalışma', 80)
    lab(96, 'ipucu', 100, z0=1.06, z1=1.12)
    plan(97, KAPAK, yak(EMRE_YUZ, 1.4, 1.55))
    plan(98, KASABA, yak(UFUK, 1.15, 1.3), [emre('dur', x=900, h=820)])
    plan(99, BEYIN, gen(1300, 900, 1.15, 1.25), [], [akis(99, IS_YOL, SARI, 1.0, 7, 18), et(99, (SAAT[0], SAAT[1] - 300), 'sinyal hâlâ geliyor', size=58)])
    plan(100, MEYDAN, gen(1440, 960, 1.05, 1.12), [emre('dur', x=900, h=820)])
    plan(101, MEYDAN, gen(1440, 960, 1.12, 1.16), [], [et(101, (1440, 420), 'tavsiye değil, gözlem', size=64)])

    # ---------------------------------------------------------------- 65. GÜN (102-109)
    baslik(102, '65. GÜN', 'güneş dönüyor')
    plan(102, DOGUS, gen(1440, 960, 1.0, 1.05), karart=.2)
    plan(103, DOGUS, gen(1440, 1000, 1.05, 1.1), [emre('dur', x=700, h=760)])
    plan(104, DOGUS, yak(DOGAN, 1.2, 1.35, -150))
    p105 = WL(105, 'kırmızı')
    plan(105, DOGUS, yak(DOGAN, 1.4, 1.8, -100), [], [yuksel(105, [DOGAN], SARI, .7, 160)])
    cues.append({'t': round(p105, 3), 'type': 'whoosh'})
    plan(106, DOGUS, yak(DOGAN, 1.8, 1.6, -100))
    plan(107, DOGUS, gen(1440, 960, 1.1, 1.15), [], [et(107, (1440, 500), 'her gün biraz daha uzun', size=62)])
    plan(108, BEYIN, gen(1300, 900, 1.15, 1.3), [], [akis(108, IS_YOL, SARI, 1.6, 10, 20)])
    plan(109, DOGUS, yak(DOGAN, 1.6, 1.8, -200), [], [et(109, (DOGAN[0], DOGAN[1] - 500), 'sabah oldu', size=96)])

    # ---------------------------------------------------------------- TÜRKİYE VE KAPANIŞ (110-118)
    plan(110, SOKAK, gen(1440, 960, 1.0, 1.08), [emre('saskin', x=900, h=1050)])
    plan(111, SOKAK, gen(1440, 960, 1.08, 1.14), [], [et(111, (1440, 800), 'bugün: en uzun gece', size=70)])
    lab(112, 'İstanbul ~9 saat', 72, t0=WL(112, 'dokuz'))
    kaynak(112, 'Hesap: NOAA gün uzunluğu', 'İstanbul ~9 sa 13 dk, Sinop ~9 sa 7 dk')
    plan(113, DOGUS, gen(1440, 960, 1.05, 1.12), [], [et(113, (1440, 500), 'günler uzuyor', size=80)])
    plan(114, BEYIN, yak(SAAT, 1.3, 1.45, 100), [], [don(114, SAAT, 150, 150, 1.4, SARI)])
    plan(115, MEYDAN, gen(1440, 960, 1.0, 1.08))
    varsayim(115, 'hikâye varsayım, anlatılan bilgiler gerçek')
    plan(116, KAPAK, gen(1440, 1000, 1.1, 1.18), [], [et(116, (2000, 520), 'sen dener miydin?', size=66)])
    plan(117, KAPAK, gen(1440, 1000, 1.18, 1.2))
    plan(118, KAPAK, lambda a, b: [(a, 1440, 1000, 1.2), (b, 1440, 960, 1.0)])

    P.sort(key=lambda p: p.t0)
    cues = sorted({round(q['t'], 2): q for q in cues if q['t'] > .5}.values(), key=lambda q: q['t'])
    return {
        'aspect': ASPECT,
        'planlar': P,
        'sure': son,
        'kapak': {'dev': '65 gün', 'alt': 'güneş doğmayacak', 'until': 1.9, 'y': .10},
        'sarsinti': sars,
        'kartlar': kartlar,
        'altyazi_y': .86,
        'cues': cues,
    }
