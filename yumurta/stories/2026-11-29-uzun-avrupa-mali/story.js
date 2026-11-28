// Türkiye'de yapılan araba Avrupa malı sayılır mı? Demek O Yüzden uzun video (16:9, yumurta stili), 29 Kasım 2026, Cem istedi.
// Bölümler: Gümrük Birliği / Made in Europe ne istiyor / Kapı nasıl kapandı / Kim ne diyor / Bizi nasıl etkiler / Sırada ne var.
// Bütün bilgiler ve kaynaklar SCRIPT.md'de. Gerçek kişi çizilmez: alıntılar kaynak kartıyla verilir, sahnede genel karakterler var.
// Setler: FABRİKA (x≈0), SINIR (x≈200), ŞEHİR (x≈300: bayi, belediye), TOPLANTI (x≈400: Brüksel'de bir toplantı odası).
import * as THREE from 'three';
import { stoneTex, tileTex, painted, flat, D } from '/engine/src/paint.js';
import { Toon, PLUM, flap, blinkAt } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { beam, glow } from '/engine/src/fx.js';
import { Parcaciklar } from '/engine/src/parcacik.js';
import { kancaYazisi } from '/lib/kanca.js';

export const NAME = '2026-11-29-uzun-avrupa-mali';
export const ASPECT = '16:9';
export const FPS = 30;
export let DUR = 47.8;
export const CUES = [];

const S = smoother;
const ramp = (t, a, b) => S((t - a) / (b - a));
const lerpN = (a, b, k) => a + (b - a) * k;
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
// a board standing in the world (a sign on a building): a card in the world layer, lit by nothing (Basic)
function board(w, h, draw, pw = 768) {
  const c = document.createElement('canvas'); c.width = pw; c.height = Math.round(pw * h / w); draw(c.getContext('2d'), c.width, c.height);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshLambertMaterial({ map: t, transparent: true }));
}
function canvasTex(w, h, draw, rep = [1, 1]) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); return t;
}

// ---------------------------------------------------------------- drawings
const FONT = '"Arial Black", "Inter", sans-serif';
function txt(c, s, x, y, size, fill, { stroke = PLUM, lw = 0, align = 'center' } = {}) {
  c.font = `900 ${size}px ${FONT}`; c.textAlign = align; c.textBaseline = 'middle';
  if (lw) { c.lineJoin = 'round'; c.strokeStyle = stroke; c.lineWidth = lw; c.strokeText(s, x, y); }
  c.fillStyle = fill; c.fillText(s, x, y);
}
function drawMark(ch, col) {
  return (c, w, h) => { c.lineJoin = 'round'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = `900 ${h * .84}px ${FONT}`;
    c.strokeStyle = PLUM; c.lineWidth = 36; c.strokeText(ch, w / 2, h * .54); c.fillStyle = col; c.fillText(ch, w / 2, h * .54); };
}
function star(c, cx, cy, R, r, n = 12) { c.beginPath(); for (let k = 0; k < n * 2; k++) { const a = k / (n * 2) * 6.283 - 1.57, q = k % 2 ? r : R; c.lineTo(cx + Math.cos(a) * q, cy + Math.sin(a) * q); } c.closePath(); }
const burst = (text, bg, fg, k = .34) => (c, w, h) => {
  c.lineJoin = 'round'; c.fillStyle = bg; c.strokeStyle = PLUM; c.lineWidth = w * .035; star(c, w / 2, h / 2, w * .47, w * .38); c.fill(); c.stroke();
  txt(c, text, w / 2, h * .53, w * k, fg);
};
// a round blue badge: "AB"
function drawAB(c, w, h) {
  c.lineJoin = 'round'; c.fillStyle = '#2f5fd0'; c.strokeStyle = PLUM; c.lineWidth = w * .05; c.beginPath(); c.arc(w / 2, h / 2, w * .44, 0, 6.29); c.fill(); c.stroke();
  c.strokeStyle = '#ffd84a'; c.lineWidth = w * .025; c.setLineDash([w * .04, w * .045]); c.beginPath(); c.arc(w / 2, h / 2, w * .35, 0, 6.29); c.stroke(); c.setLineDash([]);
  txt(c, 'AB', w / 2, h * .53, w * .3, '#ffd84a');
}
// a plug with a lightning bolt: electric
function drawPlug(c, w, h) {
  c.lineJoin = 'round'; c.fillStyle = '#8fe89a'; c.strokeStyle = PLUM; c.lineWidth = w * .05; c.beginPath(); c.arc(w / 2, h / 2, w * .44, 0, 6.29); c.fill(); c.stroke();
  c.fillStyle = '#ffe15a'; c.lineWidth = w * .04; c.beginPath();
  c.moveTo(w * .56, h * .16); c.lineTo(w * .3, h * .55); c.lineTo(w * .48, h * .55); c.lineTo(w * .42, h * .86); c.lineTo(w * .72, h * .44); c.lineTo(w * .53, h * .44); c.closePath(); c.fill(); c.stroke();
}
// blue road sign with an arrow
function drawRoad(text) {
  return (c, w, h) => { c.lineJoin = 'round'; c.fillStyle = '#2f6fd0'; c.strokeStyle = PLUM; c.lineWidth = 16; c.beginPath(); c.roundRect(10, 10, w - 20, h - 20, 26); c.fill(); c.stroke();
    c.strokeStyle = '#f4f6ff'; c.lineWidth = 7; c.beginPath(); c.roundRect(30, 30, w - 60, h - 60, 16); c.stroke();
    txt(c, text, w * .42, h * .53, h * .34, '#f4f6ff');
    c.fillStyle = '#f4f6ff'; c.beginPath(); c.moveTo(w * .8, h * .3); c.lineTo(w * .92, h * .5); c.lineTo(w * .8, h * .7); c.lineTo(w * .8, h * .58); c.lineTo(w * .72, h * .58); c.lineTo(w * .72, h * .42); c.lineTo(w * .8, h * .42); c.closePath(); c.fill(); };
}
// a banknote: €
function drawNote(c, w, h) {
  c.lineJoin = 'round'; c.save(); c.translate(w / 2, h / 2); c.rotate(-.12);
  c.fillStyle = '#9fd08a'; c.strokeStyle = PLUM; c.lineWidth = 12; c.beginPath(); c.roundRect(-w * .44, -h * .3, w * .88, h * .6, 18); c.fill(); c.stroke();
  c.strokeStyle = '#5a9a52'; c.lineWidth = 6; c.beginPath(); c.roundRect(-w * .38, -h * .22, w * .76, h * .44, 12); c.stroke();
  c.fillStyle = '#f4f9e8'; c.beginPath(); c.arc(0, 0, h * .17, 0, 6.29); c.fill(); c.lineWidth = 6; c.strokeStyle = '#5a9a52'; c.stroke();
  txt(c, '€', 0, h * .01, h * .26, '#2f6a2a'); c.restore();
}
// a money bag with "DEVLET" on a tag
function drawBag(c, w, h) {
  c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = 14;
  c.fillStyle = '#e8c27a'; c.beginPath(); c.moveTo(w * .38, h * .24); c.bezierCurveTo(w * .06, h * .42, w * .08, h * .9, w * .5, h * .9); c.bezierCurveTo(w * .92, h * .9, w * .94, h * .42, w * .62, h * .24); c.closePath(); c.fill(); c.stroke();
  c.beginPath(); c.moveTo(w * .36, h * .1); c.lineTo(w * .5, h * .22); c.lineTo(w * .64, h * .1); c.closePath(); c.fill(); c.stroke();
  c.fillStyle = '#b8323a'; c.beginPath(); c.roundRect(w * .34, h * .2, w * .32, h * .06, 6); c.fill(); c.stroke();
  txt(c, '€', w * .5, h * .58, h * .3, '#8a5a1a');
}
// a stop sign
function drawStop(c, w, h) {
  c.lineJoin = 'round'; c.fillStyle = '#e2463f'; c.strokeStyle = PLUM; c.lineWidth = w * .04; c.beginPath();
  for (let k = 0; k < 8; k++) { const a = (k + .5) / 8 * 6.283; c.lineTo(w / 2 + Math.cos(a) * w * .46, h / 2 + Math.sin(a) * h * .46); } c.closePath(); c.fill(); c.stroke();
  c.strokeStyle = '#fff4ec'; c.lineWidth = w * .02; c.beginPath(); for (let k = 0; k < 8; k++) { const a = (k + .5) / 8 * 6.283; c.lineTo(w / 2 + Math.cos(a) * w * .4, h / 2 + Math.sin(a) * h * .4); } c.closePath(); c.stroke();
  txt(c, 'DUR!', w / 2, h * .53, w * .25, '#fff4ec');
}
// a rubber stamp: two lines, red, a little rough
function drawStamp(l1, l2) {
  return (c, w, h) => { c.save(); c.translate(w / 2, h / 2); c.rotate(-.16); c.lineJoin = 'round';
    c.fillStyle = 'rgba(255,244,236,.92)'; c.strokeStyle = '#d02f3a'; c.lineWidth = 14; c.beginPath(); c.roundRect(-w * .44, -h * .34, w * .88, h * .68, 20); c.fill(); c.stroke();
    c.lineWidth = 5; c.beginPath(); c.roundRect(-w * .4, -h * .27, w * .8, h * .54, 12); c.stroke();
    txt(c, l1, 0, -h * .1, h * .19, '#d02f3a'); txt(c, l2, 0, h * .13, h * .19, '#d02f3a'); c.restore(); };
}
// the open gate: posts, lifted arm, "30 YIL"
function drawGate(c, w, h) {
  c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = 12;
  c.fillStyle = '#fbf7ee'; c.beginPath(); c.roundRect(8, 8, w - 16, h - 16, 40); c.fill(); c.stroke();
  c.fillStyle = '#c9d2e8'; c.beginPath(); c.roundRect(w * .18, h * .44, w * .1, h * .44, 8); c.fill(); c.stroke();
  c.save(); c.translate(w * .23, h * .48); c.rotate(-1.15);
  for (let k = 0; k < 6; k++) { c.fillStyle = k % 2 ? '#fbf7ee' : '#e2463f'; c.fillRect(k * w * .1, -h * .035, w * .1, h * .07); }
  c.strokeRect(0, -h * .035, w * .6, h * .07); c.restore();
  c.fillStyle = '#58b848'; c.beginPath(); c.moveTo(w * .46, h * .7); c.lineTo(w * .82, h * .7); c.lineTo(w * .82, h * .6); c.lineTo(w * .94, h * .76); c.lineTo(w * .82, h * .92); c.lineTo(w * .82, h * .82); c.lineTo(w * .46, h * .82); c.closePath(); c.fill(); c.stroke();
  txt(c, '30 YIL', w * .64, h * .28, h * .2, '#ffe15a', { lw: 16 });
}
// the plan: a paper with rows that appear; n = 0..3
function drawPlan(c, w, h, n) {
  c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = 12; n = Math.round(n);
  c.fillStyle = '#fbf7ee'; c.beginPath(); c.roundRect(8, 8, w - 16, h - 16, 26); c.fill(); c.stroke();
  c.fillStyle = '#2f5fd0'; c.beginPath(); c.roundRect(8, 8, w - 16, h * .24, [26, 26, 0, 0]); c.fill(); c.stroke();
  txt(c, 'YENİ AB PLANI', w / 2, h * .135, h * .1, '#ffe15a');
  const rows = [['DEVLET DESTEĞİ', '€'], ['KAMU ALIMI', '🏛']];
  rows.forEach(([s], i) => { if (n <= i) return; const y = h * (.4 + i * .2);
    c.fillStyle = '#e8eefc'; c.beginPath(); c.roundRect(w * .08, y - h * .075, w * .84, h * .15, 14); c.fill(); c.lineWidth = 6; c.stroke();
    txt(c, s, w * .5, y + 2, h * .075, PLUM); });
  if (n >= 3) { c.save(); c.translate(w / 2, h * .84); c.rotate(-.05); c.fillStyle = '#e2463f'; c.lineWidth = 10; c.beginPath(); c.roundRect(-w * .44, -h * .07, w * .88, h * .14, 12); c.fill(); c.stroke();
    txt(c, 'SADECE AVRUPA MALI', 0, 2, h * .066, '#fff4ec'); c.restore(); }
}
// the latest draft: who is in; n = 0..3
function drawList(c, w, h, n) {
  c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = 12; n = Math.round(n);
  c.fillStyle = '#fbf7ee'; c.beginPath(); c.roundRect(8, 8, w - 16, h - 16, 26); c.fill(); c.stroke();
  txt(c, 'SON TASLAK', w / 2, h * .13, h * .095, PLUM);
  c.lineWidth = 5; c.beginPath(); c.moveTo(w * .1, h * .22); c.lineTo(w * .9, h * .22); c.stroke();
  const rows = [['AB ÜLKELERİ', true], ['İNGİLTERE', true], ['TÜRKİYE', false]];
  rows.forEach(([s, ok], i) => { if (n <= i) return; const y = h * (.36 + i * .22);
    txt(c, s, w * .1, y, h * .085, ok ? PLUM : '#c8323a', { align: 'left' });
    const x = w * .84; c.lineWidth = 16; c.strokeStyle = ok ? '#3f9a3a' : '#d02f3a'; c.beginPath();
    if (ok) { c.moveTo(x - 34, y); c.lineTo(x - 10, y + 24); c.lineTo(x + 32, y - 28); } else { c.moveTo(x - 28, y - 28); c.lineTo(x + 28, y + 28); c.moveTo(x + 28, y - 28); c.lineTo(x - 28, y + 28); }
    c.stroke(); c.strokeStyle = PLUM; });
}
// a factory behind a shield
function drawShield(c, w, h) {
  c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = 12;
  c.fillStyle = '#9cc8dc'; c.beginPath(); c.moveTo(w * .06, h * .86); c.lineTo(w * .06, h * .48); c.lineTo(w * .26, h * .34); c.lineTo(w * .26, h * .48); c.lineTo(w * .46, h * .34); c.lineTo(w * .46, h * .48); c.lineTo(w * .66, h * .34); c.lineTo(w * .66, h * .86); c.closePath(); c.fill(); c.stroke();
  c.fillStyle = '#c9d2e8'; c.beginPath(); c.roundRect(w * .52, h * .12, w * .09, h * .3, 6); c.fill(); c.stroke();
  c.fillStyle = '#2f5fd0'; c.beginPath(); c.moveTo(w * .72, h * .3); c.quadraticCurveTo(w * .84, h * .26, w * .94, h * .2); c.lineTo(w * .94, h * .56); c.quadraticCurveTo(w * .94, h * .82, w * .72, h * .94);
  c.quadraticCurveTo(w * .5, h * .82, w * .5, h * .56); c.lineTo(w * .5, h * .2); c.quadraticCurveTo(w * .6, h * .26, w * .72, h * .3); c.closePath(); c.fill(); c.stroke();
  c.strokeStyle = '#ffe15a'; c.lineWidth = 16; c.beginPath(); c.moveTo(w * .6, h * .56); c.lineTo(w * .7, h * .68); c.lineTo(w * .85, h * .44); c.stroke();
}
// a speech bubble with "!"
function drawBubble(c, w, h) {
  c.lineJoin = 'round'; c.fillStyle = '#fbf7ee'; c.strokeStyle = PLUM; c.lineWidth = w * .05;
  c.beginPath(); c.ellipse(w / 2, h * .44, w * .44, h * .36, 0, 0, 6.29); c.fill(); c.stroke();
  c.beginPath(); c.moveTo(w * .3, h * .74); c.lineTo(w * .2, h * .96); c.lineTo(w * .46, h * .79); c.closePath(); c.fill(); c.stroke();
  c.fillStyle = '#fbf7ee'; c.beginPath(); c.ellipse(w / 2, h * .44, w * .4, h * .32, 0, 0, 6.29); c.fill();
  txt(c, '!', w / 2, h * .46, h * .52, '#e2463f');
}
// the chain: five links, the middle one is TR
function drawChain(c, w, h) {
  c.lineJoin = c.lineCap = 'round';
  for (let i = 0; i < 5; i++) {
    const x = w * (.13 + i * .185), y = h * .5, tr = i === 2, horiz = i % 2 === 0;
    c.save(); c.translate(x, y);
    const rw = horiz ? w * .12 : w * .085, rh = horiz ? h * .3 : h * .38;
    c.strokeStyle = PLUM; c.lineWidth = w * .06; c.beginPath(); c.roundRect(-rw, -rh, rw * 2, rh * 2, rh); c.stroke();
    c.strokeStyle = tr ? '#e2463f' : '#c9d2e8'; c.lineWidth = w * .035; c.beginPath(); c.roundRect(-rw, -rh, rw * 2, rh * 2, rh); c.stroke();
    if (tr) txt(c, 'TR', 0, 2, h * .2, '#e2463f', { lw: 12, stroke: '#fff4ec' });
    c.restore();
  }
}
// the market: an open door; n = 1 the card reader says no
function drawMarket(c, w, h, n) {
  c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = 12;
  c.fillStyle = '#fbf7ee'; c.beginPath(); c.roundRect(8, 8, w - 16, h - 16, 36); c.fill(); c.stroke();
  c.fillStyle = '#e2463f'; c.beginPath(); c.roundRect(w * .08, h * .08, w * .84, h * .16, 14); c.fill(); c.stroke();
  txt(c, 'MARKET', w / 2, h * .165, h * .09, '#fff4ec');
  c.fillStyle = '#9fd3ff'; c.beginPath(); c.roundRect(w * .1, h * .32, w * .38, h * .56, 10); c.fill(); c.stroke();
  c.fillStyle = '#58b848'; c.beginPath(); c.moveTo(w * .15, h * .62); c.lineTo(w * .32, h * .62); c.lineTo(w * .32, h * .54); c.lineTo(w * .44, h * .66); c.lineTo(w * .32, h * .78); c.lineTo(w * .32, h * .7); c.lineTo(w * .15, h * .7); c.closePath(); c.fill(); c.stroke();
  c.fillStyle = '#4a5a8a'; c.beginPath(); c.roundRect(w * .58, h * .42, w * .3, h * .42, 16); c.fill(); c.stroke();
  c.fillStyle = '#cfe4ff'; c.beginPath(); c.roundRect(w * .62, h * .47, w * .22, h * .12, 6); c.fill(); c.stroke();
  c.fillStyle = '#ffd84a'; c.save(); c.translate(w * .73, h * .36); c.rotate(.2); c.beginPath(); c.roundRect(-w * .1, -h * .05, w * .2, h * .1, 8); c.fill(); c.stroke(); c.restore();
  txt(c, 'İNDİRİM', w * .73, h * .7, h * .045, '#fbf7ee');
  if (Math.round(n) >= 1) { c.strokeStyle = '#d02f3a'; c.lineWidth = 26; c.beginPath(); c.moveTo(w * .6, h * .44); c.lineTo(w * .86, h * .82); c.moveTo(w * .86, h * .44); c.lineTo(w * .6, h * .82); c.stroke(); }
}
// the scale of the talks: AB vs TR, tilt -1..1
function drawScale(c, w, h, tilt) {
  c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM;
  c.fillStyle = '#fbf7ee'; c.lineWidth = 14; c.beginPath(); c.roundRect(10, 10, w - 20, h - 20, 44); c.fill(); c.stroke();
  const cx = w / 2, cy = h * .3, L = w * .3, a = tilt * .3, dx = Math.cos(a) * L, dy = Math.sin(a) * L;
  c.lineWidth = 16; c.beginPath(); c.moveTo(cx, cy); c.lineTo(cx, h * .8); c.moveTo(cx - w * .14, h * .82); c.lineTo(cx + w * .14, h * .82); c.stroke();
  c.beginPath(); c.moveTo(cx - dx, cy - dy); c.lineTo(cx + dx, cy + dy); c.stroke();
  for (const [s, col, t2] of [[-1, '#2f5fd0', 'AB'], [1, '#e2463f', 'TR']]) {
    const px = cx + s * dx, py = cy + s * dy;
    c.lineWidth = 7; c.beginPath(); c.moveTo(px, py); c.lineTo(px - w * .09, py + h * .22); c.moveTo(px, py); c.lineTo(px + w * .09, py + h * .22); c.stroke();
    c.lineWidth = 12; c.fillStyle = '#c9d2e8'; c.beginPath(); c.moveTo(px - w * .12, py + h * .22); c.quadraticCurveTo(px, py + h * .36, px + w * .12, py + h * .22); c.closePath(); c.fill(); c.stroke();
    c.fillStyle = col; c.lineWidth = 8; c.beginPath(); c.arc(px, py + h * .14, w * .07, 0, 6.29); c.fill(); c.stroke();
    txt(c, t2, px, py + h * .145, w * .05, '#fff4ec');
  }
  c.fillStyle = '#ffd84a'; c.lineWidth = 10; c.beginPath(); c.arc(cx, cy, w * .035, 0, 6.29); c.fill(); c.stroke();
}
// a shop / building sign board
function drawSignBoard(text, bg, fg) {
  return (c, w, h) => { c.lineJoin = 'round'; c.fillStyle = bg; c.strokeStyle = PLUM; c.lineWidth = 14; c.beginPath(); c.roundRect(10, 10, w - 20, h - 20, 22); c.fill(); c.stroke();
    c.strokeStyle = fg; c.lineWidth = 5; c.globalAlpha = .6; c.beginPath(); c.roundRect(28, 28, w - 56, h - 56, 12); c.stroke(); c.globalAlpha = 1;
    let fs = h * .5; c.font = `900 ${fs}px ${FONT}`; const m = c.measureText(text).width; if (m > w - 90) fs *= (w - 90) / m;
    txt(c, text, w / 2, h * .54, fs, fg); };
}

