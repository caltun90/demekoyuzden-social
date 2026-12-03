// Amsterdam'da evler neden öne eğik? (12:00 Short, 3 Aralık 2026). Yeni görünüm + viral iskelet v1.
// Dünya: kanal boyunca dar, alınlıklı evler; hepsinin cephesi sokağa doğru öne yatık (abartılı çizildi).
// Evler -z yönünde dizilir, cepheler +x'e (sokağa ve kanala) bakar. En öndeki ev (z 0..-HW) kahraman evdir: yan duvarı yok,
// KESİT düzlemi z = 0. İçeride üç kat, arkada daracık ve dik merdiven boşluğu. Cephe bir grup: eğimi kare kare ayarlanır
// ("duvar dümdüz olsaydı" sahnesinde dikleşir, sonra yeniden öne yatar). Alınlığın tepesinde vinç kirişi ve kanca.
import * as THREE from 'three';
import { stoneTex, woodTex, painted, flat, rng, shade } from '/engine/src/paint.js';
import { Toon, PLUM, blinkAt, flap } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { kapakFontlari, kapakYazisi } from '/lib/kapak.js';
import { Parcaciklar } from '/engine/src/parcacik.js';

export const NAME = '2026-12-03-amsterdam';
export const FPS = 30;
export let DUR = 38;
export const CUES = [];

const S = smoother;
const ramp = (t, a, b) => S((t - a) / (b - a));
const lerp = (a, b, u) => a + (b - a) * u;
const V = (...a) => new THREE.Vector3(...a);
const backOut = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2;
let W, PF, T = {}, cast = {}, dyn = {};

function wordTimes(words) {
  const norm = s => s.toLocaleLowerCase('tr-TR').replace(/[^\p{L}\p{N}]/gu, '');
  return (w, n = 1) => { let k = 0; for (const x of words) if (norm(x.word) === norm(w) && ++k === n) return x.start; throw new Error('word not found: ' + w); };
}
function shadows(g) {
  g.traverse(o => {
    if (!o.isMesh || o.isInstancedMesh) return;
    if (o.material.isMeshLambertMaterial) o.receiveShadow = true;
    if (/Box|Cylinder|Extrude|Lathe|Sphere/.test(o.geometry.type) && !o.userData.noShadow) o.castShadow = true;
  });
}
function canvasTex(w, h, draw, rep) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); }
  return t;
}
function card(scene, w, h, draw, { pw = 512 } = {}) {
  const t = canvasTex(pw, Math.round(pw * h / w), draw);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, depthTest: false }));
  m.layers.set(1); m.renderOrder = 30; m.visible = false; scene.add(m); return m;
}
function roundCard(c, w, h) {
  c.fillStyle = '#fffaf0'; c.strokeStyle = PLUM; c.lineWidth = w * .025;
  c.beginPath(); c.roundRect(w * .03, h * .03, w * .94, h * .94, w * .07); c.fill(); c.stroke();
}
const box = (g, w, h, d, mat, x, y, z) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); g.add(m); return m; };

// ---------------------------------------------------------------- ölçüler
const DEPTH = 4.2, HW = 3.2, TH = 6.5 * Math.PI / 180;      // ev derinliği (x -DEPTH..0), kahraman evin eni, öne eğim
const F = [0, 2.9, 5.7], EAVE = 8.5, GAB = 2.8;             // kat döşemeleri, saçak, alınlık yüksekliği
const XS = -3.05;                                           // merdiven boşluğunun oda tarafı (boşluk x -4.1..XS)
const HOLE = { u0: .65, u1: 2.55, y0: 6.3, y1: 8.0 };        // ikinci kattaki gerçek pencere boşluğu (koltuk buradan girer)
const BEAM_Y = 10.25, BEAM_L = .75, WALL_T = .22;
const STREET = 3.4, CANAL = 13;
const beamEnd = th => V((WALL_T + BEAM_L) * Math.cos(th) + BEAM_Y * Math.sin(th), -(WALL_T + BEAM_L) * Math.sin(th) + BEAM_Y * Math.cos(th), -HW / 2);
const wallX = (y, th) => WALL_T / Math.cos(th) + y * Math.tan(th);       // cephenin dış yüzü, y yüksekliğinde

// ---------------------------------------------------------------- dokular
const skyTex = () => canvasTex(1024, 512, (c, w, h) => {
  const gr = c.createLinearGradient(0, 0, 0, h);
  gr.addColorStop(0, '#5a9ae6'); gr.addColorStop(.3, '#86bcf0'); gr.addColorStop(.5, '#cfe6f6'); gr.addColorStop(.56, '#e9eef0'); gr.addColorStop(1, '#b8c4c8'); c.fillStyle = gr; c.fillRect(0, 0, w, h);
  const R = rng(9);
  for (let i = 0; i < 16; i++) {
    const x = R() * w, y = h * (.3 + R() * .16), s = 26 + R() * 34;
    c.fillStyle = 'rgba(255,255,255,.9)';
    for (let k = 0; k < 5; k++) { c.beginPath(); c.ellipse(x + (k - 2) * s * .55, y + (k % 2) * s * .14, s * (.5 + R() * .25), s * .26, 0, 0, 6.29); c.fill(); }
  }
});
const waterTex = rep => canvasTex(512, 512, (c, w, h) => {
  c.fillStyle = '#4a858c'; c.fillRect(0, 0, w, h);
  const R = rng(5); c.lineCap = 'round';
  for (let i = 0; i < 240; i++) {
    const x = R() * w, y = R() * h, l = 10 + R() * 34;
    c.strokeStyle = R() < .6 ? 'rgba(210,240,240,.5)' : 'rgba(20,60,70,.35)'; c.lineWidth = 2 + R() * 3;
    c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + l / 2, y - 3, x + l, y); c.stroke();
  }
}, rep);
const tileTex = (base, rep) => canvasTex(256, 256, (c, w, h) => {
  c.fillStyle = base; c.fillRect(0, 0, w, h);
  for (let y = 0, r = 0; y < h; y += 32, r++) for (let x = (r % 2) * 16 - 32; x < w; x += 32) {
    c.fillStyle = shade(base, .84 + ((x * 7 + y * 13) % 5) * .06); c.beginPath(); c.roundRect(x + 1, y + 1, 30, 34, [0, 0, 12, 12]); c.fill();
    c.strokeStyle = shade(base, .55); c.lineWidth = 2; c.stroke();
  }
}, rep);
const pavTex = rep => stoneTex({ base: '#b9a08e', seam: '#7a6658', bw: 64, bh: 32, seed: 6, rep });

