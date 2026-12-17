# Marmaray denizin altına nasıl yapıldı? (17 Aralık 2026, 12:00) : çizgi stili, kalıp B (mühendislik).
# OpenAI görsel kredisi bittiği için yeni ChatGPT görseli yok. Mekânlar: deniz-kesit-dikey (deniz kesiti), ayna-lavabo (tıpa
# benzetmesi), kuru-havuz (Tuzla kuru havuzu, kodla: arkaplan_ciz.py). Tüpler, hendek, römorkörler, tren, su ve basınç okları
# bu dosyada kodla canlandırılır. Kadro: emre (saskin).
import math
import numpy as np, cv2
from motor import Karakter as K, Plan, ef_ok, ef_vurgu, _fade, ease, keyed
from yardimci import ef_etiket

DENIZ, HAVUZ, LAVABO = 'deniz-kesit-dikey.png', 'kuru-havuz.png', 'ayna-lavabo.png'
KOYU, KIRMIZI, MAVI, SARI, YESIL = (30, 22, 44), (226, 62, 52), (40, 120, 220), (255, 214, 64), (46, 160, 92)
BETON, BETON2, CAMUR, CAMUR2 = (178, 176, 170), (140, 138, 134), (126, 92, 62), (104, 74, 50)
SU = (30, 96, 150)
YUZEY = 400                      # deniz yüzü (dünya y)
DIP = 1120                       # deniz dibi (çamur üstü)
HB = 1250                        # hendekteki tüpün alt çizgisi
TL, TH = 116, 84                 # tüp boyu ve yüksekliği (deniz planlarında)
XS = [2 + i * TL for i in range(11)]   # 11 parçanın sol uçları (1280 genişliğe)


def _sc(cam):
    q = cam(np.array([[0, 0], [100, 0]], np.float32)); return (q[1, 0] - q[0, 0]) / 100


def poly(o, pts, renk, cam, A=255, cizgi=True, kalin=5):
    q = cam(np.array(pts, np.float32)).astype(np.int32)
    cv2.fillPoly(o, [q], renk + (A,), cv2.LINE_AA)
    if cizgi: cv2.polylines(o, [q], True, KOYU + (A,), max(2, int(kalin * _sc(cam))), cv2.LINE_AA)


def kutu(o, x0, y0, x1, y1, renk, cam, A=255, cizgi=True, kalin=5):
    poly(o, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], renk, cam, A, cizgi, kalin)


def tup(o, cam, x, y, L=TL, H=TH, A=255, kapak=True, tren=None, no=None, conta=True):
    """Yandan beton tüp parçası (x sol uç, y alt çizgi). İçinde iki demiryolu gözü; uçlarda geçici çelik kapak."""
    kutu(o, x, y - H, x + L, y, BETON, cam, A)
    kutu(o, x + L * .06, y - H * .78, x + L * .94, y - H * .2, (96, 92, 90), cam, A, True, 3)
    cv2.line(o, *[tuple(p) for p in cam(np.array([(x + L * .06, y - H * .49), (x + L * .94, y - H * .49)], np.float32)).astype(int)],
             BETON + (A,), max(2, int(6 * _sc(cam))), cv2.LINE_AA)
    if kapak:
        kutu(o, x, y - H, x + L * .05, y, (220, 120, 60), cam, A, True, 3)
        kutu(o, x + L * .95, y - H, x + L, y, (220, 120, 60), cam, A, True, 3)
    if conta: kutu(o, x - L * .012, y - H * .9, x + L * .012, y - H * .1, (20, 20, 24), cam, A, False)
    if tren is not None:      # tren: alt gözde kayan kırmızı-beyaz vagonlar (u: 0-1 tüp boyunca)
        pass
    if no is not None:
        q = cam(np.array([(x + L / 2, y - H / 2)], np.float32))[0]
        from motor import etiket_img, over_paste
        over_paste(o, etiket_img(str(no), int(40 * _sc(cam)), (255, 255, 255)), q[0], q[1], A / 255)


def tren(o, cam, xb, y, A=255, H=TH):
    """Alt gözde tren (xb: trenin ön ucu, dünya x). Tüp içinde kalan kısım kırpılmaz; tüplerin önünde çizilir."""
    n, vl = 4, 70
    for i in range(n):
        x1 = xb - i * (vl + 6); x0 = x1 - vl
        if x1 < -20 or x0 > 1300: continue
        kutu(o, x0, y - H * .47, x1, y - H * .24, (236, 236, 236), cam, A, True, 3)
        kutu(o, x0, y - H * .36, x1, y - H * .31, KIRMIZI, cam, A, False)
        for k in range(3):
            wx = x0 + 8 + k * 21
            kutu(o, wx, y - H * .44, wx + 13, y - H * .39, (90, 170, 220), cam, A, False)


