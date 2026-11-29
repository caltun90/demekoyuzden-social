import * as G from "../kit/lathe.mjs";
// Termos (paslanmaz çelik, bardak kapaklı, yaklaşık 1 L). Ölçüler mm; x sağ, y ön, z yukarı.
// Dış şişe: 10 gövde çıtası + 10 omuz dilimi (içi boş kabuk), iç şişe: dip, gövde, omuz, boyun, diş.
// İki şişe yalnızca ağızda (omuz halkası ile boyun) birleşir; aradaki boşluk vakum.
const TAU = Math.PI * 2;
const unit = G.unit3;
const sub = G.sub3;
const mul = G.mul3;
const dot = G.dot3;
const cross = G.cross3;
export const frame = (o, a, u) => {
  const A = unit(a);
  const U = unit(sub(u, mul(A, dot(u, A))));
  return { o, a: A, u: U, v: cross(A, U) };
};
const AX = { x: [1, 0, 0], y: [0, 1, 0], z: [0, 0, 1] };
const NZ = [0, 0, -1];
export const DIM = {
  R: 46, // gövde dış yarıçapı (çap 92)
  Rin: 45, // çıtaların iç kiriş uçları
  base: 6, // taban kapağı
  body: 200, // gövde üstü
  shoulder: 205, // omuz halkası üstü
  cupTop: 290,
  top: 298,
  inR: 40, // iç şişe
  neckR: 25,
  neckTop: 248,
  N: 10,
};
const ring = (r, steps = 72) =>
  Array.from({ length: steps }, (_, j) => {
    const a = (TAU * j) / steps;
    return `${j ? "L" : "M"}${(r * Math.cos(a)).toFixed(3)} ${(r * Math.sin(a)).toFixed(3)}`;
  }).join("") + "Z";
const line = (d, tone = "lo") => `<path class="iso-line" data-tone="${tone}" d="${d}"/>`;
const FONT = "Poppins, DejaVu Sans, Arial, sans-serif";
const text = (x, y, s, size, { tone = "hi", weight = 700, style = "" } = {}) =>
  `<text class="iso-face-text" data-tone="${tone}" font-size="${size}" text-anchor="middle" font-weight="${weight}" style="font-family:${FONT};letter-spacing:.06em;${style}" transform="translate(${x.toFixed(3)} ${y.toFixed(3)})">${s}</text>`;
