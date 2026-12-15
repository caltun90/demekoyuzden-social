"""Uzun video kapağı (1280x720), rakip analizine göre (uzun/README.md "POPÜLERLİK MANTIĞI").

Videonun karesinden DEĞİL, kapak için ayrıca çizilmiş tek odaklı bir görselden yapılır:
  python3 cizgi/kapak_uzun.py --bg arkaplan/<kapak-gorseli>.png --yazi "8 METRE" --out kapak.jpg \
      [--yazi2 "NASIL TUTUYOR?"] [--karakter karakter/emre/saskin.png --kx 0.80 --kboy 0.95] \
      [--daire 0.62,0.55,0.10] [--ok 0.45,0.30,0.60,0.50] [--odak 0.5,0.5] [--zoom 1.0]
Koordinatlar 0-1 arası (kapak genişliği/yüksekliği oranı). Yazı: büyük harf, sarı dolgu, kalın siyah kontur, üst kısım.
"""
import argparse, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

KOK = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(KOK, 'font', 'Anton-Regular.ttf')
W, H = 1280, 720
SARI, KIRMIZI, BEYAZ = (255, 214, 0), (235, 40, 40), (255, 255, 255)


def tr_upper(s):
    return s.replace('i', 'İ').replace('ı', 'I').upper()


def arka(path, odak, zoom):
    im = Image.open(path).convert('RGB')
    s = max(W / im.width, H / im.height) * zoom
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    cx, cy = odak[0] * im.width, odak[1] * im.height
    x0 = min(max(0, round(cx - W / 2)), im.width - W)
    y0 = min(max(0, round(cy - H / 2)), im.height - H)
    im = im.crop((x0, y0, x0 + W, y0 + H))
    im = ImageEnhance.Color(im).enhance(1.25)
    return ImageEnhance.Contrast(im).enhance(1.08)


def yazi_kutu(d, metin, boy, renk, y, kenar=0.04, sag_sinir=1.0):
    font = ImageFont.truetype(FONT, boy)
    maxw = W * (sag_sinir - kenar) - W * kenar
    while d.textlength(metin, font=font) > maxw and boy > 40:
        boy -= 4; font = ImageFont.truetype(FONT, boy)
    x = W * kenar
    st = max(6, boy // 11)
    d.text((x + st * .6, y + st * .9), metin, font=font, fill=(0, 0, 0), stroke_width=st, stroke_fill=(0, 0, 0))
    d.text((x, y), metin, font=font, fill=renk, stroke_width=st, stroke_fill=(0, 0, 0))
    return y + font.getbbox(metin)[3] + st


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--bg', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--yazi', required=True); ap.add_argument('--yazi2', default='')
    ap.add_argument('--karakter'); ap.add_argument('--kx', type=float, default=.82); ap.add_argument('--kboy', type=float, default=.95)
    ap.add_argument('--daire'); ap.add_argument('--ok'); ap.add_argument('--odak', default='0.5,0.5'); ap.add_argument('--zoom', type=float, default=1.0)
    a = ap.parse_args()
    im = arka(a.bg, [float(v) for v in a.odak.split(',')], a.zoom)
    sag = 1.0
    if a.karakter:
        k = Image.open(a.karakter).convert('RGBA'); k = k.crop(k.getbbox())
        h = round(H * a.kboy); k = k.resize((round(k.width * h / k.height), h), Image.LANCZOS)
        x = round(W * a.kx - k.width / 2); y = H - h + round(h * .12)
        gol = Image.new('RGBA', k.size, (0, 0, 0, 0)); gol.putalpha(k.split()[3].filter(ImageFilter.GaussianBlur(14)).point(lambda v: v * .55))
        im.paste((0, 0, 0), (x + 10, y + 10), gol); im.paste(k, (x, y), k)
        sag = max(.55, (x - 10) / W)
    d = ImageDraw.Draw(im)
    if a.daire:
        cx, cy, r = [float(v) for v in a.daire.split(',')]
        for w, c in ((22, (0, 0, 0)), (12, KIRMIZI)):
            d.ellipse((W * cx - W * r, H * cy - W * r, W * cx + W * r, H * cy + W * r), outline=c, width=w)
    if a.ok:
        x0, y0, x1, y1 = [float(v) for v in a.ok.split(',')]
        p0, p1 = (W * x0, H * y0), (W * x1, H * y1)
        import math
        ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0]); L = 46
        uc = [p1, (p1[0] - L * math.cos(ang - .5), p1[1] - L * math.sin(ang - .5)), (p1[0] - L * math.cos(ang + .5), p1[1] - L * math.sin(ang + .5))]
        d.line([p0, p1], fill=(0, 0, 0), width=26); d.polygon(uc, fill=(0, 0, 0), outline=(0, 0, 0), width=10)
        d.line([p0, p1], fill=KIRMIZI, width=14); d.polygon(uc, fill=KIRMIZI)
    y = yazi_kutu(d, tr_upper(a.yazi), 190, SARI, H * .03, sag_sinir=sag)
    if a.yazi2:
        yazi_kutu(d, tr_upper(a.yazi2), 110, BEYAZ, y + 6, sag_sinir=sag)
    im.save(a.out, quality=92)
    im.resize((320, 180), Image.LANCZOS).save(os.path.splitext(a.out)[0] + '-telefon.jpg', quality=85)
    print(a.out)


if __name__ == '__main__':
    main()
