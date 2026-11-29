// Eski eşyanı neden satamıyorsun? Sahiplik etkisi. Demek O Yüzden Short (yumurta stili), 29 Kasım 2026.
// Bilgi: Kahneman, Knetsch ve Thaler (1990): öğrencilerin yarısına rastgele kupa verildi; kupa sahiplerinin istediği
// fiyat, diğerlerinin ödemeye razı olduğunun yaklaşık iki katıydı. En yaygın açıklama kayıptan kaçınma.
// Kaynaklar SCRIPT.md'de. Tek set: BİT PAZARI (x≈0) tezgâh, tente, bisiklet; deney kartları sağ duvarın önünde (x≈4,4).
import * as THREE from 'three';
import { stoneTex, woodTex, tileTex, carpetTex, painted, flat } from '/engine/src/paint.js';
import { Toon, PLUM, flap, blinkAt } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { Parcaciklar } from '/engine/src/parcacik.js';
import { kancaYazisi } from '/lib/kanca.js';

export const NAME = '2026-11-29-sahiplik-etkisi';
export const FPS = 30;
export let DUR = 47;
export const CUES = [];

const S = smoother;
const ramp = (t, a, b) => S((t - a) / (b - a));
const V = (...a) => new THREE.Vector3(...a);
const HDR = (r, g, b) => new THREE.Color().setRGB(r, g, b);
const backOut = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2;
let W, PF, cast = {}, sets = {}, dyn = {};

function wordTimes(words) {
  const norm = s => s.toLocaleLowerCase('tr-TR').replace(/[^\p{L}\p{N}]/gu, '');
  return (w, n = 1) => { let k = 0; for (const x of words) if (norm(x.word) === norm(w) && ++k === n) return x.start; throw new Error('word not found: ' + w + ' ' + n); };
}
function shadows(g) {
  g.traverse(o => {
    if (!o.isMesh || o.isInstancedMesh) return;
    if (o.material.isMeshLambertMaterial) o.receiveShadow = true;
    if (/Box|Cylinder|Extrude|Lathe|Torus|Icosahedron|Cone|Sphere/.test(o.geometry.type) && !o.userData.noShadow && o.material.isMeshLambertMaterial) o.castShadow = true;
  });
}
function card(scene, w, h, draw, { pw = 512, layer = 1 } = {}) {
  const c = document.createElement('canvas'); c.width = pw; c.height = Math.round(pw * h / w); draw(c.getContext('2d'), c.width, c.height);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false }));
  m.layers.set(layer); m.renderOrder = 20; m.visible = false; scene.add(m); return m;
}
function dynCard(scene, w, h, draw, { pw = 512, steps = 30 } = {}) {
  const c = document.createElement('canvas'); c.width = pw; c.height = Math.round(pw * h / w); const g = c.getContext('2d');
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false }));
  m.layers.set(1); m.renderOrder = 20; m.visible = false; scene.add(m);
  let key = null;
  m.userData.set = (...v) => { const q = v.map(x => Math.round(x * steps) / steps), k = q.join(','); if (k === key) return; key = k; g.clearRect(0, 0, c.width, c.height); draw(g, c.width, c.height, ...q); t.needsUpdate = true; };
  return m;
}

