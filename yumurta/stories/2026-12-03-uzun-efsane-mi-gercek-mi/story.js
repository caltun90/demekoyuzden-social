// Efsane mi gerçek mi? Herkesin inandığı 6 bilgi: Demek O Yüzden uzun yatay video (yumurta stili, 16:9), 3 Aralık 2026.
// Format: efsane mi gerçek mi (yarışma). Tür: yeni. Bilgiler ve kaynaklar SCRIPT.md'de.
// Gerçek araştırmacılar ve pazarlamacı ÇİZİLMEZ; deneylerde yalnızca katılımcılar, sahnede kurgu karakterler var.
// Setler (x ekseninde 100 m arayla, set değişirken kamera whip yapar):
//   STÜDYO (x=0): dev ekran, sunucu kürsüsü (sol), yarışmacı kürsüsü + GERÇEK/EFSANE düğmeleri (sağ), puan tablosu.
//   LAB (x=100): masada 3B beyin modeli, duvar monitörü, MR halkası (sol), japon balığı akvaryumu + kol (sağ).
//   SİNEMA (x=200): perde, koltuk sıraları, ön korkuluk; seyirciler perdeye bakar (kamera perdenin önünden).
//   PARTİ (x=300): doğum günü: pasta, balonlar, bayrak süs, tat masası (limon, tuz, şeker, kahve), anneler ve çocuklar.
// Komik yan karakter: sunucu (koca bıyık, mor ceket); her "EFSANE" zilinde kahkaha atar.
// Zamanlama: her olay satıra ve satırdaki kelimeye bağlıdır (LS, LE, WI, WF); saniye elle yazılmaz.
import * as THREE from 'three';
import { stoneTex, woodTex, tileTex, painted, flat, rng } from '/engine/src/paint.js';
import { Toon, PLUM, flap, blinkAt } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { glow, beam } from '/engine/src/fx.js';
import { Parcaciklar } from '/engine/src/parcacik.js';
import { kapakFontlari, kapakYazisi } from '/lib/kapak.js';

export const NAME = '2026-12-03-uzun-efsane-mi-gercek-mi';
export const ASPECT = '16:9';
export const FPS = 30;
export let DUR = 480;
export const CUES = [];

const S = smoother;
const ramp = (t, a, b) => S((t - a) / (b - a));
const clamp01 = x => Math.max(0, Math.min(1, x));
const lerpN = (a, b, k) => a + (b - a) * k;
const V = (...a) => new THREE.Vector3(...a);
const HDR = (r, g, b) => new THREE.Color().setRGB(r, g, b);
const backOut = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2;
const CREAM = '#fbf7ee', RED = '#e2463f', YEL = '#f2c23a', TEAL = '#3fb8a8', BLUE = '#3f86d6', GRAY = '#b9b2c6', GREEN = '#4ac86a', PINK = '#f4a3b8', ORANGE = '#f08a3a';
const FONT = '"Arial Black", "Segoe UI Black", "Noto Sans", sans-serif';
let PF, cast = {}, dyn = { cards: [] }, sets = {};
const OX = { studyo: 0, lab: 100, sinema: 200, parti: 300 };
const SETN = ['studyo', 'lab', 'sinema', 'parti'];

// ---------------------------------------------------------------- time helpers (line / word of the script)
let WORDS = [], LF = [], LN = [];
const LS = i => WORDS[LF[i]].start;
const LE = i => WORDS[LF[i] + LN[i] - 1].end;
const WI = (i, k) => WORDS[LF[i] + (k < 0 ? LN[i] + k : k)].start;
const norm = s => s.toLocaleLowerCase('tr-TR').replace(/[^a-zçğıöşüâîû0-9]/g, '');
// start of the first word of line i that begins with s
const WF = (i, s, n = 1) => { const q = norm(s); for (let k = 0; k < LN[i]; k++) if (norm(WORDS[LF[i] + k].word).startsWith(q) && --n === 0) return WORDS[LF[i] + k].start; return LS(i); };
const inL = (t, a, b = a) => t >= LS(a) - .15 && t < (b + 1 < LN.length ? LS(b + 1) - .15 : DUR);
const CARD = [9, 29, 49, 69, 90, 104], PRESS = [10, 31, 60, 72, 92, 106], ZIL = [11, 32, 61, 73, 93, 107];
const SEC0 = [9, 29, 49, 69, 90, 104, 115];
const secOf = t => { let s = 0; for (let k = 0; k < SEC0.length; k++) if (t >= LS(SEC0[k]) - .15) s = k + 1; return s; };   // 0 intro, 1..6, 7 outro

function shadows(g) {
  g.traverse(o => {
    if (!o.isMesh || o.isInstancedMesh) return;
    if (o.material.isMeshLambertMaterial) o.receiveShadow = true;
    if (/Box|Cylinder|Torus|Cone|Sphere/.test(o.geometry.type) && !o.userData.noShadow && o.material.isMeshLambertMaterial && !o.material.transparent) o.castShadow = true;
  });
}
function dynCard(scene, w, h, draw, { pw = 512, steps = 30, layer = 1 } = {}) {
  const c = document.createElement('canvas'); c.width = pw; c.height = Math.round(pw * h / w); const g = c.getContext('2d');
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false }));
  m.layers.set(layer); m.renderOrder = 20; m.visible = false; scene.add(m); dyn.cards.push(m);
  let key = null;
  m.userData.set = (...v) => { const q = v.map(x => typeof x === 'number' ? Math.round(x * steps) / steps : x), k = q.join(','); if (k === key) return; key = k; g.clearRect(0, 0, c.width, c.height); draw(g, c.width, c.height, ...q); t.needsUpdate = true; };
  return m;
}
function card(scene, w, h, draw, opts = {}) { const m = dynCard(scene, w, h, draw, opts); m.userData.set(0); return m; }
function sign(g, w, h, draw, pos, { pw = 512, ry = 0, lit = true } = {}) {
  const c = document.createElement('canvas'); c.width = pw; c.height = Math.round(pw * h / w); draw(c.getContext('2d'), c.width, c.height);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), lit ? new THREE.MeshLambertMaterial({ map: t, transparent: true }) : new THREE.MeshBasicMaterial({ map: t, transparent: true }));
  m.position.set(...pos); m.rotation.y = ry; m.userData.noShadow = true; g.add(m); return m;
}
// a glowing screen in the set (emissive so it reads as a light source)
function dynSign(g, w, h, draw, pos, { pw = 768, ry = 0, steps = 30, glowK = .55 } = {}) {
  const c = document.createElement('canvas'); c.width = pw; c.height = Math.round(pw * h / w); const x = c.getContext('2d');
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshLambertMaterial({ map: t, emissive: '#ffffff', emissiveMap: t, emissiveIntensity: glowK }));
  m.position.set(...pos); m.rotation.y = ry; m.userData.noShadow = true; g.add(m);
  let key = null;
  m.userData.set = (...v) => { const q = v.map(z => typeof z === 'number' ? Math.round(z * steps) / steps : z), k = q.join(','); if (k === key) return; key = k; x.clearRect(0, 0, c.width, c.height); draw(x, c.width, c.height, ...q); t.needsUpdate = true; };
  return m;
}
const box = (g, w, h, d, mat, x, y, z) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); b.position.set(x, y, z); g.add(b); return b; };
const cyl = (g, r0, r1, h, mat, x, y, z, seg = 18) => { const b = new THREE.Mesh(new THREE.CylinderGeometry(r0, r1, h, seg), mat); b.position.set(x, y, z); g.add(b); return b; };
const ball = (g, r, mat, x, y, z, sx = 1, sy = 1, sz = 1) => { const b = new THREE.Mesh(new THREE.SphereGeometry(r, 22, 16), mat); b.scale.set(sx, sy, sz); b.position.set(x, y, z); g.add(b); return b; };
function fitText(c, s, maxW, size, weight = 900) { let fs = size; c.font = `${weight} ${fs}px ${FONT}`; const m = c.measureText(s).width; if (m > maxW) { fs *= maxW / m; c.font = `${weight} ${fs}px ${FONT}`; } return fs; }
function inkText(c, s, x, y, size, fill = '#ffffff', { maxW = 1e9, align = 'center', stroke = PLUM, lw = .18 } = {}) {
  c.save(); c.textAlign = align; c.textBaseline = 'middle'; c.lineJoin = 'round';
  const fs = fitText(c, s, maxW, size); if (stroke) { c.strokeStyle = stroke; c.lineWidth = fs * lw; c.strokeText(s, x, y); }
  c.fillStyle = fill; c.fillText(s, x, y); c.restore(); return fs;
}

