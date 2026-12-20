import * as G from "../kit/lathe.mjs";
// Su ısıtıcısı (kablosuz sürahi tipi, yaklaşık 1,7 L, marka yok). Ölçüler mm; x sağ (sap), y ön, z yukarı.
// Güç tabanı (soket direği) · plastik etek (12 dilim) · alt kapak · gizli rezistans (taban plakasının altında)
// · düz taban plakası · su · çelik gövde (16 çıta) · kapak · ağız · sap gövdesi (buhar kanalı + iki metalli disk + kol) · tutma sapı.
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
  R: 78, // çelik gövde dış yarıçapı (çap 156)
  Rin: 75.5,
  wall0: 44, // gövde altı
  top: 222, // gövde üstü
  footR: 79,
  footRin: 76,
  foot0: 19.5,
  foot1: 43.7,
  plate0: 44.5, // düz taban plakası
  plate1: 47,
  water: 150,
  N: 16,
  NF: 12,
};
const ring = (r, steps = 72) =>
  Array.from({ length: steps }, (_, j) => {
    const a = (TAU * j) / steps;
    return `${j ? "L" : "M"}${(r * Math.cos(a)).toFixed(3)} ${(r * Math.sin(a)).toFixed(3)}`;
  }).join("") + "Z";
const line = (d, tone = "lo") => `<path class="iso-line" data-tone="${tone}" d="${d}"/>`;
const FONT = "Poppins, DejaVu Sans, Arial, sans-serif";
const text = (x, y, s, size, { tone = "hi", weight = 700, style = "" } = {}) =>
  `<text class="iso-face-text" data-tone="${tone}" font-size="${size}" text-anchor="middle" font-weight="${weight}" style="font-family:${FONT};letter-spacing:.04em;${style}" transform="translate(${x.toFixed(3)} ${y.toFixed(3)})">${s}</text>`;