// ---------------------------------------------------------------- drawings
const FONT = '"Arial Black", "Inter", sans-serif';
function txt(c, s, x, y, size, fill, { stroke = PLUM, lw = 0, align = 'center' } = {}) {
  c.font = `900 ${size}px ${FONT}`; c.textAlign = align; c.textBaseline = 'middle';
  if (lw) { c.lineJoin = 'round'; c.strokeStyle = stroke; c.lineWidth = lw; c.strokeText(s, x, y); }
  c.fillStyle = fill; c.fillText(s, x, y);
}
function star(c, cx, cy, R, r, n = 12) { c.beginPath(); for (let k = 0; k < n * 2; k++) { const a = k / (n * 2) * 6.283 - 1.57, q = k % 2 ? r : R; c.lineTo(cx + Math.cos(a) * q, cy + Math.sin(a) * q); } c.closePath(); }
const burst = (l1, l2, bg, fg) => (c, w, h) => {
  c.lineJoin = 'round'; c.fillStyle = bg; c.strokeStyle = PLUM; c.lineWidth = w * .035; star(c, w / 2, h / 2, w * .47, w * .39); c.fill(); c.stroke();
  txt(c, l1, w / 2, h * .46, w * (l1.length > 3 ? .2 : .27), fg); txt(c, l2, w / 2, h * .68, w * .13, fg);
};
// an old mug with a chip and a little heart; s = scale inside the box
function mug(c, x, y, s, col = '#58b8c8') {
  c.save(); c.translate(x, y); c.scale(s, s); c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = 9;
  c.beginPath(); c.arc(46, 4, 26, -1.2, 1.2); c.stroke(); c.strokeStyle = col; c.lineWidth = 0;
  c.strokeStyle = PLUM; c.lineWidth = 9; c.fillStyle = col; c.beginPath(); c.moveTo(-44, -46); c.lineTo(-20, -46); c.lineTo(-12, -36); c.lineTo(-4, -46); c.lineTo(44, -46); c.lineTo(38, 44); c.quadraticCurveTo(0, 54, -38, 44); c.closePath(); c.fill(); c.stroke();
  c.fillStyle = '#e2463f'; c.beginPath(); c.moveTo(0, 22); c.bezierCurveTo(-30, -2, -12, -22, 0, -6); c.bezierCurveTo(12, -22, 30, -2, 0, 22); c.fill();
  c.restore();
}
function drawMug(c, w, h) { mug(c, w * .46, h * .52, w / 130); }
const hands = draw => (c, w, h) => { draw(c, w, h); c.fillStyle = PLUM; for (const x of [.1, .86]) { c.beginPath(); c.arc(w * x, h * .58, w * .07, 0, 6.29); c.fill(); } };
// an old bicycle
function drawBike(c, w, h) {
  c.lineJoin = c.lineCap = 'round'; const X = x => w * x, Y = y => h * y;
  for (const x of [.22, .78]) { c.strokeStyle = PLUM; c.lineWidth = 16; c.beginPath(); c.arc(X(x), Y(.68), h * .27, 0, 6.29); c.stroke(); c.strokeStyle = '#c9d2e8'; c.lineWidth = 4; for (let k = 0; k < 8; k++) { const a = k / 8 * 6.283; c.beginPath(); c.moveTo(X(x), Y(.68)); c.lineTo(X(x) + Math.cos(a) * h * .25, Y(.68) + Math.sin(a) * h * .25); c.stroke(); } }
  const fr = col => { c.strokeStyle = col; c.beginPath(); c.moveTo(X(.22), Y(.68)); c.lineTo(X(.42), Y(.3)); c.lineTo(X(.7), Y(.3)); c.lineTo(X(.5), Y(.68)); c.lineTo(X(.22), Y(.68)); c.moveTo(X(.5), Y(.68)); c.lineTo(X(.42), Y(.3)); c.moveTo(X(.7), Y(.3)); c.lineTo(X(.78), Y(.68)); c.moveTo(X(.7), Y(.3)); c.lineTo(X(.68), Y(.14)); c.lineTo(X(.58), Y(.12)); c.moveTo(X(.42), Y(.3)); c.lineTo(X(.4), Y(.2)); c.stroke(); };
  c.lineWidth = 22; fr(PLUM); c.lineWidth = 11; fr('#e2463f');
  c.strokeStyle = PLUM; c.lineWidth = 9; c.fillStyle = '#7a5a3a'; c.beginPath(); c.roundRect(X(.32), Y(.14), X(.16), Y(.07), 8); c.fill(); c.stroke();
  c.fillStyle = '#c8783a'; for (const [x, y] of [[.3, .5], [.6, .44], [.47, .32]]) { c.beginPath(); c.arc(X(x), Y(y), 7, 0, 6.29); c.fill(); }
}
// broken headphones: one cup hangs, tape on the band
function drawPhones(c, w, h) {
  c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = w * .12; c.beginPath(); c.arc(w * .5, h * .56, w * .32, Math.PI * 1.02, Math.PI * 1.98); c.stroke();
  c.strokeStyle = '#3a3f6a'; c.lineWidth = w * .07; c.stroke();
  c.fillStyle = '#f6f1e4'; c.strokeStyle = PLUM; c.lineWidth = w * .025; c.save(); c.translate(w * .5, h * .25); c.rotate(.1); c.beginPath(); c.roundRect(-w * .09, -h * .06, w * .18, h * .12, 4); c.fill(); c.stroke(); c.beginPath(); c.moveTo(-w * .03, -h * .06); c.lineTo(-w * .03, h * .06); c.moveTo(w * .03, -h * .06); c.lineTo(w * .03, h * .06); c.stroke(); c.restore();
  c.lineWidth = w * .04; c.fillStyle = '#e2463f'; c.beginPath(); c.roundRect(w * .08, h * .5, w * .2, h * .36, w * .07); c.fill(); c.stroke();
  c.save(); c.translate(w * .84, h * .62); c.rotate(.5); c.beginPath(); c.roundRect(-w * .1, -h * .04, w * .2, h * .36, w * .07); c.fill(); c.stroke(); c.restore();
  c.strokeStyle = PLUM; c.lineWidth = w * .03; c.beginPath(); c.moveTo(w * .78, h * .5); c.lineTo(w * .82, h * .58); c.stroke();
}
// a banknote
function drawBill(c, w, h) { c.lineJoin = 'round'; c.strokeStyle = PLUM; c.lineWidth = h * .09; c.fillStyle = '#8fe89a'; c.save(); c.translate(w / 2, h / 2); c.rotate(-.12); c.beginPath(); c.roundRect(-w * .44, -h * .34, w * .88, h * .68, 8); c.fill(); c.stroke(); c.strokeStyle = '#3f9a5a'; c.lineWidth = h * .05; c.beginPath(); c.arc(0, 0, h * .2, 0, 6.29); c.stroke(); txt(c, '20', 0, h * .02, h * .26, '#1f6a3a'); c.restore(); }
// the price you feel: a tag whose number climbs
function drawTag(c, w, h, v) {
  c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = 12; c.fillStyle = '#ffe15a';
  c.beginPath(); c.moveTo(w * .06, h * .5); c.lineTo(w * .26, h * .14); c.lineTo(w * .94, h * .14); c.lineTo(w * .94, h * .86); c.lineTo(w * .26, h * .86); c.closePath(); c.fill(); c.stroke();
  c.fillStyle = PLUM; c.beginPath(); c.arc(w * .2, h * .5, h * .06, 0, 6.29); c.fill();
  txt(c, `${Math.round(v / 10) * 10} TL`, w * .6, h * .52, h * .34, '#c8323a');
}
function drawBrain(c, w, h) {
  c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = w * .05; c.fillStyle = '#ff9ab8';
  c.beginPath(); c.moveTo(w * .2, h * .62); c.bezierCurveTo(w * .02, h * .5, w * .1, h * .2, w * .34, h * .22); c.bezierCurveTo(w * .42, h * .04, w * .7, h * .06, w * .72, h * .24); c.bezierCurveTo(w * .98, h * .26, w * .98, h * .62, w * .78, h * .66); c.bezierCurveTo(w * .7, h * .84, w * .46, h * .8, w * .44, h * .7); c.bezierCurveTo(w * .36, h * .8, w * .22, h * .76, w * .2, h * .62); c.closePath(); c.fill(); c.stroke();
  c.lineWidth = w * .035; c.beginPath(); c.moveTo(w * .5, h * .2); c.quadraticCurveTo(w * .42, h * .42, w * .54, h * .6); c.moveTo(w * .3, h * .4); c.quadraticCurveTo(w * .38, h * .46, w * .34, h * .56); c.moveTo(w * .7, h * .36); c.quadraticCurveTo(w * .62, h * .46, w * .72, h * .54); c.stroke();
}
function panel(c, w, h) { c.lineJoin = 'round'; c.strokeStyle = PLUM; c.lineWidth = 14; c.fillStyle = '#fbf7ee'; c.beginPath(); c.roundRect(10, 10, w - 20, h - 20, 44); c.fill(); c.stroke(); }
function student(c, x, y, r, col, ring) {
  c.lineJoin = c.lineCap = 'round';
  if (ring > 0) { c.strokeStyle = '#ffb000'; c.lineWidth = 9; c.globalAlpha = Math.min(1, ring); c.beginPath(); c.arc(x, y + r * .5, r * 1.75, 0, 6.29); c.stroke(); c.globalAlpha = 1; }
  c.strokeStyle = PLUM; c.lineWidth = 8; c.fillStyle = col; c.beginPath(); c.roundRect(x - r * .62, y + r * .8, r * 1.24, r * 1.5, r * .5); c.fill(); c.stroke();
  c.fillStyle = '#ffffff'; c.beginPath(); c.ellipse(x, y, r, r * .93, 0, 0, 6.29); c.fill(); c.stroke();
  c.fillStyle = PLUM; for (const s of [-1, 1]) { c.beginPath(); c.arc(x + s * r * .3, y - r * .05, r * .11, 0, 6.29); c.fill(); }
  c.lineWidth = 5; c.beginPath(); c.arc(x, y + r * .3, r * .22, .2, Math.PI - .2); c.stroke();
}
// the experiment. st 1: six students, half get a mug (k = 0..3, rings first). st 2: what owners ask vs what the others pay (p grows the bars)
const OWN = [0, 2, 4], SC = ['#e2463f', '#3f86d6', '#58b848', '#f09a32', '#b06ad8', '#58b8c8'];
function drawDeney(c, w, h, st, k, p) {
  panel(c, w, h); const X = x => w * x, Y = y => h * y;
  if (st < 1.5) {
    for (let i = 0; i < 6; i++) { const x = X(.2 + (i % 3) * .3), y = Y(.2 + Math.floor(i / 3) * .4), own = OWN.includes(i), n = OWN.indexOf(i);
      student(c, x, y, w * .085, SC[i], own && k > 0 ? 1 : 0);
      if (own && k >= n + 1.5) mug(c, x + w * .1, y + w * .2, w / 900); }
  } else {
    c.strokeStyle = PLUM; c.lineWidth = 10; c.lineCap = 'round'; c.beginPath(); c.moveTo(X(.1), Y(.8)); c.lineTo(X(.9), Y(.8)); c.stroke();
    const hA = Y(.5) * p, hB = Y(.25) * p;
    c.lineWidth = 12; c.fillStyle = '#f09a32'; c.beginPath(); c.roundRect(X(.16), Y(.8) - hA, X(.26), hA, 12); c.fill(); c.stroke();
    c.fillStyle = '#58b8c8'; c.beginPath(); c.roundRect(X(.58), Y(.8) - hB, X(.26), hB, 12); c.fill(); c.stroke();
    student(c, X(.24), Y(.865), w * .04, SC[0], 0); mug(c, X(.36), Y(.895), w / 1500);
    student(c, X(.71), Y(.865), w * .04, SC[1], 0);
    if (k > .5) { c.save(); c.translate(X(.29), Y(.8) - hA - Y(.09)); c.rotate(-.08); txt(c, '2 KAT', 0, 0, w * .11, '#e2463f', { lw: 16, stroke: '#fbf7ee' }); c.restore(); }
  }
}
// a stopwatch: only a few minutes
function drawWatch(c, w, h) {
  c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = 14;
  c.fillStyle = '#c9d2e8'; c.beginPath(); c.roundRect(w * .43, h * .02, w * .14, h * .12, 8); c.fill(); c.stroke();
  c.fillStyle = '#fbf7ee'; c.beginPath(); c.arc(w / 2, h * .56, w * .42, 0, 6.29); c.fill(); c.stroke();
  c.fillStyle = '#ff8ab8'; c.beginPath(); c.moveTo(w / 2, h * .56); c.arc(w / 2, h * .56, w * .36, -Math.PI / 2, -Math.PI / 2 + .62); c.closePath(); c.fill();
  c.lineWidth = 5; for (let k = 0; k < 12; k++) { const an = k / 12 * 6.283; c.beginPath(); c.moveTo(w / 2 + Math.cos(an) * w * .36, h * .56 + Math.sin(an) * w * .36); c.lineTo(w / 2 + Math.cos(an) * w * .4, h * .56 + Math.sin(an) * w * .4); c.stroke(); }
  c.strokeStyle = '#e2463f'; c.lineWidth = 11; c.beginPath(); c.moveTo(w / 2, h * .56); c.lineTo(w / 2 + Math.sin(.62) * w * .32, h * .56 - Math.cos(.62) * w * .32); c.stroke();
}
// the name of the effect
function drawBanner(c, w, h) {
  c.lineJoin = 'round'; c.strokeStyle = PLUM; c.lineWidth = 12; c.fillStyle = '#ffe15a'; c.beginPath(); c.roundRect(8, 8, w - 16, h - 16, 30); c.fill(); c.stroke();
  txt(c, 'SAHİPLİK ETKİSİ', w / 2, h * .54, h * .42, PLUM);
}
// a balance: losing (the mug going away) weighs more than gaining the same mug. k = tilt 0..1
function drawScale(c, w, h, k) {
  c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = 12; const cx = w / 2, py = h * .3, a = k * .32;
  c.beginPath(); c.moveTo(cx, py); c.lineTo(cx, h * .9); c.moveTo(cx - w * .16, h * .9); c.lineTo(cx + w * .16, h * .9); c.stroke();
  const ex = Math.cos(a) * w * .34, eyy = Math.sin(a) * w * .34;
  c.beginPath(); c.moveTo(cx - ex, py + eyy); c.lineTo(cx + ex, py - eyy); c.stroke();
  for (const [s, col, sym] of [[-1, '#e2463f', '−'], [1, '#58b848', '+']]) { const x = cx + s * ex, y = py - s * eyy;
    c.lineWidth = 6; c.beginPath(); c.moveTo(x, y); c.lineTo(x - w * .1, y + h * .26); c.moveTo(x, y); c.lineTo(x + w * .1, y + h * .26); c.stroke();
    c.lineWidth = 11; c.fillStyle = col; c.beginPath(); c.ellipse(x, y + h * .28, w * .13, h * .05, 0, 0, 6.29); c.fill(); c.stroke();
    mug(c, x - w * .01, y + h * .17, w / 1100, s < 0 ? '#58b8c8' : '#c9d2e8'); txt(c, sym, x + w * .1, y + h * .1, h * .2, col, { lw: 12, stroke: '#fbf7ee' }); }
  c.fillStyle = '#ffe15a'; c.lineWidth = 10; c.beginPath(); c.arc(cx, py, w * .04, 0, 6.29); c.fill(); c.stroke();
}
// a plain pebble that turns into the lucky one (k 0..1)
function drawStone(c, w, h, k) {
  c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = w * .05;
  if (k > .5) { c.strokeStyle = '#ffb000'; c.lineWidth = w * .035; for (let i = 0; i < 10; i++) { const a = i / 10 * 6.283; c.beginPath(); c.moveTo(w / 2 + Math.cos(a) * w * .36, h / 2 + Math.sin(a) * h * .34); c.lineTo(w / 2 + Math.cos(a) * w * .46, h / 2 + Math.sin(a) * h * .44); c.stroke(); } c.strokeStyle = PLUM; c.lineWidth = w * .05; }
  c.fillStyle = k > .5 ? '#ffd84a' : '#9aa0b8'; c.beginPath(); c.moveTo(w * .24, h * .6); c.bezierCurveTo(w * .16, h * .36, w * .4, h * .26, w * .56, h * .3); c.bezierCurveTo(w * .8, h * .3, w * .86, h * .56, w * .74, h * .68); c.bezierCurveTo(w * .6, h * .8, w * .32, h * .78, w * .24, h * .6); c.closePath(); c.fill(); c.stroke();
  c.fillStyle = k > .5 ? '#fff6c8' : '#c4c8dc'; c.beginPath(); c.ellipse(w * .44, h * .42, w * .08, h * .04, -.4, 0, 6.29); c.fill();
}
function drawHeart(c, w, h) { c.lineJoin = 'round'; c.strokeStyle = PLUM; c.lineWidth = w * .07; c.fillStyle = '#e2463f'; c.beginPath(); c.moveTo(w * .5, h * .88); c.bezierCurveTo(w * -.1, h * .44, w * .2, h * .02, w * .5, h * .3); c.bezierCurveTo(w * .8, h * .02, w * 1.1, h * .44, w * .5, h * .88); c.closePath(); c.fill(); c.stroke(); }