// ---------------------------------------------------------------- small drawings (screens, cards, overlay)
// side view of a brain; lit 0..1 = how much glows (0.1: a small patch at the front), q = question pulse
function brainAt(c, x, y, r, lit = 0, q = 0) {
  c.save(); c.translate(x, y); c.lineJoin = c.lineCap = 'round';
  const shape = () => { c.beginPath(); c.moveTo(-r * .95, r * .1); c.bezierCurveTo(-r * 1.05, -r * .55, -r * .45, -r * .92, r * .1, -r * .82);
    c.bezierCurveTo(r * .7, -r * .8, r * 1.08, -r * .35, r * .98, r * .12); c.bezierCurveTo(r * .95, r * .45, r * .55, r * .55, r * .25, r * .45);
    c.bezierCurveTo(-r * .1, r * .55, -r * .6, r * .55, -r * .95, r * .1); c.closePath(); };
  // brain stem + cerebellum
  c.fillStyle = '#e88aa2'; c.strokeStyle = PLUM; c.lineWidth = r * .06;
  c.beginPath(); c.roundRect(r * .2, r * .35, r * .2, r * .55, r * .08); c.fill(); c.stroke();
  c.beginPath(); c.ellipse(r * .62, r * .48, r * .32, r * .2, -.2, 0, 6.29); c.fill(); c.stroke();
  c.fillStyle = PINK; shape(); c.fill();
  c.save(); shape(); c.clip();
  if (lit > 0) {
    const R = lit >= .99 ? r * 2.4 : r * (.25 + lit * 2.1), gx = lit >= .99 ? 0 : -r * .62, gy = -r * .25;
    const gr = c.createRadialGradient(gx, gy, 0, gx, gy, R); gr.addColorStop(0, 'rgba(255,240,140,1)'); gr.addColorStop(.55, 'rgba(255,214,80,.95)'); gr.addColorStop(1, 'rgba(255,200,60,0)');
    c.fillStyle = gr; c.fillRect(-r * 1.2, -r, r * 2.4, r * 1.7);
  }
  c.strokeStyle = 'rgba(160,60,90,.75)'; c.lineWidth = r * .045;
  const R0 = rng(7);
  for (let k = 0; k < 11; k++) { const sx = -r * .9 + R0() * r * 1.7, sy = -r * .7 + R0() * r * 1.1; c.beginPath(); c.moveTo(sx, sy);
    for (let j = 1; j <= 4; j++) c.quadraticCurveTo(sx + j * r * .1 - r * .05, sy + (j % 2 ? -1 : 1) * r * .12, sx + j * r * .1, sy + (R0() - .5) * r * .1); c.stroke(); }
  c.restore();
  c.strokeStyle = PLUM; c.lineWidth = r * .07; shape(); c.stroke();
  if (q > 0) inkText(c, '?', r * .1, -r * 1.15 - Math.sin(q * 6) * r * .04, r * .7 * (1 + Math.sin(q * 6) * .05), YEL);
  c.restore();
}
// top view: two halves (left blue "MANTIK", right orange "SANAT"); x = cross-out progress
function halvesAt(c, x, y, r, xo = 0) {
  c.save(); c.translate(x, y); c.lineJoin = 'round';
  for (const [s, col, lab] of [[-1, BLUE, 'MANTIK'], [1, ORANGE, 'SANAT']]) {
    c.fillStyle = col; c.strokeStyle = PLUM; c.lineWidth = r * .07; c.beginPath(); c.ellipse(s * r * .48, 0, r * .45, r * .78, 0, 0, 6.29); c.fill(); c.stroke();
    inkText(c, lab, s * r * .48, 0, r * .2, '#ffffff', { maxW: r * .8 });
    inkText(c, s < 0 ? 'SOL' : 'SAĞ', s * r * .48, -r * .98, r * .2, CREAM, { stroke: PLUM });
  }
  if (xo > 0) { c.strokeStyle = RED; c.lineWidth = r * .14; c.lineCap = 'round'; c.beginPath(); c.moveTo(-r * 1.1, -r * .8); c.lineTo(-r * 1.1 + r * 2.2 * xo, -r * .8 + r * 1.6 * xo); c.stroke(); }
  c.restore();
}
function tongueAt(c, x, y, r, xo = 0, all = 0) {
  c.save(); c.translate(x, y); c.lineJoin = 'round';
  const shape = () => { c.beginPath(); c.moveTo(-r * .8, -r * .9); c.lineTo(r * .8, -r * .9); c.bezierCurveTo(r * .9, r * .2, r * .6, r * 1.0, 0, r * 1.0); c.bezierCurveTo(-r * .6, r * 1.0, -r * .9, r * .2, -r * .8, -r * .9); c.closePath(); };
  c.fillStyle = '#f08aa0'; shape(); c.fill();
  c.save(); shape(); c.clip();
  if (all > 0) { c.globalAlpha = all; const cols = [YEL, BLUE, GREEN, '#8a4ab0', ORANGE]; for (let k = 0; k < 40; k++) { const R1 = rng(k + 3); c.fillStyle = cols[k % 5]; c.beginPath(); c.arc((R1() - .5) * r * 1.6, (R1() - .5) * r * 1.8, r * .08, 0, 6.29); c.fill(); } c.globalAlpha = 1; }
  else {
    c.globalAlpha = .85;
    c.fillStyle = '#8a4ab0'; c.fillRect(-r, -r, r * 2, r * .62);                              // back: bitter
    c.fillStyle = GREEN; c.fillRect(-r, -r * .38, r * .55, r * .7); c.fillRect(r * .45, -r * .38, r * .55, r * .7);    // sides back: sour
    c.fillStyle = BLUE; c.fillRect(-r, r * .32, r * .5, r * .4); c.fillRect(r * .5, r * .32, r * .5, r * .4);           // sides front: salty
    c.fillStyle = YEL; c.beginPath(); c.arc(0, r * .95, r * .42, 0, 6.29); c.fill();                                    // tip: sweet
    c.globalAlpha = 1;
    inkText(c, 'ACI', 0, -r * .66, r * .2, '#ffffff'); inkText(c, 'EKŞİ', -r * .5, 0, r * .15, '#ffffff'); inkText(c, 'EKŞİ', r * .5, 0, r * .15, '#ffffff');
    inkText(c, 'TUZLU', -r * .6, r * .5, r * .12, '#ffffff'); inkText(c, 'TUZLU', r * .6, r * .5, r * .12, '#ffffff'); inkText(c, 'TATLI', 0, r * .78, r * .17, '#ffffff');
  }
  c.restore();
  c.strokeStyle = PLUM; c.lineWidth = r * .07; shape(); c.stroke();
  c.strokeStyle = 'rgba(150,40,70,.6)'; c.lineWidth = r * .04; c.beginPath(); c.moveTo(0, -r * .85); c.lineTo(0, r * .3); c.stroke();
  if (xo > 0) { c.strokeStyle = RED; c.lineWidth = r * .16; c.lineCap = 'round'; c.beginPath(); c.moveTo(-r, -r); c.lineTo(-r + r * 2 * xo, -r + r * 2 * xo); c.stroke(); if (xo > .5) { c.beginPath(); c.moveTo(r, -r); c.lineTo(r - r * 2 * (xo - .5) * 2, -r + r * 2 * (xo - .5) * 2); c.stroke(); } }
  c.restore();
}
function fishAt(c, x, y, r, ph = 0, col = ORANGE) {
  c.save(); c.translate(x, y); c.lineJoin = 'round'; c.strokeStyle = PLUM; c.lineWidth = r * .1; c.fillStyle = col;
  const tw = Math.sin(ph * 8) * .25;
  c.beginPath(); c.moveTo(r * .55, 0); c.lineTo(r * 1.15, -r * (.45 + tw)); c.lineTo(r * 1.05, 0); c.lineTo(r * 1.15, r * (.45 - tw)); c.closePath(); c.fill(); c.stroke();
  c.beginPath(); c.ellipse(0, 0, r * .7, r * .45, 0, 0, 6.29); c.fill(); c.stroke();
  c.fillStyle = '#ffffff'; c.beginPath(); c.arc(-r * .35, -r * .08, r * .14, 0, 6.29); c.fill(); c.stroke(); c.fillStyle = PLUM; c.beginPath(); c.arc(-r * .38, -r * .08, r * .06, 0, 6.29); c.fill();
  c.restore();
}
function popcornAt(c, x, y, r) {
  c.save(); c.translate(x, y); c.lineJoin = 'round'; c.strokeStyle = PLUM; c.lineWidth = r * .07;
  c.fillStyle = '#fff6d8'; for (const [dx, dy] of [[-.35, -.95], [0, -1.05], [.35, -.95], [-.18, -1.2], [.2, -1.22], [-.5, -.8], [.5, -.8]]) { c.beginPath(); c.arc(dx * r, dy * r, r * .22, 0, 6.29); c.fill(); c.stroke(); }
  c.beginPath(); c.moveTo(-r * .6, -r * .75); c.lineTo(r * .6, -r * .75); c.lineTo(r * .45, r * .6); c.lineTo(-r * .45, r * .6); c.closePath();
  c.fillStyle = '#ffffff'; c.fill(); c.save(); c.clip(); c.fillStyle = RED; for (let k = -3; k <= 3; k += 2) c.fillRect(k * r * .15, -r, r * .15, r * 2); c.restore(); c.stroke();
  c.restore();
}
function cakeAt(c, x, y, r) {
  c.save(); c.translate(x, y); c.lineJoin = 'round'; c.strokeStyle = PLUM; c.lineWidth = r * .07;
  c.fillStyle = '#f6c4d4'; c.beginPath(); c.roundRect(-r, -r * .1, r * 2, r * .7, r * .1); c.fill(); c.stroke();
  c.fillStyle = '#fbe6ee'; c.beginPath(); c.roundRect(-r * .7, -r * .65, r * 1.4, r * .58, r * .1); c.fill(); c.stroke();
  for (const dx of [-.4, 0, .4]) { c.fillStyle = [BLUE, YEL, GREEN][(dx + .4) / .4 | 0]; c.beginPath(); c.roundRect(dx * r - r * .05, -r * 1.05, r * .1, r * .4, 4); c.fill(); c.stroke();
    c.fillStyle = '#ffb84a'; c.beginPath(); c.ellipse(dx * r, -r * 1.15, r * .06, r * .1, 0, 0, 6.29); c.fill(); }
  c.restore();
}
function sugarAt(c, x, y, r) {
  c.save(); c.translate(x, y); c.strokeStyle = PLUM; c.lineWidth = r * .1; c.fillStyle = '#ffffff';
  for (const [dx, dy] of [[-.55, .3], [.55, .3], [0, -.45]]) { c.beginPath(); c.roundRect(dx * r - r * .45, dy * r - r * .45, r * .9, r * .9, r * .12); c.fill(); c.stroke(); }
  c.restore();
}
function tick(c, x, y, r, ok) {
  c.lineCap = c.lineJoin = 'round';
  for (const [lw, col] of [[r * .5, PLUM], [r * .26, ok ? GREEN : '#ff4a3f']]) { c.strokeStyle = col; c.lineWidth = lw; c.beginPath();
    if (ok) { c.moveTo(x - r * .6, y); c.lineTo(x - r * .15, y + r * .45); c.lineTo(x + r * .65, y - r * .5); } else { c.moveTo(x - r * .5, y - r * .5); c.lineTo(x + r * .5, y + r * .5); c.moveTo(x + r * .5, y - r * .5); c.lineTo(x - r * .5, y + r * .5); }
    c.stroke(); }
}
function clockAt(c, x, y, r, win = 0) {
  c.save(); c.fillStyle = '#ffffff'; c.strokeStyle = PLUM; c.lineWidth = r * .1; c.beginPath(); c.arc(x, y, r, 0, 6.29); c.fill();
  if (win > 0) { c.fillStyle = YEL; c.beginPath(); c.moveTo(x, y); c.arc(x, y, r, -Math.PI / 2 + 6.283 * 9 / 24, -Math.PI / 2 + 6.283 * 10 / 24); c.closePath(); c.globalAlpha = win; c.fill(); c.globalAlpha = 1; }
  c.stroke(); for (let k = 0; k < 24; k++) { const a = k / 24 * 6.283; c.lineWidth = r * (k % 6 ? .03 : .06); c.beginPath(); c.moveTo(x + Math.sin(a) * r * .86, y - Math.cos(a) * r * .86); c.lineTo(x + Math.sin(a) * r * .96, y - Math.cos(a) * r * .96); c.stroke(); }
  c.restore();
}
function personAt(c, x, y, r, col = BLUE, a = 1) {
  c.save(); c.globalAlpha *= a; c.fillStyle = col; c.strokeStyle = PLUM; c.lineWidth = r * .16;
  c.beginPath(); c.roundRect(x - r * .55, y - r * .1, r * 1.1, r * 1.3, r * .45); c.fill(); c.stroke();
  c.fillStyle = '#ffffff'; c.beginPath(); c.ellipse(x, y - r * .62, r * .55, r * .5, 0, 0, 6.29); c.fill(); c.stroke();
  c.fillStyle = PLUM; for (const d of [-.2, .2]) { c.beginPath(); c.arc(x + d * r, y - r * .6, r * .07, 0, 6.29); c.fill(); }
  c.restore();
}
function stampAt(c, x, y, s, a = 1, txt = 'EFSANE!') {
  if (a <= 0) return; c.save(); c.translate(x, y); c.rotate(-.12); const k = .4 + .6 * backOut(clamp01(a)); c.scale(k, k);
  c.globalAlpha = clamp01(a * 3); c.strokeStyle = RED; c.lineWidth = s * .09; c.fillStyle = 'rgba(255,255,255,.92)';
  c.font = `900 ${s}px ${FONT}`; const w = c.measureText(txt).width + s * .7; c.beginPath(); c.roundRect(-w / 2, -s * .75, w, s * 1.5, s * .25); c.fill(); c.stroke();
  inkText(c, txt, 0, s * .04, s, RED, { stroke: null }); c.restore();
}
function bubbleFrame(c, w, h) {
  c.fillStyle = CREAM; c.strokeStyle = PLUM; c.lineWidth = 14; c.lineJoin = 'round';
  c.beginPath(); for (let k = 0; k < 10; k++) { const a = k / 10 * 6.283; c.arc(w / 2 + Math.cos(a) * w * .36, h / 2 + Math.sin(a) * h * .33, w * .13, 0, 6.29); } c.fill();
  c.beginPath(); c.ellipse(w / 2, h / 2, w * .42, h * .38, 0, 0, 6.29); c.fill();
}
// thought bubble: 0 sugar "ŞEKER!", 1 "?", 2 brain %10, 3 fish "3 SN", 4 popcorn, 5 the tongue map
function drawBubble(c, w, h, mode, ph) {
  bubbleFrame(c, w, h); const M = Math.round(mode), cx = w / 2, cy = h / 2;
  if (M === 0) { sugarAt(c, cx, cy - h * .06, h * .1); inkText(c, 'ŞEKER!', cx, h * .74, h * .11, RED, { stroke: null }); }
  else if (M === 1) inkText(c, '?', cx, cy, h * .42, YEL);
  else if (M === 2) brainAt(c, cx, cy + h * .04, h * .22, .1);
  else if (M === 3) { fishAt(c, cx - w * .08, cy - h * .04, h * .13, ph); inkText(c, '3 SN', cx + w * .14, cy + h * .14, h * .1, RED, { stroke: null }); }
  else if (M === 4) popcornAt(c, cx, cy + h * .1, h * .16);
  else if (M === 5) tongueAt(c, cx, cy, h * .24);
}

// ---------------------------------------------------------------- the studio screen
const CLAIMS = ['', '"İnsan beyninin sadece yüzde 10\'unu kullanır."', '"İnsanlar ya sol beyinli ya da sağ beyinlidir."', '"Gizli bir yazı seni bir şey almaya iter."',
  '"Şeker çocukları hiperaktif yapar."', '"Dilin her bölgesi başka bir tadı alır."', '"Japon balığının hafızası 3 saniyedir."'];
// mode 0 logo; 1 brain (a lit, b pulse); 2 halves (a cross); 3 popcorn flash; 4 cake; 5 tongue (a cross); 6 fish; 7 EFSANE (a stamp, b section visual); 8 score 0/6
function drawScreen(c, w, h, mode, a, b, ph) {
  const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#2a3a8e'); g.addColorStop(1, '#5a2a8a'); c.fillStyle = g; c.fillRect(0, 0, w, h);
  c.globalAlpha = .18; c.fillStyle = '#ffffff'; for (let k = 0; k < 14; k++) { const R = rng(k + 5); c.beginPath(); c.arc(R() * w, R() * h, h * .01 + R() * h * .02, 0, 6.29); c.fill(); } c.globalAlpha = 1;
  c.strokeStyle = YEL; c.lineWidth = h * .025; c.strokeRect(h * .03, h * .03, w - h * .06, h - h * .06);
  const M = Math.round(mode), cx = w / 2, cy = h / 2;
  const vis = (m, A, B) => {
    if (m === 1) { if (B === -1) brainAt(c, cx + w * .26, cy + h * .06, h * .36, A, 0); else brainAt(c, cx + w * .17, cy + h * .08, h * .34, A, B); if (B !== -1) inkText(c, A >= .99 ? '%100' : '%10?', cx - w * .22, cy, h * .26, A >= .99 ? GREEN : YEL); }
    else if (m === 2) halvesAt(c, cx, cy + h * .06, h * .34, A);
    else if (m === 3) { popcornAt(c, cx - w * .2, cy + h * .14, h * .2); c.save(); c.globalAlpha = A; inkText(c, 'PATLAMIŞ', cx + w * .14, cy - h * .06, h * .13, YEL); inkText(c, 'MISIR YE', cx + w * .14, cy + h * .12, h * .13, YEL); c.restore(); }
    else if (m === 4) { cakeAt(c, cx - w * .15, cy + h * .16, h * .22); sugarAt(c, cx + w * .2, cy + h * .08, h * .09); inkText(c, '= ?', cx + w * .34, cy + h * .08, h * .12, '#ffffff'); }
    else if (m === 5) tongueAt(c, cx, cy + h * .04, h * .34, A, B);
    else if (m === 6) { c.strokeStyle = '#bfe8ff'; c.lineWidth = h * .02; c.fillStyle = 'rgba(120,200,255,.35)'; c.beginPath(); c.arc(cx - w * .1, cy + h * .06, h * .3, 0, 6.29); c.fill(); c.stroke(); fishAt(c, cx - w * .1, cy + h * .06, h * .12, ph); inkText(c, '3 SN?', cx + w * .25, cy + h * .04, h * .16, YEL); }
  };
  if (M === 0) { inkText(c, 'EFSANE MI', cx, cy - h * .13, h * .2, YEL); inkText(c, 'GERÇEK MI?', cx, cy + h * .13, h * .2, '#ffffff'); }
  else if (M >= 1 && M <= 6) vis(M, a, b);
  else if (M === 7) { c.globalAlpha = .45; vis(Math.round(b), b === 1 ? 1 : 1, 0); c.globalAlpha = 1; stampAt(c, cx, cy, h * .24, a); }
  else if (M === 8) { inkText(c, 'PUANIN', cx, cy - h * .2, h * .14, '#ffffff'); inkText(c, '0', cx - w * .08, cy + h * .12, h * .42, RED); inkText(c, '/ 6', cx + w * .12, cy + h * .18, h * .2, '#ffffff'); }
}
function drawScore(c, w, h, n) {
  c.fillStyle = '#1e2050'; c.fillRect(0, 0, w, h); c.strokeStyle = YEL; c.lineWidth = 10; c.strokeRect(6, 6, w - 12, h - 12);
  inkText(c, 'PUAN', w / 2, h * .24, h * .2, YEL, { stroke: null });
  inkText(c, '0', w / 2, h * .55, h * .32, '#ffffff', { stroke: null });
  for (let k = 0; k < 6; k++) { c.fillStyle = k < n ? '#ff4a3f' : '#4a4a7a'; c.beginPath(); c.arc(w * (.15 + k * .14), h * .85, h * .06, 0, 6.29); c.fill(); }
}

