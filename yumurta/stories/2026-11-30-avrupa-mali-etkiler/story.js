// Avrupa malı: bizi nasıl etkiler? Demek O Yüzden Short (yumurta stili), 29-30 Kasım 2026, Cem istedi (uzun videonun özeti).
// Bilgi: Gümrük Birliği vergi kapısını açık tutar; AB'nin Made in Europe planı devlet desteği ve kamu alımlarını Avrupa'da
// yapılan ürünlere ayırır; son taslakta Türkiye dışarıda. Etkiler: teşvik (Togg gibi), kamu ihalesi, yeni yatırım, yan sanayi
// (otomotiv ihracatının yüzde 38'i). Kaynaklar SCRIPT.md'de.
// Setler: FABRİKA (x≈0) montaj hattı, sarkıt lambalar, araba; SINIR (x≈200) yol, bariyer, gümrük kulübesi, sokak lambası,
// alacakaranlık; ŞEHİR (x≈300) bayi vitrini, belediye binası, sokak lambası.
import * as THREE from 'three';
import { stoneTex, tileTex, painted, flat, D } from '/engine/src/paint.js';
import { Toon, PLUM, flap, blinkAt } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { beam, glow } from '/engine/src/fx.js';
import { Parcaciklar } from '/engine/src/parcacik.js';
import { kancaYazisi } from '/lib/kanca.js';

export const NAME = '2026-11-30-avrupa-mali-etkiler';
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
    txt(c, text, w / 2, h * .54, h * .5, fg); };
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


// ---------------------------------------------------------------- extra drawings for this Short
// two factories: which one gets the new model? n = 1: the EU one wins
function drawFactories(c, w, h, n) {
  c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = 12; n = Math.round(n);
  c.fillStyle = '#fbf7ee'; c.beginPath(); c.roundRect(8, 8, w - 16, h - 16, 36); c.fill(); c.stroke();
  txt(c, 'YENİ MODEL NEREDE?', w / 2, h * .14, h * .085, PLUM);
  for (const [cx, lab, col, win] of [[.28, 'TR', '#c9d2e8', n < 1], [.72, 'AB', '#9cc8dc', n >= 1]]) {
    const x = w * cx, y = h * .62;
    c.fillStyle = col; c.lineWidth = 10; c.beginPath(); c.moveTo(x - w * .17, y + h * .2); c.lineTo(x - w * .17, y - h * .06); c.lineTo(x - w * .09, y - h * .16); c.lineTo(x - w * .09, y - h * .06);
    c.lineTo(x, y - h * .16); c.lineTo(x, y - h * .06); c.lineTo(x + w * .09, y - h * .16); c.lineTo(x + w * .17, y - h * .16); c.lineTo(x + w * .17, y + h * .2); c.closePath(); c.fill(); c.stroke();
    txt(c, lab, x, y + h * .06, h * .12, lab === 'TR' ? '#e2463f' : '#2f5fd0');
    if (lab === 'AB' && n >= 1) { c.fillStyle = '#ffe15a'; c.beginPath(); c.arc(x + w * .15, y - h * .2, h * .08, 0, 6.29); c.fill(); c.lineWidth = 7; c.stroke(); txt(c, '€', x + w * .15, y - h * .195, h * .09, '#8a5a1a'); }
    if (lab === 'TR' && n >= 1) txt(c, '?', x + w * .14, y - h * .2, h * .16, '#e2463f', { lw: 10, stroke: '#fbf7ee' });
  }
  if (n >= 1) { c.strokeStyle = '#3f9a3a'; c.lineWidth = 16; c.beginPath(); c.moveTo(w * .42, h * .5); c.lineTo(w * .55, h * .5); c.stroke(); c.beginPath(); c.moveTo(w * .53, h * .44); c.lineTo(w * .58, h * .5); c.lineTo(w * .53, h * .56); c.stroke(); }
}
// parts: gears and a bolt, "%38 YAN SANAYİ"
function drawParts(c, w, h, q) {
  c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = 12;
  c.fillStyle = '#fbf7ee'; c.beginPath(); c.roundRect(8, 8, w - 16, h - 16, 36); c.fill(); c.stroke();
  const gear = (x, y, r, col) => { c.fillStyle = col; c.lineWidth = 9; c.beginPath(); for (let k = 0; k < 16; k++) { const a = k / 16 * 6.283, rr = k % 2 ? r : r * 1.22; c.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } c.closePath(); c.fill(); c.stroke();
    c.fillStyle = '#fbf7ee'; c.beginPath(); c.arc(x, y, r * .38, 0, 6.29); c.fill(); c.stroke(); };
  gear(w * .2, h * .42, h * .14, '#f0c455'); gear(w * .33, h * .62, h * .1, '#9cc8dc');
  txt(c, '%38', w * .66, h * .42, h * .26, '#e2463f');
  txt(c, 'YAN SANAYİ', w * .66, h * .7, h * .1, PLUM);
  if (Math.round(q) >= 1) txt(c, '?', w * .88, h * .2, h * .2, '#e2463f', { lw: 10, stroke: '#fbf7ee' });
}
// a calendar page: 3 ARALIK
function drawCal(c, w, h) {
  c.lineJoin = 'round'; c.strokeStyle = PLUM; c.lineWidth = 12; c.fillStyle = '#fbf7ee'; c.beginPath(); c.roundRect(8, 20, w - 16, h - 28, 24); c.fill(); c.stroke();
  c.fillStyle = '#e2463f'; c.beginPath(); c.roundRect(8, 20, w - 16, h * .26, [24, 24, 0, 0]); c.fill(); c.stroke();
  txt(c, 'ARALIK', w / 2, 20 + h * .13, h * .13, '#fbf7ee'); txt(c, '3', w / 2, h * .66, h * .4, PLUM);
  for (const x of [.3, .7]) { c.fillStyle = '#c9d2e8'; c.beginPath(); c.roundRect(w * x - 8, 4, 16, 36, 8); c.fill(); c.stroke(); }
}