def dip(o, cam, hendek=1.0, A=255):
    """Deniz dibi: kalın çamur tabakası ve boydan boya kazılmış hendek (hendek: 0-1 derinlik)."""
    hy = DIP + (HB + 14 - DIP) * hendek
    poly(o, [(-50, DIP), (1330, DIP), (1330, 1960), (-50, 1960)], CAMUR, cam, A)
    if hendek > 0:
        poly(o, [(-50, DIP + 4), (1330, DIP + 4), (1330, hy), (-50, hy)], SU, cam, A, False)
        kutu(o, -50, hy, 1330, hy + 12, (200, 190, 150), cam, A, False)   # çakıl yatak
    for (x, y) in [(90, 1850), (330, 1900), (610, 1870), (880, 1915), (1150, 1860)]:
        q = cam(np.array([(x, y)], np.float32))[0].astype(int)
        cv2.ellipse(o, tuple(q), (int(26 * _sc(cam)), int(12 * _sc(cam))), 0, 0, 360, CAMUR2 + (A,), -1, cv2.LINE_AA)


def zincir(o, t, cam, n=11, tren_x=None, nolu=False):
    dip(o, cam, 1.0)
    for i in range(n): tup(o, cam, XS[i], HB, no=(i + 1) if nolu else None, kapak=False)
    if tren_x is not None: tren(o, cam, tren_x, HB)


def ef_zincir(o, t, cam, t0, hiz=170, nolu_t=None):
    zincir(o, t, cam, tren_x=-60 + (t - t0) * hiz, nolu=nolu_t is not None and t >= nolu_t)


def romorkor(o, cam, x, y, A=255, flip=False):
    s = -1 if flip else 1
    poly(o, [(x - 60, y - 30), (x + 60, y - 30), (x + 45, y + 8), (x - 50, y + 8)], KIRMIZI, cam, A)
    kutu(o, x - 30, y - 70, x + 20, y - 30, (240, 240, 236), cam, A)
    kutu(o, x - 8, y - 100, x + 6, y - 70, KOYU, cam, A, False)


def ef_ok_ekran(o, t, t0, t1, p0, p1, cam, renk=MAVI, kalin=14):
    ef_ok(o, t, t0, t1, p0, p1, cam=cam, renk=renk, kalin=kalin)


