const EASE = {
  lin: (x) => x,
  io: (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2),
  i: (x) => x * x * x,
  o: (x) => 1 - Math.pow(1 - x, 3),
  whip: (x) => (x < 0.5 ? 16 * Math.pow(x, 5) : 1 - Math.pow(-2 * x + 2, 5) / 2),
  so: (x) => 1 - Math.pow(1 - x, 2),
  si: (x) => x * x,
  back: (x) => 1 + 2.2 * Math.pow(x - 1, 3) + 1.2 * Math.pow(x - 1, 2),
};
// Düdüklü tencere: vuruşlar seslendirmedeki kelimelere oturur (voice/words.json, WhisperX). Süre = ses 30,361 + 0,8 sn.
export const BASE_DURATION = 31.16;
const AP = [34, 0, 190]; // ayrılmış hâlin ortası
const MID = [34, 0, 95]; // saplarla birlikte nesnenin ortası
const BASE_KEYS = [
  // KANCA "Düdüklüde su yüz derecede kaynamaz" (0,04-1,66): açılış ayrılmış hâlden, sonra birleşir
  { t: 0, yaw: -48, pitch: 24, roll: -3, zoom: 1.85, focus: AP, panX: 0, panY: -70, apart: 1, lid: 0, valve: 0, glow: [0.5, 0.6, 0.7] },
  { t: 1.2, yaw: -38, pitch: 26, roll: -1, zoom: 1.9, focus: AP, panY: -70, apart: 1, lid: 0, ease: "lin" },
  { t: 2.05, yaw: -24, pitch: 40, roll: 0, zoom: 1.9, focus: [0, 0, 130], panY: -30, apart: 0, lid: 1, ease: "io", glow: [0.5, 0.58, 0.66] },
  // "Açık tencerede su@2.68 yüz dereceye@3.21 gelince kaynar, daha fazla ısınmaz@4.96"
  { t: 2.9, yaw: -28, pitch: 42, zoom: 2.0, focus: [0, 0, 130], panY: -30, ease: "lin" },
  { t: 3.2, yaw: -24, pitch: 55, roll: 2, zoom: 3.2, focus: "waterTop", panY: 20, ease: "whip" },
  { t: 5.3, yaw: -34, pitch: 56, roll: 0, zoom: 3.5, focus: "waterTop", panY: 20, ease: "lin" },
  // "Düdüklünün@5.78 kapağı ise çevrilip@6.91 kilitlenir@7.37"
  { t: 5.54, yaw: -40, pitch: 28, roll: 0, zoom: 2.0, focus: [30, 0, 125], panY: -10, lid: 1, ease: "whip", glow: [0.55, 0.55, 0.66] },
  { t: 6.85, yaw: -44, pitch: 26, zoom: 2.2, focus: [80, 0, 135], panY: -10, lid: 0.5, ease: "io" },
  { t: 7.6, yaw: -46, pitch: 28, zoom: 2.5, focus: [120, 0, 135], panY: 0, lid: 0, ease: "io" },
  { t: 8.02, yaw: -47, pitch: 28, zoom: 2.55, ease: "lin" },
  // "Buhar@8.26 kaçamaz, içerideki basınç@9.59 yükselir"
  { t: 8.26, yaw: -18, pitch: 8, roll: 3, zoom: 7.0, focus: [0, 118, 142], panY: 0, ease: "whip" },
  { t: 9.45, yaw: -28, pitch: 10, roll: 2, zoom: 7.4, focus: [0, 118, 142], panY: 0, ease: "lin" },
  { t: 10.3, yaw: -36, pitch: 18, roll: 0, zoom: 2.2, focus: MID, panY: -10, ease: "io", glow: [0.52, 0.52, 0.7] },
  { t: 10.5, yaw: -37, pitch: 18, zoom: 2.25, ease: "lin" },
  // "Tepedeki@10.72 valf fazlasını@11.46 ıslık@11.94 çalarak dışarı atar@12.79"
  { t: 10.74, yaw: -24, pitch: 16, roll: -3, zoom: 6.4, focus: "valve", panY: 10, valve: 0, ease: "whip" },
  { t: 11.46, yaw: -28, pitch: 16, roll: -3, zoom: 6.6, valve: 0, ease: "lin" },
  { t: 11.7, valve: 1, ease: "o" },
  { t: 11.86, valve: 0.35, ease: "io" },
  { t: 12.04, valve: 1, ease: "o" },
  { t: 12.2, valve: 0.3, ease: "io" },
  { t: 12.38, valve: 0.95, ease: "o" },
  { t: 12.56, valve: 0.35, ease: "io" },
  { t: 12.74, valve: 1, ease: "o" },
  { t: 13.0, yaw: -34, pitch: 18, roll: -2, zoom: 7.0, focus: "valve", valve: 0, ease: "io" },
  // "Parçalarına@13.43 ayırınca@13.95 sır görünüyor@14.61: lastik@15.25 conta ve valf@16.17"
  { t: 13.45, yaw: -40, pitch: 20, roll: 0, zoom: 2.1, focus: MID, panY: -10, apart: 0, ease: "io", glow: [0.5, 0.56, 0.7] },
  { t: 13.95, yaw: -42, pitch: 20, zoom: 2.05, focus: MID, panY: -10, apart: 0, ease: "lin" },
  { t: 14.55, yaw: -48, pitch: 24, zoom: 1.85, focus: AP, panY: -60, apart: 1, ease: "o" },
  { t: 15.0, yaw: -54, pitch: 24, zoom: 1.85, focus: AP, panY: -60, ease: "lin" },
  { t: 15.25, yaw: -30, pitch: 30, roll: 2, zoom: 4.2, focus: [0, 106, 228], panY: 0, ease: "whip" },
  { t: 16.6, yaw: -12, pitch: 32, roll: 2, zoom: 4.5, focus: [-50, 96, 228], panY: 0, ease: "lin" },
  // "Conta@16.87 buharı hapseder, valf@18.30 basıncı yaklaşık iki@19.42 katında tutar"
  { t: 16.87, yaw: 20, pitch: 40, roll: -2, zoom: 3.2, focus: [0, 0, 228], panY: 0, ease: "whip" },
  { t: 18.05, yaw: 6, pitch: 42, roll: -2, zoom: 3.4, focus: [0, 0, 228], panY: 0, ease: "lin" },
  { t: 18.3, yaw: -26, pitch: 14, roll: -3, zoom: 4.0, focus: [0, 0, 420], panY: 0, valve: 0, ease: "whip" },
  { t: 19.0, yaw: -30, pitch: 14, valve: 1, ease: "o" },
  { t: 19.25, valve: 0.4, ease: "io" },
  { t: 19.5, valve: 1, ease: "o" },
  { t: 19.75, valve: 0.4, ease: "io" },
  { t: 20.1, yaw: -36, pitch: 16, roll: -2, zoom: 4.3, focus: [0, 0, 420], valve: 0, ease: "io" },
  // "Bu basınçta su@21.13 ancak yüz yirmi@22.22 derecede kaynar"
  { t: 20.62, yaw: -40, pitch: 26, roll: 0, zoom: 2.9, focus: "water", panY: 10, ease: "whip", glow: [0.5, 0.6, 0.66] },
  { t: 23.2, yaw: -62, pitch: 30, roll: 0, zoom: 3.3, focus: "water", panY: 10, ease: "lin" },
  // "Daha@23.52 sıcak suda yemek yarı@24.60, hatta dörtte@25.42 bir sürede pişer" — yeniden birleşir
  { t: 23.5, yaw: -64, pitch: 28, zoom: 3.2, focus: "water", panY: 10, apart: 1, ease: "lin" },
  { t: 24.7, yaw: -30, pitch: 18, roll: 0, zoom: 2.15, focus: MID, panY: -20, apart: 0, ease: "io", glow: [0.52, 0.5, 0.74] },
  { t: 26.6, yaw: -22, pitch: 16, zoom: 2.2, focus: MID, panY: -20, ease: "lin" },
  // "Yani düdüklü ateşi artırmaz, suyun kaynama noktasını yükseltir@29.76" — kahraman çekim
  { t: 27.3, yaw: -16, pitch: 12, roll: 0, zoom: 2.25, focus: MID, panY: -20, ease: "io" },
  { t: 29.76, yaw: -20, pitch: 12, zoom: 2.35, valve: 0, ease: "lin" },
  { t: 29.95, valve: 1, ease: "o" },
  { t: 30.25, valve: 0, ease: "io" },
  { t: 31.16, yaw: -22, pitch: 12, zoom: 2.4, panY: -20, ease: "o" },
];
const BASE_LABELS = [
  { t: 0, hint: "DÜDÜKLÜ TENCERE", readout: "6 L · paslanmaz çelik" },
  { t: 2.0, hint: "AÇIK TENCERE", readout: "su en fazla 100 °C" },
  { t: 5.5, hint: "KAPAK · KİLİT", readout: "çevir ve kilitle" },
  { t: 8.2, hint: "KAPAK · AĞIZ", readout: "buhar kaçamaz" },
  { t: 9.6, hint: "İÇERİDE", readout: "basınç yükselir" },
  { t: 10.7, hint: "AĞIRLIKLI VALF · DÜDÜK", readout: "fazla buhar çıkar" },
  { t: 13.4, hint: "AYRILINCA", readout: "{parts} parça" },
  { t: 15.2, hint: "LASTİK CONTA", readout: "buharı içeride tutar" },
  { t: 18.25, hint: "VALF", readout: "basınç ≈ 2 kat" },
  { t: 20.6, hint: "SU", readout: "≈ 120 °C'de kaynar" },
  { t: 23.5, hint: "PİŞME SÜRESİ", readout: "yarı · hatta dörtte bir" },
  { t: 26.8, hint: "DÜDÜKLÜ TENCERE", readout: "kaynama noktasını yükseltir" },
];
const REQUESTED = typeof DATA !== "undefined" && DATA.duration ? DATA.duration : BASE_DURATION;
function retimer(keys, duration) {
  const segments = [];
  let fixed = 0;
  for (let i = 1; i < keys.length; i++) {
    const whip = keys[i].ease === "whip";
    segments.push({ a: keys[i - 1].t, b: keys[i].t, whip });
    if (whip) fixed += keys[i].t - keys[i - 1].t;
  }
  const scale = Math.max(0.35, (duration - fixed) / (BASE_DURATION - fixed));
  return (t) => {
    let out = 0;
    for (const s of segments) {
      if (t <= s.a) break;
      const part = Math.min(t, s.b) - s.a;
      out += s.whip ? part : part * scale;
    }
    return out + Math.max(0, t - BASE_DURATION) * scale;
  };
}
const RETIME = retimer(BASE_KEYS, REQUESTED);
export const DURATION = RETIME(BASE_DURATION);
export const KEYS = BASE_KEYS.map((k) => ({ ...k, t: RETIME(k.t) }));
export const LABELS = BASE_LABELS.map((l) => ({ ...l, t: RETIME(l.t) }));
const CHANNELS = ["yaw", "pitch", "roll", "zoom", "panX", "panY", "apart", ...Object.keys(FEATURE_DEFAULTS)];
const DEFAULTS = { yaw: 0, pitch: 0, roll: 0, zoom: 1, panX: 0, panY: 0, apart: 0, ...FEATURE_DEFAULTS };
function track(name) {
  const list = KEYS.filter((k) => k[name] !== void 0).map((k) => ({ t: k.t, v: k[name], ease: k.ease ?? "io" }));
  if (!list.length || list[0].t > 0) list.unshift({ t: 0, v: list.length ? list[0].v : DEFAULTS[name], ease: "lin" });
  return list;
}
const TRACKS = Object.fromEntries(CHANNELS.map((c) => [c, track(c)]));
const FOCUS = KEYS.filter((k) => k.focus !== void 0).map((k) => ({ t: k.t, v: k.focus, ease: k.ease ?? "io" }));
const GLOW = KEYS.filter((k) => k.glow !== void 0).map((k) => ({ t: k.t, v: k.glow, ease: k.ease ?? "io" }));
function sample(list, t, log = false) {
  if (t <= list[0].t) return { a: list[0].v, b: list[0].v, e: 0 };
  for (let i = 1; i < list.length; i++) {
    if (t <= list[i].t) {
      const x = (t - list[i - 1].t) / (list[i].t - list[i - 1].t || 1);
      return { a: list[i - 1].v, b: list[i].v, e: EASE[list[i].ease](x), log };
    }
  }
  const last = list[list.length - 1].v;
  return { a: last, b: last, e: 0 };
}
const mix = (a, b, e) => a + (b - a) * e;
const FRAME = typeof DATA !== "undefined" && DATA.W ? [DATA.W, DATA.H] : [540, 960];
const WIDE_FIT = Math.min(1, FRAME[0] / 540, FRAME[1] / 760);
function fitZoom(z) {
  const x = Math.max(0, Math.min(1, (z - 2.6) / 2));
  return z * Math.pow(WIDE_FIT, 1 - x * x * (3 - 2 * x));
}
export function at(t) {
  const out = {};
  for (const c of CHANNELS) {
    const { a, b, e } = sample(TRACKS[c], t);
    out[c] = c === "zoom" ? Math.exp(mix(Math.log(a), Math.log(b), e)) : mix(a, b, e);
  }
  out.zoom = fitZoom(out.zoom);
  const f = sample(FOCUS, t);
  out.focus = { a: f.a, b: f.b, e: f.e };
  const g = sample(GLOW, t);
  out.glow = g.a.map((v, i) => mix(v, g.b[i], g.e));
  let label = LABELS[0];
  for (const l of LABELS) if (t >= l.t) label = l;
  out.label = label;
  return out;
}
