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
// Su ısıtıcısı: vuruşlar seslendirmedeki kelimelere oturur (voice/words.json, WhisperX). Süre = ses 29,752 + 0,8 sn.
export const BASE_DURATION = 30.55;
const MID = [17, 0, 122]; // sapla birlikte nesnenin ortası
const AP = [37, 0, 122]; // ayrılmış hâlin ortası
const DISC_AP = [148, 0, 44]; // ayrılmış hâlde disk katmanları
const BASE_KEYS = [
  // KANCA "Bu ısıtıcının termometresi yok" (0,06-1,50): açılış ayrılmış hâlden, sonra birleşir
  { t: 0, yaw: -24, pitch: 18, roll: -3, zoom: 1.35, focus: AP, panX: 0, panY: -55, apart: 1, under: 0, cover: 0, snap: 0, glow: [0.5, 0.58, 0.72] },
  { t: 1.1, yaw: -16, pitch: 20, roll: -1, zoom: 1.4, focus: AP, panY: -55, apart: 1, ease: "lin" },
  { t: 2.0, yaw: -24, pitch: 16, roll: 0, zoom: 1.75, focus: MID, panY: 45, apart: 0, ease: "io", glow: [0.5, 0.56, 0.66] },
  // "Ama su kaynar kaynamaz tık@3.30 diye kendini kapatıyor@4.05"
  { t: 2.95, yaw: -30, pitch: 16, zoom: 1.85, ease: "lin" },
  { t: 3.2, yaw: 50, pitch: 6, roll: 3, zoom: 6.0, focus: [108, 0, 60], panY: 0, snap: 0, ease: "whip" },
  { t: 3.32, snap: 0, ease: "lin" },
  { t: 3.55, snap: 1, ease: "o" },
  { t: 4.6, yaw: 44, pitch: 8, roll: 2, zoom: 6.4, ease: "lin" },
  // "Suyu@5.29 ısıtan rezistans@5.89, tabandaki@6.53 düz plakanın@7.25 altına gizlenmiş@7.99"
  { t: 4.84, yaw: -30, pitch: -4, roll: 0, zoom: 1.6, focus: [17, 0, 60], panY: 0, snap: 0, ease: "whip", glow: [0.5, 0.6, 0.7] },
  { t: 5.2, under: 0, ease: "lin" },
  { t: 6.3, yaw: -34, pitch: -10, zoom: 1.45, focus: [17, 0, 20], panY: 50, under: 1, ease: "io" },
  { t: 7.0, yaw: -36, pitch: -12, zoom: 2.4, focus: [0, 0, 24], panY: 50, ease: "io" },
  { t: 8.5, yaw: -44, pitch: -12, zoom: 2.6, ease: "lin" },
  // "Su@8.81 kaynayınca yükselen buhar@10.18, sapın@10.80 içindeki gizli bir kanala@11.90 girer@12.20"
  { t: 8.75, under: 1, ease: "lin" },
  { t: 9.6, yaw: -30, pitch: 16, zoom: 1.8, focus: MID, panY: 45, under: 0, ease: "io", glow: [0.5, 0.56, 0.66] },
  { t: 10.1, yaw: -24, pitch: 18, zoom: 1.85, ease: "lin" },
  { t: 10.34, yaw: 14, pitch: 10, roll: -2, zoom: 3.0, focus: "tube", panY: 0, cover: 0, ease: "whip" },
  { t: 10.8, cover: 0, ease: "lin" },
  { t: 11.5, yaw: 18, pitch: 10, roll: -1, zoom: 3.2, cover: 1, ease: "io" },
  { t: 11.9, yaw: 20, zoom: 3.4, ease: "lin" },
  { t: 12.6, yaw: 22, pitch: 14, roll: 0, zoom: 5.0, focus: "tubeTop", ease: "io" },
  // "Kanal@13.30 buharı aşağıya@13.95, iki@14.73 metalden yapılmış küçük bir diske@16.14 taşır@16.40"
  { t: 13.3, yaw: 23, pitch: 14, zoom: 5.0, ease: "lin" },
  { t: 14.45, yaw: 20, pitch: 8, zoom: 4.2, focus: "tubeLow", ease: "io" },
  { t: 14.7, yaw: 26, pitch: 10, roll: 2, zoom: 10, focus: "disc", ease: "whip" },
  { t: 16.6, yaw: 32, pitch: 12, roll: 1, zoom: 10.6, ease: "lin" },
  // "Bu@16.92 kadar bol buhar ancak@18.16 su kaynayınca çıkar@19.17": ayrılır
  { t: 17.15, yaw: 0, pitch: 20, roll: 0, zoom: 1.8, focus: MID, panY: 45, apart: 0, ease: "io", glow: [0.5, 0.55, 0.72] },
  { t: 17.85, yaw: -10, pitch: 20, zoom: 1.3, focus: AP, panY: 50, apart: 1, ease: "o" },
  { t: 19.45, yaw: -24, pitch: 20, zoom: 1.33, ease: "lin" },
  // "İki@19.71 metal ısınınca farklı uzar@21.19 ve disk@21.84 bir anda ters@22.56 döner@22.80"
  { t: 19.69, yaw: 60, pitch: 10, roll: 2, zoom: 6.0, focus: DISC_AP, panY: 0, ease: "whip" },
  { t: 21.0, yaw: 66, pitch: 10, roll: 1, zoom: 6.4, apart: 1, ease: "lin" },
  { t: 21.55, yaw: 30, pitch: 14, roll: 0, zoom: 1.7, focus: MID, panY: 45, apart: 0, ease: "io" },
  { t: 21.84, yaw: 26, pitch: 10, roll: 0, zoom: 9.5, focus: "disc", panY: 0, ease: "whip" },
  { t: 22.45, snap: 0, ease: "lin" },
  { t: 22.7, snap: 0.5, ease: "o" },
  { t: 23.3, yaw: 30, zoom: 9.9, ease: "lin" },
  // "O tık@23.56 sesiyle disk bir kolu@24.83 iter ve elektriği@25.73 keser@26.15"
  { t: 23.55, yaw: 40, pitch: 6, zoom: 4.4, focus: [99, 0, 62], ease: "io" },
  { t: 24.8, snap: 0.5, ease: "lin" },
  { t: 25.05, snap: 1, ease: "o" },
  { t: 26.7, yaw: 46, pitch: 7, zoom: 4.7, cover: 1, ease: "lin" },
  // "Yani@27.24 ısıtıcı suya değil, buhara@28.95 bakıyor@29.25": kahraman çekim
  { t: 27.6, yaw: -22, pitch: 14, roll: 0, zoom: 1.8, focus: MID, panY: 45, cover: 0, ease: "io", glow: [0.52, 0.52, 0.72] },
  { t: 29.5, yaw: -26, pitch: 13, zoom: 1.86, ease: "lin" },
  { t: 30.55, yaw: -27, pitch: 13, zoom: 1.9, panY: 45, ease: "o" },
];
// her kamera anahtarı eksik kamera kanallarını bir öncekinden alır (whip/io yalnızca kendi vuruşunda çalışsın)
{
  const CAM = ["yaw", "pitch", "roll", "zoom", "focus", "panX", "panY"];
  const last = {};
  for (const k of BASE_KEYS) {
    if (!CAM.some((c) => k[c] !== void 0)) continue;
    for (const c of CAM) if (k[c] === void 0 && last[c] !== void 0) k[c] = last[c];
    for (const c of CAM) if (k[c] !== void 0) last[c] = k[c];
  }
}
const BASE_LABELS = [
  { t: 0, hint: "SU ISITICISI", readout: "1,7 L · {parts} parça" },
  { t: 2.0, hint: "SU ISITICISI", readout: "termometre yok" },
  { t: 3.15, hint: "AÇMA-KAPAMA KOLU", readout: "tık: kendini kapatır" },
  { t: 4.8, hint: "TABAN", readout: "güç tabanı · soket" },
  { t: 5.8, hint: "REZİSTANS", readout: "düz plakanın altında" },
  { t: 8.75, hint: "SU KAYNIYOR", readout: "buhar yükselir" },
  { t: 10.3, hint: "SAP · BUHAR KANALI", readout: "buhar kanala girer" },
  { t: 13.3, hint: "BUHAR KANALI", readout: "buhar aşağı iner" },
  { t: 14.65, hint: "İKİ METALLİ DİSK", readout: "iki metal, tek disk" },
  { t: 17.1, hint: "AYRILINCA", readout: "{parts} parça" },
  { t: 19.65, hint: "İKİ METALLİ DİSK", readout: "ısınınca farklı uzar" },
  { t: 22.4, hint: "DİSK", readout: "bir anda ters döner" },
  { t: 23.5, hint: "KOL", readout: "elektriği keser" },
  { t: 27.0, hint: "SU ISITICISI", readout: "suya değil, buhara bakar" },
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
