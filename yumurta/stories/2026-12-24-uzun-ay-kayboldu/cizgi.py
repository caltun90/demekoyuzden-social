# Bu gece Ay kayboldu: Dünya'da ilk ne değişir? (uzun video, 24 Aralık 2026, çizgi stili 16:9, "sen olsaydın").
# Gündem: 24 Aralık 2026 sabahı yılın en büyük süper Ay'ı (2018'den beri en yakın dolunay). 11 yeni görsel 24 Aralık'ta
# ChatGPT (Chrome) ile çizildi, ekran yakalama yoluyla alındı; diğer mekânlar arkaplan/ klasöründen yeniden kullanıldı.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', 'cizgi'))
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, ef_patlama, ef_yukselen, ef_dalga
from yardimci import ef_etiket, ef_yol_akis, ef_donen_yay

ASPECT = '16:9'
KAPAK, KOY, KORFEZ, GELGIT = 'kapak-ay-kayboldu.png', 'koy-gece-samanyolu.png', 'gelgit-korfez.png', 'dunya-ay-gelgit.png'
MERCAN, BOCEK, ASLAN, TOPAC = 'mercan-yumurta.png', 'bocek-samanyolu.png', 'aslan-savan.png', 'dunya-topac.png'
LAZER, TUTULMA, TAKVIM = 'ay-lazer.png', 'gunes-tutulmasi.png', 'takvim-ay-evreleri.png'
YATAK, LAB, SALON = 'yatak-odasi-gece.png', 'lab-masa.png', 'salon-aksam.png'
YER = 1800
# Görsellere göre noktalar (dünya pikseli; 1536x1024 görsel = 2880x1920 dünya; lab-masa dikey: 1280x1920)
BOS_AY, EMRE_YUZ, EMRE_EL = (2300, 480), (990, 840), (1800, 720)
SAMANYOLU, KOY_EV = (1440, 520), (1500, 1300)
KAYALIK, TEKNE, CAMUR = (2550, 700), (700, 1300), (1440, 1550)
DUNYA, AY, GUNES = (1350, 1000), (2580, 960), (230, 930)
SU_AY, YUMURTA, MERCANLAR = (1500, 150), (1440, 800), (1440, 1550)
BOCEKP, TOP, SAMANYOLU_B = (840, 1300), (2040, 1020), (900, 400)
ASLAN_YUZ, KULUBE = (1260, 1200), (2460, 900)
DUNYA_T, YALPA, AY_T = (960, 1020), (1020, 210), (2400, 720)
DUNYA_L, PANEL = (450, 300), (1800, 1440)
TUTUL, KOY_T = (1440, 480), (1440, 1500)
EVRELER, IZGARA, PENCERE_AY = (840, 520), (840, 1200), (2400, 450)
PENCERE, ABAJUR = (2280, 360), (340, 520)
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

    GUMUS = (200, 220, 255)

    # ---------------------------------------------------------------- GİRİŞ (0-10)
    b0 = WL(0, 'Ay')
    P.append(Plan(0, c[1], KAPAK, [(0, 2050, 700, 1.7), (b0, 2150, 600, 1.55), (c[1], 1700, 800, 1.3)],
                  efektler=[vurgu(0, kutu(BOS_AY, 380, 380), GUMUS, t0=b0)]))
    cues.append({'t': round(b0, 3), 'type': 'boom'})
    plan(1, KAPAK, yak(BOS_AY, 1.4, 1.6, 200), [], [et(1, (BOS_AY[0] - 200, BOS_AY[1] + 500), 'yılın en büyüğü', size=62)])
    plan(2, KAPAK, gen(1440, 960, 1.0, 1.08), [], [et(2, (2100, 1150), '2018\'den beri en yakın', t0=WL(2, 'Dünya'), size=58)])
    kaynak(2, 'NASA; Fox Weather, Aralık 2026', '24 Aralık dolunayı ~356.740 km')
    plan(3, KOY, gen(1440, 960, 1.05, 1.12), [], [et(3, (1440, 760), 'süper Ay', size=100)])
    plan(4, KAPAK, yak(EMRE_YUZ, 1.4, 1.55, 100))
    varsayim(4, 'Ay\'ın kaybolması ve günler hikâye', j=7)
    plan(5, KAPAK, yak(BOS_AY, 1.5, 1.8, 150), [], [vurgu(5, kutu(BOS_AY, 380, 380), GUMUS, t0=WL(5, 'ama'))])
    p6 = WL(6, 'yok')
    plan(6, KAPAK, yak(BOS_AY, 1.8, 2.0, 150), [], [pat(p6, BOS_AY, 140)])
    plan(7, LAB, gen(640, 960, 1.0, 1.06), [], [et(7, LABX, 'düşünce deneyi', size=72)])
    plan(8, GELGIT, gen(1440, 960, 1.0, 1.08))
    plan(9, KAPAK, yak(EMRE_YUZ, 1.6, 1.75, 100), [], [et(9, (EMRE_YUZ[0] + 300, EMRE_YUZ[1] - 450), 'sen değilsin', t0=WL(9, 'sen'), size=64)])
    plan(10, MERCAN, gen(1440, 1100, 1.1, 1.2), [], [et(10, (1440, 500), 'gözü olmayan canlılar', size=62)])

    # ---------------------------------------------------------------- İLK DAKİKA (11-27)
    baslik(11, 'İLK DAKİKA', 'karanlık')
    plan(11, KAPAK, gen(1440, 960, 1.0, 1.05), karart=.3)
    plan(12, KAPAK, gen(1440, 960, 1.05, 1.1), karart=.45)
    lab(13, '~100 kat', 110, t0=WL(13, 'yüz'))
    kaynak(13, 'Aydınlatma ölçümleri', 'dolunay ~0,1-0,3 lüks, aysız gece ~0,001')
    plan(14, KAPAK, yak((1700, 1500), 1.4, 1.55), [], [et(14, (1700, 1100), 'sokak lambaları', size=60)])
    plan(15, KOY, yak(KOY_EV, 1.3, 1.4), karart=.55)
    plan(16, KOY, gen(1440, 1300, 1.3, 1.2), karart=.3)
    plan(17, KOY, gen(1440, 800, 1.2, 1.1))
    s18 = WL(18, 'Samanyolu')
    plan(18, KOY, lambda a, b: [(a, 1440, 900, 1.1), (s18, 1440, 700, 1.15), (b, SAMANYOLU[0], SAMANYOLU[1] + 150, 1.35)], [],
         [et(18, (1440, 900), 'Samanyolu', t0=s18, size=90)])
    plan(19, TUTULMA, gen(1440, 700, 1.15, 1.25), [], [et(19, (1440, 1000), 'Ay ışığı = Güneş ışığı', size=62)])
    plan(20, LAB, gen(640, 960, 1.0, 1.06), [], [et(20, LABX, 'dev bir ayna', size=80)])
    plan(21, KAPAK, yak(BOS_AY, 1.6, 1.8, 150), [], [et(21, (BOS_AY[0] - 300, BOS_AY[1] + 500), 'ayna gitti', size=72)])
    plan(22, ASLAN, gen(1440, 960, 1.0, 1.06), karart=.2)
    plan(23, ASLAN, yak(KULUBE, 1.3, 1.45), [], [et(23, (KULUBE[0] - 300, KULUBE[1] - 350), 'Tanzanya', size=72)])
    kaynak(24, 'Packer ve ark. 2011, PLoS ONE', 'aslan saldırıları ve Ay döngüsü')
    plan(24, ASLAN, yak(ASLAN_YUZ, 1.3, 1.5, -150), [], [et(24, (ASLAN_YUZ[0], ASLAN_YUZ[1] - 650), 'dolunaydan sonraki akşamlar', size=56)])
    plan(25, ASLAN, yak(ASLAN_YUZ, 1.6, 1.8, -200))
    sars.append((c[25] + .4, 8))
    plan(26, ASLAN, gen(1440, 960, 1.1, 1.0), karart=.35)
    plan(27, KOY, gen(1440, 960, 1.05, 1.12), karart=.3)

    # ---------------------------------------------------------------- ERTESİ SABAH: GELGİT (28-39)
    baslik(28, 'ERTESİ SABAH', 'gelgit')
    plan(28, SALON, gen(1440, 960, 1.0, 1.06))
    plan(29, SALON, gen(1440, 960, 1.06, 1.12), [emre('saskin', x=1100, h=1150)])
    plan(30, KORFEZ, gen(1440, 960, 1.0, 1.08), [], [et(30, (1440, 500), 'Fundy Körfezi, Kanada', size=64)])
    plan(31, KORFEZ, yak(KAYALIK, 1.3, 1.45), [], [ok(31, (KAYALIK[0] - 300, 1400), (KAYALIK[0] - 300, 700), '16 m', SARI, yy=(KAYALIK[0] - 700, 1000))])
    kaynak(31, 'NOAA; Bay of Fundy', 'dünyanın en büyük gelgitleri, ~16 m')
    plan(32, KORFEZ, yak(TEKNE, 1.3, 1.45, -100), [], [et(32, (TEKNE[0] + 300, TEKNE[1] - 450), 'beklenenden küçük', size=60)])
    plan(33, GELGIT, gen(1440, 960, 1.0, 1.06))
    plan(34, GELGIT, kay((1350, 1000), (2000, 980), 1.25), [], [ok(34, (AY[0] - 200, AY[1]), (2000, 980), None, SARI, kalin=14),
                                                              vurgu(34, kutu((1950, 1000), 200, 300), MAVI, t0=WL(34, 'kabarma'))])
    plan(35, GELGIT, kay((1300, 960), (700, 960), 1.25), [], [et(35, (800, 600), 'Güneş: ~yarısı', t0=WL(35, 'yarısı'), size=64)])
    kaynak(35, 'NOAA Ocean Service', 'Güneş\'in gelgit gücü Ay\'ınkinin yarısı kadar')
    plan(36, GELGIT, gen(1440, 960, 1.08, 1.0), [], [et(36, (1440, 1650), 'küçük gelgitler', size=60, t0=WL(36, 'küçük'))])
    plan(37, KORFEZ, gen(1440, 960, 1.1, 1.15), [], [et(37, (1440, 500), 'Akdeniz: birkaç on santim', size=58)])
    plan(38, KORFEZ, yak(TEKNE, 1.4, 1.5, -100))
    plan(39, KORFEZ, yak(CAMUR, 1.3, 1.45, -300), [], [et(39, (CAMUR[0], CAMUR[1] - 600), 'kıyının yemek masası', size=60)])

    # ---------------------------------------------------------------- BİR HAFTA SONRA: MERCAN VE BÖCEK (40-62)
    baslik(40, 'BİR HAFTA SONRA', 'mercanlar')
    plan(40, MERCAN, gen(1440, 960, 1.0, 1.05))
    plan(41, MERCAN, gen(1440, 1100, 1.05, 1.12), [], [et(41, (1440, 500), 'Büyük Set Resifi', size=70)])
    plan(42, MERCAN, yak(MERCANLAR, 1.3, 1.45, -300))
    plan(43, MERCAN, kay((1440, 1300), (1440, 700), 1.3), [], [yuksel(43, [(600, 1300), (1440, 1350), (2300, 1300)], (255, 170, 190), 1.2, 400)])
    plan(44, MERCAN, yak(MERCANLAR, 1.5, 1.6, -300), [], [et(44, (1440, 900), 'gözü yok, takvimi var', size=60)])
    plan(45, LAB, gen(640, 960, 1.0, 1.06), [], [et(45, LABX, '2007', size=110)])
    kaynak(45, 'Levy ve ark. 2007, Science', 'Queensland Üniversitesi')
    plan(46, MERCAN, yak(MERCANLAR, 1.4, 1.6, -250), [], [et(46, (1440, 1000), 'kriptokrom', t0=WL(46, 'kriptokrom'), size=80)])
    plan(47, MERCAN, kay(SU_AY, (1440, 1200), 1.25), [], [akis(47, [(1500, 150), (1460, 600), (1440, 1000), (1440, 1350)], MAVI, .9, 8, 18)])
    plan(48, MERCAN, gen(1440, 960, 1.1, 1.05), karart=.4)
    plan(49, MERCAN, yak(YUMURTA, 1.3, 1.4), [], [et(49, (1440, 600), 'buluşma şansı azalır', size=60)], karart=.25)
    plan(50, MERCAN, gen(1440, 1000, 1.0, 1.08))
    plan(51, BOCEK, gen(1440, 960, 1.0, 1.06))
    plan(52, BOCEK, kay(BOCEKP, TOP, 1.3), [], [ok(52, (600, 1650), (2600, 1650), 'dümdüz', SARI, yy=(1600, 1500))])
    plan(53, BOCEK, yak(SAMANYOLU_B, 1.2, 1.3, 200), [], [et(53, (900, 900), 'kutuplanmış Ay ışığı', size=58)])
    kaynak(53, 'Dacke ve ark. 2003, Nature', 'gübre böceği Ay ışığıyla yön bulur')
    plan(54, BOCEK, yak(BOCEKP, 1.5, 1.7, -150), [], [et(54, (BOCEKP[0] + 300, BOCEKP[1] - 550), 'pusula: Ay', size=66)])
    plan(55, BOCEK, gen(1440, 960, 1.05, 1.1))
    plan(56, LAB, gen(640, 960, 1.0, 1.06), [], [et(56, LABX, '2013', size=110)])
    kaynak(56, 'Dacke ve ark. 2013, Current Biology', 'aysız gecede Samanyolu ile yön')
    plan(57, KOY, gen(1440, 700, 1.15, 1.25), [], [et(57, (1440, 1000), 'planetaryum', size=72)])
    plan(58, BOCEK, kay(BOCEKP, TOP, 1.35))
    plan(59, BOCEK, yak(BOCEKP, 1.6, 1.8, -200), [], [don(59, BOCEKP, 300, 200, 2.0, KIRMIZI), et(59, (BOCEKP[0] + 300, BOCEKP[1] - 600), 'karton şapka', size=60)])
    plan(60, BOCEK, lambda a, b: [(a, 1440, 960, 1.0), (b, SAMANYOLU_B[0] + 200, SAMANYOLU_B[1] + 200, 1.3)], [],
         [et(60, (1100, 800), 'ilk hayvan', size=80)])
    plan(61, BOCEK, gen(1440, 960, 1.05, 1.1))
    plan(62, KOY, yak(SAMANYOLU, 1.2, 1.35, 150))

    # ---------------------------------------------------------------- BİR AY SONRA: TAKVİM, TUTULMA, UYKU (63-80)
    baslik(63, 'BİR AY SONRA', 'takvim ve uyku')
    plan(63, TAKVIM, gen(1440, 960, 1.0, 1.05))
    plan(64, TAKVIM, yak(EVRELER, 1.3, 1.45, 300))
    plan(65, TAKVIM, kay(IZGARA, PENCERE_AY, 1.3), [], [et(65, (1440, 1500), 'ay = Ay', size=90)])
    plan(66, TAKVIM, yak(EVRELER, 1.5, 1.7, 100), [], [akis(66, [(270, 520), (840, 520), (1430, 520)], SARI, .5, 4, 18)])
    plan(67, TAKVIM, yak(EVRELER, 1.3, 1.4, 300), [], [et(67, (840, 900), '~29,5 gün', t0=WL(67, 'yirmi'), size=90)])
    kaynak(67, 'NASA', 'yeni aydan yeni aya ~29,5 gün')
    plan(68, TAKVIM, yak(IZGARA, 1.2, 1.3))
    plan(69, TUTULMA, gen(1440, 960, 1.0, 1.06))
    plan(70, TUTULMA, yak(TUTUL, 1.4, 1.6, 200), [], [et(70, (TUTUL[0], TUTUL[1] + 550), '400 kat büyük, 400 kat uzak', size=56)])
    kaynak(70, 'NASA Eclipse', 'Güneş ~400 kat büyük ve ~400 kat uzak')
    plan(71, TUTULMA, yak(TUTUL, 1.7, 2.0, 100), [], [vurgu(71, kutu(TUTUL, 260, 260), SARI)])
    plan(72, TUTULMA, gen(1440, 960, 1.15, 1.0), karart=.3)
    plan(73, YATAK, gen(1440, 960, 1.0, 1.08), [emre('battaniye', x=1750, h=900)])
    lab(74, '2013, Basel', 80)
    kaynak(74, 'Cajochen ve ark. 2013, Current Biology', '33 gönüllü, laboratuvar')
    plan(75, YATAK, yak(PENCERE, 1.4, 1.55, 250), [], [et(75, (PENCERE[0] - 300, PENCERE[1] + 500), 'Ay\'ı görmüyorlar', size=60)], karart=.3)
    lab(76, 'derin uyku -%30', 76, t0=WL(76, 'yüzde'))
    lab(77, '+5 dk, -20 dk uyku', 64, z0=1.06, z1=1.12)
    lab(78, '2021', 110)
    kaynak(78, 'Casiraghi ve ark. 2021, Science Advances', 'dolunay öncesi daha geç yatma')
    lab(79, 'tartışmalı', 96)
    plan(80, YATAK, gen(1600, 1000, 1.1, 1.15), [emre('kasin', x=1750, h=900)])

    # ---------------------------------------------------------------- MİLYONLARCA YIL (81-95)
    baslik(81, 'MİLYONLARCA YIL', 'eksen ve gün')
    plan(81, TOPAC, gen(1440, 960, 1.0, 1.05))
    plan(82, TOPAC, gen(1440, 960, 1.05, 1.1))
    plan(83, TOPAC, yak(DUNYA_T, 1.25, 1.4, -200), [], [don(83, YALPA, 260, 90, 1.5, SARI)])
    plan(84, TOPAC, kay(DUNYA_T, AY_T, 1.2), [], [vurgu(84, kutu(AY_T, 260, 260), GUMUS, t0=WL(84, 'dengeleyen'))])
    plan(85, TOPAC, yak(DUNYA_T, 1.3, 1.45, -300), [], [et(85, (DUNYA_T[0] + 200, 1650), '22-24,5°', t0=WL(85, 'yirmi'), size=96)])
    kaynak(85, 'NASA Earth Observatory', 'eksen eğikliği ~22,1-24,5°, 41.000 yıl')
    plan(86, TOPAC, yak(YALPA, 1.4, 1.55, 300), [], [don(86, YALPA, 260, 90, .6, SARI), et(86, (1440, 1650), '~41.000 yıl', size=80)])
    lab(87, '1993', 110)
    kaynak(87, 'Laskar ve ark. 1993, Nature', 'Ay\'sız eğiklik kaotik olabilir')
    plan(88, TOPAC, yak(DUNYA_T, 1.3, 1.4, -100), [], [don(88, YALPA, 420, 160, 3.2, KIRMIZI)])
    sars.append((c[88] + .5, 8))
    plan(89, TUTULMA, gen(1440, 1300, 1.1, 1.2), [], [et(89, (1440, 900), 'sert mevsimler', size=80)], karart=.2)
    lab(90, '2012', 110)
    kaynak(90, 'Lissauer ve ark. 2012, Icarus', 'savrulma daha sınırlı olabilir')
    lab(91, 'henüz net değil', 76)
    plan(92, GELGIT, gen(1440, 960, 1.0, 1.08), [], [don(92, DUNYA, 520, 520, .5, TURUNCU)])
    plan(93, GELGIT, yak(DUNYA, 1.3, 1.45), [], [et(93, (DUNYA[0], DUNYA[1] - 550), '~2 ms / yüzyıl', size=72)])
    kaynak(93, 'NASA; Stephenson ve ark. 2016', 'gelgit sürtünmesi günü uzatır')
    plan(94, TAKVIM, gen(1440, 960, 1.05, 1.1), [], [et(94, (840, 900), 'günler uzuyor', size=72)])
    plan(95, GELGIT, gen(1440, 960, 1.1, 1.0))

    # ---------------------------------------------------------------- GERÇEK HAYAT VE KAPANIŞ (96-109)
    baslik(96, 'GERÇEKTE', 'Ay ne yapıyor?')
    plan(96, KAPAK, gen(1440, 960, 1.0, 1.06))
    plan(97, LAZER, gen(1440, 960, 1.0, 1.06))
    plan(98, LAZER, kay(DUNYA_L, PANEL, 1.25), [], [akis(98, [DUNYA_L, (1100, 870), PANEL], YESIL, 1.4, 6, 18)])
    kaynak(98, 'NASA: Apollo retroreflektörleri', 'Ay\'a lazer menzil ölçümü')
    plan(99, LAZER, yak(PANEL, 1.4, 1.6, -150), [], [akis(99, [PANEL, (1100, 870), DUNYA_L], YESIL, 1.4, 6, 18)])
    l100 = WL(100, 'üç')
    plan(100, LAZER, gen(1440, 960, 1.05, 1.12), [], [et(100, (1440, 700), '+3,8 cm / yıl', t0=l100, size=100)])
    kaynak(100, 'NASA', 'Ay yılda ~3,8 cm uzaklaşıyor')
    plan(101, SALON, gen(1440, 960, 1.05, 1.12), [emre('saskin', x=1100, h=1150)], [et(101, (1900, 700), 'tırnak hızı', size=70)])
    plan(102, KOY, gen(1440, 960, 1.0, 1.06), [], [et(102, (1440, 800), '~356.700 km', t0=WL(102, 'üç'), size=96)])
    plan(103, KOY, gen(1440, 960, 1.06, 1.12), [], [et(103, (1440, 800), 'Şubat 2028', size=96)])
    kaynak(103, 'Watchers; NASA', 'sonraki daha yakın dolunay 10 Şubat 2028')
    plan(104, LAZER, gen(1440, 960, 1.1, 1.0))
    plan(105, KAPAK, gen(1440, 960, 1.05, 1.12))
    plan(106, MERCAN, gen(1440, 1000, 1.0, 1.06))
    varsayim(106, 'Ay\'ın kaybolması varsayım, bilgiler gerçek')
    plan(107, KAPAK, yak(EMRE_YUZ, 1.3, 1.4, 100), [], [et(107, (2200, 1150), 'ilk neyi fark ederdin?', size=60)])
    plan(108, KAPAK, gen(1440, 960, 1.1, 1.15))
    plan(109, KAPAK, lambda a, b: [(a, 1440, 960, 1.15), (b, 1440, 960, 1.0)])

    P.sort(key=lambda p: p.t0)
    cues = sorted({round(q['t'], 2): q for q in cues if q['t'] > .5}.values(), key=lambda q: q['t'])
    return {
        'aspect': ASPECT,
        'planlar': P,
        'sure': son,
        'kapak': {'dev': 'Ay yok', 'alt': 'bu gece kayboldu', 'until': 1.9, 'y': .10},
        'sarsinti': sars,
        'kartlar': kartlar,
        'altyazi_y': .86,
        'cues': cues,
    }
