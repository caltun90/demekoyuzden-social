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
// Termos: vuruşlar seslendirmedeki kelimelere oturur (voice/words.json, WhisperX). Süre = ses 31,008 + 0,8 sn.
export const BASE_DURATION = 31.81;
const BASE_KEYS = [
  { t: 0, yaw: 160, pitch: 28, roll: -26, zoom: 1.55, focus: "body", panX: 0, panY: -40, apart: 0, cup: 0, stopper: 0, glow: [0.7, 0.9, 0.6] },
  { t: 0.7, yaw: 112, pitch: 23, roll: -16, zoom: 1.62, ease: "si" },
  { t: 1.45, yaw: 10, pitch: 16, roll: -4, zoom: 1.75, ease: "lin" },
  { t: 2.05, yaw: -26, pitch: 14, roll: 0, zoom: 1.85, panY: -36, ease: "so", glow: [0.55, 0.55, 0.62] },
  { t: 2.45, yaw: -29, pitch: 14, zoom: 1.88, panY: -34, ease: "lin" },
  // "Bakın, ısı üç yolla kaçar: dokunarak@3.57"
  { t: 3.33, yaw: -36, pitch: 15, roll: 0, zoom: 2.3, focus: "body", panX: 0, panY: 28, ease: "io" },
  { t: 3.57, yaw: -18, pitch: 6, roll: 2, zoom: 3.6, focus: "wall", panX: 0, panY: -10, ease: "whip" },
  { t: 5.84, yaw: -30, pitch: 10, roll: -2, zoom: 3.9, focus: "seam", panX: 0, panY: 10, ease: "lin" },
  // "Bardağı@6.08 çevirince@6.40 altından tıpa@7.45 çıkıyor"
  { t: 6.08, yaw: -30, pitch: 24, roll: 0, zoom: 2.4, focus: "cup", panX: 0, panY: -10, cup: 0, ease: "whip", glow: [0.5, 0.5, 0.6] },
  { t: 6.95, yaw: -34, pitch: 26, zoom: 2.5, cup: 0.5, ease: "io" },
  { t: 7.75, yaw: -38, pitch: 30, zoom: 2.6, focus: "stopper", panY: 0, cup: 1, ease: "io" },
  { t: 8.02, yaw: -40, pitch: 31, zoom: 2.65, ease: "lin" },
  // "Isı@8.26 en çok ağızdan@8.93 kaçar, tıpa@9.81 bu yolu kapatır@10.30"
  { t: 8.26, yaw: -44, pitch: 40, roll: 3, zoom: 5.2, focus: "stopper", panY: 0, stopper: 0, ease: "whip" },
  { t: 9.3, yaw: -52, pitch: 44, roll: 3, zoom: 5.4, focus: "mouth", stopper: 1, ease: "io" },
  { t: 9.75, yaw: -54, pitch: 44, zoom: 5.5, stopper: 1, ease: "lin" },
  { t: 10.5, yaw: -56, pitch: 42, zoom: 5.4, focus: "stopper", panY: 0, stopper: 0, cup: 1, ease: "io" },
  // "Peki ya yanlardan@11.32?"
  { t: 11.4, yaw: -34, pitch: 15, roll: 0, zoom: 2.3, focus: "body", panY: 28, cup: 0, ease: "io", glow: [0.55, 0.52, 0.66] },
  { t: 12.3, yaw: -40, pitch: 16, zoom: 2.4, focus: "body", panY: 28, ease: "lin" },
  // "Parçalarını ayırınca@12.93 sır görünüyor: iç içe iki şişe"
  { t: 12.85, yaw: -42, pitch: 16, zoom: 2.45, focus: "body", panY: 28, apart: 0, ease: "lin" },
  { t: 13.4, yaw: -46, pitch: 20, zoom: 1.5, focus: [0, 0, 225], panY: 47, apart: 0.32, ease: "o" },
  { t: 14.3, yaw: -50, pitch: 20, zoom: 1.55, focus: [0, 0, 225], panY: 47, ease: "lin" },
  { t: 16.41, yaw: -58, pitch: 22, zoom: 2.1, focus: "inner", panY: -10, ease: "io" },
  // "İki şişe yalnızca ağızda@16.65 birleşir, aradaki@17.50 hava çekilmiştir"
  { t: 16.65, yaw: -35, pitch: 32, roll: 2, zoom: 4.0, focus: "neck", panY: 0, ease: "whip" },
  { t: 17.26, yaw: -30, pitch: 30, zoom: 4.3, focus: "neck", panY: 0, ease: "lin" },
  { t: 17.5, yaw: -40, pitch: 14, roll: -2, zoom: 5.0, focus: "gap", panY: 0, ease: "whip" },
  { t: 19.1, yaw: -48, pitch: 14, zoom: 5.4, focus: "gap", panY: 0, ease: "lin" },
  // "Hava@19.35 olmayınca ... hiçbir şey kalmaz"
  { t: 19.35, yaw: -20, pitch: 18, roll: 0, zoom: 1.55, focus: [0, 0, 225], panY: 40, apart: 0.32, ease: "whip" },
  { t: 19.9, yaw: -26, pitch: 20, zoom: 1.4, focus: [0, 0, 240], panY: 58, apart: 1, ease: "o", glow: [0.52, 0.5, 0.74] },
  { t: 22.6, yaw: -2, pitch: 22, zoom: 1.36, focus: [0, 0, 240], panY: 58, ease: "lin" },
  // "Parlak@22.84 yüzey de ışınımı ayna gibi geri yansıtır"
  { t: 22.84, yaw: 18, pitch: 8, roll: 2, zoom: 4.2, focus: "shine", panY: 0, ease: "whip" },
  { t: 25.2, yaw: 22, pitch: 12, roll: 0, zoom: 4.6, focus: "shine", panY: 0, ease: "lin" },
  // "Aynı hile soğuk ayranı da soğuk tutar" — yeniden birleşir; "Yani termos ısıtmaz..." kahraman çekim
  { t: 26.6, yaw: -24, pitch: 12, roll: 0, zoom: 2.3, focus: "body", panY: 28, apart: 0, ease: "io", glow: [0.52, 0.48, 0.75] },
  { t: 31.81, yaw: -28, pitch: 10, zoom: 2.4, panY: 28, ease: "o" },
];
const BASE_LABELS = [
  { t: 0, hint: "TERMOS", readout: "1 L · paslanmaz çelik" },
  { t: 1.7, hint: "ISI 3 YOLLA KAÇAR", readout: "dokunma · hava · ışınım" },
  { t: 5.95, hint: "BARDAK KAPAK", readout: "çevir ve kaldır" },
  { t: 8.15, hint: "TIPA · AĞIZ", readout: "ısı en çok buradan kaçar" },
  { t: 10.9, hint: "DIŞ ŞİŞE", readout: "çelik gövde" },
  { t: 12.9, hint: "İÇ İÇE İKİ ŞİŞE", readout: "{parts} parça" },
  { t: 16.55, hint: "BİRLEŞME YERİ · AĞIZ", readout: "iki şişe yalnızca burada birleşir" },
  { t: 17.4, hint: "VAKUM · HAVA YOK", readout: "aradaki hava çekilmiş" },
  { t: 19.3, hint: "VAKUM ARALIĞI", readout: "dokunma ve hava yolu kapalı" },
  { t: 22.75, hint: "PARLAK YÜZEY", readout: "ışınımı geri yansıtır" },
  { t: 25.4, hint: "SICAK DA SOĞUK DA", readout: "ısı akışı yavaşlar" },
  { t: 27.6, hint: "TERMOS", readout: "ısıtmaz · kaçışı yavaşlatır" },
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