// ---------------------------------------------------------------- the car (front toward +x)
const CAR_COL = '#2fb5a8';
function makeCar(col = CAR_COL) {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.BoxGeometry(1.9, .42, .9), flat(col)); body.position.y = .42; g.add(body);
  for (const x of [-.97, .97]) { const bm = new THREE.Mesh(new THREE.BoxGeometry(.08, .12, .94), flat('#2a2f52')); bm.position.set(x, .3, 0); g.add(bm); }
  const cab = new THREE.Mesh(new THREE.BoxGeometry(1.05, .34, .8), flat('#bfe6ff')); cab.position.set(-.12, .8, 0); g.add(cab);
  const roof = new THREE.Mesh(new THREE.BoxGeometry(.92, .06, .82), flat(new THREE.Color(col).multiplyScalar(.78))); roof.position.set(-.14, .99, 0); g.add(roof);
  for (const x of [-.12]) { const p = new THREE.Mesh(new THREE.BoxGeometry(.07, .34, .82), flat(new THREE.Color(col).multiplyScalar(.78))); p.position.set(x, .8, 0); g.add(p); }
  const stripe = new THREE.Mesh(new THREE.BoxGeometry(1.7, .05, .92), flat('#f4f6ff')); stripe.position.set(0, .5, 0); g.add(stripe);
  g.userData.wheels = [];
  for (const x of [-.6, .6]) for (const z of [-.42, .42]) {
    const w = new THREE.Group(); w.position.set(x, .2, z); g.add(w);
    const tyre = new THREE.Mesh(new THREE.CylinderGeometry(.2, .2, .14, 22), flat('#2a2f52')); tyre.rotation.x = Math.PI / 2; w.add(tyre);
    const hub = new THREE.Mesh(new THREE.BoxGeometry(.24, .05, .16), flat('#c9d2e8')); hub.userData.noShadow = true; w.add(hub);
    g.userData.wheels.push(w);
  }
  for (const z of [-.3, .3]) {
    const hl = new THREE.Mesh(new THREE.BoxGeometry(.05, .07, .16), new THREE.MeshBasicMaterial({ color: HDR(2.2, 2.0, 1.5) })); hl.position.set(1.0, .55, z); g.add(hl);
    const tl = new THREE.Mesh(new THREE.BoxGeometry(.05, .06, .16), new THREE.MeshBasicMaterial({ color: HDR(1.8, .25, .25) })); tl.position.set(-.96, .55, z); g.add(tl);
  }
  return g;
}
function moveCar(car, x, x0 = 0) { car.position.x = x; for (const w of car.userData.wheels) w.rotation.z = -(x - x0) / .2; }

// ---------------------------------------------------------------- FABRİKA (x = 0)
const CARF = V(.15, 0, -.85), HEROF = { x: -.55, z: -.12 }, LAMPF = V(.15, 3.1, -.45);
function pendant(g, p, color) {
  const cord = new THREE.Mesh(new THREE.CylinderGeometry(.012, .012, 1.8, 6), flat('#2a2f52')); cord.position.set(p.x, p.y + 1.05, p.z); cord.userData.noShadow = true; g.add(cord);
  const sh = new THREE.Mesh(new THREE.CylinderGeometry(.1, .46, .3, 26, 1, true), new THREE.MeshLambertMaterial({ color, side: THREE.DoubleSide })); sh.position.set(p.x, p.y + .12, p.z); sh.userData.noShadow = true; g.add(sh);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(.09, 14, 10), new THREE.MeshBasicMaterial({ color: HDR(2.8, 2.05, 1.0) })); bulb.position.copy(p); g.add(bulb);
}
function buildFabrika(scene) {
  const g = new THREE.Group(); scene.add(g);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(16, 10), painted(stoneTex({ base: '#c4cbe4', seam: '#98a2c6', bw: 192, bh: 192, rep: [8, 5], seed: 7 }))); fl.rotation.x = -Math.PI / 2; fl.position.set(0, 0, 1); g.add(fl);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(16, 7), painted(stoneTex({ base: '#a6c2e2', seam: '#7f9cc8', bw: 256, bh: 128, rep: [6, 3], seed: 11 }))); wall.position.set(0, 3.5, -3); g.add(wall);
  const band = new THREE.Mesh(new THREE.BoxGeometry(16, .3, .05), painted(tileTex({ a: '#f0c455', b: '#2a3a6e', rep: [40, 1] }))); band.position.set(0, 1.05, -2.95); g.add(band);
  const lam = new THREE.Mesh(new THREE.BoxGeometry(16, .9, .05), flat('#5b6aa8')); lam.position.set(0, .45, -2.96); g.add(lam);
  // high windows: cool daylight panes
  for (const x of [-3.6, -1.2, 1.2, 3.6]) {
    const fr = new THREE.Mesh(new THREE.BoxGeometry(1.5, 1.0, .06), flat('#eef3fb')); fr.position.set(x, 3.7, -2.95); g.add(fr);
    const pane = new THREE.Mesh(new THREE.PlaneGeometry(1.3, .82), new THREE.MeshBasicMaterial({ color: HDR(.75, .95, 1.35) })); pane.position.set(x, 3.7, -2.91); g.add(pane);
    const mull = new THREE.Mesh(new THREE.BoxGeometry(.05, .82, .04), flat('#eef3fb')); mull.position.set(x, 3.7, -2.9); g.add(mull);
  }
  // the assembly platform with yellow edges
  const pl = new THREE.Mesh(new THREE.BoxGeometry(2.7, .08, 1.4), flat('#8a96c0')); pl.position.set(CARF.x, .04, CARF.z); g.add(pl);
  for (const dz of [-.72, .72]) { const e = new THREE.Mesh(new THREE.BoxGeometry(2.7, .09, .05), painted(tileTex({ a: '#f0c455', b: '#2a2f52', rep: [14, 1] }))); e.position.set(CARF.x, .045, CARF.z + dz); g.add(e); }
  // tyre stacks and boxes along the wall
  for (const [x, n] of [[-2.3, 4], [-1.6, 3], [2.3, 2]]) for (let i = 0; i < n; i++) { const ty = new THREE.Mesh(new THREE.TorusGeometry(.24, .1, 10, 22), flat('#2a2f52')); ty.rotation.x = Math.PI / 2; ty.position.set(x, .1 + i * .2, -2.4); g.add(ty); }
  for (const [x, y, c] of [[1.75, .3, '#e8b23e'], [2.85, .3, '#e2463f'], [2.85, .9, '#58b848']]) { const b = new THREE.Mesh(new THREE.BoxGeometry(.6, .6, .6), flat(c)); b.position.set(x, y, -2.45); g.add(b); }
  dyn.carF = makeCar(); dyn.carF.position.copy(CARF); g.add(dyn.carF);
  pendant(g, LAMPF, '#f0c455'); pendant(g, V(-2.6, 3.1, -1.2), '#3fbcae'); pendant(g, V(2.8, 3.1, -1.2), '#3fbcae');
  const L = new THREE.Group();
  L.add(new THREE.HemisphereLight('#c9d6ff', '#8a80a8', 1.35));
  const key = new THREE.SpotLight('#ffd49a', 9, 12, 1.1, .7, 1.3); key.position.copy(LAMPF); key.target.position.set(0, 0, -.6);
  key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -.0015; key.shadow.radius = 4; L.add(key); L.add(key.target);
  const fill = new THREE.DirectionalLight('#b9c8ff', .65); fill.position.set(2, 3, 6); fill.target.position.set(0, 1, -1); L.add(fill); L.add(fill.target);
  scene.add(L); sets.fab = { g, L };
  shadows(g);
  dyn.fBeam = beam(scene, LAMPF.toArray(), [0, .1, -.6], { r0: .16, r1: 1.9, color: '#ffe2a8', strength: .1 });
  dyn.fGlow = glow(scene, LAMPF.toArray(), '#ffc978', 1.1, .45);
}