// alınlık silueti (metre): [0,0] sol alt, [w,0] sağ alt, saçak e, alınlık g
function gablePts(type, w, e, g) {
  const m = w / 2, R = [[w, e]];
  if (type === 'step') {
    const n = 4, sw = (m - .42) / n, sh = (g - .55) / n;
    for (let k = 1; k <= n; k++) { R.push([w - sw * (k - 1), e + sh * k]); R.push([w - sw * k, e + sh * k]); }
    R.push([m + .42, e + g]);
  } else if (type === 'neck') {
    const nx = m + Math.min(.8, w * .26);
    R.push([w, e + .3]);
    for (let k = 1; k <= 8; k++) { const a = k / 8 * Math.PI / 2; R.push([nx + (w - nx) * (1 - Math.sin(a)), e + .3 + (g * .5) * (1 - Math.cos(a))]); }
    R.push([nx, e + g - .5]); R.push([nx + .12, e + g - .5]); R.push([nx + .12, e + g - .36]);
    for (let k = 0; k <= 6; k++) { const a = k / 6 * Math.PI / 2; R.push([m + (nx + .12 - m) * Math.cos(a), e + g - .36 + .36 * Math.sin(a)]); }
  } else if (type === 'bell') {
    for (let k = 1; k <= 10; k++) { const u = k / 10, s = u * u * (3 - 2 * u); R.push([w - (m - .5) * (.25 * u + .75 * s), e + (g - .35) * u]); }
    for (let k = 0; k <= 6; k++) { const a = k / 6 * Math.PI / 2; R.push([m + .5 * Math.cos(a), e + g - .35 + .35 * Math.sin(a)]); }
  } else { R.push([m + .32, e + g - .5]); R.push([m + .32, e + g]); }
  const L = R.slice().reverse().map(([x, y]) => [w - x, y]).filter(([x], i) => !(i === 0 && Math.abs(x - m) < 1e-6));
  return [[0, 0], [w, 0], ...R, ...L];
}
// cephe resmi: tuğla, beyaz pencereler, kapı, alınlık kenarında beyaz taş şerit
function facadeTex({ w, H, e, pts, brick, rows, door, hole, seed = 1, trim = '#f3ede2' }) {
  const P = 112;
  const t = canvasTex(Math.round(w * P), Math.round(H * P), (c, cw, ch) => {
    const X = u => u * P, Y = y => ch - y * P, R = rng(seed);
    c.fillStyle = brick; c.fillRect(0, 0, cw, ch);
    for (let y = 0, r = 0; y < ch; y += 9, r++) {
      for (let x = (r % 2) * 14 - 28; x < cw; x += 28) { c.fillStyle = shade(brick, .86 + R() * .3); c.globalAlpha = .55; c.fillRect(x + 1, y + 1, 26, 7); }
      c.globalAlpha = .28; c.fillStyle = '#e8d8c8'; c.fillRect(0, y, cw, 1.4);
    }
    c.globalAlpha = 1;
    // alınlık kenarı
    c.strokeStyle = trim; c.lineWidth = P * .2; c.lineJoin = 'round'; c.beginPath();
    pts.slice(2).forEach(([x, y], i) => i ? c.lineTo(X(x), Y(y)) : c.moveTo(X(x), Y(y))); c.stroke();
    c.fillStyle = trim; c.fillRect(0, Y(e + .16), cw, P * .16);
    // çatı arası kapağı (alınlığın ortasında küçük kepenk)
    c.fillStyle = '#3d5a45'; c.strokeStyle = trim; c.lineWidth = 6; c.beginPath(); c.roundRect(X(w / 2 - .3), Y(e + 1.55), X(.6), P * .95, [P * .3, P * .3, 0, 0]); c.fill(); c.stroke();
    const win = (u0, y0, ww, wh, panes = 3) => {
      c.fillStyle = trim; c.fillRect(X(u0) - 7, Y(y0 + wh) - 7, X(ww) + 14, wh * P + 14);
      const gr = c.createLinearGradient(0, Y(y0 + wh), 0, Y(y0)); gr.addColorStop(0, '#2d4257'); gr.addColorStop(1, '#5d7f96'); c.fillStyle = gr; c.fillRect(X(u0), Y(y0 + wh), X(ww), wh * P);
      c.fillStyle = 'rgba(235,245,250,.28)'; c.beginPath(); c.moveTo(X(u0), Y(y0 + wh * .45)); c.lineTo(X(u0 + ww * .7), Y(y0 + wh)); c.lineTo(X(u0 + ww), Y(y0 + wh)); c.lineTo(X(u0), Y(y0 + wh * .15)); c.fill();
      c.strokeStyle = trim; c.lineWidth = 5; c.beginPath(); c.moveTo(X(u0 + ww / 2), Y(y0)); c.lineTo(X(u0 + ww / 2), Y(y0 + wh));
      for (let k = 1; k < panes; k++) { c.moveTo(X(u0), Y(y0 + wh * k / panes)); c.lineTo(X(u0 + ww), Y(y0 + wh * k / panes)); } c.stroke();
      c.fillStyle = shade(trim, .86); c.fillRect(X(u0) - 12, Y(y0) + 5, X(ww) + 24, 9);
    };
    for (const r of rows) {
      const n = r.n || 2, ww = r.ww || Math.min(.95, (w - .5) / n - .28), gap = (w - n * ww) / (n + 1);
      for (let k = 0; k < n; k++) {
        const u0 = gap + k * (ww + gap);
        if (door && r.y0 < 2 && u0 + ww > door.u0 - .1 && u0 < door.u1 + .1) continue;
        if (hole && r.y0 < hole.y1 && r.y0 + r.h > hole.y0) continue;
        win(u0, r.y0, ww, r.h);
      }
    }
    if (door) {
      c.fillStyle = trim; c.fillRect(X(door.u0) - 9, Y(2.75), X(door.u1 - door.u0) + 18, 2.75 * P);
      c.fillStyle = door.col || '#1f4a3a'; c.fillRect(X(door.u0), Y(2.1), X(door.u1 - door.u0), 2.1 * P);
      c.strokeStyle = shade(door.col || '#1f4a3a', .6); c.lineWidth = 5; for (const [a, b] of [[.12, 1.15], [1.3, 1.95]]) c.strokeRect(X(door.u0) + 14, Y(b), X(door.u1 - door.u0) - 28, (b - a) * P);
      c.fillStyle = '#e8c060'; c.beginPath(); c.arc(X(door.u1) - 16, Y(1.05), 6, 0, 6.29); c.fill();
      c.fillStyle = '#5d7f96'; c.fillRect(X(door.u0) + 4, Y(2.68), X(door.u1 - door.u0) - 8, .46 * P);
      c.fillStyle = '#d9d2c4'; c.fillRect(X(door.u0) - 22, Y(.12), X(door.u1 - door.u0) + 44, .12 * P);
    }
    if (hole) {    // açık pencerenin kasası ve iki yana açılmış kepenkler
      c.fillStyle = trim; c.fillRect(X(hole.u0) - 10, Y(hole.y1) - 10, X(hole.u1 - hole.u0) + 20, (hole.y1 - hole.y0) * P + 20);
      for (const s of [-1, 1]) { const u = s < 0 ? hole.u0 - .46 : hole.u1 + .06; c.fillStyle = '#b8323a'; c.fillRect(X(u), Y(hole.y1), X(.4), (hole.y1 - hole.y0) * P); c.strokeStyle = '#7a1f26'; c.lineWidth = 4; for (let k = 1; k < 9; k++) { c.beginPath(); c.moveTo(X(u), Y(hole.y0 + (hole.y1 - hole.y0) * k / 9)); c.lineTo(X(u + .4), Y(hole.y0 + (hole.y1 - hole.y0) * k / 9)); c.stroke(); } }
    }
  });
  t.repeat.set(1 / w, 1 / H); return t;
}
function facadeMesh(spec) {
  const { w, e, g, type, hole } = spec, H = e + g, pts = gablePts(type, w, e, g);
  const sh = new THREE.Shape(); pts.forEach(([x, y], i) => i ? sh.lineTo(x, y) : sh.moveTo(x, y)); sh.closePath();
  if (hole) { const p = new THREE.Path(); p.moveTo(hole.u0, hole.y0); p.lineTo(hole.u0, hole.y1); p.lineTo(hole.u1, hole.y1); p.lineTo(hole.u1, hole.y0); p.closePath(); sh.holes.push(p); }
  const geo = new THREE.ExtrudeGeometry(sh, { depth: WALL_T, bevelEnabled: false, curveSegments: 4 });
  const m = new THREE.Mesh(geo, [painted(facadeTex({ ...spec, H, pts })), flat(spec.trim || '#f3ede2')]);
  m.rotation.y = Math.PI / 2; return m;
}
function hoist(g, w, e, gab, len = BEAM_L) {     // vinç kirişi ve kanca (cephe grubunun içinde, cepheyle birlikte yatar)
  const y = e + gab - .55;
  box(g, len + .3, .14, .14, flat('#3a2a24'), WALL_T + len / 2 - .15, y, -w / 2);
  const hk = new THREE.Mesh(new THREE.TorusGeometry(.09, .025, 8, 14, Math.PI * 1.5), flat('#c9ccd4')); hk.position.set(WALL_T + len, y - .2, -w / 2); hk.rotation.z = Math.PI * .25; g.add(hk);
  return y;
}
// komşu ev: gövde yamuk prizma (arka duvar dik, ön yüz eğik), cephe eğik grup, beşik çatı
function house(root, { z0, w, e, g, type, brick, th, tilt = 0, seed, roof = '#8a4a3a' }) {
  const G = new THREE.Group(); G.position.set(0, 0, z0); G.rotation.x = tilt; root.add(G);
  const ps = new THREE.Shape(); ps.moveTo(-DEPTH, 0); ps.lineTo(0, 0); ps.lineTo(e * Math.tan(th), e); ps.lineTo(-DEPTH, e); ps.closePath();
  const body = new THREE.Mesh(new THREE.ExtrudeGeometry(ps, { depth: w, bevelEnabled: false }), flat(shade(brick, .8))); body.position.z = -w; G.add(body);
  const fg = new THREE.Group(); fg.rotation.z = -th; G.add(fg);
  const rows = [{ y0: .75, h: 1.75, n: 2 }, { y0: 3.3, h: 1.75, n: 2 }, { y0: 5.75, h: 1.55, n: 2 }]; if (e > 8.8) rows.push({ y0: e - 1.6, h: 1.2, n: 2 });
  const door = { u0: w - 1.25, u1: w - .4, col: ['#1f4a3a', '#7a1f26', '#23336e', '#2a2a2a'][seed % 4] };
  fg.add(facadeMesh({ w, e, g, type, brick, rows, door, seed }));
  hoist(fg, w, e, g, .6);
  const rs = new THREE.Shape(); rs.moveTo(0, 0); rs.lineTo(w, 0); rs.lineTo(w / 2, g * .78); rs.closePath();
  const rf = new THREE.Mesh(new THREE.ExtrudeGeometry(rs, { depth: DEPTH + e * Math.tan(th) - .15, bevelEnabled: false }), painted(tileTex(roof, [2, 2])));
  rf.rotation.y = Math.PI / 2; rf.position.set(-DEPTH, e, 0); G.add(rf);
  return G;
}

