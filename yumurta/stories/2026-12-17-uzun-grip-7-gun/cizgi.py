# Grip virüsü burnuna girdi: sonraki 7 gün (uzun video, 17 Aralık 2026, çizgi stili 16:9, "sen olsaydın" formatı).
# Gündem: Aralık 2026'da Türkiye'de artan grip vakaları. Görseller 17 Aralık'ta ChatGPT (Chrome) ile çizildi, ekran yakalama yoluyla alındı.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', 'cizgi'))
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, ef_patlama, ef_yukselen, ef_koku, ef_dalga
from yardimci import ef_etiket, ef_yol_akis, ef_donen_yay

ASPECT = '16:9'
MUKUS, OTOBUS, HUCRE, SAVAS = 'mukus-tuyler.png', 'otobus-kis.png', 'hucre-fabrika.png', 'savas-alarm.png'
TERMO, YATAK, ATES, LENF = 'beyin-termostat.png', 'yatak-odasi-gece.png', 'kapak-grip-7-gun.png', 'lenf-dugum.png'
IGUANA, ARSIV = 'iguana-col.png', 'hafiza-arsiv.png'
BURUN, SALON, LAB, SOKAK, SINIR = 'burun-kesit.png', 'salon-aksam.png', 'lab-masa.png', 'kis-sokak.png', 'sinir-yol.png'
YER = 1720
# Görsellere göre noktalar (dünya pikseli; 1536x1024 görsel = 2880x1920 dünya)
VIRUS_DUS = (1850, 950)             # mukus: mukusa düşen büyük virüs
MUKUS_Y = 1150                      # mukus tabakasının üstü
TUY = (1440, 1650)                  # tüyler ve hücreler
KONTROL = (1200, 700)               # hücre fabrikası: kontrol panelindeki virüs
BANT = (1250, 1460)                 # yürüyen bant
CIKIS = [(1900, 1380), (2150, 1150), (2450, 1000), (2800, 850)]
AKYUVAR = (650, 900)                # savaş: büyük akyuvar
ALARM1, ALARM2 = (1300, 1350), (2400, 1250)
KADRAN = (1050, 560)                # beyin: termostat kadranı
SINYAL = [(900, 1900), (1000, 1500), (950, 1150), (1050, 750)]
YATAK_N, TERMOMETRE, PENCERE = (1440, 1190), (480, 1180), (2400, 380)
KOKU_YOL = [(160, 1550), (530, 1310), (890, 1060), (1250, 880)]    # burun-kesit: burundan içeri yol
KOKU_HUC = (1430, 730)
EMRE_ATES, BALON = (900, 1100), (2250, 1150)     # kapak görseli: yataktaki Emre ve savaş balonu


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

    def koku(i, pts, renk=(170, 220, 90), j=None):
        return lambda o, t, cam: ef_koku(o, t, pts, c[i] + .2, c[(j or i) + 1] - .1, renk=renk, cam=cam)

    def yuksel(i, kaynaklar, renk=(255, 140, 70), guc=1.0, boy=260, j=None):
        return lambda o, t, cam: ef_yukselen(o, t, kaynaklar, c[i] + .2, c[(j or i) + 1] - .1, guc=guc, renk=renk, cam=cam, boy=boy)

    def dalga(i, y_alt, y_ust, x0, x1, renk=(255, 120, 60), j=None):
        return lambda o, t, cam: ef_dalga(o, t, c[i] + .2, c[(j or i) + 1] - .1, y_alt, y_ust, x0, x1, renk=renk, cam=cam)

    def pat(at, xy, r=90):
        sars.append((at, 14)); cues.append({'t': round(at, 3), 'type': 'boom'})
        return lambda o, t, cam: ef_patlama(o, t, at, xy, r, cam)

    def kutu(p, w=300, h=220):
        return (p[0] - w, p[1] - h, p[0] + w, p[1] + h)

    MAVI, SARI, KIRMIZI, YESIL, MOR = (90, 190, 255), (255, 214, 64), (255, 90, 70), (120, 220, 120), (190, 140, 255)

    # ---------------------------------------------------------------- GİRİŞ (0-9)
    g0 = WL(0, 'virüs')
    P.append(Plan(0, c[1], MUKUS, [(0, VIRUS_DUS[0], VIRUS_DUS[1], 1.55), (g0, 1700, 920, 1.45), (c[1], 1440, 960, 1.2)],
                  efektler=[pat(g0, (VIRUS_DUS[0], MUKUS_Y - 40), 110),
                            lambda o, t, cam: ef_yol_akis(o, t, 0, c[1], [(300, 100), (900, 400), (1500, 800)], cam, n=5, hiz=1.1, renk=YESIL, r=26)]))
    h1 = WL(1, 'hapşırdı')
    plan(1, OTOBUS, gen(1440, 900, 1.25, 1.1), [emre('dur', x=1440, h=860)],
         [pat(h1, (1440, 640), 140), koku(1, [(1440, 560), (1460, 800), (1480, 1050)], (200, 230, 255))])
    plan(2, OTOBUS, yak((1440, 1000), 1.6, 1.75), [emre('dur', x=1440, h=880)])
    plan(3, OTOBUS, gen(1440, 960, 1.3, 1.35), [emre('kasin', x=1440, h=880)],
         [et(3, (900 + 520 * k, 520), w, t0=WL(3, w), size=56) for k, w in enumerate(['kaşıntı', 'hapşırık', 'uyarı'])])
    plan(4, SAVAS, gen(1440, 960, 1.0, 1.1), [], [akis(4, [(2800, 700), (2000, 800), (1000, 900)], YESIL, .6, 6)])
    k5 = WL(5, 'kendi')
    plan(5, ATES, gen(1300, 1000, 1.05, 1.15), [], [et(5, (EMRE_ATES[0], 380), 'asıl acıyı veren: sen', t0=k5, size=60)])
    plan(6, SOKAK, gen(1440, 960, 1.0, 1.08), [emre('burun', x=1900, h=820)],
         [et(6, (900 + 520 * k, 420), w, t0=WL(6, w), size=54) for k, w in enumerate(['okullar', 'ofisler', 'otobüsler'])])
    plan(7, SOKAK, gen(1440, 960, 1.08, 1.15), [], [et(7, (1440, 760), 'her yıl ~1 milyar grip', size=72)])
    kaynak(7, 'Dünya Sağlık Örgütü', 'Influenza (seasonal) bilgi notu')
    plan(8, MUKUS, gen(1440, 960, 1.1, 1.2), [], [et(8, (1440, 520), '?', size=120)])
    plan(9, YATAK, gen(1440, 1000, 1.0, 1.08), [emre('saskin', x=2100, h=860)],
         [et(9, (900 + 330 * k, 380), f'{g}. gün', t0=c[9] + .4 + .35 * k, size=54) for k, g in enumerate([1, 2, 3, 5, 7])])
    varsayim(9, 'hikâye kurgu, bilgiler gerçek')

    # ---------------------------------------------------------------- 1. GÜN: BURUN VE HÜCRE (10-35)
    baslik(10, '1. gün', 'burnunda neler oluyor?')
    plan(10, BURUN, gen(1440, 960, 1.0, 1.06))
    plan(11, BURUN, yak((900, 1100), 1.3, 1.45), [], [akis(11, KOKU_YOL, (200, 230, 255), .9, 9, 16)])
    plan(12, OTOBUS, gen(1440, 900, 1.15, 1.22), [], [koku(12, [(900, 700), (1440, 760), (2000, 820)], (200, 230, 255))])
    kaynak(12, 'ABD Hastalık Kontrol Merkezi (CDC)', 'How Flu Spreads')
    plan(13, MUKUS, gen(1440, 1250, 1.15, 1.25), [], [vurgu(13, (100, 1000, 2780, 1300), SARI, t0=WL(13, 'mukus')),
                                                      vurgu(13, (100, 1320, 2780, 1560), MAVI, t0=WL(13, 'altında'))])
    plan(14, MUKUS, kay((900, 1300), (2000, 1300), 1.5), [], [ok(14, (700, 1150), (2300, 1150), 'boğaza', YESIL, kalin=18)])
    plan(15, MUKUS, yak(VIRUS_DUS, 1.8, 2.0), [], [et(15, (VIRUS_DUS[0], VIRUS_DUS[1] - 420), 'hile', size=72)])
    plan(16, MUKUS, yak((VIRUS_DUS[0], 1100), 1.6, 1.8), [], [vurgu(16, kutu((VIRUS_DUS[0], 1130), 380, 170), KIRMIZI)])
    plan(17, MUKUS, yak(VIRUS_DUS, 1.7, 1.6), [], [et(17, (VIRUS_DUS[0] - 500, 560), 'nöraminidaz = N', t0=WL(17, 'nöraminidaz'), size=64)])
    plan(18, MUKUS, kay((1850, 1100), (1850, 1550), 1.7), [], [ok(18, (1850, 1150), (1850, 1600), None, SARI)])
    plan(19, HUCRE, gen(1440, 960, 1.0, 1.07), [], [et(19, (1440, 300), 'hemaglutinin = H', t0=WL(19, 'hemaglutinin'), size=64)])
    plan(20, HUCRE, yak((700, 1000), 1.3, 1.45), [], [et(20, (700, 450), 'anahtar + kilit', size=60)])
    plan(21, HUCRE, gen(1440, 960, 1.1, 1.18), [], [ok(21, (2700, 1000), (2000, 1000), 'içeri', KIRMIZI)])
    plan(22, LAB, gen(1440, 960, 1.0, 1.08), [emre('saskin', x=900, y=1330, h=440)],
         [et(22, (450, 820), 'canlı mı?', t0=WL(22, 'canlı'), size=70)])
    plan(23, LAB, gen(1440, 960, 1.08, 1.14), [emre('kasin', x=900, y=1330, h=440)],
         [et(23, (230 + 210 * k, 760 + 60 * k), w, t0=WL(23, w), size=54) for k, w in enumerate(['yiyemez', 'büyüyemez', 'çoğalamaz'])])
    plan(24, HUCRE, yak(KONTROL, 1.7, 1.9), [], [et(24, (KONTROL[0], KONTROL[1] - 400), 'sadece talimat', size=60)])
    plan(25, HUCRE, kay(KONTROL, BANT, 1.5), [], [ok(25, KONTROL, BANT, None, SARI)])
    plan(26, HUCRE, gen(1440, 960, 1.0, 1.1), [], [akis(26, [BANT] + CIKIS, YESIL, .9, 10, 22)])
    fb = WL(26, 'fabrika')
    sars.append((fb, 8))
    plan(27, LAB, gen(1440, 960, 1.0, 1.08), [], [et(27, (800, 1000), 'birkaç saat', size=80)])
    kaynak(27, 'Laboratuvar hücre deneyleri', 'ilk virüsler 3-4 saat sonra çıkıyor')
    plan(28, HUCRE, kay((1700, 1100), (2500, 950), 1.35), [], [akis(28, [BANT] + CIKIS, YESIL, 1.2, 16, 18),
                                                              et(28, (2300, 720), 'binlerce', t0=WL(28, 'binlerce'), size=80)])
    kaynak(28, 'Mikrobiyoloji çalışmaları', 'bir hücreden binlerce virüs')
    plan(29, SAVAS, gen(1440, 1300, 1.2, 1.3), [], [akis(29, [(300, 1400), (1300, 1400), (2600, 1400)], YESIL, .7, 8, 18)])
    m30 = [WL(30, 'bir') - .05, WL(30, 'binlerce') - .05, WL(30, 'milyonlarca') - .05]
    plan(30, MUKUS, gen(1440, 960, 1.0, 1.2), [], [et(30, (1440, 480), '1', t0=m30[0], size=110),
                                                   et(30, (1440, 760), '1.000+', t0=m30[1], size=100),
                                                   et(30, (1440, 1040), 'milyonlarca', t0=m30[2], size=100)])
    plan(31, SALON, gen(1440, 1000, 1.05, 1.12), [emre('dur', x=1440)])
    plan(32, SALON, gen(1440, 1000, 1.12, 1.2), [emre('bardak', x=1200)], [et(32, (2000, 500), 'her şey normal', size=58)])
    plan(33, SALON, gen(1440, 1000, 1.2, 1.25), [emre('dur', x=1100)], [et(33, (2000, 760), 'kuluçka: ~2 gün', size=66)])
    kaynak(33, 'CDC ve DSÖ', 'kuluçka 1-4 gün, ortalama 2')
    plan(34, OTOBUS, gen(1440, 960, 1.1, 1.2), [emre('dur', x=1100, h=860)],
         [et(34, (2000, 780), '1 gün önceden bulaşıcı', size=58)])
    kaynak(34, 'CDC: How Flu Spreads', 'belirtiden 1 gün önce, 5-7 gün sonrasına kadar')
    plan(35, HUCRE, gen(1440, 960, 1.15, 1.0), [], [akis(35, [BANT] + CIKIS, YESIL, 1.0, 12, 18)])

    # ---------------------------------------------------------------- 2. GÜN: ALARM (36-53)
    baslik(36, '2. gün', 'savaşın ilk sesleri')
    plan(36, YATAK, gen(1440, 1000, 1.0, 1.06), [], [])
    plan(37, YATAK, gen(1200, 1000, 1.1, 1.18), [emre('burun', x=2000, h=880)],
         [vurgu(37, (1850, 820, 2150, 1000), KIRMIZI, t0=WL(37, 'gıcık'))])
    plan(38, YATAK, gen(1200, 1000, 1.18, 1.24), [emre('basi-donen', x=2000, h=880, hareket='uc')])
    plan(39, SAVAS, gen(1440, 960, 1.0, 1.08), [], [dalga(39, 1500, 900, 300, 2700, SARI)])
    plan(40, SAVAS, yak(ALARM1, 1.4, 1.6), [], [dalga(40, 1500, 1000, 800, 1900, SARI),
                                              et(40, (ALARM1[0], ALARM1[1] - 520), 'alarm!', t0=WL(40, 'alarm'), size=72)])
    plan(41, SAVAS, yak(ALARM2, 1.4, 1.55), [], [et(41, (ALARM2[0] - 200, ALARM2[1] - 520), 'interferon', t0=WL(41, 'interferon'), size=66)])
    plan(42, SAVAS, kay(ALARM1, ALARM2, 1.3), [], [vurgu(42, (300, 1200, 1100, 1700), MAVI), vurgu(42, (1800, 1200, 2700, 1700), MAVI, t0=c[42] + .9)])
    plan(43, SAVAS, gen(1440, 960, 1.0, 1.08), [], [akis(43, [(2900, 400), (2000, 600), (1200, 900)], (240, 240, 240), .6, 5, 30)])
    plan(44, SAVAS, yak(AKYUVAR, 1.35, 1.55), [], [et(44, (AKYUVAR[0] + 650, 420), 'hızlı tepki ekibi', size=62)])
    plan(45, SAVAS, gen(1440, 960, 1.05, 1.12), [], [yuksel(45, [(700, 1100), (1500, 1250), (2300, 1100)], SARI)])
    plan(46, SINIR, gen(1440, 960, 1.0, 1.08), [], [et(46, (1440, 480), 'savaştayız!', t0=WL(46, 'savaştayız'), size=90)])
    plan(47, SINIR, gen(1440, 960, 1.08, 1.16), [], [akis(47, [(200, 1700), (900, 1300), (1600, 900), (2500, 400)], KIRMIZI, .9, 9, 20)])
    plan(48, YATAK, gen(1300, 1000, 1.05, 1.15), [emre('basi-donen', x=1900, h=880, hareket='uc')])
    plan(49, YATAK, gen(1300, 1000, 1.15, 1.2), [emre('battaniye', x=1900, h=880)],
         [et(49, (800, 680 + 140 * k), w, t0=WL(49, w), size=52) for k, w in enumerate(['ateşi', 'baş', 'halsizliği', 'iştahsızlığı'])])
    kaynak(49, 'Connecticut Üniversitesi (UConn), 2018', 'sitokinler: ateş, baş ağrısı, halsizlik')
    plan(50, ATES, gen(1440, 1000, 1.0, 1.08), [], [et(50, (BALON[0], 300), 'alarm = belirtiler', size=62)])
    plan(51, YATAK, gen(1300, 1000, 1.1, 1.18), [emre('kasin', x=1900, h=880)])
    plan(52, YATAK, yak((1900, 1000), 1.4, 1.6), [emre('saskin', x=1900, h=880)], [et(52, (1500, 500), 'neden?', size=80)])
    plan(53, ATES, yak(BALON, 1.3, 1.5), [], [yuksel(53, [(1800, 1300), (2100, 1300)], (255, 140, 70))])

    # ---------------------------------------------------------------- 2. GECE: ATEŞ (54-80)
    baslik(54, '2. gece', 'neden üşüyorsun?')
    plan(54, YATAK, gen(1440, 1000, 1.0, 1.05), [], karart=.25)
    d55 = WL(55, 'dişlerin')
    plan(55, YATAK, gen(1300, 1000, 1.1, 1.18), [emre('titre', x=1900, h=880, hareket='uc')], karart=.2)
    sars.append((d55, 6))
    plan(56, YATAK, gen(1300, 1000, 1.18, 1.24), [emre('battaniye', x=1900, h=880)],
         [et(56, (900, 450), 'oda: sıcak', t0=WL(56, 'oda'), size=58), et(56, (900, 650), 'sen: buz', t0=WL(56, 'sen'), size=58)], karart=.15)
    plan(57, YATAK, gen(1440, 1000, 1.08, 1.14), [emre('battaniye', x=1900, h=880), K('teyze', 'ciddi', x=900, y=YER, h=900)],
         [et(57, (900, 480), 'yanıyorsun!', t0=WL(57, 'yanıyorsun'), size=60)])
    t58 = WL(58, 'otuz')
    plan(58, ATES, yak(EMRE_ATES, 1.5, 1.8), [], [et(58, (EMRE_ATES[0] + 250, 400), '39 °C', t0=t58, size=110)])
    sars.append((t58, 10)); cues.append({'t': round(t58, 3), 'type': 'boom'})
    plan(59, YATAK, gen(1300, 1000, 1.15, 1.2), [emre('saskin', x=1900, h=880)], [et(59, (900, 500), 'ateş + üşüme?', size=66)])
    plan(60, TERMO, gen(1440, 960, 1.0, 1.08), [], [et(60, (2200, 700), 'hipotalamus', t0=WL(60, 'hipotalamus'), size=70),
                                                   ok(60, (1950, 700), (1250, 600), None, SARI, t0=WL(60, 'hipotalamus') + .2)])
    plan(61, TERMO, yak(KADRAN, 1.5, 1.7), [], [et(61, (KADRAN[0] + 700, KADRAN[1]), 'ayar: 37 °C', t0=WL(61, 'otuz'), size=66)])
    plan(62, TERMO, gen(1440, 1100, 1.05, 1.15), [], [akis(62, SINYAL, (255, 160, 60), .8, 7, 20),
                                                       et(62, (2200, 900), 'prostaglandin E2', t0=WL(62, 'prostaglandin'), size=62)])
    kaynak(62, 'Evans ve ark., Nature Reviews Immunology, 2015', 'PGE2 hipotalamusta ateşi başlatır')
    plan(63, TERMO, yak(KADRAN, 1.8, 2.1), [], [don(63, KADRAN, 300, 300, 2.5, KIRMIZI)])
    plan(64, TERMO, yak(KADRAN, 2.1, 2.0), [], [et(64, (KADRAN[0] + 330, KADRAN[1] - 60), 'yeni ayar: 39 °C', size=66)])
    plan(65, YATAK, gen(1300, 1000, 1.1, 1.18), [emre('titre', x=1900, h=880, hareket='uc')],
         [et(65, (900, 420), 'sen: 37', size=60), et(65, (900, 620), 'beyin: 39 olmalı', t0=WL(65, 'beynine'), size=56)])
    plan(66, YATAK, yak((1900, 1100), 1.4, 1.6), [emre('titre', x=1900, h=880, hareket='uc')],
         [et(66, (1300, 500), 'titreme = ısı', t0=WL(66, 'titreme'), size=62)])
    plan(67, YATAK, gen(1440, 1000, 1.15, 1.08), [emre('battaniye', x=1900, h=880)], [dalga(67, 1500, 1000, 1500, 2300, MAVI)])
    y68 = WL(68, 'virüs')
    plan(68, ATES, gen(1440, 1000, 1.0, 1.1), [], [et(68, (BALON[0], 300), 'virüs değil', t0=y68, size=72)])
    y69 = WL(69, 'sen')
    plan(69, ATES, yak(EMRE_ATES, 1.4, 1.7), [], [pat(y69, (EMRE_ATES[0] + 200, 700), 120),
                                                 et(69, (EMRE_ATES[0] + 300, 380), 'ateşi SEN yaktın', t0=y69, size=76)])
    plan(70, IGUANA, gen(1440, 960, 1.0, 1.06))
    plan(71, YATAK, gen(1300, 1000, 1.12, 1.18), [emre('kasin', x=1900, h=880)], [et(71, (900, 500), 'faydası?', size=72)])
    plan(72, IGUANA, gen(1440, 1000, 1.06, 1.14))
    plan(73, IGUANA, gen(1440, 1000, 1.14, 1.22), [], [yuksel(73, [(1100, 1300), (1700, 1300), (2300, 1300)], (255, 200, 120))])
    plan(74, IGUANA, yak((1440, 1100), 1.3, 1.45), [], [et(74, (1440, 400), 'kendine ateş', size=70)])
    plan(75, IGUANA, gen(1440, 1000, 1.2, 1.1), [], [et(75, (1440, 720), 'sıcağa gidemeyen: daha az hayatta kaldı', size=50)], karart=.15)
    kaynak(75, 'Kluger ve ark., Science, 1975', 'çöl iguanası (Dipsosaurus dorsalis) deneyleri')
    plan(76, SAVAS, gen(1440, 960, 1.0, 1.08), [], [dalga(76, 1700, 300, 200, 2700, (255, 140, 70))])
    kaynak(76, 'Evans ve ark., Nature Reviews Immunology, 2015', 'Fever and the thermal regulation of immunity')
    plan(77, SAVAS, yak(AKYUVAR, 1.3, 1.5), [], [akis(77, [(2800, 300), (1800, 600), (900, 900)], (240, 240, 240), 1.2, 6, 28)])
    plan(78, ATES, yak(BALON, 1.4, 1.6), [], [yuksel(78, [(1800, 1300), (2100, 1300)], (255, 140, 70), 1.3)])
    plan(79, YATAK, gen(1300, 1000, 1.1, 1.15), [emre('kasin', x=1900, h=880)], [et(79, (900, 450), 'her zaman iyi değil', size=58)])
    plan(80, YATAK, gen(1300, 1000, 1.15, 1.2), [emre('dur', x=1900, h=880)], [et(80, (900, 450), 'karar: doktorun', t0=WL(80, 'karar'), size=64)])

    # ---------------------------------------------------------------- 3. GÜN: ORDU (81-102)
    baslik(81, '3. gün', 'ordu hazırlanıyor')
    plan(81, YATAK, gen(1440, 1000, 1.0, 1.05))
    plan(82, YATAK, yak((1900, 900), 1.6, 1.8), [emre('kasin', x=1900, h=880)], [vurgu(82, (1750, 700, 2050, 950), KIRMIZI, t0=WL(82, 'şişlikler'))])
    plan(83, LENF, gen(1440, 960, 1.0, 1.08), [], [et(83, (1440, 300), 'lenf düğümü', t0=WL(83, 'lenf'), size=70)])
    plan(84, LENF, yak((900, 1000), 1.4, 1.6), [], [et(84, (900, 420), 'T hücreleri', t0=WL(84, 'hücreleri') - .3, size=66)])
    plan(85, LENF, yak((900, 1000), 1.6, 1.7), [], [et(85, (900, 420), '1 asker = 1 düşman', size=60)])
    plan(86, LENF, kay((700, 1000), (1300, 1000), 1.4), [], [et(86, (1000, 400), 'binlerce kopya', t0=WL(86, 'binlerce'), size=66)])
    plan(87, YATAK, yak((1900, 900), 1.6, 1.7), [emre('kasin', x=1900, h=880)])
    plan(88, SAVAS, gen(1440, 960, 1.0, 1.08), [], [akis(88, [(2900, 300), (2000, 600), (1200, 1100)], MOR, .8, 8, 26)])
    plan(89, SAVAS, yak((1350, 1400), 1.4, 1.6), [], [vurgu(89, (1150, 1250, 1650, 1600), KIRMIZI)])
    k90 = WL(90, 'öksürük')
    plan(90, YATAK, gen(1300, 1000, 1.12, 1.2), [emre('burun', x=1900, h=880)], [pat(k90, (1900, 900), 100)])
    plan(91, MUKUS, gen(1440, 1400, 1.1, 1.15), [], [et(91, (1440, 700), 'geçici, yenileniyor', size=60)])
    plan(92, LENF, yak((1600, 1000), 1.4, 1.55), [], [et(92, (1600, 400), 'B hücreleri', t0=WL(92, 'hücreleri') - .3, size=66)])
    plan(93, LENF, yak((2300, 900), 1.6, 1.8), [], [et(93, (2300, 380), 'antikor: Y', t0=WL(93, 'antikor'), size=66)])
    plan(94, LENF, kay((2100, 900), (2500, 1000), 1.6), [], [ok(94, (2000, 700), (2500, 950), 'yapış!', SARI)])
    plan(95, MUKUS, yak((1440, 1150), 1.4, 1.5), [], [et(95, (1440, 600), 'kapı kapalı', size=66)])
    plan(96, LENF, yak((2500, 1000), 1.7, 1.9))
    plan(97, SAVAS, yak(AKYUVAR, 1.4, 1.6), [], [et(97, (AKYUVAR[0] + 700, 420), 'temizlik', size=66)])
    plan(98, YATAK, gen(1440, 1000, 1.0, 1.06), [])
    varsayim(98, 'kurgu: 5. gün')
    plan(99, YATAK, gen(1300, 1000, 1.1, 1.18), [emre('serin', x=1900, h=880)], [et(99, (900, 450), 'ateş düştü', size=64)])
    plan(100, YATAK, gen(1300, 1000, 1.18, 1.22), [emre('bardak', x=1900, h=880)], [et(100, (900, 780), '~1 hafta', size=80)])
    kaynak(100, 'Dünya Sağlık Örgütü', 'çoğu kişi 1 hafta içinde iyileşir')
    plan(101, YATAK, gen(1300, 1000, 1.22, 1.26), [emre('burun', x=1900, h=880)], [et(101, (900, 450), 'öksürük: 2 hafta+', size=62)])
    z102 = WL(102, 'kazanıldı')
    plan(102, SAVAS, gen(1440, 960, 1.0, 1.1), [], [pat(z102, (1440, 900), 140), et(102, (1440, 420), 'kazandın', t0=z102, size=90)])

    # ---------------------------------------------------------------- SON SÜRPRİZ (103-118)
    baslik(103, 'son sürpriz', 'beden unutmaz')
    plan(103, ARSIV, gen(1440, 960, 1.0, 1.05))
    plan(104, ARSIV, gen(1440, 960, 1.05, 1.12), [], [et(104, (1440, 360), 'hafıza hücreleri', t0=WL(104, 'hafıza'), size=68)])
    plan(105, ARSIV, kay((900, 900), (1800, 900), 1.3), [])
    plan(106, ARSIV, yak((1440, 1100), 1.3, 1.5), [], [et(106, (1440, 420), 'çok daha hızlı', size=66)])
    plan(107, LENF, gen(1440, 960, 1.0, 1.08), [], [et(107, (1440, 360), 'aşı = savaşmadan fotoğraf', size=60)])
    plan(108, OTOBUS, gen(1440, 900, 1.0, 1.1), [emre('kasin', x=1440, h=860)], [et(108, (1440, 360), 'her kış?', size=80)])
    plan(109, ARSIV, yak((1440, 1300), 1.5, 1.8), [], [et(109, (1440, 700), 'kılık değiştirme', t0=WL(109, 'kılık'), size=66)])
    plan(110, HUCRE, yak(BANT, 1.4, 1.6), [], [akis(110, [BANT] + CIKIS, YESIL, .8, 8, 18)])
    plan(111, ARSIV, gen(1440, 960, 1.1, 1.2), [], [et(111, (1440, 380), 'antijenik kayma', t0=WL(111, 'antijenik'), size=66)])
    plan(112, LAB, gen(1440, 960, 1.0, 1.08), [], [et(112, (800, 1000), 'aşı her yıl güncellenir', size=60)])
    kaynak(112, 'CDC: Key Facts About Influenza', 'antijenik kayma ve yıllık aşı')
    plan(113, ARSIV, yak((1440, 1300), 1.4, 1.3))
    plan(114, OTOBUS, gen(1440, 900, 1.05, 1.15), [emre('dur', x=1440, h=860)])
    m = [WL(115, w) - .05 for w in ('fabrika', 'alarm', 'ateş', 'ordu')] + [c[116]]
    for bg, cam, a, b in zip([HUCRE, SAVAS, ATES, LENF], [(1440, 960, 1.0), (1440, 960, 1.0), (1440, 1000, 1.0), (1440, 960, 1.0)], [c[115]] + m[1:4], m[1:]):
        P.append(Plan(a, b, bg, [(a, cam[0], cam[1], cam[2]), (b, cam[0], cam[1], cam[2] + .08)]))
        cues.append({'t': round(a, 3), 'type': 'whoosh'})
    plan(116, ATES, yak(EMRE_ATES, 1.2, 1.4), [], [et(116, (1440, 300), 'düşman mı, dost mu?', size=72)])
    plan(117, YATAK, gen(1300, 1000, 1.1, 1.15), [emre('saskin', x=1900, h=880)])
    plan(118, YATAK, lambda a, b: [(a, 1300, 1000, 1.15), (b, 1440, 1000, 1.0)], [emre('dur', x=1900, h=880)])

    P.sort(key=lambda p: p.t0)
    cues = sorted({round(q['t'], 2): q for q in cues if q['t'] > .5}.values(), key=lambda q: q['t'])
    return {
        'aspect': ASPECT,
        'planlar': P,
        'sure': son,
        'kapak': {'dev': 'virüs girdi', 'alt': 'burnuna şu an', 'until': 1.9, 'y': .10},
        'sarsinti': sars,
        'kartlar': kartlar,
        'altyazi_y': .86,
        'cues': cues,
    }