// ---------------------------------------------------------------- CAST
export const LOOK = {
  kahraman: { hair: '#3a2a24', hat: 'kulah', hatColor: '#f0c455', cloth: '#3f86d6', pocket: true, height: 1.7 },
  memur: { mustache: '#2a1c18', hair: '#2a2024', hat: 'kulah', hatColor: '#2a3a7e', cloth: '#4a5a9a', buttons: '#f0c455', bodyW: 232, headW: 286, headH: 258, height: 1.78 },
  alman: { hair: '#e8c86a', cloth: '#58b848', pattern: 'stripes', height: 1.76, headW: 262, headH: 248 },
  baskan: { hair: '#d9d9e4', mustache: '#d9d9e4', cloth: '#2a2f52', sash: '#e2463f', bodyW: 214, headW: 274, height: 1.72 },
  patron: { mustache: '#2a1c18', hair: '#2a2024', cloth: '#5a3a6a', buttons: '#f0c455', bodyW: 240, headW: 292, headH: 262, height: 1.8 },
};
const PAT = { x: .95, z: -.15 }, ALM2 = { x: 299.35, z: .05 }, RIV = 300.75;

// ---------------------------------------------------------------- CAMERA
const SHOT = {
  hook: { pos: [299.0, 1.45, 3.4], look: [298.95, 1.25, -.8], fov: 52 },
  car: { pos: [299.3, .95, 1.1], look: [299.1, .72, CZ], fov: 46 },
  heroB: { pos: [298.75, 1.55, 1.5], look: [298.65, 1.6, .05], fov: 46 },
  bayi: { pos: [299.05, 1.5, 3.6], look: [299.05, 1.15, -.8], fov: 52 },
  rival: { pos: [299.8, 1.6, 4.6], look: [299.8, 1.15, -.9], fov: 60 },
  bel: { pos: [300.85, 1.6, 4.1], look: [300.85, 1.2, -.9], fov: 58 },
  memC: { pos: [MEMC2.x + .1, 1.55, 1.95], look: [MEMC2.x, 1.62, MEMC2.z], fov: 48 },
  heroC: { pos: [CARC1 - .3, 1.55, 2.1], look: [CARC1 - .35, 1.62, .05], fov: 48 },
  fabW: { pos: [.2, 1.6, 4.1], look: [.15, 1.25, -.8], fov: 56 },
  pat: { pos: [PAT.x + .1, 1.6, 1.9], look: [PAT.x, 1.7, PAT.z], fov: 48 },
  parts: { pos: [HEROF.x + .05, 1.6, 2.1], look: [HEROF.x, 1.7, HEROF.z], fov: 48 },
};
function cameraPath() {
  const t = W;
  const keys = [
    { t: 0, ...SHOT.hook, creep: .16, drift: .006 },
    { t: t('giriyor,') - .02, dur: .2, move: 'whip', ...SHOT.car, creep: .3, drift: .02 },
    { t: t('neyi') - .02, dur: .2, move: 'whip', ...SHOT.heroB, creep: .3, drift: .02 },
    { t: t('Bakın,') + .1, dur: .3, move: 'whip', ...SHOT.bayi, creep: .05, drift: .01 },
    { t: t('Ama', 2) + .02, dur: .3, move: 'whip', ...SHOT.rival, creep: .05, drift: .01 },
    { t: t('Sonra') + .02, dur: .3, move: 'whip', ...SHOT.bel, creep: .04, drift: .01 },
    { t: t('kapıda') - .05, dur: .24, move: 'whip', ...SHOT.memC, creep: .3, drift: .02 },
    { t: t('Üçüncü') + .05, dur: .34, move: 'whip', ...SHOT.fabW, creep: .05, drift: .01 },
    { t: t('karar') - .02, dur: .26, move: 'whip', ...SHOT.pat, creep: .15, drift: .02 },
    { t: t('Çünkü') + .05, dur: .34, move: 'whip', ...SHOT.bel, creep: .05, drift: .01 },
    { t: t('Son', 2) + .05, dur: .28, move: 'whip', ...SHOT.heroC, creep: .14, drift: .02 },
    { t: t('Üstelik') + .05, dur: .34, move: 'whip', ...SHOT.parts, creep: .12, drift: .02 },
    { t: t('Karar', 2) + .05, dur: .34, move: 'whip', ...SHOT.bel, creep: .05, drift: .01 },
    { t: t('Peki') + .02, dur: .34, move: 'whip', ...SHOT.hook, creep: .16, drift: .006 },
  ];
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(.02, .4); cp.kick(t('çıkmıyor.') + .05, .5); cp.kick(t('kapıda') + .1, .7); cp.kick(t('öne') + .05, .4); cp.kick(t('Türkiye') + .05, .5); cp.kick(t('geçmediği') + .1, .45);
  return cp;
}

