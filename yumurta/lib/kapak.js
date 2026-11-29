// Kapak yazısı (yeni görünüm, Cem 29 Kasım 2026): üç katlı başlık, tek kelime dev. HEPSİ KÜÇÜK HARF (Cem: "kapakta büyük harf
// kullanma"); metin ne verilirse verilsin burada tr-TR küçük harfe çevrilir (İ > i, I > ı).
//   ust  küçük giriş satırı (isteğe bağlı)      ör. 'Sokakların altından'
//   dev  konunun anahtar kelimesi, ekranın genişliğini dolduracak kadar büyük   ör. 'venedik'
//   alt  sorunun geri kalanı, bir ya da iki satır   ör. 'suyun üstünde nasıl duruyor?'
// Sola dayalı, beyaz, yumuşak gölgeli; soru işareti mercan rengi. Yazı üstten yüzde 17'de başlar, böylece
// Instagram/TikTok ızgarasının 3:4 kesiminde (yüzde 12,5 - 87,5) tamamı görünür.
// Kullanım (story.js):
//   import { kapakFontlari, kapakYazisi } from '/lib/kapak.js';
//   setup içinde: await kapakFontlari();
//   export function overlay(g, t, ctx) { kapakYazisi(g, t, ctx.W, ctx.H, { dev: 'venedik', alt: 'suyun üstünde nasıl duruyor?' }); }
// y: yazının başladığı yükseklik (0,17 üstte; yüz ve ana nesne üstteyse 0,55 ile aşağıya, o zaman kanca altyazısını
// story.js'de 0,465'e çiz ve motorun altyazısını kancada kapat; örnek stories/2026-11-30-venedik).
// Font: Poppins (OFL, lib/fonts). Türkçe harfler latin-ext dosyasında.
const RANGES = {
  latin: 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD',
  'latin-ext': 'U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF',
};
export async function kapakFontlari() {
  const all = [];
  for (const w of [600, 800]) for (const [sub, r] of Object.entries(RANGES)) {
    const f = new FontFace('Kapak', `url(/lib/fonts/poppins-${sub}-${w}-normal.woff2)`, { weight: String(w), unicodeRange: r });
    document.fonts.add(f); all.push(f.load());
  }
  await Promise.all(all);
}

// Satırı genişliğe göre böler (en fazla iki satır).
function sar(g, text, maxW) {
  const words = text.trim().split(/\s+/), lines = [];
  let cur = '';
  for (const w of words) { const s = cur ? cur + ' ' + w : w; if (g.measureText(s).width > maxW && cur) { lines.push(cur); cur = w; } else cur = s; }
  if (cur) lines.push(cur);
  return lines;
}

export function kapakYazisi(g, t, W, H, { ust = '', dev, alt = '', until = 2.0, fade = .4, y = .17, soru = '#ff6b5a' } = {}) {
  if (t > until + fade) return;
  const kucuk = s => (s || '').toLocaleLowerCase('tr-TR');
  ust = kucuk(ust); dev = kucuk(dev); alt = kucuk(alt);
  const a = t < until ? 1 : 1 - (t - until) / fade;
  const u = Math.min(W, H) / 1080, x0 = W * .075, maxW = W * .8;
  // dev kelime: genişliğin yüzde 85'ini geçmeyecek en büyük boy (en fazla 230 px @1080)
  g.save(); g.globalAlpha = a; g.textAlign = 'left'; g.textBaseline = 'alphabetic';
  let ds = 215 * u; g.font = `800 ${ds}px Kapak, sans-serif`;
  const dw = g.measureText(dev).width; if (dw > maxW) ds *= maxW / dw;
  const ss = Math.max(60 * u, ds * .36);                        // küçük satırlar dev kelimenin yaklaşık üçte biri
  const pop = t < .15 ? 1 + (1 - t / .15) * .06 : 1;
  const rows = [];
  g.font = `600 ${ss}px Kapak, sans-serif`;
  if (ust) for (const l of sar(g, ust, maxW)) rows.push({ l, s: ss, w: 600 });
  rows.push({ l: dev, s: ds * pop, w: 800, dev: true });
  g.font = `600 ${ss}px Kapak, sans-serif`;
  if (alt) for (const l of sar(g, alt, maxW)) rows.push({ l, s: ss, w: 600 });
  let yy = y * H;
  for (const r of rows) {
    yy += r.s * (r.dev ? .86 : .98);
    g.font = `${r.w} ${r.s}px Kapak, sans-serif`;
    g.shadowColor = 'rgba(12,8,24,.62)'; g.shadowBlur = r.s * .16; g.shadowOffsetY = r.s * .05;
    g.fillStyle = '#ffffff';
    const q = r.l.endsWith('?');
    const body = q ? r.l.slice(0, -1) : r.l;
    g.fillText(body, x0, yy);
    if (q) { const bw = g.measureText(body).width; g.fillStyle = soru; g.fillText('?', x0 + bw, yy); }
    yy += r.s * (r.dev ? .12 : .1);
  }
  g.restore();
}