// ---------------------------------------------------------------- SINIR (x = 200)
const POST = V(200.95, 0, -1.25), BOOTH = V(201.95, 0, -1.85), MEMS = { x: 201.25, z: -.72 }, LAMPS = V(199.8, 3.15, -1.2), CARZ = -.2;
function skyTex(top, mid, low, hills, seed = 3) {
  return canvasTex(2048, 1024, (c, w, h) => {
    const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, D(top)); gr.addColorStop(.62, D(mid)); gr.addColorStop(.8, D(low)); c.fillStyle = gr; c.fillRect(0, 0, w, h);
    let s = seed; const R = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
    c.fillStyle = D('#fff6d8', .8); for (let i = 0; i < 70; i++) { c.beginPath(); c.arc(R() * w, R() * h * .45, 1.5 + R() * 2.5, 0, 6.29); c.fill(); }
    for (const [k, col] of hills) { c.fillStyle = D(col); c.beginPath(); c.moveTo(0, h); for (let x = 0; x <= w; x += 32) c.lineTo(x, h * (k + .05 * Math.sin(x / 210 + k * 9) + .03 * Math.sin(x / 77 + k * 3))); c.lineTo(w, h); c.closePath(); c.fill();
      c.strokeStyle = D('#1b1a3a', .5); c.lineWidth = 3; c.stroke(); }
  });
}
function buildSinir(scene) {
  const g = new THREE.Group(); g.position.x = 200; scene.add(g);
  const sky = new THREE.Mesh(new THREE.PlaneGeometry(26, 11), new THREE.MeshBasicMaterial({ map: skyTex('#2c3378', '#8a5aa8', '#f2a06a', [[.72, '#5a5aa0'], [.8, '#3f4a86']]) })); sky.position.set(0, 3.6, -8); g.add(sky);
  const grass = new THREE.Mesh(new THREE.PlaneGeometry(26, 12), flat('#4f8a7a')); grass.rotation.x = -Math.PI / 2; grass.position.set(0, -.01, -2); g.add(grass);
  const road = new THREE.Mesh(new THREE.PlaneGeometry(26, 2.4), painted(canvasTex(1024, 256, (c, w, h) => {
    c.fillStyle = '#5a6084'; c.fillRect(0, 0, w, h); c.fillStyle = '#6a7096'; for (let i = 0; i < 300; i++) { c.globalAlpha = .4; c.fillRect(Math.random() * w, Math.random() * h, 3, 3); } c.globalAlpha = 1;
    c.fillStyle = '#f2ead8'; for (let x = 10; x < w; x += 128) c.fillRect(x, h * .48, 64, h * .05); c.fillStyle = '#e8e2d2'; c.fillRect(0, 4, w, 10); c.fillRect(0, h - 14, w, 10);
  }, [6, 1])));
  road.rotation.x = -Math.PI / 2; road.position.set(0, .005, -.15); g.add(road);
  // the customs booth with a lit window and a red roof
  const bx = BOOTH.x - 200;
  const bo = new THREE.Mesh(new THREE.BoxGeometry(1.1, 2.1, 1.0), flat('#e8e2d2')); bo.position.set(bx, 1.05, BOOTH.z); g.add(bo);
  const rf = new THREE.Mesh(new THREE.BoxGeometry(1.45, .16, 1.3), flat('#e2463f')); rf.position.set(bx, 2.18, BOOTH.z); g.add(rf);
  const win = new THREE.Mesh(new THREE.PlaneGeometry(.78, .6), new THREE.MeshBasicMaterial({ color: HDR(1.7, 1.25, .7) })); win.position.set(bx, 1.35, BOOTH.z + .51); g.add(win);
  const sill = new THREE.Mesh(new THREE.BoxGeometry(.9, .06, .14), flat('#5b6aa8')); sill.position.set(bx, 1.03, BOOTH.z + .55); g.add(sill);
  const sign = board(1.2, .32, drawSignBoard('GÜMRÜK', '#2f5fd0', '#ffe15a')); sign.position.set(bx, 2.48, BOOTH.z + .3); g.add(sign);
  // the barrier: a post and an arm that lifts (the arm points toward the camera, across the road)
  const px = POST.x - 200;
  const po = new THREE.Mesh(new THREE.BoxGeometry(.18, 1.0, .18), flat('#f2ead8')); po.position.set(px, .5, POST.z); g.add(po);
  const pc = new THREE.Mesh(new THREE.BoxGeometry(.22, .16, .22), flat('#e2463f')); pc.position.set(px, .98, POST.z); g.add(pc);
  dyn.arm = new THREE.Group(); dyn.arm.position.set(px, .98, POST.z); g.add(dyn.arm);
  const arm = new THREE.Mesh(new THREE.BoxGeometry(.09, .09, 2.3), painted(canvasTex(512, 32, (c, w, h) => { for (let k = 0; k < 8; k++) { c.fillStyle = k % 2 ? '#f6f2ea' : '#e2463f'; c.fillRect(k * w / 8, 0, w / 8, h); } })));
  arm.geometry.attributes.uv.array.forEach((v, i, a) => {}); arm.position.set(0, 0, 1.15); arm.rotation.y = 0; dyn.arm.add(arm);
  const rest = new THREE.Mesh(new THREE.BoxGeometry(.1, .9, .1), flat('#f2ead8')); rest.position.set(px, .45, POST.z + 2.35); g.add(rest);
  // the street lamp (key)
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(.05, .07, 3.2, 10), flat('#2a2f52')); pole.position.set(LAMPS.x - 200 - .45, 1.6, LAMPS.z - .2); g.add(pole);
  const lar = new THREE.Mesh(new THREE.BoxGeometry(.5, .05, .05), flat('#2a2f52')); lar.position.set(LAMPS.x - 200 - .2, 3.2, LAMPS.z - .2); g.add(lar);
  const lh = new THREE.Mesh(new THREE.CylinderGeometry(.06, .2, .14, 18, 1, true), new THREE.MeshLambertMaterial({ color: '#2a2f52', side: THREE.DoubleSide })); lh.position.set(LAMPS.x - 200, 3.22, LAMPS.z); lh.userData.noShadow = true; g.add(lh);
  const lb = new THREE.Mesh(new THREE.SphereGeometry(.07, 12, 8), new THREE.MeshBasicMaterial({ color: HDR(2.8, 2.1, 1.1) })); lb.position.set(LAMPS.x - 200, LAMPS.y, LAMPS.z); g.add(lb);
  dyn.carS = makeCar(); dyn.carS.position.set(197, 0, CARZ); g.add(dyn.carS); dyn.carS.position.x -= 200;
  dyn.carS2 = makeCar('#e8603f'); dyn.carS2.position.set(-6, 0, CARZ + .1); g.add(dyn.carS2);
  const L = new THREE.Group();
  L.add(new THREE.HemisphereLight('#9aa8ff', '#6a6096', 1.25));
  const key = new THREE.SpotLight('#ffd49a', 10, 12, 1.1, .7, 1.2); key.position.copy(LAMPS); key.target.position.set(200.5, 0, -.4);
  key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -.0015; key.shadow.radius = 4; L.add(key); L.add(key.target);
  const fill = new THREE.DirectionalLight('#b9c0ff', .55); fill.position.set(203, 3, 6); fill.target.position.set(200.5, 1, -1); L.add(fill); L.add(fill.target);
  const winL = new THREE.PointLight('#ffc070', 2.2, 4, 1.5); winL.position.set(bx, 1.4, BOOTH.z + 1.0); L.add(winL);
  scene.add(L); sets.sin = { g, L };
  shadows(g);
  dyn.sBeam = beam(scene, LAMPS.toArray(), [200.4, .1, -.5], { r0: .14, r1: 1.7, color: '#ffe2a8', strength: .11 });
  dyn.sGlow = glow(scene, LAMPS.toArray(), '#ffc978', 1.0, .5);
}

// ---------------------------------------------------------------- ŞEHİR (x = 300)
const LAMPC = V(300.2, 3.15, -1.35), CARC0 = 299.0, CARC1 = 300.2, CZ = -.85;
const MEMC1 = { x: 299.85, z: -.25 }, MEMC2 = { x: 301.3, z: -.22 }, ALM = { x: 298.5, z: .02 }, BSK0 = { x: 301.98, z: -.5 }, BSK1 = { x: 301.75, z: -.45 };
function buildSehir(scene) {
  const g = new THREE.Group(); g.position.x = 300; scene.add(g);
  const sky = new THREE.Mesh(new THREE.PlaneGeometry(26, 11), new THREE.MeshBasicMaterial({ map: skyTex('#27306e', '#5a4a96', '#c27a8a', [[.86, '#3a3f78']], 9) })); sky.position.set(0, 3.6, -8); g.add(sky);
  const walk = new THREE.Mesh(new THREE.PlaneGeometry(26, 3), painted(stoneTex({ base: '#c4c8e0', seam: '#9aa0c4', bw: 128, bh: 128, rep: [18, 2], seed: 5 }))); walk.rotation.x = -Math.PI / 2; walk.position.set(0, .01, -2.6); g.add(walk);
  const road = new THREE.Mesh(new THREE.PlaneGeometry(26, 4), flat('#5a6084')); road.rotation.x = -Math.PI / 2; road.position.set(0, 0, .3); g.add(road);
  const kerb = new THREE.Mesh(new THREE.BoxGeometry(26, .1, .16), flat('#e8e2d2')); kerb.position.set(0, .05, -1.62); g.add(kerb);
  // BAYİ: a blue showroom with a warm lit window
  const bf = new THREE.Mesh(new THREE.BoxGeometry(3.0, 3.2, .3), flat('#8fb8dc')); bf.position.set(-1.4, 1.6, -3.0); g.add(bf);
  const bw = new THREE.Mesh(new THREE.PlaneGeometry(2.3, 1.7), new THREE.MeshBasicMaterial({ color: HDR(1.35, 1.1, .78) })); bw.position.set(-1.4, 1.15, -2.83); g.add(bw);
  for (const [x, y, w, h] of [[-1.4, 2.04, 2.5, .1], [-1.4, .26, 2.5, .1], [-2.6, 1.15, .1, 1.86], [-.2, 1.15, .1, 1.86], [-1.4, 1.15, .06, 1.7]]) { const f = new THREE.Mesh(new THREE.BoxGeometry(w, h, .08), flat('#eef3fb')); f.position.set(x, y, -2.8); g.add(f); }
  const bs = board(1.6, .44, drawSignBoard('BAYİ', '#e2463f', '#fff4ec')); bs.position.set(-1.4, 2.5, -2.82); g.add(bs);
  // BELEDİYE: a stone hall with columns, steps and a pediment
  const hf = new THREE.Mesh(new THREE.BoxGeometry(3.8, 3.8, .3), painted(stoneTex({ base: '#e6dcc4', seam: '#b9a98c', bw: 128, bh: 64, rep: [4, 4], seed: 13 }))); hf.position.set(2.1, 1.9, -3.1); g.add(hf);
  const door = new THREE.Mesh(new THREE.PlaneGeometry(.9, 1.6), flat('#4a3a6a')); door.position.set(2.1, .95, -2.94); g.add(door);
  const tr = new THREE.Mesh(new THREE.PlaneGeometry(.9, .3), new THREE.MeshBasicMaterial({ color: HDR(1.5, 1.15, .7) })); tr.position.set(2.1, 1.92, -2.94); g.add(tr);
  for (let i = 0; i < 3; i++) { const st = new THREE.Mesh(new THREE.BoxGeometry(3.6 - i * .3, .1, .5 - i * .12), flat('#d6cfc2')); st.position.set(2.1, .05 + i * .1, -2.55 - i * .06); g.add(st); }
  for (const x of [.6, 1.35, 2.85, 3.6]) { const col = new THREE.Mesh(new THREE.CylinderGeometry(.12, .14, 2.7, 16), flat('#f2ead8')); col.position.set(x, 1.6, -2.62); g.add(col);
    const cap = new THREE.Mesh(new THREE.BoxGeometry(.36, .1, .36), flat('#f2ead8')); cap.position.set(x, 3.0, -2.62); g.add(cap); }
  const ent = new THREE.Mesh(new THREE.BoxGeometry(3.6, .26, .5), flat('#efe6d0')); ent.position.set(2.1, 3.17, -2.66); g.add(ent);
  const ped = new THREE.Shape(); ped.moveTo(-1.85, 0); ped.lineTo(0, .65); ped.lineTo(1.85, 0); ped.closePath();
  const pm = new THREE.Mesh(new THREE.ExtrudeGeometry(ped, { depth: .4, bevelEnabled: false }), flat('#efe6d0')); pm.position.set(2.1, 3.3, -2.9); g.add(pm);
  const hs = board(1.9, .36, drawSignBoard('BELEDİYE', '#2f5fd0', '#ffe15a')); hs.position.set(2.1, 3.17, -2.39); g.add(hs);
  // lamps: a street lamp (key) and two warm door lanterns
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(.05, .07, 3.2, 10), flat('#2a2f52')); pole.position.set(LAMPC.x - 300 - .45, 1.6, LAMPC.z - .2); g.add(pole);
  const lar = new THREE.Mesh(new THREE.BoxGeometry(.5, .05, .05), flat('#2a2f52')); lar.position.set(LAMPC.x - 300 - .2, 3.2, LAMPC.z - .2); g.add(lar);
  const lh = new THREE.Mesh(new THREE.CylinderGeometry(.06, .2, .14, 18, 1, true), new THREE.MeshLambertMaterial({ color: '#2a2f52', side: THREE.DoubleSide })); lh.position.set(LAMPC.x - 300, 3.22, LAMPC.z); lh.userData.noShadow = true; g.add(lh);
  const lb = new THREE.Mesh(new THREE.SphereGeometry(.07, 12, 8), new THREE.MeshBasicMaterial({ color: HDR(2.8, 2.1, 1.1) })); lb.position.set(LAMPC.x - 300, LAMPC.y, LAMPC.z); g.add(lb);
  for (const x of [1.0, 3.2]) { const lt = new THREE.Mesh(new THREE.SphereGeometry(.09, 12, 8), new THREE.MeshBasicMaterial({ color: HDR(2.4, 1.7, .8) })); lt.position.set(x, 2.1, -2.48); g.add(lt); }
  dyn.carC = makeCar(); dyn.carC.position.set(CARC0 - 300, 0, CZ); g.add(dyn.carC);
  const L = new THREE.Group();
  L.add(new THREE.HemisphereLight('#a6b2ff', '#6e6498', 1.3));
  const key = new THREE.SpotLight('#ffd49a', 10, 12, 1.15, .7, 1.2); key.position.copy(LAMPC); key.target.position.set(300.8, 0, -.5);
  key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -.0015; key.shadow.radius = 4; L.add(key); L.add(key.target);
  const fill = new THREE.DirectionalLight('#b9c0ff', .6); fill.position.set(303, 3, 6); fill.target.position.set(300.5, 1, -1); L.add(fill); L.add(fill.target);
  const shop = new THREE.PointLight('#ffc070', 2.0, 4.5, 1.5); shop.position.set(298.6, 1.3, -2.0); L.add(shop);
  scene.add(L); sets.seh = { g, L };
  shadows(g);
  dyn.cBeam = beam(scene, LAMPC.toArray(), [300.6, .1, -.6], { r0: .14, r1: 1.8, color: '#ffe2a8', strength: .1 });
  dyn.cGlow = glow(scene, LAMPC.toArray(), '#ffc978', 1.0, .5);
}


// ---------------------------------------------------------------- line / word time helpers (script.txt lines)
let WORDS = [], LF = [], LN = [];
const clamp01 = x => Math.max(0, Math.min(1, x));
const LS = i => WORDS[LF[i]].start;
const LE = i => WORDS[LF[i] + LN[i] - 1].end;
const WI = (i, k) => WORDS[LF[i] + (k < 0 ? LN[i] + k : k)].start;
const inL = (t, a, b = a) => t >= LS(a) - .15 && t < (b + 1 < LN.length ? LS(b + 1) - .15 : DUR);
const OX = { fab: 0, sin: 200, seh: 300, top: 400 };
const CREAM = '#fbf7ee', RED = '#e2463f', YEL = '#f2c23a', BLUE = '#3f86d6', GRAY = '#b9b2c6', GREEN = '#4ac86a', TEAL = '#3fb8a8';