// ---------------------------------------------------------------- BİT PAZARI (x = 0), gündüz
const HERO = { x: -.42, z: -.85 }, ADAM = { x: .47, z: -.7 }, TB = V(-.5, .86, -.3), BIKE = V(-1.45, .5, -.08), DIA = V(4.4, 1.83, -2.1);
function buildPazar(scene) {
  const g = new THREE.Group(); scene.add(g);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(18, 10), painted(stoneTex({ base: '#d8dcec', seam: '#a4aed0', bw: 96, bh: 96, rep: [11, 6] }))); fl.rotation.x = -Math.PI / 2; fl.position.set(1.5, 0, 1); g.add(fl);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(18, 6), painted(stoneTex({ base: '#a8b4ea', seam: '#8c98d4', bw: 128, bh: 48, rep: [8, 4], seed: 5 }))); wall.position.set(1.5, 3, -3.0); g.add(wall);
  const dado = new THREE.Mesh(new THREE.BoxGeometry(18, .85, .08), painted(stoneTex({ base: '#6f7cc0', seam: '#5a66a8', bw: 128, bh: 128, rep: [18, 1] }))); dado.position.set(1.5, .42, -2.96); g.add(dado);
  const band = new THREE.Mesh(new THREE.BoxGeometry(18, .24, .05), painted(tileTex({ a: '#f09a32', b: '#fbf0dc', rep: [60, 1] }))); band.position.set(1.5, 2.95, -2.95); g.add(band);
  // the awning over the stall, its poles and a string of bulbs
  const ac = document.createElement('canvas'); ac.width = 512; ac.height = 128; const ag = ac.getContext('2d');
  for (let i = 0; i < 8; i++) { ag.fillStyle = i % 2 ? '#f6f1e4' : '#3fa89a'; ag.fillRect(i * 64, 0, 64, 128); }
  const at = new THREE.CanvasTexture(ac); at.colorSpace = THREE.SRGBColorSpace;
  const awn = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 1.7), new THREE.MeshLambertMaterial({ map: at, side: THREE.DoubleSide })); awn.rotation.x = -Math.PI / 2 + .3; awn.position.set(-.2, 2.9, -1.75); awn.castShadow = true; g.add(awn);
  const val = new THREE.Mesh(new THREE.PlaneGeometry(3.2, .22), new THREE.MeshLambertMaterial({ map: at, side: THREE.DoubleSide })); val.position.set(-.2, 2.56, -.96); g.add(val);
  for (const x of [-1.75, 1.35]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(.03, .03, 2.66, 8), flat('#f1ece2')); p.position.set(x, 1.33, -.96); g.add(p); }
  const bm = new THREE.MeshBasicMaterial({ color: HDR(2.5, 1.9, .9) });
  for (const x of [-1.4, -.8, -.2, .4, 1.0]) { const b = new THREE.Mesh(new THREE.SphereGeometry(.05, 12, 8), bm); b.position.set(x, 2.37 - Math.cos((x + .2) * 1.2) * .06, -.93); g.add(b); }
  // shelves behind with boxes of old things
  const sh = new THREE.Mesh(new THREE.BoxGeometry(2.6, .06, .4), flat('#8a5a3a')); sh.position.set(-.2, 1.05, -2.3); g.add(sh);
  const sh2 = new THREE.Mesh(new THREE.BoxGeometry(2.6, .06, .4), flat('#8a5a3a')); sh2.position.set(-.2, 1.85, -2.3); g.add(sh2);
  for (const x of [-1.45, 1.05]) { const p = new THREE.Mesh(new THREE.BoxGeometry(.07, 2.0, .4), flat('#6a4430')); p.position.set(x, 1.0, -2.3); g.add(p); }
  [['#e2463f', -1.0, 1.08, .36], ['#f0c455', -.45, 1.08, .28], ['#58b8c8', .2, 1.08, .4], ['#b06ad8', .7, 1.08, .26], ['#58b848', -.8, 1.88, .3], ['#3f86d6', -.1, 1.88, .38], ['#f09a32', .55, 1.88, .3]].forEach(([c, x, y, s]) => { const b = new THREE.Mesh(new THREE.BoxGeometry(s, s * .8, .3), flat(c)); b.position.set(x, y + s * .4, -2.3); g.add(b); });
  // the table with a cloth, a crate beside it
  const tb = new THREE.Mesh(new THREE.BoxGeometry(1.5, .8, .62), painted(tileTex({ a: '#e2463f', b: '#fbf0dc', rep: [9, 5] }))); tb.position.set(TB.x, .4, TB.z); g.add(tb);
  const tt = new THREE.Mesh(new THREE.BoxGeometry(1.58, .05, .7), flat('#c9a070')); tt.position.set(TB.x, .825, TB.z); g.add(tt);
  const cr = new THREE.Mesh(new THREE.BoxGeometry(.5, .36, .4), painted(woodTex({ base: '#b88a5f', rep: [2, 1] }))); cr.position.set(1.25, .18, -1.3); g.add(cr);
  const L = new THREE.Group();
  L.add(new THREE.HemisphereLight('#dfe8ff', '#9a8fb8', 1.85));
  const sunDir = V(.5, -1, -.8).normalize(); dyn.aSun = sunDir;
  const sun = new THREE.DirectionalLight('#ffe0a8', 2.4); sun.position.copy(V(0, 0, -1).addScaledVector(sunDir, -9)); sun.target.position.set(0, 0, -1);
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -6, right: 6, top: 5, bottom: -5, near: .5, far: 22 }); sun.shadow.bias = -.0006; sun.shadow.normalBias = .02; sun.shadow.radius = 3;
  L.add(sun); L.add(sun.target);
  const bl = new THREE.PointLight('#ffc878', 2.2, 4, 1.5); bl.position.set(-.2, 2.25, -.9); L.add(bl);
  scene.add(L); sets.pazar = { g, L };
  shadows(g);
}