// eşyalar
function couch() {
  const g = new THREE.Group(), red = flat('#e2553f'), red2 = flat('#f07a5c'), leg = flat('#3a2a24');
  box(g, .8, .3, 1.6, red, 0, .27, 0); box(g, .2, .55, 1.6, red, -.3, .62, 0);
  for (const s of [-1, 1]) { box(g, .8, .24, .2, red, 0, .5, s * .7); box(g, .5, .12, .62, red2, .08, .47, s * .33); for (const q of [-1, 1]) box(g, .07, .12, .07, leg, q * .3, .06, s * .7); }
  return g;
}
function table() {
  const g = new THREE.Group(), w = flat('#f2c230'), l = flat('#d99a1e');
  box(g, .85, .1, 1.35, w, 0, .74, 0); for (const s of [-1, 1]) for (const q of [-1, 1]) box(g, .09, .7, .09, l, q * .33, .35, s * .57);
  return g;
}
function chair() {
  const g = new THREE.Group(), w = painted(woodTex({ base: '#d9a45e', plank: 64 }));
  box(g, .44, .05, .44, w, 0, .46, 0); box(g, .05, .5, .44, w, -.2, .74, 0); for (const s of [-1, 1]) for (const q of [-1, 1]) box(g, .05, .46, .05, w, q * .18, .23, s * .18);
  return g;
}
function sling(g, top, half) {      // askı ipleri: eşyanın iki ucundan düğüme
  const sl = new THREE.Group(); g.add(sl); g.userData.sl = sl;
  for (const s of [-1, 1]) { const len = Math.hypot(top, half); const r = new THREE.Mesh(new THREE.CylinderGeometry(.018, .018, len, 6), flat('#d9c9a0')); r.position.set(0, g.userData.topY + top / 2, s * half / 2); r.rotation.x = -s * Math.atan2(half, top); r.userData.noShadow = true; sl.add(r); }
}
function ropeMesh(scene) { const m = new THREE.Mesh(new THREE.CylinderGeometry(.02, .02, 1, 6), flat('#d9c9a0')); m.userData.noShadow = true; scene.add(m); return m; }
function link(m, a, b) { const d = b.clone().sub(a), len = d.length(); m.visible = len > .05; if (!m.visible) return; m.scale.y = len; m.position.copy(a).addScaledVector(d, .5); m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); }