def kur(s):
    W = s.W
    L = [ln['start'] for ln in s.lines]
    son = s.dur + .45
    c = [0.0] + [l - .05 for l in L[1:]] + [son]
    P = []
    t0 = 0.0
    KANCA = [(0, 640, 1170, 2.6), (.7, 640, 1180, 2.2), (c[1], 610, 1180, 2.1)]
    # 0) KANCA: deniz dibindeki beton tüp, içinden tren geçiyor (tek büyük nesne).
    P.append(Plan(c[0], c[1], DENIZ, KANCA,
        efektler=[lambda o, t, cam: ef_zincir(o, t, cam, -3.0, hiz=190),
                  lambda o, t, cam: ef_etiket(o, t, W('kazılmadı') - .1, c[1] + .1, (640, 1060), 'deniz altı', cam, KOYU, 46)]))
    # 1) Tuzla'da kuru havuzda parça parça döküldü.
    t_pr = W('parça')
    P.append(Plan(c[1], c[2], HAVUZ, [(c[1], 540, 1080, 1.05), (c[2], 540, 1120, 1.15)],
        efektler=[lambda o, t, cam: [tup(o, cam, 150 + i * 400, 1450, L=380, H=220, kapak=False, conta=False,
                                         A=int(255 * min(1, max(0, (t - (t_pr - .3 + i * .35)) / .25)))) for i in range(2)
                                     if t > t_pr - .3 + i * .35],
                  lambda o, t, cam: ef_etiket(o, t, W('Tuzla\'da') - .1, c[2] + .1, (540, 960), 'Tuzla: kuru havuz', cam, KOYU, 54)]))
    # 2) Futbol sahasından uzun, 18 bin ton: tüpün yanında saha ölçeği.
    t_fs = W('futbol') - .1
    def saha(o, t, cam):
        a = _fade(t, t_fs, c[3] + .1, .2)
        if a <= 0: return
        A = int(255 * a)
        kutu(o, 150, 1360, 930, 1430, (90, 170, 90), cam, A)
        q = cam(np.array([(540, 1360), (540, 1430)], np.float32)).astype(int)
        cv2.line(o, tuple(q[0]), tuple(q[1]), (255, 255, 255, A), 4, cv2.LINE_AA)
    P.append(Plan(c[2], c[3], HAVUZ, [(c[2], 540, 1180, 1.3), (c[3], 540, 1190, 1.4)],
        efektler=[lambda o, t, cam: tup(o, cam, 120, 1450, L=840, H=220, kapak=False, conta=False)]))
    # 3) Uçları kapatılınca içi hava dolu kaldı, dev beton yüzdü: Emre üstünde şaşkın.
    t_kap = W('kapatılınca') - .1
    def yuzen(o, t, cam):
        b = math.sin(t * 2.2) * 6
        y = YUZEY + 46 + b
        tup(o, cam, 300, y, L=680, H=150, kapak=t > t_kap, conta=False)
    P.append(Plan(c[3], c[4], DENIZ, [(c[3], 640, 380, 1.5), (c[4], 640, 400, 1.6)],
        karakterler=[K('emre', 'saskin', 640, YUZEY - 104, 300, hareket='nefes')],
        efektler=[yuzen,
                  lambda o, t, cam: ef_etiket(o, t, W('hava') - .1, c[4] + .1, (640, 560), 'içi hava dolu: yüzüyor', cam, KOYU, 46)]))
    # 4) Römorkörler parçaları Boğaz'a çekti.
    def cekis(o, t, cam):
        u = ease((t - c[4]) / max(c[5] - c[4], .1))
        x = 420 - 260 * u
        b = math.sin(t * 2.2) * 5
        tup(o, cam, x, YUZEY + 46 + b, L=560, H=130, conta=False)
        for (bx, by) in [(x - 130, YUZEY + 8), (x - 90, YUZEY + 60)]:
            q = cam(np.array([(bx + 40, by - 20), (x, YUZEY - 20 + b)], np.float32)).astype(int)
            cv2.line(o, tuple(q[0]), tuple(q[1]), KOYU + (255,), 4, cv2.LINE_AA)
            romorkor(o, cam, bx, by + b * .5)
    P.append(Plan(c[4], c[5], DENIZ, [(c[4], 560, 400, 1.5), (c[5], 420, 400, 1.5)],
        efektler=[cekis, lambda o, t, cam: ef_etiket(o, t, W('Boğaz\'a') - .1, c[5] + .1, (420, 640), 'Boğaz\'a', cam, KOYU, 50)]))
    # 5) Deniz dibinde önceden hendek kazılmıştı: hendek derinleşir.
    t_h0 = W('hendek') - .3
    P.append(Plan(c[5], c[6], DENIZ, [(c[5], 640, 1150, 1.9), (c[6], 640, 1180, 2.1)],
        efektler=[lambda o, t, cam: dip(o, cam, ease((t - t_h0) / 1.0) if t > t_h0 else 0),
                  lambda o, t, cam: ef_etiket(o, t, W('hendek') + .2, c[6] + .1, (640, 1030), 'hendek', cam, KOYU, 50)]))
    # 6) İçine su dolduruldu, ağırlaşan tüp hendeğe indi.
    t_su, t_in = W('su') - .1, W('ağırlaşan') - .1
    def batis(o, t, cam):
        dip(o, cam, 1.0)
        for i in range(5): tup(o, cam, XS[i], HB, kapak=False)
        u = ease((t - t_in) / max(c[7] - t_in - .2, .5)) if t > t_in else 0
        y = YUZEY + 46 + (HB - YUZEY - 46) * u
        tup(o, cam, XS[5], y)
        if t > t_su:
            lv = min(1, (t - t_su) / 1.0)        # su seviyesi tüpün içinde
            kutu(o, XS[5] + 8, y - TH * .2 - TH * .5 * lv, XS[5] + TL - 8, y - TH * .2, (60, 140, 220), cam, 200, False)
    P.append(Plan(c[6], c[7], DENIZ, [(c[6], 640, 560, 1.9), (t_in, 640, 560, 1.9), (c[7], 640, 1120, 1.9)],
        efektler=[batis,
                  lambda o, t, cam: ef_ok(o, t, t_su, t_in + .3, (XS[5] + TL / 2, 300), (XS[5] + TL / 2, 400), cam=cam, renk=(90, 190, 255), kalin=14),
                  lambda o, t, cam: ef_etiket(o, t, t_su, c[7] + .1, (640, 330 if t < t_in + .3 else 1000), 'içine su: ağırlaşır', cam, MAVI, 46)]))
    # 7) En derin yeri 60 metre aşağıda: yüzeyden tüpe ölçü oku.
    P.append(Plan(c[7], c[8], DENIZ, [(c[7], 640, 900, 1.0), (c[8], 640, 920, 1.05)],
        efektler=[lambda o, t, cam: zincir(o, t, cam, n=6),
                  lambda o, t, cam: ef_ok(o, t, W('derin') - .1, c[8] + .1, (1000, YUZEY + 10), (1000, HB - TH), cam=cam, renk=SARI, kalin=16),
                  lambda o, t, cam: ef_etiket(o, t, W('60') - .05, c[8] + .1, (1000, 800), 'yaklaşık 60 m', cam, KOYU, 56)]))
    # 8) Peki parçalar birbirine nasıl yapıştı? İki uç arasında boşluk.
    def ek_yeri(o, t, cam, kapanma=0.0, su_bos=0.0):
        dip(o, cam, 1.0)
        tup(o, cam, 300, HB, L=320, H=TH * 2.2)
        gx = 620 + 40 * (1 - kapanma)
        tup(o, cam, gx, HB, L=320, H=TH * 2.2)
        if su_bos < 1:   # iki kapak arasındaki su
            h = TH * 2.2 * .8 * (1 - su_bos)
            kutu(o, 620, HB - TH * 2.2 * .9 + (TH * 2.2 * .8 - h), gx + 2, HB - TH * 2.2 * .1, (70, 150, 225), cam, 230, False)
    P.append(Plan(c[8], c[9], DENIZ, [(c[8], 620, 1130, 2.1), (c[9], 620, 1140, 2.3)],
        efektler=[lambda o, t, cam: ek_yeri(o, t, cam),
                  lambda o, t, cam: ef_vurgu(o, t, W('nasıl') - .1, c[9] + .1, (590, HB - TH * 2.4, 700, HB + 10), cam=cam),
                  lambda o, t, cam: ef_etiket(o, t, W('yapıştı') - .1, c[9] + .1, (640, 990), '?', cam, KIRMIZI, 64)]))
    # 9) Aradaki su boşaltıldı, deniz basıncı tüpü öncekine bastırdı.
    t_bos, t_bas = W('boşaltıldı') - .2, W('basıncı') - .1
    P.append(Plan(c[9], c[10], DENIZ, [(c[9], 640, 1130, 2.2), (c[10], 660, 1140, 2.0)],
        efektler=[lambda o, t, cam: ek_yeri(o, t, cam, kapanma=ease((t - t_bas) / .8) if t > t_bas else 0,
                                            su_bos=min(1, max(0, (t - t_bos) / .9))),
                  lambda o, t, cam: [ef_ok(o, t, t_bas, c[10] + .1, (1020, HB - TH * (.5 + k * .6)), (960, HB - TH * (.5 + k * .6)), cam=cam, renk=MAVI, kalin=12) for k in range(3)],
                  lambda o, t, cam: ef_etiket(o, t, t_bos, t_bas, (640, 1000), 'su dışarı', cam, MAVI, 46),
                  lambda o, t, cam: ef_etiket(o, t, t_bas, c[10] + .1, (760, 1000), 'deniz basıncı', cam, KOYU, 50)]))
    # 10) Tıpkı lavabo tıpası: suyun ağırlığı tıpayı yerine oturtur.
    def lavabo(o, t, cam):
        u = min(1, max(0, (t - c[10]) / .8))
        q = cam(np.array([(631, 1008)], np.float32))[0].astype(int); k = _sc(cam)
        cv2.ellipse(o, tuple(q), (int(150 * k * (.6 + .4 * u)), int(26 * k * (.6 + .4 * u))), 0, 0, 360, (110, 180, 235, 190), -1, cv2.LINE_AA)
        kutu(o, 612, 1016, 650, 1026, (40, 40, 46), cam)                         # tıpa
    P.append(Plan(c[10], c[11], LAVABO, [(c[10], 630, 1010, 2.2), (c[11], 630, 1010, 2.5)],
        efektler=[lavabo,
                  lambda o, t, cam: ef_ok(o, t, W('ağırlığının') - .1, c[11] + .1, (631, 900), (631, 1000), cam=cam, renk=MAVI, kalin=12),
                  lambda o, t, cam: ef_etiket(o, t, W('tıpasını') - .1, c[11] + .1, (631, 870), 'suyun ağırlığı', cam, KOYU, 40)]))
    # 11) Döngü: kanca kadrajına dönüş; 11 parça numaralanır, tren yine geçer.
    P.append(Plan(c[11], son, DENIZ, [(c[11], 640, 900, 1.0), (c[11] + 1.2, 640, 1170, 2.6), (son, 640, 1170, 2.6)],
        efektler=[lambda o, t, cam: ef_zincir(o, t, cam, c[11] - .2, hiz=420, nolu_t=c[11]),
                  ]))

    cues = [{'t': round(t, 3), 'type': 'whoosh'} for t in c[1:12]]
    return {
        'planlar': P,
        'sure': son,
        'kapak': {'ust': 'denizin altındaki', 'dev': 'marmaray', 'alt': 'hiç kazılmadı', 'until': 1.5, 'y': .17},
        'sarsinti': [(t_bas + .7, 10)],
        'kartlar': [(c[2] + .1, c[3] - .05, 'Çoğu parça 135 m', 'futbol sahasından uzun, ~18 bin ton', .45)],
        'altyazi_y': .71,
        'cues': cues,
    }
