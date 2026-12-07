import * as G from "../kit/lathe.mjs";
// Düdüklü tencere (paslanmaz çelik, yaklaşık 6 L, kapak çevrilerek kilitlenir). Ölçüler mm; x sağ, y ön, z yukarı.
// Gövde: kapsül taban + 12 duvar çıtası (içi boş kabuk) + 12 dilimli ağız halkası; içinde dip ve su.
// Kapak: tabla, kubbe, 12 dilimli etek, lastik conta (12 dilim), ağırlıklı valf (düdük), emniyet valfi, uzun sap.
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
  R: 110, // gövde dış yarıçapı (çap 220)
  Rin: 107,
  base: 8, // kapsül taban üstü
  H: 140, // duvar üstü
  flange: 143.5, // ağız halkası üstü
  gasket: 147.5, // conta üstü = kapak tablası altı
  lidR: 119.5,
  water: 80,
  N: 12,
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
export function buildObject(T, { layer }) {
  const parts = {};
  const groups = {};
  const explode = [];
  const anchors = {};
  const features = [];
  const L = layer;
  const { R, Rin, base, H, flange, gasket, lidR, water, N } = DIM;
  const root = T.group("root", { free: { origin: [0, 0, 95] } });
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
  const A0 = -Math.PI / N; // dilim merkezleri 0°, 30°, ... (+x sapta, +y önde)

  // ---- kapsül taban (çelik kapak + alüminyum disk) ----
  const capG = assembly("base.cap", NZ, 70, 0.32);
  round("base.cap", capG, up, 0, 2.5, [102, 105], { material: "steel", details: { seams: [1.2] } });
  const aluG = assembly("base.alu", NZ, 38, 0.38);
  round("base.alu", aluG, up, 2.5, base, 108, { material: "gunmetal" });

  // ---- dip ve su (hareket etmez, filmin kahramanı) ----
  const core = assembly("core", AX.z, 0, 0);
  round("floor", core, up, base, base + 3, 101.5, { material: "steel" });
  const waterPart = round("water", core, up, base + 3.3, water, 100.5, { material: "su", tone: "hi", crease: "faint" });
  plane(
    waterPart,
    [0, 0, water + 0.02],
    TOP.u,
    TOP.v,
    `<path class="iso-line" data-tone="faint" d="${ring(80, 64)}${ring(54, 56)}${ring(28, 40)}"/>` +
      [
        [30, -40, 6],
        [-48, 20, 5],
        [12, 52, 4],
        [-20, -66, 4],
        [62, 18, 5],
        [-70, -18, 3.5],
        [44, -70, 3],
      ]
        .map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}" style="fill:#e9f6fb;stroke:#2f6f8f;stroke-width:.6"/>`)
        .join(""),
    AX.z,
  );
  anchors.water = [0, 0, 46];
  anchors.waterTop = [0, 0, water];

  // ---- gövde duvarı: 12 çıta ----
  for (let i = 0; i < N; i++) {
    const a0 = A0 + (i * TAU) / N;
    const a1 = a0 + TAU / N;
    const am = (a0 + a1) / 2;
    const g = assembly(`wall.${i}`, [Math.cos(am), Math.sin(am), 0], 50, 0.24);
    const p = prismZ(`wall.${i}`, g, sector(R, Rin, a0, a1), base, H, { material: "chrome", tone: "hi", crease: "faint" });
    if (i === 3) {
      // önde (+y): hacim yazısı
      const n = [Math.cos(am), Math.sin(am), 0];
      const u = [-Math.sin(am), Math.cos(am), 0];
      plane(p, [(R + 0.05) * n[0], (R + 0.05) * n[1], 74], u, [0, 0, -1], text(0, 3, "6 L", 9, { tone: "lo" }) + line("M-13 10H13", "lo"), n);
    }
  }
  // ağız halkası: 12 dilim (contanın oturduğu kenar)
  for (let i = 0; i < N; i++) {
    const a0 = A0 + (i * TAU) / N;
    const a1 = a0 + TAU / N;
    const am = (a0 + a1) / 2;
    const g = assembly(`rim.${i}`, [Math.cos(am), Math.sin(am), 0.5], 52, 0.18);
    prismZ(`rim.${i}`, g, sector(111.5, 103.5, a0, a1), H, flange, { material: "steel", tone: "hi", crease: "faint" });
  }
  anchors.body = [0, 0, 80];
  anchors.wall = [0, R, 100];
  anchors.rim = [0, 110, flange];

  // ---- gövde sapları ----
  const handleG = assembly("handle", AX.x, 74, 0.1);
  prismZ("handle.bracket", handleG, rrect(110.6, -14, 142, 14, 3), 110, 126, { material: "steel" });
  prismX("handle.grip", handleG, rrect(-12.5, 108, 12.5, 128, 6), 142, 228, { material: "rubber", details: { seams: [150, 220] } });
  const helperG = assembly("helper", [-1, 0, 0], 74, 0.12);
  prismZ("helper.bracket", helperG, rrect(-134, -16, -110.6, 16, 3), 112, 124, { material: "steel" });
  prismX("helper.grip", helperG, rrect(-19, 109, 19, 127, 6), -160, -134, { material: "rubber" });
  anchors.handle = [175, 0, 130];

  // ---- kapak: çevrilir (kilit), kalkar ----
  const lidTurn = hinge("lid.turn", root, [0, 0, 0], AX.z, [-90, 90]);
  const lidLift = slide("lid.lift", lidTurn, AX.z, 165);
  // conta kapağa takılıdır ama ayrılınca kapaktan az yükselir (arada kalır)
  const gasketG = assembly("gasket", AX.z, 82, 0.1, lidLift);
  for (let i = 0; i < N; i++) {
    const a0 = A0 + (i * TAU) / N;
    const a1 = a0 + TAU / N;
    prismZ(`gasket.${i}`, gasketG, sector(110.5, 100.5, a0, a1, 5, 0.12), flange + 0.2, gasket, { material: "signal", tone: "hi", crease: "faint" });
  }
  anchors.gasket = [0, 106, gasket - 2];
  const lidG = assembly("lid", AX.z, 175, 0, lidLift);
  round("lid.plate", lidG, up, gasket, gasket + 4, lidR, { material: "chrome", details: { seams: [gasket + 2] } });
  round("lid.dome", lidG, up, gasket + 4, 162, [lidR - 3.5, 72], { material: "chrome" });
  const lidTop = round("lid.top", lidG, up, 162, 164, [72, 70], { material: "steel" });
  plane(
    lidTop,
    [0, 0, 164.02],
    TOP.u,
    TOP.v,
    `<path class="iso-line" data-tone="mid" d="${ring(62, 64)}${ring(22, 40)}"/>` +
      `<path d="M-30 50A58 58 0 0 1 30 50" style="fill:none;stroke:#c94a3f;stroke-width:1.6"/><path d="M30 50l-5 -1.6 3 -4z" style="fill:#c94a3f"/>`,
    AX.z,
  );
  for (let i = 0; i < N; i++) {
    const a0 = A0 + (i * TAU) / N;
    const a1 = a0 + TAU / N;
    const am = (a0 + a1) / 2;
    const g = assembly(`skirt.${i}`, [Math.cos(am), Math.sin(am), -0.25], 34, 0.2, lidG);
    prismZ(`skirt.${i}`, g, sector(lidR, 117.4, a0, a1), 131, gasket - 0.15, { material: "chrome", tone: "hi", crease: "faint" });
  }
  // kapak sapı (+x): kilitliyken gövde sapının tam üstünde
  const lidHandleG = assembly("lid.handle", AX.x, 60, 0.12, lidG);
  prismZ("lid.handle.bracket", lidHandleG, rrect(119.9, -13, 150, 13, 3), 140, 151, { material: "steel" });
  prismX("lid.handle.grip", lidHandleG, rrect(-12, 139, 12, 156, 6), 150, 226, { material: "rubber", details: { seams: [156, 218] } });
  prismZ("lid.handle.button", lidHandleG, rrect(160, -6, 176, 6, 3), 156, 159.5, { material: "signal" });
  anchors.lidHandle = [170, 0, 150];
  anchors.lid = [0, 0, 158];

  // ---- ağırlıklı valf (düdük): boru kapakta, ağırlık buharla kalkar ----
  round("valve.pipe", lidG, up, 164, 176, 4.5, { material: "steel", details: { seams: [170] } });
  const valveLift = slide("valve.lift", lidG, AX.z, 14);
  const valveG = assembly("valve", AX.z, 70, 0, valveLift);
  round("valve.weight", valveG, up, 176, 193, [14.5, 12.5], {
    material: "gunmetal",
    details: { ribs: { s0: 178, s1: 191, count: 30, fade: [0.08, 0.55], seams: true, tone: "lo" } },
  });
  round("valve.cap", valveG, up, 193, 199, [10, 4.5], { material: "gunmetal" });
  anchors.valve = [0, 0, 186];

  // ---- emniyet valfi ----
  const safetyG = assembly("safety", AX.z, 46, 0.06, lidG);
  round("safety.seat", safetyG, upAt(-40, -20), 164, 169, [9, 8], { material: "brass" });
  round("safety.pin", safetyG, upAt(-40, -20), 169, 174, [4.2, 3.2], { material: "brass" });
  anchors.safety = [-40, -20, 170];

  // özellik pozları (sıra her açıda doğru kalsın diye build bunları da kanıtlar)
  for (let i = 0; i <= 6; i++) features.push({ "lid.turn": (-40 * i) / 6, "lid.lift": 0 });
  for (let i = 0; i <= 6; i++) features.push({ "lid.turn": -40, "lid.lift": (150 * i) / 6 });
  for (let i = 0; i <= 3; i++) features.push({ "valve.lift": (12 * i) / 3 });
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
