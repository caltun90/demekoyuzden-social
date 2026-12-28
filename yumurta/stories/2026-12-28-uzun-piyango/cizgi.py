# Yılbaşı biletine 1 milyar lira çıktı: sonra ne olur? (uzun video, 28 Aralık 2026, çizgi stili 16:9, "sen olsaydın").
# Gündem: Milli Piyango 2027 yılbaşı büyük ikramiyesi ilk kez 1 milyar TL. 10 yeni görsel 28 Aralık'ta ChatGPT (Chrome) ile
# çizildi, ekran yakalama yoluyla alındı; lab-masa ve salon-aksam arkaplan/ klasöründen yeniden kullanıldı.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', 'cizgi'))
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, ef_patlama, ef_yukselen, ef_dalga
from yardimci import ef_etiket, ef_yol_akis, ef_donen_yay

ASPECT = '16:9'
KAPAK, STUDYO, STAD, KULE = 'kapak-piyango.png', 'studyo-cekilis.png', 'stadyum-kalabalik.png', 'para-kulesi.png'
TAKVIM, OFIS, ISVEC, FLORIDA = 'takvim-ruzgar.png', 'psikoloji-ofis-70ler.png', 'isvec-kasaba.png', 'florida-sokak.png'
KOMSU, YSALON = 'komsu-kanada.png', 'yilbasi-salon.png'
LAB, SALON = 'lab-masa.png', 'salon-aksam.png'
YER = 1800
# Görsellere göre noktalar (dünya pikseli; 1536x1024 görsel = 2880x1920 dünya; lab-masa dikey: 1280x1920)
YUZ, BILET, TVK, PENCERE = (1740, 570), (1770, 1080), (2580, 1140), (2580, 300)
TAMBUR, TOPCIK, MASA = (1260, 840), (1800, 1500), (2340, 1020)
SECILEN, SAHA = (1410, 1320), (1440, 480)
KULE_UST, KULE_ALT, GOKDELEN, ADAM, GUNES = (1830, 200), (1830, 1700), (1350, 1080), (2280, 1680), (330, 1260)
TAKV, ARABA, CANTA, BAVUL, HEDIYE, KANEPE = (360, 480), (1530, 600), (1320, 240), (2250, 240), (1980, 1020), (660, 1380)
TEYP, PANO, KOLTUK, OPENCERE, LAMBA = (900, 1140), (1920, 1200), (1530, 600), (2160, 300), (360, 660)
KILISE, KIRMIZIEV, GOL = (1980, 600), (420, 720), (1440, 1380)
FARABA, TEKNE, POSTA, UCAN = (1050, 840), (1650, 750), (360, 1380), (2280, 1020)
SOLARABA, KUTU_P, FATURA, BULUT, SAGARABA, SOLEV, SAGEV = (1050, 1170), (1740, 1140), (1920, 1530), (2130, 150), (2460, 1140), (600, 540), (2160, 600)
YKANEPE, FISEK, AGAC, YTV, SEHPA = (1350, 840), (1380, 270), (240, 600), (2700, 630), (1320, 1440)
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

    # ---------------------------------------------------------------- GİRİŞ (0-9)
    b0 = WL(0, 'milyar')
    P.append(Plan(0, c[1], KAPAK, [(0, 1440, 820, 1.25), (b0, 1480, 840, 1.32), (c[1], 1540, 860, 1.2)],
                  efektler=[vurgu(0, kutu(BILET, 240, 130), SARI, t0=b0)]))
    cues.append({'t': round(b0, 3), 'type': 'boom'})
    plan(1, YSALON, gen(1440, 900, 1.0, 1.07), [], [et(1, (1440, 1150), '31 Aralık, 23.15', size=72)])
    plan(2, KAPAK, yak(BILET, 1.6, 1.85, -60))
    plan(3, STUDYO, kay(TAMBUR, TOPCIK, 1.4), [], [akis(3, [TAMBUR, (1500, 1200), TOPCIK], SARI, .7, 6, 22)])
    plan(4, STUDYO, gen(1440, 900, 1.0, 1.06), [], [et(4, (1440, 330), 'büyük ikramiye: 1 milyar TL', t0=WL(4, 'büyük'), size=70)])
    kaynak(4, 'CNN Türk; Milliyet, Aralık 2026', 'Milli Piyango 2027 yılbaşı çekilişi')
    plan(5, STUDYO, yak(MASA, 1.3, 1.45, -100), [], [et(5, (MASA[0] - 200, MASA[1] - 520), 'geçen yıl: 800 milyon', size=66)])
    plan(6, YSALON, gen(1440, 960, 1.04, 1.1), [emre('saskin', x=1350, h=1000)])
    varsayim(6, 'biletin sana çıkması hikâye')
    lab(7, 'düşünce deneyi', 72)
    plan(8, ISVEC, gen(1440, 900, 1.0, 1.06), [], [et(8, (1440, 300), 'binlerce kazanan, yıllarca', size=70)])
    plan(9, KAPAK, yak(YUZ, 1.3, 1.45, 200))

    # ---------------------------------------------------------------- İLK DAKİKA (10-15)
    baslik(10, 'İLK DAKİKA', 'şok')
    plan(10, KAPAK, gen(1600, 900, 1.1, 1.18))
    plan(11, YSALON, gen(1440, 960, 1.06, 1.12), [emre('titre', x=1350, h=1000)])
    plan(12, KAPAK, yak(BILET, 1.7, 1.95, -50), [], [vurgu(12, kutu(BILET, 220, 120), SARI, t0=WL(12, 'beş'))])
    plan(13, KAPAK, kay(BILET, TVK, 1.5), [], [vurgu(13, kutu(TVK, 200, 160), MAVI, t0=WL(13, 'rakamlar'))])
    plan(14, YSALON, gen(1440, 960, 1.1, 1.04), [emre('kasin', x=1350, h=1000)])
    plan(15, LAB, gen(640, 960, 1.0, 1.06), [], [et(15, LABX, 'beyin: imkânsız sandı', size=62)])

    # ---------------------------------------------------------------- İHTİMAL (16-33)
    plan(16, STAD, gen(1440, 800, 1.0, 1.05))
    plan(17, STUDYO, yak(TAMBUR, 1.3, 1.45), [], [et(17, (TAMBUR[0] + 700, TAMBUR[1] - 450), 'bilet sayısına bağlı', size=60)])
    plan(18, LAB, gen(640, 960, 1.0, 1.06), [], [et(18, LABX, 'Powerball (ABD)', size=76)])
    plan(19, LAB, gen(640, 960, 1.06, 1.12), [], [et(19, LABX, '1 / 292 milyon', t0=WL(19, 'büyük'), size=84)])
    kaynak(19, 'powerball.com', 'büyük ikramiye ihtimali 1 / 292.201.338')
    plan(20, STAD, gen(1440, 900, 1.05, 1.0))
    plan(21, STAD, gen(1440, 800, 1.0, 1.08), [], [et(21, (1440, 260), '~86 milyon kişi', t0=WL(21, 'yaklaşık'), size=76)])
    plan(22, STAD, kay(SAHA, (1440, 1000), 1.2), [], [et(22, (1440, 260), 'x 3,5', t0=WL(22, 'üç'), size=110)])
    plan(23, STAD, gen(1440, 960, 1.0, 1.1), [], [yuksel(23, [(400, 1500), (1440, 1450), (2500, 1500)], MAVI, .8, 200)])
    plan(24, STAD, kay((900, 1100), SECILEN, 1.5))
    s25 = WL(25, 'sensin')
    plan(25, STAD, lambda a, b: [(a, SECILEN[0], SECILEN[1], 1.6), (b, SECILEN[0], SECILEN[1], 2.2)], [], [vurgu(25, kutu(SECILEN, 120, 120), SARI, t0=s25)])
    cues.append({'t': round(s25, 3), 'type': 'boom'})
    plan(26, STUDYO, gen(1440, 960, 1.0, 1.06), [], [et(26, (1440, 300), 'neden yine de?', size=90)])
    plan(27, OFIS, gen(1440, 960, 1.0, 1.05), [], [et(27, (1440, 250), 'Kahneman ve Tversky', size=72)])
    kaynak(27, 'Kahneman ve Tversky, 1979', 'Beklenti Kuramı, Econometrica')
    plan(28, LAB, gen(640, 960, 1.0, 1.06), [], [et(28, LABX, 'küçük ihtimal = büyük ağırlık', size=54)])
    plan(29, LAB, gen(640, 960, 1.06, 1.12), [], [et(29, LABX, '"belki"', t0=WL(29, 'belki'), size=110)])
    plan(30, KAPAK, yak(BILET, 1.5, 1.7, -100), [], [et(30, (BILET[0] - 900, BILET[1] - 450), 'hayal satın almak', size=62)])
    plan(31, KULE, gen(1440, 960, 1.0, 1.05))
    plan(32, LAB, gen(640, 960, 1.0, 1.06), [], [et(32, LABX, 'milyon ≠ milyar', size=80)])
    plan(33, KULE, kay(GUNES, GOKDELEN, 1.3))

    # ---------------------------------------------------------------- 1 MİLYAR NE KADAR (34-46)
    baslik(34, '1 MİLYAR NE KADAR?', 'hissedelim')
    plan(34, TAKVIM, gen(1440, 960, 1.0, 1.05))
    plan(35, TAKVIM, yak(ARABA, 1.4, 1.6, 150), [], [et(35, (ARABA[0], ARABA[1] + 500), 'günde 100 bin TL', size=70)])
    plan(36, TAKVIM, kay(CANTA, BAVUL, 1.4))
    plan(37, TAKVIM, yak(TAKV, 1.5, 1.7, 100), [], [et(37, (TAKV[0] + 800, TAKV[1] + 100), '~27 yıl', t0=WL(37, 'yaklaşık'), size=110)])
    plan(38, KULE, yak(KULE_ALT, 1.4, 1.6, -200))
    plan(39, KULE, yak(KULE_ALT, 1.6, 1.8, -300), [], [et(39, (KULE_ALT[0] - 700, KULE_ALT[1] - 600), '5 milyon banknot', size=70)])
    plan(40, LAB, gen(640, 960, 1.0, 1.06), [], [et(40, LABX, '1 banknot ~0,1 mm', size=66)])
    plan(41, KULE, kay(KULE_ALT, KULE_UST, 1.35), [], [ok(41, (2350, 1650), (2350, 250), '~500 m', SARI, yy=(2600, 900))])
    plan(42, KULE, gen(1500, 900, 1.05, 1.12), [], [vurgu(42, kutu(GOKDELEN, 220, 500), MAVI)])
    plan(43, KULE, yak(KULE_UST, 1.5, 1.7, 300))
    plan(44, KULE, gen(1440, 960, 1.12, 1.0))
    plan(45, YSALON, gen(1440, 960, 1.0, 1.06), [emre('dur', x=1350, h=1000)])
    plan(46, KAPAK, yak(YUZ, 1.4, 1.55, 200), [], [et(46, (900, 500), 'mutlu eder mi?', size=80)])

    # ---------------------------------------------------------------- MUTLULUK DENEYİ (47-58)
    baslik(47, 'MUTLULUK DENEYİ', '1978')
    plan(47, OFIS, gen(1440, 960, 1.0, 1.05))
    plan(48, OFIS, yak(TEYP, 1.4, 1.6, -200), [], [et(48, (TEYP[0] + 800, TEYP[1] - 500), '22 kazanan', size=80)])
    kaynak(48, 'Brickman, Coates ve Janoff-Bulman, 1978', 'Journal of Personality and Social Psychology')
    plan(49, OFIS, yak(PANO, 1.4, 1.6, -150))
    plan(50, OFIS, yak(PANO, 1.6, 1.8, -150), [], [et(50, (PANO[0] - 700, PANO[1] - 600), 'daha mutlu değil', t0=WL(50, 'belirgin'), size=70)])
    plan(51, SALON, gen(1440, 960, 1.0, 1.06), [emre('bardak', x=1100, h=1100)], [et(51, (2000, 600), 'küçük zevkler azaldı', size=60)])
    plan(52, OFIS, kay(KOLTUK, OPENCERE, 1.3))
    plan(53, OFIS, gen(1440, 960, 1.06, 1.0))
    plan(54, LAB, gen(640, 960, 1.0, 1.06), [], [et(54, LABX, 'hedonik uyum', t0=WL(54, 'hedonik'), size=84)])
    plan(55, SALON, gen(1440, 960, 1.06, 1.12), [emre('serin', x=1100, h=1100)])
    plan(56, FLORIDA, yak(FARABA, 1.5, 1.7), [], [et(56, (FARABA[0] + 200, FARABA[1] - 500), '1 hafta: heyecan', size=64)])
    plan(57, OFIS, gen(1440, 960, 1.0, 1.06), [], [et(57, (1440, 250), '"para mutluluk getirmez"', size=66)])
    plan(58, OFIS, yak(PANO, 1.5, 1.7, -150), [], [et(58, (PANO[0] - 700, PANO[1] - 600), 'sadece 22 kişi', t0=WL(58, 'sadece'), size=72)])

    # ---------------------------------------------------------------- İSVEÇ (59-74)
    baslik(59, 'İSVEÇ\'TEN GELEN CEVAP', '2020')
    plan(59, ISVEC, gen(1440, 960, 1.0, 1.05))
    plan(60, ISVEC, kay(KIRMIZIEV, KILISE, 1.3))
    kaynak(60, 'Lindqvist, Östling ve Cesarini, 2020', 'Review of Economic Studies')
    plan(61, ISVEC, yak(KIRMIZIEV, 1.4, 1.55, 100), [], [et(61, (KIRMIZIEV[0] + 800, KIRMIZIEV[1] - 300), 'düzenli kayıtlar', size=66)])
    plan(62, ISVEC, yak(KILISE, 1.4, 1.6, 100))
    plan(63, LAB, gen(640, 960, 1.0, 1.06), [], [et(63, LABX, 'büyük, küçük, hiç', size=70)])
    plan(64, LAB, gen(640, 960, 1.06, 1.12), [], [et(64, LABX, 'para ≠ şans', size=88)])
    plan(65, ISVEC, gen(1440, 900, 1.08, 1.0))
    plan(66, ISVEC, gen(1440, 900, 1.0, 1.1), [], [yuksel(66, [(800, 900), (1440, 850), (2100, 900)], SARI, 1.0, 300), et(66, (1440, 280), 'hayat memnuniyeti arttı', t0=WL(66, 'hayat'), size=66)])
    plan(67, ISVEC, yak(GOL, 1.3, 1.45, -300), [], [et(67, (1440, 400), '10+ yıl', t0=WL(67, 'on'), size=110)])
    plan(68, OFIS, gen(1440, 960, 1.05, 1.12), [], [et(68, (1440, 250), 'neden farklı?', size=86)])
    plan(69, LAB, gen(640, 960, 1.0, 1.06), [], [et(69, LABX, 'soru farkı', size=90)])
    plan(70, ISVEC, yak(KIRMIZIEV, 1.5, 1.7, 100), [], [et(70, (KIRMIZIEV[0] + 800, KIRMIZIEV[1] - 300), 'memnuniyet: arttı', size=64)])
    plan(71, SALON, gen(1440, 960, 1.0, 1.06), [emre('kasin', x=1100, h=1100)], [et(71, (2000, 600), 'günlük neşe: az fark', size=60)])
    plan(72, ISVEC, gen(1440, 900, 1.0, 1.06))
    plan(73, SALON, gen(1440, 960, 1.06, 1.12), [emre('bardak', x=1100, h=1100)])
    plan(74, LAB, gen(640, 960, 1.0, 1.06), [], [et(74, LABX, 'para derdi azalıyor', size=64)])

    # ---------------------------------------------------------------- PARA NEREYE GİDER (75-88)
    baslik(75, 'PARA NEREYE GİDER?', 'karanlık taraf')
    plan(75, FLORIDA, gen(1440, 960, 1.0, 1.05))
    plan(76, FLORIDA, kay(TEKNE, UCAN, 1.3), [], [akis(76, [POSTA, (1300, 1250), UCAN], YESILP, .6, 7, 18)])
    plan(77, FLORIDA, yak(POSTA, 1.4, 1.6, -150))
    plan(78, LAB, gen(640, 960, 1.0, 1.06), [], [et(78, LABX, 'gerçekten mi?', size=86)])
    plan(79, FLORIDA, gen(1440, 900, 1.0, 1.08), [], [et(79, (1440, 260), '~35 bin kazanan', t0=WL(79, 'yaklaşık'), size=76)])
    kaynak(79, 'Hankins, Hoekstra ve Skiba, 2011', 'Review of Economics and Statistics')
    plan(80, FLORIDA, yak(FARABA, 1.4, 1.55), [], [et(80, (FARABA[0] + 300, FARABA[1] - 500), '50-150 bin $', t0=WL(80, 'bazıları'), size=70)])
    plan(81, FLORIDA, yak(TEKNE, 1.4, 1.55, 100))
    plan(82, LAB, gen(640, 960, 1.0, 1.06), [], [et(82, LABX, '3-5 yıl sonra iflas ~%50 fazla', t0=WL(82, 'iflas'), size=52)])
    plan(83, FLORIDA, kay(POSTA, UCAN, 1.4), [], [akis(83, [POSTA, (1300, 1250), UCAN, (2800, 700)], YESILP, .8, 8, 20)])
    plan(84, LAB, gen(640, 960, 1.06, 1.12), [], [et(84, LABX, 'önlenmedi, ertelendi', size=62)])
    plan(85, FLORIDA, gen(1440, 960, 1.1, 1.04))
    plan(86, LAB, gen(640, 960, 1.0, 1.06), [], [et(86, LABX, 'çok daha küçük paralar', size=58)])
    plan(87, FLORIDA, yak(UCAN, 1.5, 1.7), [], [akis(87, [(1500, 1200), UCAN, (2850, 600)], YESILP, .9, 7, 18)])
    plan(88, SALON, gen(1440, 960, 1.04, 1.1), [emre('saskin', x=1100, h=1100)], [et(88, (2000, 600), 'harcamak: dakikalar', size=60)])

    # ---------------------------------------------------------------- KOMŞULAR (89-99)
    baslik(89, 'KOMŞULAR', 'görünmez yarış')
    plan(89, KOMSU, gen(1440, 960, 1.0, 1.05))
    plan(90, KOMSU, yak(SAGEV, 1.3, 1.45, 200))
    plan(91, KOMSU, kay(SOLEV, SAGEV, 1.3))
    kaynak(91, 'Agarwal, Mikhed ve Scholnick', 'Philadelphia Fed, çalışma raporu 16-04')
    plan(92, KOMSU, gen(1440, 900, 1.06, 1.0), [], [et(92, (1440, 260), 'aynı posta kodu', size=76)])
    plan(93, KOMSU, kay(SOLARABA, KUTU_P, 1.4), [], [vurgu(93, kutu(FATURA, 260, 160), KIRMIZI, t0=WL(93, 'iflas'))])
    plan(94, KOMSU, yak(SAGARABA, 1.5, 1.7, -150), [], [vurgu(94, kutu(SAGARABA, 300, 180), KIRMIZI, t0=WL(94, 'araba')), et(94, (SAGARABA[0] - 500, SAGARABA[1] - 550), 'görünen borç', size=62)])
    plan(95, KOMSU, yak(SAGEV, 1.4, 1.55, 100))
    plan(96, KOMSU, gen(1440, 960, 1.0, 1.08))
    plan(97, KOMSU, kay(SOLARABA, SAGARABA, 1.45))
    plan(98, KOMSU, yak(BULUT, 1.5, 1.7, 350), [], [et(98, (BULUT[0] - 700, BULUT[1] + 300), 'bileti tutmadı', size=66)])
    plan(99, KOMSU, yak(FATURA, 1.5, 1.75, -200), [], [vurgu(99, kutu(FATURA, 260, 160), KIRMIZI)])

    # ---------------------------------------------------------------- NE ÖĞRENDİK (100-106)
    baslik(100, 'NE ÖĞRENDİK?', 'özet')
    plan(100, YSALON, gen(1440, 960, 1.0, 1.05))
    plan(101, ISVEC, gen(1440, 900, 1.0, 1.06), [], [et(101, (1440, 280), 'memnuniyet artabilir', size=70)])
    plan(102, SALON, gen(1440, 960, 1.0, 1.06), [emre('eller', x=1100, h=1100)], [et(102, (2000, 600), 'kira, fatura, borç', size=62)])
    plan(103, SALON, gen(1440, 960, 1.06, 1.12), [emre('bardak', x=1100, h=1100)], [et(103, (2000, 600), 'neşe: alışkanlık', size=62)])
    plan(104, FLORIDA, kay(POSTA, UCAN, 1.3))
    plan(105, STUDYO, gen(1440, 960, 1.0, 1.06), [], [et(105, (1440, 300), 'kaybeden çok daha fazla', size=66)])
    plan(106, LAB, gen(640, 960, 1.0, 1.06), [], [et(106, LABX, 'teşvik değil', size=84)])
    kartlar.append((c[106] + .2, c[107] - .08, 'NOT', 'bilet almaya teşvik ya da finansal tavsiye değil', .08))

    # ---------------------------------------------------------------- KAPANIŞ (107-115)
    baslik(107, 'SALONA DÖNÜŞ', 'gece yarısı')
    plan(107, YSALON, gen(1440, 960, 1.0, 1.06))
    p108 = WL(108, 'havai')
    plan(108, YSALON, yak(FISEK, 1.4, 1.6, 150), [], [pat(p108, (FISEK[0] + 200, FISEK[1] + 50), 120)])
    plan(109, KAPAK, yak(BILET, 1.5, 1.75, -80))
    plan(110, YSALON, gen(1440, 960, 1.05, 1.12), [emre('dur', x=1350, h=1000)])
    plan(111, KAPAK, yak(YUZ, 1.3, 1.45, 200))
    plan(112, YSALON, gen(1440, 960, 1.1, 1.04))
    varsayim(112, 'biletin çıkması varsayım, araştırmalar gerçek')
    plan(113, KAPAK, gen(1500, 880, 1.15, 1.22), [], [et(113, (700, 1100), 'sen ne yapardın?', size=70)])
    plan(114, KAPAK, gen(1440, 960, 1.15, 1.08))
    plan(115, KAPAK, lambda a, b: [(a, 1440, 960, 1.08), (b, 1440, 960, 1.0)])

    P.sort(key=lambda p: p.t0)
    cues = sorted({round(q['t'], 2): q for q in cues if q['t'] > .5}.values(), key=lambda q: q['t'])
    return {
        'aspect': ASPECT,
        'planlar': P,
        'sure': son,
        'kapak': {'dev': '1 milyar!', 'alt': 'sonra ne olur?', 'until': 1.9, 'y': .10},
        'sarsinti': sars,
        'kartlar': kartlar,
        'altyazi_y': .86,
        'cues': cues,
    }