// ---------------------------------------------------------------- STÜDYO (x = 0)
const ST = { host: { x: -2.3, z: -1.55 }, me: { x: 2.3, z: -1.45 }, pod: .45 };
function buildStudyo(scene) {
  const g = new THREE.Group(); g.position.x = OX.studyo; scene.add(g);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(18, 12), painted(tileTex({ a: '#2c3c86', b: '#3a4ea0', ink: '#22306a', rep: [18, 12] }))); fl.rotation.x = -Math.PI / 2; fl.position.z = 1; g.add(fl);
  const stage = cyl(g, 3.6, 3.7, .14, flat('#8e98d0'), 0, .07, -1.4, 48); stage.scale.z = .55;
  const ring = new THREE.Mesh(new THREE.TorusGeometry(3.66, .04, 6, 64), new THREE.MeshBasicMaterial({ color: HDR(1.4, 1.1, .5) })); ring.rotation.x = -Math.PI / 2; ring.scale.y = .555; ring.position.set(0, .145, -1.4); g.add(ring); ring.userData.noShadow = true;
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(18, 5.4), painted(stoneTex({ base: '#5a5ab8', seam: '#4c4ca6', bw: 96, bh: 96, rep: [12, 3.6] }))); wall.position.set(0, 2.7, -4.2); g.add(wall);
  for (let x = -8; x <= 8; x += 1.6) if (Math.abs(x) > 3.2) { const s = box(g, .14, 4.6, .05, new THREE.MeshBasicMaterial({ color: x % 3.2 ? HDR(.5, 1.0, 1.4) : HDR(1.4, .6, 1.1) }), x, 2.6, -4.15); s.userData.noShadow = true; }
  // the big screen
  box(g, 5.0, 2.95, .18, flat('#20203a'), 0, 2.55, -4.12);
  dyn.screen = dynSign(g, 4.7, 2.64, drawScreen, [0, 2.55, -4.0], { pw: 1100, steps: 20, glowK: .8 });
  // the host's podium (left) and the contestant's podium (right)
  const pod = (x, z, col, label) => {
    box(g, 1.05, 1.08, .62, flat(col), x, .54 + .14, z); box(g, 1.15, .06, .72, flat('#f6f2ea'), x, 1.25, z);
    sign(g, .9, .42, (c, w, h) => { c.fillStyle = '#ffffff'; c.strokeStyle = PLUM; c.lineWidth = 9; c.beginPath(); c.roundRect(5, 5, w - 10, h - 10, 16); c.fill(); c.stroke(); inkText(c, label, w / 2, h / 2 + 2, h * .45, PLUM, { stroke: null, maxW: w * .85 }); }, [x, .86, z + .315], { pw: 512 });
  };
  pod(ST.host.x, ST.host.z + ST.pod, '#8a4ab0', 'SUNUCU');
  pod(ST.me.x, ST.me.z + ST.pod, TEAL, 'SEN');
  // two buttons on the contestant podium
  dyn.btn = {};
  for (const [k, dx, col, lab] of [['g', -.26, '#3ad070', 'GERÇEK'], ['e', .26, '#ff4a3f', 'EFSANE']]) {
    const x = ST.me.x + dx, z = ST.me.z + ST.pod + .05;
    cyl(g, .16, .17, .05, flat('#3a3a4a'), x, 1.3, z, 24);
    const b = cyl(g, .13, .13, .07, new THREE.MeshLambertMaterial({ color: col, emissive: col, emissiveIntensity: .25 }), x, 1.36, z, 24); dyn.btn[k] = b;
    sign(g, .42, .13, (c, w, h) => { c.fillStyle = col; c.strokeStyle = PLUM; c.lineWidth = 6; c.beginPath(); c.roundRect(3, 3, w - 6, h - 6, 10); c.fill(); c.stroke(); inkText(c, lab, w / 2, h / 2 + 1, h * .62, '#ffffff', { stroke: null, maxW: w * .86 }); }, [x, 1.13, ST.me.z + ST.pod + .32], { pw: 384 });
  }
  // a microphone on the host podium, card in hand is drawn on the overlay
  cyl(g, .012, .012, .35, flat('#3a3a4a'), ST.host.x + .25, 1.45, ST.host.z + ST.pod, 6); ball(g, .045, flat('#2a2630'), ST.host.x + .25, 1.64, ST.host.z + ST.pod);
  // score board (right wall)
  box(g, 1.6, 1.1, .12, flat('#20203a'), 5.2, 2.6, -4.12);
  dyn.score = dynSign(g, 1.45, .95, drawScore, [5.2, 2.6, -4.03], { pw: 512, glowK: .7 });
  // stage lamps hanging from a truss
  box(g, 12, .12, .12, flat('#3a3a4a'), 0, 4.9, -2.2);
  dyn.lamps = [];
  for (const x of [-4.5, -2.4, 0, 2.4, 4.5]) {
    const c = new THREE.Mesh(new THREE.ConeGeometry(.2, .32, 16, 1, true), flat('#2a2a3a', { side: THREE.DoubleSide })); c.position.set(x, 4.7, -2.2); c.rotation.x = .5; g.add(c);
    const lens = new THREE.Mesh(new THREE.CircleGeometry(.17, 16), new THREE.MeshBasicMaterial({ color: HDR(2, 1.8, 1.3) })); lens.position.set(x, 4.58, -2.12); lens.rotation.x = Math.PI / 2 + .5; lens.userData.noShadow = true; g.add(lens);
  }
  const L = new THREE.Group();
  L.add(new THREE.HemisphereLight('#c8d0ff', '#6a5a9a', 1.9));
  const key = new THREE.SpotLight('#ffe6c0', 34, 16, .7, .5, 1.4); key.position.set(3, 6, 4); key.target.position.set(0, 1, -1.5);
  key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -.0008; key.shadow.radius = 4; L.add(key); L.add(key.target);
  for (const [x, col] of [[ST.host.x, '#ffd0f0'], [ST.me.x, '#d0f0ff']]) { const s = new THREE.SpotLight(col, 22, 9, .45, .6, 1.4); s.position.set(x, 4.6, -1.8); s.target.position.set(x, 1, ST.me.z); L.add(s); L.add(s.target); }
  const scr = new THREE.PointLight('#8ab0ff', 6, 7, 1.6); scr.position.set(0, 2.5, -3.2); L.add(scr);
  L.position.x = OX.studyo; scene.add(L); sets.studyo = { g, L }; dyn.stKey = V(OX.studyo + 3, 6, 4);
  shadows(g);
}