// ---------------------------------------------------------------- CAST
export const LOOK = {
  kahraman: { hair: '#3a2a24', cloth: '#3f86d6', collar: true, pocket: true, height: 1.7 },
  adam: { mustache: '#5a3420', hair: '#5a3420', hat: 'kulah', hatColor: '#58a05a', cloth: '#f0c455', clothDark: '#b88a2a', buttons: '#e2463f', bodyW: 240, headW: 288, headH: 256, height: 1.66 },
};

// ---------------------------------------------------------------- CAMERA
const SHOT = {
  hook: { pos: [.03, 1.52, 2.3], look: [.03, 1.45, -.8], fov: 50 },
  hero: { pos: [HERO.x + .06, 1.56, .78], look: [HERO.x, 1.47, HERO.z], fov: 46 },
  adam: { pos: [ADAM.x - .2, 1.52, .9], look: [ADAM.x - .13, 1.46, ADAM.z], fov: 46 },
  wide: { pos: [-.8, 1.6, 3.5], look: [-.8, 1.3, -.9], fov: 54 },
  bike: { pos: [-1.3, 1.15, 2.9], look: [-1.45, .8, -.08], fov: 46 },
  dia: { pos: [DIA.x, 1.6, .4], look: [DIA.x, 1.6, -3.0], fov: 46 },
};
function cameraPath() {
  const t = W;
  const keys = [
    { t: 0, ...SHOT.hook, creep: .2, drift: .008 },
    { t: t('neden') - .02, dur: .2, move: 'whip', ...SHOT.hero, creep: .3, drift: .02 },
    { t: t('Bakın,') + .06, dur: .3, move: 'whip', ...SHOT.wide, creep: .07, drift: .012 },
    { t: t('ilk') - .02, dur: .26, move: 'whip', ...SHOT.hook, creep: .16, drift: .012 },
    { t: t('Sen') + .02, dur: .26, move: 'whip', ...SHOT.hero, creep: .22, drift: .02 },
    { t: t('adam') - .04, dur: .24, move: 'whip', ...SHOT.adam, creep: .22, drift: .02 },
    { t: t('Eski', 3) + .02, dur: .3, move: 'whip', ...SHOT.bike, creep: .12, drift: .015 },
    { t: t('adam', 2) - .04, dur: .26, move: 'whip', ...SHOT.adam, creep: .26, drift: .02 },
    { t: t('Sıra') + .02, dur: .28, move: 'whip', ...SHOT.hook, creep: .16, drift: .012 },
    { t: t('"Bu') - .04, dur: .22, move: 'whip', ...SHOT.hero, creep: .26, drift: .02 },
    { t: t('bağrına') - .02, dur: .26, move: 'whip', ...SHOT.hook, creep: .12, drift: .01 },
    { t: t('Çünkü') + .04, dur: .28, move: 'whip', ...SHOT.hero, creep: .2, drift: .02 },
    { t: t('Bir', 2) - .02, dur: .36, move: 'whip', ...SHOT.dia, creep: .05, drift: .006 },
    { t: t('Buna') + .04, dur: .36, move: 'whip', ...SHOT.hook, creep: .1, drift: .01 },
    { t: t('elindekini') - .02, dur: .26, move: 'whip', ...SHOT.hero, creep: .2, drift: .02 },
    { t: t('Tıpkı') + .02, dur: .26, move: 'whip', ...SHOT.adam, creep: .2, drift: .02 },
    { t: t('Yani') + .04, dur: .28, move: 'whip', ...SHOT.hero, creep: .22, drift: .02 },
    { t: t('Akşam') + .04, dur: .28, move: 'whip', ...SHOT.hook, creep: .2, drift: .008 },
  ];
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(.02, .4); cp.kick(t('eder!"') + .05, .5); cp.kick(t('kahkahayı') + .05, .7); cp.kick(t('değil!"') + .05, .8); cp.kick(t('Kupa', 2) + .03, .35); cp.kick(t('Oysa') + .03, .35); cp.kick(t('uğurlu') + .05, .4);
  return cp;
}