// ---------------------------------------------------------------- extra drawings
function drawFactories(c, w, h, n) {
  c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = 12; n = Math.round(n);
  c.fillStyle = '#fbf7ee'; c.beginPath(); c.roundRect(8, 8, w - 16, h - 16, 36); c.fill(); c.stroke();
  txt(c, 'YENİ MODEL NEREDE?', w / 2, h * .14, h * .085, PLUM);
  for (const [cx, lab, col] of [[.28, 'TR', '#c9d2e8'], [.72, 'AB', '#9cc8dc']]) {
    const x = w * cx, y = h * .62;
    c.fillStyle = col; c.lineWidth = 10; c.beginPath(); c.moveTo(x - w * .17, y + h * .2); c.lineTo(x - w * .17, y - h * .06); c.lineTo(x - w * .09, y - h * .16); c.lineTo(x - w * .09, y - h * .06);
    c.lineTo(x, y - h * .16); c.lineTo(x, y - h * .06); c.lineTo(x + w * .09, y - h * .16); c.lineTo(x + w * .17, y - h * .16); c.lineTo(x + w * .17, y + h * .2); c.closePath(); c.fill(); c.stroke();
    txt(c, lab, x, y + h * .06, h * .12, lab === 'TR' ? RED : '#2f5fd0');
    if (lab === 'AB' && n >= 1) { c.fillStyle = '#ffe15a'; c.beginPath(); c.arc(x + w * .15, y - h * .2, h * .08, 0, 6.29); c.fill(); c.lineWidth = 7; c.stroke(); txt(c, '€', x + w * .15, y - h * .195, h * .09, '#8a5a1a'); }
    if (lab === 'TR' && n >= 1) txt(c, '?', x + w * .14, y - h * .2, h * .16, RED, { lw: 10, stroke: '#fbf7ee' });
  }
  if (n >= 1) { c.strokeStyle = '#3f9a3a'; c.lineWidth = 16; c.beginPath(); c.moveTo(w * .42, h * .5); c.lineTo(w * .55, h * .5); c.stroke(); c.beginPath(); c.moveTo(w * .53, h * .44); c.lineTo(w * .58, h * .5); c.lineTo(w * .53, h * .56); c.stroke(); }
}
function drawParts(c, w, h, q) {
  c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = 12;
  c.fillStyle = '#fbf7ee'; c.beginPath(); c.roundRect(8, 8, w - 16, h - 16, 36); c.fill(); c.stroke();
  const gear = (x, y, r, col) => { c.fillStyle = col; c.lineWidth = 9; c.beginPath(); for (let k = 0; k < 16; k++) { const a = k / 16 * 6.283, rr = k % 2 ? r : r * 1.22; c.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } c.closePath(); c.fill(); c.stroke();
    c.fillStyle = '#fbf7ee'; c.beginPath(); c.arc(x, y, r * .38, 0, 6.29); c.fill(); c.stroke(); };
  gear(w * .2, h * .42, h * .14, '#f0c455'); gear(w * .33, h * .62, h * .1, '#9cc8dc');
  txt(c, '%38', w * .66, h * .42, h * .26, RED); txt(c, 'YAN SANAYİ', w * .66, h * .7, h * .1, PLUM);
  if (Math.round(q) >= 1) txt(c, '?', w * .88, h * .2, h * .2, RED, { lw: 10, stroke: '#fbf7ee' });
}
function drawCal(c, w, h) {
  c.lineJoin = 'round'; c.strokeStyle = PLUM; c.lineWidth = 12; c.fillStyle = '#fbf7ee'; c.beginPath(); c.roundRect(8, 20, w - 16, h - 28, 24); c.fill(); c.stroke();
  c.fillStyle = RED; c.beginPath(); c.roundRect(8, 20, w - 16, h * .26, [24, 24, 0, 0]); c.fill(); c.stroke();
  txt(c, 'ARALIK', w / 2, 20 + h * .13, h * .13, '#fbf7ee'); txt(c, '3', w / 2, h * .66, h * .4, PLUM);
  for (const x of [.3, .7]) { c.fillStyle = '#c9d2e8'; c.beginPath(); c.roundRect(w * x - 8, 4, 16, 36, 8); c.fill(); c.stroke(); }
}
function drawPlate2(text, bg, fg) { return (c, w, h) => { c.lineJoin = 'round'; c.fillStyle = bg; c.strokeStyle = PLUM; c.lineWidth = 12; c.beginPath(); c.roundRect(8, 8, w - 16, h - 16, 16); c.fill(); c.stroke(); txt(c, text, w / 2, h * .55, h * .55, fg); }; }
function drawEVChina(c, w, h) {   // a little electric car with a price tag: cheap imports
  c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = 12; c.fillStyle = '#fbf7ee'; c.beginPath(); c.roundRect(8, 8, w - 16, h - 16, 36); c.fill(); c.stroke();
  c.fillStyle = RED; c.beginPath(); c.roundRect(w * .12, h * .45, w * .62, h * .2, 14); c.fill(); c.stroke(); c.beginPath(); c.roundRect(w * .24, h * .3, w * .36, h * .17, 12); c.fill(); c.stroke();
  c.fillStyle = '#2a2f52'; for (const x of [.24, .62]) { c.beginPath(); c.arc(w * x, h * .68, h * .07, 0, 6.29); c.fill(); }
  c.fillStyle = '#ffe15a'; c.beginPath(); c.moveTo(w * .4, h * .1); c.lineTo(w * .31, h * .3); c.lineTo(w * .39, h * .3); c.lineTo(w * .35, h * .42); c.lineTo(w * .47, h * .24); c.lineTo(w * .4, h * .24); c.closePath(); c.fill(); c.lineWidth = 6; c.stroke();
  c.fillStyle = '#ffe15a'; c.lineWidth = 10; c.beginPath(); c.moveTo(w * .76, h * .3); c.lineTo(w * .92, h * .3); c.lineTo(w * .92, h * .5); c.lineTo(w * .76, h * .5); c.lineTo(w * .7, h * .4); c.closePath(); c.fill(); c.stroke();
  txt(c, '€', w * .84, h * .41, h * .14, RED); txt(c, 'UCUZ İTHALAT', w / 2, h * .86, h * .1, PLUM);
}

// ---------------------------------------------------------------- TOPLANTI (x = 400): a meeting room in Brussels
const TB = { z: -1.15 }, DEL = { fr: -1.25, ab: -.35, de: .55, tr: 1.45, z: -1.75 }, DOOR = { x: 2.15, z: -2.62 }, LAMPT = V(400, 3.0, -1.0);
function buildToplanti(scene) {
  const g = new THREE.Group(); g.position.x = 400; scene.add(g);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(12, 9), painted(stoneTex({ base: '#9aa4c8', seam: '#7a84a8', bw: 128, bh: 128, rep: [10, 8], seed: 17 }))); fl.rotation.x = -Math.PI / 2; g.add(fl);
  const carpet = new THREE.Mesh(new THREE.PlaneGeometry(4.6, 2.4), flat('#2f4f9a')); carpet.rotation.x = -Math.PI / 2; carpet.position.set(0, .006, -1.3); g.add(carpet);
  // back wall with a doorway on the right
  const wallMat = painted(stoneTex({ base: '#c8d4ee', seam: '#9aa8cc', bw: 512, bh: 96, rep: [3, 5], seed: 19 }));
  const wl = new THREE.Mesh(new THREE.PlaneGeometry(8.6, 5), wallMat); wl.position.set(-2.4, 2.5, -2.7); g.add(wl);
  const wr = new THREE.Mesh(new THREE.PlaneGeometry(3, 5), wallMat); wr.position.set(4.12, 2.5, -2.7); g.add(wr);
  const wt = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 2.8), wallMat); wt.position.set(DOOR.x, 3.6, -2.7); g.add(wt);
  const out = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 2.2), new THREE.MeshBasicMaterial({ color: HDR(.55, .6, .95) })); out.position.set(DOOR.x, 1.1, -3.6); g.add(out);
  const corr = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 1.2), flat('#7a84b8')); corr.rotation.x = -Math.PI / 2; corr.position.set(DOOR.x, .004, -3.2); g.add(corr);
  for (const [x, w, h, y] of [[DOOR.x - .53, .08, 2.3, 1.15], [DOOR.x + .53, .08, 2.3, 1.15], [DOOR.x, 1.14, .08, 2.26]]) { const f = new THREE.Mesh(new THREE.BoxGeometry(w, h, .14), flat('#eef3fb')); f.position.set(x, y, -2.66); g.add(f); }
  dyn.door = new THREE.Mesh(new THREE.BoxGeometry(.98, 2.18, .06), flat('#8a5a3a')); dyn.door.position.set(DOOR.x + 1.0, 1.1, -2.62); g.add(dyn.door);
  const knob = new THREE.Mesh(new THREE.SphereGeometry(.04, 10, 8), flat('#f0c455')); knob.position.set(-.38, 0, .05); dyn.door.add(knob);
  const band = new THREE.Mesh(new THREE.BoxGeometry(12, .3, .05), painted(tileTex({ a: '#2f5fd0', b: '#f2ead8', rep: [40, 1] }))); band.position.set(0, 2.9, -2.64); g.add(band);
  const lam = new THREE.Mesh(new THREE.BoxGeometry(12, .9, .05), flat('#5b6aa8')); lam.position.set(0, .45, -2.64); g.add(lam);
  // a big window on the left wall area: a cool city view
  const win = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 1.5), new THREE.MeshBasicMaterial({ color: HDR(.7, .85, 1.25) })); win.position.set(-2.6, 1.95, -2.66); g.add(win);
  for (const [x, y, w, h] of [[-2.6, 1.95, .06, 1.5], [-2.6, 1.95, 2.4, .06], [-3.83, 1.95, .08, 1.62], [-1.37, 1.95, .08, 1.62], [-2.6, 2.74, 2.5, .08], [-2.6, 1.16, 2.5, .08]]) { const f = new THREE.Mesh(new THREE.BoxGeometry(w, h, .1), flat('#eef3fb')); f.position.set(x, y, -2.62); g.add(f); }
  // the long table with name plates
  const tt = new THREE.Mesh(new THREE.BoxGeometry(3.6, .07, 1.0), flat('#e8e2d2')); tt.position.set(0, .78, TB.z); g.add(tt);
  const ap = new THREE.Mesh(new THREE.BoxGeometry(3.5, .5, .9), flat('#6a4a8a')); ap.position.set(0, .5, TB.z); g.add(ap);
  for (const [x, lab, col] of [[DEL.fr, 'FR', '#3f5fb0'], [DEL.ab, 'AB', '#2f5fd0'], [DEL.de, 'DE', '#4a4a5a']]) {
    const np = board(.42, .16, drawPlate2(lab, '#fbf7ee', col), 256); np.position.set(x, .9, TB.z + .42); np.rotation.x = -.25; g.add(np);
    const pp = new THREE.Mesh(new THREE.BoxGeometry(.3, .01, .22), flat('#fbf7ee')); pp.position.set(x + .25, .82, TB.z + .1); pp.rotation.y = .2; g.add(pp);
  }
  dyn.trPlate = board(.42, .16, drawPlate2('TR', '#fbf7ee', RED), 256); dyn.trPlate.position.set(DEL.tr, .9, TB.z + .42); dyn.trPlate.rotation.x = -.25; g.add(dyn.trPlate);
  const pend = new THREE.Mesh(new THREE.CylinderGeometry(.5, .5, .06, 32), flat('#f0c455')); pend.position.set(0, 2.95, -1.0); pend.userData.noShadow = true; g.add(pend);
  const bulb = new THREE.Mesh(new THREE.CylinderGeometry(.44, .44, .02, 32), new THREE.MeshBasicMaterial({ color: HDR(2.4, 1.9, 1.1) })); bulb.position.set(0, 2.91, -1.0); g.add(bulb);
  const cord = new THREE.Mesh(new THREE.CylinderGeometry(.012, .012, 1.2, 6), flat('#2a2f52')); cord.position.set(0, 3.55, -1.0); cord.userData.noShadow = true; g.add(cord);
  const L = new THREE.Group();
  L.add(new THREE.HemisphereLight('#c0ccff', '#7a7096', 1.3));
  const key = new THREE.SpotLight('#ffd9a0', 9, 11, 1.1, .7, 1.3); key.position.copy(LAMPT); key.target.position.set(400, 0, -1.2);
  key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -.0015; key.shadow.radius = 4; L.add(key); L.add(key.target);
  const fill = new THREE.DirectionalLight('#b9c8ff', .6); fill.position.set(402, 3, 6); fill.target.position.set(400, 1, -1); L.add(fill); L.add(fill.target);
  const doorL = new THREE.PointLight('#b9c8ff', 1.6, 3.5, 1.5); doorL.position.set(400 + DOOR.x, 1.6, -3.1); L.add(doorL);
  scene.add(L); sets.top = { g, L };
  shadows(g);
  dyn.tGlow = glow(scene, [400, 2.88, -1.0], '#ffc978', 1.4, .35);
}

// ---------------------------------------------------------------- CAST
export const LOOK = {
  kahraman: { hair: '#3a2a24', hat: 'kulah', hatColor: '#f0c455', cloth: '#3f86d6', pocket: true, height: 1.7 },
  memur: { mustache: '#2a1c18', hair: '#2a2024', hat: 'kulah', hatColor: '#2a3a7e', cloth: '#4a5a9a', buttons: '#f0c455', bodyW: 232, headW: 286, headH: 258, height: 1.78 },
  alman: { hair: '#e8c86a', cloth: '#58b848', pattern: 'stripes', height: 1.76, headW: 262, headH: 248 },
  baskan: { hair: '#d9d9e4', mustache: '#d9d9e4', cloth: '#2a2f52', sash: '#e2463f', bodyW: 214, headW: 274, height: 1.72 },
  patron: { mustache: '#2a1c18', hair: '#2a2024', cloth: '#5a3a6a', buttons: '#f0c455', bodyW: 240, headW: 292, headH: 262, height: 1.8 },
  fr: { mustache: '#2a1c18', hair: '#2a2024', hat: 'kulah', hatColor: '#2a3a7e', cloth: '#3f5fb0', collar: true, headW: 280, height: 1.75 },
  ab: { hair: '#8a6a4a', cloth: '#2f5fd0', sash: '#f0c455', headW: 268, height: 1.72 },
  de: { hair: '#e8c86a', cloth: '#4a4a5a', buttons: '#c9d2e8', headW: 284, headH: 256, bodyW: 226, height: 1.8 },
  uk: { hair: '#c87a4a', hat: 'kulah', hatColor: '#2a2a2a', cloth: '#7a2a3a', buttons: '#f0c455', headW: 272, height: 1.76 },
};
const PAT = { x: .95, z: -.15 }, ALM2 = { x: 299.35, z: .05 }, RIV = 300.75;