// ---------------------------------------------------------------- dünya
function buildWorld(scene) {
  const g = new THREE.Group(); scene.add(g);
  const sky = new THREE.Mesh(new THREE.SphereGeometry(300, 32, 16), new THREE.MeshBasicMaterial({ map: skyTex(), side: THREE.BackSide, fog: false, depthWrite: false })); g.add(sky);
  // zemin: sokak, rıhtım, kanal
  const pav = new THREE.Mesh(new THREE.PlaneGeometry(60, 140), painted(pavTex([40, 180]))); pav.rotation.x = -Math.PI / 2; pav.position.set(STREET - 30, 0, -40); g.add(pav);
  box(g, .35, .9, 140, painted(stoneTex({ base: '#cfc6b8', seam: '#8a8072', bw: 96, bh: 48, rep: [1, 40] })), STREET + .17, -.33, -40);
  const water = new THREE.Mesh(new THREE.PlaneGeometry(CANAL - STREET, 140), painted(waterTex([3, 40]))); water.rotation.x = -Math.PI / 2; water.position.set((STREET + CANAL) / 2, -.55, -40); g.add(water);
  const far = new THREE.Mesh(new THREE.PlaneGeometry(40, 140), painted(pavTex([26, 180]))); far.rotation.x = -Math.PI / 2; far.position.set(CANAL + 20, 0, -40); g.add(far);
  // rıhtım babaları ve bir tekne
  for (let z = 6; z > -60; z -= 4.5) { const b = new THREE.Mesh(new THREE.CylinderGeometry(.09, .11, .7, 8), flat('#7a2a22')); b.position.set(STREET - .25, .35, z); g.add(b); }
  const boat = new THREE.Group(); boat.position.set(6.2, -.5, -15); g.add(boat);
  box(boat, 2.2, .6, 7, flat('#2d5a6a'), 0, .2, 0); box(boat, 1.7, .9, 3.6, flat('#f3ede2'), 0, .9, .6); box(boat, 1.9, .1, 3.9, flat('#b8323a'), 0, 1.4, .6);
  // ağaçlar (rıhtım kenarı, kahraman evin ilerisinde) ve arka bahçe ağacı
  const tree = (x, z, s = 1) => { const t = new THREE.Mesh(new THREE.CylinderGeometry(.11 * s, .16 * s, 5.2 * s, 8), flat('#5a4636')); t.position.set(x, 2.6 * s, z); g.add(t);
    for (const [dx, dy, dz, r] of [[0, 0, 0, 1.5], [.9, -.5, .4, 1.0], [-.8, -.3, -.5, 1.1]]) { const c = new THREE.Mesh(new THREE.SphereGeometry(r * s, 12, 10), flat(r > 1.2 ? '#d9a23a' : '#c9862e')); c.position.set(x + dx * s, (6 + dy) * s, z + dz * s); g.add(c); } };
  tree(STREET - .5, -15); tree(STREET - .5, -33); tree(STREET - .5, -51); tree(-7.2, -2.2, 1.15);
  box(g, 6, 2.2, .25, painted(stoneTex({ base: '#8f5a3c', seam: '#5a3a2a', bw: 48, bh: 24, rep: [4, 2] })), -DEPTH - 3, 1.1, -.4);     // arka bahçe duvarı
  // komşu evler
  const R = rng(4), PAL = ['#7a3f34', '#4a3a36', '#9a5a3c', '#3a4440', '#a0563e', '#6b4a3a', '#34383e', '#8a4838'], TY = ['step', 'bell', 'neck', 'spout', 'neck', 'bell', 'step'];
  let z = -HW, i = 0; dyn.row = new THREE.Group(); g.add(dyn.row);
  while (z > -64) {
    const w = 2.7 + R() * .9, e = 7.6 + R() * 2.6;
    house(dyn.row, { z0: z, w, e, g: 2.2 + R() * .9, type: TY[i % TY.length], brick: PAL[i % PAL.length], th: (4 + R() * 6) * Math.PI / 180, tilt: (R() - .5) * .05, seed: 20 + i, roof: i % 2 ? '#4a4f58' : '#8a4a3a' });
    z -= w; i++;
  }
  // bisiklet (komşunun duvarına dayalı)
  const bike = new THREE.Group(); bike.position.set(.55, 0, -4.9); bike.rotation.x = .16; dyn.row.add(bike);
  for (const s of [-1, 1]) { const wh = new THREE.Mesh(new THREE.TorusGeometry(.33, .025, 8, 20), flat('#2a2a2a')); wh.rotation.y = Math.PI / 2; wh.position.set(0, .36, s * .52); bike.add(wh); }
  const tube = (a, b, col = '#2b6fc8') => { const m = new THREE.Mesh(new THREE.CylinderGeometry(.022, .022, 1, 6), flat(col)); link(m, V(...a), V(...b)); bike.add(m); };
  tube([0, .36, .52], [0, .82, .2]); tube([0, .36, -.52], [0, .8, -.25]); tube([0, .82, .2], [0, .8, -.25]); tube([0, .36, .52], [0, .4, -.05]); tube([0, .4, -.05], [0, .8, -.25]); tube([0, .4, -.05], [0, .82, .2]);
  tube([0, .8, -.25], [0, 1.0, -.3], '#2a2a2a'); tube([-.2, 1.0, -.3], [.2, 1.0, -.3], '#2a2a2a'); box(bike, .1, .05, .22, flat('#3a2a24'), 0, .88, .24);

  // ---------------- kahraman ev: kesit (z = 0 açık)
  const H = new THREE.Group(); g.add(H);
  const plaster = flat('#efe6d6');
  box(H, .22, EAVE, HW, flat('#e9dccb'), -DEPTH - .11, EAVE / 2, -HW / 2);                                          // arka duvar
  // karşı yan duvar: her katta ayrı duvar kâğıdı
  const far2 = canvasTex(512, 1024, (c, w, h) => {
    const cols = ['#e9d7b8', '#bfd9d2', '#e8c4b8'], Y = y => h - y / EAVE * h;
    F.forEach((f, k) => { const top = k < 2 ? F[k + 1] : EAVE; c.fillStyle = cols[k]; c.fillRect(0, Y(top), w, Y(f) - Y(top));
      c.strokeStyle = shade(cols[k], .9); c.lineWidth = 6; for (let x = 12; x < w; x += 34) { c.beginPath(); c.moveTo(x, Y(top)); c.lineTo(x, Y(f)); c.stroke(); }
      c.fillStyle = '#f7f1e6'; c.fillRect(0, Y(f) - 16, w, 16); });
    // tablolar
    for (const [x, y, s, col] of [[330, 1.7, 46, '#5d7f96'], [360, 4.6, 40, '#d9a23a'], [300, 7.4, 36, '#7fb07a']]) { c.fillStyle = '#6a4a30'; c.fillRect(x - s - 7, Y(y) - s * .7 - 7, s * 2 + 14, s * 1.4 + 14); c.fillStyle = col; c.fillRect(x - s, Y(y) - s * .7, s * 2, s * 1.4); c.fillStyle = 'rgba(255,255,255,.5)'; c.beginPath(); c.arc(x + s * .4, Y(y) - s * .2, s * .22, 0, 6.29); c.fill(); }
  });
  const fw = new THREE.Mesh(new THREE.PlaneGeometry(DEPTH + 1.1, EAVE), new THREE.MeshBasicMaterial({ map: far2, color: '#e8e4ee' })); fw.position.set(-DEPTH + (DEPTH + 1.1) / 2, EAVE / 2, -HW + .03); H.add(fw);
  // zemin kat döşemesi ve üst döşemeler (ucu cepheye kadar uzar: frame içinde ölçeklenir)
  const wood = painted(woodTex({ base: '#b9824a', plank: 40, rep: [3, 2] }));
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(DEPTH, HW), wood); fl.rotation.x = -Math.PI / 2; fl.position.set(-DEPTH / 2, .02, -HW / 2); H.add(fl);
  dyn.slabs = [];
  for (const y of [F[1], F[2], EAVE]) { const geo = new THREE.BoxGeometry(1, .18, HW); geo.translate(.5, 0, 0); const s = new THREE.Mesh(geo, y === EAVE ? plaster : wood); s.position.set(XS, y - .09, -HW / 2); s.userData.y = y; H.add(s); dyn.slabs.push(s); }
  box(H, 1.05, .18, HW, plaster, XS - .52, EAVE - .09, -HW / 2);
  // merdiven boşluğu: ince bölme duvar ve zikzak dik merdivenler
  for (const [y0, y1] of [[0, F[1] - .18], [F[1], F[2] - .18], [F[2], EAVE - .18]]) box(H, .1, y1 - y0 - 2.05, HW - .1, plaster, XS + .05, (y0 + 2.05 + y1) / 2, -HW / 2);
  for (const [y0, y1] of [[0, F[1] - .18], [F[1], F[2] - .18], [F[2], EAVE - .18]]) box(H, .1, y1 - y0, HW - 1.5, plaster, XS + .05, (y0 + y1) / 2, -HW / 2 - .7);
  dyn.flights = [];
  const stepMat = painted(woodTex({ base: '#8a5a32', plank: 32 }));
  [[-3.18, F[0], -4.02, F[1]], [-4.02, F[1], -3.18, F[2]]].forEach(([xa, ya, xb, yb]) => {
    const n = 10, sh = new THREE.Shape(), dx = (xb - xa) / n, dy = (yb - ya) / n;
    sh.moveTo(xa, ya); for (let k = 0; k < n; k++) { sh.lineTo(xa + dx * k, ya + dy * (k + 1)); sh.lineTo(xa + dx * (k + 1), ya + dy * (k + 1)); }
    sh.lineTo(xb, yb - .22); sh.lineTo(xa + dx * .6, ya - .0); sh.closePath();
    const m = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: .85, bevelEnabled: false }), stepMat); m.position.z = -1.0; H.add(m);
    dyn.flights.push([xa, ya, xb, yb]);
  });
  box(H, .5, .14, .9, stepMat, -3.85, F[1] - .07, -.57);
  // taşınma kolileri
  const cb = flat('#c9a36a');
  box(H, .6, .5, .6, cb, -1.0, .27, -2.3); box(H, .5, .42, .5, cb, -1.05, .73, -2.3); box(H, .7, .5, .6, cb, -1.9, F[1] + .25, -2.2); box(H, .55, .45, .5, cb, -.8, F[1] + .22, -2.4);
  // çatı
  const rs = new THREE.Shape(); rs.moveTo(0, 0); rs.lineTo(HW, 0); rs.lineTo(HW / 2, GAB * .74); rs.closePath();
  const rf = new THREE.Mesh(new THREE.ExtrudeGeometry(rs, { depth: DEPTH + .7, bevelEnabled: false }), painted(tileTex('#a0563e', [2.5, 2]))); rf.rotation.y = Math.PI / 2; rf.position.set(-DEPTH - .1, EAVE, 0); H.add(rf);
  // cephe (eğimi ayarlanabilir grup)
  const fg = new THREE.Group(); H.add(fg); dyn.facade = fg;
  fg.add(facadeMesh({ w: HW, e: EAVE, g: GAB, type: 'neck', brick: '#b85a3e', rows: [{ y0: .8, h: 1.8, n: 2, ww: .9 }, { y0: 3.45, h: 1.75, n: 2, ww: .95 }, { y0: 6.3, h: 1.7, n: 2 }], door: { u0: 1.2, u1: 2.1, col: '#1f4a3a' }, hole: HOLE, seed: 7 }));
  hoist(fg, HW, EAVE, GAB, BEAM_L);
  // ışık
  const L = new THREE.Group();
  L.add(new THREE.HemisphereLight('#cfe0ff', '#8a7a70', 1.75));
  const sun = new THREE.DirectionalLight('#ffe2b0', 3.0); sun.position.set(13, 22, 15); sun.target.position.set(0, 3, -5); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -18, right: 18, top: 18, bottom: -10, near: 1, far: 80 }); sun.shadow.bias = -.0008; sun.shadow.radius = 3; L.add(sun); L.add(sun.target);
  dyn.sunDir = V(-13, -22, -15).normalize();
  scene.add(L);
  shadows(g);
}