// ---------------------------------------------------------------- LAB (x = 100)
const LB = { brain: { x: 0, z: -1.1 }, mr: { x: -2.9, z: -2.0 }, tank: { x: 2.9, z: -1.9 } };
function brainTex(col) {
  const c = document.createElement('canvas'); c.width = 512; c.height = 256; const g = c.getContext('2d');
  g.fillStyle = col; g.fillRect(0, 0, 512, 256); g.strokeStyle = 'rgba(140,40,80,.55)'; g.lineWidth = 7; g.lineCap = 'round';
  const R = rng(11); for (let k = 0; k < 40; k++) { const x = R() * 512, y = R() * 256; g.beginPath(); g.moveTo(x, y); for (let j = 1; j < 5; j++) g.quadraticCurveTo(x + j * 18 - 9, y + (j % 2 ? -14 : 14), x + j * 18, y + (R() - .5) * 12); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
function drawMonitor(c, w, h, mode, a, ph) {
  c.fillStyle = '#10203a'; c.fillRect(0, 0, w, h); c.strokeStyle = '#3fb8a8'; c.lineWidth = 6; c.strokeRect(8, 8, w - 16, h - 16);
  const M = Math.round(mode), cx = w / 2, cy = h / 2;
  if (M === 0) { brainAt(c, cx, cy + h * .05, h * .3, a); inkText(c, a >= .99 ? 'GÜN BOYU: HEPSİ' : 'TARAMA', cx, h * .12, h * .08, '#bfe8ff', { stroke: null }); }
  else if (M === 1) { halvesAt(c, cx, cy + h * .08, h * .32, 0); }
  else if (M === 2) { // a grid of 1,011 people (dots) filling in
    const n = Math.round(a * 1011), cols = 46; for (let k = 0; k < n; k++) { c.fillStyle = k % 7 ? '#7fd0ff' : YEL; c.fillRect(w * .1 + (k % cols) * w * .0175, h * .2 + Math.floor(k / cols) * h * .032, w * .012, h * .022); }
    inkText(c, `${n} KİŞİ`, cx, h * .1, h * .08, '#ffffff', { stroke: null }); }
  else if (M === 3) { // flashing drink brand (Karremans)
    const on = (ph % 1) < .08; c.fillStyle = '#ffffff'; c.globalAlpha = .9; inkText(c, 'KELİME BUL', cx, h * .2, h * .08, '#bfe8ff', { stroke: null }); c.globalAlpha = 1;
    if (on) { c.fillStyle = YEL; c.fillRect(w * .25, h * .38, w * .5, h * .24); inkText(c, 'İÇECEK', cx, cy, h * .12, RED, { stroke: null }); }
    else inkText(c, 'X B Q T R', cx, cy, h * .1, '#ffffff', { stroke: null }); }
  else if (M === 4) { // Hänig: small differences around the tongue edge
    inkText(c, '1901: DİLİN KENARI', cx, h * .12, h * .07, '#bfe8ff', { stroke: null });
    [[.86, YEL], [.92, BLUE], [.88, GREEN], [.95, '#8a4ab0']].forEach(([v, col], k) => { const x = w * (.2 + k * .2), bh = h * .55 * v; c.fillStyle = col; c.fillRect(x - w * .06, h * .85 - bh, w * .12, bh); });
    inkText(c, 'FARKLAR KÜÇÜK', cx, h * .93, h * .06, '#ffffff', { stroke: null }); }
  else if (M === 5) { tongueAt(c, cx, cy + h * .06, h * .32, 0, 0); inkText(c, '1942 ÇİZİMİ', cx, h * .1, h * .07, '#bfe8ff', { stroke: null }); }
  else if (M === 6) { clockAt(c, cx, cy + h * .04, h * .32, a); inkText(c, 'YEM SAATİ', cx, h * .1, h * .07, '#bfe8ff', { stroke: null }); }
  else if (M === 7) { inkText(c, 'BİLİM', cx, cy, h * .14, '#3fb8a8', { stroke: null }); }
}
function buildLab(scene) {
  const g = new THREE.Group(); g.position.x = OX.lab; scene.add(g);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(12, 9), painted(tileTex({ a: '#cfdcee', b: '#eaf0f8', ink: '#b6c4da', rep: [12, 9] }))); fl.rotation.x = -Math.PI / 2; g.add(fl);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(12, 3.6), painted(stoneTex({ base: '#b4dcd8', seam: '#9ccac6', bw: 64, bh: 64, rep: [9, 2.7] }))); wall.position.set(0, 1.8, -3.2); g.add(wall);
  const band = new THREE.Mesh(new THREE.BoxGeometry(12, .26, .04), painted(tileTex({ a: '#3f86d6', b: '#f2ead8', rep: [36, 1] }))); band.position.set(0, .95, -3.16); g.add(band);
  // wall monitor
  box(g, 2.75, 1.65, .1, flat('#2a2a3a'), 0, 2.15, -3.12);
  dyn.monitor = dynSign(g, 2.6, 1.5, drawMonitor, [0, 2.15, -3.06], { pw: 900, steps: 20, glowK: .8 });
  // table + brain model
  const wood = painted(woodTex({ base: '#b88a5a' }));
  box(g, 1.6, .06, .9, wood, LB.brain.x, .8, LB.brain.z); for (const [x, z] of [[-.72, -.38], [.72, -.38], [-.72, .38], [.72, .38]]) box(g, .05, .8, .05, wood, x, .4, LB.brain.z + z);
  cyl(g, .14, .18, .1, flat('#5a5a6a'), LB.brain.x, .88, LB.brain.z, 18);
  dyn.hemi = [-1, 1].map(s => { const m = new THREE.Mesh(new THREE.SphereGeometry(.2, 32, 22), new THREE.MeshLambertMaterial({ map: brainTex('#f4a8bc'), color: '#ffffff', emissive: '#ffd860', emissiveIntensity: 0 }));
    m.scale.set(.62, .85, 1.3); m.position.set(LB.brain.x + s * .13, 1.12, LB.brain.z); g.add(m); return m; });
  // MR scanner (left)
  const mr = new THREE.Mesh(new THREE.TorusGeometry(.78, .34, 18, 44), flat('#f2f5fa')); mr.position.set(LB.mr.x, 1.12, LB.mr.z); g.add(mr);
  box(g, 2.3, .5, .8, flat('#e6ebf4'), LB.mr.x, .25, LB.mr.z); box(g, .5, 1.0, .9, flat('#e6ebf4'), LB.mr.x, .5, LB.mr.z - .1);
  const mrb = new THREE.Mesh(new THREE.TorusGeometry(.8, .05, 8, 44), flat(BLUE)); mrb.position.set(LB.mr.x, 1.12, LB.mr.z + .33); g.add(mrb);
  box(g, .6, .12, 2.0, flat('#c9d2e2'), LB.mr.x, .62, LB.mr.z + 1.1);
  // aquarium (right) with a lever and three goldfish
  const T = LB.tank;
  box(g, 1.6, .9, .7, painted(woodTex({ base: '#8f6444' })), T.x, .45, T.z);
  const glass = new THREE.MeshLambertMaterial({ color: '#cfefff', transparent: true, opacity: .22, depthWrite: false });
  const gl = box(g, 1.45, .75, .6, glass, T.x, .9 + .375, T.z); gl.userData.noShadow = true;
  const water = box(g, 1.4, .62, .56, new THREE.MeshLambertMaterial({ color: '#5ab8e8', transparent: true, opacity: .35, depthWrite: false }), T.x, .9 + .31, T.z); water.userData.noShadow = true;
  box(g, 1.4, .04, .56, flat('#e0c890'), T.x, .92, T.z);
  for (const [dx, h] of [[-.5, .25], [-.42, .18], [.45, .3]]) { const p = cyl(g, .02, .03, h, flat('#4a9a5a'), T.x + dx, .94 + h / 2, T.z - .15, 6); p.userData.noShadow = true; }
  dyn.fish = []; for (let k = 0; k < 3; k++) { const f = new THREE.Group(); const body = ball(f, .085, flat(k === 1 ? '#ffb04a' : ORANGE), 0, 0, 0, 1.4, .9, .6); body.userData.noShadow = true;
    const tail = new THREE.Mesh(new THREE.ConeGeometry(.05, .08, 4), flat(ORANGE)); tail.rotation.z = Math.PI / 2; tail.position.x = .14; tail.scale.setScalar(1.4); f.add(tail); g.add(f); dyn.fish.push(f); }
  dyn.lever = new THREE.Group(); dyn.lever.position.set(T.x - .3, 1.05, T.z + .05); g.add(dyn.lever);
  const arm = box(dyn.lever, .03, .25, .03, flat(RED), 0, .1, 0); arm.userData.noShadow = true; ball(dyn.lever, .03, flat(RED), 0, .23, 0);
  box(g, .1, .14, .1, flat('#5a5a6a'), T.x + .4, 1.72, T.z);                 // the feeder
  const L = new THREE.Group();
  L.add(new THREE.HemisphereLight('#e4ecff', '#8a9ab8', 2.0));
  const key = new THREE.DirectionalLight('#fff0d8', 2.2); key.position.set(-3, 6, 5); key.target.position.set(0, 0, -1.5);
  key.castShadow = true; key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -6, right: 6, top: 5, bottom: -4, near: .5, far: 20 }); key.shadow.bias = -.0008; key.shadow.normalBias = .03; key.shadow.radius = 3;
  L.add(key); L.add(key.target);
  const lamp = new THREE.PointLight('#ffe2b8', 4, 6, 1.5); lamp.position.set(0, 2.9, -.6); L.add(lamp);
  const mon = new THREE.PointLight('#7fd0ff', 3, 5, 1.6); mon.position.set(0, 2.1, -2.4); L.add(mon);
  L.position.x = OX.lab; scene.add(L); sets.lab = { g, L }; dyn.labKey = V(OX.lab - 3, 6, 5);
  shadows(g);
  // ceiling lamp (visible light source)
  const shade = new THREE.Mesh(new THREE.ConeGeometry(.3, .24, 24, 1, true), flat('#3a7a6a', { side: THREE.DoubleSide })); shade.position.set(OX.lab, 3.05, -.6); scene.add(shade); sets.lab.shade = shade;
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(.06, 12, 10), new THREE.MeshBasicMaterial({ color: HDR(2, 1.7, 1.1) })); bulb.position.set(OX.lab, 2.96, -.6); scene.add(bulb); sets.lab.bulb = bulb;
}

// ---------------------------------------------------------------- SİNEMA (x = 200)
const SN = { rowZ: .2, rail: -.35 };
function drawFilm(c, w, h, flash, ph) {
  const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#8fd0ff'); g.addColorStop(1, '#ffe6b0'); c.fillStyle = g; c.fillRect(0, 0, w, h);
  c.fillStyle = '#ffd24a'; c.beginPath(); c.arc(w * .8, h * .25, h * .1, 0, 6.29); c.fill();
  c.fillStyle = '#6ab86a'; c.beginPath(); c.moveTo(0, h * .75); c.quadraticCurveTo(w * .3, h * .5, w * .55, h * .72); c.quadraticCurveTo(w * .8, h * .55, w, h * .7); c.lineTo(w, h); c.lineTo(0, h); c.fill();
  // two picnic figures (the film)
  personAt(c, w * .35 + Math.sin(ph * 2) * w * .01, h * .68, h * .09, RED); personAt(c, w * .48, h * .7, h * .085, BLUE);
  c.fillStyle = '#f6f2ea'; c.fillRect(w * .38, h * .8, w * .1, h * .03);
  if (flash > 0) { c.fillStyle = 'rgba(0,0,0,.55)'; c.fillRect(0, 0, w, h); inkText(c, flash > 1.5 ? 'KOLA İÇ' : 'PATLAMIŞ MISIR YE', w / 2, h / 2, h * .16, YEL, { maxW: w * .9 }); }
}
function buildSinema(scene) {
  const g = new THREE.Group(); g.position.x = OX.sinema; scene.add(g);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(14, 12), painted(carpetLike())); fl.rotation.x = -Math.PI / 2; fl.position.z = 0; g.add(fl);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(14, 5.5), painted(stoneTex({ base: '#4a3a7a', seam: '#3e3068', bw: 96, bh: 96, rep: [10, 4] }))); wall.position.set(0, 2.75, -4.8); g.add(wall);
  const back = new THREE.Mesh(new THREE.PlaneGeometry(14, 5.5), painted(stoneTex({ base: '#3e3270', seam: '#342a60', bw: 96, bh: 96, rep: [10, 4] }))); back.position.set(0, 2.75, 5.5); back.rotation.y = Math.PI; g.add(back);
  for (const s of [-1, 1]) { const sw = new THREE.Mesh(new THREE.PlaneGeometry(11, 5.5), flat('#423474')); sw.position.set(s * 6.5, 2.75, .3); sw.rotation.y = -s * Math.PI / 2; g.add(sw);
    for (let z = -3.5; z <= 4; z += 2.5) { const l = box(g, .1, .3, .2, new THREE.MeshBasicMaterial({ color: HDR(1.6, 1.0, .5) }), s * 6.42, 2.4, z); l.userData.noShadow = true; } }
  // curtains + screen
  for (const s of [-1, 1]) { const cu = box(g, 1.0, 4.2, .12, flat('#b8323a'), s * 3.6, 2.4, -4.65); cu.userData.noShadow = true; }
  box(g, 6.3, 3.3, .08, flat('#1a1a24'), 0, 2.7, -4.72);
  dyn.film = dynSign(g, 6.0, 3.0, drawFilm, [0, 2.7, -4.66], { pw: 1000, steps: 10, glowK: 1.0 });
  // rows of seats: front row faces the screen (z = rowZ), two rows behind
  const seatM = flat('#c83a44'), armM = flat('#3a2a3a');
  for (const [rz, ry] of [[SN.rowZ + .45, 0], [SN.rowZ + 1.55, .2], [SN.rowZ + 2.65, .4]]) {
    if (ry) box(g, 12, ry, 1.1, flat('#3a2e5e'), 0, ry / 2, rz - .1);
    for (let x = -4.5; x <= 4.5; x += .75) { box(g, .62, .45, .55, seatM, x, ry + .225, rz); box(g, .62, .7, .12, seatM, x, ry + .6, rz + .3); box(g, .08, .62, .5, armM, x + .37, ry + .31, rz); }
  }
  // front rail in front of the first row (hides the sunk lower bodies of the audience)
  box(g, 10, .85, .1, flat('#2a2040'), 0, .425, SN.rail); box(g, 10, .06, .2, flat('#e0b050'), 0, .88, SN.rail);
  const L = new THREE.Group();
  L.add(new THREE.HemisphereLight('#9aa0e8', '#4a3a5a', 1.9));
  const scr = new THREE.SpotLight('#cfe0ff', 26, 12, .9, .7, 1.2); scr.position.set(0, 2.8, -4.3); scr.target.position.set(0, 1.2, 1.0); scr.castShadow = true; scr.shadow.mapSize.set(2048, 2048); scr.shadow.bias = -.001; scr.shadow.radius = 4;
  L.add(scr); L.add(scr.target);
  const warm = new THREE.PointLight('#ffb070', 3, 6, 1.5); warm.position.set(-3, 2.5, 2); L.add(warm);
  L.position.x = OX.sinema; scene.add(L); sets.sinema = { g, L }; dyn.snKey = V(OX.sinema, 2.8, -4.3);
  shadows(g);
  beam(scene, [OX.sinema, 3.9, 5.3], [OX.sinema, 2.7, -4.6], { r0: .15, r1: 2.4, color: '#bcd0ff', strength: .12 });
}
function carpetLike() {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); g.fillStyle = '#5a2a4a'; g.fillRect(0, 0, 256, 256);
  g.fillStyle = '#6a3a5a'; for (let k = 0; k < 40; k++) { const R = rng(k + 40); g.beginPath(); g.arc(R() * 256, R() * 256, 6 + R() * 8, 0, 6.29); g.fill(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(10, 8); return t;
}

// ---------------------------------------------------------------- PARTİ (x = 300)
const PT = { table: { x: 0, z: -1.3 } };
function buildParti(scene) {
  const g = new THREE.Group(); g.position.x = OX.parti; scene.add(g);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(12, 9), painted(woodTex({ base: '#c89a68', rep: [6, 4.5] }))); fl.rotation.x = -Math.PI / 2; g.add(fl);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(12, 3.4), painted(stoneTex({ base: '#c4d4f2', seam: '#adc0e6', bw: 64, bh: 64, rep: [9, 2.6] }))); wall.position.set(0, 1.7, -3.0); g.add(wall);
  const band = new THREE.Mesh(new THREE.BoxGeometry(12, .3, .04), painted(tileTex({ a: '#e2463f', b: '#f6f2ea', rep: [36, 1] }))); band.position.set(0, .9, -2.96); g.add(band);
  // window with daylight
  const pane = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 1.2), new THREE.MeshBasicMaterial({ color: HDR(1.6, 1.5, 1.2) })); pane.position.set(3.2, 1.9, -2.98); g.add(pane);
  for (const [w, h, x, y] of [[1.56, .09, 3.2, 2.52], [1.56, .09, 3.2, 1.28], [.09, 1.3, 2.47, 1.9], [.09, 1.3, 3.93, 1.9], [.05, 1.2, 3.2, 1.9]]) box(g, w, h, .12, flat('#f6f2ea'), x, y, -2.94);
  // bunting
  for (let k = 0; k < 18; k++) { const x = -4 + k * .47, y = 2.75 - Math.sin(k / 17 * Math.PI) * .35;
    const tri = new THREE.Mesh(new THREE.ConeGeometry(.15, .3, 3), flat([RED, YEL, BLUE, GREEN, PINK][k % 5])); tri.rotation.z = Math.PI; tri.position.set(x, y - .1, -2.9); tri.scale.z = .2; tri.userData.noShadow = true; g.add(tri); }
  sign(g, 2.6, .5, (c, w, h) => { inkText(c, 'İYİ Kİ DOĞDUN!', w / 2, h / 2, h * .62, YEL, { maxW: w * .95 }); }, [-1.4, 2.25, -2.92], { pw: 768 });
  // balloons
  dyn.balloons = [];
  for (const [x, z, col] of [[-3.6, -2.4, RED], [-3.2, -2.6, YEL], [-3.85, -2.7, BLUE], [2.2, -2.5, GREEN], [1.9, -2.7, PINK]]) {
    const b = ball(g, .2, flat(col), x, 2.4, z, 1, 1.15, 1); dyn.balloons.push(b); const s = cyl(g, .004, .004, 1.5, flat('#ffffff'), x, 1.55, z, 4); s.userData.noShadow = true; }
  // the table with the cake and the taste plates
  const T = PT.table, wood = painted(woodTex({ base: '#9a6a44' }));
  box(g, 2.4, .06, 1.0, flat('#f6f2ea'), T.x, .76, T.z); for (const [x, z] of [[-1.1, -.42], [1.1, -.42], [-1.1, .42], [1.1, .42]]) box(g, .06, .76, .06, wood, T.x + x, .38, T.z + z);
  const C = new THREE.Group(); C.position.set(T.x - .35, .79, T.z); g.add(C);
  cyl(C, .32, .32, .22, flat('#f6c4d4'), 0, .11, 0, 32); cyl(C, .22, .22, .18, flat('#fbe6ee'), 0, .31, 0, 32); cyl(C, .34, .34, .02, flat('#ffffff'), 0, .005, 0, 32);
  for (const dx of [-.1, 0, .1]) { cyl(C, .012, .012, .12, flat([BLUE, YEL, GREEN][Math.round(dx * 10) + 1]), dx, .46, 0, 6); const fl2 = ball(C, .02, new THREE.MeshBasicMaterial({ color: HDR(2.2, 1.4, .5) }), dx, .54, 0, 1, 1.5, 1); fl2.userData.noShadow = true; }
  // taste plates: lemon, salt, sugar, coffee (S5)
  dyn.taste = new THREE.Group(); dyn.taste.position.set(T.x + .55, .79, T.z + .05); g.add(dyn.taste);
  ball(dyn.taste, .07, flat('#f6e04a'), -.3, .06, 0, 1.2, 1, 1); cyl(dyn.taste, .035, .04, .12, flat('#ffffff'), -.08, .06, 0, 12); cyl(dyn.taste, .02, .02, .02, flat('#c0c0c8'), -.08, .13, 0, 12);
  box(dyn.taste, .05, .05, .05, flat('#ffffff'), .12, .025, .02); box(dyn.taste, .05, .05, .05, flat('#ffffff'), .17, .025, -.03);
  cyl(dyn.taste, .05, .04, .08, flat('#f6f2ea'), .36, .04, 0, 14); cyl(dyn.taste, .045, .045, .01, flat('#4a2a1a'), .36, .081, 0, 14);
  // juice cups
  for (const [dx, col] of [[.9, ORANGE], [-.95, '#e0405a']]) cyl(g, .04, .035, .12, flat(col), T.x + dx, .85, T.z + .25, 12);
  const L = new THREE.Group();
  L.add(new THREE.HemisphereLight('#e0e8ff', '#a090b8', 2.4));
  const sun = new THREE.DirectionalLight('#ffd8a0', 3.0); sun.position.set(5, 5, -5); sun.target.position.set(0, 0, -1);
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -6, right: 6, top: 5, bottom: -4, near: .5, far: 20 }); sun.shadow.bias = -.0008; sun.shadow.normalBias = .03; sun.shadow.radius = 3;
  L.add(sun); L.add(sun.target);
  const fill = new THREE.PointLight('#ffc888', 5, 8, 1.4); fill.position.set(-.5, 2.6, 1.2); L.add(fill);
  L.position.x = OX.parti; scene.add(L); sets.parti = { g, L }; dyn.ptSun = V(OX.parti + 5, 5, -5);
  shadows(g);
  glow(scene, [OX.parti + T.x - .35, 1.33, T.z], '#ffb060', .5, .5);
}