// ---------------------------------------------------------------- CAMERA (16:9)
const SHOTS = {
  fab: {
    hook: { pos: [-.05, 1.3, 3.3], look: [0, 1.15, -.6], fov: 42 },
    wide: { pos: [0, 1.8, 5.3], look: [0, 1.2, -1], fov: 46 },
    hero: { pos: [HEROF.x + .45, 1.55, 1.7], look: [HEROF.x + .25, 1.5, HEROF.z], fov: 38 },
    pat: { pos: [PAT.x - .35, 1.55, 1.7], look: [PAT.x - .15, 1.5, PAT.z], fov: 38 },
    two: { pos: [.2, 1.5, 3.0], look: [.2, 1.3, -.4], fov: 42 },
    car: { pos: [.5, 1.2, 2.4], look: [.2, 1.02, -.8], fov: 48 },
  },
  sin: {
    wide: { pos: [1.4, 1.6, 4.4], look: [.5, 1.0, -.6], fov: 46 },
    gate: { pos: [2.4, 1.3, 2.8], look: [.95, .95, -.45], fov: 44 },
    mem: { pos: [MEMS.x - 200 + .5, 1.55, 1.8], look: [MEMS.x - 200 + .15, 1.45, MEMS.z], fov: 38 },
  },
  seh: {
    bayi: { pos: [-1.0, 1.55, 3.5], look: [-1.0, 1.2, -.8], fov: 44 },
    bel: { pos: [.85, 1.7, 4.6], look: [.85, 1.2, -.9], fov: 46 },
    wide: { pos: [0, 1.9, 6.2], look: [0, 1.2, -1], fov: 48 },
    mem: { pos: [MEMC2.x - 300 - .4, 1.55, 1.8], look: [MEMC2.x - 300, 1.45, MEMC2.z], fov: 38 },
    hero: { pos: [CARC1 - 300 - .35 + .45, 1.55, 1.8], look: [CARC1 - 300 - .35 + .2, 1.45, .05], fov: 38 },
    heroB: { pos: [CARC0 - 300 - .35 + .45, 1.55, 1.8], look: [CARC0 - 300 - .35 + .2, 1.45, .05], fov: 38 },
  },
  top: {
    wide: { pos: [.4, 1.9, 4.8], look: [.4, 1.3, -1.4], fov: 46 },
    table: { pos: [0, 1.6, 2.6], look: [0, 1.45, -1.6], fov: 40 },
    door: { pos: [1.0, 1.6, 1.7], look: [1.95, 1.4, -2.4], fov: 42 },
    fr: { pos: [DEL.fr + .3, 1.6, 1.1], look: [DEL.fr, 1.55, DEL.z], fov: 36 },
    de: { pos: [DEL.de + .3, 1.6, 1.1], look: [DEL.de, 1.55, DEL.z], fov: 36 },
    ab: { pos: [DEL.ab + .25, 1.6, 1.0], look: [DEL.ab, 1.55, DEL.z], fov: 36 },
  },
};
// [line, set, shot, how ('w' whip, 'g' glide, 'c' cut), opts]
const PLAN = [
  [0, 'fab', 'hook', 'c', { creep: .45, drift: .02 }], [1, 'sin', 'gate'], [2, 'seh', 'bel'], [3, 'fab', 'wide'], [4, 'fab', 'two', 'g'],
  // 1. Gümrük Birliği
  [5, 'sin', 'wide'], [6, 'sin', 'gate', 'g'], [7, 'sin', 'mem', 'w'], [8, 'sin', 'wide', 'w'], [9, 'fab', 'wide'], [10, 'fab', 'pat', 'g'], [11, 'fab', 'two', 'w'], [12, 'fab', 'car', 'w'],
  [13, 'fab', 'wide', 'w'], [15, 'fab', 'hero', 'g'], [16, 'fab', 'two', 'w'], [18, 'fab', 'wide', 'g'], [19, 'sin', 'gate'],
  // 2. Made in Europe
  [20, 'top', 'wide'], [21, 'top', 'ab', 'g'], [22, 'top', 'table', 'w'], [23, 'seh', 'bel'], [25, 'seh', 'wide', 'g'], [26, 'seh', 'bel', 'w'], [27, 'fab', 'car'], [28, 'fab', 'two', 'g'],
  [29, 'top', 'table'], [30, 'top', 'wide', 'g'], [31, 'top', 'wide', 'w'], [32, 'top', 'door', 'g'], [33, 'seh', 'bel'],
  // 3. Kapı nasıl kapandı
  [34, 'top', 'wide'], [35, 'top', 'table', 'g'], [36, 'top', 'fr', 'w'], [37, 'top', 'door', 'w'], [38, 'top', 'wide', 'g'], [39, 'top', 'door', 'w'], [40, 'top', 'ab', 'w'], [41, 'top', 'table', 'g'],
  [42, 'top', 'door', 'w'], [43, 'sin', 'gate'],
  // 4. Kim ne diyor
  [44, 'fab', 'pat'], [45, 'fab', 'car', 'w'], [47, 'fab', 'pat', 'w'], [48, 'fab', 'wide', 'w'], [51, 'top', 'door'], [53, 'top', 'wide', 'g'], [54, 'top', 'table', 'w'], [55, 'top', 'fr', 'w'],
  [56, 'top', 'table', 'w'], [57, 'top', 'de', 'w'], [58, 'seh', 'wide'],
  // 5. Bizi nasıl etkiler
  [59, 'fab', 'hero'], [60, 'sin', 'wide'], [61, 'sin', 'gate', 'g'], [62, 'seh', 'bayi'], [63, 'seh', 'heroB', 'w'], [64, 'seh', 'heroB', 'g', { fov: 34 }],
  [65, 'seh', 'bel', 'w'], [66, 'seh', 'mem', 'w'], [67, 'fab', 'car', undefined, { pos: [-.05, 1.2, 2.4], look: [-.35, 1.02, -.8] }], [69, 'seh', 'bayi', undefined, { pos: [.6, 1.6, 4.2], look: [.6, 1.15, -.9] }], [71, 'seh', 'bayi', 'g', { pos: [.45, 1.55, 3.6], look: [.45, 1.15, -.9] }], [72, 'seh', 'heroB', 'w'],
  [73, 'fab', 'wide'], [74, 'fab', 'pat', 'g'], [75, 'fab', 'two', 'w'], [76, 'fab', 'pat', 'w'], [77, 'fab', 'hero'], [79, 'fab', 'two', 'w'], [80, 'fab', 'hero', 'w'],
  [81, 'seh', 'heroB'], [82, 'seh', 'bayi', 'g'], [83, 'fab', 'wide'], [84, 'fab', 'wide', 'g', { pos: [0, 1.9, 6.0], look: [0, 1.1, -1] }],
  // 6. Sırada ne var
  [85, 'top', 'wide'], [86, 'top', 'ab', 'w'], [87, 'top', 'table', 'w'], [88, 'top', 'wide', 'g'], [90, 'top', 'door', 'w'], [91, 'top', 'table', 'w'], [92, 'top', 'wide', 'g'],
  // özet ve kapanış
  [93, 'fab', 'wide'], [94, 'sin', 'gate'], [95, 'seh', 'wide', 'w', { pos: [-1.2, 1.9, 6.2], look: [-1.2, 1.2, -1] }], [96, 'seh', 'wide', 'g', { pos: [-1.0, 1.7, 5.4], look: [-1.0, 1.15, -1] }], [97, 'fab', 'hook'], [98, 'fab', 'two', 'g'], [99, 'fab', 'hook', 'g'],
];
let SETAT = [];
function cameraPath() {
  const keys = []; let prevSet = null;
  for (const [i, set, shot, how, o = {}] of PLAN) {
    const base = SHOTS[set][shot], ox = OX[set];
    const pos = (o.pos || base.pos).slice(), look = (o.look || base.look).slice(); pos[0] += ox; look[0] += ox;
    const t0 = i === 0 ? 0 : Math.max(0, LS(i) - .2);
    const mv = how || (set === prevSet ? 'g' : 'w');
    const nxt = PLAN[PLAN.findIndex(p => p[0] === i) + 1], hold = nxt ? LS(nxt[0]) - LS(i) : 4;
    const k = { t: t0, pos, look, fov: o.fov || base.fov, creep: o.creep ?? Math.min(.12, 6 / Math.max(1, hold * FPS) * 1.2), drift: o.drift ?? .05 };
    if (i) { k.move = mv === 'c' ? 'cut' : mv === 'w' ? 'whip' : 'glide'; k.dur = mv === 'w' ? .32 : mv === 'g' ? .9 : 0; if (mv === 'g') k.t = t0 + .45; }
    keys.push(k); SETAT.push([k.t - (k.dur || 0) / 2, set]); prevSet = set;
  }
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(WI(0, 2) + .02, .5); cp.kick(WI(39, -1) + .05, .5); cp.kick(WI(42, -1) + .05, .6); cp.kick(WI(66, -1) + .05, .5); cp.kick(WI(64, -3) + .1, .4);
  return cp;
}

// ---------------------------------------------------------------- SETUP
export async function setup(ctx) {
  WORDS = ctx.words;
  const lines = await (await fetch(`/stories/${NAME}/voice/script.txt`)).text();
  let k = 0; for (const l of lines.split('\n').map(s => s.trim()).filter(Boolean)) { const n = l.split(/\s+/).length; LF.push(k); LN.push(n); k += n; }
  if (k !== WORDS.length) throw new Error(`script ${k} kelime, words.json ${WORDS.length}`);
  DUR = Math.ceil((LE(LN.length - 1) + 1.0) * FPS) / FPS;
  W = (w, n = 1) => { const norm = s => s.toLocaleLowerCase('tr-TR').replace(/[^\p{L}\p{N}]/gu, ''); let c = 0; for (const x of WORDS) if (norm(x.word) === norm(w) && ++c === n) return x.start; throw new Error('word ' + w); };
  const { scene } = ctx;
  scene.background = new THREE.Color('#2c3470');
  buildFabrika(scene); buildSinir(scene); buildSehir(scene); buildToplanti(scene);
  dyn.carR = makeCar('#e8603f'); dyn.carR.position.set(RIV - 300, 0, CZ - .45); sets.seh.g.add(dyn.carR); shadows(dyn.carR);
  for (const [n, l] of Object.entries(LOOK)) cast[n] = new Toon(l, scene);
  PF = new Parcaciklar(scene);
  PF.ekle('parilti', { t: WI(6, -1), pos: [200.95, 1.6, -.6], sure: 1.2 });
  PF.ekle('toz', { t: WI(66, -3), pos: [MEMC2.x, 0, MEMC2.z], olcek: .8 });
  PF.ekle('kivilcim', { t: WI(31, -1), pos: [400 + DEL.tr, 1.9, DEL.z], olcek: .7 });
  dyn.q = card(scene, .34, .4, drawMark('?', '#ffe15a'), { pw: 256 });
  dyn.ab = card(scene, .5, .5, drawAB, { pw: 384 });
  dyn.zero = card(scene, .56, .56, burst('VERGİ 0', '#ffe15a', '#c8323a', .19), { pw: 384 });
  dyn.note = card(scene, .42, .3, drawNote, { pw: 384 });
  dyn.ok = card(scene, .36, .36, burst('✓', '#8fe89a', '#1f6a3a', .4), { pw: 256 });
  dyn.tesvik = card(scene, .7, .24, drawSignBoard('TEŞVİK €', '#58b848', '#fbf7ee'), { pw: 512 });
  dyn.nox = card(scene, .4, .4, burst('✗', '#ffd0d0', '#c8323a', .42), { pw: 256 });
  dyn.ihale = card(scene, .62, .24, drawSignBoard('İHALE', '#2f5fd0', '#ffe15a'), { pw: 512 });
  dyn.stop = card(scene, .56, .56, drawStop, { pw: 512 });
  dyn.stamp = card(scene, .9, .5, drawStamp('AVRUPA MALI', 'DEĞİL!'), { pw: 640 });
  dyn.sign = card(scene, 1.3, .42, drawSignBoard('MADE IN EUROPE', '#2f5fd0', '#ffe15a'), { pw: 768 });
  dyn.ev = card(scene, .8, .56, drawEVChina, { pw: 640 });
  dyn.paper = card(scene, .34, .44, (c, w, h) => { c.lineJoin = 'round'; c.fillStyle = '#fbf7ee'; c.strokeStyle = PLUM; c.lineWidth = 10; c.beginPath(); c.roundRect(6, 6, w - 12, h - 12, 12); c.fill(); c.stroke(); c.fillStyle = '#c9d2e8'; for (let k = 0; k < 6; k++) c.fillRect(w * .15, h * (.22 + k * .11), w * (k % 3 === 2 ? .45 : .7), h * .04); txt(c, 'TASLAK', w / 2, h * .1 + 6, h * .08, RED); }, { pw: 256 });
  dyn.fac = dynCard(scene, 1.0, .72, drawFactories, { steps: 1, pw: 768 });
  dyn.parts = dynCard(scene, .9, .56, drawParts, { steps: 1, pw: 640 });
  dyn.scale = dynCard(scene, .86, .74, drawScale, { steps: 12 });
  dyn.bub = [0, 1, 2].map(() => card(scene, .36, .32, drawBubble, { pw: 256 }));
  dyn.cam = cameraPath();
  const cue = (t, type, extra = {}) => CUES.push({ t: +t.toFixed(3), type, ...extra });
  cue(0, 'rise', { dur: .3 }); cue(WI(0, 2), 'boom');
  for (const [i, , , how] of PLAN) if (i && how !== 'g') cue(LS(i) - .25, 'whoosh');
  for (const i of [5, 20, 34, 44, 59, 85]) cue(LS(i) - 1.2, 'shimmer');
  for (const i of [18, 33, 43, 58, 84]) cue(LS(i) + .05, 'lock');
  cue(WI(6, -1), 'scrape', { dur: .5 }); cue(WI(39, -1), 'boom'); cue(WI(42, -1), 'boom'); cue(WI(66, -3), 'boom'); cue(WI(19, -2), 'lock');
}