// halka dilimi: dışta yay, içte kiriş (dışbükey)
function sector(rOut, rIn, a0, a1, steps = 6, gap = 0.25) {
  const d0 = gap / rOut;
  const pts = [];
  for (let j = 0; j <= steps; j++) {
    const a = a0 + d0 + ((a1 - a0 - 2 * d0) * j) / steps;
    pts.push([rOut * Math.cos(a), rOut * Math.sin(a)]);
  }
  const e0 = gap / rIn;
  pts.push([rIn * Math.cos(a1 - e0), rIn * Math.sin(a1 - e0)]);
  pts.push([rIn * Math.cos(a0 + e0), rIn * Math.sin(a0 + e0)]);
  return pts;
}
export function buildObject(T, { layer }) {
  const parts = {};
  const groups = {};
  const explode = [];
  const anchors = {};
  const features = [];
  const L = layer;
  const { R, Rin, base, body, shoulder, cupTop, top, inR, neckR, neckTop, N } = DIM;
  const root = T.group("root", { free: { origin: [0, 0, 150] } });
  groups.root = root;
  const assembly = (name, dir, travel, delay = 0, parent = root) => {
    const g = T.group(name, { parent, slide: { direction: unit(dir), travel } });
    groups[name] = g;
    explode.push({ name, travel, delay });
    return g;
  };
  const hinge = (name, parent, point, axis, range) => {
    const g = T.group(name, { parent, hinge: { point, axis, range } });
    groups[name] = g;
    return g;
  };
  const slide = (name, parent, dir, travel) => {
    const g = T.group(name, { parent, slide: { direction: unit(dir), travel } });
    groups[name] = g;
    return g;
  };
  const part = (p) => (parts[p.name] = p);
  const prismZ = (name, group, poly, s0, s1, o = {}) =>
    part(
      T.prism({
        name,
        group,
        layer: L,
        F: frame([0, 0, 0], AX.z, AX.x),
        polygon: poly,
        s0,
        s1,
        steps: 5,
        tone: o.tone ?? "hi",
        crease: o.crease ?? "faint",
        bevel: o.bevel ?? 0,
        material: o.material,
        details: o.details,
      }),
    );
  const round = (name, group, F, s0, s1, r, o = {}) =>
    part(
      T.round({
        name,
        group,
        layer: L,
        F,
        s0,
        s1,
        r,
        tone: o.tone ?? "hi",
        crease: o.crease ?? "faint",
        material: o.material,
        details: o.details,
      }),
    );
  const plane = (p, o, u, v, svg, normal, fade = [0.04, 0.3]) => T.plane({ part: p, o, u, v, svg, normal, fade });
  const up = frame([0, 0, 0], AX.z, AX.x);
  const TOP = { u: [-1, 0, 0], v: [0, 1, 0] };

  // ---- taban kapağı (dış şişenin dibi) ----
  const baseG = assembly("base", NZ, 46, 0.3);
  round("base.foot", baseG, up, 0, 3, [R - 2.5, R - 0.5], { material: "rubber" });
  round("base.cap", baseG, up, 3, base, R, { material: "rubber", details: { seams: [4.5] } });

  // ---- iç şişe (hareket etmez, filmin kahramanı) ----
  const core = assembly("core", AX.z, 0, 0);
  const shine = { ribs: { s0: 30, s1: 176, count: 36, fade: [0.12, 0.65], tone: "faint" } };
  round("inner.bottom", core, up, base + 4, base + 12, [inR - 7, inR], { material: "chrome" });
  const innerBody = round("inner.body", core, up, base + 12, 186, inR, { material: "chrome", details: { ...shine, seams: [base + 16, 182] } });
  round("inner.shoulder", core, up, 186, 198, [inR, neckR], { material: "chrome" });
  round("inner.neck", core, up, 198, 228, neckR, { material: "chrome" });
  const neckTopPart = round("inner.thread", core, up, 228, neckTop, neckR, { material: "steel", details: { seams: [232, 236, 240, 244] } });
  // ağız: koyu boğaz + çay yüzeyi
  plane(
    neckTopPart,
    [0, 0, neckTop + 0.02],
    TOP.u,
    TOP.v,
    `<circle r="${neckR - 2}" style="fill:#2a2420"/><circle r="${neckR - 6}" style="fill:#9b4f22"/><path d="M-9 -4C-4 -8 4 -8 9 -4" style="fill:none;stroke:#d08a4e;stroke-width:1.2;opacity:.7"/>` +
      `<path class="iso-line" data-tone="mid" d="${ring(neckR - 2, 64)}"/>`,
    AX.z,
  );
  anchors.inner = [0, 0, 110];
  anchors.shine = [inR * Math.cos(1.2566), inR * Math.sin(1.2566), 120]; // 72°: iki çıtanın arasından görünür
  anchors.mouth = [0, 0, neckTop];
  anchors.neck = [0, 0, 212];

  // ---- dış şişe gövdesi: 10 çıta ----
  const A0 = -Math.PI / 2 + Math.PI / N; // bir çıta tam önde (+y) değil, ek yeri önde olmasın
  for (let i = 0; i < N; i++) {
    const a0 = A0 + (i * TAU) / N;
    const a1 = a0 + TAU / N;
    const am = (a0 + a1) / 2;
    const dir = [Math.cos(am), Math.sin(am), 0];
    const g = assembly(`wall.${i}`, dir, 58, 0.15);
    const p = prismZ(`wall.${i}`, g, sector(R, Rin, a0, a1), base, body - 0.3, { material: "teal", tone: "hi", crease: "faint" });
    if (i === 4) {
      // önde (+y) etiket: "1,0 L"
      const n = [Math.cos(am), Math.sin(am), 0];
      const u = [-Math.sin(am), Math.cos(am), 0];
      plane(p, [(R + 0.05) * n[0], (R + 0.05) * n[1], 112], u, [0, 0, -1], text(0, 2, "1,0 L", 7, { tone: "lit" }) + line("M-11 7H11", "lit"), n);
    }
  }
  // omuz halkası: 10 dilim (iki şişenin birleştiği yer)
  for (let i = 0; i < N; i++) {
    const a0 = A0 + (i * TAU) / N;
    const a1 = a0 + TAU / N;
    const am = (a0 + a1) / 2;
    const g = assembly(`shoulder.${i}`, [Math.cos(am), Math.sin(am), 0.9], 52, 0.92);
    prismZ(`shoulder.${i}`, g, sector(R, neckR + 3.5, a0, a1, 6, 0.2), body, shoulder, { material: "steel", tone: "hi", crease: "faint" });
  }
  anchors.body = [0, 0, 150];
  anchors.wall = [0, R, 120];
  anchors.gap = [54 * Math.cos(1.2566), 54 * Math.sin(1.2566), 150];
  anchors.base = [0, 0, base];

  // ---- tıpa: çevrilir, kalkar ----
  const stopTurn = hinge("stopper.turn", root, [0, 0, 0], AX.z, [-720, 720]);
  const stopLift = slide("stopper.lift", stopTurn, AX.z, 70);
  const stopG = assembly("stopper", AX.z, 130, 0.04, stopLift);
  round("stopper.gasket", stopG, up, neckTop, neckTop + 4, neckR + 0.5, { material: "rubber" });
  round("stopper.grip", stopG, up, neckTop + 4, neckTop + 20, [28, 28.5], {
    material: "porcelain",
    details: { ribs: { s0: neckTop + 5, s1: neckTop + 19, count: 40, fade: [0.08, 0.55], seams: true, tone: "lo" } },
  });
  const stopCap = round("stopper.cap", stopG, up, neckTop + 20, neckTop + 25, [28.5, 25], { material: "porcelain" });
  plane(
    stopCap,
    [0, 0, neckTop + 25.02],
    TOP.u,
    TOP.v,
    `<path class="iso-line" data-tone="mid" d="${ring(21, 60)}"/>` +
      `<path d="M-12 -6A13 13 0 0 1 12 -6" style="fill:none;stroke:#c94a3f;stroke-width:1.6"/><path d="M12 -6l-4.6 -.6 3.6 -3.8z" style="fill:#c94a3f"/>` +
      text(0, 8, "AÇ", 7, { tone: "hi" }),
    AX.z,
  );
  anchors.stopper = [0, 0, neckTop + 14];

  // ---- bardak kapak: 10 çıta + taban; çevrilir, kalkar ----
  const cupTurn = hinge("cup.turn", root, [0, 0, 0], AX.z, [-720, 720]);
  const cupLift = slide("cup.lift", cupTurn, AX.z, 170);
  const cupG = assembly("cup", AX.z, 230, 0, cupLift);
  const CR = R + 0.5;
  for (let i = 0; i < N; i++) {
    const a0 = A0 + (i * TAU) / N;
    const a1 = a0 + TAU / N;
    prismZ(`cup.wall.${i}`, cupG, sector(CR, CR - 1.4, a0, a1), shoulder, cupTop, { material: "teal", tone: "hi", crease: "faint" });
  }
  round("cup.base", cupG, up, cupTop, cupTop + 5, [CR, CR - 1.5], { material: "teal", details: { seams: [cupTop + 1] } });
  const cupCap = round("cup.cap", cupG, up, cupTop + 5, top, [CR - 1.5, CR - 6], { material: "steel" });
  plane(cupCap, [0, 0, top + 0.02], TOP.u, TOP.v, `<path class="iso-line" data-tone="mid" d="${ring(CR - 12, 72)}${ring(CR - 16, 72)}"/>`, AX.z);
  anchors.cup = [0, 0, 250];
  anchors.cupTop = [0, 0, top];
  anchors.seam = [0, R, shoulder];

  // özellik pozları (sıra her açıda doğru kalsın diye build bunları da kanıtlar)
  for (let i = 0; i <= 6; i++) features.push({ "cup.turn": -i * 30, "cup.lift": i * 27 });
  for (let i = 0; i <= 6; i++) features.push({ "cup.turn": -160, "cup.lift": 160, "stopper.turn": -i * 30, "stopper.lift": i * 10 });
  return { parts, groups, explode, root, anchors, features, counts: {} };
}
export function explodeValues(explode, apart, { stretch = 0.55 } = {}) {
  const out = {};
  for (const { name, travel, delay } of explode) {
    const t = Math.max(0, Math.min(1, (apart - delay * stretch) / (1 - stretch)));
    out[name] = travel * t * t * (3 - 2 * t);
  }
  return out;
}
