# Bahçende altın buldun: bu altın aslında nereden geldi? (uzun video, 26 Aralık 2026, çizgi stili 16:9, "sen olsaydın").
# Gündem: Aralık 2026'da gram altın yeniden 6 bin lirayı geçti. 12 yeni görsel 26 Aralık'ta ChatGPT (Chrome) ile çizildi,
# ekran yakalama yoluyla alındı; diğer mekânlar arkaplan/ klasöründen yeniden kullanıldı.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', 'cizgi'))
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, ef_patlama, ef_yukselen, ef_dalga
from yardimci import ef_etiket, ef_yol_akis, ef_donen_yay

ASPECT = '16:9'
KAPAK, BAHCE, TERAZI, GEMI = 'kapak-altin-uzaydan.png', 'bahce-kazi.png', 'terazi-altin.png', 'batik-gemi.png'
VARAK, NOTRON, KESIT, METEOR = 'altin-varak.png', 'notron-carpisma.png', 'dunya-kesit.png', 'meteor-yagmuru.png'
KUP, GLAB, NEHIR, SIKKE = 'altin-kup.png', 'gemi-lab.png', 'lidya-nehir.png', 'lidya-sikke.png'
LAB, SALON, KOY = 'lab-masa.png', 'salon-aksam.png', 'koy-gece-samanyolu.png'
YER = 1800
# Görsellere göre noktalar (dünya pikseli; 1536x1024 görsel = 2880x1920 dünya; lab-masa dikey: 1280x1920)
YUZ, KULCE, YILDIZLAR, KUREK = (1380, 760), (1560, 1170), (2400, 300), (2400, 1500)
CUKUR, CUKUR_ALTIN, INCIR = (1380, 1590), (1470, 1680), (480, 600)
TERAZI_ALTIN, SUTLER, MIL = (600, 1000), (2040, 560), (1410, 1290)
SANDIK, CAPA, TOP, GEMIP = (600, 1440), (1680, 1380), (2520, 1020), (1380, 540)
YAPRAK, CEKIC, KAGIT = (900, 540), (1560, 1200), (1200, 1560)
CARPISMA = (1440, 960)
GEZEGEN, CEKIRDEK, DAMLA = (1440, 960), (1800, 1440), (1680, 900)
CARPMA, METEORP = (1920, 1080), (480, 420)
KUPP, TRAMVAY, INSANLAR = (1440, 840), (2400, 1440), (360, 1500)
TABAK, LOMBOZ, KAVANOZ, TERAZI2 = (1740, 1500), (840, 300), (300, 960), (1560, 720)
TAVA, NEHIRP, TAPINAK = (480, 1320), (1440, 1080), (1800, 480)
BUYUK_SIKKE, KUCUK_SIKKE = (1440, 1320), (540, 780)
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

    ALTIN = (255, 200, 40)

    # ---------------------------------------------------------------- GİRİŞ (0-9)
    b0 = WL(0, 'altın')
    P.append(Plan(0, c[1], KAPAK, [(0, 1500, 1100, 1.7), (b0, 1560, 1100, 1.85), (c[1], 1500, 950, 1.35)],
                  efektler=[vurgu(0, kutu(KULCE, 300, 200), ALTIN, t0=b0)]))
    cues.append({'t': round(b0, 3), 'type': 'boom'})
    plan(1, BAHCE, kay(KUREK_B := (2100, 1080), CUKUR, 1.35), [], [vurgu(1, kutu(CUKUR_ALTIN, 180, 130), ALTIN, t0=WL(1, 'sarı'))])
    plan(2, KAPAK, yak(KULCE, 1.5, 1.75), [], [et(2, (KULCE[0], KULCE[1] - 520), '1 kilo', t0=WL(2, 'kiloluk'), size=96)])
    plan(3, SALON, gen(1440, 960, 1.0, 1.06), [emre('saskin', x=1000, h=1100)], [et(3, (1950, 650), 'gram altın: 6.000 TL', t0=WL(3, 'gram'), size=66)])
    kaynak(3, 'CNN Türk, 24 Aralık 2026', 'gram altın yeniden 6 bin TL üstünde')
    plan(4, SALON, gen(1440, 960, 1.08, 1.14), [emre('saskin', x=1000, h=1100)], [et(4, (1950, 650), '~6 milyon TL', t0=WL(4, 'altı'), size=96)])
    plan(5, BAHCE, gen(1440, 960, 1.0, 1.06))
    varsayim(5, 'bahçede altın bulman hikâye')
    plan(6, LAB, gen(640, 960, 1.0, 1.06), [], [et(6, LABX, 'düşünce deneyi', size=72)])
    plan(7, KESIT, gen(1440, 960, 1.0, 1.08), [], [et(7, (1440, 300), 'Dünya\'dan yaşlı', t0=WL(7, 'Dünya'), size=84)])
    p8 = WL(8, 'çarpışması')
    plan(8, NOTRON, gen(1440, 960, 1.05, 1.2), [], [pat(p8, CARPISMA, 160)])
    plan(9, KAPAK, yak(KULCE, 1.4, 1.55, -100))

    # ---------------------------------------------------------------- AĞIRLIK (10-17)
    baslik(10, 'İLK ŞAŞKINLIK', 'ağırlık')
    plan(10, KAPAK, yak(YUZ, 1.3, 1.4, 150))
    plan(11, KAPAK, yak(KULCE, 1.6, 1.8, -50), [], [ok(11, (KULCE[0] + 350, KULCE[1] - 250), (KULCE[0] + 350, KULCE[1] + 250), 'ağır', KIRMIZI, yy=(KULCE[0] + 650, KULCE[1]))])
    plan(12, TERAZI, gen(1440, 960, 1.0, 1.06))
    plan(13, TERAZI, yak(SUTLER, 1.3, 1.45, 150), [], [et(13, (SUTLER[0], SUTLER[1] + 620), '1 litre süt ~1 kg', size=66)])
    plan(14, TERAZI, kay(SUTLER, TERAZI_ALTIN, 1.35), [], [et(14, (TERAZI_ALTIN[0] + 100, TERAZI_ALTIN[1] - 450), '1 litre altın ~19 kg', t0=WL(14, 'altınla'), size=66)])
    plan(15, LAB, gen(640, 960, 1.0, 1.06), [], [et(15, LABX, 'sudan 19 kat yoğun', size=66)])
    kaynak(15, 'Royal Society of Chemistry; WebElements', 'altının yoğunluğu ~19,3 g/cm³')
    plan(16, TERAZI, yak(MIL, 1.3, 1.45, -200), [], [vurgu(16, kutu(TERAZI_ALTIN, 260, 140), ALTIN)])
    plan(17, KAPAK, yak(KULCE, 1.7, 1.9, -50), [], [et(17, (KULCE[0] + 100, KULCE[1] - 520), 'telefondan küçük', size=70)])

    # ---------------------------------------------------------------- PAS YOK (18-30)
    baslik(18, 'İKİNCİ ŞAŞKINLIK', 'hâlâ parlıyor')
    plan(18, BAHCE, yak(CUKUR, 1.3, 1.4, -200))
    plan(19, BAHCE, yak(CUKUR_ALTIN, 1.6, 1.85, -150))
    plan(20, KAPAK, yak(KULCE, 1.6, 1.75, -50), [], [vurgu(20, kutu(KULCE, 280, 180), ALTIN, t0=WL(20, 'pas'))])
    plan(21, GEMI, yak(CAPA, 1.4, 1.6, -100), [], [et(21, (CAPA[0], CAPA[1] - 650), 'demir: pas', size=70)])
    plan(22, LAB, gen(640, 960, 1.0, 1.06), [], [et(22, LABX, 'tepkimeye girmez', size=66)])
    plan(23, GEMI, gen(1440, 960, 1.0, 1.06))
    plan(24, GEMI, kay(GEMIP, (TOP[0] - 300, TOP[1]), 1.3), [], [vurgu(24, kutu(CAPA, 330, 320), KIRMIZI, t0=WL(24, 'çapalar'))])
    plan(25, GEMI, yak(SANDIK, 1.5, 1.7, -100), [], [vurgu(25, kutu(SANDIK, 360, 260), ALTIN, t0=WL(25, 'altın'))])
    plan(26, VARAK, gen(1440, 960, 1.0, 1.06))
    plan(27, VARAK, kay(CEKIC, KAGIT, 1.35), [], [don(27, CEKIC, 220, 90, 3.0, ALTIN)])
    plan(28, VARAK, yak(YAPRAK, 1.4, 1.6, 100), [], [et(28, (YAPRAK[0] + 600, YAPRAK[1] - 100), '~0,0001 mm', t0=WL(28, 'on'), size=80)])
    kaynak(28, 'Altın varak', 'tipik kalınlık ~100 nanometre')
    plan(29, VARAK, yak(YAPRAK, 1.7, 1.9, 50), [], [akis(29, [(150, 300), YAPRAK, (1500, 800)], SARI, .7, 6, 16)])
    plan(30, VARAK, gen(1440, 960, 1.08, 1.0), [], [et(30, (1440, 330), '1 gram = ~yarım m²', size=80)])

    # ---------------------------------------------------------------- NE KADAR AZ (31-43)
    baslik(31, 'ÜÇÜNCÜ ŞAŞKINLIK', 'ne kadar az')
    plan(31, KUP, gen(1440, 960, 1.0, 1.05))
    plan(32, SALON, gen(1440, 960, 1.04, 1.1), [emre('kasin', x=1100, h=1100)])
    plan(33, LAB, gen(640, 960, 1.0, 1.06), [], [et(33, LABX, '~222.600 ton', t0=WL(33, 'iki'), size=88)])
    kaynak(33, 'World Gold Council', 'tarih boyunca çıkarılan altın')
    l34 = WL(34, 'küp')
    plan(34, KUP, lambda a, b: [(a, 1440, 1100, 1.35), (l34, 1440, 960, 1.1), (b, 1440, 900, 1.0)], [], [et(34, (2500, 380), 'kenar 22,6 m', t0=WL(34, 'yirmi'), size=76)])
    plan(35, KUP, yak(INSANLAR, 1.4, 1.6, -300), [], [ok(35, (240, 1650), (240, 200), '7 kat', SARI, yy=(330, 900))])
    plan(36, KUP, kay(TRAMVAY, (KUPP[0], 1300), 1.3))
    plan(37, KUP, gen(1440, 900, 1.05, 1.12), [], [yuksel(37, [(800, 300), (1440, 250), (2100, 300)], ALTIN, 1.0, 300)])
    plan(38, LAB, gen(640, 960, 1.0, 1.06), [], [et(38, LABX, 'yılda 1.000+ ton', size=72)])
    kaynak(38, 'World Gold Council, 2024', 'merkez bankaları üç yıl üst üste 1.000 tonun üzerinde')
    plan(39, BAHCE, gen(1440, 960, 1.05, 1.1))
    plan(40, LAB, gen(640, 960, 1.06, 1.0), [], [et(40, LABX, '1 ton kaya: ~4 mg', t0=WL(40, 'birkaç'), size=66)])
    kaynak(40, 'Live Science; Royal Mint', 'yer kabuğunda ortalama ~4 ppb altın')
    plan(41, METEOR, gen(1440, 1300, 1.2, 1.3), karart=.25)
    plan(42, SALON, gen(1440, 960, 1.06, 1.12), [emre('eller', x=1100, h=1100)], [et(42, (1950, 650), 'tebrikler', size=80)])
    plan(43, KAPAK, kay(KULCE, YILDIZLAR, 1.3))

    # ---------------------------------------------------------------- 4,5 MİLYAR YIL ÖNCE (44-51)
    baslik(44, '4,5 MİLYAR YIL ÖNCE', 'genç Dünya')
    plan(44, METEOR, gen(1440, 960, 1.0, 1.05))
    plan(45, KESIT, gen(1440, 960, 1.0, 1.08))
    plan(46, KESIT, kay(DAMLA, CEKIRDEK, 1.3), [], [akis(46, [(1500, 500), DAMLA, CEKIRDEK], ALTIN, .6, 8, 18)])
    plan(47, KESIT, yak(DAMLA, 1.5, 1.7), [], [et(47, (DAMLA[0] - 700, DAMLA[1] - 300), 'demir, nikel, altın', size=60)])
    plan(48, KESIT, yak(CEKIRDEK, 1.6, 1.85, -100), [], [vurgu(48, kutu(CEKIRDEK, 300, 260), ALTIN), et(48, (CEKIRDEK[0] - 900, CEKIRDEK[1]), '%99+ çekirdekte', t0=WL(48, 'yüzde'), size=66)])
    kaynak(48, 'Live Science; Bristol Üniversitesi', 'altının büyük kısmı çekirdekte')
    plan(49, KESIT, gen(1440, 960, 1.15, 1.0))
    plan(50, BAHCE, gen(1440, 960, 1.0, 1.06))
    plan(51, BAHCE, yak(CUKUR_ALTIN, 1.5, 1.8, -150), [], [et(51, (CUKUR_ALTIN[0], CUKUR_ALTIN[1] - 650), 'nereden?', size=96)])

    # ---------------------------------------------------------------- METEOR YAĞMURU (52-60)
    baslik(52, 'METEOR YAĞMURU', 'gökten gelen altın')
    plan(52, METEOR, gen(1440, 960, 1.0, 1.06))
    plan(53, METEOR, kay(METEORP, CARPMA, 1.3), [], [ok(53, (300, 200), (CARPMA[0] - 200, CARPMA[1] - 200), None, TURUNCU, kalin=14)])
    plan(54, LAB, gen(640, 960, 1.0, 1.06), [], [et(54, LABX, '2011', size=110)])
    kaynak(54, 'Willbold ve ark. 2011, Nature', 'Grönland, ~3,8 milyar yıllık kayalar')
    plan(55, LAB, gen(640, 960, 1.06, 1.12), [], [et(55, LABX, 'farklı iz', size=90)])
    plan(56, METEOR, yak(CARPMA, 1.4, 1.6), [], [et(56, (CARPMA[0], CARPMA[1] - 600), '+200 milyon yıl', t0=WL(56, 'iki'), size=72)])
    p57 = WL(57, 'serpti')
    plan(57, METEOR, yak(CARPMA, 1.7, 1.95, 50), [], [pat(p57, CARPMA, 140), yuksel(57, [(1700, 1150), (1920, 1100), (2150, 1150)], ALTIN, 1.2, 320)])
    plan(58, BAHCE, kay(INCIR, CUKUR, 1.3))
    plan(59, NOTRON, gen(1440, 960, 1.0, 1.05), karart=.5)
    plan(60, METEOR, yak(METEORP, 1.6, 1.8, 150))

    # ---------------------------------------------------------------- YILDIZLAR (61-82)
    baslik(61, 'YILDIZLAR', 'altının doğduğu yer')
    plan(61, KOY, gen(1440, 700, 1.1, 1.2))
    plan(62, KOY, yak((1440, 520), 1.2, 1.35, 100), [], [et(62, (1440, 900), 'yıldız = fırın', size=80)])
    plan(63, LAB, gen(640, 960, 1.0, 1.06), [], [et(63, LABX, 'H > He > C > O', size=76)])
    plan(64, LAB, gen(640, 960, 1.06, 1.12), [], [et(64, LABX, 'demirde durur', t0=WL(64, 'demire'), size=72)])
    kaynak(64, 'NASA; OpenStax Astronomy', 'demirden ağır elementler enerji harcatır')
    plan(65, KESIT, yak(CEKIRDEK, 1.3, 1.45, -200))
    plan(66, KAPAK, yak(KULCE, 1.5, 1.7, -50), [], [et(66, (KULCE[0], KULCE[1] - 520), 'altın: 79 proton', size=66)])
    plan(67, NOTRON, gen(1440, 960, 1.0, 1.06), karart=.35)
    plan(68, NOTRON, gen(1440, 960, 1.06, 1.12))
    plan(69, NOTRON, gen(1440, 960, 1.0, 1.1), [], [dalga(69, 1500, 1300, 0, 2880, MAVI)])
    kaynak(69, 'LIGO / NASA', 'GW170817, 17 Ağustos 2017')
    p70 = WL(70, 'ışık')
    plan(70, NOTRON, yak(CARPISMA, 1.3, 1.55), [], [pat(p70, CARPISMA, 180)])
    plan(71, NOTRON, yak(CARPISMA, 1.6, 1.8), [], [et(71, (1440, 1600), '130 milyon ışık yılı', t0=WL(71, 'yüz'), size=70)])
    kaynak(71, 'NASA', 'NGC 4993 galaksisi')
    plan(72, METEOR, gen(1440, 960, 1.1, 1.0), [], [et(72, (1440, 330), 'dinozorlar zamanı', size=80)], karart=.2)
    plan(73, NOTRON, kay((1240, 900), (1640, 1020), 1.6), [], [don(73, CARPISMA, 520, 220, 1.6, MAVI)])
    plan(74, LAB, gen(640, 960, 1.0, 1.06), [], [et(74, LABX, '1 çay kaşığı = milyarlarca ton', size=56)])
    plan(75, NOTRON, gen(1440, 960, 1.1, 1.25), [], [yuksel(75, [(1300, 900), (1440, 960), (1600, 900)], ALTIN, 1.4, 500)])
    plan(76, NOTRON, yak(CARPISMA, 1.4, 1.5), [], [et(76, (1440, 1650), 'altın ve platin fabrikası', size=66)])
    kaynak(76, 'NASA, 2017', 'nötron yıldızı çarpışmaları ve ağır elementler')
    plan(77, NOTRON, gen(1440, 960, 1.05, 1.0), [], [et(77, (1440, 300), '~1 Dünya kütlesi?', size=80)])
    lab(78, 'hâlâ tartışılıyor', 72)
    plan(79, NOTRON, yak(CARPISMA, 1.8, 2.0))
    plan(80, KOY, gen(1440, 800, 1.2, 1.1))
    plan(81, KESIT, gen(1440, 960, 1.0, 1.1))
    plan(82, KAPAK, kay(YILDIZLAR, KULCE, 1.3), [], [akis(82, [YILDIZLAR, (2000, 700), KULCE], ALTIN, .7, 7, 18)])

    # ---------------------------------------------------------------- ANADOLU (83-91)
    baslik(83, 'ANADOLU', 'ilk sikkeler')
    plan(83, NEHIR, gen(1440, 960, 1.0, 1.05))
    plan(84, NEHIR, yak(TAPINAK, 1.4, 1.6, 100), [], [et(84, (TAPINAK[0] - 300, TAPINAK[1] + 500), 'Sardes, Sart (Manisa)', size=62)])
    plan(85, NEHIR, kay(NEHIRP, TAVA, 1.35), [], [et(85, (1440, 300), 'Paktolos', t0=WL(85, 'Paktolos'), size=90)])
    plan(86, NEHIR, yak(TAPINAK, 1.7, 1.9, 100))
    plan(87, SIKKE, gen(1440, 960, 1.0, 1.06))
    kaynak(87, 'World History Encyclopedia; LBMA', 'Lidya sikkeleri, MÖ 7. yüzyıl')
    plan(88, SIKKE, yak(KUCUK_SIKKE, 1.4, 1.6), [], [et(88, (KUCUK_SIKKE[0] + 700, KUCUK_SIKKE[1] - 300), 'elektrum', size=80)])
    plan(89, SIKKE, yak(BUYUK_SIKKE, 1.3, 1.5, -200), [], [et(89, (1440, 280), 'MÖ ~550: saf altın', size=76)])
    kaynak(89, 'Croeseid', 'Kroisos sikkeleri, ~10,7 g')
    plan(90, SIKKE, yak(BUYUK_SIKKE, 1.7, 1.9, -150), [], [vurgu(90, kutu(BUYUK_SIKKE, 420, 330), ALTIN)])
    plan(91, NEHIR, gen(1440, 960, 1.08, 1.0))

    # ---------------------------------------------------------------- DENİZ (92-99)
    baslik(92, 'DENİZDEKİ ALTIN', 'çok seyrek')
    plan(92, GLAB, gen(1440, 960, 1.0, 1.05))
    plan(93, GLAB, yak(KAVANOZ, 1.4, 1.6, 100), [], [akis(93, [(150, 900), KAVANOZ, (450, 1000)], MAVI, .5, 6, 14)])
    plan(94, GLAB, kay(LOMBOZ, TERAZI2, 1.3))
    kaynak(94, 'Time; Gizmodo; RSC', 'Fritz Haber, 1920\'ler')
    plan(95, GLAB, yak(TERAZI2, 1.4, 1.55, 200), [], [et(95, (TERAZI2[0], TERAZI2[1] - 450), 'beklenen: 65 mg/ton', size=64)])
    plan(96, GLAB, yak(TABAK, 1.7, 2.0, -150), [], [et(96, (TABAK[0] - 300, TABAK[1] - 600), 'gerçek: ~1.000 kat az', t0=WL(96, 'binde'), size=64), vurgu(96, kutu(TABAK, 220, 120), ALTIN)])
    plan(97, GLAB, gen(1440, 960, 1.1, 1.0), karart=.3)
    plan(98, KUP, gen(1440, 960, 1.05, 1.1))
    plan(99, KAPAK, yak(KULCE, 1.4, 1.6, -50))

    # ---------------------------------------------------------------- KAPANIŞ (100-111)
    baslik(100, 'BAHÇEYE DÖNÜŞ', 'altının yolculuğu')
    plan(100, BAHCE, gen(1440, 960, 1.0, 1.06))
    plan(101, KAPAK, yak(YUZ, 1.3, 1.45, 200))
    plan(102, NOTRON, gen(1440, 960, 1.05, 1.15))
    plan(103, KOY, gen(1440, 700, 1.1, 1.2))
    plan(104, METEOR, kay(METEORP, CARPMA, 1.25))
    plan(105, BAHCE, kay(KUREK_B, CUKUR_ALTIN, 1.4))
    plan(106, SALON, gen(1440, 960, 1.0, 1.06), [emre('dur', x=1100, h=1050)])
    plan(107, KAPAK, kay(KULCE, YILDIZLAR, 1.25))
    plan(108, BAHCE, gen(1440, 960, 1.06, 1.12))
    varsayim(108, 'bahçede altın bulmak varsayım, bilgiler gerçek')
    plan(109, KAPAK, yak(YUZ, 1.3, 1.4, 150), [], [et(109, (2300, 1150), 'sen ne yapardın?', size=64)])
    plan(110, KAPAK, gen(1440, 960, 1.1, 1.15))
    plan(111, KAPAK, lambda a, b: [(a, 1440, 960, 1.15), (b, 1440, 960, 1.0)])

    P.sort(key=lambda p: p.t0)
    cues = sorted({round(q['t'], 2): q for q in cues if q['t'] > .5}.values(), key=lambda q: q['t'])
    return {
        'aspect': ASPECT,
        'planlar': P,
        'sure': son,
        'kapak': {'dev': 'altın çıktı', 'alt': 'ama nereden?', 'until': 1.9, 'y': .10},
        'sarsinti': sars,
        'kartlar': kartlar,
        'altyazi_y': .86,
        'cues': cues,
    }