// ---------------------------------------------------------------- PER FRAME
const vis = (s, on) => { sets[s].g.visible = on; sets[s].L.visible = on; };
const COOL = '#d6d6f6', WARM = '#ffcf8a';
function popCard(m, at, t, pos, base = 1, wob = true) {
  const k = t - at; m.visible = k >= 0; if (!m.visible) return 0;
  const s = .15 + .85 * backOut(Math.min(1, k / .2)); m.scale.setScalar(base * s); m.position.copy(pos); m.material.opacity = 1;
  if (wob) m.rotation.z = Math.sin(k * 30) * .2 * Math.exp(-k * 7) + Math.sin(k * 2.2) * .03;
  return s;
}
const bl = (t, seed, ...swaps) => blinkAt(t, seed, swaps, FPS);
export function frame(t, ctx) {
  const { cam, env } = ctx;
  const cp = dyn.cam.apply(cam, t);
  PF.guncelle(t);
  const where = cam.position.x > 350 ? 'top' : cam.position.x > 250 ? 'seh' : cam.position.x > 100 ? 'sin' : 'fab';
  for (const s of ['fab', 'sin', 'seh', 'top']) vis(s, where === s);
  dyn.fBeam.visible = dyn.fGlow.visible = where === 'fab'; dyn.sBeam.visible = dyn.sGlow.visible = where === 'sin'; dyn.cBeam.visible = dyn.cGlow.visible = where === 'seh'; dyn.tGlow.visible = where === 'top';
  for (const c of Object.values(cast)) c.hide();
  const cards = [dyn.q, dyn.ab, dyn.zero, dyn.note, dyn.ok, dyn.tesvik, dyn.nox, dyn.ihale, dyn.stop, dyn.stamp, dyn.sign, dyn.ev, dyn.paper, dyn.fac, dyn.parts, dyn.scale, ...dyn.bub];
  for (const m of cards) { m.visible = false; m.quaternion.copy(cam.quaternion); }
  const RT = V(1, 0, 0).applyQuaternion(cam.quaternion), UP = V(0, 1, 0).applyQuaternion(cam.quaternion);
  const headAt = (x, z, r, u) => V(x, 1.49, z).addScaledVector(RT, r).addScaledVector(UP, u);
  let look, grade = [1, 1, 1]; const face = [1, .985, .97];
  const tint = () => face.map((v, i) => v / grade[i]);
  const talkFace = (p) => ({ ...p });

  if (where === 'fab') {
    grade = [1.01, 1.0, 1.01];
    const H = cast.kahraman, P = cast.patron;
    moveCar(dyn.carF, CARF.x, CARF.x);
    // ---- you
    let hp = { expr: 'smile', look: .5, armL: [16, 10], armR: [16, 10], blink: bl(t, 1, LS(3), LS(9), LS(13), LS(27), LS(44), LS(73), LS(77), LS(81), LS(93), LS(97)) };
    if (inL(t, 0) || inL(t, 97, 99)) hp = t < WI(inL(t, 0) ? 0 : 97, -2) ? { ...hp, expr: 'focused', look: .8, gazeX: 1, armR: [95, 0], lean: 4 } : { ...hp, expr: 'worried', look: .2, brow: .9, armL: [50, 100], armR: [50, 100] };
    if (inL(t, 3, 4)) hp = { ...hp, expr: 'smile', look: .2, armR: [104, 28 + 10 * Math.sin(t * 3)] };
    if (inL(t, 9, 12)) hp = { ...hp, expr: 'proud', look: .7, gazeX: 1, armL: [150, 24] };
    if (inL(t, 13, 18)) hp = { ...hp, expr: inL(t, 16, 17) ? 'surprised' : 'grin', look: .4, brow: .8, mouth: inL(t, 16, 17) ? .4 : 0, armR: [128, 24] };
    if (inL(t, 27, 28)) hp = { ...hp, expr: 'focused', look: .7, lid: .25 };
    if (inL(t, 44, 50)) hp = { ...hp, expr: 'focused', look: .8, gazeX: 1, lid: .2 };
    if (inL(t, 59)) hp = { ...hp, expr: 'focused', look: .1, lookY: .2, armL: [148, -128] };
    if (inL(t, 73, 76)) hp = t > LS(75) ? { ...hp, expr: 'worried', brow: .9, sweat: 1, look: .7 } : { ...hp, expr: 'focused', look: .8, gazeX: 1, lid: .2 };
    if (inL(t, 77, 80)) hp = t > LS(79) ? { ...hp, expr: 'worried', brow: .9, look: .2, armL: [58, -72], armR: [58, -72] } : { ...hp, expr: 'focused', look: .2, lookY: .4, gazeY: 1 };
    if (inL(t, 83, 84)) hp = { ...hp, expr: 'focused', look: .1, lookY: .3, gazeY: .6, armL: [148, -128] };
    if (inL(t, 93)) hp = { ...hp, expr: 'smile', look: .2, armR: [104, 28] };
    H.show(); H.place(HEROF.x, 0, HEROF.z, cam, tint()); H.draw({ ...hp, lit: 1, shade: COOL, rim: { color: WARM, a: .4 } }); H.castFrom(LAMPF);
    // ---- the company boss: a generic carmaker manager (no real person is drawn)
    const patOn = inL(t, 10, 12) || inL(t, 44, 50) || inL(t, 73, 76) || inL(t, 3, 4) || inL(t, 13, 18);
    if (patOn) {
      let pp = { expr: 'smug', look: -.5, lid: .3, armL: [16, 10], armR: [16, 10], blink: bl(t, 7, LS(10), LS(44), LS(73), LS(75)) };
      if (inL(t, 10, 12)) pp = { ...pp, expr: 'proud', armR: [128, 24] };
      if (inL(t, 44, 50)) pp = { ...pp, expr: inL(t, 44) ? 'surprised' : 'angry', brow: inL(t, 44) ? 1 : -.4, mouth: inL(t, 44) ? .4 : 0, armL: [100, 40], lid: 0 };
      if (inL(t, 73, 76)) pp = t > LS(75) ? { ...pp, expr: 'proud', armR: [128, 24], look: .5 } : { ...pp, expr: 'focused', look: -.3, lookY: .3, gazeY: .6, armL: [148, -128] };
      P.show(); P.place(PAT.x, 0, PAT.z, cam, tint()); P.draw({ ...pp, lit: -1, shade: COOL, rim: { color: WARM, a: .4 } }); P.castFrom(LAMPF);
    }
    // ---- cards
    if (inL(t, 0) || inL(t, 97, 99)) popCard(dyn.q, inL(t, 0) ? -1 : LS(97), t, V(CARF.x + .35, 1.55 + Math.sin(t * 5) * .03, CARF.z + .2), 1.1, !inL(t, 0));
    if (inL(t, 0) && t > WI(0, 2)) popCard(dyn.ab, WI(0, 2), t, V(CARF.x + .3, .82, CARF.z + .5), .55);
    if (inL(t, 44)) dyn.bub.forEach((b, i) => popCard(b, WI(44, -3) + i * .15, t, V(PAT.x - .1 + i * .25, 2.2 + (i % 2) * .1, PAT.z), .6));
    if (inL(t, 48, 50)) dyn.bub.forEach((b, i) => { const at = [LS(48), LS(49), LS(50)][i]; popCard(b, at, t, V(-.6 + i * .8, 2.35, -.9), .8); });
    if (inL(t, 73, 76) && t > WI(74, 4)) { dyn.fac.userData.set(t > LS(75) + .5 ? 1 : 0); popCard(dyn.fac, WI(74, 4), t, V(PAT.x, 1.62, PAT.z).addScaledVector(UP, .75), .8, false); }
    if (inL(t, 77, 80) && t > WI(77, 1)) { dyn.parts.userData.set(t > LS(79) ? 1 : 0); popCard(dyn.parts, WI(77, 1), t, headAt(HEROF.x, HEROF.z, 0, .75), .7, false); }
    const f = inL(t, 10, 12) || inL(t, 44) || inL(t, 47) || inL(t, 73, 76) ? V(PAT.x, 1.5, PAT.z) : inL(t, 12) || inL(t, 27) || inL(t, 45, 46) || inL(t, 67, 68) ? V(CARF.x + .3, .8, CARF.z + .3) : V(HEROF.x, 1.45, HEROF.z);
    look = { focus: cam.position.distanceTo(f), coc: 3.4, range: 3.4, sat: 1.22, lift: [.085, .085, .15], bloom: .85, vignette: .2 };

  } else if (where === 'sin') {
    grade = [1.0, .99, 1.02];
    const K = cast.memur;
    // the barrier: down in the intro of chapter 1, lifted at "yürürlüğe girdi" and up from then on
    const up = t < LS(5) ? 1 : ramp(t, WI(6, -2), WI(6, -1) + .3); dyn.arm.rotation.x = -up * 1.3;
    // a stream of cars through the open gate
    const flow = (car, off, speed) => { const ph = ((t * speed + off) % 9 + 9) % 9; moveCar(car, -3.5 + ph, 0); };
    if (up > .9) { flow(dyn.carS, 0, 1.6); flow(dyn.carS2, 4.5, 1.6); } else { moveCar(dyn.carS, -1.0, 0); moveCar(dyn.carS2, -8, 0); }
    let kp = { expr: 'smug', look: -.6, lid: .3, armL: [16, 10], armR: [16, 10], blink: bl(t, 2, LS(5), LS(7), LS(19), LS(43), LS(60), LS(94)) };
    if (inL(t, 5, 6)) kp = t > WI(6, -2) ? { ...kp, expr: 'grin', lid: 0, armL: [100, 10] } : { ...kp, expr: 'focused', look: -.8, lid: .4 };
    if (inL(t, 7, 8)) kp = { ...kp, expr: 'proud', lid: .1, armL: [100, 10] };
    if (inL(t, 19)) kp = t > WI(19, -2) ? { ...kp, expr: 'surprised', brow: 1, mouth: .4, look: .3, lid: 0 } : { ...kp, expr: 'proud', armL: [100, 10] };
    if (inL(t, 43)) kp = { ...kp, expr: 'smug', lid: .4, armL: [100, 10] };
    if (inL(t, 60, 61) || inL(t, 94) || inL(t, 1)) kp = { ...kp, expr: 'grin', lid: 0, armL: [100, 10] };
    K.show(); K.place(MEMS.x, 0, MEMS.z, cam, tint()); K.draw({ ...kp, lit: -1, shade: COOL, rim: { color: WARM, a: .42 } }); K.castFrom(LAMPS);
    if (inL(t, 7) && t > WI(7, 8)) popCard(dyn.zero, WI(7, 8), t, V(MEMS.x, 1.6, MEMS.z).addScaledVector(RT, -.35).addScaledVector(UP, .45), .6);
    if (inL(t, 19) && t > WI(19, -2) - .1) { popCard(dyn.sign, WI(19, -2) - .1, t, V(200.55, 1.9, -.3), .75, true); }
    
    const f = inL(t, 7) ? V(MEMS.x, 1.5, MEMS.z) : V(200.6, 1.0, -.4);
    look = { focus: cam.position.distanceTo(f), coc: 3.4, range: 3.6, sat: 1.2, lift: [.085, .085, .16], bloom: .9, vignette: .22 };

  } else if (where === 'seh') {
    grade = [1.0, .99, 1.02];
    const H = cast.kahraman, K = cast.memur, A1 = cast.alman, B = cast.baskan;
    const atBel = inL(t, 2) || inL(t, 65, 68) || inL(t, 95, 96) || inL(t, 23, 26) || inL(t, 33) || inL(t, 58);
    const carX = atBel ? CARC1 : CARC0;
    moveCar(dyn.carC, carX - 300, CARC0 - 300);
    dyn.carR.visible = inL(t, 69, 72);
    if (dyn.carR.visible) { const k = backOut(Math.min(1, (t - WI(71, 0)) / .35)); dyn.carR.scale.setScalar(t < WI(70, 0) ? .01 : Math.max(.01, Math.min(1, t < WI(71, 0) ? 1 : k))); }
    // ---- you
    const hx = carX - .35;
    let hp = { expr: 'neutral', look: .6, armL: [16, 10], armR: [16, 10], blink: bl(t, 1, LS(2), LS(23), LS(59), LS(62), LS(64), LS(65), LS(69), LS(72), LS(81), LS(95)) };
    if (inL(t, 2)) hp = { ...hp, expr: 'surprised', brow: 1, mouth: .4, look: .8 };
    if (inL(t, 23, 26) || inL(t, 33) || inL(t, 58)) hp = { ...hp, expr: 'focused', look: .7, lid: .2 };
    if (inL(t, 62)) hp = { ...hp, expr: 'grin', look: .7, armL: [150, 24] };
    if (inL(t, 63, 64)) hp = t > WI(64, -4) ? { ...hp, expr: 'angry', brow: -.5, look: .4, armR: [95, 0] } : { ...hp, expr: 'smile', look: .6, armR: [95, 0] };
    if (inL(t, 65, 68)) hp = t > WI(66, -3) ? { ...hp, expr: 'surprised', brow: 1, mouth: .5, look: .8 } : { ...hp, expr: 'smile', look: .8 };
    if (inL(t, 69, 72)) hp = t > WI(71, 0) ? { ...hp, expr: 'angry', brow: -.5, look: .8, armL: [58, -72] } : { ...hp, expr: 'proud', look: .6, armR: [95, 0] };
    if (inL(t, 81, 82)) hp = { ...hp, expr: 'focused', look: .2, lookY: .3, gazeY: .6, armL: [148, -128] };
    if (inL(t, 95, 96)) hp = { ...hp, expr: 'worried', look: .7, brow: .6, armL: [50, 100], armR: [50, 100] };
    H.show(); H.place(hx, 0, .05, cam, tint()); H.draw({ ...hp, lit: -1, shade: COOL, rim: { color: WARM, a: .4 } }); H.castFrom(LAMPC);
    // ---- the buyer (own money: no problem)
    if (inL(t, 62)) {
      const pay = t > WI(62, 3);
      A1.show(); A1.place(ALM2.x, 0, ALM2.z, cam, tint()); A1.draw({ expr: pay ? 'grin' : 'smile', look: -.4, brow: .5, armL: pay ? [100, 20] : [16, 10], armR: [16, 10], blink: bl(t, 5, WI(62, 3)), lit: 1, shade: COOL, rim: { color: WARM, a: .4 } }); A1.castFrom(LAMPC);
      if (pay) popCard(dyn.note, WI(62, 3), t, V(ALM2.x - .45, 1.2 + Math.sin(t * 6) * .02, ALM2.z + .1), .85);
      if (t > WI(62, -3)) popCard(dyn.ok, WI(62, -3), t, headAt(ALM2.x, ALM2.z, .3, .45), .7);
    }
    // ---- the mayor and the officer at the town hall
    if (atBel) {
      const stopped = inL(t, 66, 68) && t > WI(66, -3);
      let bp = { expr: 'smile', look: -.6, brow: .3, armL: [16, 10], armR: [16, 10], blink: bl(t, 6, LS(23), LS(26), LS(65), WI(66, -3), LS(95)) };
      if (inL(t, 26) || inL(t, 65)) bp = { ...bp, expr: 'grin', armL: [100, 20] };
      if (stopped) bp = { ...bp, expr: 'surprised', brow: 1, mouth: .5, armL: [58, -72], armR: [58, -72] };
      if (inL(t, 95, 96) || inL(t, 33) || inL(t, 58)) bp = { ...bp, expr: 'focused', look: -.7, lid: .3 };
      const bx = stopped ? BSK0.x + .1 : BSK0.x;
      B.show(); B.place(bx, 0, BSK0.z, cam, tint()); B.draw({ ...bp, lit: -1, shade: COOL, rim: { color: WARM, a: .4 } }); B.castFrom(LAMPC);
      if (inL(t, 26) && t > WI(26, 3)) popCard(dyn.ihale, WI(26, 3), t, V(bx - .1, 2.2, BSK0.z + .1), 1.0);
      if (inL(t, 26) && t > WI(26, 8)) popCard(dyn.tesvik, WI(26, 8), t, V(CARC1, 1.55, CZ + .3), 1.0);
      if (inL(t, 65)) popCard(dyn.ihale, LS(65), t, V(bx - .1, 2.2, BSK0.z + .1), 1.0);
      // the officer: stamps in the intro, blocks the tender in chapter 5
      const memOn = inL(t, 2) || inL(t, 66, 68) || inL(t, 95, 96) || inL(t, 33) || inL(t, 58);
      if (memOn) {
        const k = inL(t, 66) ? ramp(t, WI(66, -3) - .25, WI(66, -3) + .05) : 1, hop = inL(t, 66) ? Math.sin(Math.PI * k) * .5 : 0;
        let kp = { expr: 'angry', brow: -.5, look: .2, armL: [100, 40], armR: [100, 40], blink: bl(t, 2, LS(2), WI(66, -3), LS(95)) };
        if (inL(t, 2) || inL(t, 33) || inL(t, 58) || inL(t, 95, 96) || inL(t, 67, 68)) kp = { ...kp, expr: 'smug', lid: .35, brow: .2, look: -.3, armL: [16, 10], armR: [16, 10] };
        K.show(); K.place(MEMC2.x + (1 - k) * 1.2, hop, MEMC2.z, cam, tint()); K.draw({ ...kp, lit: -1, shade: COOL, rim: { color: WARM, a: .42 } }); K.castFrom(LAMPC);
        if (inL(t, 66) && t > WI(66, -3)) popCard(dyn.stop, WI(66, -3), t, V(MEMC2.x, 1.6, MEMC2.z).addScaledVector(RT, -.36).addScaledVector(UP, .38), .6);
        if (inL(t, 2) && t > WI(2, -3)) popCard(dyn.stamp, WI(2, -3), t, V(CARC1 + .4, 1.25, CZ + 1.15), 1.2, false);
      }
    }
    // ---- the rival gets the subsidy (chapter 5)
    if (inL(t, 69, 72)) {
      if (t > WI(70, 4)) popCard(dyn.tesvik, WI(70, 4), t, V(RIV, 1.5, CZ - .2), 1.1);
      if (t > WI(71, 0) + .3) popCard(dyn.nox, WI(71, 0) + .3, t, V(CARC0 + .15, 1.3, CZ + .3), 1.2);
    }
    if (inL(t, 59, 62) && t > LS(62)) popCard(dyn.zero, LS(62) + .2, t, V(CARC0 + .35, 2.2, CZ + .2), .7);
    const f = inL(t, 66) ? V(MEMC2.x, 1.5, MEMC2.z) : (inL(t, 63, 64) || inL(t, 72) || inL(t, 81)) ? V(hx, 1.4, .05) : V(carX, 1.1, -.5);
    look = { focus: cam.position.distanceTo(f), coc: 3.4, range: 3.6, sat: 1.2, lift: [.085, .085, .16], bloom: .9, vignette: .22 };

  } else {
    grade = [1.0, .995, 1.02];
    const H = cast.kahraman, F = cast.fr, AB = cast.ab, DE = cast.de, UK = cast.uk;
    // the door: open, then closed on you in line 42; ajar again when you knock (51-53, 90)
    const shut = (t > WI(42, -3) && t < LS(51) - .2) || (t > LS(54) - .2 && t < LS(88) - .2) || t > LS(93) - .2;
    const ajar = inL(t, 51, 53) || inL(t, 88, 92);
    const dk = ajar ? .55 : shut ? (inL(t, 42) ? ramp(t, WI(42, -3), WI(42, -3) + .35) : 1) : 0, closed = dk > .95;
    dyn.door.position.x = DOOR.x + 1.0 - dk * 1.0;
    // ---- the three delegates behind the table
    const dels = [[F, DEL.fr, 'fr', 11], [AB, DEL.ab, 'ab', 12], [DE, DEL.de, 'de', 13]];
    for (const [T, x, who, seed] of dels) {
      let p = { expr: 'neutral', look: who === 'fr' ? .3 : who === 'de' ? -.3 : 0, armL: [16, 10], armR: [16, 10], blink: bl(t, seed, LS(20), LS(29), LS(34), LS(37), LS(40), LS(54), LS(85)) };
      if (inL(t, 20, 22)) p = who === 'ab' ? { ...p, expr: 'proud', armR: [104, 28 + 8 * Math.sin(t * 3)] } : { ...p, expr: 'smile', look: who === 'fr' ? .5 : -.5 };
      if (inL(t, 29, 30)) p = { ...p, expr: 'worried', brow: .7, look: 0 };
      if (inL(t, 31, 32)) p = { ...p, expr: 'smile', look: .8, gazeX: 1 };
      if (inL(t, 34, 36)) p = who === 'ab' ? { ...p, expr: 'neutral', look: 0 } : { ...p, expr: 'grin', look: who === 'fr' ? .7 : -.7, armR: who === 'fr' ? [100, 10] : [16, 10], armL: who === 'de' ? [100, 10] : [16, 10] };
      if (inL(t, 37, 38)) p = { ...p, expr: 'smile', look: .8, gazeX: 1 };
      if (inL(t, 39)) p = { ...p, expr: 'smug', lid: .35, look: .7 };
      if (inL(t, 40, 41)) p = who === 'ab' ? { ...p, expr: 'focused', armR: [84, 30], lookY: -.2 } : { ...p, expr: 'neutral', look: 0 };
      if (inL(t, 42)) p = { ...p, expr: 'smug', lid: .4, look: .6 };
      if (inL(t, 48, 53)) p = { ...p, expr: 'focused', look: .7, lid: .2 };
      if (inL(t, 54, 57)) p = who === 'fr' ? { ...p, expr: 'angry', brow: -.4, armL: [30, -100], armR: [30, -100] } : who === 'de' ? { ...p, expr: 'smile', look: .6, armR: [100, 10] } : { ...p, expr: 'focused', look: 0 };
      if (inL(t, 85, 92)) p = { ...p, expr: 'focused', look: who === 'fr' ? .4 : who === 'de' ? -.4 : 0, armL: [148, -128] };
      T.show(); T.place(400 + x, 0, DEL.z, cam, tint()); T.draw({ ...p, lit: 1, shade: COOL, rim: { color: WARM, a: .38 } }); T.castFrom(LAMPT);
    }
    // ---- the UK delegate comes in through the door
    if (inL(t, 37, 42) || inL(t, 54, 57) || inL(t, 85, 92)) {
      const k = inL(t, 37, 38) ? ramp(t, WI(38, 0), WI(38, 6)) : 1;
      const ux = 400 + lerpN(DOOR.x, DEL.tr, k), uz = lerpN(DOOR.z + .1, DEL.z, k), walk = k > .02 && k < .98;
      let up2 = { expr: 'grin', look: -.6, armL: [16, 10], armR: [16, 10], blink: bl(t, 14, LS(38), LS(54)) };
      if (walk) up2 = { ...up2, lean: -6, armL: [40 + Math.sin(t * 18) * 25, -20], armR: [40 - Math.sin(t * 18) * 25, -20], bob: Math.abs(Math.sin(t * 18)) * 6 };
      if (inL(t, 37) && t < WI(37, 2)) up2 = { ...up2, expr: 'smile' };
      UK.show(); UK.place(ux, 0, uz, cam, tint()); UK.draw({ ...up2, lit: -1, shade: COOL, rim: { color: WARM, a: .38 } }); UK.castFrom(LAMPT);
    }
    // ---- you: inside at first (31-32), pushed out (39), knocking (51-53), waiting (85-92)
    const inside = inL(t, 31, 32), atDoor = inL(t, 39, 42) || inL(t, 51, 53) || inL(t, 88, 92);
    dyn.trPlate.visible = inside;
    if (inside || atDoor) {
      const kOut = inL(t, 39) ? ramp(t, WI(39, 2), WI(39, -1)) : 1;
      const ajarX = DOOR.x - (ajar ? .25 : 0), kk2 = inL(t, 39) ? kOut : 1;
      const hx2 = 400 + (inside ? DEL.tr : lerpN(1.95, ajarX, kk2)), hz2 = inside ? DEL.z : lerpN(-1.95, DOOR.z - .25, kk2);
      let hp = { expr: 'grin', look: -.6, armL: [16, 10], armR: [16, 10], blink: bl(t, 1, LS(31), LS(39), LS(42), LS(51), LS(88)) };
      if (inL(t, 39)) hp = { ...hp, expr: 'surprised', brow: 1, mouth: .5, lean: kOut > .05 && kOut < .95 ? 10 : 0 };
      if (inL(t, 40, 41)) hp = { ...hp, expr: 'worried', brow: .9, look: -.7 };
      if (inL(t, 42)) hp = { ...hp, expr: 'worried', brow: 1, sweat: 1, look: -.5 };
      if (inL(t, 51, 53)) hp = { ...hp, expr: 'focused', look: -.7, armR: [128, 24 + 20 * Math.sin(t * 9)] };
      if (inL(t, 88, 92)) hp = { ...hp, expr: 'focused', look: -.7, lid: .2, armL: [30, -100], armR: [30, -100] };
      if (!(closed && hz2 < -2.5)) { H.show(); H.place(hx2, 0, hz2, cam, tint()); H.draw({ ...hp, lit: -1, shade: COOL, rim: { color: WARM, a: .38 } }); H.castFrom(LAMPT); }
    }
    // ---- cards
    if (inL(t, 30) && t > WI(30, 3)) popCard(dyn.ev, WI(30, 3), t, V(400.4, 2.45, -1.6), 1.8);
    if (inL(t, 40, 41)) popCard(dyn.paper, LS(40) + .2, t, V(400.25, 1.25, -1.45), .9, false);
    if (inL(t, 87, 92)) { const sw = Math.sin((t - LS(87)) * 2.6) * .9; dyn.scale.userData.set(sw); popCard(dyn.scale, LS(87), t, V(400, 2.35, -1.6), 1.0, false); }
    const f = inL(t, 36) || inL(t, 55) ? V(399, 1.5, DEL.z) : inL(t, 30) || inL(t, 57) ? V(401, 1.5, DEL.z) : (inL(t, 37) || inL(t, 39) || inL(t, 42) || inL(t, 51) || inL(t, 90)) ? V(400 + DOOR.x, 1.4, DOOR.z) : V(400, 1.4, -1.4);
    look = { focus: cam.position.distanceTo(f), coc: 3.2, range: 3.6, sat: 1.18, lift: [.085, .085, .15], bloom: .85, vignette: .2 };
  }
  look.tint = grade;
  look.blur = cp.moving > .15 ? 12 : 0;
  return look;
}