export const LOOK = {
  sen: { hair: '#3a2a24', cloth: '#27b0a8', collar: true, pocket: true, height: 1.6, headW: 276, headH: 258 },
  nak: { hair: '#d9b24a', mustache: '#c9982e', cloth: '#f08a24', buttons: '#fff3d0', collar: true, pocket: true, height: 1.78, headW: 294, headH: 266 },
};

// ---------------------------------------------------------------- kamera
const WIDE = { pos: [7.6, 2.3, 9.6], look: [-.7, 5.2, -1.8], fov: 56 };
const PROF = { pos: [-.75, 5.4, 15.2], look: [-.75, 5.4, 0], fov: 50 };
const STR = { pos: [7.2, 1.55, .6], look: [.4, 1.6, -1.4], fov: 50 };
const LOW = { pos: [-2.5, 1.95, 7.6], look: [-2.6, 1.95, 0], fov: 48 };
const NAKC = { pos: [3.5, 1.6, -1.8], look: [.75, 1.48, -2.55], fov: 40 };
function cameraPath() {
  const keys = [
    { t: 0, ...WIDE, creep: .3, drift: .03 },
    { t: T.bilerek + .22, dur: .26, move: 'whip', ...PROF, creep: .25, drift: 0 },                                                          // kesit: cephe öne yatık
    { t: T.l2 + .12, dur: .3, move: 'whip', ...STR, creep: .1, drift: .02 },
    { t: T.l3 + .1, dur: .3, move: 'whip', ...LOW, creep: .25, drift: .01 },
    { t: T.l4 + .05, dur: .28, move: 'whip', ...NAKC, creep: .3, drift: .02 },
    { t: T.l5 + .1, dur: .3, move: 'whip', pos: [-2.5, 2.3, 7.2], look: [-2.7, 2.3, 0], fov: 48, creep: .25, drift: .01 },
    { t: T.l6 + .05, dur: .28, move: 'whip', pos: [3.1, 1.6, -1.9], look: [.75, 1.5, -2.55], fov: 40, creep: .35, drift: .02 },
    { t: T.l7 + .1, dur: .3, move: 'whip', pos: [5.7, 1.6, 2.1], look: [.55, 1.25, -1.5], fov: 46, creep: .2, drift: .03 },
    { t: T.l8 + .05, dur: .28, move: 'whip', ...NAKC, creep: .25, drift: .02 },
    { t: T.catiyi + .55, dur: .7, pos: [4.6, 5.0, 1.6], look: [1.5, 9.9, -1.6], fov: 44, creep: .25, drift: .02 },                           // yukarı: alınlık ve kanca
    { t: T.koltuk + .12, dur: .3, move: 'whip', pos: [7.2, 3.2, 8.8], look: [-.5, 5.4, -1.7], fov: 54, creep: .22, drift: .03 },             // koltuk yükseliyor
    { t: T.l10 + .12, dur: .3, move: 'whip', pos: [8.6, 2.0, 4.5], look: [.6, 5.4, -11], fov: 56, creep: .25, drift: .05 },                  // dar evler sırası
    { t: T.merdivenler + .1, dur: .28, move: 'whip', pos: [-3.2, 3.9, 6.8], look: [-3.4, 3.9, 0], fov: 46, creep: .3, drift: .01 },         // daracık merdiven
    { t: T.l11 + .1, dur: .3, move: 'whip', ...PROF, creep: .05, drift: 0 },
    { t: T.l12 + .2, dur: .6, pos: [-.3, 4.9, 13.6], look: [-.3, 4.9, 0], fov: 50, creep: .06, drift: 0 },
    { t: T.l14 + .1, dur: .3, move: 'whip', ...STR, creep: .1, drift: .02 },
    { t: T.l15 + .2, dur: .4, move: 'whip', ...WIDE, creep: .3, drift: .03 },                                                                 // döngü: ilk planın kadrajı
  ];
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(T.zar + .05, .3); cp.kick(T.zor + .05, .3); cp.kick(T.sikisip + .1, .6);
  for (const b of T.bumps) cp.kick(b, .45);
  for (const b of T.hits) cp.kick(b, .6);
  return cp;
}