// ---------------------------------------------------------------- CAST
export const LOOK = {
  kahraman: { hair: '#3a2a24', cloth: '#2d7466', collar: true, buttons: '#e0b050', height: 1.7 },
  sunucu: { mustache: '#2a1c18', hair: '#2a2024', cloth: '#7a3ab0', trim: '#f2c23a', buttons: '#f2c23a', height: 1.82, headW: 296, headH: 266, bodyW: 230 },
  denek1: { hair: '#6a3a24', cloth: '#e0873a', pattern: 'stripes', height: 1.62 },
  denek2: { hair: '#2a2024', cloth: '#6a3a7a', buttons: '#e0b050', height: 1.68, headW: 258, headH: 242 },
  denek3: { beard: '#5a3a2a', beardLen: .5, hair: '#5a3a2a', cloth: '#3f86d6', pocket: true, height: 1.76 },
  anne1: { hair: '#6a3a24', cloth: '#d8488a', height: 1.66, headW: 268 },
  anne2: { hair: '#2a2024', cloth: '#3f86d6', pattern: 'stripes', height: 1.64 },
  cocuk1: { hair: '#3a2a24', cloth: '#f2c23a', height: 1.08, headW: 262, headH: 246 },
  cocuk2: { hair: '#5a3a2a', cloth: '#4ac86a', pattern: 'hstripes', stripe: '#2a6a3a', height: 1.02, headW: 258, headH: 244 },
  cocuk3: { hair: '#2a2024', cloth: '#e2463f', height: 1.12, headW: 256, headH: 242 },
};

// ---------------------------------------------------------------- CAMERA
const SHOTS = {
  studyo: {
    hook: { pos: [1.1, 1.85, .5], look: [1.35, 2.05, -4.0], fov: 50 },
    wide: { pos: [0, 2.5, 7.8], look: [0, 1.7, -2], fov: 50 },
    screen: { pos: [0, 2.3, 1.6], look: [0, 2.45, -4.0], fov: 50 },
    hero: { pos: [3.05, 1.62, .95], look: [2.3, 1.55, -1.45], fov: 40 },
    btn: { pos: [3.1, 2.0, .45], look: [2.3, 1.45, -1.2], fov: 44 },
    host: { pos: [-1.5, 1.68, 1.0], look: [-2.3, 1.6, -1.55], fov: 40 },
    two: { pos: [0, 1.9, 4.2], look: [0, 1.5, -1.6], fov: 46 },
    score: { pos: [3.7, 2.2, -.4], look: [5.2, 2.5, -4.0], fov: 42 },
  },
  lab: {
    wide: { pos: [0, 2.0, 4.8], look: [0, 1.3, -1.5], fov: 52 },
    brain: { pos: [.3, 1.62, 1.35], look: [0, 1.25, -1.3], fov: 42 },
    monitor: { pos: [0, 1.95, .2], look: [0, 2.1, -3.06], fov: 46 },
    mr: { pos: [-1.2, 1.6, 1.6], look: [-2.9, 1.15, -1.8], fov: 44 },
    tank: { pos: [2.55, 1.32, .35], look: [2.9, 1.22, -1.9], fov: 36 },
    people: { pos: [-.2, 1.6, 2.4], look: [0, 1.35, -1.6], fov: 44 },
  },
  sinema: {
    aud: { pos: [0, 1.55, -2.9], look: [0, 1.05, 1.0], fov: 46 },
    hero: { pos: [.55, 1.28, -1.35], look: [0, 1.0, .3], fov: 38 },
    screen: { pos: [0, 1.9, 4.8], look: [0, 2.55, -4.6], fov: 48 },
  },
  parti: {
    wide: { pos: [0, 2.2, 5.6], look: [0, 1.1, -1.4], fov: 50 },
    table: { pos: [.25, 1.45, 1.0], look: [0, .98, -1.3], fov: 40 },
    kids: { pos: [-1.2, 1.25, 2.6], look: [-.6, .85, -.4], fov: 46 },
    moms: { pos: [1.7, 1.6, 1.8], look: [1.2, 1.4, -.9], fov: 42 },
    taste: { pos: [.5, 1.55, .9], look: [.75, 1.05, -1.2], fov: 38 },
  },
};
// [line, set, shot, how ('w' whip, 'g' glide, 'c' cut), opts { w: word index to start on, pos, look, fov, creep, drift }]
const PLAN = [
  [0, 'studyo', 'hook', 'c', { creep: .5, drift: .05 }],
  [1, 'studyo', 'wide'], [2, 'studyo', 'two', 'g'], [3, 'studyo', 'screen', 'w'], [4, 'studyo', 'host', 'w'], [5, 'studyo', 'btn', 'w'], [6, 'studyo', 'hero', 'g'],
  [7, 'parti', 'moms'], [8, 'studyo', 'host'],
  // 1. kart: yüzde 10
  [9, 'studyo', 'host', 'g', { pos: [-1.7, 1.75, .6], look: [-2.3, 1.7, -1.55] }], [9, 'studyo', 'screen', 'w', { w: 5 }], [10, 'studyo', 'btn', 'w'], [11, 'studyo', 'two', 'c'],
  [12, 'lab', 'brain'], [13, 'lab', 'monitor', 'w'], [14, 'lab', 'brain', 'w'], [15, 'lab', 'mr', 'w'], [16, 'lab', 'monitor', 'w'], [17, 'lab', 'wide', 'g'],
  [18, 'lab', 'brain', 'w'], [19, 'lab', 'people', 'w'], [20, 'studyo', 'hero'], [21, 'studyo', 'host', 'w'], [22, 'lab', 'wide'], [23, 'lab', 'brain', 'g'],
  [24, 'studyo', 'screen'], [25, 'studyo', 'two', 'w'], [26, 'lab', 'monitor'], [27, 'studyo', 'hero'], [28, 'studyo', 'wide', 'w'],
  // 2. kart: sol beyin / sağ beyin
  [29, 'studyo', 'host'], [29, 'studyo', 'screen', 'w', { w: 4 }], [31, 'studyo', 'btn', 'w'], [32, 'studyo', 'two', 'c'],
  [33, 'lab', 'wide'], [34, 'lab', 'mr', 'g'], [35, 'lab', 'brain', 'w'], [37, 'lab', 'brain', 'g', { fov: 32 }], [39, 'lab', 'monitor', 'w'],
  [40, 'lab', 'people', 'w'], [41, 'lab', 'monitor', 'w'], [43, 'lab', 'brain', 'w'], [44, 'lab', 'people', 'w'], [45, 'studyo', 'hero'], [46, 'studyo', 'hero', 'g', { pos: [2.85, 1.8, .7], look: [2.25, 1.85, -1.45] }], [48, 'sinema', 'screen'],
  // 3. kart: gizli yazı
  [49, 'studyo', 'host'], [49, 'studyo', 'screen', 'w', { w: 2 }], [50, 'sinema', 'aud'], [51, 'sinema', 'screen', 'w'], [53, 'sinema', 'screen', 'g', { fov: 34 }], [54, 'sinema', 'aud', 'w'],
  [55, 'sinema', 'hero', 'w'], [56, 'sinema', 'aud', 'g'], [57, 'studyo', 'host'], [58, 'sinema', 'screen'], [59, 'studyo', 'two'], [60, 'studyo', 'btn', 'w'], [61, 'studyo', 'two', 'c'],
  [62, 'lab', 'people'], [63, 'lab', 'monitor', 'w'], [64, 'lab', 'people', 'w'], [65, 'sinema', 'hero'], [66, 'lab', 'monitor'], [67, 'sinema', 'aud'], [68, 'parti', 'wide'],
  // 4. kart: şeker
  [69, 'studyo', 'host'], [69, 'studyo', 'screen', 'w', { w: 3 }], [70, 'parti', 'wide'], [71, 'parti', 'moms', 'w'], [72, 'studyo', 'btn'], [73, 'studyo', 'two', 'c'],
  [74, 'lab', 'monitor'], [75, 'parti', 'table'], [76, 'parti', 'kids', 'w'], [77, 'lab', 'monitor'], [78, 'parti', 'kids'], [79, 'parti', 'wide', 'g'],
  [80, 'studyo', 'host'], [81, 'parti', 'kids'], [82, 'parti', 'table', 'w'], [83, 'parti', 'moms', 'w'], [84, 'parti', 'moms', 'g', { pos: [1.2, 1.5, 1.4], look: [.9, 1.3, -.9] }], [85, 'parti', 'kids', 'w'],
  [86, 'parti', 'moms', 'w'], [87, 'parti', 'wide', 'w'], [88, 'studyo', 'hero'], [89, 'studyo', 'wide', 'w'],
  // 5. kart: dil haritası
  [90, 'studyo', 'host'], [90, 'studyo', 'screen', 'w', { w: 2 }], [92, 'studyo', 'btn', 'w'], [93, 'studyo', 'two', 'c'],
  [94, 'lab', 'wide'], [95, 'lab', 'monitor', 'g'], [97, 'lab', 'monitor', 'g', { fov: 38 }], [99, 'studyo', 'screen'], [100, 'parti', 'taste'], [101, 'parti', 'table', 'g'], [102, 'studyo', 'hero'], [103, 'lab', 'tank'],
  // 6. kart: japon balığı
  [104, 'studyo', 'host'], [104, 'studyo', 'screen', 'w', { w: 2 }], [105, 'lab', 'tank'], [106, 'studyo', 'btn'], [107, 'studyo', 'two', 'c'],
  [108, 'lab', 'tank'], [109, 'lab', 'monitor', 'w'], [110, 'lab', 'tank', 'w', { fov: 30 }], [111, 'lab', 'people', 'w'], [112, 'lab', 'tank', 'w'], [114, 'studyo', 'hero'],
  // kapanış
  [115, 'studyo', 'score'], [116, 'studyo', 'host', 'w'], [117, 'studyo', 'hero', 'w'], [118, 'studyo', 'two', 'g'], [119, 'studyo', 'wide', 'g'],
  [120, 'studyo', 'screen', 'w'], [121, 'lab', 'brain'], [121, 'parti', 'taste', 'w', { w: 4 }], [121, 'sinema', 'screen', 'w', { w: 9 }], [122, 'studyo', 'two'], [123, 'studyo', 'hero', 'w'],
  [124, 'studyo', 'hero', 'g', { pos: [2.75, 1.85, .7], look: [2.25, 1.9, -1.45] }], [125, 'studyo', 'two', 'w'], [126, 'studyo', 'wide', 'g'],
];
let SETAT = [];
const planT = ([i, , , , o = {}]) => o.w != null ? WI(i, o.w) : LS(i);
function cameraPath() {
  const keys = []; let prevSet = null;
  for (let n = 0; n < PLAN.length; n++) {
    const [i, set, shot, how, o = {}] = PLAN[n];
    const base = SHOTS[set][shot], ox = OX[set];
    const pos = (o.pos || base.pos).slice(), look = (o.look || base.look).slice(); pos[0] += ox; look[0] += ox;
    const t0 = n === 0 ? 0 : Math.max(0, planT(PLAN[n]) - .2);
    const mv = how || (set === prevSet ? 'g' : 'w');
    const nxt = PLAN[n + 1], hold = nxt ? planT(nxt) - planT(PLAN[n]) : 4;
    const k = { t: t0, pos, look, fov: o.fov || base.fov, creep: o.creep ?? Math.min(.12, 6 / Math.max(1, hold * FPS) * 1.2), drift: o.drift ?? .05 };
    if (n) { k.move = mv === 'c' ? 'cut' : mv === 'w' ? 'whip' : 'glide'; k.dur = mv === 'w' ? .32 : mv === 'g' ? .9 : 0; if (mv === 'g') k.t = t0 + .45; }
    keys.push(k); SETAT.push([k.t - (k.dur || 0) / 2, set]); prevSet = set;
  }
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(WI(0, 3) + .02, .6);
  for (const i of ZIL) cp.kick(WF(i, 'efsane') + .03, .55);
  cp.kick(WF(116, 'sıfır') + .03, .6);
  return cp;
}