// ---------------------------------------------------------------- 2D OVERLAY (chapters, sources, charts, "BU NEDEN ÖNEMLİ?")
function panel(g, x, y, w, h, col = CREAM, a = 1) {
  g.save(); g.globalAlpha *= a; g.fillStyle = 'rgba(20,12,30,.28)'; g.beginPath(); g.roundRect(x + 8, y + 12, w, h, 28); g.fill();
  g.fillStyle = col; g.strokeStyle = PLUM; g.lineWidth = 10; g.beginPath(); g.roundRect(x, y, w, h, 28); g.fill(); g.stroke(); g.restore();
}
const appear = (t, a, b, fi = .25, fo = .25) => t < a || t > b ? 0 : Math.min(1, (t - a) / fi, (b - t) / fo);
const slideIn = (t, a) => 1 - backOut(clamp01((t - a) / .35));
function itext(g, s, x, y, size, fill = '#ffffff', { maxW = 1e9, align = 'center', stroke = PLUM, lw = .18 } = {}) {
  let fs = size; g.font = `900 ${fs}px ${FONT}`; const m = g.measureText(s).width; if (m > maxW) { fs *= maxW / m; g.font = `900 ${fs}px ${FONT}`; }
  g.textAlign = align; g.textBaseline = 'middle'; g.lineJoin = 'round';
  if (stroke) { g.strokeStyle = stroke; g.lineWidth = fs * lw; g.strokeText(s, x, y); }
  g.fillStyle = fill; g.fillText(s, x, y);
}
function tickAt(g, x, y, r, ok) {
  g.fillStyle = ok ? GREEN : RED; g.strokeStyle = PLUM; g.lineWidth = 6; g.beginPath(); g.arc(x, y, r, 0, 6.29); g.fill(); g.stroke();
  g.strokeStyle = '#ffffff'; g.lineWidth = r * .32; g.lineCap = 'round'; g.beginPath();
  if (ok) { g.moveTo(x - r * .45, y); g.lineTo(x - r * .1, y + r * .35); g.lineTo(x + r * .5, y - r * .35); } else { g.moveTo(x - r * .38, y - r * .38); g.lineTo(x + r * .38, y + r * .38); g.moveTo(x + r * .38, y - r * .38); g.lineTo(x - r * .38, y + r * .38); }
  g.stroke();
}
function bars(g, x, y, w, h, items, k, { max = 100, unit = '%' } = {}) {
  const bw = w / items.length * .5;
  items.forEach(([lab, v, col], i) => {
    const cx = x + (i + .5) * w / items.length, bh = h * .7 * (v / max) * backOut(clamp01(k * 1.15 - i * .12));
    g.fillStyle = col; g.strokeStyle = PLUM; g.lineWidth = 8; g.beginPath(); g.roundRect(cx - bw / 2, y + h * .8 - bh, bw, Math.max(1, bh), 12); g.fill(); g.stroke();
    if (k > .3) itext(g, items[i][3] || `%${String(v).replace('.', ',')}`, cx, y + h * .8 - bh - h * .08, h * .11, PLUM, { stroke: null });
    itext(g, lab, cx, y + h * .9, h * .08, PLUM, { stroke: null, maxW: w / items.length * .95 });
  });
}
const CHAPTERS = [[5, '1. BÖLÜM', 'GÜMRÜK BİRLİĞİ'], [20, '2. BÖLÜM', 'YENİ PLAN NE İSTİYOR?'], [34, '3. BÖLÜM', 'KAPI NASIL KAPANDI?'], [44, '4. BÖLÜM', 'KİM NE DİYOR?'], [59, '5. BÖLÜM', 'BİZİ NASIL ETKİLER?'], [85, '6. BÖLÜM', 'SIRADA NE VAR?']];
const SOURCES = [
  [6, 9, 'Avrupa Komisyonu; T.C. Ticaret Bakanlığı', 'Gümrük Birliği, 31 Aralık 1995'],
  [12, 12, 'Ford Otosan; Motor1', 'Transit Custom, Kocaeli'],
  [13, 15, 'OİB 2025; Cumhuriyet (TEPAV verisi)', 'Otomotiv ihracatı ve AB payı'],
  [17, 17, 'OİB Aralık 2025 bülteni', 'Yan sanayinin ihracattaki payı'],
  [20, 22, 'Avrupa Komisyonu, 4 Mart 2026', 'Sanayi Hızlandırıcı Yasa önerisi'],
  [25, 28, 'Crowell; Clifford Chance; GMF', 'Kamu alımı ve elektrikli araç şartları'],
  [30, 30, 'Hürriyet Daily News; AA', 'Çin rekabeti gerekçesi'],
  [31, 32, 'Hürriyet Daily News; Habertürk, Mart 2026', 'İlk taslakta Gümrük Birliği'],
  [35, 39, 'Financial Times (just-auto aktarımı)', 'Fransa-Almanya önerisi, Ekim 2026'],
  [40, 41, 'Financial Times (Cumhuriyet aktarımı)', 'İrlanda dönem başkanlığı taslağı'],
  [45, 47, 'AA, 23 Kasım 2026; Sanayi Gazetesi', 'Ford Avrupa Başkanı J. Baumbick'],
  [48, 49, 'Habertürk; Sanayi Gazetesi, Kasım 2026', 'Toyota ve Hyundai açıklamaları'],
  [50, 50, 'ACEA görüş belgesi, 1 Temmuz 2026', 'Avrupa otomobil üreticileri birliği'],
  [51, 52, 'Hürriyet Daily News; Cumhuriyet', 'Ticaret Bakanı Ömer Bolat'],
  [53, 53, 'OİB, OSD ve TAYSAD ortak bildirisi', 'Türk otomotiv dernekleri'],
  [55, 57, 'Financial Times (just-auto aktarımı)', 'Fransa ve Almanya\'nın tutumu'],
  [66, 68, 'Crowell; Ford Otosan; Posta', 'Kamu ihaleleri; E-Transit Custom'],
  [70, 72, 'Yeni Şafak; ParaAnaliz; DonanımHaber', 'Teşvik ve fiyat dezavantajı riski'],
  [75, 76, 'Sanayi Gazetesi; Cumhuriyet', 'Ford ve Türk yetkililerin uyarıları'],
  [78, 80, 'OİB, OSD, TAYSAD bildirisi; OİB 2025', 'Parça menşei ve yan sanayi'],
  [87, 89, 'Cumhuriyet (FT); Brussels Signal', '3 Aralık Rekabet Konseyi'],
];
const MATTERS = [[18, 'Türkiye, Avrupa otomotivinin', 'üretim zincirinin içinde.'], [33, 'Mesele vergi değil;', 'kamu parasının nereye gideceği.'],
  [43, 'Gümrük kapısı açık;', 'teşvik kapısı kapanabilir.'], [58, '"Avrupa malı" sınırı', 'nereye çizilecek?'], [84, 'Asıl soru: yeni elektrikli', 'araç yatırımları nereye gidecek?']];