// ---------------------------------------------------------------- SETUP
export async function setup(ctx) {
  W = wordTimes(ctx.words);
  DUR = Math.ceil((ctx.words[ctx.words.length - 1].end + .42) * FPS) / FPS;
  const { scene } = ctx;
  scene.background = new THREE.Color('#8fb8f0');
  buildPazar(scene);
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  PF = new Parcaciklar(scene);
  PF.ekle('parilti', { t: W('senin') + .02, pos: [HERO.x, 1.12, HERO.z + .15], sure: 1.3, olcek: .8 });
  PF.ekle('parilti', { t: W('uğurlu') + .02, pos: [ADAM.x - .36, 1.66, ADAM.z + .12], sure: 1.0, olcek: .6 });
  dyn.mug = card(scene, .3, .28, drawMug, { pw: 384 });
  dyn.mugH = card(scene, .3, .28, hands(drawMug), { pw: 384 });
  dyn.phonesH = card(scene, .34, .32, hands(drawPhones), { pw: 384 });
  dyn.bike = card(scene, 1.5, 1.0, drawBike, { pw: 768 });
  dyn.phones = card(scene, .34, .32, drawPhones, { pw: 384 });
  dyn.bill = card(scene, .3, .18, drawBill, { pw: 320 });
  dyn.p200 = card(scene, .5, .5, burst('200', 'TL', '#ffe15a', '#c8323a'));
  dyn.p20 = card(scene, .5, .5, burst('20', 'TL', '#8fe89a', '#1f6a3a'));
  dyn.p2000 = card(scene, .5, .5, burst('2000', 'TL', '#ffe15a', '#c8323a'));
  dyn.tag = dynCard(scene, .56, .3, drawTag, { pw: 512, steps: 1 });
  dyn.brain = card(scene, .3, .26, drawBrain, { pw: 256 });
  dyn.deney = dynCard(scene, 1.0, 1.15, drawDeney, { pw: 720, steps: 30 });
  dyn.watch = card(scene, .5, .56, drawWatch, { pw: 384 });
  dyn.banner = card(scene, 1.2, .26, drawBanner, { pw: 900 });
  dyn.scale = dynCard(scene, .7, .56, drawScale, { pw: 640, steps: 30 });
  dyn.stone = dynCard(scene, .3, .26, drawStone, { pw: 256, steps: 1 });
  dyn.heart = card(scene, .2, .2, drawHeart, { pw: 192 });
  dyn.cam = cameraPath();
  const cue = (t, type, extra = {}) => CUES.push({ t: +t.toFixed(3), type, ...extra });
  cue(W('Bir', 2) - .1, 'whoosh'); cue(W('Buna'), 'whoosh'); cue(W('Akşam'), 'whoosh');
  cue(.02, 'lock'); cue(W('neden') - .04, 'rise', { dur: .25 }); cue(W('satamıyorsun?') + .02, 'lock');
  cue(W('Bakın,') + .05, 'rise', { dur: .3 }); cue(W('ilk'), 'rise', { dur: .3 }); cue(W('kupana'), 'shimmer');
  cue(W('yüz'), 'lock'); cue(W('adam'), 'rise', { dur: .25 }); cue(W('eder!"') + .05, 'boom');
  cue(W('Eski', 3), 'rise', { dur: .3 }); cue(W('bin'), 'lock'); cue(W('kahkahayı'), 'boom');
  cue(W('Sıra'), 'rise', { dur: .3 }); cue(W('kırık'), 'scrape', { dur: .4 }); cue(W('değil!"') + .05, 'boom'); cue(W('bağrına'), 'rise', { dur: .25 });
  cue(W('Çünkü'), 'rise', { dur: .3 }); cue(W('senin'), 'shimmer'); cue(W('yüksek'), 'pen', { dur: .8 });
  cue(W('yarısına'), 'lock'); cue(W('kupa'), 'lock'); cue(W('Kupa', 2), 'lock'); cue(W('iki', 3), 'boom'); cue(W('Oysa'), 'lock'); cue(W('birkaç'), 'pen', { dur: .6 });
  cue(W('sahiplik'), 'lock'); cue(W('elindekini'), 'rise', { dur: .3 }); cue(W('kaybetmek,'), 'scrape', { dur: .5 }); cue(W('acıtıyor.'), 'lock');
  cue(W('Tıpkı'), 'rise', { dur: .3 }); cue(W('cebine'), 'lock'); cue(W('uğurlu'), 'shimmer');
  cue(W('Yani'), 'rise', { dur: .3 }); cue(W('senin', 2), 'lock'); cue(W('geri'), 'lock');
}

