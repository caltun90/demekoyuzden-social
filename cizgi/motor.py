"""Cizgi stili motoru (Demek O Yuzden, Cem 4 Aralik 2026).

ChatGPT (gpt-image) ile cizilmis karakter pozlari + arka planlar, kodla canlandirilir:
- Rhubarb Lip Sync ile sese oturan agiz (9 agiz sekli, karakterin kendi cizgi stilinde kodla cizilir)
- goz kirpma, nefes, sallanma, kahkaha ziplamasi, poz degisiminde "pop", giris kaymasi, yol boyunca yurume/ucma
- kamera (pan/zoom, yumusak gecis), sarsinti, koku izi, isirik patlamasi, kaynak karti
- kelime kelime altyazi (words.json) ve kapak yazisi (yumurta/lib/kapak.js ile ayni kurallar)

Kullanim: python3 cizgi/motor.py <hikaye klasoru> [--stills 0,0.5,1.0] [--scale 0.5] [--out x.mp4]
Hikaye klasorunde cizgi.py (sahne plani), voice/words.json, voice/voice.ogg ya da audio/mix.wav bulunur.
"""
import json, math, os, subprocess, sys, importlib.util, random, shutil, argparse
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1080, 1920, 30
# Yatay (16:9) uzun video destegi (Cem, 7 Aralik 2026): hikaye 'aspect': '16:9' dondururse cikti 1920x1080 olur.
# Dunya olcusu iki formatta da ayni kalir (arka plan yuksekligi = 1920 dunya pikseli); BAZ dunya -> ekran carpanidir.
# Dikeyde BAZ = 1. Yatayda BAZ = 1920/2880: 1536x1024 bir arka plan zoom 1'de tam genislikte gorunur.
BAZ = 1.0
ASPECT = '9:16'


def format_kur(aspect):
    global W, H, BAZ, ASPECT
    ASPECT = aspect or '9:16'
    if ASPECT == '16:9': W, H, BAZ = 1920, 1080, 1920 / 2880
    else: W, H, BAZ = 1080, 1920, 1.0
FONT_KAPAK = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
FONT_ALTYAZI = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
RHUBARB = os.environ.get('RHUBARB', '/home/claude/araclar/Rhubarb-Lip-Sync-1.14.0-Linux/rhubarb')
OUTLINE = (40, 24, 16)


def ease(u):
    u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)


def lerp(a, b, u): return a + (b - a) * u


def keyed(keys, t):
    """keys: [(t, v...)] -> yumusak araderleme (smoothstep)."""
    if not keys: return None
    if t <= keys[0][0]: return keys[0][1:]
    for (t0, *a), (t1, *b) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            u = ease((t - t0) / max(1e-6, t1 - t0))
            return tuple(lerp(x, y, u) for x, y in zip(a, b))
    return keys[-1][1:]


def tr_lower(s):
    return (s or '').replace('I', 'ı').replace('İ', 'i').lower()


# ------------------------------------------------------------------ ses / kelimeler
class Ses:
    def __init__(self, d):
        self.dir = d
        w = json.load(open(os.path.join(d, 'voice', 'words.json')))
        self.words, self.lines, self.dur = w['words'], w.get('lines', []), w['duration']
        envp = os.path.join(d, 'voice', 'env.json')
        self.env = json.load(open(envp)) if os.path.exists(envp) else []
        if isinstance(self.env, dict): self.env = self.env.get('*', [])  # dizivanastudio kopru.py: konusmaci basina zarf
        self.cues = self._rhubarb()

    def konus(self, spk, bosluk=.35):
        """Konusmaci kodunun (words.json 'spk', dizivanastudio kopru.py) konustugu araliklar -> Karakter(konus=...)."""
        res = []
        for w in self.words:
            if w.get('spk') != spk: continue
            if res and w['start'] - res[-1][1] < bosluk: res[-1][1] = w['end']
            else: res.append([w['start'], w['end']])
        return [tuple(r) for r in res]

    def _rhubarb(self):
        out = os.path.join(self.dir, 'voice', 'agiz.json')
        src = os.path.join(self.dir, 'voice', 'voice.ogg')
        if not os.path.exists(src): src = os.path.join(self.dir, 'voice', 'voice.wav')
        if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(src):
            wav = '/tmp/_cizgi_voice.wav'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-ac', '1', '-ar', '16000', wav], check=True)
            subprocess.run([RHUBARB, '-r', 'phonetic', '-f', 'json', '-q', wav, '-o', out], check=True)
        return json.load(open(out))['mouthCues']

    def W(self, word, n=1, end=False):
        """n. gecen kelimenin baslangic (ya da bitis) saniyesi. Noktalama ve buyuk harf yok sayilir."""
        key = tr_lower(word).strip('.,:;!?"\'')
        k = 0
        for w in self.words:
            if tr_lower(w['word']).strip('.,:;!?"\'“”') == key:
                k += 1
                if k == n: return w['end'] if end else w['start']
        raise KeyError(f'kelime yok: {word} #{n}')

    def mouth(self, t):
        for c in self.cues:
            if c['start'] <= t < c['end']: return c['value']
        return 'X'

    def amp(self, t):
        if not self.env: return 0.0
        i = int(t * 30)
        return self.env[i] if 0 <= i < len(self.env) else 0.0