export function overlay(g, t, ctx) {
  const Wd = ctx.W, Hd = ctx.H, s = Hd / 1080;
  if (t < 2.5) kancaYazisi(g, t, Wd, Hd, 'BU ARABA AVRUPALI MI?');
  g.save(); g.scale(s, s);
  const W2 = Wd / s;
  // four questions (line 4)
  { const a = appear(t, WI(4, 0) - .1, LE(4) + .3); if (a > 0) {
    const Q = [['1', 'GÜMRÜK BİRLİĞİ', 0], ['2', 'YENİ PLAN', 5], ['3', 'NEDEN DIŞARIDA?', 9], ['4', 'BİZE ETKİSİ', 14]];
    Q.forEach(([n, s2, wk], k) => { const at = WI(4, Math.min(wk, LN[4] - 1)) - .05, kk = backOut(clamp01((t - at) / .3)); if (kk <= 0) return;
      g.save(); g.globalAlpha = a; g.translate(W2 / 2 + (k - 1.5) * 400, 190); g.scale(kk, kk); panel(g, -180, -62, 360, 124, ['#ffe9a8', '#bfe3ff', '#ffd0d0', '#d8f2e8'][k]);
      itext(g, n, -130, 0, 64, RED, { stroke: null }); itext(g, s2, 30, 0, 40, PLUM, { stroke: null, maxW: 260 }); g.restore(); });
  } }
  // the title in the pause after the intro
  { const a = appear(t, LE(4) + .15, LS(5) - .2, .25, .3); if (a > 0) {
    g.save(); g.globalAlpha = a; g.fillStyle = 'rgba(30,24,60,.55)'; g.fillRect(0, 0, W2, 1080);
    const k = backOut(clamp01((t - LE(4) - .15) / .4)); g.translate(W2 / 2, 470); g.scale(k, k);
    itext(g, 'MADE IN EUROPE', 0, -80, 120, YEL, { maxW: 1600 }); itext(g, 'TÜRKİYE NEDEN DIŞARIDA?', 0, 60, 84, '#ffffff', { maxW: 1600 });
    g.restore(); } }
  // chapter cards (top left)
  CHAPTERS.forEach(([i, a1, b1], n) => { const a0 = i === 5 ? LS(i) - .15 : LS(i) - 1.6, a = appear(t, a0, LS(i) + 3.0, .3, .4); if (a <= 0) return;
    const dx = -slideIn(t, a0) * 640; g.save(); g.globalAlpha = a; g.translate(dx, 0);
    panel(g, 60, 50, 560, 150, YEL); itext(g, a1, 340, 96, 46, RED, { stroke: null }); itext(g, b1, 340, 154, 46, PLUM, { stroke: null, maxW: 500 });
    for (let k = 0; k < 6; k++) { g.fillStyle = k <= n ? RED : '#ffffff'; g.strokeStyle = PLUM; g.lineWidth = 5; g.beginPath(); g.arc(120 + k * 46, 226, 12, 0, 6.29); g.fill(); g.stroke(); }
    g.restore(); });
  // sources (top right)
  for (const [a0, b0, who, where] of SOURCES) { const a = appear(t, LS(a0) + .2, LE(b0) + .2, .3, .3); if (a <= 0) continue;
    const dx = slideIn(t, LS(a0) + .2) * 760; g.save(); g.globalAlpha = a; g.translate(dx, 0);
    const w = 700; panel(g, W2 - w - 60, 54, w, 128, '#ffffff'); g.fillStyle = BLUE; g.beginPath(); g.roundRect(W2 - w - 60, 54, 22, 128, [28, 0, 0, 28]); g.fill();
    itext(g, 'KAYNAK', W2 - w + 10, 84, 26, BLUE, { stroke: null, align: 'left' });
    itext(g, who, W2 - w + 10, 122, 36, PLUM, { stroke: null, align: 'left', maxW: w - 100 }); itext(g, where, W2 - w + 10, 160, 28, '#5a5070', { stroke: null, align: 'left', maxW: w - 100 });
    g.restore(); }
  // charts (right side)
  const chart = (a, title, fn) => { if (a <= 0) return; g.save(); g.globalAlpha = a; const x = W2 - 700, y = 210, w = 640, h = 420; panel(g, x, y, w, h, CREAM); itext(g, title, x + w / 2, y + 50, 38, PLUM, { stroke: null, maxW: w - 60 }); fn(x + 30, y + 80, w - 60, h - 100); g.restore(); };
  chart(appear(t, LS(14), LE(15) + .3), '2025 OTOMOTİV İHRACATI: 41,5 MİLYAR $', (x, y, w, h) => bars(g, x, y, w, h, [['AB ÜLKELERİ', 72, BLUE, '≈ %72'], ['DİĞER', 28, GRAY, '≈ %28']], clamp01((t - LS(14)) / .8)));
  chart(appear(t, LS(17), LE(17) + .3), 'İHRACATIN İÇİNDE', (x, y, w, h) => bars(g, x, y, w, h, [['YAN SANAYİ (PARÇA)', 38, YEL, '≈ %38'], ['ARAÇ VE DİĞER', 62, BLUE, '≈ %62']], clamp01((t - LS(17)) / .8)));
  chart(appear(t, LS(22), LE(22) + .3), 'PLANIN HEDEFİ', (x, y, w, h) => { const k = backOut(clamp01((t - LS(22)) / .4)); g.save(); g.translate(x + w / 2, y + h * .45); g.scale(k, k);
    itext(g, '%20', 0, -20, 150, RED, { stroke: null }); itext(g, 'sanayinin AB ekonomisindeki payı', 0, 90, 34, PLUM, { stroke: null, maxW: w - 40 }); itext(g, '2035\'e kadar', 0, 140, 34, '#5a5070', { stroke: null }); g.restore(); });
  chart(appear(t, LS(25), LE(26) + .3), 'KURAL NEYİ KAPSIYOR?', (x, y, w, h) => {
    const R = [['Kamu ihaleleri', WI(26, 0)], ['Elektrikli araç teşvikleri', WI(26, 4)], ['Şirket aracı destekleri', WI(26, 10)], ['Kendi parasıyla alışveriş', LE(26) + .1]];
    R.forEach(([s2, at], k) => { if (t < at) return; const kk = backOut(clamp01((t - at) / .3)); g.save(); g.translate(x + 40, y + 40 + k * 78); g.scale(kk, kk); tickAt(g, 0, 0, 24, k < 3); itext(g, s2, 46, 0, 36, PLUM, { stroke: null, align: 'left', maxW: w - 110 }); g.restore(); }); });
  chart(appear(t, LS(28), LE(28) + .3), 'ELEKTRİKLİ ARAÇ ŞARTI (TASLAK)', (x, y, w, h) => {
    const R = [['Avrupa\'da monte edilmeli', WI(28, 3)], ['Parça değerinin %70\'i Avrupa\'dan', WI(28, 11)], ['(batarya hariç)', WI(28, 11)]];
    R.forEach(([s2, at], k) => { if (t < at) return; const kk = backOut(clamp01((t - at) / .3)); g.save(); g.translate(x + 40, y + 60 + k * 90); g.scale(kk, kk); if (k < 2) tickAt(g, 0, 0, 26, true); itext(g, s2, k < 2 ? 50 : 20, 0, k < 2 ? 38 : 30, k < 2 ? PLUM : '#5a5070', { stroke: null, align: 'left', maxW: w - 110 }); g.restore(); }); });
  const who = (a, rows) => chart(a, 'KİM İÇERİDE?', (x, y, w, h) => rows.forEach(([s2, ok, at], k) => { if (t < at) return; const kk = backOut(clamp01((t - at) / .3)); g.save(); g.translate(x + 40, y + 30 + k * 62); g.scale(kk, kk); tickAt(g, 0, 0, 22, ok); itext(g, s2, 42, 0, 34, ok ? PLUM : RED, { stroke: null, align: 'left', maxW: w - 100 }); g.restore(); }));
  who(appear(t, LS(36), LE(39) + .3), [['AB ülkeleri', true, WI(36, 9)], ['İngiltere (şartlı)', true, LS(37)], ['Türkiye', false, WI(39, 0)], ['Japonya', false, WI(39, 2)], ['Güney Kore', false, WI(39, 4)]]);
  who(appear(t, LS(41), LE(42) + .3), [['AB ülkeleri', true, LS(41)], ['İngiltere (şartlı)', true, WI(41, 7)], ['Türkiye', false, WI(41, -3)]]);
  chart(appear(t, LS(60), LE(64) + .3), 'NE DEĞİŞİYOR?', (x, y, w, h) => {
    const R = [['Gümrük vergisi yok', true, LS(61)], ['Kendi parasıyla alan müşteri', true, LS(62)], ['Kamu ihaleleri', false, LS(63) + .3], ['Devlet teşvikleri', false, LS(63) + .6]];
    R.forEach(([s2, ok, at], k) => { if (t < at) return; const kk = backOut(clamp01((t - at) / .3)); g.save(); g.translate(x + 40, y + 40 + k * 78); g.scale(kk, kk); tickAt(g, 0, 0, 24, ok); itext(g, s2, 46, 0, 36, ok ? PLUM : RED, { stroke: null, align: 'left', maxW: w - 110 }); g.restore(); }); });
  // the four effects (left, under the chapter card)
  { const a = appear(t, LS(65), LE(80) + .3); if (a > 0) {
    const E = [['KAMU İHALELERİ', 65], ['TEŞVİKLER', 69], ['YENİ YATIRIMLAR', 73], ['YAN SANAYİ', 77]];
    g.save(); g.globalAlpha = a; panel(g, 60, 44, 500, 262, '#ffffff'); itext(g, 'ETKİLER', 310, 84, 38, RED, { stroke: null });
    E.forEach(([s2, i], k) => { if (t < LS(i) - .1) return; const cur = t >= LS(i) - .1 && (k === 3 || t < LS(E[k + 1][1]) - .1); const kk = backOut(clamp01((t - LS(i) + .1) / .3));
      g.save(); g.translate(96, 134 + k * 50); g.scale(kk, kk); g.fillStyle = cur ? YEL : '#e8eefc'; g.strokeStyle = PLUM; g.lineWidth = 5; g.beginPath(); g.roundRect(-10, -21, 440, 42, 12); g.fill(); g.stroke();
      itext(g, `${k + 1}. ${s2}`, 12, 0, 30, PLUM, { stroke: null, align: 'left', maxW: 400 }); g.restore(); });
    g.restore(); } }
  chart(appear(t, LS(70), LE(72) + .3), 'TEŞVİK', (x, y, w, h) => { const k = clamp01((t - LS(71)) / .6);
    itext(g, 'AB\'de üretilen', x + w * .25, y + h * .3, 32, PLUM, { stroke: null }); itext(g, 'TEŞVİK ✓', x + w * .25, y + h * .55, 54, '#2f8a3a', { stroke: null });
    if (t > LS(71)) { itext(g, 'Türkiye\'de üretilen', x + w * .75, y + h * .3, 32, PLUM, { stroke: null, maxW: w * .45 }); itext(g, 'TEŞVİK ✗', x + w * .75, y + h * .55, 54 * (.6 + .4 * backOut(k)), RED, { stroke: null }); }
    itext(g, 'kurallar son taslaktaki gibi kalırsa', x + w / 2, y + h * .86, 28, '#5a5070', { stroke: null, maxW: w - 40 }); });
  chart(appear(t, LS(80), LE(80) + .3), 'İHRACATIN İÇİNDE', (x, y, w, h) => bars(g, x, y, w, h, [['YAN SANAYİ (PARÇA)', 38, YEL, '≈ %38'], ['ARAÇ VE DİĞER', 62, BLUE, '≈ %62']], clamp01((t - LS(80)) / .8)));
  chart(appear(t, LS(87), LE(89) + .3), 'SÜREÇ', (x, y, w, h) => {
    const R = [['Komisyon önerisi', '4 Mart 2026', true, LS(87)], ['Üye ülke bakanları', '3 Aralık', false, LS(88)], ['Avrupa Parlamentosu', 'pazarlık', false, LS(89)]];
    R.forEach(([s2, d2, done, at], k) => { if (t < at) return; const kk = backOut(clamp01((t - at) / .3)); g.save(); g.translate(x + 40, y + 50 + k * 100); g.scale(kk, kk);
      g.fillStyle = done ? GREEN : YEL; g.strokeStyle = PLUM; g.lineWidth = 6; g.beginPath(); g.arc(0, 0, 22, 0, 6.29); g.fill(); g.stroke();
      itext(g, s2, 46, -14, 36, PLUM, { stroke: null, align: 'left', maxW: w - 110 }); itext(g, d2, 46, 24, 28, '#5a5070', { stroke: null, align: 'left' }); g.restore(); }); });
  // notes (bottom left, above the captions)
  const note = (a, s1) => { if (a <= 0) return; g.save(); g.globalAlpha = a; panel(g, 60, 700, 860, 92, '#ffffff'); itext(g, s1, 490, 746, 32, '#5a5070', { stroke: null, maxW: 800 }); g.restore(); };
  note(appear(t, LS(40), LE(41) + .3), 'Taslak, Financial Times\'ın aktardığı haliyle; kesinleşmiş değil.');
  note(appear(t, LS(46), LE(47) + .3), 'Şirketin görüşü; Ford Avrupa Başkanı\'nın açıklamalarından.');
  note(appear(t, LS(75), LE(76) + .3), 'Bir uyarı, kesin bir sonuç değil.');
  // "BU NEDEN ÖNEMLİ?"
  for (const [a0, l1, l2] of MATTERS) { const a = appear(t, LS(a0) - .1, LE(a0) + .6, .2, .35); if (a <= 0) continue;
    const k = backOut(clamp01((t - LS(a0) + .1) / .35)); g.save(); g.globalAlpha = a; g.translate(W2 / 2, 290); g.scale(k, k);
    panel(g, -500, -150, 1000, 300, YEL); itext(g, 'BU NEDEN ÖNEMLİ?', 0, -78, 64, RED, { stroke: null });
    if (t > WI(a0, 1)) { itext(g, l1, 0, 12, 50, PLUM, { stroke: null, maxW: 920 }); itext(g, l2, 0, 82, 50, PLUM, { stroke: null, maxW: 920 }); }
    g.restore(); }
  // recap (94-96)
  { const a = appear(t, LS(94), LE(96) + .3); if (a > 0) {
    const R = [['Gümrük vergisi yok', true, LS(94)], ['Kamu parası Avrupa\'da yapılana', false, LS(95)], ['Sınırda Avrupalı, ihalede yabancı', false, LS(96)]];
    g.save(); g.globalAlpha = a; panel(g, 60, 130, 740, 380, CREAM); itext(g, 'ÖZET', 430, 190, 52, RED, { stroke: null });
    R.forEach(([s2, ok, at], k) => { if (t < at) return; const kk = backOut(clamp01((t - at) / .3)); g.save(); g.translate(120, 270 + k * 80); g.scale(kk, kk); tickAt(g, 0, 0, 26, ok); itext(g, s2, 46, 0, 38, PLUM, { stroke: null, align: 'left', maxW: 600 }); g.restore(); });
    g.restore(); } }
  // end card
  { const a = appear(t, LS(97), DUR + 1, .3, .3); if (a > 0) {
    g.save(); g.globalAlpha = a; panel(g, W2 / 2 - 600, 70, 1200, 210, '#ffffff');
    itext(g, 'Sence Avrupa bu sınırı nereye çizmeli?', W2 / 2, 140, 56, PLUM, { stroke: null, maxW: 1120 });
    if (t > LS(98) - .1) itext(g, 'YORUMLARA YAZ!', W2 / 2, 218, 64, RED, { stroke: null });
    g.restore(); } }
  g.restore();
}
