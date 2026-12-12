# Metal neden tahtadan soğuk gelir? Derinin 6 yanlışı, 6 karşılaştırma (uzun video, 12 Aralık 2026, çizgi stili 16:9).
# Her satır bir plan; bölüm başında başlık kartı + whoosh, her bölümde kaynak kartı ve "BU NEDEN ÖNEMLİ?" kartı.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', 'cizgi'))
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, ef_patlama, ef_yukselen, ef_hiz_cizgileri
from yardimci import ef_etiket, ef_yol_akis

ASPECT = '16:9'
DURAK, TEMAS, PARK, SAUNA, HAVASU = 'durak-kis.png', 'temas-kesit.png', 'park-yaz.png', 'sauna.png', 'hava-su-kesit.png'
KASE, DENIZ, ODA, CILT, ANT = 'uc-kase.png', 'deniz.png', 'oda-vantilator.png', 'cilt-hava-kesit.png', 'antarktika.png'
SOKAK, IZGARA, SINIR = 'kis-sokak.png', 'izgara.png', 'sinir-yol.png'
YER = 1720                         # ayak hizası (dünya pikseli; 2880x1920)
# Görsellere göre ayarlanan noktalar (dünya pikseli)
METAL_B, TAHTA_B = (800, 1380), (2080, 1380)        # durak: demir ve tahta bank oturma yüzeyi
PARMAK, CELIK, TAHTA = (1440, 620), (760, 1350), (2120, 1350)   # temas-kesit
KAYDIRAK, PARK_BANK = (760, 1050), (2150, 1350)
SOBA, SAUNA_BANK, SAUNA_TERM = (520, 1150), (1700, 1250), (2400, 600)
HAVA_TANK, SU_TANK = (900, 900), (1980, 900)
KASE_S, KASE_I, KASE_K = (760, 1250), (1440, 1250), (2120, 1250)
FAN, ODA_TERM, KOLTUK = (1300, 900), (2450, 700), (2200, 1350)
DERI_YUZ, HAVA_KAT = 1180, 1000                     # cilt-hava-kesit: deri yüzeyi ve ılık hava katmanı y
SILINDIR, ANEMO = (1700, 1000), (900, 600)
TURUNCU, MAVI = (1250, 1180), (1600, 1180)          # ızgara çubukları
SINIR_EL, SINIR_BEYIN = (400, 1100), (2450, 700)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .6
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    n = len(L)
    from motor import tr_lower

    def WL(i, kelime):                                          # i. satırdaki kelimenin başlangıcı
        a, b = s.lines[i]['start'] - .05, s.lines[i]['end'] + .05
        for w in s.words:
            if a <= w['start'] <= b and tr_lower(w['word']).strip('.,:;!?"\'') .startswith(tr_lower(kelime)): return w['start']
        raise KeyError(f'{i}: {kelime}')
    P, kartlar, cues, sars = [], [], [], []

    def emre(poz='dur', x=1440, h=900, **kw):
        return K('emre', poz, x=x, y=YER, h=h, **kw)

    def gen(cx=1440, cy=960, z0=1.0, z1=1.07, dx=0):            # geniş plan, yavaş itme
        return lambda a, b: [(a, cx, cy, z0), (b, cx + dx, cy, z1)]

    def yak(p, z0=1.5, z1=1.7, dy=-80):                        # yakın plan: noktaya it
        return lambda a, b: [(a, p[0], p[1] + dy, z0), (b, p[0], p[1] + dy, z1)]

    def kay(p0, p1, z=1.4):                                     # bir noktadan ötekine kaydır
        return lambda a, b: [(a, p0[0], p0[1], z), (b, p1[0], p1[1], z)]

    def plan(i, bg, kam, ch=(), ef=(), karart=0.0, t0=None, t1=None):
        a = c[i] if t0 is None else t0; b = c[i + 1] if t1 is None else t1
        P.append(Plan(a, b, bg, kam(a, b), karakterler=list(ch), efektler=list(ef), karart=karart))

    def et(i, xy, yazi, d=.3, t0=None, size=58):
        a = (c[i] + d) if t0 is None else t0
        return lambda o, t, cam: ef_etiket(o, t, a, c[i + 1] - .05, xy, yazi, cam, size=size)

    def baslik(i, bas, alt):
        kartlar.append((c[i] + .1, min(c[i + 1], c[i] + 3.2) - .05, bas, alt, .30)); cues.append({'t': round(c[i], 3), 'type': 'whoosh'})

    def kaynak(i, bas, alt, j=None):
        kartlar.append((c[i] + .3, c[(j or i) + 1] - .08, bas, alt, .08))

    def onem(i, alt):                                           # "Bu neden önemli?" satırı i, cevabı i+1
        kartlar.append((c[i] + .05, c[i + 2] - .08, 'BU NEDEN ÖNEMLİ?', alt, .10)); cues.append({'t': round(c[i], 3), 'type': 'whoosh'})

    def akis(i, yol, renk=(255, 120, 60), hiz=.8, n=7, r=20, d=.2):
        return lambda o, t, cam: ef_yol_akis(o, t, c[i] + d, c[i + 1] - .05, yol, cam, n=n, hiz=hiz, renk=renk, r=r)

    def ok(i, p0, p1, yazi=None, renk=(255, 90, 70), t0=None, yy=None, kalin=16):
        a = (c[i] + .25) if t0 is None else t0
        return lambda o, t, cam: ef_ok(o, t, a, c[i + 1] - .05, p0, p1, yazi, cam, renk=renk, yazi_yeri=yy, kalin=kalin)

    def vurgu(i, kutu, renk=(255, 214, 64), t0=None):
        a = (c[i] + .3) if t0 is None else t0
        return lambda o, t, cam: ef_vurgu(o, t, a, c[i + 1] - .05, kutu, cam, renk=renk)

    def ruzgar(i, xy, yon=1):
        return lambda o, t, cam: ef_hiz_cizgileri(o, t, xy, yon, cam, n=5, a=200) if c[i] + .2 <= t < c[i + 1] else None

    def buhar(i, pts, renk=(235, 240, 255)):
        return lambda o, t, cam: ef_yukselen(o, t, pts, c[i] + .2, c[i + 1] - .05, renk=renk, cam=cam, boy=200)

    SICAK, SOGUK = (255, 110, 60), (110, 200, 255)
    ex_m, ex_t = METAL_B[0] + 330, TAHTA_B[0] - 330
    # ---------------------------------------------------------------- GİRİŞ (0-8)
    tz = WL(0, 'tahtadan')
    P.append(Plan(0, c[1], DURAK, [(0, 1180, 1080, 1.25), (tz, 1100, 1060, 1.42), (c[1], 1060, 1040, 1.5)],
                  karakterler=[emre([(0, 'uzanir'), (tz, 'irkil')], x=ex_m, hareket=[(0, 'nefes'), (tz, 'titre')])],
                  efektler=[lambda o, t, cam: ef_patlama(o, t, tz, (METAL_B[0] + 120, METAL_B[1] - 40), 80, cam),
                            et(0, (METAL_B[0], METAL_B[1] - 260), '0 °C', t0=.55), et(0, (TAHTA_B[0], TAHTA_B[1] - 260), '0 °C', t0=.75)]))
    sars.append((tz, 22)); cues.append({'t': round(tz, 3), 'type': 'boom'})
    ir = WL(1, 'irkiliyorsun')
    plan(1, DURAK, yak((ex_m - 150, 1250), 1.6, 1.75), [emre([(0, 'uzanir'), (ir - .1, 'irkil')], x=ex_m, hareket=[(0, 'nefes'), (ir, 'titre')])],
         [lambda o, t, cam: ef_patlama(o, t, ir, (METAL_B[0] + 120, METAL_B[1] - 40), 70, cam)])
    sars.append((ir, 14))
    plan(2, DURAK, kay((ex_m, 1150), (ex_t, 1150), 1.5), [emre('uzanir', x=ex_t, flip=True)], [et(2, (TAHTA_B[0], TAHTA_B[1] - 230), 'ılık?')])
    plan(3, DURAK, gen(1440, 900, 1.0, 1.06, -60), karart=.12)
    plan(4, DURAK, gen(1440, 1000, 1.05, 1.12), [], [et(4, (METAL_B[0], METAL_B[1] - 260), '0 °C'), et(4, (TAHTA_B[0], TAHTA_B[1] - 260), '0 °C', d=.5)])
    plan(5, TEMAS, gen(1440, 900, 1.0, 1.1), [], [vurgu(5, (PARMAK[0] - 420, PARMAK[1] - 300, PARMAK[0] + 420, PARMAK[1] + 260))])
    plan(6, DURAK, gen(1440, 1050, 1.15, 1.25), [emre('saskin', x=1440, h=880)])
    kartlar.append((c[6] + .3, c[7] - .1, '6 karşılaştırma', 'derinin sana söylediği 6 yanlış', .10))
    sa, su, va = WL(7, 'saunada') - .1, WL(7, 'suyun') - .1, WL(7, 'vantilatörün') - .1
    plan(7, SAUNA, gen(1440, 960, 1.1, 1.2), [emre('havlu', x=1500, h=880)], t1=su)
    plan(7, KASE, gen(1440, 1050, 1.15, 1.25), [], t0=su, t1=va)
    plan(7, ODA, gen(1440, 960, 1.1, 1.2), [], [ruzgar(7, (FAN[0] + 250, FAN[1]))], t0=va)
    cues += [{'t': round(su, 3), 'type': 'whoosh'}, {'t': round(va, 3), 'type': 'whoosh'}]
    plan(8, IZGARA, gen(1440, 1050, 1.1, 1.3), [], [vurgu(8, (TURUNCU[0] - 400, TURUNCU[1] - 120, MAVI[0] + 400, MAVI[1] + 120), SICAK)])

    # ---------------------------------------------------------------- 1. METAL / TAHTA (9-23)
    baslik(9, '1. Metal mi, tahta mı?', 'ikisi de 0 derece')
    plan(9, DURAK, gen(1440, 1000, 1.0, 1.08), [emre('dur', x=1440)])
    plan(10, DURAK, yak((ex_m - 150, 1250), 1.6, 1.8), [emre('uzanir', x=ex_m)],
         [et(10, (ex_m - 120, 950), 'el: ~30 °C'), et(10, (METAL_B[0], METAL_B[1] + 80), 'bank: 0 °C', d=.9)])
    plan(11, TEMAS, gen(1440, 900, 1.0, 1.08), [], [ok(11, (PARMAK[0] - 300, PARMAK[1] + 80), (CELIK[0], CELIK[1] - 220), 'ısı', SICAK),
                                                   ok(11, (PARMAK[0] + 300, PARMAK[1] + 80), (TAHTA[0], TAHTA[1] - 220), None, SICAK, t0=c[11] + .5)])
    plan(12, TEMAS, gen(1440, 900, 1.1, 1.18), [], [akis(12, [(PARMAK[0] - 260, PARMAK[1] + 120), (CELIK[0], CELIK[1] - 200), (CELIK[0], CELIK[1] + 250)], SICAK, 1.3),
                                                   akis(12, [(PARMAK[0] + 260, PARMAK[1] + 120), (TAHTA[0], TAHTA[1] - 200)], SICAK, .25, 3)])
    plan(13, TEMAS, yak(CELIK, 1.35, 1.5, -150), [], [akis(13, [(CELIK[0], CELIK[1] - 500), (CELIK[0], CELIK[1]), (CELIK[0] - 350, CELIK[1] + 300)], SICAK, 1.6, 9)])
    kaynak(13, 'çelik ~15-80, tahta ~0,1', 'ısı iletkenliği (W/m·K), OpenStax Fizik')
    plan(14, TEMAS, yak(CELIK, 1.5, 1.7, -100), [], [akis(14, [(CELIK[0], CELIK[1] - 400), (CELIK[0] - 300, CELIK[1] + 100), (CELIK[0] + 300, CELIK[1] + 300)], SICAK, 1.4, 9)])
    plan(15, TEMAS, yak(TAHTA, 1.5, 1.7, -100), [], [vurgu(15, (TAHTA[0] - 330, TAHTA[1] - 330, TAHTA[0] + 330, TAHTA[1] - 150), SICAK)])
    plan(16, TEMAS, yak(PARMAK, 1.6, 1.8, 0), [], [vurgu(16, (PARMAK[0] - 360, PARMAK[1] - 120, PARMAK[0] + 360, PARMAK[1] + 140), SOGUK)])
    plan(17, DURAK, yak((ex_m - 100, 1150), 1.5, 1.6), [emre('titre', x=ex_m, hareket='titre')])
    plan(18, PARK, gen(1440, 960, 1.0, 1.08))
    yk = WL(19, 'yakar') - .05
    plan(19, PARK, kay((KAYDIRAK[0] + 200, 1150), (KAYDIRAK[0] + 300, 1150), 1.4), [emre([(0, 'uzanir'), (yk, 'yandi')], x=KAYDIRAK[0] + 420, flip=True)],
         [lambda o, t, cam: ef_patlama(o, t, yk, (KAYDIRAK[0] + 120, KAYDIRAK[1] + 150), 80, cam), buhar(19, [(KAYDIRAK[0], KAYDIRAK[1]), (KAYDIRAK[0] - 150, KAYDIRAK[1] + 100)], (255, 240, 200))])
    sars.append((yk, 16)); cues.append({'t': round(yk, 3), 'type': 'boom'})
    plan(20, PARK, gen(1440, 1000, 1.05, 1.12))
    kaynak(20, 'HyperPhysics, Georgia State Üniv.', '0 °C\'de çelik daha soğuk, 100 °C\'de daha sıcak')
    plan(21, TEMAS, gen(1440, 900, 1.0, 1.1), [], [akis(21, [(PARMAK[0], PARMAK[1] + 100), (CELIK[0], CELIK[1] - 200)], SICAK, 1.0)])
    plan(22, DURAK, gen(1440, 1000, 1.1, 1.16), [emre('kasin', x=1440)])
    plan(23, DURAK, gen(1440, 1000, 1.16, 1.24), [emre('kasin', x=1440)])
    onem(22, 'elin bir termometre değil, ısı akışı ölçer')

    # ---------------------------------------------------------------- 2. HAVA / SU (24-40)
    baslik(24, '2. 90 °C hava mı, 90 °C su mu?', 'saunada neden yanmıyorsun?')
    plan(24, SAUNA, gen(1440, 960, 1.0, 1.08))
    plan(25, SAUNA, yak(SAUNA_TERM, 1.6, 1.8, 0), [], [vurgu(25, (SAUNA_TERM[0] - 160, SAUNA_TERM[1] - 160, SAUNA_TERM[0] + 160, SAUNA_TERM[1] + 160))])
    kaynak(25, 'kuru sauna: 70-90 °C', 'Siemens Simcenter; sauna ölçümleri')
    plan(26, SAUNA, gen(1500, 1050, 1.2, 1.3), [emre('havlu', x=1500, h=900)], [buhar(26, [(SOBA[0], SOBA[1] - 150)])])
    plan(27, HAVASU, yak(SU_TANK, 1.5, 1.7, 0), [], [et(27, (SU_TANK[0], SU_TANK[1] - 420), 'su: 90 °C'), buhar(27, [(SU_TANK[0], SU_TANK[1] - 380)])])
    plan(28, SAUNA, gen(1500, 1000, 1.25, 1.3), [emre('havlu', x=1500, h=900)], [et(28, (1500, 700), 'aynı sıcaklık?')])
    plan(29, HAVASU, gen(1440, 900, 1.0, 1.08))
    plan(30, HAVASU, gen(1440, 900, 1.08, 1.14), [], [et(30, HAVA_TANK, 'hava: 1'), et(30, SU_TANK, 'su: ~25', d=.8, size=72)])
    kaynak(30, 'su, ısıyı havadan ~25 kat iyi iletir', 'su 0,6 / hava 0,023 W/m·K, OpenStax Fizik')
    plan(31, HAVASU, yak(HAVA_TANK, 1.5, 1.65, 0), [], [vurgu(31, (HAVA_TANK[0] - 330, HAVA_TANK[1] - 420, HAVA_TANK[0] + 330, HAVA_TANK[1] + 420), SOGUK)])
    plan(32, SAUNA, yak((1500, 1050), 1.7, 1.85, -300), [emre('havlu', x=1500, h=900)])
    plan(33, CILT, gen(1440, 1000, 1.05, 1.15), [], [buhar(33, [(900, DERI_YUZ), (1440, DERI_YUZ), (2000, DERI_YUZ)])])
    plan(34, SAUNA, yak(SAUNA_BANK, 1.4, 1.55, -100))
    plan(35, SAUNA, yak(SAUNA_BANK, 1.55, 1.7, -100), [], [et(35, (SAUNA_BANK[0], SAUNA_BANK[1] - 280), 'metal olsa: yakar', d=1.2),
                                                          vurgu(35, (SAUNA_BANK[0] - 450, SAUNA_BANK[1] - 120, SAUNA_BANK[0] + 450, SAUNA_BANK[1] + 120), SICAK)])
    plan(36, HAVASU, gen(1440, 900, 1.0, 1.06), [], [et(36, HAVA_TANK, '0,023'), et(36, SU_TANK, '0,6', d=.8, size=72)])
    kaynak(36, 'ısı iletkenliği: su 0,6 / hava 0,023', 'W/m·K, OpenStax College Physics, Tablo 14.3')
    plan(37, SAUNA, gen(1500, 1000, 1.15, 1.2), [emre('havlu', x=1500, h=900)])
    plan(38, SAUNA, gen(1500, 1000, 1.2, 1.28), [emre('havlu', x=1500, h=900)])
    onem(37, 'yakan şey sıcaklık değil, enerjinin akış hızı')
    plan(39, KASE, gen(1440, 1050, 1.0, 1.1), karart=.15)
    plan(40, KASE, yak(KASE_I, 1.3, 1.5, -150), karart=.1)

    # ---------------------------------------------------------------- 3. SAĞ EL / SOL EL (41-59)
    baslik(41, '3. Sağ el mi, sol el mi?', 'aynı su, iki farklı his')
    plan(41, KASE, gen(1440, 1050, 1.0, 1.06))
    plan(42, KASE, gen(1440, 1050, 1.06, 1.12), [], [et(42, (KASE_S[0], KASE_S[1] - 250), 'soğuk'), et(42, (KASE_K[0], KASE_K[1] - 250), 'sıcak', d=.9),
                                                    et(42, (KASE_I[0], KASE_I[1] - 250), 'ılık', d=1.5)])
    plan(43, KASE, gen(1440, 1050, 1.0, 1.05), [emre('eller', x=1440, h=950)], [ok(43, (1300, 900), (KASE_S[0], KASE_S[1] - 60), None, SOGUK),
                                                                             ok(43, (1580, 900), (KASE_K[0], KASE_K[1] - 60), None, SICAK, t0=c[43] + .9)])
    plan(44, KASE, yak(KASE_I, 1.3, 1.45, -250), [emre('eller', x=1440, h=950)], [ok(44, (1440, 800), (KASE_I[0], KASE_I[1] - 60), None, (255, 214, 64))])
    plan(45, KASE, yak(KASE_I, 1.45, 1.6, -250), [emre('saskin', x=1440, h=950)], [et(45, (1150, 900), 'sol: sıcak!'), et(45, (1730, 900), 'sağ: soğuk!', d=1.2)])
    plan(46, KASE, yak(KASE_I, 1.6, 1.7, -200), [emre('saskin', x=1440, h=950)])
    kartlar.append((c[46] + .2, c[47] - .08, 'tek kase, iki sıcaklık', 'aynı su, aynı an', .10))
    plan(47, KASE, gen(1440, 1050, 1.05, 1.1), [emre('kasin', x=1440, h=950)])
    kaynak(47, 'John Locke, 1690', 'İnsan Anlığı Üzerine Bir Deneme, II.8.21')
    plan(48, KASE, gen(1440, 1050, 1.1, 1.16))
    kaynak(48, 'Scientific American; Science Buddies', 'evde yapılan "soğuk mu, sıcak mı?" deneyi')
    plan(49, TEMAS, yak(PARMAK, 1.4, 1.55, 0))
    plan(50, TEMAS, yak(PARMAK, 1.55, 1.75, 0), [], [vurgu(50, (PARMAK[0] - 360, PARMAK[1] - 120, PARMAK[0] + 360, PARMAK[1] + 140), (255, 214, 64))], karart=.1)
    plan(51, KASE, yak(KASE_S, 1.4, 1.55, -150), [], [et(51, (KASE_S[0], KASE_S[1] - 300), 'soğuğa alışmış el: "sıcak"')])
    plan(52, KASE, yak(KASE_K, 1.4, 1.55, -150), [], [et(52, (KASE_K[0], KASE_K[1] - 300), 'sıcağa alışmış el: "soğuk"')])
    plan(53, TEMAS, gen(1440, 900, 1.0, 1.08))
    kartlar.append((c[53] + .3, c[54] - .08, 'derin farkı söyler', 'sayıyı değil', .10))
    plan(54, DENIZ, gen(1440, 1000, 1.05, 1.12), [emre('titre', x=1700, h=880, hareket='titre')])
    plan(55, DENIZ, gen(1440, 1000, 1.12, 1.2), [emre('serin', x=1700, h=880)])
    plan(56, KASE, gen(1440, 1050, 1.1, 1.15), [emre('kasin', x=1440, h=950)])
    plan(57, KASE, gen(1440, 1050, 1.15, 1.22), [emre('kasin', x=1440, h=950)])
    onem(56, '"su soğuk mu?" elinin az önce nerede olduğuna bağlı')
    plan(58, ODA, gen(1440, 960, 1.0, 1.08), karart=.15)
    plan(59, ODA, yak(FAN, 1.3, 1.5, 0), karart=.1)

    # ---------------------------------------------------------------- 4. VANTİLATÖR (60-76)
    baslik(60, '4. Vantilatörlü mü, vantilatörsüz mü?', 'odayı mı soğutuyor, seni mi?')
    plan(60, ODA, gen(1440, 960, 1.0, 1.06), [], [ruzgar(60, (FAN[0] + 250, FAN[1]))])
    plan(61, ODA, gen(1440, 960, 1.06, 1.12), [], [et(61, (ODA_TERM[0], ODA_TERM[1] - 230), '28 °C'), ruzgar(61, (FAN[0] + 250, FAN[1]))])
    plan(62, ODA, yak(ODA_TERM, 1.7, 1.9, 0), [], [vurgu(62, (ODA_TERM[0] - 160, ODA_TERM[1] - 200, ODA_TERM[0] + 160, ODA_TERM[1] + 200))])
    kartlar.append((c[62] + .3, c[63] - .08, 'iki oda, aynı derece', 'vantilatör havayı soğutmaz', .10))
    plan(63, ODA, yak(FAN, 1.5, 1.7, 0), [], [et(63, (FAN[0], FAN[1] + 350), 'motor: biraz ısı'), buhar(63, [(FAN[0], FAN[1] + 200)], (255, 200, 150))])
    plan(64, ODA, gen(1600, 1000, 1.15, 1.25), [emre('serin', x=FAN[0] + 650, h=880)], [ruzgar(64, (FAN[0] + 300, FAN[1])), ruzgar(64, (FAN[0] + 450, FAN[1] + 200))])
    plan(65, CILT, gen(1440, 1000, 1.0, 1.08))
    plan(66, CILT, gen(1440, HAVA_KAT, 1.1, 1.25), [], [vurgu(66, (500, HAVA_KAT - 110, 2380, DERI_YUZ + 20), SICAK)])
    kartlar.append((c[66] + .3, c[67] - .08, 'ılık hava katmanı', 'battaniye gibi', .10))
    plan(67, CILT, gen(1440, HAVA_KAT, 1.1, 1.18), [], [akis(67, [(200, HAVA_KAT - 40), (2700, HAVA_KAT - 40)], SOGUK, .9, 8),
                                                         ok(67, (300, HAVA_KAT - 260), (1100, HAVA_KAT - 260), 'yeni hava', SOGUK)])
    plan(68, CILT, gen(1440, 1050, 1.05, 1.15), [], [buhar(68, [(800, DERI_YUZ), (1440, DERI_YUZ), (2100, DERI_YUZ)])])
    plan(69, ODA, gen(1600, 1000, 1.2, 1.28), [emre('serin', x=FAN[0] + 650, h=880)], [ruzgar(69, (FAN[0] + 300, FAN[1]))])
    kartlar.append((c[69] + .3, c[70] - .08, 'havayı değil, seni soğutur', 'serinlik cildinde', .10))
    plan(70, ODA, gen(1440, 960, 1.0, 1.06), [], [ruzgar(70, (FAN[0] + 250, FAN[1]))])
    kaynak(70, 'ABD Enerji Bakanlığı, Energy Saver', 'odadan çıkarken vantilatörü kapat')
    plan(71, ODA, yak(FAN, 1.2, 1.35, 0), [], [ruzgar(71, (FAN[0] + 250, FAN[1])), et(71, (FAN[0], FAN[1] - 380), 'kimse yok', d=.6)], karart=.25)
    plan(72, ODA, gen(1440, 960, 1.05, 1.1), [emre('serin', x=FAN[0] + 650, h=880)])
    kaynak(72, 'klimayla: termostat ~2 °C yukarı', 'aynı rahatlık (ABD Enerji Bakanlığı: 4 °F)')
    plan(73, ODA, gen(1600, 1000, 1.15, 1.2), [emre('serin', x=FAN[0] + 650, h=880)])
    plan(74, ODA, gen(1600, 1000, 1.2, 1.28), [emre('serin', x=FAN[0] + 650, h=880)])
    onem(73, 'hissettiğin serinlik odanın değil, cildinin hikâyesi')
    plan(75, SOKAK, gen(1440, 960, 1.0, 1.1), [], [ruzgar(75, (1000, 800)), ruzgar(75, (1900, 1100))])
    plan(76, ANT, gen(1440, 960, 1.0, 1.1), [], [ruzgar(76, (1200, 900)), ruzgar(76, (2100, 700))], karart=.1)

    # ---------------------------------------------------------------- 5. RÜZGÂR (77-92)
    baslik(77, '5. Rüzgârlı mı, rüzgârsız mı?', 'hissedilen sıcaklığın sırrı')
    plan(77, SOKAK, gen(1440, 960, 1.0, 1.06), [], [ruzgar(77, (1000, 900))])
    plan(78, SOKAK, gen(1500, 1000, 1.1, 1.18), [emre('titre', x=1500, h=900, hareket='titre')],
         [et(78, (1100, 700), 'sıcaklık'), et(78, (1900, 700), 'hissedilen', d=1.0), ruzgar(78, (1100, 1100))])
    plan(79, ANT, gen(1440, 960, 1.0, 1.08), [], [ruzgar(79, (1300, 900))])
    plan(80, ANT, gen(1440, 960, 1.08, 1.15), [], [ruzgar(80, (1300, 900)), ruzgar(80, (2000, 1200))])
    kaynak(80, 'Siple ve Passel, Antarktika (~1940)', 'Little America III; sonuçlar 1945')
    plan(81, ANT, yak(SILINDIR, 1.6, 1.8, 0), [], [vurgu(81, (SILINDIR[0] - 140, SILINDIR[1] - 200, SILINDIR[0] + 140, SILINDIR[1] + 200), SOGUK),
                                                  ruzgar(81, (SILINDIR[0] - 300, SILINDIR[1]))])
    plan(82, ANT, yak(SILINDIR, 1.8, 2.0, 0), [], [et(82, (SILINDIR[0], SILINDIR[1] - 330), 'rüzgâr ↑ = donma hızlı'), ruzgar(82, (SILINDIR[0] - 300, SILINDIR[1]))])
    plan(83, ANT, yak(ANEMO, 1.5, 1.7, 0), [], [ruzgar(83, (ANEMO[0] + 300, ANEMO[1] + 200))])
    plan(84, ANT, gen(1440, 960, 1.05, 1.12), [], [ruzgar(84, (1300, 900))])
    kartlar.append((c[84] + .3, c[85] - .08, '1945', 'Siple ve Passel sonuçları yayımladı', .10))
    plan(85, ANT, gen(1440, 960, 1.12, 1.2), [], [ruzgar(85, (1600, 1000))])
    kartlar.append((c[85] + .3, c[86] - .08, 'ilk rüzgâr soğutması formülü', 'rüzgâr + sıcaklık = ısı kaybı', .10))
    plan(86, CILT, gen(1440, HAVA_KAT, 1.05, 1.15), [], [akis(86, [(200, HAVA_KAT - 40), (2700, HAVA_KAT - 40)], SOGUK, 1.3, 10),
                                                          buhar(86, [(900, DERI_YUZ), (1800, DERI_YUZ)])])
    plan(87, SOKAK, gen(1500, 1000, 1.15, 1.22), [emre('titre', x=1500, h=900, hareket='titre')], [ruzgar(87, (1100, 1100))])
    plan(88, SOKAK, gen(1440, 960, 1.05, 1.12), [], [ruzgar(88, (1300, 900))])
    kaynak(88, 'Kanada Ansiklopedisi; Byrd Kutup Merkezi', 'rüzgâr, cildin ısısını ve nemini götürür')
    plan(89, SOKAK, gen(1500, 1000, 1.15, 1.2), [emre('titre', x=1500, h=900)])
    plan(90, SOKAK, gen(1500, 1000, 1.2, 1.28), [emre('titre', x=1500, h=900)])
    onem(89, 'tehlike sayıda değil, ısının kaçış hızında')
    plan(91, IZGARA, gen(1440, 1050, 1.0, 1.1), karart=.15)
    plan(92, IZGARA, yak(((TURUNCU[0] + MAVI[0]) / 2, TURUNCU[1]), 1.4, 1.6, -100), karart=.1)

    # ---------------------------------------------------------------- 6. TERMAL IZGARA (93-106)
    baslik(93, '6. Ilık + serin = ?', 'termal ızgara')
    plan(93, IZGARA, gen(1440, 1050, 1.0, 1.06))
    plan(94, IZGARA, yak(TURUNCU, 1.7, 1.9, -150), [], [et(94, (TURUNCU[0], TURUNCU[1] - 260), '40 °C'), vurgu(94, (TURUNCU[0] - 90, TURUNCU[1] - 120, TURUNCU[0] + 90, TURUNCU[1] + 60), SICAK)])
    plan(95, IZGARA, yak(MAVI, 1.7, 1.9, -150), [], [et(95, (MAVI[0], MAVI[1] - 260), '20 °C'), vurgu(95, (MAVI[0] - 90, MAVI[1] - 120, MAVI[0] + 90, MAVI[1] + 60), SOGUK)])
    plan(96, IZGARA, gen(1440, 1050, 1.1, 1.18), [emre('uzanir', x=TURUNCU[0] - 500, h=950)], [et(96, (TURUNCU[0], TURUNCU[1] - 260), 'ılık'), et(96, (MAVI[0], MAVI[1] - 260), 'serin', d=1.0)])
    plan(97, IZGARA, gen(1440, 1050, 1.18, 1.25), [emre('uzanir', x=TURUNCU[0] - 450, h=950)])
    yn = WL(98, 'yanıyormuş') - .05
    plan(98, IZGARA, gen(1350, 1050, 1.25, 1.35), [emre([(0, 'uzanir'), (yn, 'yandi')], x=TURUNCU[0] - 450, h=950, hareket=[(0, 'nefes'), (yn, 'titre')])],
         [lambda o, t, cam: ef_patlama(o, t, yn, ((TURUNCU[0] + MAVI[0]) / 2, TURUNCU[1] - 60), 90, cam)])
    sars.append((yn, 24)); cues.append({'t': round(yn, 3), 'type': 'boom'})
    plan(99, IZGARA, gen(1440, 1050, 1.05, 1.12), [emre('yandi', x=TURUNCU[0] - 450, h=950)])
    kaynak(99, 'termal ızgara yanılsaması', 'ilk kez 1896, İsveçli hekim Thunberg')
    plan(100, SINIR, gen(1440, 960, 1.0, 1.08))
    kaynak(100, 'Craig ve Bushnell, 1994, Science', 'sinir kayıtlarıyla açıklama')
    plan(101, SINIR, gen(1440, 960, 1.08, 1.14), [], [et(101, (1100, 760), 'serinlik', size=56), et(101, (1100, 1160), 'acı', d=1.0, size=56)])
    plan(102, SINIR, gen(1440, 960, 1.1, 1.2), [], [akis(102, [SINIR_EL, (1440, 900), SINIR_BEYIN], SOGUK, .7, 8)])
    plan(103, SINIR, gen(1440, 960, 1.15, 1.25), [], [akis(103, [SINIR_EL, (1440, 1000), SINIR_BEYIN], SICAK, .9, 9)], karart=.05)
    plan(104, IZGARA, gen(1350, 1050, 1.2, 1.3), [emre('yandi', x=TURUNCU[0] - 450, h=950)], [et(104, (TURUNCU[0] - 450, 650), 'yanık?')])
    plan(105, SINIR, gen(1440, 960, 1.05, 1.1))
    plan(106, SINIR, gen(1440, 960, 1.1, 1.18))
    onem(105, 'yanma hissi sinyallerin dengesinden de gelir')

    # ---------------------------------------------------------------- KAPANIŞ (107-113)
    cues.append({'t': round(c[107], 3), 'type': 'whoosh'})
    plan(107, DURAK, gen(1440, 1000, 1.0, 1.06), [emre('dur', x=1440)])
    plan(108, DURAK, yak((ex_m - 150, 1250), 1.5, 1.65), [emre('uzanir', x=ex_m)])
    plan(109, TEMAS, gen(1440, 900, 1.0, 1.08), [], [akis(109, [(PARMAK[0] - 260, PARMAK[1] + 120), (CELIK[0], CELIK[1] - 200), (CELIK[0], CELIK[1] + 250)], SICAK, 1.4, 9)])
    m = [WL(110, w) - .05 for w in ('saunadaki', 'kasedeki', 'vantilatör', 'rüzgâr', 'ızgara')] + [c[111]]
    for bg, a, b in zip([SAUNA, KASE, ODA, SOKAK, IZGARA], [c[110]] + m[1:5], m[1:]):
        P.append(Plan(a, b, bg, [(a, 1440, 1000, 1.15), (b, 1440, 1000, 1.25)]))
        cues.append({'t': round(a, 3), 'type': 'whoosh'})
    plan(111, TEMAS, gen(1440, 900, 1.05, 1.15))
    plan(112, DURAK, gen(1440, 1050, 1.1, 1.2), [emre('kasin', x=1440)])
    plan(113, DURAK, lambda a, b: [(a, 1180, 1080, 1.4), (b, 1180, 1060, 1.25)],
         [emre('uzanir', x=ex_m)])

    P.sort(key=lambda p: p.t0)
    cues = sorted({round(q['t'], 2): q for q in cues if q['t'] > .5}.values(), key=lambda q: q['t'])
    return {
        'aspect': ASPECT,
        'planlar': P,
        'sure': son,
        'kapak': {'dev': 'metal', 'alt': 'tahtadan soğuk değil', 'until': 1.9, 'y': .10},
        'sarsinti': sars,
        'kartlar': kartlar,
        'altyazi_y': .86,
        'cues': cues,
    }