// ---------------------------------------------------------------- SETUP
export async function setup(ctx) {
  W = wordTimes(ctx.words);
  DUR = Math.ceil((ctx.words[ctx.words.length - 1].end + .8) * FPS) / FPS;
  const { scene } = ctx;
  scene.background = new THREE.Color('#2c3470');
  buildFabrika(scene); buildSinir(scene); buildSehir(scene);
  dyn.carR = makeCar('#e8603f'); dyn.carR.position.set(RIV - 300, 0, CZ - .45); sets.seh.g.add(dyn.carR); shadows(dyn.carR);
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  PF = new Parcaciklar(scene);
  PF.ekle('toz', { t: W('kapıda') + .1, pos: [MEMC2.x, 0, MEMC2.z], olcek: .8 });
  PF.ekle('parilti', { t: W('teşviki') + .02, pos: [RIV, 1.2, -.6], sure: 1.0 });
  dyn.q = card(scene, .34, .4, drawMark('?', '#ffe15a'), { pw: 256 });
  dyn.zero = card(scene, .56, .56, burst('VERGİ 0', '#ffe15a', '#c8323a', .19), { pw: 384 });
  dyn.note = card(scene, .42, .3, drawNote, { pw: 384 });
  dyn.ok = card(scene, .36, .36, burst('✓', '#8fe89a', '#1f6a3a', .4), { pw: 256 });
  dyn.tesvik = card(scene, .7, .24, drawSignBoard('TEŞVİK €', '#58b848', '#fbf7ee'), { pw: 512 });
  dyn.nox = card(scene, .4, .4, burst('✗', '#ffd0d0', '#c8323a', .42), { pw: 256 });
  dyn.ihale = card(scene, .62, .24, drawSignBoard('İHALE', '#2f5fd0', '#ffe15a'), { pw: 512 });
  dyn.stop = card(scene, .56, .56, drawStop, { pw: 512 });
  dyn.fac = dynCard(scene, 1.0, .72, drawFactories, { steps: 1, pw: 768 });
  dyn.plan = dynCard(scene, .9, .86, drawPlan, { steps: 1, pw: 640 });
  dyn.list = dynCard(scene, .8, .66, drawList, { steps: 1, pw: 640 });
  dyn.market = dynCard(scene, .8, .62, drawMarket, { steps: 1, pw: 640 });
  dyn.parts = dynCard(scene, .9, .56, drawParts, { steps: 1, pw: 640 });
  dyn.scale = dynCard(scene, .86, .74, drawScale, { steps: 12 });
  dyn.cal = card(scene, .4, .44, drawCal, { pw: 320 });
  dyn.cam = cameraPath();
  const cue = (t, type, extra = {}) => CUES.push({ t: +t.toFixed(3), type, ...extra });
  cue(W('Üçüncü'), 'whoosh'); cue(W('Çünkü'), 'whoosh'); cue(W('Peki'), 'whoosh');
  cue(.02, 'lock'); cue(W('giriyor,') - .04, 'rise', { dur: .25 }); cue(W('neyi') - .04, 'rise', { dur: .25 }); cue(W('Bakın,') + .05, 'rise', { dur: .3 });
  cue(W('parasıyla'), 'shimmer'); cue(W('vergi'), 'lock'); cue(W('sorun') + .03, 'lock');
  cue(W('Ama', 2), 'rise', { dur: .3 }); cue(W('teşviki'), 'shimmer'); cue(W('çıkmıyor.') + .02, 'boom');
  cue(W('Sonra'), 'rise', { dur: .3 }); cue(W('ihalesi'), 'lock'); cue(W('kapıda') + .1, 'boom');
  cue(W('fabrikada'), 'lock'); cue(W('karar'), 'rise', { dur: .3 }); cue(W('öne') + .02, 'shimmer');
  cue(W('vergiyi'), 'lock'); cue(W('kamu'), 'lock'); cue(W('hedefliyor.'), 'boom');
  cue(W('Son', 2) + .05, 'rise', { dur: .3 }); cue(W("İngiltere"), 'lock'); cue(W('Türkiye'), 'boom');
  cue(W('Tıpkı'), 'rise', { dur: .3 }); cue(W('kapısından'), 'lock'); cue(W('geçmediği') + .08, 'boom');
  cue(W('otuz'), 'lock'); cue(W('etkilenebilir.'), 'scrape', { dur: .5 });
  cue(W('Karar', 2), 'rise', { dur: .3 }); cue(W('üç'), 'lock');
  cue(W('neyi', 2), 'lock');
}