export async function setup(ctx) {
  W = wordTimes(ctx.words);
  DUR = Math.ceil((ctx.words[ctx.words.length - 1].end + .7) * FPS) / FPS;
  const lines = [1.65, 4.66, 7.39, 9.28, 11.52, 13.77, 16.01, 18.76, 21.87, 24.21, 26.86, 30.11, 32.76, 35.47];
  Object.assign(T, {
    bilerek: W('bilerek'), l2: W("Amsterdam'da"), nak2: W('nakliyeci'), l3: W('Sandalyeyi'), zar: W('zar'), zor: W('zor'), l4: W('Nakliyeci', 2), kolay: W('Kolay'),
    l5: W('Masayı'), sikisip: W('sıkışıp'), l6: W('Nakliyeci', 3), hic: W('Hiç'), l7: W('Sıra'), kapidan: W('kapıdan'), girmiyor: W('girmiyor'),
    l8: W('Nakliyeci', 4), sessizce: W('sessizce'), catiyi: W('çatıyı'), l9: W('Çatıda'), koltuk: W('koltuk'), pencereden: W('pencereden'), giriyor: W('giriyor'),
    l10: W('Çünkü'), merdivenler: W('merdivenler'), l11: W('Duvar'), dumduz: W('dümdüz'), koltuk2: W('koltuk', 2), camlara: W('camlara'), carpardi: W('çarpardı'),
    l12: W('Ustalar'), one: W('öne'), yuk: W('yük'), uzakta: W('uzakta'), l13: W('Tıpkı'), l14: W('Yani'), esyana: W('eşyana'), l15: W('O'),
  });
  T.hookEnd = T.l2 - .08;
  T.bumps = [T.kapidan + .12, W('bile') + .08, T.girmiyor + .15];
  T.hits = [T.camlara + .1, T.carpardi + .12, T.carpardi + .5];
  const { scene } = ctx;
  scene.background = new THREE.Color('#cfe6f6');
  scene.fog = new THREE.Fog('#d6e6f0', 55, 170);
  await kapakFontlari();
  buildWorld(scene);
  dyn.couch = couch(); dyn.couch.userData.topY = .9; sling(dyn.couch, .7, 1.4); scene.add(dyn.couch);
  dyn.table = table(); dyn.table.userData.topY = .78; sling(dyn.table, .7, 1.1); scene.add(dyn.table);
  dyn.chair = chair(); scene.add(dyn.chair);
  shadows(dyn.couch); shadows(dyn.table); shadows(dyn.chair);
  dyn.rope1 = ropeMesh(scene); dyn.rope2 = ropeMesh(scene);
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  // çarpma yıldızı
  dyn.star = card(scene, 1.5, 1.5, (c, w, h) => {
    c.fillStyle = '#ffd23a'; c.strokeStyle = PLUM; c.lineWidth = w * .035; c.lineJoin = 'round'; c.beginPath();
    for (let k = 0; k < 20; k++) { const a = k * Math.PI / 10, r = w * (k % 2 ? .24 : .46); c.lineTo(w / 2 + Math.cos(a) * r, h / 2 + Math.sin(a) * r); } c.closePath(); c.fill(); c.stroke();
    c.fillStyle = '#ff6b5a'; c.beginPath(); for (let k = 0; k < 16; k++) { const a = k * Math.PI / 8 + .2, r = w * (k % 2 ? .1 : .22); c.lineTo(w / 2 + Math.cos(a) * r, h / 2 + Math.sin(a) * r); } c.closePath(); c.fill();
  });
  // boşluk oku (yük ile duvar arası)
  dyn.arrow = card(scene, 1.6, .6, (c, w, h) => {
    c.strokeStyle = PLUM; c.fillStyle = '#3fbf7a'; c.lineWidth = h * .09; c.lineJoin = 'round'; c.beginPath();
    c.moveTo(w * .04, h / 2); c.lineTo(w * .22, h * .14); c.lineTo(w * .22, h * .36); c.lineTo(w * .78, h * .36); c.lineTo(w * .78, h * .14); c.lineTo(w * .96, h / 2); c.lineTo(w * .78, h * .86); c.lineTo(w * .78, h * .64); c.lineTo(w * .22, h * .64); c.lineTo(w * .22, h * .86); c.closePath(); c.fill(); c.stroke();
  });
  // sepet kartı: balkondan sepet sarkıtan kol
  dyn.sepet = card(scene, 2.4, 3.0, (c, w, h) => {
    roundCard(c, w, h); c.save(); c.beginPath(); c.roundRect(w * .05, h * .04, w * .9, h * .92, w * .06); c.clip();
    c.fillStyle = '#bfe0f4'; c.fillRect(0, 0, w, h);
    c.fillStyle = '#f0d9b0'; c.fillRect(0, 0, w * .36, h); c.strokeStyle = PLUM; c.lineWidth = w * .012; c.beginPath(); c.moveTo(w * .36, 0); c.lineTo(w * .36, h); c.stroke();
    c.fillStyle = '#5d7f96'; c.fillRect(w * .1, h * .08, w * .18, h * .2); c.strokeRect(w * .1, h * .08, w * .18, h * .2); c.fillRect(w * .1, h * .62, w * .18, h * .2); c.strokeRect(w * .1, h * .62, w * .18, h * .2);
    // balkon
    c.fillStyle = '#d9d2c4'; c.fillRect(w * .3, h * .4, w * .26, h * .035); c.strokeRect(w * .3, h * .4, w * .26, h * .035);
    c.lineWidth = w * .014; for (let k = 0; k < 5; k++) { c.beginPath(); c.moveTo(w * (.38 + k * .042), h * .4); c.lineTo(w * (.38 + k * .042), h * .29); c.stroke(); }
    c.beginPath(); c.moveTo(w * .36, h * .29); c.lineTo(w * .57, h * .29); c.stroke();
    // yumurta kafa ve öne uzanan kol
    c.fillStyle = '#8a5fc0'; c.beginPath(); c.roundRect(w * .39, h * .24, w * .1, h * .16, w * .04); c.fill(); c.stroke();
    c.fillStyle = '#ffffff'; c.beginPath(); c.ellipse(w * .44, h * .19, w * .075, h * .055, 0, 0, 6.29); c.fill(); c.stroke();
    c.fillStyle = PLUM; c.beginPath(); c.arc(w * .47, h * .185, w * .011, 0, 6.29); c.arc(w * .425, h * .185, w * .011, 0, 6.29); c.fill();
    c.lineCap = 'round'; c.lineWidth = w * .028; c.beginPath(); c.moveTo(w * .47, h * .27); c.lineTo(w * .76, h * .25); c.stroke();
    // ip ve sepet
    c.strokeStyle = '#8a6a3a'; c.lineWidth = w * .012; c.beginPath(); c.moveTo(w * .76, h * .25); c.lineTo(w * .76, h * .7); c.stroke();
    c.strokeStyle = PLUM; c.fillStyle = '#d9a45e'; c.lineWidth = w * .014; c.beginPath(); c.moveTo(w * .66, h * .72); c.lineTo(w * .86, h * .72); c.lineTo(w * .83, h * .84); c.lineTo(w * .69, h * .84); c.closePath(); c.fill(); c.stroke();
    c.beginPath(); c.arc(w * .76, h * .72, w * .08, Math.PI, 0); c.stroke();
    c.fillStyle = '#e8b86a'; c.beginPath(); c.ellipse(w * .76, h * .715, w * .07, h * .022, -.2, 0, 6.29); c.fill(); c.stroke();
    // boşluk oku
    c.strokeStyle = '#3fbf7a'; c.lineWidth = w * .022; c.beginPath(); c.moveTo(w * .4, h * .56); c.lineTo(w * .72, h * .56); c.moveTo(w * .45, h * .535); c.lineTo(w * .4, h * .56); c.lineTo(w * .45, h * .585); c.moveTo(w * .67, h * .535); c.lineTo(w * .72, h * .56); c.lineTo(w * .67, h * .585); c.stroke();
    c.restore();
  }, { pw: 720 });
  PF = new Parcaciklar(scene);
  PF.ekle('toz', { t: T.bumps[2], pos: [.9, 0, -1.2], olcek: 1.2 });
  PF.ekle('konfeti', { t: T.giriyor + .22, pos: [.9, 7.4, -1.6], olcek: .9 });
  dyn.cam = cameraPath();
  const cue = (t, type, extra = {}) => CUES.push({ t: +t.toFixed(3), type, ...extra });
  for (const k of ['bilerek', 'l2', 'l3', 'l4', 'l5', 'l6', 'l7', 'l8', 'koltuk', 'l10', 'merdivenler', 'l11', 'l14', 'l15']) cue(T[k] - .05, 'whoosh');
  cue(T.zar + .05, 'scrape', { dur: .5 }); cue(T.sikisip + .1, 'boom'); cue(T.l6 + .45, 'laugh', { dur: 1.5 });
  for (const b of T.bumps) cue(b, 'boom'); for (const b of T.hits) cue(b, 'boom');
  cue(T.koltuk + .2, 'rise', { dur: 1.0 }); cue(T.giriyor + .22, 'shimmer'); cue(T.one, 'scrape', { dur: .5 });
}