# ------------------------------------------------------------------ agiz ve goz cizimi
def draw_mouth(shape, w, angle=0.0):
    """Agiz sekli RGBA (karakterin stilinde: kalin koyu kontur, koyu kirmizi ic, beyaz dis, pembe dil)."""
    S = 4
    bw, bh = int(w * 1.5), int(w * 1.2)
    im = Image.new('RGBA', (bw * S, bh * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = bw * S / 2, bh * S / 2
    lw = max(3, int(w * 0.075 * S))
    sw, sh = {'B': (.62, .16), 'C': (.70, .34), 'D': (.78, .56), 'E': (.52, .40), 'F': (.30, .30),
              'G': (.60, .18), 'H': (.68, .38)}.get(shape, (.6, .1))
    a, hh = w * sw * S / 2, w * sh * S

    def path(a, top, bot, n=48):
        pts = []
        for i in range(n):
            th = 2 * math.pi * i / n
            s = math.sin(th)
            pts.append((cx + a * math.cos(th), cy + (bot if s > 0 else top) * s))
        return pts
    if shape == 'A':
        pts = [(cx - a * 1.05 + i * a * 2.1 / 20, cy + math.sin(i / 20 * math.pi) * w * .06 * S) for i in range(21)]
        d.line(pts, fill=OUTLINE + (255,), width=lw, joint='curve')
        for p in (pts[0], pts[-1]): d.ellipse([p[0] - lw / 2, p[1] - lw / 2, p[0] + lw / 2, p[1] + lw / 2], fill=OUTLINE + (255,))
    else:
        top, bot = hh * .32, hh * .68
        if shape == 'F': top, bot = hh * .5, hh * .5
        poly = path(a, top, bot)
        mask = Image.new('L', im.size, 0); ImageDraw.Draw(mask).polygon(poly, fill=255)
        inner = Image.new('RGBA', im.size, (0, 0, 0, 0)); di = ImageDraw.Draw(inner)
        di.polygon(poly, fill=(92, 22, 26, 255))
        if shape in ('C', 'D', 'H', 'E'):  # dil
            ty = cy + bot * (.15 if shape == 'H' else .45)
            di.ellipse([cx - a * .6, ty - hh * .12, cx + a * .6, ty + hh * .7], fill=(226, 110, 112, 255))
        if shape in ('B', 'C', 'D', 'G', 'H'):  # ust disler
            th = {'B': .55, 'G': .85}.get(shape, .30) * hh
            di.rectangle([cx - a, cy - top - 2, cx + a, cy - top + th], fill=(250, 248, 240, 255))
            if shape == 'B':  # alt disler
                di.rectangle([cx - a, cy + bot - hh * .35, cx + a, cy + bot + 2], fill=(238, 234, 224, 255))
        im.paste(inner, (0, 0), mask)
        d.line(poly + [poly[0]], fill=OUTLINE + (255,), width=lw, joint='curve')
    if angle: im = im.rotate(-angle, resample=Image.BICUBIC)
    return im.resize((bw, bh), Image.LANCZOS)


def ellipse_patch(img, cx, cy, rx, ry, color, feather=2):
    m = Image.new('L', img.size, 0)
    ImageDraw.Draw(m).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255)
    if feather: m = m.filter(ImageFilter.GaussianBlur(feather))
    alpha = img.getchannel('A')
    layer = Image.new('RGBA', img.size, tuple(color) + (255,))
    out = img.copy(); out.paste(layer, (0, 0), m)
    out.putalpha(alpha)
    return out


# ------------------------------------------------------------------ karakter pozlari
class Poz:
    def __init__(self, path, meta):
        self.path, self.meta = path, meta or {}
        self.base = Image.open(path).convert('RGBA')
        a = np.array(self.base.getchannel('A'))
        ys, xs = np.where(a > 40)
        self.bbox = (xs.min(), ys.min(), xs.max(), ys.max())
        self.cache = {}

    def ten(self):
        x, y = self.meta.get('ten', (0, 0))
        return self.base.getpixel((int(x), int(y)))[:3]

    def variant(self, mouth='X', blink=False):
        key = (mouth if 'agiz' in self.meta else 'X', bool(blink and 'gozler' in self.meta))
        if key in self.cache: return self.cache[key]
        im = self.base
        if key[0] != 'X':
            mx, my, mw = self.meta['agiz'][:3]
            ang = self.meta['agiz'][3] if len(self.meta['agiz']) > 3 else 0
            im = ellipse_patch(im, mx, my, mw * .62, mw * .30, self.ten(), feather=2)
            m = draw_mouth(key[0], mw, ang)
            im.alpha_composite(m, (int(mx - m.width / 2), int(my - m.height / 2 + mw * .05)))
        if key[1]:
            im = im.copy()
            for (ex, ey, rx, ry) in self.meta['gozler']:
                im = ellipse_patch(im, ex, ey, rx * 1.06, ry * 1.22, self.ten(), feather=1)
                d = ImageDraw.Draw(im)
                lw = max(4, int(rx * .13))
                pts = [(ex - rx * .9 + i * rx * 1.8 / 16, ey + ry * .1 + math.sin(i / 16 * math.pi) * ry * .35) for i in range(17)]
                d.line(pts, fill=OUTLINE + (255,), width=lw, joint='curve')
        arr = np.array(im)
        self.cache[key] = arr
        return arr


class Kadro:
    """karakter/<ad>/<poz>.png + karakter/<ad>/karakter.json (agiz, gozler, ten, burun ... noktalari)."""
    def __init__(self):
        self.p = {}

    def get(self, ad, poz):
        k = (ad, poz)
        if k not in self.p:
            meta = {}
            jp = os.path.join(ROOT, 'karakter', ad, 'karakter.json')
            if os.path.exists(jp): meta = json.load(open(jp)).get(poz, {})
            self.p[k] = Poz(os.path.join(ROOT, 'karakter', ad, poz + '.png'), meta)
        return self.p[k]


# ------------------------------------------------------------------ cizim yardimcilari
def blend(frame, src, M, dsize_hint=None, opacity=1.0):
    """src RGBA uint8'i M afin donusumuyle frame (RGB float32) uzerine kaplar; yalnizca kapladigi kutuda calisir."""
    h, w = src.shape[:2]
    corners = np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]], np.float32) @ np.array(M, np.float32).T
    x0, y0 = np.floor(corners.min(0)).astype(int); x1, y1 = np.ceil(corners.max(0)).astype(int)
    x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(frame.shape[1], x1), min(frame.shape[0], y1)
    if x1 <= x0 or y1 <= y0: return
    M2 = np.array(M, np.float64).copy(); M2[0, 2] -= x0; M2[1, 2] -= y0
    scale = math.sqrt(abs(M2[0, 0] * M2[1, 1] - M2[0, 1] * M2[1, 0]))
    s = src
    if scale < 0.6:  # once kucult, sonra don (cizgiler titremesin)
        f = max(scale * 1.4, 0.05)
        s = cv2.resize(src, (max(1, int(w * f)), max(1, int(h * f))), interpolation=cv2.INTER_AREA)
        M2[:, :2] /= f
    out = cv2.warpAffine(s, M2, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    a = out[:, :, 3:4].astype(np.float32) / 255.0 * opacity
    reg = frame[y0:y1, x0:x1]
    reg *= (1 - a); reg += out[:, :, :3].astype(np.float32) * a


def affine(scale, rot_deg, pivot_src, pivot_dst, sx=1.0, sy=1.0, flip=False):
    r = math.radians(rot_deg); c, s = math.cos(r), math.sin(r)
    fx = -1 if flip else 1
    A = np.array([[c, -s], [s, c]]) @ np.diag([scale * sx * fx, scale * sy])
    b = np.array(pivot_dst) - A @ np.array(pivot_src)
    return np.hstack([A, b[:, None]])


# ------------------------------------------------------------------ sahne nesneleri
class Karakter:
    def __init__(self, ad, poz, x, y, h, flip=False, konus=(), hareket='nefes', giris=None, yol=None,
                 hop=0.0, opak=None, z=0, faz=None, ucus=False, kirp=True):
        self.ad, self.poz, self.x, self.y, self.h = ad, poz, x, y, h
        self.flip, self.konus, self.hareket, self.giris, self.yol = flip, list(konus), hareket, giris, yol
        self.hop, self.opak, self.z, self.ucus = hop, opak, z, ucus
        self.faz = random.random() * 10 if faz is None else faz
        self.kirp = kirp

    def poz_at(self, t):
        if isinstance(self.poz, str): return self.poz, None
        cur, since = self.poz[0][1], self.poz[0][0]
        for (tt, p) in self.poz:
            if t >= tt: cur, since = p, tt
        return cur, since

    def step(self, v, t):
        if isinstance(v, list):
            cur = v[0][1]
            for (tt, x) in v:
                if t >= tt: cur = x
            return cur
        return v

    def talking(self, t):
        return any(a <= t <= b for a, b in self.konus)


def nokta(ad, poz, anahtar, x, y, h, flip=False, ucus=False, kadro=[]):
    """Karakter.json'daki bir noktanin (burun, hortum...) dunya koordinati; karakter (x, y, h) ile yerlestirilmisken."""
    if not kadro: kadro.append(Kadro())
    P = kadro[0].get(ad, poz)
    x0, y0, x1, y1 = P.bbox
    s = h / (y1 - y0)
    px, py = (x0 + x1) / 2, (y1 if not ucus else (y0 + y1) / 2)
    ax, ay = P.meta[anahtar][:2]
    dx = (ax - px) * s * (-1 if flip else 1)
    return x + dx, y + (ay - py) * s


class Plan:
    def __init__(self, t0, t1, bg, kamera, karakterler=(), efektler=(), bulanik=0, karart=0.0):
        self.t0, self.t1, self.bg, self.kamera = t0, t1, bg, kamera
        self.karakterler, self.efektler, self.bulanik, self.karart = list(karakterler), list(efektler), bulanik, karart


# ------------------------------------------------------------------ efektler (dunya ya da ekran koordinati)
def ef_koku(over, t, pts, t0, t1, renk=(170, 220, 90), kalinlik=10, iplik=3, cam=None):
    """A'dan B'ye dalgali koku izi. pts: dunya noktasi listesi (kontrol noktalari)."""
    if not (t0 <= t <= t1 + .3): return
    grow = ease((t - t0) / .8)
    fade = 1 - ease((t - t1) / .3) if t > t1 else 1
    P = np.array(pts, np.float32)
    seg = np.linspace(0, 1, 80)
    base = np.array([_bez(P, u) for u in seg])
    for k in range(iplik):
        ph = t * 3.0 + k * 2.1
        off = np.sin(seg * 9 + ph) * (14 + 8 * k)
        nx, ny = _normals(base)
        pp = base + np.stack([nx * off, ny * off], 1)
        n = max(2, int(len(pp) * grow))
        sp = cam(pp[:n]) if cam else pp[:n]
        a = int(150 * fade * (1 - k * .2))
        cv2.polylines(over, [sp.astype(np.int32)], False, renk + (a,), max(2, int(kalinlik * (1 - k * .25))), cv2.LINE_AA)


def _bez(P, u):
    while len(P) > 1: P = P[:-1] * (1 - u) + P[1:] * u
    return P[0]


def _normals(pp):
    d = np.gradient(pp, axis=0); L = np.linalg.norm(d, axis=1) + 1e-6
    return -d[:, 1] / L, d[:, 0] / L


def ef_yukselen(over, t, kaynaklar, t0, t1, guc=1.0, renk=(180, 225, 110), cam=None, boy=260):
    """Gozeneklerden yukselen koku dumanlari (kesit sahnesi)."""
    if not (t0 <= t <= t1): return
    for i, (x, y) in enumerate(kaynaklar):
        for k in range(int(guc) + 1):
            ph = (t - t0) * (0.45 + .12 * k) + i * .37 + k * .5
            u = ph % 1.0
            pts = []
            for j in range(14):
                v = j / 13
                yy = y - (u * boy * 0.5 + v * boy * .45) * (0.8 + .2 * guc)
                xx = x + (k - guc / 2) * 22 * v + math.sin(v * 5 + t * 2.5 + i + k * 1.7) * (10 + 22 * v)
                pts.append((xx, yy))
            sp = cam(np.array(pts, np.float32)) if cam else np.array(pts, np.float32)
            a = int(190 * math.sin(math.pi * u) * min(1, (t - t0) / .4))
            cv2.polylines(over, [sp.astype(np.int32)], False, renk + (a,), 12, cv2.LINE_AA)


def ef_patlama(over, t, at, xy, r=90, cam=None):
    """Isirik ani: cizgi roman patlamasi (sari-beyaz yildiz + cizgiler)."""
    u = (t - at) / .45
    if not (0 <= u <= 1): return
    x, y = cam(np.array([xy], np.float32))[0] if cam else xy
    s = (0.4 + .8 * ease(u * 2)) * r
    a = int(255 * (1 - ease((u - .5) * 2))) if u > .5 else 255
    pts = []
    for i in range(20):
        ang = i / 20 * 2 * math.pi
        rr = s * (1 if i % 2 == 0 else .55)
        pts.append((x + math.cos(ang) * rr, y + math.sin(ang) * rr))
    cv2.fillPoly(over, [np.array(pts, np.int32)], (255, 214, 64, a), cv2.LINE_AA)
    cv2.polylines(over, [np.array(pts, np.int32)], True, OUTLINE + (a,), 6, cv2.LINE_AA)
    cv2.circle(over, (int(x), int(y)), int(s * .28), (230, 60, 60, a), -1, cv2.LINE_AA)
    for i in range(8):
        ang = i / 8 * 2 * math.pi + .2
        p0 = (int(x + math.cos(ang) * s * 1.15), int(y + math.sin(ang) * s * 1.15))
        p1 = (int(x + math.cos(ang) * s * 1.5), int(y + math.sin(ang) * s * 1.5))
        cv2.line(over, p0, p1, (255, 255, 255, a), 7, cv2.LINE_AA)


def ef_dalga(over, t, t0, t1, y_alt, y_ust, x0, x1, renk=(255, 120, 60), cam=None, hiz=420, aralik=150):
    """Deprem dalgalari: alttan yukari ilerleyen dalgali cizgiler (kesit sahnesi)."""
    if not (t0 <= t <= t1): return
    fade = min(1, (t - t0) / .3) * min(1, (t1 - t) / .3)
    off = ((t - t0) * hiz) % aralik
    y = y_alt - off
    while y > y_ust:
        xs = np.linspace(x0, x1, 60)
        ys = y + np.sin(xs / 55 + t * 9) * 14
        sp = np.stack([xs, ys], 1)
        if cam: sp = cam(sp)
        a = int(240 * fade * (y - y_ust) / max(1, (y_alt - y_ust)))
        cv2.polylines(over, [sp.astype(np.int32)], False, renk + (a,), 13, cv2.LINE_AA)
        y -= aralik


_ETIKET = {}


def etiket_img(text, size=54, renk=(255, 255, 255), zemin=None):
    """Kalin, konturlu kisa etiket (ok ve aci yazilari icin), RGBA numpy."""
    k = (text, size, renk, zemin)
    if k in _ETIKET: return _ETIKET[k]
    f = ImageFont.truetype(FONT_KAPAK, size)
    st = max(4, size // 9)
    tw = int(f.getlength(text)) + st * 2 + (40 if zemin else 0)
    th = int(size * 1.35) + st * 2 + (16 if zemin else 0)
    im = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if zemin:
        d.rounded_rectangle([0, 0, tw - 1, th - 1], 18, fill=zemin + (240,), outline=OUTLINE + (255,), width=5)
        d.text((20 + st, 8 + st), text, font=f, fill=renk + (255,))
    else:
        d.text((st, st), text, font=f, fill=renk + (255,), stroke_width=st, stroke_fill=(20, 14, 30, 255))
    _ETIKET[k] = np.array(im)
    return _ETIKET[k]


def over_paste(over, img, cx, cy, alpha=1.0):
    h, w = img.shape[:2]; x, y = int(cx - w / 2), int(cy - h / 2)
    X0, Y0, X1, Y1 = max(0, x), max(0, y), min(over.shape[1], x + w), min(over.shape[0], y + h)
    if X1 <= X0 or Y1 <= Y0 or alpha <= 0: return
    src = img[Y0 - y:Y1 - y, X0 - x:X1 - x].astype(np.float32)
    dst = over[Y0:Y1, X0:X1].astype(np.float32)
    a = src[:, :, 3:4] / 255 * alpha
    out = dst.copy()
    out[:, :, :3] = src[:, :, :3] * a + dst[:, :, :3] * (1 - a)
    out[:, :, 3:4] = np.maximum(dst[:, :, 3:4], a * 255)
    over[Y0:Y1, X0:X1] = out.astype(np.uint8)


def _fade(t, t0, t1, d=.3):
    if not (t0 <= t <= t1): return 0.0
    return min(1, (t - t0) / d, (t1 - t) / d)


def ef_aci(over, t, t0, t1, taban, tepe, yazi, cam=None, renk=(255, 214, 64)):
    """Egim gostergesi: tabandan kesikli dikey cizgi, kule ekseni, aradaki yay ve aci yazisi."""
    a = _fade(t, t0, t1)
    if a <= 0: return
    g = ease((t - t0) / .6)
    P = np.array([taban, tepe], np.float32)
    v = P[1] - P[0]; L = np.linalg.norm(v)
    dik = np.array([taban, (taban[0], taban[1] - L)], np.float32)
    if cam: P, dik = cam(P), cam(dik)
    A = int(255 * a)
    n = 14
    for i in range(n):
        if i % 2: continue
        u0, u1 = i / n * g, (i + 1) / n * g
        p0 = dik[0] + (dik[1] - dik[0]) * u0; p1 = dik[0] + (dik[1] - dik[0]) * u1
        cv2.line(over, tuple(p0.astype(int)), tuple(p1.astype(int)), (255, 255, 255, A), 8, cv2.LINE_AA)
    e = P[0] + (P[1] - P[0]) * g
    cv2.line(over, tuple(P[0].astype(int)), tuple(e.astype(int)), renk + (A,), 12, cv2.LINE_AA)
    if g > .6:
        r = int(np.linalg.norm(P[1] - P[0]) * .45)
        ang = math.degrees(math.atan2((P[1] - P[0])[1], (P[1] - P[0])[0]))
        cv2.ellipse(over, tuple(P[0].astype(int)), (r, r), 0, -90, ang, renk + (A,), 7, cv2.LINE_AA)
        q = P[0] + np.array([r * .55 + 70, -r * 1.02])
        over_paste(over, etiket_img(yazi, 84, renk), q[0], q[1], a)


def ef_ok(over, t, t0, t1, p0, p1, yazi=None, cam=None, renk=(255, 90, 70), yazi_yeri=None, kalin=16):
    """Buyuyen kalin ok (p0'dan p1'e) ve istege bagli etiket."""
    a = _fade(t, t0, t1)
    if a <= 0: return
    g = ease((t - t0) / .45)
    P = np.array([p0, p1], np.float32)
    if cam: P = cam(P)
    e = P[0] + (P[1] - P[0]) * g
    A = int(255 * a)
    cv2.arrowedLine(over, tuple(P[0].astype(int)), tuple(e.astype(int)), (20, 14, 30, A), kalin + 10, cv2.LINE_AA, tipLength=.3)
    cv2.arrowedLine(over, tuple(P[0].astype(int)), tuple(e.astype(int)), renk + (A,), kalin, cv2.LINE_AA, tipLength=.3)
    if yazi and g > .5:
        q = yazi_yeri if yazi_yeri is not None else p0
        q = cam(np.array([q], np.float32))[0] if cam else q
        over_paste(over, etiket_img(yazi, 64, (255, 255, 255), (30, 22, 44)), q[0], q[1], a)


def ef_vurgu(over, t, t0, t1, kutu, cam=None, renk=(255, 214, 64)):
    """Bir bolgeyi nabiz gibi atan cerceveyle vurgular (kutu: x0, y0, x1, y1 dunya)."""
    a = _fade(t, t0, t1)
    if a <= 0: return
    P = np.array([[kutu[0], kutu[1]], [kutu[2], kutu[3]]], np.float32)
    if cam: P = cam(P)
    k = 1 + .02 * math.sin(t * 8)
    c = (P[0] + P[1]) / 2; h = (P[1] - P[0]) / 2 * k
    cv2.rectangle(over, tuple((c - h).astype(int)), tuple((c + h).astype(int)), renk + (int(255 * a),), 10, cv2.LINE_AA)


def ef_hiz_cizgileri(over, t, xy, yon, cam=None, n=4, a=170):
    x, y = cam(np.array([xy], np.float32))[0] if cam else xy
    for i in range(n):
        off = (i - n / 2) * 26
        L = 60 + 30 * math.sin(t * 20 + i)
        p0 = (int(x - yon * 70), int(y + off)); p1 = (int(x - yon * (70 + L)), int(y + off))
        cv2.line(over, p0, p1, (255, 255, 255, a), 5, cv2.LINE_AA)


# ------------------------------------------------------------------ yazilar
class Yazi:
    def __init__(self):
        self.cache = {}

    def font(self, path, size, wght=None):
        k = (path, size, wght)
        if k not in self.cache:
            f = ImageFont.truetype(path, size)
            if wght:
                try: f.set_variation_by_axes([wght])
                except Exception: pass
            self.cache[k] = f
        return self.cache[k]

    def altyazi(self, text, size=86):
        k = ('alt', text, size)
        if k in self.cache: return self.cache[k]
        f = self.font(FONT_ALTYAZI, size, 900)
        lines = _sar(f, text, W * .86)
        st = int(size * .14)
        lh = int(size * 1.12)
        im = Image.new('RGBA', (W, lh * len(lines) + st * 4), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for i, l in enumerate(lines):
            tw = d.textlength(l, font=f)
            d.text(((W - tw) / 2, st + i * lh), l, font=f, fill=(255, 255, 255, 255), stroke_width=st, stroke_fill=(16, 10, 8, 255))
        arr = np.array(im); self.cache[k] = arr
        return arr

    def kapak(self, ust, dev, alt, soru=(255, 107, 90)):
        k = ('kapak', ust, dev, alt)
        if k in self.cache: return self.cache[k]
        ust, dev, alt = tr_lower(ust), tr_lower(dev), tr_lower(alt)
        x0, maxw = W * .075, W * .8
        ds = 215
        f = self.font(FONT_KAPAK, ds)
        dw = f.getlength(dev)
        if dw > maxw: ds = int(ds * maxw / dw)
        ss = max(60, int(ds * .36))
        fs, fd = self.font(FONT_KAPAK, ss), self.font(FONT_KAPAK, ds)
        rows = [(l, fs, False) for l in (_sar(fs, ust, maxw) if ust else [])]
        rows.append((dev, fd, True))
        rows += [(l, fs, False) for l in (_sar(fs, alt, maxw) if alt else [])]
        im = Image.new('RGBA', (W, int(H * .6)), (0, 0, 0, 0))
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        d, dsd = ImageDraw.Draw(im), ImageDraw.Draw(sh)
        yy = 0
        for (l, f, isdev) in rows:
            size = f.size
            yy += size * (.86 if isdev else .98)
            q = l.endswith('?'); body = l[:-1] if q else l
            st = max(4, int(size * .045))
            dsd.text((x0, yy + size * .05), l, font=f, fill=(12, 8, 24, 200), anchor='ls', stroke_width=st * 2, stroke_fill=(12, 8, 24, 200))
            d.text((x0, yy), body, font=f, fill=(255, 255, 255, 255), anchor='ls', stroke_width=st, stroke_fill=(24, 16, 40, 255))
            if q: d.text((x0 + f.getlength(body), yy), '?', font=f, fill=soru + (255,), anchor='ls', stroke_width=st, stroke_fill=(24, 16, 40, 255))
            yy += size * (.12 if isdev else .1)
        sh = sh.filter(ImageFilter.GaussianBlur(14))
        sh.alpha_composite(im)
        arr = np.array(sh); self.cache[k] = arr
        return arr

    def kart(self, baslik, alt, size=58):
        k = ('kart', baslik, alt)
        if k in self.cache: return self.cache[k]
        fb, fa = self.font(FONT_KAPAK, size), self.font('/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf', int(size * .72))
        tw = max(fb.getlength(baslik), fa.getlength(alt)) + 70
        hh = int(size * 2.6)
        im = Image.new('RGBA', (int(tw) + 20, hh + 20), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([8, 12, tw + 8, hh + 12], 26, fill=(0, 0, 0, 90))
        d.rounded_rectangle([4, 4, tw, hh], 26, fill=(255, 250, 238, 255), outline=OUTLINE + (255,), width=6)
        d.text((35, size * .55), baslik, font=fb, fill=OUTLINE + (255,))
        d.text((35, size * 1.55), alt, font=fa, fill=(110, 80, 60, 255))
        arr = np.array(im); self.cache[k] = arr
        return arr


def _sar(f, text, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        s = (cur + ' ' + w).strip()
        if f.getlength(s) > maxw and cur: lines.append(cur); cur = w
        else: cur = s
    if cur: lines.append(cur)
    return lines


def altyazi_parcalari(words, maxw=3, maxc=20):
    """Kelimeleri 1-3 kelimelik parcalara boler (noktalamada keser)."""
    out, cur = [], []
    for w in words:
        cur.append(w)
        txt = ' '.join(x['word'] for x in cur)
        if len(cur) >= maxw or len(txt) >= maxc or w['word'][-1:] in '.,:;!?"':
            out.append(cur); cur = []
    if cur: out.append(cur)
    res = []
    for i, c in enumerate(out):
        t0 = c[0]['start']; t1 = out[i + 1][0]['start'] if i + 1 < len(out) else c[-1]['end'] + .4
        if t1 - c[-1]['end'] > .5: t1 = c[-1]['end'] + .25
        res.append((t0, t1, ' '.join(x['word'] for x in c).replace('"', '').replace('“', '').replace('”', '')))
    return res


# ------------------------------------------------------------------ render
class Video:
    def __init__(self, story_dir):
        self.dir = os.path.abspath(story_dir)
        self.ses = Ses(self.dir)
        self.kadro = Kadro()
        self.yazi = Yazi()
        self.bgs = {}
        spec = importlib.util.spec_from_file_location('cizgi_story', os.path.join(self.dir, 'cizgi.py'))
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        self.story = mod.kur(self.ses)
        format_kur(self.story.get('aspect', getattr(mod, 'ASPECT', '9:16')))
        self.dur = self.story.get('sure', self.ses.dur + .5)
        self.chunks = altyazi_parcalari(self.ses.words)
        rnd = random.Random(7)
        self.blinks = {}
        self._rnd = rnd

    def bg(self, name):
        if name not in self.bgs:
            im = cv2.imread(os.path.join(ROOT, 'arkaplan', name), cv2.IMREAD_COLOR)
            im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
            s = 1920 / im.shape[0]  # dunya: arka plan yuksekligi = 1920 (iki formatta da)
            self.bgs[name] = (im, s)
        return self.bgs[name]

    def blink(self, key, t):
        if key not in self.blinks:
            r = random.Random(hash(key) & 0xffff); ts, x = [], r.uniform(.6, 2.0)
            while x < self.dur + 5: ts.append(x); x += r.uniform(2.2, 4.8)
            self.blinks[key] = ts
        return any(0 <= t - b < .13 for b in self.blinks[key])

    def plan_at(self, t):
        for p in self.story['planlar']:
            if p.t0 <= t < p.t1: return p
        return self.story['planlar'][-1]

    def frame(self, t):
        p = self.plan_at(t)
        img, s = self.bg(p.bg)
        cx, cy, z = keyed(p.kamera, t)
        # sarsinti
        for (at, guc) in self.story.get('sarsinti', []):
            u = t - at
            if 0 <= u < .35:
                k = (1 - u / .35) * guc
                cx += math.sin(u * 90) * k; cy += math.cos(u * 77) * k
        ww, wh = img.shape[1] * s, img.shape[0] * s  # kamera arka planin disina tasmasin
        z = max(z * BAZ, W / ww, H / wh)  # ekran zoomu (yatayda BAZ; kare her zaman arka planla dolu)
        cx = min(max(cx, W / 2 / z), ww - W / 2 / z); cy = min(max(cy, H / 2 / z), wh - H / 2 / z)
        scale = s * z
        Mbg = np.array([[scale, 0, W / 2 - cx * z], [0, scale, H / 2 - cy * z]])
        frame = cv2.warpAffine(img, Mbg, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
        if p.bulanik:
            frame = cv2.GaussianBlur(frame, (0, 0), p.bulanik)
        if p.karart:
            frame *= (1 - p.karart)

        def cam(pts):
            pts = np.asarray(pts, np.float32)
            return np.stack([(pts[:, 0] - cx) * z + W / 2, (pts[:, 1] - cy) * z + H / 2], 1)

        for ch in sorted(p.karakterler, key=lambda c: c.z):
            self.draw_char(frame, ch, t, cam, z)
        over = np.zeros((H, W, 4), np.uint8)
        for ef in p.efektler: ef(over, t, cam)
        a = over[:, :, 3:4].astype(np.float32) / 255
        frame = frame * (1 - a) + over[:, :, :3].astype(np.float32) * a
        self.overlays(frame, t)
        return np.clip(frame, 0, 255).astype(np.uint8)

    def draw_char(self, frame, ch, t, cam, z):
        poz, since = ch.poz_at(t)
        P = self.kadro.get(ch.ad, poz)
        talk = ch.talking(t)
        mouth = self.ses.mouth(t) if talk else 'X'
        bl = self.blink((ch.ad, poz), t) and not talk
        src = P.variant(mouth, bl)
        x0, y0, x1, y1 = P.bbox
        x, y = ch.x, ch.y
        if ch.yol:
            k = keyed(ch.yol, t); x, y = k[0], k[1]
            # yol uzerinde ziplama
            for (ta, *_), (tb, *_) in zip(ch.yol, ch.yol[1:]):
                if ta < t < tb and ch.hop: y -= math.sin(math.pi * (t - ta) / (tb - ta)) * ch.hop
        ph = ch.faz
        hareket = ch.step(ch.hareket, t); flip = ch.step(ch.flip, t)
        sx = sy = 1.0; rot = 0.0; dy = 0.0
        if hareket == 'nefes':
            sy = 1 + .010 * math.sin(2 * math.pi * t / 2.9 + ph); sx = 1 - .004 * math.sin(2 * math.pi * t / 2.9 + ph)
            rot = .7 * math.sin(2 * math.pi * t / 4.1 + ph)
        elif hareket == 'kahkaha':
            b = abs(math.sin(t * 11 + ph)); dy = -b * 22; sy = 1 + b * .025; rot = 3.5 * math.sin(t * 5.5 + ph)
        elif hareket == 'titre':
            rot = 1.5 * math.sin(t * 40); dy = -abs(math.sin(t * 25)) * 4
        elif hareket == 'uc':
            dy = math.sin(t * 2.3 + ph) * 18 + math.sin(t * 31) * 4
            rot = math.sin(t * 1.7 + ph) * 4 + math.sin(t * 27) * 1.2
        if talk:
            a = self.ses.amp(t); dy -= a * 9; rot += a * 1.6 * math.sin(t * 7 + ph)
        if since is not None and 0 <= t - since < .16:  # poz degisiminde pop
            u = (t - since) / .16; k = 1 + .07 * (1 - ease(u)); sx *= k; sy *= k
        if ch.giris:
            yon, tg = ch.giris
            u = ease((t - tg) / .35)
            if t < tg: return
            off = {'sol': (-900, 0), 'sag': (900, 0), 'alt': (0, 900)}[yon]
            x += off[0] * (1 - u); y += off[1] * (1 - u)
        op = 1.0
        if ch.opak:
            op = keyed(ch.opak, t)[0]
            if op <= .01: return
        scale = ch.h / (y1 - y0)
        pivot_src = ((x0 + x1) / 2, y1)
        if ch.ucus: pivot_src = ((x0 + x1) / 2, (y0 + y1) / 2)
        dst = cam(np.array([[x, y + dy]], np.float32))[0]
        M = affine(scale * z, rot, pivot_src, dst, sx, sy, flip=flip)
        blend(frame, src, M, opacity=op)

    def overlays(self, frame, t):
        st = self.story
        # kaynak kartlari
        for (t0, t1, bas, alt, yy) in st.get('kartlar', []):
            if t0 <= t <= t1:
                arr = self.yazi.kart(bas, alt)
                u = ease((t - t0) / .25); v = 1 - ease((t - (t1 - .2)) / .2) if t > t1 - .2 else 1
                x = int((W - arr.shape[1]) / 2 + (1 - u) * -300)
                _paste(frame, arr, x, int(H * yy), u * v)
        # kapak yazisi
        kp = st.get('kapak')
        if kp and t < kp['until'] + .4:
            arr = self.yazi.kapak(kp.get('ust', ''), kp['dev'], kp.get('alt', ''))
            a = 1 if t < kp['until'] else 1 - (t - kp['until']) / .4
            pop = 1 + (1 - t / .15) * .06 if t < .15 else 1
            if pop != 1:
                arr = cv2.resize(arr, None, fx=pop, fy=pop, interpolation=cv2.INTER_LINEAR)
            _paste(frame, arr, int(-(arr.shape[1] - W) / 2 * 0), int(H * kp.get('y', .17)), a)
        # altyazi
        gizle = st.get('altyazi_gizle', [])
        if any(a <= t < b for a, b in gizle): return
        for (t0, t1, txt) in self.chunks:
            if t0 - .03 <= t < t1:
                arr = self.yazi.altyazi(txt, st.get('altyazi_boyut', 86 if ASPECT == '9:16' else 74))
                u = (t - t0) / .09
                if 0 <= u < 1:
                    k = 1.12 - .12 * ease(u)
                    arr = cv2.resize(arr, None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR)
                _paste(frame, arr, int((W - arr.shape[1]) / 2), int(H * st.get('altyazi_y', .70 if ASPECT == '9:16' else .86) - arr.shape[0] / 2), 1)
                break

    def render(self, out, scale=1.0, stills=None, t0=0, t1=None, sessiz=False):
        global W, H
        t1 = t1 or self.dur
        if stills:
            os.makedirs(os.path.join(self.dir, 'out', 'kare'), exist_ok=True)
            res = []
            for ts in stills:
                fr = self.frame(ts)
                if scale != 1: fr = cv2.resize(fr, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
                pth = os.path.join(self.dir, 'out', 'kare', f'{ts:06.2f}.png')
                cv2.imwrite(pth, cv2.cvtColor(fr, cv2.COLOR_RGB2BGR)); res.append(pth)
            return res
        audio = ses_dosyasi(self.dir)
        ow, oh = int(W * scale) // 2 * 2, int(H * scale) // 2 * 2
        cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{ow}x{oh}', '-r', str(FPS), '-i', '-',
               '-ss', str(t0), '-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
               '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out]
        if sessiz:  # paralel parca: yalniz goruntu, ses en sonda tek seferde eklenir
            cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{ow}x{oh}', '-r', str(FPS), '-i', '-',
                   '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', out]
        pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        n = int((t1 - t0) * FPS)
        for i in range(n):
            fr = self.frame(t0 + i / FPS)
            if scale != 1: fr = cv2.resize(fr, (ow, oh), interpolation=cv2.INTER_AREA)
            pr.stdin.write(fr.tobytes())
            if i % 150 == 0: print(f'  kare {i}/{n}', flush=True)
        pr.stdin.close(); pr.wait()
        return out


def ses_dosyasi(d):
    for p in ('audio/mix.wav', 'audio/mix.m4a', 'voice/voice.ogg', 'voice/voice.wav'):
        if os.path.exists(os.path.join(d, p)): return os.path.join(d, p)
    raise SystemExit('ses dosyasi yok (audio/mix.wav, audio/mix.m4a ya da voice/voice.ogg)')


def _paste(frame, arr, x, y, alpha):
    h, w = arr.shape[:2]
    X0, Y0 = max(0, x), max(0, y); X1, Y1 = min(frame.shape[1], x + w), min(frame.shape[0], y + h)
    if X1 <= X0 or Y1 <= Y0 or alpha <= 0: return
    a = arr[Y0 - y:Y1 - y, X0 - x:X1 - x]
    al = a[:, :, 3:4].astype(np.float32) / 255 * alpha
    reg = frame[Y0:Y1, X0:X1]
    reg *= (1 - al); reg += a[:, :, :3].astype(np.float32) * al


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('dir'); ap.add_argument('--stills'); ap.add_argument('--scale', type=float, default=1.0)
    ap.add_argument('--cues', action='store_true', help='audio/cues.json yaz (mix.py icin) ve cik')
    ap.add_argument('--out'); ap.add_argument('--t0', type=float, default=0); ap.add_argument('--t1', type=float)
    ap.add_argument('--sessiz', action='store_true', help='sessiz parca (paralel render icin)')
    ap.add_argument('--parcalar', type=int, default=1, help='uzun video: N parcayi paralel render edip birlestirir')
    a = ap.parse_args()
    v = Video(a.dir)
    if a.cues:
        os.makedirs(os.path.join(v.dir, 'audio'), exist_ok=True)
        cj = {'DUR': v.dur, 'cues': sorted(v.story.get('cues', []), key=lambda c: c['t'])}
        json.dump(cj, open(os.path.join(v.dir, 'audio', 'cues.json'), 'w'), ensure_ascii=False, indent=1)
        print('cues', len(cj['cues'])); sys.exit(0)
    if a.stills:
        for p in v.render(None, a.scale, [float(x) for x in a.stills.split(',')]): print(p)
    else:
        out = a.out or os.path.join(v.dir, 'out', 'cizgi.mp4')
        os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
        if a.parcalar > 1:
            # Uzun video: sahneyi N esit parcaya bol, her parcayi ayri surecte sessiz render et, birlestir, sesi tek seferde ekle.
            pd = os.path.join(v.dir, 'out', 'parca'); os.makedirs(pd, exist_ok=True)
            n, T = a.parcalar, v.dur
            # parca sinirlari kare sinirina oturur, boylece birlesimde kare kaymaz
            sin = [round(T * i / n * FPS) / FPS for i in range(n)] + [T]
            procs, parts = [], []
            for i in range(n):
                po = os.path.join(pd, f'p{i:02d}.mp4'); parts.append(po)
                procs.append(subprocess.Popen([sys.executable, os.path.abspath(__file__), v.dir, '--sessiz', '--scale', str(a.scale),
                                               '--t0', str(sin[i]), '--t1', str(sin[i + 1]), '--out', po]))
            if any(p.wait() for p in procs): sys.exit('parca render hatasi')
            lst = os.path.join(pd, 'liste.txt')
            open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
            audio = ses_dosyasi(v.dir)
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', audio, '-map', '0:v', '-map', '1:a',
                            '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
            shutil.rmtree(pd, ignore_errors=True); print(out)
        else:
            v.render(out, a.scale, t0=a.t0, t1=a.t1, sessiz=a.sessiz); print(out)
