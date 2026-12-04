"""Bir poz PNG'sinin yuzune koordinat izgarasi cizer; Read ile acip agiz/goz/burun noktalarini karakter.json'a yazmak icin.
Kullanim: python3 cizgi/isaretle.py karakter/teyze/dur.png 330 180 680 500 [/tmp/izgara.png]
(kutu: x0 y0 x1 y1, orijinal piksel). Cikti 2 kat buyutulmustur: gercek x = x0 + ekran_x / 2."""
import sys
from PIL import Image, ImageDraw, ImageFont
f, x0, y0, x1, y1 = sys.argv[1], *map(int, sys.argv[2:6])
out = sys.argv[6] if len(sys.argv) > 6 else '/tmp/izgara.png'
F = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf', 14)
im = Image.open(f).convert('RGBA'); bg = Image.new('RGBA', im.size, (150, 160, 170, 255)); bg.alpha_composite(im)
c = bg.crop((x0, y0, x1, y1)).convert('RGB').resize(((x1 - x0) * 2, (y1 - y0) * 2)); d = ImageDraw.Draw(c)
for x in range((x0 // 25 + 1) * 25, x1, 25):
    X = (x - x0) * 2; d.line([(X, 0), (X, c.height)], fill=(255, 0, 0) if x % 100 == 0 else (255, 180, 180))
    if x % 50 == 0: d.text((X + 2, 2), str(x), fill=(200, 0, 0), font=F)
for y in range((y0 // 25 + 1) * 25, y1, 25):
    Y = (y - y0) * 2; d.line([(0, Y), (c.width, Y)], fill=(0, 0, 255) if y % 100 == 0 else (180, 180, 255))
    if y % 50 == 0: d.text((2, Y + 2), str(y), fill=(0, 0, 200), font=F)
c.save(out); print(out)