export function overlay(g, t, ctx) { kancaYazisi(g, t, ctx.W, ctx.H, 'ARABA NEYİ KAYBEDİYOR?'); }

// ---------------------------------------------------------------- PER FRAME
const vis = (set, on) => { sets[set].g.visible = on; sets[set].L.visible = on; };
const COOL = '#d6d6f6', WARM = '#ffcf8a';
function popCard(m, at, t, pos, base = 1, wob = true) {
  const k = t - at; m.visible = k >= 0; if (!m.visible) return 0;
  const s = .15 + .85 * backOut(Math.min(1, k / .2)); m.scale.setScalar(base * s); m.position.copy(pos); m.material.opacity = 1;
  if (wob) m.rotation.z = Math.sin(k * 30) * .25 * Math.exp(-k * 7) + Math.sin(k * 2.2) * .04;
  return s;
}
export function frame(t, ctx) {
  const { cam, env } = ctx;
  const cp = dyn.cam.apply(cam, t);
  PF.guncelle(t);
  const where = cam.position.x > 250 ? 'seh' : cam.position.x > 100 ? 'sin' : 'fab';
  vis('fab', where === 'fab'); vis('sin', where === 'sin'); vis('seh', where === 'seh');
  dyn.fBeam.visible = dyn.fGlow.visible = where === 'fab'; dyn.sBeam.visible = dyn.sGlow.visible = where === 'sin'; dyn.cBeam.visible = dyn.cGlow.visible = where === 'seh';
  for (const c of Object.values(cast)) c.hide();
  const cards = [dyn.q, dyn.zero, dyn.note, dyn.ok, dyn.tesvik, dyn.nox, dyn.ihale, dyn.stop, dyn.fac, dyn.plan, dyn.list, dyn.market, dyn.parts, dyn.scale, dyn.cal];
  for (const m of cards) { m.visible = false; m.quaternion.copy(cam.quaternion); }
  const A = (w, n) => W(w, n) - 2 / FPS;
  const bl = (seed, ...swaps) => blinkAt(t, seed, swaps, FPS);
  const RT = V(1, 0, 0).applyQuaternion(cam.quaternion), UP = V(0, 1, 0).applyQuaternion(cam.quaternion);
  let look, grade = [1, 1, 1], face = [1, .985, .97];
  const tint = () => face.map((v, i) => v / grade[i]);
  const headAt = (x, z, r, u) => V(x, 1.49, z).addScaledVector(RT, r).addScaledVector(UP, u);
  const loop = t >= A('Peki');
  const L1 = t < A('Bakın,') || loop, L2 = !L1 && t < A('Bir', 2), L3 = t >= A('Bir', 2) && t < A('Ama', 2), L4 = t >= A('Ama', 2) && t < A('Sonra');
  const L5 = t >= A('Sonra') && t < A('Üçüncü'), L67 = t >= A('Üçüncü') && t < A('Çünkü'), L8 = t >= A('Çünkü') && t < A('Son', 2);
  const L9 = t >= A('Son', 2) && t < A('Tıpkı'), L10 = t >= A('Tıpkı') && t < A('Üstelik'), L11 = t >= A('Üstelik') && t < A('Karar', 2), L12 = t >= A('Karar', 2) && !loop;

  if (where === 'fab') {
    grade = [1.01, 1.0, 1.01];
    const H = cast.kahraman, P = cast.patron;
    moveCar(dyn.carF, CARF.x, CARF.x);
    // ---- the boss decides where the new model goes; you watch
    let pp = { expr: 'focused', look: -.3, lookY: .3, gazeY: .6, lid: .3, armL: [148, -128], armR: [16, 10], blink: bl(7, A('karar'), A('Teşvik'), A('öne')) };
    if (t > A('Teşvik')) pp = { ...pp, expr: 'smug', lid: .35, armL: [16, 10], armR: [100, 10], look: .5 };
    if (t > A('öne')) pp = { ...pp, expr: 'proud', armR: [128, 24] };
    if (L67) { P.show(); P.place(PAT.x, 0, PAT.z, cam, tint()); P.draw({ ...pp, lit: -1, shade: COOL, rim: { color: WARM, a: .4 } }); P.castFrom(LAMPF); }
    let hp = { expr: 'neutral', look: .6, armL: [16, 10], armR: [16, 10], blink: bl(1, A('Üçüncü'), A('karar'), A('öne'), A('Üstelik'), A('otuz'), A('etkilenebilir.')) };
    if (L67) hp = t > A('öne') ? { ...hp, expr: 'worried', brow: .9, sweat: 1, look: .7 } : { ...hp, expr: 'focused', look: .8, gazeX: 1, lid: .2 };
    if (L11) hp = t > A('etkilenebilir.') - .2 ? { ...hp, expr: 'worried', brow: .9, look: .2, armL: [58, -72], armR: [58, -72] } : { ...hp, expr: 'focused', look: .2, lookY: .4, gazeY: 1 };
    H.show(); H.place(HEROF.x, 0, HEROF.z, cam, tint()); H.draw({ ...hp, lit: 1, shade: COOL, rim: { color: WARM, a: .4 } }); H.castFrom(LAMPF);
    if (L67 && t > A('fabrikada')) { dyn.fac.userData.set(t > A('öne') ? 1 : 0); popCard(dyn.fac, A('fabrikada'), t, V(PAT.x, 1.62, PAT.z).addScaledVector(UP, .7), .62, false); }
    if (L11 && t > A('otuz')) { dyn.parts.userData.set(t > A('etkilenebilir.') ? 1 : 0); popCard(dyn.parts, A('otuz'), t, headAt(HEROF.x, HEROF.z, 0, .72), .62, false); }
    const f = L11 ? V(HEROF.x, 1.5, HEROF.z) : V(PAT.x, 1.5, PAT.z);
    look = { focus: cam.position.distanceTo(f), coc: 4, range: 3.2, sat: 1.22, lift: [.085, .085, .15], bloom: .85, vignette: .22 };
  } else {
    grade = [1.0, .99, 1.02];
    const H = cast.kahraman, K = cast.memur, A1 = cast.alman, B = cast.baskan;
    const drive = loop ? 0 : ramp(t, A('Sonra') + .05, A('belediye') + .7), carX = lerpN(CARC0, CARC1, drive);
    moveCar(dyn.carC, carX - 300, CARC0 - 300);
    dyn.carR.visible = L4;
    if (L4) { const k = backOut(Math.min(1, (t - A('rakibe') + .1) / .35)); dyn.carR.position.y = t < A('rakibe') - .1 ? -3 : 0; dyn.carR.scale.setScalar(Math.max(.01, Math.min(1, k))); }
    // ---- you, next to your car
    const hx = carX - .35, walking = drive > .02 && drive < .98;
    let hp = { expr: 'neutral', look: .6, armL: [16, 10], armR: [16, 10], blink: bl(1, A('giriyor,'), A('neyi'), A('Bakın,'), A('Ama', 2), A('Sonra'), A('Çünkü'), A('Türkiye'), A('geçmediği'), A('Karar', 2), A('Peki')) };
    if (L1) hp = t < A('neyi', loop ? 2 : 1) ? { ...hp, expr: 'proud', look: .5, armR: [95, 0] } : { ...hp, expr: 'worried', brow: .9, look: .2, armL: [50, 100], armR: [50, 100] };
    if (L2) hp = { ...hp, expr: 'proud', look: .5, armR: [95, 0], bob: Math.sin(t * 10) * 2 };
    if (L3) hp = { ...hp, expr: t > A('sorun') ? 'grin' : 'smile', look: .7, armL: t > A('sorun') ? [150, 24] : [16, 10] };
    if (L4) hp = t > A('sana') ? { ...hp, expr: 'angry', brow: -.5, look: .8, armL: [58, -72] } : { ...hp, expr: 'surprised', brow: 1, mouth: .5, look: .9, gazeX: 1 };
    if (L5) { if (walking) hp = { ...hp, expr: 'smile', lean: 6, armL: [40 + Math.sin(t * 18) * 25, -20], armR: [40 - Math.sin(t * 18) * 25, -20], bob: Math.abs(Math.sin(t * 18)) * 6 }; else hp = t > A('kapıda') ? { ...hp, expr: 'surprised', brow: 1, mouth: .5, look: .8 } : { ...hp, expr: 'smile', look: .8 }; }
    if (L8) hp = { ...hp, expr: 'focused', look: .6, lid: .2 };
    if (L9) hp = t > A('Türkiye') ? { ...hp, expr: 'worried', look: .5, brow: .9, sweat: 1, armL: [58, -72], armR: [58, -72] } : { ...hp, expr: 'focused', look: .7, gazeX: 1, gazeY: .4, lookY: .2 };
    if (L10) hp = t > A('geçmediği') ? { ...hp, expr: 'angry', brow: -.5, look: .5, armR: [95, 0] } : { ...hp, expr: 'smile', look: .7, armR: [95, 0] };
    if (L12) hp = { ...hp, expr: 'worried', look: .7, brow: .6, armL: [50, 100], armR: [50, 100] };
    H.show(); H.place(hx, 0, .05, cam, tint()); H.draw({ ...hp, lit: -1, shade: COOL, rim: { color: WARM, a: .4 } }); H.castFrom(LAMPC);
    const hHead = (r, u) => headAt(hx, .05, r, u);
    // ---- the German buyer
    if (L3) {
      const pay = t > A('parasıyla');
      A1.show(); A1.place(ALM2.x, 0, ALM2.z, cam, tint()); A1.draw({ expr: pay ? 'grin' : 'smile', look: -.4, brow: .5, armL: pay ? [100, 20] : [16, 10], armR: [16, 10], blink: bl(5, A('parasıyla'), A('sorun')), lit: 1, shade: COOL, rim: { color: WARM, a: .4 } }); A1.castFrom(LAMPC);
      if (pay) popCard(dyn.note, A('parasıyla'), t, V(ALM2.x - .45, 1.2 + Math.sin(t * 6) * .02, ALM2.z + .1), .85);
      if (t > A('vergi')) popCard(dyn.zero, A('vergi'), t, V(CARC0 + .35, 2.2, CZ + .2), .7);
      if (t > A('sorun')) popCard(dyn.ok, A('sorun'), t, headAt(ALM2.x, ALM2.z, .3, .45), .7);
    }
    // ---- the rival gets the subsidy, you do not
    if (L4) {
      if (t > A('teşviki')) popCard(dyn.tesvik, A('teşviki'), t, V(RIV, 1.5, CZ - .2), 1.1);
      if (t > A('sana')) popCard(dyn.nox, A('sana'), t, V(CARC0 + .15, 1.3, CZ + .3), 1.35);
    }
    // ---- the mayor and the tender; the officer at the door
    if (t >= A('Sonra') && !loop) {
      const want = t > A('ihalesi'), stopped = t > A('kapıda');
      const bx = stopped ? lerpN(BSK1.x, BSK0.x + .1, ramp(t, A('kapıda'), A('kapıda') + .3)) : want ? lerpN(BSK0.x, BSK1.x, ramp(t, A('ihalesi'), A('ihalesi') + .4)) : BSK0.x;
      let bp = { expr: 'smile', look: -.6, brow: .3, armL: [16, 10], armR: [16, 10], blink: bl(6, A('ihalesi'), A('kapıda'), A('Çünkü'), A('Karar', 2)) };
      if (want) bp = { ...bp, expr: 'grin', armL: [100, 20] };
      if (stopped) bp = { ...bp, expr: 'surprised', brow: 1, mouth: .5, armL: [58, -72], armR: [58, -72] };
      if (L8 || L9 || L10 || L11) bp = { ...bp, expr: 'worried', mouth: 0, brow: .6 };
      if (L12) bp = { ...bp, expr: 'focused', look: -.7, lid: .3 };
      B.show(); B.place(bx, 0, BSK0.z, cam, tint()); B.draw({ ...bp, lit: -1, shade: COOL, rim: { color: WARM, a: .4 } }); B.castFrom(LAMPC);
      if (want && !stopped) popCard(dyn.ihale, A('ihalesi'), t, V(bx - .1, 2.2, BSK0.z + .1), 1.0);
      if (stopped || t > A('kapıda') - .25) {
        const k = ramp(t, A('kapıda') - .25, A('kapıda') + .05), hop = Math.sin(Math.PI * k) * .5;
        let kp = { expr: 'angry', brow: -.5, look: .2, armL: [100, 40], armR: [100, 40], blink: bl(2, A('kapıda'), A('Çünkü'), A('Türkiye'), A('Karar', 2)) };
        if (t > A('Çünkü')) kp = { ...kp, expr: 'smug', lid: .3, brow: .2, look: -.3, armL: [16, 10], armR: [16, 10] };
        if (L12) kp = { ...kp, expr: 'focused', look: -.8, lid: .2, armL: [148, -128] };
        K.show(); K.place(MEMC2.x + (1 - k) * 1.2, hop, MEMC2.z, cam, tint()); K.draw({ ...kp, lit: -1, shade: COOL, rim: { color: WARM, a: .42 } }); K.castFrom(LAMPC);
        if (L5 && t > A('kapıda')) popCard(dyn.stop, A('kapıda'), t, V(MEMC2.x, 1.6, MEMC2.z).addScaledVector(RT, -.36).addScaledVector(UP, .38), .6);
      }
    }
    // ---- cards
    if (L1) { popCard(dyn.q, loop ? A('Peki') : -1, t, V(CARC0 + .35, 1.55 + Math.sin(t * 5) * .03, CZ + .2), 1.1, loop);
      if (!loop && t > A('giriyor,') - .05 && t < A('neyi')) popCard(dyn.zero, A('giriyor,') - .05, t, V(CARC0 + .25, .88, CZ + .6), .5); }
    if (L8) { const n = t > A('hedefliyor.') ? 3 : t > A('kamu') ? 2 : t > A('vergiyi') ? 1 : 0; dyn.plan.userData.set(n); popCard(dyn.plan, A('Çünkü') + .15, t, V(300.85, 2.5, -.9), 1.3, false); }
    if (L9) { const n = t > A('Türkiye') ? 3 : t > A('İngiltere') ? 2 : 1; dyn.list.userData.set(n); popCard(dyn.list, A('Son', 2) + .1, t, hHead(0, .62), .58, false); }
    if (L10) { dyn.market.userData.set(t > A('geçmediği') ? 1 : 0); popCard(dyn.market, A('Tıpkı') + .1, t, hHead(0, .6), .55, false); }
    if (L12) { const sw = Math.sin((t - A('Karar', 2)) * 3.4) * .9; dyn.scale.userData.set(sw); popCard(dyn.scale, A('Karar', 2) + .1, t, V(300.55, 2.5, -.7), 1.15, false);
      if (t > A('üç')) popCard(dyn.cal, A('üç'), t, V(301.45, 2.45, -.6), 1.0); }
    const f = L1 && t > W('neyi') - .1 && !loop ? V(hx, 1.5, .05) : (L9 || L10) ? V(hx, 1.4, .05) : t > W('kapıda') && t < W('Üçüncü') ? V(MEMC2.x, 1.5, MEMC2.z) : V(300.0, 1.1, -.5);
    look = { focus: cam.position.distanceTo(f), coc: 4, range: 3.4, sat: 1.2, lift: [.085, .085, .16], bloom: .9, vignette: .24 };
  }
  look.tint = grade;
  look.blur = cp.moving > .15 ? 12 : 0;
  return look;
}