// halka dilimi: dışta yay, içte kiriş (dışbükey)
function sector(rOut, rIn, a0, a1, steps = 5, gap = 0.3) {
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
// yuvarlatılmış dikdörtgen (saat yönünün tersine)
const rrect = (a0, b0, a1, b1, r, n = 4) => {
  const pts = [];
  const c = [
    [a1 - r, b1 - r, 0],
    [a0 + r, b1 - r, Math.PI / 2],
    [a0 + r, b0 + r, Math.PI],
    [a1 - r, b0 + r, (3 * Math.PI) / 2],
  ];
  for (const [cx, cy, s] of c) for (let j = 0; j <= n; j++) pts.push([cx + r * Math.cos(s + (j * Math.PI) / 2 / n), cy + r * Math.sin(s + (j * Math.PI) / 2 / n)]);
  return pts;
};
const rect = (a0, b0, a1, b1) => [
  [a0, b0],
  [a1, b0],
  [a1, b1],
  [a0, b1],
];
export function buildObject(T, { layer }) {
  const parts = {};
  const groups = {};
  const explode = [];
  const anchors = {};
  const features = [];
  const L = layer;
  const { R, Rin, wall0, top, footR, footRin, foot0, foot1, plate0, plate1, water, N, NF } = DIM;
  const root = T.group("root", { free: { origin: [17, 0, 122] } });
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
  const prismOn =
    (axis, u) =>
    (name, group, poly, s0, s1, o = {}) =>
      part(
        T.prism({
          name,
          group,
          layer: L,
          F: frame([0, 0, 0], axis, u),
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
  const prismX = prismOn(AX.x, AX.y); // çokgen (y, z), x boyunca
  const prismY = prismOn(AX.y, AX.z); // çokgen (z, x), y boyunca
  const prismZ = prismOn(AX.z, AX.x); // çokgen (x, y), z boyunca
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
  const upAt = (x, y) => frame([x, y, 0], AX.z, AX.x);
  const TOP = { u: [-1, 0, 0], v: [0, 1, 0] };
  const c01 = (x) => Math.max(0, Math.min(1, x));

  // ---- güç tabanı (kordon, gövde, soket direği): "under" özelliğinde aşağı iner ----
  const baseDrop = slide("base.drop", root, NZ, 95);
  const baseG = assembly("base", NZ, 70, 0, baseDrop);
  round("base.body", baseG, up, 0, 16, [90, 86], { material: "rubber", details: { seams: [3] } });
  const baseTop = round("base.top", baseG, up, 16, 19, [85, 82], { material: "porcelain" });
  const post = round("base.post", baseG, up, 19, 26.5, [13, 11.5], { material: "porcelain" });
  plane(
    post,
    [0, 0, 26.52],
    TOP.u,
    TOP.v,
    `<path class="iso-line" data-tone="mid" d="${ring(9, 48)}${ring(3, 28)}"/>` + `<circle r="7.5" style="fill:none;stroke:#b8873a;stroke-width:1.1"/><circle r="4.5" style="fill:none;stroke:#b8873a;stroke-width:1.1"/>`,
    AX.z,
  );
  plane(baseTop, [0, 0, 19.02], TOP.u, TOP.v, `<path class="iso-line" data-tone="faint" d="${ring(60, 64)}${ring(30, 48)}"/>`, AX.z);
  prismX("base.cord", baseG, rrect(-5, 3, 5, 11, 2.5), 89.8, 128, { material: "rubber" });
  anchors.base = [0, 0, 10];

  // ---- etek (siyah plastik, 12 dilim) ----
  const A0f = -Math.PI / NF;
  for (let i = 0; i < NF; i++) {
    const a0 = A0f + (i * TAU) / NF;
    const a1 = a0 + TAU / NF;
    const am = (a0 + a1) / 2;
    const g = assembly(`foot.${i}`, [Math.cos(am), Math.sin(am), -0.2], 42, 0.15);
    prismZ(`foot.${i}`, g, sector(footR, footRin, a0, a1), foot0, foot1, { material: "rubber", tone: "hi", crease: "faint" });
  }
  // alt kapak (soket deliği çizili)
  const coverDrop = slide("cover.drop", root, NZ, 60);
  const coverG = assembly("bottom", NZ, 50, 0.08, coverDrop);
  const bottom = round("bottom", coverG, up, 27.5, 29.5, 71.5, { material: "rubber" });
  plane(bottom, [0, 0, 27.48], [1, 0, 0], [0, 1, 0], `<circle r="14" style="fill:#2a2622;stroke:#111;stroke-width:.6"/>` + line(ring(40, 64), "faint"), NZ);
  // gizli rezistans: taban plakasının altında, at nalı (bakır)
  const elemDrop = slide("element.drop", root, NZ, 34);
  const elemG = assembly("element", NZ, 24, 0.2, elemDrop);
  const NE = 10;
  for (let i = 1; i < NE - 1; i++) {
    const a0 = -Math.PI / NE + (i * TAU) / NE;
    const a1 = a0 + TAU / NE;
    prismZ(`element.${i}`, elemG, sector(52, 43, a0, a1, 4, 0.25), 38, 44.2, { material: "copper", tone: "hi", crease: "faint" });
  }
  prismZ("element.leg.a", elemG, rrect(42, -11, 53, -5, 2), 38, 44.2, { material: "copper" });
  prismZ("element.leg.b", elemG, rrect(42, 5, 53, 11, 2), 38, 44.2, { material: "copper" });
  anchors.element = [0, 0, 41];

  // ---- düz taban plakası + su (yerinde kalır) ----
  const core = assembly("core", AX.z, 0, 0);
  const plate = round("plate", core, up, plate0, plate1, 72, { material: "steel", details: { seams: [46] } });
  plane(plate, [0, 0, plate0 - 0.02], [1, 0, 0], [0, 1, 0], line(ring(47.5, 64), "mid") + line(ring(66, 72), "faint"), NZ);
  const waterPart = round("water", core, up, plate1 + 0.3, water, 71.5, { material: "su", tone: "hi", crease: "faint" });
  plane(
    waterPart,
    [0, 0, water + 0.02],
    TOP.u,
    TOP.v,
    `<path class="iso-line" data-tone="faint" d="${ring(56, 64)}${ring(34, 48)}"/>` +
      [
        [20, -30, 6],
        [-40, 14, 5],
        [8, 42, 4],
        [-16, -50, 4],
        [48, 12, 5],
        [-52, -16, 3.5],
        [30, -54, 3],
        [-8, 8, 4.5],
      ]
        .map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}" style="fill:#e9f6fb;stroke:#2f6f8f;stroke-width:.6"/>`)
        .join(""),
    AX.z,
  );
  anchors.water = [0, 0, 100];
  anchors.plate = [0, 0, plate0];

  // ---- çelik gövde: 16 çıta ----
  const A0 = -Math.PI / N; // dilim merkezleri 0°, 22,5°, ... (+x sapta, +y önde)
  for (let i = 0; i < N; i++) {
    const a0 = A0 + (i * TAU) / N;
    const a1 = a0 + TAU / N;
    const am = (a0 + a1) / 2;
    const g = assembly(`wall.${i}`, [Math.cos(am), Math.sin(am), 0.1], 46, 0.26);
    const p = prismZ(`wall.${i}`, g, sector(R, Rin, a0, a1), wall0, top, { material: "chrome", tone: "hi", crease: "faint" });
    const n = [Math.cos(am), Math.sin(am), 0];
    const u = [-Math.sin(am), Math.cos(am), 0];
    if (i === 0) {
      // sap tarafı: buharın kanala girdiği delik
      plane(p, [(R + 0.05) * n[0], (R + 0.05) * n[1], 201], u, [0, 0, -1], `<rect x="-4.5" y="-5" width="9" height="10" rx="2" style="fill:#2a2622;stroke:#111;stroke-width:.5"/>`, n);
    }
    if (i === 6) {
      // öne bakan su seviyesi penceresi
      plane(
        p,
        [(R + 0.05) * n[0], (R + 0.05) * n[1], 120],
        u,
        [0, 0, -1],
        `<rect x="-6" y="-58" width="12" height="104" rx="6" style="fill:#cfe6f1;stroke:#2f6f8f;stroke-width:.7"/>` +
          `<rect x="-6" y="-6" width="12" height="52" rx="6" style="fill:#74b6df;stroke:none"/>` +
          [-50, -30, -10, 10, 30].map((y) => line(`M-6 ${y}H-1`, "lo")).join("") +
          text(-15, -47, "1,7 L", 6.5, { tone: "lo" }),
        n,
      );
    }
  }
  anchors.body = [0, 0, 130];

  // ---- ağız (-x) ----
  const spoutG = assembly("spout", [-1, 0, 0.15], 56, 0.1);
  prismY(
    "spout",
    spoutG,
    [
      [188, -78.3],
      [214, -100.5],
      [229, -107],
      [222, -78.3],
    ],
    -14,
    14,
    { material: "chrome" },
  );
  anchors.spout = [-92, 0, 212];

  // ---- kapak ----
  const lidG = assembly("lid", AX.z, 92, 0);
  round("lid.plate", lidG, up, top + 0.4, top + 4, 77, { material: "chrome", details: { seams: [top + 2.2] } });
  round("lid.dome", lidG, up, top + 4, top + 13, [68, 44], { material: "porcelain" });
  const knob = round("lid.knob", lidG, up, top + 13, top + 20, [15, 12.5], { material: "rubber" });
  plane(knob, [0, 0, top + 20.02], TOP.u, TOP.v, line(ring(8, 40), "mid"), AX.z);
  anchors.lid = [0, 0, top + 10];

  // ---- sap gövdesi (buhar kanalı burada) ----
  const handleG = assembly("handle", AX.x, 60, 0.06);
  const spineSideL = assembly("spine.left", [0, -1, 0], 26, 0.2, handleG);
  prismZ("spine.left", spineSideL, rect(79.5, -16, 97, -13.6), 46, 216, { material: "porcelain" });
  const sideReveal = slide("spine.right.reveal", handleG, AX.y, 42);
  const spineSideR = assembly("spine.right", [0, 1, 0], 26, 0.2, sideReveal);
  prismZ("spine.right", spineSideR, rect(79.5, 13.6, 97, 16), 46, 216, { material: "porcelain" });
  const capG = assembly("spine.cap", AX.z, 22, 0.14, handleG);
  prismZ("spine.cap", capG, rect(79.5, -13.6, 97, 13.6), 212.6, 216, { material: "porcelain" });
  // buhar borusu: gövdedeki delikten girer, aşağı iner, diske üfler
  prismX("steam.elbow", handleG, rect(-4, 196, 4, 206), 79.6, 83.9, { material: "smoke" });
  const tube = prismZ("steam.tube", handleG, rrect(84, -4, 92, 4, 1.5), 76, 206, { material: "smoke" });
  const arrows = [180, 150, 120, 95]
    .map((z) => {
      const y = 141 - z;
      return `<path d="M0 ${y - 7}v12M-3.2 ${y + 1.5}l3.2 4.2 3.2 -4.2" style="fill:none;stroke:#f4fbff;stroke-width:1.4;stroke-linecap:round;stroke-linejoin:round"/>`;
    })
    .join("");
  plane(tube, [88, 4.05, 141], [-1, 0, 0], [0, 0, -1], arrows, AX.y);
  anchors.tubeTop = [88, 0, 200];
  anchors.tube = [88, 0, 140];
  anchors.tubeLow = [88, 0, 90];

  // ---- denetim birimi: iki metalli disk, itici, gövde ----
  const controlG = assembly("control", NZ, 36, 0.3, handleG);
  prismZ("control.base", controlG, rrect(80.5, -13, 96.5, 13, 2), 46.5, 56, { material: "porcelain" });
  prismX("control.rod", controlG, rrect(-2, 57.5, 2, 61, 1), 96.8, 100.0, { material: "steel" });
  const snapG = slide("disc.snap", controlG, NZ, 2.2);
  round("control.post", snapG, upAt(88, 0), 58.4, 63.4, 2.6, { material: "steel" });
  const discB = assembly("disc.b", AX.z, 8, 0.42, snapG);
  round("disc.steel", discB, upAt(88, 0), 63.6, 66.2, 8.4, { material: "steel" });
  const discA = assembly("disc.a", AX.z, 16, 0.38, snapG);
  const dA = round("disc.brass", discA, upAt(88, 0), 66.2, 68.8, 8.4, { material: "brass" });
  plane(dA, [88, 0, 68.82], TOP.u, TOP.v, line(ring(5, 40), "mid"), AX.z);
  anchors.disc = [88, 0, 66.2];
  anchors.control = [92, 0, 60];

  // ---- tutma sapı, kapak düğmesi ve açma-kapama kolu ----
  const gripG = assembly("grip", AX.x, 36, 0.1, handleG);
  prismZ("spine.cover", gripG, rect(97, -16, 100, 16), 72, 216, { material: "porcelain" });
  prismX("grip.top", gripG, rrect(-14, 198, 14, 214, 5), 100.3, 140, { material: "porcelain" });
  prismZ("grip.bar", gripG, rrect(124, -14, 140, 14, 5), 78, 197.7, { material: "porcelain" });
  prismX("grip.bottom", gripG, rrect(-14, 64, 14, 78, 5), 100.3, 140, { material: "porcelain" });
  prismZ("grip.button", gripG, rrect(104, -8, 120, 8, 3), 214, 217.5, { material: "rubber" });
  const lever = hinge("lever", gripG, [100.5, 0, 56], AX.y, [-40, 40]);
  const lv = prismX("lever", lever, rrect(-7, 56, 7, 62, 2), 100.5, 117, { material: "signal" });
  plane(lv, [117.05, 0, 59], [0, 1, 0], [0, 0, -1], line("M-3 0H3", "hi"), AX.x);
  anchors.lever = [106, 0, 60];
  anchors.handle = [118, 0, 140];

  // özellik pozları (sıra her açıda doğru kalsın diye build bunları da kanıtlar)
  for (let i = 0; i <= 4; i++) features.push({ "disc.snap": (2.2 * i) / 4, lever: (24 * i) / 4 });
  for (let i = 0; i <= 4; i++) features.push({ "spine.right.reveal": (42 * i) / 4 });
  for (let i = 0; i <= 6; i++) {
    const u = i / 6;
    features.push({ "base.drop": 95 * c01(u * 1.6), "cover.drop": 60 * c01(u * 1.6 - 0.3), "element.drop": 34 * c01(u * 1.6 - 0.6) });
  }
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
