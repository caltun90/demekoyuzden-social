# Menüde 1200 kalori yazıyor: o rakam nereden geliyor? (uzun video, 2 Ocak 2027, çizgi stili 16:9, "sen olsaydın").
# Gündem: 1 Ocak itibarıyla restoran ve kafe menülerinde kalori bilgisi (aynı ilde 3+ şubeli işletmeler). 9 yeni görsel
# 2 Ocak'ta ChatGPT (Chrome) ile çizildi, ekran yakalama yoluyla alındı; lab-masa arkaplan/ klasöründen yeniden kullanıldı.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', 'cizgi'))
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, ef_patlama, ef_yukselen, ef_dalga
from yardimci import ef_etiket, ef_yol_akis, ef_donen_yay

ASPECT = '16:9'
KAPAK, MENU, SU, BOMBA = 'kapak-kalori.png', 'restoran-menu.png', 'su-kaynatma.png', 'lab-bomba.png'
ODA, ETIKET, BADEM, MUTFAK, SAHIL = 'kalorimetre-oda.png', 'etiket-lab.png', 'badem-sindirim.png', 'restoran-mutfak.png', 'sahil-yuruyus.png'
LAB = 'lab-masa.png'
YER = 1800
# Görsellere göre noktalar (dünya pikseli; 1536x1024 görsel = 2880x1920 dünya; lab-masa dikey: 1280x1920)
YUZ, KART, DURUM, AYRAN = (2340, 360), (1140, 1080), (900, 1590), (2100, 1590)
M1200, M850, M450, M180, M500, M110 = (870, 300), (1710, 300), (2460, 300), (900, 660), (1740, 660), (2460, 660)
PANO, MUSTERI, ASCI = (1440, 480), (1440, 1500), (1260, 960)
SISELER, TERMO, ALEV, BUZ = (990, 660), (2430, 330), (900, 1500), (2520, 1200)
KAZAN, BTERMO, PIL, EKMEK, BPENCERE, TERAZI = (900, 780), (600, 600), (2370, 960), (390, 1230), (2100, 300), (240, 600)
PENCERE, ODAM, GOSTERGE, GOSTERGE2, DEFTER, KAPAKCIK = (1440, 390), (1440, 900), (720, 480), (2340, 720), (480, 1680), (1560, 1440)
PASTA, TARTI, KASELER, KAVANOZ = (2040, 600), (600, 1080), (1140, 1680), (1200, 240)
MIDE, KUTULAR, CIKIS = (720, 480), (1440, 1050), (2640, 1680)
BAGIRSAK = [(720, 480), (1500, 900), (2280, 1050), (1500, 1260), (600, 1440), (1500, 1620), (2640, 1680)]
YAG, ORTAUSTA, ET, TABAK1, TABAK2, TABAK3 = (420, 1050), (1380, 660), (2340, 900), (480, 1740), (1440, 1740), (2400, 1740)
UFUK, YOLYAKIN, DENIZ, BANK = (1080, 630), (540, 1560), (2340, 960), (300, 1200)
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

    YESILP = (120, 210, 120)

    b0 = WL(0, '1200')

    # ---------------------------------------------------------------- GİRİŞ (0-11)
    P.append(Plan(0, c[1], KAPAK, [(0, 1500, 800, 1.25), (b0, 1480, 810, 1.31), (c[1], 1460, 820, 1.27)],
                  efektler=[vurgu(0, kutu(KART, 330, 200), KIRMIZI, t0=b0)]))
    cues.append({'t': round(b0, 3), 'type': 'boom'})
    plan(1, MENU, gen(1440, 960, 1.0, 1.06), [emre('eller', x=2350, h=1050)])
    plan(2, MENU, yak(PANO, 1.2, 1.35, 150))
    plan(3, MENU, kay(M1200, M110, 1.5), [], [vurgu(3, kutu(M1200, 200, 120), SARI)])
    plan(4, MENU, gen(1440, 500, 1.35, 1.45), [], [vurgu(4, kutu(M1200, 200, 120), KIRMIZI, t0=WL(4, 'dürüm')), vurgu(4, kutu(M450, 200, 120), YESIL, t0=WL(4, 'çoban'))])
    plan(5, MENU, yak(M110, 1.7, 1.9, 100), [], [vurgu(5, kutu(M110, 200, 120), MAVI, t0=WL(5, '110'))])
    plan(6, MENU, gen(1440, 960, 1.05, 1.0))
    varsayim(6, 'menüdeki rakamlar hikâye için örnek')
    plan(7, KAPAK, yak(YUZ, 1.5, 1.7, 250))
    plan(8, KAPAK, yak(KART, 1.4, 1.6), [], [et(8, (KART[0] + 200, KART[1] - 550), 'nereden çıktı?', size=80)])
    plan(9, LAB, gen(640, 960, 1.0, 1.06), [], [et(9, LABX, 'kim ölçtü?', size=110)])
    plan(10, KAPAK, yak(DURUM, 1.4, 1.6, -150), [], [et(10, (DURUM[0] + 200, DURUM[1] - 650), 'hepsi sana mı geçer?', size=66)])
    plan(11, MENU, gen(1440, 900, 1.0, 1.08), [emre('saskin', x=2350, h=1050)], [et(11, (1000, 1300), '3 soru', size=110)])

    # ---------------------------------------------------------------- YENİ KURAL (12-21)
    baslik(12, 'YENİ KURAL', 'menüde kalori')
    plan(12, MENU, gen(1440, 960, 1.0, 1.05))
    plan(13, LAB, gen(640, 960, 1.0, 1.06), [], [et(13, LABX, 'içerik bilgisi zorunlu', size=60)])
    kaynak(13, 'Tarım ve Orman Bakanlığı tebliği', 'restoran ve kafelerde içerik ve kalori bilgisi')
    plan(14, MENU, yak(MUSTERI, 1.3, 1.45, -200), [], [et(14, (1440, 500), 'zincirler: 1 Temmuz 2026', size=70)])
    plan(15, MENU, yak(MUSTERI, 1.45, 1.3, -200), [], [et(15, (1440, 500), 'aynı ilde 3+ şube: 31 Aralık', t0=WL(15, 'aynı'), size=62)])
    plan(16, MENU, yak(PANO, 1.25, 1.4, 150), [], [don(16, PANO, 700, 160, 2.2, SARI)])
    plan(17, LAB, gen(640, 960, 1.0, 1.08), [], [et(17, LABX, 'küçük esnaf: 2027 sonu', size=60)])
    plan(18, MENU, yak(PANO, 1.4, 1.55, 150), [], [et(18, (1440, 1200), 'menü, pano, karekod', size=70)])
    plan(19, LAB, gen(640, 960, 1.06, 1.12), [], [et(19, LABX, 'alerjenler de', size=80)])
    plan(20, KAPAK, gen(1440, 960, 1.05, 1.12), [], [vurgu(20, kutu(KART, 330, 200), SARI)])
    plan(21, KAPAK, yak(KART, 1.5, 1.7), [], [et(21, (KART[0] + 300, KART[1] - 550), 'ne anlatıyor?', size=80)])

    # ---------------------------------------------------------------- KALORİ NE? (22-31)
    baslik(22, 'KALORİ NE?', 'bir enerji birimi')
    plan(22, SU, gen(1440, 960, 1.0, 1.05))
    plan(23, LAB, gen(640, 960, 1.0, 1.06), [], [et(23, LABX, 'kalori = kilokalori', size=64)])
    plan(24, LAB, gen(640, 960, 1.06, 1.12), [], [et(24, LABX, '2000: bir referans', size=70)])
    plan(25, SU, yak(TERMO, 1.5, 1.7, 100), [], [et(25, (TERMO[0] - 800, TERMO[1] + 100), '1 litre, +1 derece', size=70), don(25, TERMO, 220, 100, 2.5, KIRMIZI)])
    plan(26, KAPAK, yak(DURUM, 1.3, 1.5, -100))
    plan(27, SU, yak(SISELER, 1.25, 1.4, 100), [], [et(27, (SISELER[0] + 100, SISELER[1] + 650), '12 litre: 0\'dan 100\'e', t0=WL(27, '12'), size=72), yuksel(27, [(700, 500), (1000, 450), (1300, 500)], KIRMIZI, .8, 240)])
    a28 = WL(28, '12')
    plan(28, SU, gen(1440, 800, 1.05, 1.15), [], [pat(a28, SISELER, 140), et(28, (2000, 1500), '12 şişe', t0=a28, size=110)])
    plan(29, SU, yak(BUZ, 1.6, 1.8, -100), [], [et(29, (BUZ[0] - 700, BUZ[1] - 500), 'sen kaynamıyorsun', size=66)])
    plan(30, LAB, gen(640, 960, 1.0, 1.08), [], [et(30, LABX, 'kalp, beyin, ısı', size=80)])
    plan(31, SU, yak(ALEV, 1.5, 1.7, -200), [], [dalga(31, 1700, 1350, 300, 1500, TURUNCU)])

    # ---------------------------------------------------------------- YEMEĞİ YAKMAK (32-50)
    baslik(32, 'YEMEĞİ YAKMAK', '1800\'lerin sonu')
    plan(32, BOMBA, gen(1440, 960, 1.0, 1.05))
    plan(33, BOMBA, kay(EKMEK, KAZAN, 1.45), [], [ok(33, (EKMEK[0] + 100, EKMEK[1] - 150), (KAZAN[0] - 150, KAZAN[1] + 100), None, SARI, kalin=14)])
    kaynak(33, 'IEEE Spectrum; McGill OSS', 'Atwater ve bomba kalorimetresi')
    plan(34, BOMBA, yak(KAZAN, 1.5, 1.7), [], [et(34, (KAZAN[0] + 700, KAZAN[1] - 450), 'bomba kalorimetresi', size=62)])
    plan(35, BOMBA, yak(KAZAN, 1.7, 1.9), [], [vurgu(35, kutu(KAZAN, 300, 200), MAVI), et(35, (KAZAN[0] + 650, KAZAN[1] - 400), 'oksijenli kapalı kap', size=58)])
    plan(36, BOMBA, yak(BTERMO, 1.5, 1.75, 100), [], [yuksel(36, [(500, 900), (700, 900)], KIRMIZI, .7, 260)])
    plan(37, LAB, gen(640, 960, 1.0, 1.06), [], [et(37, LABX, 'sıcaklık = enerji', size=76)])
    plan(38, BOMBA, gen(1440, 960, 1.08, 1.0))
    plan(39, LAB, gen(640, 960, 1.0, 1.1), [], [et(39, LABX, 'insan soba değil', size=84)])
    plan(40, BOMBA, yak(PIL, 1.4, 1.6, 100), [], [et(40, (1440, 300), 'bomba her şeyi yakar', size=70)])
    plan(41, LAB, gen(640, 960, 1.06, 1.12), [], [et(41, LABX, 'lif: yanar ama emilmez', size=58)])
    plan(42, ODA, gen(1440, 960, 1.0, 1.05))
    plan(43, ODA, kay(GOSTERGE, ODAM, 1.3), [], [et(43, (ODAM[0] + 100, 250), 'insan boyu kalorimetre', size=66)])
    plan(44, ODA, yak(ODAM, 1.2, 1.35), [], [et(44, (ODAM[0] + 850, ODAM[1]), '~2 metre', size=80)])
    plan(45, ODA, yak(PENCERE, 1.6, 1.8, 150), [], [et(45, (PENCERE[0], PENCERE[1] + 650), '12 güne kadar', t0=WL(45, '12'), size=80)])
    plan(46, ODA, yak(PENCERE, 1.9, 2.1, 150), [], [don(46, PENCERE, 260, 90, 3.0, SARI)])
    plan(47, ODA, kay(GOSTERGE, GOSTERGE2, 1.5), [], [vurgu(47, kutu(GOSTERGE, 180, 180), SARI), vurgu(47, kutu(GOSTERGE2, 180, 180), SARI, t0=WL(47, 'odanın'))])
    plan(48, ODA, yak(KAPAKCIK, 1.6, 1.8, -100), [], [et(48, (KAPAKCIK[0], KAPAKCIK[1] - 500), 'evet, o da', size=80)])
    plan(49, ODA, yak(DEFTER, 1.5, 1.7, -200), [emre('kasin', x=2350, h=1100)])
    plan(50, ODA, gen(1440, 960, 1.08, 1.0))

    # ---------------------------------------------------------------- 4, 4, 9 (51-62)
    baslik(51, '4, 4, 9', 'bugünkü kural')
    plan(51, ETIKET, yak(PASTA, 1.4, 1.6), [], [et(51, (PASTA[0] - 950, PASTA[1] - 200), 'protein: 4', t0=WL(51, 'protein'), size=72)])
    plan(52, ETIKET, yak(PASTA, 1.6, 1.8), [], [et(52, (PASTA[0] - 850, PASTA[1] - 200), 'karbonhidrat: 4', size=66)])
    plan(53, ETIKET, yak(PASTA, 1.8, 2.0), [], [et(53, (PASTA[0] - 750, PASTA[1] - 150), 'yağ: 9', size=80), vurgu(53, kutu((2040, 760), 200, 130), KIRMIZI)])
    plan(54, LAB, gen(640, 960, 1.0, 1.06), [], [et(54, LABX, 'alkol: 7', size=100)])
    plan(55, KAPAK, yak(KART, 1.4, 1.6), [], [vurgu(55, kutu(KART, 330, 200), SARI)])
    plan(56, BOMBA, gen(1440, 960, 1.0, 1.06), [], [et(56, (1440, 300), 'artık kimse yakmıyor', size=70)])
    plan(57, ETIKET, kay(TARTI, KASELER, 1.5), [], [et(57, (1440, 300), 'et, lavaş, yağ', t0=WL(57, 'tarif'), size=70)])
    plan(58, ETIKET, yak(PASTA, 1.5, 1.35), [], [akis(58, [KASELER, (1600, 1100), PASTA], SARI, .8, 7, 18)])
    plan(59, LAB, gen(640, 960, 1.0, 1.1), [], [et(59, LABX, 'ölçüm değil, hesap', size=70)])
    plan(60, KAPAK, yak(YUZ, 1.4, 1.6, 250))
    plan(61, LAB, gen(640, 960, 1.06, 1.12), [], [et(61, LABX, 'ne kadar doğru?', size=80)])
    plan(62, LAB, gen(640, 960, 1.12, 1.06), [], [et(62, LABX, 'yemeğe göre değişir', size=64)])

    # ---------------------------------------------------------------- BADEM SÜRPRİZİ (63-76)
    baslik(63, 'BADEM SÜRPRİZİ', 'hepsi sana geçer mi?')
    plan(63, BADEM, gen(1440, 960, 1.0, 1.05))
    plan(64, BADEM, yak(MIDE, 1.3, 1.5, 150), [], [et(64, (1700, 350), 'Amerika Tarım Bakanlığı', size=60)])
    kaynak(64, 'USDA ARS, 2018; Novotny ve ark., 2012', 'AJCN, bademin kullanılabilir enerjisi')
    plan(65, LAB, gen(640, 960, 1.0, 1.08), [], [et(65, LABX, 'etiket: 170', t0=WL(65, '28'), size=100)])
    a66 = WL(66, '129')
    plan(66, LAB, gen(640, 960, 1.08, 1.14), [], [et(66, LABX, 'ölçülen: 129', t0=a66, size=100)])
    cues.append({'t': round(a66, 3), 'type': 'boom'})
    plan(67, BADEM, gen(1440, 960, 1.1, 1.0), [], [et(67, (1440, 250), '%32 daha az', size=110)])
    plan(68, LAB, gen(640, 960, 1.0, 1.06), [], [et(68, LABX, 'ceviz: %21', size=100)])
    plan(69, BADEM, yak(KUTULAR, 1.3, 1.45))
    plan(70, BADEM, yak(KUTULAR, 1.6, 1.8), [], [vurgu(70, kutu(KUTULAR, 280, 200), SARI), et(70, (KUTULAR[0], KUTULAR[1] - 500), 'sert hücre duvarı', size=66)])
    plan(71, BADEM, kay(KUTULAR, CIKIS, 1.35), [], [akis(71, BAGIRSAK, SARI, .7, 7, 18)])
    plan(72, BADEM, yak(CIKIS, 1.5, 1.7, -200), [], [et(72, (CIKIS[0] - 900, CIKIS[1] - 400), 'yağın bir kısmı kullanılmadan', size=54)])
    plan(73, KAPAK, yak(DURUM, 1.3, 1.5, -100))
    plan(74, LAB, gen(640, 960, 1.0, 1.1), [], [et(74, LABX, 'yenen her kalori geçmez', size=58)])
    plan(75, KAPAK, yak(YUZ, 1.5, 1.7, 250), [], [et(75, (1000, 400), 'ama...', size=110)])
    plan(76, LAB, gen(640, 960, 1.0, 1.08), [], [et(76, LABX, 'hata her zaman lehine değil', size=54)])

    # ---------------------------------------------------------------- MENÜ NE KADAR TUTUYOR? (77-92)
    baslik(77, 'MENÜ TESTİ', '269 yemek')
    plan(77, LAB, gen(640, 960, 1.0, 1.05), [], [et(77, LABX, '42 restoran, 269 yemek', size=58)])
    kaynak(77, 'Urban ve ark., 2011', 'JAMA; Tufts Üniversitesi')
    plan(78, BOMBA, gen(1440, 960, 1.0, 1.06), [], [et(78, (1440, 300), 'ölç ve karşılaştır', size=70)])
    plan(79, LAB, gen(640, 960, 1.0, 1.06), [], [et(79, LABX, 'ortalama: +10', size=90)])
    plan(80, MENU, yak(PANO, 1.3, 1.45, 150))
    a81 = WL(81, 'en')
    plan(81, LAB, gen(640, 960, 1.0, 1.1), [], [et(81, LABX, '5 yemekten 1\'i: +100', t0=a81, size=66)])
    plan(82, LAB, gen(640, 960, 1.1, 1.16), [], [et(82, LABX, '+1000', t0=WL(82, '1000'), size=170)])
    cues.append({'t': round(WL(82, '1000'), 3), 'type': 'boom'})
    plan(83, MENU, yak(M450, 1.7, 1.9, 100), [], [vurgu(83, kutu(M450, 200, 120), KIRMIZI)])
    plan(84, MENU, kay(M450, M180, 1.6), [], [et(84, (1440, 1200), 'salata ve çorba', size=70)])
    plan(85, MENU, yak(M500, 1.7, 1.9, 100), [], [vurgu(85, kutu(M500, 200, 120), KIRMIZI), et(85, (M500[0], M500[1] + 450), 'tatlılar: hepsi fazla', size=62)])
    plan(86, LAB, gen(640, 960, 1.0, 1.08), [], [et(86, LABX, 'neden?', size=130)])
    plan(87, MUTFAK, gen(1440, 960, 1.0, 1.05))
    plan(88, MUTFAK, gen(1440, 800, 1.1, 1.18))
    plan(89, MUTFAK, kay(YAG, ET, 1.5), [], [vurgu(89, kutu(YAG, 330, 200), SARI, t0=WL(89, 'yağı')), vurgu(89, kutu(ET, 330, 330), KIRMIZI, t0=WL(89, 'eti'))])
    plan(90, MUTFAK, kay(TABAK1, TABAK3, 1.45), [], [et(90, (1440, 1200), 'hesap: tek ideal tarif', size=64)])
    plan(91, MUTFAK, yak(TABAK2, 1.5, 1.7, -200), [], [et(91, (TABAK2[0], TABAK2[1] - 600), 'ikiz değil, kardeş', size=70)])
    plan(92, LAB, gen(640, 960, 1.0, 1.08), [], [et(92, LABX, 'rakam bir tahmin', size=76)])

    # ---------------------------------------------------------------- SEÇİMİN DEĞİŞİR Mİ? (93-110)
    baslik(93, 'SEÇİMİN DEĞİŞİR Mİ?', 'rakam ve beyin')
    plan(93, MENU, gen(1440, 960, 1.0, 1.05), [emre('kasin', x=2350, h=1050)])
    plan(94, LAB, gen(640, 960, 1.0, 1.06), [], [et(94, LABX, 'bilim merak etti', size=76)])
    plan(95, LAB, gen(640, 960, 1.06, 1.12), [], [et(95, LABX, '19 çalışma', size=110)])
    kaynak(95, 'Long ve ark., 2015', 'American Journal of Public Health, meta-analiz')
    plan(96, LAB, gen(640, 960, 1.0, 1.08), [], [et(96, LABX, '-18 kalori', t0=WL(96, '18'), size=120)])
    plan(97, MENU, yak(MUSTERI, 1.3, 1.45, -200), [], [et(97, (1440, 450), 'restoranlarda: -8, anlamsız', size=62)])
    plan(98, KAPAK, yak(DURUM, 1.3, 1.5, -100))
    plan(99, KAPAK, yak(YUZ, 1.6, 1.8, 250))
    plan(100, LAB, gen(640, 960, 1.0, 1.08), [], [et(100, LABX, '1200 = soyut', size=100)])
    plan(101, MENU, gen(1440, 700, 1.3, 1.4))
    plan(102, SAHIL, gen(1440, 960, 1.0, 1.05))
    plan(103, SAHIL, kay(YOLYAKIN, UFUK, 1.3), [], [akis(103, [YOLYAKIN, (800, 1100), UFUK], SARI, .6, 7, 18)])
    plan(104, LAB, gen(640, 960, 1.0, 1.08), [], [et(104, LABX, '14 çalışma', size=110)])
    kaynak(104, 'Daley ve ark., 2019', 'J Epidemiol Community Health; Birmingham ve Loughborough')
    plan(105, LAB, gen(640, 960, 1.08, 1.14), [], [et(105, LABX, '-65 kalori', t0=WL(105, '65'), size=120)])
    plan(106, LAB, gen(640, 960, 1.0, 1.06), [], [et(106, LABX, 'az ve çoğu laboratuvarda', size=56)])
    plan(107, SAHIL, yak(BANK, 1.3, 1.5, 100), [], [et(107, (1500, 450), '229 kalori = 42 dk', size=80)])
    a108 = WL(108, '3,5')
    plan(108, SAHIL, kay(YOLYAKIN, UFUK, 1.2), [emre('dur', x=1700, h=900)], [et(108, (1900, 400), '1200 = ~3,5 saat', t0=a108, size=90)])
    cues.append({'t': round(a108, 3), 'type': 'boom'})
    plan(109, SAHIL, yak(UFUK, 1.6, 1.9))
    varsayim(109, 'kaba hesap, kişiye göre değişir')
    plan(110, KAPAK, yak(AYRAN, 1.5, 1.7, -200), [], [vurgu(110, kutu(AYRAN, 180, 250), MAVI)])

    # ---------------------------------------------------------------- MENÜYE DÖNÜŞ (111-124)
    baslik(111, 'MENÜYE DÖNÜŞ', '3 cevap')
    plan(111, MENU, gen(1440, 960, 1.0, 1.05))
    plan(112, MENU, yak(M1200, 1.6, 1.8, 100), [], [vurgu(112, kutu(M1200, 200, 120), KIRMIZI)])
    plan(113, ETIKET, yak(PASTA, 1.4, 1.6), [], [et(113, (PASTA[0] - 900, PASTA[1]), '4, 4, 9', size=110)])
    plan(114, LAB, gen(640, 960, 1.0, 1.06), [], [et(114, LABX, 'doğru mu?', size=110)])
    plan(115, MUTFAK, kay(TABAK1, TABAK3, 1.4), [], [et(115, (1440, 1200), 'yaklaşık', size=90)])
    plan(116, LAB, gen(640, 960, 1.06, 1.12), [], [et(116, LABX, 'hepsi geçer mi?', size=90)])
    plan(117, BADEM, gen(1440, 960, 1.0, 1.08), [], [et(117, (1440, 250), 'her zaman değil', size=90)])
    plan(118, LAB, gen(640, 960, 1.0, 1.1), [], [et(118, LABX, 'terazi değil, pusula', size=66)])
    plan(119, MENU, kay(M1200, M450, 1.5), [], [vurgu(119, kutu(M1200, 200, 120), KIRMIZI), vurgu(119, kutu(M450, 200, 120), YESIL, t0=WL(119, 'salata'))])
    plan(120, LAB, gen(640, 960, 1.06, 1.12), [], [et(120, LABX, 'diyet tavsiyesi değil', size=62)])
    varsayim(120, 'sen ve menü hikâye, araştırmalar gerçek')
    plan(121, KAPAK, gen(1440, 960, 1.1, 1.18), [], [vurgu(121, kutu(KART, 330, 200), SARI)])
    plan(122, MENU, gen(1440, 960, 1.05, 1.1), [emre('eller', x=2350, h=1050)], [et(122, (900, 1300), 'dürüm mü, salata mı?', size=70)])
    plan(123, MENU, gen(1440, 960, 1.1, 1.14), [emre('eller', x=2350, h=1050)], [et(123, (900, 1300), 'yorumlara yaz', size=80)])
    plan(124, KAPAK, lambda a, b: [(a, 1440, 960, 1.12), (b, 1440, 960, 1.0)])

    P.sort(key=lambda p: p.t0)
    cues = sorted({round(q['t'], 2): q for q in cues if q['t'] > .5}.values(), key=lambda q: q['t'])
    return {
        'aspect': ASPECT,
        'planlar': P,
        'sure': son,
        'kapak': {'dev': '1200?', 'alt': 'doğru mu?', 'until': 1.9, 'y': .10},
        'sarsinti': sars,
        'kartlar': kartlar,
        'altyazi_y': .86,
        'cues': cues,
    }