export function overlay(g, t, ctx) { kancaYazisi(g, t, ctx.W, ctx.H, 'ESKİ EŞYAN NEDEN KIYMETLİ?', { size: 88 }); }

// ---------------------------------------------------------------- PER FRAME
const SUNC = '#ffe2a0', DAYS = '#e6def2';
function popCard(m, at, t, pos, base = 1, wob = true) {
  const k = t - at; m.visible = k >= 0; if (!m.visible) return 0;
  const s = .15 + .85 * backOut(Math.min(1, k / .2)); m.scale.setScalar(base * s); m.position.copy(pos); m.material.opacity = 1;
  m.rotation.z = 0; if (wob) m.rotateZ(Math.sin(k * 30) * .25 * Math.exp(-k * 7) + Math.sin(k * 2.2) * .04);
  return s;
}
export function frame(t, ctx) {
  const { cam, env } = ctx;
  const cp = dyn.cam.apply(cam, t);
  PF.guncelle(t);
  for (const c of Object.values(cast)) c.hide();
  const cards = [dyn.mug, dyn.mugH, dyn.phonesH, dyn.bike, dyn.phones, dyn.bill, dyn.p200, dyn.p20, dyn.p2000, dyn.tag, dyn.brain, dyn.deney, dyn.watch, dyn.banner, dyn.scale, dyn.stone, dyn.heart];
  for (const m of cards) { m.visible = false; m.quaternion.copy(cam.quaternion); }
  const A = (w, n) => W(w, n) - 2 / FPS;
  const bl = (seed, ...swaps) => blinkAt(t, seed, swaps, FPS);
  const tint = [1, .99, .97];
  const H = cast.kahraman, M = cast.adam;
  const onDia = cam.position.x > 2.3;

  const inHook = t < A('Bakın,'), L1 = !inHook && t < A('Sen'), L2 = t >= A('Sen') && t < A('Eski', 3), L3 = t >= A('Eski', 3) && t < A('Sıra'), L4 = t >= A('Sıra') && t < A('Çünkü');
  const L5 = t >= A('Çünkü') && t < A('Bir', 2), L6 = t >= A('Bir', 2) && t < A('Kupa', 2), L7 = t >= A('Kupa', 2) && t < A('Oysa'), L8 = t >= A('Oysa') && t < A('Buna');
  const L9 = t >= A('Buna') && t < A('Tıpkı'), L10 = t >= A('Tıpkı') && t < A('Yani'), L11 = t >= A('Yani') && t < A('Akşam'), L12 = t >= A('Akşam');
  const grab = L4 && t >= A('"Bu');                        // you snatch the headphones back
  const hugMug = inHook || L5 || L11 || L12, hugPh = grab || L9 || L10;
  const HUG = { armL: [85, 147], armR: [-65, -95] };

  // ---- you behind the table
  let hp = { expr: 'smile', look: .3, armL: [14, 10], armR: [14, 10], blink: bl(1, A('neden'), A('Bakın,'), A('Sen'), A('Eski', 3), A('Sıra'), A('"Bu'), A('Çünkü'), A('Buna'), A('Yani'), A('Akşam')) };
  if (inHook || L12) hp = { ...hp, ...HUG, expr: 'angry', brow: -.3, look: .45, tilt: Math.sin(t * 9) * 4 };
  if (L1) hp = { ...hp, expr: 'proud', look: t > A('ilk') ? .5 : .1 };
  if (L2) hp = t < A('adam') ? { ...hp, expr: 'proud', mouth: .3, look: .4, armR: [130, 30] } : { ...hp, expr: 'surprised', brow: .6, look: .5 };
  if (L3) hp = t < A('adam', 2) ? { ...hp, expr: 'proud', look: -.5, armL: [120, 30], mouth: .3 } : { ...hp, expr: 'angry', brow: -.4, look: .5 };
  if (L4) hp = grab ? { ...hp, ...HUG, expr: 'angry', brow: -.6, mouth: t < A('diye') ? Math.max(.4, flap(env, t)) : .2, look: .5, bob: Math.sin(t * 20) * 2 } : { ...hp, expr: 'worried', brow: .8, look: .3, lookY: -.4, sweat: 1 };
  if (L5) hp = { ...hp, ...HUG, expr: t > A('beynin') ? 'proud' : 'smile', look: 0, lookY: t > A('beynin') ? .3 : 0, lid: -.1 };
  if (L9) hp = { ...hp, ...HUG, expr: t > A('kaybetmek,') ? 'worried' : 'neutral', brow: .7, look: t > A('elindekini') ? 0 : .4, lookY: t > A('elindekini') ? .35 : 0 };
  if (L10) hp = { ...hp, ...HUG, expr: 'smug', look: .5, lid: .2 };
  if (L11) hp = { ...hp, ...HUG, expr: 'proud', look: 0, lid: t > A('senin', 2) ? .2 : 0, bob: t > A('senin', 2) ? Math.sin(t * 6) * 2 : 0 };
  H.show(); H.place(HERO.x, 0, HERO.z, cam, tint); H.draw({ ...hp, lit: -1, shade: DAYS, rim: { color: SUNC, a: .3 } }); H.castFrom(dyn.aSun, true);
  const chest = H.toWorld(-104, 292 + (hp.bob || 0), .05);

  // ---- the customer: a chuckle, a belly laugh, then silence
  const talk = (a, b) => t > A(a) - .04 && t < A(b) + .35;
  let mp = { expr: 'neutral', look: -.45, armL: [16, 10], armR: [16, 10], blink: bl(2, A('ilk'), A('adam'), A('eder!"'), A('adam', 2), A('Sıra'), A('"Bu'), A('Buna'), A('Tıpkı'), A('Akşam')) };
  if (inHook || L12) mp = { ...mp, expr: 'smug', lid: .1, brow: .6, armL: [118, 36 + 6 * Math.sin(t * 8)] };
  if (L1) mp = { ...mp, expr: 'focused', lid: .1, look: -.5, lookY: -.5, armL: [150, -128] };
  if (L2) mp = talk('"Yirmi', 'eder!"') ? { ...mp, expr: 'grin', mouth: flap(env, t), brow: .8, armR: [110, 30 + 10 * Math.sin(t * 12)] } : t > A('adam') ? { ...mp, expr: 'laugh', laughMarks: .6, mouth: .4, bob: -Math.abs(Math.sin(t * 12)) * 5 } : { ...mp, expr: 'focused', lookY: -.3 };
  if (L3) mp = t > A('adam', 2) ? { ...mp, expr: 'laugh', laughMarks: 1, mouth: .6 + .4 * Math.abs(Math.sin(t * 15)), lean: -7 + Math.sin(t * 15) * 4, bob: -Math.abs(Math.sin(t * 15)) * 14, armL: [28, -100], armR: [28, -100] } : { ...mp, expr: 'grin', brow: .9, look: -.6 };
  if (L4) mp = grab ? { ...mp, expr: 'surprised', brow: 1, mouth: .2, lean: 5 } : { ...mp, expr: 'grin', look: -.6, lookY: -.4, armL: [72, 20] };
  if (L5 || L9) mp = { ...mp, expr: 'surprised', brow: .8, mouth: .1 };
  if (L10) mp = t > A('uğurlu') ? { ...mp, expr: 'grin', brow: 1, look: -.3, lookY: .3, armL: [150, 20] } : { ...mp, expr: 'focused', lid: .1, look: -.3, lookY: .2, armL: [150, 20] };
  if (L11) mp = { ...mp, expr: 'worried', brow: .8, armL: [100, 60], armR: [100, 60] };
  if (!(L1 && t < A('ilk'))) M.show();
  M.place(ADAM.x, 0, ADAM.z, cam, tint); M.draw({ ...mp, lit: -1, shade: DAYS, rim: { color: SUNC, a: .3 } }); M.castFrom(dyn.aSun, true);
  const ml = M.hand(-1);

  // ---- the things: on the table, by the stall, or held to your chest
  if (!onDia) {
    popCard(dyn.bike, -1, t, BIKE, 1, false);
    if (hugMug) popCard(dyn.mugH, -1, t, chest, .9, false); else popCard(dyn.mug, -1, t, V(TB.x + .46, .99, TB.z), .95, false);
    if (hugPh) popCard(dyn.phonesH, grab ? A('"Bu') : -1, t, chest, .9, false); else popCard(dyn.phones, -1, t, V(TB.x + .1, 1.01, TB.z + .05), .95, false);
    if ((inHook || L12) && ml) popCard(dyn.bill, -1, t, ml.clone().add(V(-.04, .08, .03)), 1, false);
    if (L2 && t > A('yüz') - .1) popCard(dyn.p200, A('yüz') - .1, t, H.toWorld(-75, -45, .05), .6);
    if (L2 && t > A('"Yirmi')) popCard(dyn.p20, A('"Yirmi'), t, M.toWorld(-192, 215, .05), .56);
    if (L3 && t > A('bin') - .1 && t < A('adam', 2)) popCard(dyn.p2000, A('bin') - .1, t, BIKE.clone().add(V(.25, .78, .1)), .8);
    if (L5 && t > A('beynin') && t < A('daha') - .1) popCard(dyn.brain, A('beynin'), t, H.toWorld(-128, 50, .05), .7);
    if (L5 && t > A('daha') - .1) { dyn.tag.userData.set(20 + 180 * ramp(t, A('daha'), A('biçiyor.'))); popCard(dyn.tag, A('daha') - .1, t, H.toWorld(-35, -5, .06), .74, false); }
    if (L9 && t > A('sahiplik') && t < A('elindekini')) popCard(dyn.banner, A('sahiplik'), t, V(.05, 2.12, -.8), 1, false);
    if (L9 && t > A('elindekini') + .1) { dyn.scale.userData.set(ramp(t, A('kaybetmek,'), A('kaybetmek,') + .5)); popCard(dyn.scale, A('elindekini') + .1, t, H.toWorld(-10, -22, .05), .56, false); }
    if (L10) { const lucky = t > A('uğurlu') ? 1 : 0, drop = ramp(t, A('cebine'), A('girince') + .1) * (1 - lucky); dyn.stone.userData.set(lucky);
      popCard(dyn.stone, lucky ? A('uğurlu') : A('sıradan') - .1, t, M.toWorld(-185 + drop * 130, lucky ? 105 : 80 + drop * 360, .05), lucky ? .95 : .8 * (1 - drop * .5), !!lucky); if (drop >= 1 && !lucky) dyn.stone.visible = false; }
    if (L11 && t > A('senin', 2)) popCard(dyn.heart, A('senin', 2), t, H.toWorld(150, 250, .05), 1);
  } else {
    if (L6) { const k = t > A('kupa') ? 1.5 + 2 * ramp(t, A('kupa'), A('kupa') + .4) : t > A('yarısına') ? 1 : 0; dyn.deney.userData.set(1, k, 0); popCard(dyn.deney, -1, t, DIA, 1, false); }
    else if (L7) { dyn.deney.userData.set(2, t > A('iki', 3) ? 1 : 0, ramp(t, A('Kupa', 2) + .1, A('paranın'))); popCard(dyn.deney, A('Kupa', 2) + .03, t, DIA, 1, false); }
    else { dyn.deney.userData.set(1, 3.5, 0); popCard(dyn.deney, A('Oysa') + .03, t, DIA, 1, false); if (t > A('birkaç')) popCard(dyn.watch, A('birkaç'), t, DIA.clone().add(V(0, -.08, .05)), 1); }
  }
  const f = onDia ? DIA : (cam.position.x > .15 && Math.abs(cam.position.z - .9) < .2) ? V(ADAM.x, 1.5, ADAM.z) : V(HERO.x, 1.5, HERO.z);
  const look = { focus: cam.position.distanceTo(f), coc: 4, range: 3, sat: 1.2, lift: [.07, .07, .11], bloom: .8, vignette: .2 };
  look.tint = L12 ? [1.04, .98, .94] : [1.01, 1.0, .99];
  look.blur = cp.moving > .15 ? 12 : 0;
  return look;
}