// ---------------------------------------------------------------- SETUP
export async function setup(ctx) {
  WORDS = ctx.words;
  const lines = await (await fetch(`/stories/${NAME}/voice/script.txt`)).text();
  let k = 0; for (const l of lines.split('\n').map(s => s.trim()).filter(Boolean)) { const n = l.split(/\s+/).length; LF.push(k); LN.push(n); k += n; }
  if (k !== WORDS.length) throw new Error(`script ${k} kelime, words.json ${WORDS.length}`);
  DUR = Math.ceil((LE(LN.length - 1) + 1.2) * FPS) / FPS;
  await kapakFontlari();
  const { scene } = ctx;
  scene.background = new THREE.Color('#1e2456');
  buildStudyo(scene); buildLab(scene); buildSinema(scene); buildParti(scene);
  for (const [n, l] of Object.entries(LOOK)) cast[n] = new Toon(l, scene);
  dyn.bubble = dynCard(scene, 1.0, .8, drawBubble, { pw: 700, steps: 20 });
  dyn.dots = [.045, .07].map(r => card(scene, r * 2, r * 2, (c, w) => { c.fillStyle = CREAM; c.strokeStyle = PLUM; c.lineWidth = 16; c.beginPath(); c.arc(w / 2, w / 2, w * .42, 0, 6.29); c.fill(); c.stroke(); }, { pw: 128 }));
  // popcorn bucket and cola cup (3D, held by the hero in the cinema)
  dyn.pop = (() => { const g = new THREE.Group(); const b = new THREE.Mesh(new THREE.CylinderGeometry(.1, .075, .2, 16), new THREE.MeshLambertMaterial({ map: stripeTex() })); b.position.y = -.08; g.add(b);
    for (let k = 0; k < 9; k++) { const R = rng(k + 70); const p = new THREE.Mesh(new THREE.SphereGeometry(.03, 8, 6), flat('#fff4d0')); p.position.set((R() - .5) * .14, .03 + R() * .04, (R() - .5) * .1); g.add(p); }
    g.visible = false; scene.add(g); return g; })();
  PF = new Parcaciklar(scene);
  PF.ekle('parilti', { t: LS(115) + .3, pos: [OX.studyo + 5.2, 2.6, -3.6], olcek: .8, sure: 2.0 });
  PF.ekle('kivilcim', { t: WF(123, 'ölçtü') + .05, pos: [OX.studyo + ST.me.x - .35, 2.05, ST.me.z + .2], olcek: .8 });
  dyn.cam = cameraPath();
  dyn.hookEnd = LE(0) + .05;
  // sound cues
  const cue = (t, type, extra = {}) => CUES.push({ t: +t.toFixed(3), type, ...extra });
  cue(0, 'rise', { dur: .3 }); cue(WI(0, 3), 'boom');
  PLAN.forEach((p, n) => { if (n && p[3] !== 'g' && p[3] !== 'c') cue(planT(p) - .25, 'whoosh'); });
  for (const i of PRESS) cue(pressT(i), 'lock');
  for (const i of ZIL) { cue(WF(i, 'efsane'), 'boom'); cue(WF(i, 'efsane') + .05, 'shimmer'); }
  for (const i of CARD) cue(LS(i) - 1.3, 'pen');
  for (const i of [26, 46, 67, 88, 102, 114]) cue(LS(i), 'rise', { dur: .4 });
  cue(WF(116, 'sıfır'), 'boom'); cue(LS(115) + .3, 'shimmer'); cue(WF(123, 'ölçtü'), 'shimmer');
}
function stripeTex() {
  const c = document.createElement('canvas'); c.width = 256; c.height = 64; const g = c.getContext('2d');
  for (let k = 0; k < 8; k++) { g.fillStyle = k % 2 ? '#ffffff' : RED; g.fillRect(k * 32, 0, 32, 64); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

// ---------------------------------------------------------------- PER FRAME
const vis = (s, on) => { sets[s].g.visible = on; sets[s].L.visible = on; if (sets[s].shade) { sets[s].shade.visible = on; sets[s].bulb.visible = on; } };
function popCard(m, at, t, pos, base = 1, wob = true) {
  const k = t - at; m.visible = k >= 0; if (!m.visible) return 0;
  const s = .15 + .85 * backOut(Math.min(1, k / .2)); m.scale.setScalar(base * s); m.position.copy(pos);
  if (wob) m.rotation.z = Math.sin(k * 30) * .2 * Math.exp(-k * 7) + Math.sin(k * 2.2) * .03;
  return s;
}
const bl = (t, seed, ...swaps) => blinkAt(t, seed, swaps, FPS);
const pressT = i => WF(i, 'gerçek');
const qStart = i => { for (let k = 0; k < LN[i]; k++) if (WORDS[LF[i] + k].word.startsWith('"')) return WORDS[LF[i] + k].start; return LS(i); };
const zilT = i => WF(i, 'efsane');
const anyIn = (t, list) => list.some(i => inL(t, i));
// which section visual the studio screen shows (mode for drawScreen)
const SECVIS = [0, 1, 2, 3, 4, 5, 6];
function screenState(t) {
  const s = secOf(t);
  if (t < LS(1) - .1) return [1, .1 + .1 * Math.abs(Math.sin(t * 4)), -1];
  if (s === 0) return [0, 0, 0];
  if (s === 7) return inL(t, 115, 117) ? [8, 0, 0] : [0, 0, 0];
  const zi = ZIL[s - 1], z0 = zilT(zi);
  if (t < z0) { if (s === 3) return [3, inL(t, 49) && t > WI(49, 4) ? 1 : 0, 0]; return [SECVIS[s], s === 1 ? .1 : 0, s === 1 ? t : 0]; }
  if (t < LS(zi + 1) + .5) return [7, clamp01((t - z0) / .3), SECVIS[s]];
  if (s === 1) return [1, t > LS(16) ? 1 : .1, 0];
  if (s === 2) return [2, 1, 0];
  if (s === 5) return [5, 1, inL(t, 100, 103) ? 1 : 0];
  return [SECVIS[s], s === 3 ? 0 : 1, 0];
}
function monitorState(t) {
  const s = secOf(t);
  if (s === 1) { if (inL(t, 13, 14)) return [0, .1, 0]; if (inL(t, 16, 17)) return [0, clamp01((t - LS(16)) / 2.5) * .9 + .1, 0]; if (inL(t, 26, 27)) return [0, 1, 0]; return [0, .1, 0]; }
  if (s === 2) { if (inL(t, 41, 42)) return [2, clamp01((t - LS(41)) / 3), 0]; if (t > LS(41)) return [2, 1, 0]; return [1, 0, 0]; }
  if (s === 3) return [3, 0, t * 2.2];
  if (s === 4) return [7, 0, 0];
  if (s === 5) return inL(t, 97, 99) ? [5, 0, 0] : [4, 0, 0];
  if (s === 6) return [6, inL(t, 109) ? clamp01((t - LS(109)) / 1.2) : t > LS(109) ? 1 : 0, 0];
  return [7, 0, 0];
}
function bubbleOf(t) {
  if (inL(t, 9) && t > WI(9, 5)) return [2, 'sunucu'];
  if (inL(t, 71)) return [0, 'anne1'];
  if (inL(t, 83, 85)) return [0, 'anne1'];
  if (inL(t, 105)) return [3, 'kahraman'];
  if (inL(t, 91)) return [5, 'kahraman'];
  if (inL(t, 30)) return [1, 'kahraman'];
  return null;
}
export function frame(t, ctx) {
  const { cam, env } = ctx;
  const cp = dyn.cam.apply(cam, t);
  const set = SETN[Math.max(0, Math.min(3, Math.round(cam.position.x / 100)))];
  for (const s of SETN) vis(s, s === set);
  for (const c of Object.values(cast)) c.hide();
  for (const m of dyn.cards) { m.visible = false; m.quaternion.copy(cam.quaternion); }
  dyn.pop.visible = false;
  const ox = OX[set], RT = V(1, 0, 0).applyQuaternion(cam.quaternion), UP = V(0, 1, 0).applyQuaternion(cam.quaternion);
  const tint = [1, 1, 1], s = secOf(t);
  let focusP = null;
  const H = cast.kahraman;
  const mouthOn = (a, b) => t > a && t < b ? flap(env, t) : 0;
  const bub = bubbleOf(t);
  const drawBub = (who) => {
    if (!bub || bub[1] !== who) return;
    const C = cast[who], head = C.mesh.position.clone().setY(C.mesh.position.y + (LOOK[who].height || 1.7) * .86);
    const at = (r, u) => head.clone().addScaledVector(RT, r).addScaledVector(UP, u);
    let since = 0; for (let i = LN.length - 1; i >= 0; i--) if (t >= LS(i) - .15) { since = LS(i) - .15; break; }
    if (who === 'sunucu') since = WI(9, 5) - .1;
    dyn.bubble.userData.set(bub[0], (t - since) % 10);
    const side = who === 'sunucu' ? -1 : 1;
    dyn.dots.forEach((m, i) => popCard(m, since + i * .08, t, at(side * (.2 + i * .1), .08 + i * .05), 1, false));
    popCard(dyn.bubble, since + .18, t, at(side * .78, .22), 1, false);
  };
  // ================= STUDIO
  if (set === 'studyo') {
    const SU = cast.sunucu;
    SU.show(); SU.place(ox + ST.host.x, .14, ST.host.z, cam, tint);
    const zilNow = ZIL.find(i => inL(t, i)), laugh = zilNow != null && t > zilT(zilNow) - .05 || inL(t, 116), reading = CARD.some(i => inL(t, i));
    const talk = CARD.reduce((m, i) => Math.max(m, mouthOn(qStart(i), LE(i))), 0);
    SU.draw({ expr: laugh ? 'laugh' : reading ? 'smug' : inL(t, 0) ? 'grin' : inL(t, 21) ? 'focused' : 'proud', laughMarks: laugh ? .9 : 0, lid: reading ? .2 : 0, brow: reading ? .4 : 0, look: .5,
      mouth: laugh ? .5 + .5 * Math.abs(Math.sin(t * 12)) : talk, bob: laugh ? -Math.abs(Math.sin(t * 12)) * 10 : 0,
      armR: laugh ? [30, 60] : reading ? [70, 110] : inL(t, 0) ? [110, 20] : [16, 10], armL: laugh ? [150, 20] : [16, 10],
      blink: bl(t, 3, ...ZIL.map(LS)), lit: 1, shade: '#e3def2', rim: { color: '#ffd0f0', a: .35 } });
    SU.castFrom(dyn.stKey);
    if (laugh) focusP = SU.mesh.position.clone().setY(1.6);
    // the contestant
    H.show(); H.place(ox + ST.me.x, .14, ST.me.z, cam, tint);
    let expr = 'neutral', armR = [14, 8], armL = [14, 8], look = -.4, lookY = 0, sweat = 0, lid = 0, brow = 0, bob = 0;
    const pi = PRESS.find(i => inL(t, i));
    if (inL(t, 0)) { expr = 'surprised'; look = -.6; lookY = .4; }
    if (inL(t, 1, 2)) { expr = 'smile'; look = -.3; }
    if (inL(t, 3, 8)) { expr = inL(t, 5, 6) ? 'grin' : 'smile'; look = -.5; }
    if (reading) { expr = 'focused'; look = -.6; }
    if (pi != null) {
      const pt = pressT(pi), k = clamp01((t - pt + .35) / .35);
      expr = pi === 60 ? 'worried' : pi === 72 ? 'angry' : 'grin'; brow = pi === 72 ? -.5 : 0;
      armR = t < pt ? [lerpN(14, 95, k), lerpN(8, 70, k)] : [80, 60];
      lookY = -.4; look = .1; if (pi === 31) { expr = t < WI(31, 3) ? 'focused' : 'smug'; }
    }
    if (zilNow != null) { expr = t > zilT(zilNow) ? 'surprised' : 'grin'; sweat = t > zilT(zilNow) + .2 ? 1 : 0; armR = [14, 8]; look = -.5; lookY = .3; }
    if (anyIn(t, [20, 27, 45, 46, 47, 88, 102, 114])) { expr = inL(t, 46) ? 'worried' : 'focused'; look = -.2; }
    if (inL(t, 30)) { expr = 'focused'; armR = [60, 120]; lookY = -.2; }
    if (inL(t, 115, 116)) { expr = 'worried'; sweat = 1; look = -.6; }
    if (inL(t, 117, 119)) { expr = 'smile'; look = -.4; }
    if (inL(t, 122, 123)) { expr = 'proud'; armR = [150, 30]; look = .2; }
    if (t > LS(124) - .15) { expr = t > LS(125) ? 'grin' : 'smile'; armR = t > LS(125) ? [160 + 20 * Math.sin(t * 10), 10] : [70, 110]; look = 0; }
    H.draw({ expr, look, lookY, lid, brow, sweat, bob, armR, armL, blink: bl(t, 1, ...PRESS.map(LS), ...ZIL.map(LS)), lit: -1, shade: '#e3def2', rim: { color: '#d0f0ff', a: .35 } });
    H.castFrom(dyn.stKey);
    drawBub('kahraman'); drawBub('sunucu');
    // buttons
    for (const [k, b] of Object.entries(dyn.btn)) { let d = 0, glowK = .25;
      if (k === 'g' && pi != null) { const pt = pressT(pi); d = t > pt && t < pt + .4 ? .035 : 0; glowK = t > pt ? 1.2 : .25; }
      if (k === 'e' && zilNow != null) glowK = .6 + .6 * Math.abs(Math.sin(t * 14));
      b.position.y = 1.36 - d; b.material.emissiveIntensity = glowK; }
    dyn.screen.userData.set(...screenState(t), (t * 1.5) % 10);
    dyn.score.userData.set(ZIL.filter(i => t > zilT(i)).length);
  }
  // ================= LAB
  if (set === 'lab') {
    const B = LB.brain;
    // brain model: glows in S1 after the scans, halves tinted in S2
    const full = s === 1 && t > LS(16), half = s === 2 && inL(t, 36, 38);
    dyn.hemi.forEach((m, k) => { m.material.emissiveIntensity = full ? .35 + .1 * Math.sin(t * 4) : inL(t, 12, 14) && k === 0 ? .08 : 0;
      m.material.color.set(half ? (k === 0 ? '#9ac0ff' : '#ffc090') : '#ffffff'); m.material.emissive.set(half ? (k === 0 ? '#3f86d6' : '#f08a3a') : '#ffd860'); if (half) m.material.emissiveIntensity = (inL(t, 37) ? k === 0 : inL(t, 38) ? k === 1 : 1) ? .45 : .05;
      m.position.x = B.x + (k ? 1 : -1) * (.13 + (s === 2 && inL(t, 34, 35) ? .06 * clamp01((t - LS(34)) / 1.5) : 0)); });
    dyn.monitor.userData.set(...monitorState(t));
    // fish: swim, and in S6 one pushes the lever near the feeding hour
    const T = LB.tank, push = s === 6 && inL(t, 110, 111);
    dyn.fish.forEach((f, k) => { const a = t * (.6 + k * .15) + k * 2.1; let x = Math.sin(a) * .5, y = 1.15 + Math.sin(a * 1.7 + k) * .12, z = Math.cos(a) * .16;
      if (push && k === 0) { x = -.24 + Math.sin(t * 6) * .02; y = 1.12; z = .1; }
      f.position.set(T.x + x, y, T.z + z); f.rotation.y = push && k === 0 ? 0 : Math.cos(a) > 0 ? Math.PI : 0; });
    dyn.lever.rotation.z = push ? -.35 + Math.sin(t * 6) * .1 : 0;
    // participants (S2 scans, S3 drinks, S1/S6 observers)
    const D = ['denek1', 'denek2', 'denek3'];
    D.forEach((n, k) => {
      const C = cast[n]; C.show(); C.place(ox + (k - 1) * 1.0, 0, B.z - .85, cam, tint);
      let expr = 'neutral', armR = [14, 8], look = 0, lookY = 0, sweat = 0, mouth = 0;
      if (s === 1) { expr = inL(t, 19) ? 'worried' : 'focused'; look = -k * .3 + .3; lookY = -.3; }
      if (s === 2) { expr = inL(t, 44) ? 'smile' : 'focused'; lookY = inL(t, 40, 42) ? .6 : -.3; }
      if (s === 3) { expr = k === 1 && inL(t, 64) ? 'grin' : 'focused'; sweat = k === 1 && inL(t, 64) ? 1 : 0; lookY = .4; armR = k === 1 && inL(t, 64) ? [90, 60] : armR; }
      if (s >= 4) { expr = inL(t, 111) ? 'surprised' : 'smile'; look = .7; lookY = -.2; }
      C.draw({ expr, look, lookY, armR, sweat, mouth, blink: bl(t, 20 + k), lit: -1, shade: '#e3def2', rim: { color: '#bfe8ff', a: .3 } });
      C.castFrom(dyn.labKey);
    });
    if (s === 1 && inL(t, 18, 19)) focusP = V(ox + B.x, 1.1, B.z);
  }
  // ================= CINEMA (audience faces the screen; shot from the screen)
  if (set === 'sinema') {
    const fl = inL(t, 52, 53) ? ((t * 2.5) % 1 < .12 ? (t > WI(53, 3) ? 2 : 1) : 0) : (inL(t, 121) ? ((t * 2) % 1 < .25 ? 1 : 0) : 0);
    dyn.film.userData.set(fl, t % 10);
    const fromScreen = cam.position.z < 0;
    if (fromScreen) {
      ['denek1', 'kahraman', 'denek2', 'denek3'].forEach((n, k) => {
        const C = cast[n]; C.show(); C.place(ox + (k - 1.5) * .9, -.42, SN.rowZ + .05, cam, tint);
        let expr = 'smile', armR = [14, 8], lookY = .5, mouth = 0, sweat = 0;
        if (n === 'kahraman') { armR = inL(t, 54, 55) ? [60 + 20 * Math.sin(t * 8), 120] : [40, 90]; expr = inL(t, 56) ? 'worried' : inL(t, 55) ? 'surprised' : inL(t, 65) ? 'smug' : 'grin'; mouth = inL(t, 54) ? .3 * Math.abs(Math.sin(t * 9)) : 0; }
        else { expr = inL(t, 56) ? 'worried' : inL(t, 55) ? 'surprised' : inL(t, 67) ? 'focused' : k % 2 ? 'smile' : 'neutral'; sweat = inL(t, 56) && k === 3 ? 1 : 0; }
        C.draw({ expr, look: 0, lookY, armR, mouth, sweat, blink: bl(t, 40 + k), lit: 1, shade: '#d8d0f0', rim: { color: '#cfe0ff', a: .45 } });
        C.castFrom(dyn.snKey);
        if (n === 'kahraman') { const hp = C.hand(1); if (hp) { dyn.pop.visible = true; dyn.pop.position.copy(hp); } }
      });
    }
  }
  // ================= PARTY
  if (set === 'parti') {
    const T = PT.table;
    // kids: run around in S4 intro (70-71, 87), stand by the moms in the experiment (81-86)
    const run = inL(t, 7) || inL(t, 70, 71) || inL(t, 79) || inL(t, 87) || inL(t, 68);
    const crowd = !(s === 5 || inL(t, 121));
    if (crowd) ['cocuk1', 'cocuk2', 'cocuk3'].forEach((n, k) => {
      const C = cast[n]; C.show();
      let x, z, armR = [20, 10], armL = [20, 10], bob = 0, expr = 'grin';
      if (run) { const a = t * (1.6 + k * .2) + k * 2.1; x = Math.sin(a) * 2.2 - .3; z = -.1 + Math.cos(a) * .7; const wb = Math.sin(t * 12 + k); bob = -Math.abs(wb) * 12; armR = [60 + wb * 30, 20]; armL = [60 - wb * 30, 20]; expr = k === 1 ? 'laugh' : 'grin'; }
      else { x = [-1.6, .9, -.6][k]; z = [-.2, -.25, .3][k]; expr = inL(t, 84, 85) && k === 0 ? 'neutral' : 'smile'; }
      C.place(ox + x, 0, z, cam, tint);
      C.draw({ expr, look: .2, lookY: .3, bob, armR, armL, laughMarks: expr === 'laugh' ? .6 : 0, blink: bl(t, 60 + k), lit: 1, shade: '#e3def2' });
      C.castFrom(dyn.ptSun);
    });
    // moms: anne1 is told "sugar" -> stands close to cocuk1, worried, controlling; anne2 relaxed
    const close = inL(t, 84, 86);
    const A1 = cast.anne1, A2 = cast.anne2; if (crowd) { A1.show(); A2.show(); }
    A1.place(ox + (close ? -1.15 : .8), 0, close ? -.35 : -.9, cam, tint); A2.place(ox + 1.7, 0, -.7, cam, tint);
    A1.draw({ expr: inL(t, 71) ? 'worried' : close ? 'angry' : inL(t, 83) ? 'surprised' : 'smile', brow: close ? -.4 : 0, sweat: inL(t, 71) ? 1 : 0, look: close ? -.6 : -.2, lookY: close ? .4 : 0,
      armR: close ? [100 + 15 * Math.sin(t * 8), 60] : [14, 8], mouth: inL(t, 71) ? flap(env, t) : 0, blink: bl(t, 70), lit: 1, shade: '#e3def2' });
    A2.draw({ expr: inL(t, 71) ? 'smug' : 'smile', look: -.4, armR: inL(t, 71) ? [70, 110] : [14, 8], blink: bl(t, 71), lit: 1, shade: '#e3def2' });
    A1.castFrom(dyn.ptSun); A2.castFrom(dyn.ptSun);
    drawBub('anne1');
    // the hero at the taste table (S5) or as a guest
    if (s === 5 || inL(t, 121)) {
      H.show(); H.place(ox + T.x + 1.35, 0, T.z + .3, cam, tint);
      const taste = inL(t, 100, 101) || inL(t, 121);
      H.draw({ expr: taste ? (t % 2 < 1 ? 'surprised' : 'grin') : 'smile', look: -.3, lookY: -.5, armR: taste ? [100, 120] : [14, 8], blink: bl(t, 2), lit: 1, shade: '#e3def2' });
      H.castFrom(dyn.ptSun);
    }
    dyn.balloons.forEach((b, k) => b.position.y = 2.4 + Math.sin(t * 1.3 + k) * .04);
  }
  PF.guncelle(t);
  const F = focusP || cp.look;
  const look = { captions: t > dyn.hookEnd, focus: cam.position.distanceTo(F), coc: 4, range: 2.2, sat: 1.22, lift: [.09, .085, .15], bloom: .6, vignette: .2, tint: [1, 1, 1] };
  look.blur = cp.moving > .15 ? 10 : 0;
  return look;
}

// ---------------------------------------------------------------- 2D OVERLAY
function panel(g, x, y, w, h, col = CREAM, a = 1) {
  g.save(); g.globalAlpha *= a; g.fillStyle = 'rgba(20,12,30,.28)'; g.beginPath(); g.roundRect(x + 8, y + 12, w, h, 28); g.fill();
  g.fillStyle = col; g.strokeStyle = PLUM; g.lineWidth = 10; g.beginPath(); g.roundRect(x, y, w, h, 28); g.fill(); g.stroke(); g.restore();
}
const appear = (t, a, b, fi = .25, fo = .25) => t < a || t > b ? 0 : Math.min(1, (t - a) / fi, (b - t) / fo);
const slideIn = (t, a) => 1 - backOut(clamp01((t - a) / .35));
const SOURCES = [
  [12, 14, 'Raichle ve Gusnard, 2002', 'PNAS'],
  [15, 17, 'Scientific American', 'Mayo Clinic ve Johns Hopkins uzmanları'],
  [22, 23, 'William James, 1907', 'The Energies of Men'],
  [24, 25, 'Kitabın önsözü, 1936', 'MIT McGovern Enstitüsü özeti'],
  [34, 36, 'Bölünmüş beyin çalışmaları', '1960\'lar (Nobel Tıp Ödülü, 1981)'],
  [40, 44, 'Nielsen ve ark., 2013', 'PLOS ONE (Utah Üniversitesi)'],
  [51, 54, 'İddia: 1957, New Jersey', 'Scientific American; Rogers, 1992'],
  [57, 59, 'Pratkanis, 1992; Rogers, 1992', 'Advertising Age röportajı, 1962'],
  [63, 64, 'Karremans, Stroebe ve Claus, 2006', 'J. of Experimental Social Psychology'],
  [66, 66, 'Smarandescu ve Shimp, 2015', 'Marketing Letters'],
  [74, 78, 'Wolraich, Wilson ve White, 1995', 'JAMA (23 deney)'],
  [81, 85, 'Hoover ve Milich, 1994', 'J. of Abnormal Child Psychology'],
  [94, 96, 'Hänig, 1901', 'Philosophische Studien (Leipzig)'],
  [97, 98, 'Boring, 1942', 'Sensation and Perception... (Harvard)'],
  [100, 101, 'Chandrashekar ve ark., 2006', 'Nature'],
  [108, 110, 'Gee, Stephenson ve Wright, 1994', 'J. of the Exp. Analysis of Behavior'],
  [112, 113, 'Culum Brown (Live Science)', 'Royal Society of Biology'],
];
const NAMES = [[34, 'BÖLÜNMÜŞ BEYİN'], [51, 'BİLİNÇALTI REKLAM'], [83, 'BEKLENTİ ETKİSİ'], [98, 'DİL HARİTASI']];
const MATTERS = [[26, 27, 'Beynin zaten tam kapasite çalışıyor.', '"%100 açar" vaadine şüpheyle bak.'], [46, 47, '"Ben sayısal değilim" etiketinin', 'beyinde karşılığı yok.'],
  [67, 67, 'Asıl etkileyen gizli yazılar değil,', 'gözünün önündeki reklamlar.'], [88, 88, 'Ne beklediğin,', 'ne gördüğünü değiştirebilir.'],
  [102, 102, 'Ders kitabında yazması', 'doğru olduğunu göstermez.'], [114, 114, '"Hayvan bu, anlamaz"', 'demeden önce düşün.']];
function bars(g, x, y, w, h, items, k, { max = 100, unit = '%' } = {}) {
  const bw = w / items.length * .55;
  items.forEach(([lab, v, col], i) => {
    const cx = x + (i + .5) * w / items.length, bh = h * .72 * (v / max) * backOut(clamp01(k * 1.15 - i * .12));
    g.fillStyle = col; g.strokeStyle = PLUM; g.lineWidth = 8; g.beginPath(); g.roundRect(cx - bw / 2, y + h * .82 - bh, bw, Math.max(1, bh), 12); g.fill(); g.stroke();
    if (unit !== null && k > .3) inkText(g, `${unit === '%' ? '%' : ''}${v}${unit && unit !== '%' ? unit : ''}`, cx, y + h * .82 - bh - h * .07, h * .1, PLUM, { stroke: null });
    inkText(g, lab, cx, y + h * .91, h * .075, PLUM, { stroke: null, maxW: w / items.length * .95 });
  });
}
export function overlay(g, t, ctx) {
  const Wd = ctx.W, Hd = ctx.H, s = Hd / 1080;
  kapakYazisi(g, t, Wd, Hd, { dev: 'beynin', alt: "yüzde 10'u mu?", until: dyn.hookEnd, fade: .25 });
  g.save(); g.scale(s, s);
  const W2 = Wd / s;
  // the title in the pause after the intro
  { const a = appear(t, LE(8) + .1, LS(9) - .2, .25, .3); if (a > 0) {
    g.save(); g.globalAlpha = a; g.fillStyle = 'rgba(30,24,60,.55)'; g.fillRect(0, 0, W2, 1080);
    const k = backOut(clamp01((t - LE(8) - .1) / .4)); g.translate(W2 / 2, 440); g.scale(k, k);
    inkText(g, 'EFSANE Mİ, GERÇEK Mİ?', 0, -60, 120, YEL, { maxW: 1600 }); inkText(g, 'HERKESİN İNANDIĞI 6 BİLGİ', 0, 70, 70, '#ffffff', { maxW: 1500 });
    g.restore(); } }
  // round cards (top left) in the pause before each card
  CARD.forEach((i, n) => { const a = appear(t, LS(i) - 1.7, LS(i) + 1.4, .3, .4); if (a <= 0) return;
    const dx = -slideIn(t, LS(i) - 1.7) * 520; g.save(); g.globalAlpha = a; g.translate(dx, 0);
    panel(g, 60, 50, 400, 150, YEL); inkText(g, `${n + 1}. KART`, 260, 105, 64, RED, { stroke: null });
    for (let k = 0; k < 6; k++) { g.fillStyle = k <= n ? RED : '#ffffff'; g.strokeStyle = PLUM; g.lineWidth = 5; g.beginPath(); g.arc(135 + k * 50, 160, 13, 0, 6.29); g.fill(); g.stroke(); }
    g.restore(); });
  // the claim (top centre) while the card is read and the button is pressed
  CARD.forEach((i, n) => { const q0 = qStart(i); const a = appear(t, q0 - .1, LE(i + 1) + .3, .2, .3); if (a <= 0) return;
    const k = backOut(clamp01((t - q0 + .1) / .3)); g.save(); g.globalAlpha = a; g.translate(W2 / 2 + 80, 150); g.scale(k, k);
    panel(g, -680, -85, 1360, 170, '#ffffff'); inkText(g, CLAIMS[n + 1], 0, 0, 60, PLUM, { stroke: null, maxW: 1260 }); g.restore(); });
  // the EFSANE stamp (centre) on each bell
  for (const i of ZIL) { const z0 = zilT(i), a = appear(t, z0 - .02, LE(i) + .9, .05, .3); if (a <= 0) continue;
    stampAt(g, W2 / 2, 420, 150, clamp01((t - z0) / .25) * a); }
  // name cards (top centre)
  for (const [i, name] of NAMES) { const a = appear(t, WI(i, 1) - .05, LE(i + 1) + .2, .15, .3); if (a <= 0) continue;
    const k = backOut(clamp01((t - WI(i, 1) + .05) / .3)); g.save(); g.globalAlpha = a; g.translate(60, 54); g.scale(k, k);
    const fs = 64; g.font = `900 ${fs}px ${FONT}`; const tw = Math.min(900, g.measureText(name).width + 90); panel(g, 0, 0, tw, 128, '#ffffff');
    inkText(g, name, tw / 2, 66, fs, RED, { stroke: null, maxW: tw - 70 }); g.restore(); }
  // sources (top right)
  for (const [a0, b0, who, where] of SOURCES) { const a = appear(t, LS(a0) + .2, LE(b0) + .2, .3, .3); if (a <= 0) continue;
    const dx = slideIn(t, LS(a0) + .2) * 760; g.save(); g.globalAlpha = a; g.translate(dx, 0);
    const w = 700; panel(g, W2 - w - 60, 54, w, 128, '#ffffff'); g.fillStyle = BLUE; g.beginPath(); g.roundRect(W2 - w - 60, 54, 22, 128, [28, 0, 0, 28]); g.fill();
    inkText(g, 'KAYNAK', W2 - w + 10, 84, 26, BLUE, { stroke: null, align: 'left' });
    inkText(g, who, W2 - w + 10, 122, 40, PLUM, { stroke: null, align: 'left', maxW: w - 100 }); inkText(g, where, W2 - w + 10, 160, 28, '#5a5070', { stroke: null, align: 'left', maxW: w - 100 });
    g.restore(); }
  // charts (right, under the source card)
  const chart = (a, title, fn) => { if (a <= 0) return; g.save(); g.globalAlpha = a; const x = W2 - 700, y = 210, w = 640, h = 420; panel(g, x, y, w, h, CREAM); inkText(g, title, x + w / 2, y + 50, 38, PLUM, { stroke: null, maxW: w - 60 }); fn(x + 30, y + 80, w - 60, h - 100); g.restore(); };
  chart(appear(t, LS(12), LE(14) + .2), 'BEYİN: VÜCUDUN YÜZDE KAÇI?', (x, y, w, h) => bars(g, x, y, w, h, [['AĞIRLIK', 2, BLUE], ['ENERJİ', 20, RED]], clamp01((t - LS(12)) / .8) * (t > LS(13) ? 1 : .5), { max: 22 }));
  chart(appear(t, LS(54), LE(54) + .4), 'PAZARLAMACININ İDDİASI', (x, y, w, h) => bars(g, x, y, w, h, [['PATLAMIŞ MISIR', 57, YEL], ['KOLA', 18, RED]], clamp01((t - LS(54)) / .8), { max: 60 }));
  chart(appear(t, LS(64), LE(65) + .2), 'GİZLİ MARKA KİMİ ETKİLEDİ?', (x, y, w, h) => {
    personAt(g, x + w * .28, y + h * .42, 60, BLUE); personAt(g, x + w * .72, y + h * .42, 60, ORANGE);
    inkText(g, 'SUSAMIŞ', x + w * .28, y + h * .78, 34, PLUM, { stroke: null }); inkText(g, 'SUSAMAMIŞ', x + w * .72, y + h * .78, 34, PLUM, { stroke: null });
    tick(g, x + w * .28, y + h * .08, 30, true); tick(g, x + w * .72, y + h * .08, 30, false); });
  chart(appear(t, LS(77), LE(78) + .2), '23 ÇİFT KÖR DENEY', (x, y, w, h) => bars(g, x, y, w, h, [['ŞEKER', 50, RED], ['TATLANDIRICI', 50, BLUE]], clamp01((t - LS(77)) / .8), { max: 60, unit: null }));
  chart(appear(t, LS(84), LE(85) + .2), 'ÇOCUKLAR AYNI İÇECEĞİ İÇTİ', (x, y, w, h) => {
    personAt(g, x + w * .25, y + h * .4, 56, PINK); personAt(g, x + w * .75, y + h * .4, 56, BLUE);
    inkText(g, '"ŞEKER ALDI"', x + w * .25, y + h * .74, 30, RED, { stroke: null }); inkText(g, 'BİR ŞEY DENMEDİ', x + w * .75, y + h * .74, 28, PLUM, { stroke: null });
    if (t > LS(84) + .4) inkText(g, 'DAHA HAREKETLİ!', x + w * .25, y + h * .92, 28, RED, { stroke: null }); });
  chart(appear(t, LS(100), LE(101) + .2), 'HER BÖLGE HER TADI ALIR', (x, y, w, h) => tongueAt(g, x + w / 2, y + h * .5, h * .42, 0, 1));
  chart(appear(t, LS(109), LE(110) + .2), 'YEM: GÜNDE 1 SAAT', (x, y, w, h) => { clockAt(g, x + w * .33, y + h * .48, h * .4, 1); fishAt(g, x + w * .78, y + h * .48, 50, t); });
  // notes (bottom left, above the captions)
  const note = (a, s1) => { if (a <= 0) return; g.save(); g.globalAlpha = a; panel(g, 60, 700, 820, 92, '#ffffff'); inkText(g, s1, 470, 746, 34, '#5a5070', { stroke: null, maxW: 760 }); g.restore(); };
  note(appear(t, LS(54), LE(56) + .3), 'Rakamlar pazarlamacının iddiası; hiç doğrulanmadı.');
  note(appear(t, LS(66), LE(66) + .3), 'Bu konuda bulgular hâlâ tartışmalı.');
  note(appear(t, LS(78), LE(78) + .3), 'Bazı çocuklarda küçük bir etki dışlanmadı.');
  // "BU NEDEN ÖNEMLİ?"
  for (const [a0, b0, l1, l2] of MATTERS) { const a = appear(t, LS(a0), LE(b0) + .3, .2, .35); if (a <= 0) continue;
    const k = backOut(clamp01((t - LS(a0)) / .35)); g.save(); g.globalAlpha = a; g.translate(W2 / 2, 330); g.scale(k, k);
    panel(g, -500, -150, 1000, 300, YEL); inkText(g, 'BU NEDEN ÖNEMLİ?', 0, -78, 64, RED, { stroke: null });
    if (t > LS(a0) + .35) { inkText(g, l1, 0, 12, 50, PLUM, { stroke: null, maxW: 920 }); inkText(g, l2, 0, 82, 50, PLUM, { stroke: null, maxW: 920 }); }
    g.restore(); }
  // the score sheet (115-116)
  { const a = appear(t, LS(115), LE(116) + .3); if (a > 0) {
    const R = ['Beynin %10\'u', 'Sol beyin, sağ beyin', 'Gizli yazı', 'Şeker ve çocuk', 'Dil haritası', '3 saniyelik balık'];
    g.save(); g.globalAlpha = a; panel(g, 80, 120, 700, 560, CREAM); inkText(g, '6 SORU, 6 EFSANE', 430, 180, 52, RED, { stroke: null });
    R.forEach((s2, k) => { const at = LS(115) + .4 + k * .25; if (t < at) return; const kk = backOut(clamp01((t - at) / .3));
      g.save(); g.translate(150, 260 + k * 68); g.scale(kk, kk); tick(g, 0, 0, 24, false); inkText(g, s2, 44, 0, 38, PLUM, { stroke: null, align: 'left', maxW: 560 }); g.restore(); });
    g.restore(); } }
  // end card
  { const a = appear(t, LS(124), DUR + 1, .3, .3); if (a > 0) {
    g.save(); g.globalAlpha = a; panel(g, W2 / 2 - 560, 70, 1120, 210, '#ffffff');
    inkText(g, 'Sen en çok hangisine inanıyordun?', W2 / 2, 140, 54, PLUM, { stroke: null, maxW: 1040 });
    if (t > LS(125) - .1) inkText(g, 'YORUMLARA YAZ!', W2 / 2, 218, 64, RED, { stroke: null });
    g.restore(); } }
  g.restore();
}
