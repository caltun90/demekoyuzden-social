# Yeni yıl kararın kaç gün yaşar? "21 gün" efsanesi ve gerçek sayı (uzun video, 31 Aralık 2026, çizgi stili 16:9, "sen olsaydın").
# Gündem: yılbaşı ve yeni yıl kararları. 8 yeni görsel 31 Aralık'ta ChatGPT (Chrome) ile çizildi, ekran yakalama yoluyla alındı;
# lab-masa, salon-aksam, yilbasi-salon arkaplan/ klasöründen yeniden kullanıldı.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', 'cizgi'))
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, ef_patlama, ef_yukselen, ef_dalga
from yardimci import ef_etiket, ef_yol_akis, ef_donen_yay

ASPECT = '16:9'
KAPAK, DOLU, BOS, CAYIR = 'kapak-21-gun.png', 'salon-ocak-dolu.png', 'salon-subat-bos.png', 'cayir-patika.png'
YATAK, OFIS, BEYIN, UYELIK = 'yatak-ocak.png', 'ofis-60lar.png', 'beyin-patika.png', 'salon-uyelik.png'
LAB, SALON, YSALON = 'lab-masa.png', 'salon-aksam.png', 'yilbasi-salon.png'
YER = 1800
# Görsellere göre noktalar (dünya pikseli; 1536x1024 görsel = 2880x1920 dünya; lab-masa dikey: 1280x1920)
YUZ, KONSOL, FISEK, BOSDUVAR = (1740, 630), (1140, 960), (2520, 300), (360, 960)
SIRA, BANTLAR, ONKOSAN, PENCERE = (2220, 1320), (1800, 720), (300, 1200), (1500, 300)
BBANT, AG, CALI, SISE = (1620, 780), (510, 1290), (1410, 1380), (2448, 1410)
YOL_ALT, YOL_ORTA, YOL_UZAK, IZ, GUNES, OTLAR = (360, 1800), (600, 1200), (900, 600), (2220, 1200), (1020, 420), (2400, 900)
TAKVIM, ALARM, YATAKP, AYAKKABI, YPENCERE = (870, 360), (360, 1320), (1500, 1140), (2580, 1200), (2280, 420)
DAKTILO, KAGIT, TELEFON, KOLTUK, AYNA, TABLO = (720, 1260), (1440, 1320), (2400, 1260), (1680, 840), (1740, 1650), (810, 360)
KONTROL, GENISYOL, DARYOL = (930, 540), (1440, 1020), (2340, 840)
KARTLAR, KAVANOZ, KUMBARA, POSTER = (480, 1200), (1620, 900), (2460, 1320), (2460, 420)
YFISEK = (1380, 270)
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

    # ---------------------------------------------------------------- GİRİŞ (0-8)
    b0 = WL(0, 'spora')
    P.append(Plan(0, c[1], KAPAK, [(0, 1700, 880, 1.25), (b0, 1680, 900, 1.32), (c[1], 1640, 920, 1.22)],
                  efektler=[vurgu(0, kutu(YUZ, 260, 220), SARI, t0=b0)]))
    cues.append({'t': round(b0, 3), 'type': 'boom'})
    p1 = WL(1, 'havai')
    plan(1, YSALON, yak(YFISEK, 1.3, 1.5, 200), [], [pat(p1, (YFISEK[0] + 150, YFISEK[1] + 60), 120)])
    plan(2, YSALON, gen(1440, 960, 1.04, 1.1), [emre('eller', x=1350, h=1000)], [et(2, (2150, 500), 'koşu, şeker, telefon', size=60)])
    plan(3, LAB, gen(640, 960, 1.0, 1.06), [], [et(3, LABX, '21 gün?', t0=WL(3, '21'), size=120)])
    plan(4, YATAK, yak(TAKVIM, 1.3, 1.45, 150), [], [et(4, (TAKVIM[0] + 700, TAKVIM[1] + 150), '3 hafta', size=90)])
    plan(5, OFIS, gen(1440, 960, 1.0, 1.06), [], [et(5, (1440, 260), 'bambaşka bir sayı', size=80)])
    plan(6, KAPAK, gen(1600, 900, 1.12, 1.2))
    varsayim(6, 'kararını tutmaya çalışan kişi hikâye')
    plan(7, LAB, gen(640, 960, 1.0, 1.06), [], [et(7, LABX, 'araştırmalar gerçek', size=66)])
    plan(8, YATAK, gen(1440, 960, 1.05, 1.1), [], [et(8, (1440, 260), 'kaç gün?', size=100)])

    # ---------------------------------------------------------------- BİRİNCİ GÜN (9-21)
    baslik(9, 'BİRİNCİ GÜN', 'herkes salonda')
    plan(9, YATAK, gen(1440, 960, 1.0, 1.05))
    plan(10, YATAK, yak(ALARM, 1.5, 1.7, -100), [], [don(10, ALARM, 230, 110, 3.0, SARI)])
    plan(11, DOLU, gen(1440, 960, 1.0, 1.05))
    plan(12, DOLU, kay(BANTLAR, SIRA, 1.35), [], [vurgu(12, kutu(SIRA, 330, 430), SARI, t0=WL(12, 'sıra'))])
    plan(13, DOLU, gen(1440, 900, 1.08, 1.0), [], [et(13, (1440, 260), 'milyonlarca aynı karar', size=70)])
    plan(14, LAB, gen(640, 960, 1.0, 1.06), [], [et(14, LABX, 'taze başlangıç etkisi', t0=WL(14, 'taze'), size=58)])
    plan(15, DOLU, yak(ONKOSAN, 1.4, 1.6, -150))
    kaynak(15, 'Dai, Milkman ve Riis, 2014', 'Management Science, taze başlangıç etkisi')
    plan(16, LAB, gen(640, 960, 1.06, 1.12), [], [et(16, LABX, 'hafta, ay, yıl başı', size=64)])
    plan(17, YSALON, gen(1440, 960, 1.0, 1.06), [], [et(17, (1440, 300), 'doğum günü sonrası da', size=66)])
    plan(18, LAB, gen(640, 960, 1.0, 1.06), [], [et(18, LABX, '"diyet" aramaları', size=66)])
    plan(19, YATAK, yak(TAKVIM, 1.5, 1.7, 150), [], [vurgu(19, kutu(TAKVIM, 330, 230), KIRMIZI)])
    plan(20, SALON, gen(1440, 960, 1.0, 1.06), [emre('serin', x=1100, h=1100)], [et(20, (2000, 600), 'yeni ben', size=80)])
    plan(21, DOLU, gen(1440, 960, 1.0, 1.08))

    # ---------------------------------------------------------------- 21 GÜN EFSANESİ (22-32)
    baslik(22, '21 GÜN EFSANESİ', 'nereden çıktı?')
    plan(22, OFIS, gen(1440, 960, 1.0, 1.05))
    plan(23, OFIS, yak(DAKTILO, 1.3, 1.45, -200))
    plan(24, OFIS, kay(DAKTILO, KAGIT, 1.35), [], [et(24, (1440, 260), '1960, bir estetik cerrah', size=70)])
    kaynak(24, 'UCL Behaviour and Health blog, 2012', 'Maxwell Maltz, Psycho-Cybernetics (1960)')
    plan(25, OFIS, yak(AYNA, 1.4, 1.6, -300), [], [vurgu(25, kutu(AYNA, 270, 130), SARI), et(25, (AYNA[0], AYNA[1] - 550), 'yeni yüz: ~21 gün', size=64)])
    plan(26, YSALON, gen(1440, 960, 1.0, 1.06), [], [et(26, (1440, 300), 'yeni ev: ~3 hafta', size=70)])
    plan(27, LAB, gen(640, 960, 1.0, 1.06), [], [et(27, LABX, 'ölçüm değil, gözlem', size=62)])
    plan(28, OFIS, yak(KAGIT, 1.6, 1.8, -200), [], [et(28, (KAGIT[0], KAGIT[1] - 520), '"en az" 21 gün', t0=WL(28, 'en'), size=72)])
    plan(29, OFIS, yak(KAGIT, 1.8, 1.5, -200), [], [et(29, (KAGIT[0], KAGIT[1] - 520), '21 gün', size=90)])
    plan(30, LAB, gen(640, 960, 1.0, 1.1), [], [et(30, LABX, '21', size=200)])
    plan(31, SALON, gen(1440, 960, 1.0, 1.06), [emre('dur', x=1100, h=1100)])
    plan(32, LAB, gen(640, 960, 1.06, 1.0), [], [et(32, LABX, 'hiç test edilmedi', size=66)])

    # ---------------------------------------------------------------- GERÇEK SAYI (33-56)
    baslik(33, 'GERÇEK SAYI', 'Londra deneyi')
    plan(33, LAB, gen(640, 960, 1.0, 1.05))
    plan(34, LAB, gen(640, 960, 1.05, 1.1), [], [et(34, LABX, 'University College London', size=54)])
    plan(35, LAB, gen(640, 960, 1.1, 1.04), [], [et(35, LABX, '2010', size=130)])
    kaynak(35, 'Lally ve ark., 2010', 'European Journal of Social Psychology')
    plan(36, CAYIR, gen(1440, 960, 1.0, 1.05), [], [et(36, (1440, 260), '~100 gönüllü', size=80)])
    plan(37, SALON, gen(1440, 960, 1.0, 1.06), [emre('tutuyor', x=1100, h=1100)], [et(37, (2000, 600), 'her öğlen meyve', size=66)])
    plan(38, SALON, gen(1440, 960, 1.06, 1.12), [emre('bardak', x=1100, h=1100)], [et(38, (2000, 600), 'kahvaltıdan sonra su', size=60)])
    plan(39, BOS, yak(BBANT, 1.3, 1.45), [], [et(39, (1440, 300), 'akşam koşusu', size=80)])
    plan(40, LAB, gen(640, 960, 1.0, 1.06), [], [et(40, LABX, 'ne kadar otomatik?', size=62)])
    plan(41, LAB, gen(640, 960, 1.06, 1.12), [], [yuksel(41, [(400, 1300), (640, 1200), (900, 1300)], MAVI, .8, 220)])
    a42 = WL(42, 'ortalama')
    plan(42, LAB, gen(640, 960, 1.0, 1.12), [], [et(42, LABX, '66 gün', t0=a42, size=150)])
    cues.append({'t': round(a42, 3), 'type': 'boom'})
    plan(43, LAB, gen(640, 960, 1.12, 1.04), [], [et(43, LABX, '21 x 3+', size=110)])
    plan(44, CAYIR, gen(1440, 960, 1.0, 1.06))
    plan(45, CAYIR, yak(YOL_ALT, 1.4, 1.6, -300), [], [et(45, (YOL_ALT[0] + 600, YOL_ALT[1] - 500), 'en hızlı: 18 gün', size=66)])
    plan(46, CAYIR, yak(IZ, 1.4, 1.6), [], [et(46, (IZ[0] - 200, IZ[1] - 500), 'en yavaş: ~254 gün', size=66)])
    plan(47, CAYIR, kay(YOL_ALT, IZ, 1.3))
    plan(48, LAB, gen(640, 960, 1.0, 1.06), [], [et(48, LABX, 'fark nerede?', size=90)])
    plan(49, SALON, gen(1440, 960, 1.0, 1.06), [emre('bardak', x=1100, h=1100)], [et(49, (2000, 600), 'basit: hızlı', size=76)])
    plan(50, BOS, yak(AG, 1.4, 1.6, -150), [], [et(50, (AG[0] + 700, AG[1] - 400), 'zor: yavaş', size=76)])
    plan(51, KAPAK, yak(YUZ, 1.3, 1.45, 200))
    plan(52, YATAK, yak(AYAKKABI, 1.5, 1.7, -100), [], [vurgu(52, kutu(AYAKKABI, 300, 180), KIRMIZI, t0=WL(52, 'ayakkabı'))])
    plan(53, SALON, gen(1440, 960, 1.04, 1.1), [emre('serin', x=1100, h=1100)])
    plan(54, YATAK, yak(TAKVIM, 1.4, 1.6, 150), [], [et(54, (TAKVIM[0] + 700, TAKVIM[1] + 150), '1 gün kaçırmak: sorun yok', size=56)])
    plan(55, LAB, gen(640, 960, 1.0, 1.06), [], [et(55, LABX, 'sıfırlamıyor', size=84)])
    plan(56, BOS, gen(1440, 960, 1.0, 1.06), [], [et(56, (1440, 260), 'düzensiz: alışkanlık yok', size=66)])

    # ---------------------------------------------------------------- BEYİNDEKİ PATİKA (57-73)
    baslik(57, 'BEYİNDEKİ PATİKA', '66 gün boyunca')
    plan(57, BEYIN, gen(1440, 960, 1.0, 1.05))
    plan(58, BEYIN, gen(1440, 900, 1.05, 1.12))
    plan(59, CAYIR, gen(1440, 900, 1.0, 1.06))
    plan(60, CAYIR, yak(OTLAR, 1.4, 1.6), [], [akis(60, [(2700, 1800), IZ, OTLAR], YESILP, .5, 5, 16)])
    plan(61, CAYIR, yak(IZ, 1.6, 1.8, -100))
    plan(62, CAYIR, kay(YOL_ALT, YOL_UZAK, 1.3), [], [akis(62, [YOL_ALT, YOL_ORTA, YOL_UZAK], SARI, .8, 8, 18)])
    plan(63, CAYIR, gen(1440, 960, 1.08, 1.0))
    plan(64, BEYIN, kay(KONTROL, GENISYOL, 1.35), [], [ok(64, (KONTROL[0] + 250, KONTROL[1] + 150), (GENISYOL[0] - 100, GENISYOL[1] + 100), None, SARI, kalin=14)])
    kaynak(64, 'Wood ve Rünger, 2016', 'Annual Review of Psychology, alışkanlık psikolojisi')
    plan(65, BEYIN, yak(GENISYOL, 1.4, 1.6))
    plan(66, BEYIN, yak(GENISYOL, 1.6, 1.8, -100), [], [vurgu(66, kutu(GENISYOL, 380, 260), SARI)])
    plan(67, BEYIN, gen(1440, 960, 1.1, 1.0))
    plan(68, LAB, gen(640, 960, 1.0, 1.06), [], [et(68, LABX, 'her saat titreşen saat', size=58)])
    kaynak(68, 'Wood, Quinn ve Kashy, 2002', 'Journal of Personality and Social Psychology')
    plan(69, SALON, gen(1440, 960, 1.0, 1.06), [emre('kasin', x=1100, h=1100)])
    plan(70, LAB, gen(640, 960, 1.0, 1.08), [], [et(70, LABX, '~%40 alışkanlık', t0=WL(70, 'yaklaşık'), size=80)])
    plan(71, BEYIN, kay(GENISYOL, (1000, 1300), 1.4), [], [akis(71, [(1100, 1500), GENISYOL, (1700, 500)], KIRMIZI, .6, 6, 18)])
    plan(72, BEYIN, yak(DARYOL, 1.5, 1.7), [], [vurgu(72, kutu(DARYOL, 220, 330), YESILP)])
    plan(73, SALON, gen(1440, 960, 1.06, 1.12), [emre('basi-donen', x=1100, h=1100)])

    # ---------------------------------------------------------------- ÇIKIŞ GÜNÜ (74-83)
    baslik(74, 'ÇIKIŞ GÜNÜ', 'Ocak\'ın ikinci haftası')
    plan(74, YATAK, gen(1440, 960, 1.0, 1.05))
    plan(75, YATAK, yak(TAKVIM, 1.4, 1.6, 150))
    plan(76, YATAK, yak(TAKVIM, 1.6, 1.8, 150), [], [vurgu(76, kutu(TAKVIM, 330, 230), KIRMIZI)])
    plan(77, YATAK, kay(YPENCERE, YATAKP, 1.35), [], [don(77, ALARM, 200, 90, 3.0, KIRMIZI)])
    plan(78, BOS, gen(1440, 960, 1.0, 1.06), [], [et(78, (1440, 260), 'bırakanlar günü', size=86)])
    kaynak(78, 'Strava ve Runna, Aralık 2026', '"Quitter\'s Day" verisi')
    plan(79, LAB, gen(640, 960, 1.0, 1.08), [], [et(79, LABX, '12 Ocak', t0=WL(79, 'o'), size=130)])
    plan(80, BOS, yak(CALI, 1.4, 1.6, -200), [], [akis(80, [(300, 1450), CALI, (2600, 1350)], TURUNCU, .5, 4, 14)])
    plan(81, LAB, gen(640, 960, 1.0, 1.06), [], [et(81, LABX, 'net hedef: %15 daha fazla', size=52)])
    plan(82, DOLU, yak(ONKOSAN, 1.3, 1.45, -150), [], [et(82, (900, 400), 'yarış planı: %45 daha fazla', size=58)])
    plan(83, SALON, gen(1440, 960, 1.0, 1.06), [emre('eller', x=1100, h=1100)], [et(83, (2000, 600), 'net hedef', size=84)])

    # ---------------------------------------------------------------- PAHALI ÜYELİK (84-95)
    baslik(84, 'PAHALI ÜYELİK', 'para motive eder mi?')
    plan(84, UYELIK, gen(1440, 960, 1.0, 1.05))
    plan(85, UYELIK, yak(KARTLAR, 1.4, 1.6, -100))
    plan(86, SALON, gen(1440, 960, 1.0, 1.06), [emre('serin', x=1100, h=1100)], [et(86, (2000, 600), '"mecburen giderim"', size=62)])
    plan(87, UYELIK, yak(POSTER, 1.3, 1.45, 300))
    kaynak(87, 'DellaVigna ve Malmendier, 2006', 'American Economic Review')
    plan(88, UYELIK, kay(KARTLAR, KAVANOZ, 1.3), [], [et(88, (1440, 260), '3 salon, binlerce üye', size=70)])
    plan(89, UYELIK, yak(KAVANOZ, 1.4, 1.6, -150), [], [et(89, (KAVANOZ[0], KAVANOZ[1] - 600), 'ayda 70$+, ~4,3 ziyaret', size=58)])
    a90 = WL(90, 'ziyaret')
    plan(90, UYELIK, yak(KAVANOZ, 1.6, 1.8, -150), [], [et(90, (KAVANOZ[0], KAVANOZ[1] - 600), 'ziyaret başı 17$+', t0=a90, size=72)])
    plan(91, UYELIK, yak(KUMBARA, 1.5, 1.7, -200), [], [et(91, (KUMBARA[0] - 400, KUMBARA[1] - 550), '10 giriş: 10$', size=72)])
    plan(92, LAB, gen(640, 960, 1.0, 1.06), [], [et(92, LABX, 'kararlılığı abartıyoruz', size=56)])
    plan(93, DOLU, gen(1440, 960, 1.05, 1.0))
    plan(94, DOLU, yak(SIRA, 1.4, 1.55, -100), [], [et(94, (1440, 260), 'Ocak\'taki sen', size=80)])
    plan(95, BOS, gen(1440, 960, 1.0, 1.06), [], [et(95, (1440, 260), 'Şubat\'taki sen', size=80)])

    # ---------------------------------------------------------------- PATİKAYI AÇMAK (96-105)
    baslik(96, 'PATİKAYI AÇMAK', 'bilim ne öneriyor?')
    plan(96, CAYIR, gen(1440, 960, 1.0, 1.05))
    plan(97, CAYIR, yak(IZ, 1.3, 1.45, -200))
    plan(98, LAB, gen(640, 960, 1.0, 1.06), [], [et(98, LABX, '1. küçük başla', size=76)])
    plan(99, CAYIR, kay(IZ, OTLAR, 1.4), [], [et(99, (1440, 300), '1 saat değil, 10 dakika', size=66)])
    plan(100, LAB, gen(640, 960, 1.06, 1.12), [], [et(100, LABX, '2. aynı işarete bağla', size=60)])
    plan(101, SALON, gen(1440, 960, 1.0, 1.06), [emre('bardak', x=1100, h=1100)], [et(101, (2000, 600), 'kahvaltıdan sonra', size=64)])
    plan(102, SALON, gen(1440, 960, 1.06, 1.12), [emre('eller', x=1100, h=1100)], [et(102, (2000, 600), 'eğer..., o zaman...', size=66)])
    plan(103, YATAK, yak(TAKVIM, 1.4, 1.6, 150), [], [et(103, (TAKVIM[0] + 700, TAKVIM[1] + 150), '3. iki gün üst üste kaçırma', size=54)])
    plan(104, LAB, gen(640, 960, 1.0, 1.06), [], [et(104, LABX, '4. 21. günde pes etme', size=62)])
    plan(105, CAYIR, kay(YOL_ALT, YOL_UZAK, 1.25), [], [akis(105, [YOL_ALT, YOL_ORTA, YOL_UZAK], SARI, .7, 7, 18)])

    # ---------------------------------------------------------------- KAPANIŞ (106-116)
    baslik(106, 'O GECE', 'yeni yıl')
    plan(106, YSALON, gen(1440, 960, 1.0, 1.06))
    p107 = WL(107, 'havai')
    plan(107, KAPAK, yak(FISEK, 1.3, 1.5, 200), [], [pat(p107, FISEK, 120)])
    plan(108, KAPAK, yak(YUZ, 1.3, 1.45, 200))
    plan(109, YATAK, kay(YPENCERE, ALARM, 1.3))
    plan(110, CAYIR, yak(IZ, 1.4, 1.6, -100))
    plan(111, KAPAK, gen(1600, 900, 1.1, 1.04))
    varsayim(111, 'kişi varsayım, araştırmalar gerçek')
    plan(112, LAB, gen(640, 960, 1.0, 1.06), [], [et(112, LABX, 'sağlık tavsiyesi değil', size=60)])
    plan(113, YSALON, gen(1440, 960, 1.04, 1.1), [emre('eller', x=1350, h=1000)], [et(113, (2150, 450), 'senin alışkanlığın?', size=62)])
    plan(114, YSALON, gen(1440, 960, 1.1, 1.14), [emre('eller', x=1350, h=1000)])
    plan(115, KAPAK, yak(FISEK, 1.3, 1.4, 200), [], [et(115, (2300, 900), 'iyi seneler!', size=80)])
    plan(116, KAPAK, lambda a, b: [(a, 1440, 960, 1.1), (b, 1440, 960, 1.0)])

    P.sort(key=lambda p: p.t0)
    cues = sorted({round(q['t'], 2): q for q in cues if q['t'] > .5}.values(), key=lambda q: q['t'])
    return {
        'aspect': ASPECT,
        'planlar': P,
        'sure': son,
        'kapak': {'dev': '21 gün değil!', 'alt': 'peki kaç gün?', 'until': 1.9, 'y': .10},
        'sarsinti': sars,
        'kartlar': kartlar,
        'altyazi_y': .86,
        'cues': cues,
    }
