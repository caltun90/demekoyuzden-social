# Eksi 20'de bir saat: vücudun seni korumak için ne yapar? (uzun video, 19 Aralık 2026, çizgi stili 16:9, "sen olsaydın").
# Gündem: Aralık 2026'da Türkiye'yi saran Sibirya soğukları ve kar uyarıları. 8 yeni görsel 19 Aralık'ta ChatGPT (Chrome)
# ile çizildi, ekran yakalama yoluyla alındı; diğer mekânlar arkaplan/ klasöründen yeniden kullanıldı.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', 'cizgi'))
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, ef_patlama, ef_yukselen, ef_dalga
from yardimci import ef_etiket, ef_yol_akis, ef_donen_yay

ASPECT = '16:9'
KAPAK, YOL, ARABA, EL = 'kapak-eksi-20.png', 'kar-yol-araba.png', 'araba-ici-buz.png', 'el-damar-kesit.png'
TERMAL, BOBREK, KYAG, KAHVE = 'termal-govde.png', 'bobrek-fabrika.png', 'kahverengi-yag.png', 'yol-kahvesi.png'
CILT_HAVA, CILT, KAS, KOL = 'cilt-hava-kesit.png', 'kesit-cilt.png', 'kas-igcigi.png', 'kol-kesit.png'
SINIR, TERMO, BURUN, LAB, ANTARK = 'sinir-yol.png', 'beyin-termostat.png', 'burun-kesit.png', 'lab-masa.png', 'antarktika.png'
SOKAK, DURAK = 'kis-sokak.png', 'durak-kis.png'
YER = 1800
# Görsellere göre noktalar (dünya pikseli; 1536x1024 görsel = 2880x1920 dünya)
ARAC = (2150, 1150)                 # kar-yol-araba: arabanın kaputu
TELEFON = (1560, 860)               # araba-ici-buz: torpido üstündeki telefon tutucu
KADRAN = (1050, 560)                # beyin-termostat: kadran
SINYAL = [(450, 900), (900, 1250), (1500, 1450), (2150, 1350), (2250, 900), (2300, 550)]   # sinir-yol: elden beyne
DAMAR_YOL = [(150, 1000), (900, 1000), (1500, 900), (2100, 700), (2650, 420)]               # el-damar-kesit: bilekten parmağa
KAPAKCIK = [(420, 570), (420, 690)]                         # bilekteki damar kapakları
PARMAK_UC = [(2650, 420), (2700, 900), (2600, 1300), (2300, 1650)]
GOVDE, ELLER, AYAKLAR = (1440, 860), [(950, 1110), (1930, 1110)], [(1080, 1790), (1800, 1790)]
KAFA = (1440, 230)
FILTRE, DAMLA, TANK = [(1100, 850), (1900, 850)], (1440, 1350), (1440, 1700)
GIRIS_BORU = [(0, 850), (500, 850), (900, 850)]
YAG_BOYUN, YAG_KOPRUCUK = [(450, 650), (1000, 650)], [(350, 1250), (1050, 1250)]
BALON = (2050, 900)
SOBA, CAY, CEKICI = (500, 1050), (1750, 1450), (2200, 700)
TUY = [(380, 1350), (640, 1350), (900, 1350)]      # kesit-cilt dikey görsel: dünya 1280x1920              # kesit-cilt: tüy kökleri
HAVA_Y, CILT_Y = 600, 950                                    # cilt-hava-kesit: hava katmanı ve deri yüzeyi
KASIGC = (1500, 800)
KOLM = (960, 1440)                  # kol-kesit dikey görsel: dünya 1920x2880
EMRE_KAPAK, ELLER_KAPAK = (1380, 1200), [(1100, 1250), (1650, 1250)]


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

    MAVI, SARI, KIRMIZI, YESIL, TURUNCU = (90, 190, 255), (255, 214, 64), (255, 90, 70), (120, 220, 120), (255, 150, 60)

    # ---------------------------------------------------------------- GİRİŞ (0-10)
    b0 = WL(0, 'bozuldu')
    P.append(Plan(0, c[1], KAPAK, [(0, 1380, 1150, 1.6), (b0, 1380, 1100, 1.4), (c[1], 1440, 1000, 1.15)],
                  efektler=[pat(b0, ELLER_KAPAK[0], 100)]))
    plan(1, SOKAK, gen(1440, 960, 1.0, 1.12), [], [et(1, (1440, 800), 'Sibirya soğukları', t0=WL(1, 'Sibirya'), size=72)])
    kaynak(1, 'Meteoroloji uyarıları, Aralık 2026', 'birçok ilde kar, don ve buzlanma')
    plan(2, DURAK, gen(1440, 960, 1.1, 1.18), [], [et(2, (1440, 850), 'il il uyarı', size=66)])
    plan(3, YOL, kay((900, 1000), (1900, 1050), 1.2), [emre('titre', x=800, h=820, hareket='titre')])
    varsayim(3, 'dağ yolu, araba ve saatler hikâye')
    m4 = WL(4, 'sustu')
    plan(4, YOL, yak(ARAC, 1.5, 1.7), [], [pat(m4, (ARAC[0] - 100, ARAC[1] - 60), 120)])
    plan(5, ARABA, yak(TELEFON, 1.4, 1.8), [], [et(5, (TELEFON[0], TELEFON[1] + 300), '1 saat içinde oradayız', t0=WL(5, 'bir'), size=60),
                                                  vurgu(5, kutu(TELEFON, 200, 160), MAVI)])
    plan(6, ARABA, gen(1440, 900, 1.1, 1.2), [], [dalga(6, 1500, 300, 300, 2600, MAVI)])
    plan(7, TERMAL, gen(1440, 900, 1.0, 1.12))
    plan(8, TERMAL, yak(GOVDE, 1.3, 1.45), [], [et(8, (1440, 860), '?', size=120)])
    e9 = WL(9, 'ellerini')
    plan(9, TERMAL, lambda a, b: [(a, 1440, 900, 1.1), (e9, ELLER[0][0] + 100, ELLER[0][1], 1.6), (b, ELLER[0][0] + 100, ELLER[0][1], 1.75)], [],
         [vurgu(9, kutu(ELLER[0], 200, 200), MAVI, t0=e9), vurgu(9, kutu(ELLER[1], 200, 200), MAVI, t0=e9)])
    baslik(10, '0. DAKİKA', 'ilk saniye')
    plan(10, YOL, gen(1440, 960, 1.0, 1.08))

    # ---------------------------------------------------------------- İLK SANİYE (11-36)
    plan(11, ANTARK, gen(1440, 960, 1.1, 1.2), [emre('irkil', x=900, h=820, hareket='titre')], [dalga(11, 1700, 200, 0, 2880, MAVI)])
    plan(12, ANTARK, yak((1700, 1000), 1.3, 1.45), [], [et(12, (1700, 800), '-20 °C', size=100), et(12, (1700, 1100), 'hissedilen: çok daha soğuk', t0=WL(12, 'sana'), size=56)])
    plan(13, CILT_HAVA, gen(1440, 800, 1.1, 1.2), [], [vurgu(13, (100, CILT_Y - 300, 2780, CILT_Y - 20), TURUNCU, t0=WL(13, 'ince')),
                                                       et(13, (1440, 780), 'ılık hava katmanı', t0=WL(13, 'ince'), size=60)])
    kaynak(13, 'Fizik: sınır tabakası', 'ten ısısını ince bir hava katmanı tutar')
    plan(14, CILT_HAVA, kay((900, 800), (2000, 800), 1.25), [], [akis(14, [(0, 650), (1000, 700), (2000, 700), (2880, 650)], MAVI, 1.3, 12, 22),
                                                                 ok(14, (400, 420), (2400, 420), 'rüzgâr', MAVI, yy=(1400, 300))])
    plan(15, SOKAK, gen(1440, 960, 1.1, 1.15), [], [et(15, (1440, 850), 'hissedilen sıcaklık', size=72)])
    plan(16, CILT, gen(640, 1350, 1.1, 1.2), [], [et(16, (640, 1250), 'soğuk algılayıcıları', size=62)])
    plan(17, CILT, yak((640, 1350), 1.35, 1.5), [], [et(17, (640, 1250), 'nane = serinlik', t0=WL(17, 'nane'), size=66)])
    kaynak(17, 'McKemy ve ark. 2002, Nature', 'mentol soğuk algılayıcısı TRPM8\'i açar')
    plan(18, SINIR, gen(1400, 960, 1.0, 1.08), [], [akis(18, SINYAL, MAVI, 1.0, 8, 22)])
    plan(19, TERMO, yak(KADRAN, 1.4, 1.6), [], [et(19, (KADRAN[0] + 480, KADRAN[1] + 120), 'hipotalamus', t0=WL(19, 'hipotalamus'), size=64)])
    plan(20, TERMO, gen(1440, 960, 1.0, 1.1), [], [don(20, KADRAN, 260, 260, 2.0)])
    a21 = WL(21, 'alarm')
    plan(21, TERMO, yak(KADRAN, 1.6, 1.8), [], [et(21, (KADRAN[0] + 480, KADRAN[1] + 120), '~37 °C', size=80), pat(a21, KADRAN, 120)])
    kaynak(21, 'MSD Manual: Hypothermia', 'vücut iç sıcaklığı ~37 °C tutulur')
    plan(22, TERMO, gen(1440, 960, 1.15, 1.05))
    d23 = WL(23, 'diken')
    plan(23, CILT, gen(640, 1350, 1.15, 1.3), [], [ok(23, (t[0], t[1] + 100), (t[0], t[1] - 450), None, SARI, t0=d23, kalin=12) for t in TUY])
    plan(24, CILT, yak(TUY[1], 1.7, 1.9), [], [et(24, (TUY[1][0], TUY[1][1] - 100), 'tüy dikici kas', size=56)])
    plan(25, SOKAK, gen(1440, 960, 1.0, 1.1), [], [et(25, (1440, 850), 'kürk = hava yastığı', size=64)])
    plan(26, ANTARK, gen(1440, 960, 1.1, 1.15), [emre('serin', x=1440, h=860, hareket='titre')])
    plan(27, CILT, gen(640, 1350, 1.05, 1.15), [], [et(27, (640, 1250), 'atalardan kalma refleks', size=60)])
    kaynak(27, 'Fizyoloji: piloerection', 'insanda ısı yalıtımına katkısı çok az')
    baslik(28, 'İKİNCİ EMİR', 'damarları daralt')
    plan(28, TERMAL, gen(1440, 900, 1.0, 1.08))
    plan(29, EL, gen(1440, 960, 1.0, 1.1), [], [vurgu(29, kutu(KAPAKCIK[0], 160, 200), KIRMIZI, t0=WL(29, 'daralıyor'))])
    k30 = [WL(30, w) for w in ('Ellerine', 'ayaklarına', 'kulaklarına', 'burnuna')]
    plan(30, TERMAL, gen(1440, 900, 1.0, 1.05), [],
         [vurgu(30, kutu(ELLER[0], 180, 180), MAVI, t0=k30[0]), vurgu(30, kutu(ELLER[1], 180, 180), MAVI, t0=k30[0]),
          vurgu(30, kutu(AYAKLAR[0], 200, 140), MAVI, t0=k30[1]), vurgu(30, kutu(AYAKLAR[1], 200, 140), MAVI, t0=k30[1]),
          vurgu(30, (1250, 130, 1630, 330), MAVI, t0=k30[2])])
    plan(31, TERMAL, yak(GOVDE, 1.3, 1.45), [], [yuksel(31, [GOVDE, (1440, 600), (1440, 1100)], TURUNCU, 1.0, 220)])
    kaynak(31, 'MSD Manual; Cleveland Clinic', 'soğukta kan iç organlara yönlendirilir')
    plan(32, SOKAK, gen(1440, 960, 1.0, 1.12), [], [et(32, (1440, 850), 'ısı merkeze', size=72)])
    plan(33, SOKAK, kay((800, 960), (2100, 960), 1.25), [], [et(33, (1440, 850), 'kenar üşür, merkez yaşar', size=60)])
    plan(34, EL, kay((900, 960), (2300, 800), 1.3), [], [akis(34, DAMAR_YOL, KIRMIZI, .35, 4, 20)])
    plan(35, TERMAL, yak(ELLER[0], 1.5, 1.7), [], [et(35, (ELLER[0][0] + 250, ELLER[0][1] - 260), 'gözden çıkarıldı', size=60)])
    plan(36, TERMAL, gen(1440, 800, 1.1, 1.0), [], [et(36, (KAFA[0], KAFA[1] + 300), 'önce beyin', t0=WL(36, 'beynin'), size=66)])

    # ---------------------------------------------------------------- TUVALET VE BERE (37-56)
    plan(37, ARABA, gen(1440, 900, 1.05, 1.15), [])
    plan(38, ARABA, yak((1440, 1000), 1.3, 1.45), [], [et(38, (1440, 800), 'tuvalet?!', size=90)])
    plan(39, YOL, gen(1600, 1000, 1.15, 1.25), [emre('kasin', x=800, h=820, hareket='titre')])
    plan(40, BOBREK, gen(1440, 960, 1.0, 1.06))
    plan(41, EL, gen(1440, 960, 1.15, 1.3), [], [akis(41, DAMAR_YOL, KIRMIZI, 1.2, 14, 18)])
    plan(42, BOBREK, yak((1440, 450), 1.4, 1.6), [], [et(42, (1440, 820), 'basınç biraz yükselir', size=58)])
    plan(43, BOBREK, gen(1440, 1000, 1.05, 1.15), [], [akis(43, GIRIS_BORU + [FILTRE[0], (1440, 1100), DAMLA, TANK], KIRMIZI, .8, 8, 20)])
    plan(44, BOBREK, yak(TANK, 1.3, 1.5, -250), [], [et(44, (TANK[0], TANK[1] - 520), 'soğuk diürezi', size=72)])
    kaynak(44, 'National Academies; IFLScience', 'damar daralması böbreği sıvı atmaya iter')
    plan(45, BOBREK, gen(1440, 960, 1.1, 1.0))
    plan(46, ARABA, yak((1100, 1100), 1.4, 1.55), [], [et(46, (1100, 900), 'bere', t0=WL(46, 'bere'), size=72)])
    plan(47, SOKAK, gen(1440, 960, 1.1, 1.2), [], [et(47, (1440, 820), '"ısının yarısı kafadan"', size=62)])
    plan(48, TERMAL, yak(KAFA, 1.5, 1.7, 150), [], [et(48, (KAFA[0], KAFA[1] + 380), 'doğru mu?', size=72)])
    plan(49, LAB, gen(1440, 960, 1.0, 1.08))
    plan(50, TERMAL, gen(1440, 900, 1.0, 1.08), [], [vurgu(50, (1220, 20, 1660, 440), TURUNCU)])
    plan(51, TERMAL, yak(KAFA, 1.6, 1.8, 120), [], [yuksel(51, [KAFA], TURUNCU, 1.2, 260)])
    plan(52, LAB, gen(1440, 960, 1.1, 1.16), [], [et(52, (800, 1000), 'mit', t0=WL(52, 'mit'), size=110)])
    kaynak(52, 'Vreeman ve Carroll 2008, BMJ', 'baş ısı kaybının ~%7-10\'u')
    plan(53, TERMAL, yak(KAFA, 1.4, 1.5, 200), [], [et(53, (KAFA[0] + 420, KAFA[1] + 300), '~%7-10', size=90)])
    kaynak(53, 'Live Science; BMJ 2008', 'baş, vücut yüzeyinin yaklaşık %7\'si')
    plan(54, TERMAL, gen(1440, 900, 1.0, 1.05))
    plan(55, TERMAL, gen(1440, 900, 1.05, 1.1), [], [et(55, (1440, 1150), 'açık yüzey = ısı kaybı', size=58)])
    plan(56, ANTARK, gen(1440, 960, 1.1, 1.2), [emre('battaniye', x=1440, h=860)])

    # ---------------------------------------------------------------- 20. DAKİKA: TİTREME VE KAHVERENGİ YAĞ (57-80)
    baslik(57, '20. DAKİKA', 'titreme başlıyor')
    plan(57, YOL, gen(1440, 960, 1.0, 1.06))
    plan(58, ARABA, gen(1440, 900, 1.1, 1.2), [], [dalga(58, 1500, 300, 300, 2600, MAVI)])
    plan(59, ARABA, yak((1440, 900), 1.25, 1.35), [])
    plan(60, ANTARK, gen(1440, 960, 1.25, 1.35), [emre('titre', x=1440, h=900, hareket='titre')])
    plan(61, ANTARK, yak((1440, 1250), 1.6, 1.75), [emre('titre', x=1440, h=900, hareket='titre')])
    plan(62, TERMO, yak(KADRAN, 1.5, 1.7), [], [don(62, KADRAN, 260, 260, 3.0, KIRMIZI)])
    plan(63, KOL, gen(640, 960, 1.0, 1.08))
    plan(64, KAS, yak(KASIGC, 1.3, 1.45), [], [et(64, (KASIGC[0], KASIGC[1] + 200), 'kasıl, gevşe, kasıl', size=58)])
    sars.append((c[64] + .3, 6))
    plan(65, KOL, yak((640, 1000), 1.35, 1.5), [], [yuksel(65, [(640, 1000), (700, 920), (600, 1100)], TURUNCU, 1.1, 240),
                                                    et(65, (640, 1000), 'amaç: ısı', size=70)])
    plan(66, KOL, gen(640, 960, 1.1, 1.2), [], [yuksel(66, [(640, 1000), (700, 920)], TURUNCU, .9, 220)])
    b67 = WL(67, 'beş')
    plan(67, LAB, gen(1440, 960, 1.05, 1.12), [], [et(67, (800, 1000), '~5 kat ısı', t0=b67, size=96)])
    kaynak(67, 'Eyolfson ve ark. 2001, Eur J Appl Physiol', 'en güçlü titreme ~4,9 kat')
    plan(68, KOL, gen(640, 960, 1.15, 1.1))
    plan(69, KOL, yak((640, 1000), 1.4, 1.5), [], [et(69, (640, 1000), 'yakıt: şeker + yağ', size=62)])
    kaynak(69, 'National Academies (1996)', 'titreme kas glikojeni ve yağ yakar')
    plan(70, YOL, gen(1440, 960, 1.05, 1.12), [], [et(70, (1440, 820), 'sınırsız değil', size=70)])
    plan(71, KYAG, gen(1440, 960, 1.0, 1.06))
    plan(72, KYAG, kay((800, 800), (800, 1100), 1.4), [],
         [vurgu(72, kutu(YAG_BOYUN[0], 180, 220), TURUNCU, t0=WL(72, 'Boynunun')), vurgu(72, kutu(YAG_BOYUN[1], 180, 220), TURUNCU, t0=WL(72, 'Boynunun')),
          vurgu(72, kutu(YAG_KOPRUCUK[1], 260, 160), TURUNCU, t0=WL(72, 'köprücük')),
          et(72, (750, 950), 'kahverengi yağ', t0=WL(72, 'kahverengi'), size=64)])
    plan(73, LAB, gen(1440, 960, 1.0, 1.06), [], [et(73, (800, 1000), 'normal yağ: depo', size=64)])
    plan(74, KYAG, yak(BALON, 1.25, 1.4), [], [et(74, (BALON[0], BALON[1] + 300), 'brown fat = soba', size=60)])
    plan(75, KYAG, yak((BALON[0] + 100, BALON[1] + 50), 1.6, 1.8), [], [et(75, (BALON[0], BALON[1] - 420), 'mitokondri', size=64)])
    plan(76, KYAG, yak(BALON, 1.4, 1.5), [], [yuksel(76, [(BALON[0], BALON[1] - 300)], TURUNCU, 1.2, 260)])
    kaynak(76, 'Cannon ve Nedergaard 2004, Physiol Rev', 'UCP1 enerjiyi ısıya çevirir')
    plan(77, LAB, gen(1440, 960, 1.1, 1.16), [], [et(77, (800, 1000), 'sadece bebeklerde mi?', size=56)])
    plan(78, LAB, yak((1440, 900), 1.2, 1.3), [], [et(78, (800, 1000), '2009', size=110)])
    kaynak(78, 'NEJM 2009 (Cypess; van Marken Lichtenbelt)', 'yetişkinlerde çalışan kahverengi yağ')
    plan(79, LAB, gen(1440, 960, 1.0, 1.08), [], [et(79, (800, 1000), '24 kişiden 23\'ü', t0=WL(79, 'yirmi'), size=80)])
    kaynak(79, 'van Marken Lichtenbelt ve ark. 2009, NEJM', '16 °C odada 24 erkekten 23\'ü')
    plan(80, KYAG, gen(1440, 960, 1.05, 1.0), [], [yuksel(80, YAG_BOYUN + YAG_KOPRUCUK, TURUNCU, .8, 180)])

    # ---------------------------------------------------------------- 30. DAKİKA: AVCI TEPKİSİ (81-104)
    baslik(81, '30. DAKİKA', 'beklenmedik sıcak')
    plan(81, YOL, gen(1440, 960, 1.0, 1.06))
    plan(82, KAPAK, yak(ELLER_KAPAK[0], 1.6, 1.8, -100), [], [et(82, (ELLER_KAPAK[0][0], ELLER_KAPAK[0][1] - 420), 'bembeyaz', size=64)])
    plan(83, KAPAK, gen(1380, 1100, 1.2, 1.3))
    s84 = WL(84, 'ısınıyor')
    plan(84, EL, yak(PARMAK_UC[1], 1.3, 1.5), [], [pat(s84, PARMAK_UC[1], 120), akis(84, DAMAR_YOL, KIRMIZI, 1.4, 10, 22)])
    plan(85, EL, gen(1900, 900, 1.25, 1.35), [], [yuksel(85, PARMAK_UC, KIRMIZI, 1.0, 200)])
    plan(86, KAPAK, yak(EMRE_KAPAK, 1.5, 1.6, -500), [], [et(86, (EMRE_KAPAK[0], 750), 'kurtuldum mu?', size=70)])
    plan(87, TERMO, gen(1440, 960, 1.0, 1.08), [], [et(87, (KADRAN[0] + 480, KADRAN[1] + 120), 'taktik', size=72)])
    plan(88, TERMAL, yak(ELLER[0], 1.4, 1.5), [])
    plan(89, TERMAL, yak(ELLER[1], 1.4, 1.5), [], [vurgu(89, kutu(ELLER[1], 200, 200), KIRMIZI)])
    plan(90, EL, yak(PARMAK_UC[0], 1.4, 1.6, 200), [], [vurgu(90, kutu(PARMAK_UC[0], 220, 160), SARI),
                                                         et(90, (PARMAK_UC[0][0] - 500, PARMAK_UC[0][1] + 350), 'kısa yollar', size=60)])
    a91 = WL(91, 'aniden')
    plan(91, EL, gen(1600, 900, 1.15, 1.25), [], [pat(a91, PARMAK_UC[1], 110), akis(91, DAMAR_YOL, KIRMIZI, 1.6, 14, 22, d=a91 - c[91])])
    k92 = [WL(92, 'kapanıyor'), WL(92, 'açılıyor')]
    plan(92, EL, gen(1600, 900, 1.25, 1.3), [], [et(92, (1600, 1450), 'kapan', t0=k92[0], size=60, j=None),
                                                 et(92, (2200, 1450), 'aç', t0=k92[1], size=60)])
    plan(93, LAB, gen(1440, 960, 1.05, 1.12), [], [et(93, (800, 1000), 'avcı tepkisi', size=80)])
    plan(94, LAB, yak((1440, 900), 1.15, 1.25), [], [et(94, (800, 1000), '1930', size=110)])
    kaynak(94, 'Thomas Lewis, 1930', 'avcı tepkisi (hunting reaction)')
    plan(95, EL, gen(1440, 960, 1.0, 1.08), [], [et(95, (1440, 1250), '5-10 dakika sonra', size=66)])
    kaynak(95, 'Daanen 2003, Eur J Appl Physiol', 'parmakta ilk açılma 5-10 dk sonra')
    plan(96, EL, yak(PARMAK_UC[2], 1.35, 1.5, -200), [], [et(96, (PARMAK_UC[2][0] - 450, PARMAK_UC[2][1] - 450), 'soğuk hasarına karşı', size=56)])
    plan(97, TERMAL, gen(1440, 900, 1.0, 1.06))
    plan(98, TERMAL, gen(1440, 900, 1.06, 1.12), [], [ok(98, GOVDE, (ELLER[0][0] + 80, ELLER[0][1] - 60), None, KIRMIZI, t0=WL(98, 'nöbetçi'), kalin=14),
                                                       ok(98, GOVDE, (ELLER[1][0] - 80, ELLER[1][1] - 60), None, KIRMIZI, t0=WL(98, 'nöbetçi'), kalin=14)])
    plan(99, ANTARK, gen(1440, 960, 1.15, 1.25))
    plan(100, TERMO, yak(KADRAN, 1.5, 1.7), [], [et(100, (KADRAN[0] + 480, KADRAN[1] + 120), '35 °C altı: hipotermi', size=60)])
    kaynak(100, 'MSD Manual; Cleveland Clinic', 'iç sıcaklık 35 °C altı = hipotermi')
    plan(101, ANTARK, gen(1440, 960, 1.2, 1.3), [emre('titre', x=1440, h=880, hareket='titre')])
    plan(102, TERMAL, gen(1440, 900, 1.05, 1.0), [], [et(102, (1440, 1150), 'önce titreme durur', t0=WL(102, 'titremeyi'), size=58)])
    plan(103, TERMAL, yak(GOVDE, 1.4, 1.6), [], [et(103, (1440, 1100), 'önce hayatta kal', size=64)])
    plan(104, ANTARK, gen(1440, 960, 1.1, 1.2), [], [dalga(104, 1700, 200, 0, 2880, MAVI)])
    kaynak(104, 'MSD Manual: Hypothermia', 'rüzgâr ve ıslak giysi riski artırır')

    # ---------------------------------------------------------------- KURTULUŞ VE SÜRPRİZ (105-118)
    plan(105, YOL, gen(1440, 960, 1.0, 1.06))
    baslik(106, '55. DAKİKA', 'ışıklar')
    plan(106, YOL, gen(1440, 960, 1.06, 1.12))
    plan(107, KAHVE, yak(CEKICI, 1.6, 1.8), [], [pat(WL(107, 'yanıp'), (CEKICI[0] - 100, CEKICI[1] - 80), 90)])
    plan(108, KAHVE, yak(CEKICI, 1.4, 1.5))
    plan(109, KAHVE, gen(1440, 960, 1.0, 1.1), [], [yuksel(109, [CAY, (2250, 1300)], (240, 240, 240), .9, 200)])
    plan(110, KAHVE, yak(CAY, 1.4, 1.6, -150), [], [et(110, (CAY[0], CAY[1] - 550), 'iğne iğne', size=66)])
    plan(111, EL, gen(1440, 960, 1.0, 1.1), [], [akis(111, DAMAR_YOL, KIRMIZI, 1.0, 12, 20)])
    plan(112, KAHVE, gen(1440, 960, 1.1, 1.05))
    plan(113, BURUN, gen(1440, 960, 1.0, 1.08), [], [et(113, (1700, 1300), '"soğuk aldın!"', t0=WL(113, 'soğuk'), size=66)])
    plan(114, BURUN, yak((700, 1300), 1.3, 1.45), [], [et(114, (900, 900), 'sebep: virüs', size=66)])
    kaynak(114, 'CDC: Common Colds', 'soğuk algınlığını virüsler yapar')
    plan(115, BURUN, gen(1440, 960, 1.1, 1.15))
    plan(116, LAB, gen(1440, 960, 1.05, 1.12), [], [et(116, (800, 1000), '33 °C > 37 °C', size=80)])
    kaynak(116, 'Foxman ve ark. 2015, PNAS (Yale)', 'fare hava yolu hücreleri, laboratuvar')
    plan(117, BURUN, yak((700, 1300), 1.4, 1.5), [], [et(117, (900, 900), 'savunma yavaşlar', size=62)])
    plan(118, BURUN, gen(1440, 960, 1.05, 1.0), [], [et(118, (1440, 950), 'kapı aralık', size=72)])

    # ---------------------------------------------------------------- ÖZET VE KAPANIŞ (119-128)
    plan(119, KAPAK, gen(1380, 1000, 1.1, 1.2))
    plan(120, TERMAL, gen(1440, 900, 1.0, 1.05))
    m121 = [WL(121, 'alarm') - .05, WL(121, 'tüylerini') - .05, c[122]]
    for bg, a, b, m in [(TERMO, c[121], m121[1], (1440, 960)), (CILT, m121[1], c[122], (640, 1350))]:
        P.append(Plan(a, b, bg, [(a, m[0], m[1], 1.0), (b, m[0], m[1], 1.08)])); cues.append({'t': round(a, 3), 'type': 'whoosh'})
    plan(122, TERMAL, gen(1440, 900, 1.0, 1.08), [], [yuksel(122, [GOVDE], TURUNCU, .8, 200)])
    m123 = [c[123], WL(123, 'titretti') - .05, WL(123, 'gizli') - .05, c[124]]
    for bg, a, b, m in zip([BOBREK, KOL, KYAG], m123[:3], m123[1:], [(1440, 960), (640, 960), (1440, 960)]):
        P.append(Plan(a, b, bg, [(a, m[0], m[1], 1.0), (b, m[0], m[1], 1.08)])); cues.append({'t': round(a, 3), 'type': 'whoosh'})
    plan(124, EL, gen(1440, 960, 1.0, 1.08), [], [akis(124, DAMAR_YOL, KIRMIZI, 1.0, 10, 20)])
    plan(125, KAHVE, gen(1440, 960, 1.05, 1.1))
    varsayim(125, 'hikâye varsayım, vücuttaki her şey gerçek')
    plan(126, YOL, gen(1440, 960, 1.1, 1.15), [emre('saskin', x=800, h=820)], [et(126, (1700, 800), 'sen ne yapardın?', size=66)])
    plan(127, KAHVE, gen(1440, 960, 1.1, 1.15))
    plan(128, KAHVE, lambda a, b: [(a, 1440, 960, 1.15), (b, 1440, 960, 1.0)])

    P.sort(key=lambda p: p.t0)
    cues = sorted({round(q['t'], 2): q for q in cues if q['t'] > .5}.values(), key=lambda q: q['t'])
    return {
        'aspect': ASPECT,
        'planlar': P,
        'sure': son,
        'kapak': {'dev': 'eksi 20', 'alt': 'araban bozuldu', 'until': 1.9, 'y': .10},
        'sarsinti': sars,
        'kartlar': kartlar,
        'altyazi_y': .86,
        'cues': cues,
    }