const TINT = [1, .99, .97];
const fit = (cam, ref) => Math.tan(cam.fov * Math.PI / 360) / Math.tan(ref * Math.PI / 360);
function setLean(th) {
  dyn.facade.rotation.z = -th;
  for (const s of dyn.slabs) s.scale.x = Math.max(.1, -XS + s.userData.y * Math.tan(th) - .02);
}
// asılı eşya: kirişin ucundan şakülünde sarkar; sw = salınım (x kayması), y = alt hizası
function hang(obj, B, y, sw = 0, rot = 0) {
  obj.visible = true; obj.userData.sl.visible = true; obj.position.set(B.x + sw, y, B.z); obj.rotation.set(0, rot, -sw * .25);
  link(dyn.rope1, B, V(B.x + sw, y + obj.userData.topY + .7, B.z));
}

export function frame(t, ctx) {
  const { cam } = ctx;
  const cp = dyn.cam.apply(cam, t);
  PF.guncelle(t);
  const bl = (seed, ...swaps) => blinkAt(t, seed, swaps, FPS);
  for (const c of Object.values(cast)) c.hide();
  for (const m of [dyn.star, dyn.arrow, dyn.sepet]) { m.visible = false; m.quaternion.copy(cam.quaternion); }
  dyn.rope1.visible = dyn.rope2.visible = false;
  const draw = (k, x, y, z, p) => { const c = cast[k]; c.show(); c.place(x, y, z, cam, TINT); c.castFrom(dyn.sunDir, true); c.draw({ lit: 1, shade: '#dfe3f4', rim: { color: '#ffe2b0', a: .3 }, ...p }); };
  const pull = Math.sin(t * 9);                               // ip çekme ritmi

  // ---- cephenin eğimi: "dümdüz olsaydı" sahnesinde dikleşir, "öne yatık" denince geri yatar
  let th = TH;
  if (t > T.l11 && t < T.l14) th = TH * (1 - ramp(t, T.dumduz - .05, T.dumduz + .4)) + TH * backOut(Math.min(1, Math.max(0, (t - T.one + .05) / .55)));
  setLean(th);
  dyn.row.visible = !(t > T.l11 - .12 && t < T.l14 - .12);          // kesit sahnesinde komşu cepheler karışıklık yapmasın
  const B = beamEnd(th);

  // ---- eşyalar
  const C = dyn.couch, TB = dyn.table, CH = dyn.chair;
  C.visible = TB.visible = CH.visible = true; C.userData.sl.visible = TB.userData.sl.visible = false; C.rotation.set(0, 0, 0); TB.rotation.set(0, 0, 0); CH.rotation.set(0, 0, 0);
  const street = () => { C.position.set(2.45, 0, 1.1); C.rotation.y = .5; TB.position.set(2.6, 0, -3.3); CH.position.set(1.9, 0, -3.9); CH.rotation.y = -.6; };
  street();
  const inside = () => { C.position.set(-1.25, F[2] + .02, -1.6); C.rotation.set(0, Math.PI, 0); };
  const nakPull = (x, z, look = -.3, expr = 'focused') => {
    draw('nak', x, 0, z, { expr, look, lookY: -.5, blink: bl(5), armR: [150 + pull * 14, 12], armL: [128 - pull * 14, 20], bob: -Math.abs(pull) * 4 });
    link(dyn.rope2, B, V(x - .1, 1.75, z));
  };

  if (t < T.hookEnd + .05) {
    // KAPAK ve kanca: koltuk iple asılı, cepheler öne eğik
    const sw = Math.sin(t * 2.4) * .1;
    hang(C, B, 3.9 + ramp(t, 0, 1.6) * .5, sw);
    nakPull(2.55, -.3);
    draw('sen', 1.2, 0, .55, { expr: 'surprised', look: -.2, lookY: -.75, blink: 0, armR: [150, 20], armL: [30, 30] });
  } else if (t < T.l3 + .05) {
    // 2. satır: sokakta, sandalye başının üstünde kapıya yürüyorsun; nakliyeci kapıda izliyor
    const u = ramp(t, T.l2, T.l3), x = 1.9, z = lerp(-.05, -.85, u), step = Math.sin(t * 11);
    draw('sen', x, 0, z, { expr: 'smile', look: -.5, blink: bl(2), armR: [168, 8], armL: [168, 8], bob: -Math.abs(step) * 5 });
    CH.position.set(x, 1.72 - Math.abs(step) * .02, z); CH.rotation.set(0, .5, .08 * step);
    const watch = t > T.nak2 - .1;
    draw('nak', .78, 0, -2.65, { expr: 'smug', look: .7, blink: bl(5, T.nak2), armR: [38, -128], armL: [38, -128], lid: watch ? .1 : 0, brow: watch ? .4 : 0 });
  } else if (t < T.l4 + .05) {
    // 3. satır: dik ve dar merdivende sandalye duvarlara sürtünüyor
    const [xa, ya, xb, yb] = dyn.flights[0], u = lerp(.12, .52, ramp(t, T.l3 + .1, T.l4)), x = lerp(xa, xb, u) + .05, y = lerp(ya, yb, u);
    const scr = t > T.zar ? Math.sin(t * 34) * .035 : 0;
    draw('sen', x, y, -.5, { expr: t > T.zar ? 'worried' : 'focused', look: -.3, lookY: -.4, blink: bl(2, T.zar), armR: [166, 8], armL: [166, 8], sweat: t > T.zar ? 1 : 0, bob: scr * 60 });
    CH.position.set(x + scr, y + 1.7, -.5); CH.rotation.set(0, 0, .5 + scr * 2);
  } else if (t < T.l5 + .05) {
    // 4. satır: nakliyeci kıkırdıyor
    const talk = t > T.kolay - .05, gig = Math.abs(Math.sin(t * 14));
    draw('nak', .78, 0, -2.65, { expr: talk ? 'grin' : 'smug', mouth: talk ? flap(ctx.env, t, FPS) : .25 * gig, look: .55, blink: bl(5, T.kolay), armR: talk ? [120, 40] : [38, -128], armL: [38, -128], bob: -gig * 5, laughMarks: talk ? 0 : .5 });
  } else if (t < T.l6 + .05) {
    // 5. satır: masa merdivende sıkışıyor
    const [xa, ya, xb, yb] = dyn.flights[0], stuck = t > T.sikisip + .1, u = stuck ? .5 : lerp(.15, .5, ramp(t, T.l5 + .1, T.sikisip + .1));
    const x = lerp(xa, xb, u) + .05, y = lerp(ya, yb, u), push = stuck ? Math.max(0, Math.sin((t - T.sikisip) * 16)) * .04 : 0;
    draw('sen', x, y, -.5, { expr: stuck ? 'angry' : 'focused', look: -.2, lookY: -.6, blink: bl(2, T.sikisip), armR: [170, 5], armL: [170, 5], sweat: stuck ? 1 : 0, bob: -push * 120 });
    TB.position.set(-3.58, y + 1.55 + push, -.55); TB.rotation.set(0, Math.PI / 2, stuck ? -.95 : -.75);
  } else if (t < T.l7 + .05) {
    // 6. satır: kahkaha
    const talk = t > T.hic - .05, h = Math.abs(Math.sin(t * 13));
    draw('nak', .78, 0, -2.65, { expr: 'laugh', mouth: talk ? .4 + .6 * flap(ctx.env, t, FPS) : .5 + .5 * h, laughMarks: .9, look: .5, blink: 0, armR: [150, 20], armL: [100, 120], bob: -h * 11, tilt: Math.sin(t * 6.5) * 4 });
  } else if (t < T.l8 + .05) {
    // 7. satır: koltuk kapıdan girmiyor
    let bump = 0; for (const b of T.bumps) if (t >= b - .12) bump = Math.max(bump, t < b ? (t - b + .12) / .12 : Math.max(0, 1 - (t - b) / .22));
    const cx = .98 - bump * .22;
    C.position.set(cx, 0, -1.65); C.rotation.set(0, 0, bump * .04);
    draw('sen', cx + .78, 0, -1.0, { expr: bump > .3 ? 'angry' : 'worried', look: -.75, blink: bl(2, T.kapidan), armL: [84, 6], armR: [50, 80], sweat: t > T.kapidan ? 1 : 0, lean: -9 - bump * 5, bob: bump * 5 });
  } else if (t < T.koltuk + .1) {
    // 8. satır ve 9. satırın başı: nakliyeci gülmüyor, çatıyı gösteriyor; kamera kancaya çıkar
    const pt = ramp(t, T.sessizce + .25, T.catiyi + .1);
    draw('nak', .78, 0, -2.65, { expr: pt > .5 ? 'smug' : 'focused', look: pt > .5 ? .15 : .45, lookY: -.55 * pt, blink: bl(5, T.l8 + .2, T.catiyi), armR: [lerp(14, 172, pt), lerp(8, 4, pt)], armL: [16, 8] });
    C.position.set(.98, 0, -1.65);
  } else if (t < T.l10 + .05) {
    // 9. satır: koltuk iple yükselir, pencereden girer
    const up = ramp(t, T.koltuk + .15, T.pencereden + .1), inn = ramp(t, T.pencereden + .12, T.giriyor + .22);
    const y = lerp(.05, HOLE.y0 + .12, up), sw = Math.sin(t * 5) * .06 * (1 - inn);
    if (inn <= 0) hang(C, B, y, sw);
    else { C.visible = true; C.position.set(lerp(B.x, -1.25, inn), lerp(y, F[2] + .02, S(inn * 1.2 - .2)), -1.6); C.rotation.set(0, Math.PI * inn, 0); link(dyn.rope1, B, V(lerp(B.x, wallX(7.6, th) + .1, Math.min(1, inn * 2)), y + 1.6, -1.6)); }
    nakPull(2.8, -.3, -.3, inn > .9 ? 'grin' : 'focused');
    draw('sen', 1.3, 0, .5, { expr: inn > .9 ? 'grin' : 'surprised', look: -.2, lookY: -.75, blink: bl(2, T.giriyor), armR: inn > .9 ? [160, 15] : [20, 10], armL: inn > .9 ? [160, 15] : [20, 10], bob: inn > .9 ? -Math.abs(Math.sin(t * 12)) * 8 : 0 });
  } else if (t < T.l11 + .05) {
    // 10. satır: evler de merdivenler de daracık
    inside();
    if (t > T.merdivenler - .2) { const [xa, ya, xb, yb] = dyn.flights[1], u = .16, x = lerp(xa, xb, u) - .02, y = lerp(ya, yb, u);
      const sq = Math.sin(t * 20) * .5;
      draw('sen', x, y, -.5, { expr: 'worried', look: .3, blink: bl(2), armR: [30 + sq * 3, -60], armL: [30 - sq * 3, -60], sweat: 1, tilt: sq * 2 }); }
    else { draw('nak', 2.4, 0, -6.2, { expr: 'smile', look: .2, blink: bl(5), armR: [140, 30], armL: [16, 8] }); }
  } else if (t < T.l14 + .05) {
    // 11-13. satır: kesit. Duvar dümdüz olsaydı koltuk camlara çarpardı; öne yatık olunca yük duvardan uzakta sallanır
    const up = ramp(t, T.koltuk2 - .1, T.carpardi + .3), y = lerp(.3, 4.3, up);
    let sw = Math.sin(t * 4.2) * .13, hit = 0;
    if (t < T.one) for (const b of T.hits) if (t >= b - .16 && t < b + .3) hit = Math.max(hit, t < b ? (t - b + .16) / .16 : Math.max(0, 1 - (t - b) / .3));
    const gap0 = B.x - .42 - wallX(y + .5, th);
    if (t < T.one + .2 && t > T.koltuk2 - .1) sw = Math.min(sw * .4, 0) - hit * Math.max(0, gap0);
    hang(C, B, y, sw);
    for (const b of T.hits) if (t >= b && t < b + .22 && t < T.one) { const u = (t - b) / .22; dyn.star.visible = true; dyn.star.position.set(wallX(y + .6, th) + .05, y + .7, -.2); dyn.star.scale.setScalar(.75 + u * .5); dyn.star.material.opacity = 1 - u * u; }
    const free = t > T.uzakta - .1 && t < T.l13;
    if (free) { const u = backOut(Math.min(1, (t - T.uzakta + .1) / .35)), x0 = wallX(y + .45, th), x1 = B.x + sw - .42;
      dyn.arrow.visible = true; dyn.arrow.position.set((x0 + x1) / 2, y + .45, -.1); dyn.arrow.scale.set(Math.max(.05, u) * (x1 - x0) / 1.6, Math.max(.05, u) * .8, 1); }
    const sad = t < T.one && t > T.camlara;
    nakPull(2.55, -.35, -.5, sad ? 'worried' : t > T.yuk ? 'smug' : 'focused');
    draw('sen', -1.35, 0, -1.1, { expr: sad ? 'worried' : t > T.yuk ? 'grin' : 'smile', look: .8, lookY: -.4, blink: bl(2, T.camlara, T.one), armR: t > T.yuk ? [150, 20] : [18, 10], armL: [18, 10] });
    if (t > T.l13 - .05) {
      const u = backOut(Math.min(1, (t - T.l13 + .05) / .45)), k = fit(cam, 50);
      dyn.sepet.visible = true; dyn.sepet.scale.setScalar(Math.max(.05, u) * 1.55 * k);
      dyn.sepet.position.copy(cam.position).add(V(-.1 * k, .55 * k, -12).applyQuaternion(cam.quaternion));
    }
  } else if (t < T.l15 + .05) {
    // 14. satır: evler devrilmiyor, eşyana yol veriyor
    inside();
    const hi = t > T.esyana;
    draw('sen', 1.9, 0, -.6, { expr: 'grin', look: -.5, blink: bl(2, T.esyana), armR: hi ? [158, 14] : [20, 10], armL: [20, 10], bob: hi ? -Math.abs(Math.sin(t * 11)) * 6 : 0 });
    draw('nak', .85, 0, -2.5, { expr: 'proud', look: .6, mouth: 0, blink: bl(5, T.esyana), armR: hi ? [150, -40] : [38, -128], armL: [38, -128] });
  } else {
    // 15. satır, döngü: ilk kadraj, bu sefer masa asılı
    inside();
    const sw = Math.sin(t * 2.4) * .1;
    hang(TB, B, 3.9 + ramp(t, T.l15, T.l15 + 1.6) * .5, sw, Math.PI / 2);
    nakPull(2.75, -.2);
    draw('sen', 1.25, 0, .55, { expr: 'grin', look: -.2, lookY: -.75, blink: bl(2), armR: [150, 20], armL: [30, 30] });
  }
  const wide = (t < T.l2) || (t > T.koltuk && t < T.l10) || (t > T.l11 && t < T.l14) || t > T.l15 || (t > T.l10 && t < T.merdivenler);
  return { captions: true, focus: wide ? 12 : 5, coc: wide ? .8 : 2.2, range: wide ? 14 : 4, sat: 1.2, lift: [.07, .065, .1], bloom: .45, vignette: .16, contrast: 1.08, tint: [1.02, 1.0, .98], blur: cp.moving > .15 ? 6 : 0 };
}

export function overlay(g, t, ctx) {
  kapakYazisi(g, t, ctx.W, ctx.H, { dev: 'amsterdam', alt: 'evler bilerek mi eğik?', until: T.hookEnd - .3, fade: .3 });
}
