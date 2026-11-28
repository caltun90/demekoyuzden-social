// GTA 6 neden sadece 30 kare? Demek O Yüzden Short (yumurta stili), 29 Kasım 2026, Cem istedi.
// Bilgi: Rockstar GTA 6'yı bütün konsollarda saniyede 30 kare hedefiyle çıkardı (PS5 Pro dahil), gerekçe: şehrin
// yoğunluğu ve ayrıntısı. 30 karede kare başına 33,3 ms, 60 karede 16,7 ms. Bedeli: daha fazla giriş gecikmesi.
// Kaynaklar SCRIPT.md'de. Oyunun görüntüsü, logosu, karakteri yok; televizyondaki şehir kanalın kendi çizimi.
// Setler: SALON (x≈0) televizyon, ayaklı lamba, halı; MUTFAK (x≈200) konsolun "mutfağı": tezgâh, sarkıt lamba, aşçı.
import * as THREE from 'three';
import { stoneTex, woodTex, tileTex, carpetTex, painted, flat, D } from '/engine/src/paint.js';
import { Toon, PLUM, flap, blinkAt } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { beam, glow } from '/engine/src/fx.js';
import { Parcaciklar } from '/engine/src/parcacik.js';
import { kancaYazisi } from '/lib/kanca.js';

export const NAME = '2026-11-29-gta6-30-kare';
export const FPS = 30;
export let DUR = 47;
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

// ---------------------------------------------------------------- drawings
// the city on the TV: our own sunset city with palms and little cars; k = time step
function drawCity(c, w, h, k) {
  const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, D('#4a5ad0')); gr.addColorStop(.45, D('#ff8ab8')); gr.addColorStop(.62, D('#ffc46a')); c.fillStyle = gr; c.fillRect(0, 0, w, h);
  c.fillStyle = D('#fff2a8'); c.beginPath(); c.arc(w * .72, h * .5, h * .12, 0, 6.29); c.fill();
  c.fillStyle = D('#3fbcd0'); c.fillRect(0, h * .62, w, h * .12);
  const cols = ['#ff6a8a', '#58c8b8', '#f0c455', '#b06ad8', '#5a8ad8', '#ff9a5a'];
  for (let i = 0; i < 11; i++) { const bw = w * .07, bh = h * (.18 + ((i * 37) % 23) / 60), x = i * w * .095 - w * .02;
    c.fillStyle = D(cols[i % cols.length]); c.fillRect(x, h * .62 - bh, bw, bh); c.strokeStyle = D('#2a1a4a'); c.lineWidth = 3; c.strokeRect(x, h * .62 - bh, bw, bh);
    c.fillStyle = D('#fff6c8', .85); for (let y = h * .62 - bh + 8; y < h * .6 - 6; y += 14) for (let xx = x + 6; xx < x + bw - 8; xx += 12) c.fillRect(xx, y, 5, 6); }
  c.fillStyle = D('#4a4a6a'); c.fillRect(0, h * .74, w, h * .26);
  c.fillStyle = D('#f2ead8'); for (let x = (-k * 9) % 60; x < w; x += 60) c.fillRect(x, h * .86, 30, 4);
  for (const [px, s] of [[.08, 1], [.3, .8], [.9, 1.1]]) { const x = w * px, y = h * .74; c.strokeStyle = D('#7a4a2a'); c.lineWidth = 8 * s; c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + 10 * s, y - 60 * s, x + 4 * s, y - 110 * s); c.stroke();
    c.fillStyle = D('#3f9a5a'); for (let a = 0; a < 6; a++) { const an = a / 6 * 6.28; c.beginPath(); c.ellipse(x + 4 * s + Math.cos(an) * 26 * s, y - 110 * s + Math.sin(an) * 10 * s, 30 * s, 9 * s, an, 0, 6.29); c.fill(); } }
  const cars = [['#ff4a5a', 0, .8], ['#ffd84a', 230, .92], ['#5ad0ff', 420, .8], ['#8fe89a', 610, .92]];
  for (const [col, off, yy] of cars) { const x = ((off + k * (yy > .85 ? -14 : 18)) % (w + 120) + w + 120) % (w + 120) - 60, y = h * yy;
    c.fillStyle = D(col); c.strokeStyle = D('#2a1a4a'); c.lineWidth = 3; c.beginPath(); c.roundRect(x, y - 14, 56, 18, 6); c.fill(); c.stroke(); c.beginPath(); c.roundRect(x + 12, y - 26, 30, 14, 5); c.fill(); c.stroke();
    c.fillStyle = D('#2a2a3a'); for (const wx of [x + 12, x + 44]) { c.beginPath(); c.arc(wx, y + 4, 6, 0, 6.29); c.fill(); } }
  for (let i = 0; i < 9; i++) { const x = ((i * 83 + k * (i % 2 ? 4 : -3)) % w + w) % w, y = h * .745; c.fillStyle = D(cols[(i + 2) % 6]); c.beginPath(); c.roundRect(x, y - 16, 8, 14, 3); c.fill(); c.fillStyle = D('#ffe8d0'); c.beginPath(); c.arc(x + 4, y - 20, 5, 0, 6.29); c.fill(); }
}
// a game pad
function drawPad(c, w, h) {
  c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = 12; c.fillStyle = '#3a3f6a';
  c.beginPath(); c.moveTo(w * .2, h * .3); c.lineTo(w * .8, h * .3); c.quadraticCurveTo(w * .98, h * .3, w * .96, h * .7); c.quadraticCurveTo(w * .92, h * .95, w * .76, h * .78);
  c.lineTo(w * .24, h * .78); c.quadraticCurveTo(w * .08, h * .95, w * .04, h * .7); c.quadraticCurveTo(w * .02, h * .3, w * .2, h * .3); c.closePath(); c.fill(); c.stroke();
  c.fillStyle = '#c9d2e8'; c.fillRect(w * .18, h * .48, w * .14, h * .07); c.fillRect(w * .215, h * .41, w * .07, h * .21);
  for (const [x, y, col] of [[.72, .42, '#58b848'], [.8, .52, '#e2463f'], [.64, .52, '#3f86d6'], [.72, .62, '#f0c455']]) { c.fillStyle = col; c.lineWidth = 5; c.beginPath(); c.arc(w * x, h * y, w * .035, 0, 6.29); c.fill(); c.stroke(); }
}
// a phone that says 60
function drawPhone(c, w, h) {
  c.lineJoin = 'round'; c.strokeStyle = PLUM; c.lineWidth = 14; c.fillStyle = '#2a2f52'; c.beginPath(); c.roundRect(w * .14, 8, w * .72, h - 16, 40); c.fill(); c.stroke();
  c.fillStyle = '#8fe89a'; c.beginPath(); c.roundRect(w * .2, h * .08, w * .6, h * .78, 20); c.fill();
  txt(c, '60', w / 2, h * .42, w * .32, '#1f6a3a'); txt(c, 'FPS', w / 2, h * .62, w * .12, '#1f6a3a');
}
// a stopwatch: ms on the face, hand angle a
function drawWatch(c, w, h, ms, a) {
  c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = 14;
  c.fillStyle = '#c9d2e8'; c.beginPath(); c.roundRect(w * .43, h * .02, w * .14, h * .12, 8); c.fill(); c.stroke();
  c.fillStyle = '#fbf7ee'; c.beginPath(); c.arc(w / 2, h * .56, w * .42, 0, 6.29); c.fill(); c.stroke();
  c.lineWidth = 5; for (let k = 0; k < 12; k++) { const an = k / 12 * 6.283; c.beginPath(); c.moveTo(w / 2 + Math.cos(an) * w * .36, h * .56 + Math.sin(an) * w * .36); c.lineTo(w / 2 + Math.cos(an) * w * .4, h * .56 + Math.sin(an) * w * .4); c.stroke(); }
  c.strokeStyle = '#e2463f'; c.lineWidth = 10; c.beginPath(); c.moveTo(w / 2, h * .56); c.lineTo(w / 2 + Math.sin(a) * w * .32, h * .56 - Math.cos(a) * w * .32); c.stroke();
  txt(c, `${Math.round(ms)} ms`, w / 2, h * .74, w * .13, PLUM);
}
// a plate: n items piled on it (0..6)
function drawPlate(c, w, h, n) {
  c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM; n = Math.round(n);
  const items = [['#9cc8dc', 'b'], ['#e2463f', 'c'], ['#ffe15a', 's'], ['#58b848', 'b'], ['#b06ad8', 'p'], ['#f09a32', 'c']];
  c.fillStyle = '#fbf7ee'; c.lineWidth = 13; c.beginPath(); c.ellipse(w / 2, h * .82, w * .46, h * .13, 0, 0, 6.29); c.fill(); c.stroke();
  c.lineWidth = 5; c.strokeStyle = '#c9d2e8'; c.beginPath(); c.ellipse(w / 2, h * .8, w * .34, h * .08, 0, 0, 6.29); c.stroke(); c.strokeStyle = PLUM;
  for (let i = 0; i < n; i++) {
    const [col, kind] = items[i % items.length], x = w * (.28 + (i % 3) * .22), y = h * (.72 - Math.floor(i / 3) * .2);
    c.fillStyle = col; c.lineWidth = 8; c.beginPath();
    if (kind === 'b') { c.roundRect(x - w * .07, y - h * .22, w * .14, h * .22, 6); c.fill(); c.stroke(); c.fillStyle = '#fff6c8'; for (let k = 0; k < 3; k++) c.fillRect(x - w * .04, y - h * .19 + k * h * .06, w * .08, h * .03); }
    else if (kind === 'c') { c.roundRect(x - w * .09, y - h * .1, w * .18, h * .08, 6); c.fill(); c.stroke(); c.fillStyle = '#2a2f52'; for (const dx of [-.05, .05]) { c.beginPath(); c.arc(x + w * dx, y - h * .015, w * .022, 0, 6.29); c.fill(); } }
    else if (kind === 's') { c.arc(x, y - h * .1, w * .07, 0, 6.29); c.fill(); c.stroke(); }
    else { c.roundRect(x - w * .025, y - h * .16, w * .05, h * .1, 4); c.fill(); c.stroke(); c.fillStyle = '#ffe8d0'; c.beginPath(); c.arc(x, y - h * .19, w * .03, 0, 6.29); c.fill(); c.stroke(); }
  }
}
// two plates: full 30 vs half 60
function drawCompare(c, w, h) {
  c.lineJoin = 'round'; c.strokeStyle = PLUM; c.lineWidth = 12; c.fillStyle = '#fbf7ee'; c.beginPath(); c.roundRect(8, 8, w - 16, h - 16, 40); c.fill(); c.stroke();
  c.save(); c.translate(w * .03, h * .14); drawPlate(c, w * .46, h * .7, 6); c.restore();
  c.save(); c.translate(w * .52, h * .14); drawPlate(c, w * .46, h * .7, 2); c.restore();
  txt(c, '30', w * .26, h * .9, h * .12, '#3f9a3a'); txt(c, '60', w * .75, h * .9, h * .12, '#e2463f');
  c.lineWidth = 6; c.beginPath(); c.moveTo(w / 2, h * .12); c.lineTo(w / 2, h * .9); c.stroke();
}
// small icons: building, car, sun, shadow
function drawIcon(kind) {
  return (c, w, h) => { c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = w * .05; c.fillStyle = '#fbf7ee'; c.beginPath(); c.arc(w / 2, h / 2, w * .45, 0, 6.29); c.fill(); c.stroke();
    if (kind === 'bina') { c.fillStyle = '#9cc8dc'; c.beginPath(); c.roundRect(w * .3, h * .24, w * .4, h * .52, 6); c.fill(); c.stroke(); c.fillStyle = '#fff6c8'; for (let r = 0; r < 3; r++) for (let q = 0; q < 2; q++) c.fillRect(w * (.37 + q * .15), h * (.31 + r * .14), w * .1, h * .08); }
    if (kind === 'araba') { c.fillStyle = '#e2463f'; c.beginPath(); c.roundRect(w * .18, h * .45, w * .64, h * .18, 8); c.fill(); c.stroke(); c.beginPath(); c.roundRect(w * .32, h * .32, w * .34, h * .15, 8); c.fill(); c.stroke(); c.fillStyle = '#2a2f52'; for (const x of [.32, .68]) { c.beginPath(); c.arc(w * x, h * .65, w * .07, 0, 6.29); c.fill(); } }
    if (kind === 'isik') { c.fillStyle = '#ffe15a'; c.beginPath(); c.arc(w / 2, h / 2, w * .17, 0, 6.29); c.fill(); c.stroke(); for (let k = 0; k < 8; k++) { const a = k / 8 * 6.283; c.beginPath(); c.moveTo(w / 2 + Math.cos(a) * w * .24, h / 2 + Math.sin(a) * w * .24); c.lineTo(w / 2 + Math.cos(a) * w * .34, h / 2 + Math.sin(a) * w * .34); c.stroke(); } }
    if (kind === 'golge') { c.fillStyle = '#6a6aa8'; c.beginPath(); c.ellipse(w * .56, h * .66, w * .26, h * .08, 0, 0, 6.29); c.fill(); c.fillStyle = '#ffffff'; c.beginPath(); c.ellipse(w * .42, h * .42, w * .12, h * .2, 0, 0, 6.29); c.fill(); c.stroke(); }
  };
}
// the cost: a button and a slow clock
function drawLag(c, w, h) {
  c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = 12; c.fillStyle = '#fbf7ee'; c.beginPath(); c.roundRect(8, 8, w - 16, h - 16, 40); c.fill(); c.stroke();
  c.fillStyle = '#3f86d6'; c.beginPath(); c.arc(w * .26, h * .5, h * .22, 0, 6.29); c.fill(); c.stroke(); txt(c, 'X', w * .26, h * .52, h * .22, '#fbf7ee');
  c.fillStyle = PLUM; for (const x of [.46, .54, .62]) { c.beginPath(); c.arc(w * x, h * .5, h * .04, 0, 6.29); c.fill(); }
  c.fillStyle = '#ffe15a'; c.beginPath(); c.moveTo(w * .72, h * .22); c.lineTo(w * .9, h * .22); c.lineTo(w * .81, h * .5); c.lineTo(w * .9, h * .78); c.lineTo(w * .72, h * .78); c.lineTo(w * .81, h * .5); c.closePath(); c.fill(); c.stroke();
}
// earlier games on old TVs: all 30
function drawOld(c, w, h) {
  c.lineJoin = 'round'; c.strokeStyle = PLUM;
  for (let i = 0; i < 3; i++) { const x = w * (.04 + i * .32), y = h * (.18 + (i % 2) * .08), tw = w * .28, th = h * .56;
    c.lineWidth = 12; c.fillStyle = ['#c8a07a', '#9cc8dc', '#b9b4ee'][i]; c.beginPath(); c.roundRect(x, y, tw, th, 20); c.fill(); c.stroke();
    c.fillStyle = '#3a4a7a'; c.beginPath(); c.roundRect(x + tw * .1, y + th * .12, tw * .8, th * .62, 14); c.fill(); c.stroke();
    txt(c, '30', x + tw / 2, y + th * .44, th * .3, '#ffe15a');
    c.lineWidth = 8; c.beginPath(); c.moveTo(x + tw * .3, y + th); c.lineTo(x + tw * .2, y + th * 1.18); c.moveTo(x + tw * .7, y + th); c.lineTo(x + tw * .8, y + th * 1.18); c.stroke(); }
}
// a film strip: 24
function drawFilm(c, w, h) {
  c.lineJoin = 'round'; c.strokeStyle = PLUM; c.lineWidth = 12; c.fillStyle = '#2a2f52'; c.save(); c.translate(w / 2, h / 2); c.rotate(-.1);
  c.beginPath(); c.roundRect(-w * .45, -h * .3, w * .9, h * .6, 16); c.fill(); c.stroke();
  c.fillStyle = '#fbf7ee'; for (let x = -w * .42; x < w * .42; x += w * .09) { c.fillRect(x, -h * .26, w * .045, h * .07); c.fillRect(x, h * .19, w * .045, h * .07); }
  for (let i = 0; i < 3; i++) { c.fillStyle = ['#ffc46a', '#ff8ab8', '#9cc8dc'][i]; c.fillRect(-w * .4 + i * w * .27, -h * .15, w * .24, h * .3); }
  c.restore(); txt(c, '24', w / 2, h * .52, h * .34, '#ffe15a', { lw: 18 });
}

// ---------------------------------------------------------------- SALON (x = 0)
const HERO = { x: -.55, z: -.2 }, FRI = { x: .62, z: -.3 }, TV = V(0, 1.45, -2.42), LAMPS = V(-1.55, 2.05, -1.45);
function buildSalon(scene) {
  const g = new THREE.Group(); scene.add(g);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(12, 9), painted(woodTex({ base: '#b88a5f', rep: [5, 4] }))); fl.rotation.x = -Math.PI / 2; fl.position.set(0, 0, .5); g.add(fl);
  const rug = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 2.0), painted(carpetTex({ base: '#5a6ad0', band: '#f0c455' }))); rug.rotation.x = -Math.PI / 2; rug.position.set(0, .006, -.4); g.add(rug);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(12, 6), painted(stoneTex({ base: '#9aa8dc', seam: '#7f8cc4', bw: 512, bh: 64, rep: [3, 6], seed: 4 }))); wall.position.set(0, 3, -2.7); g.add(wall);
  const lam = new THREE.Mesh(new THREE.BoxGeometry(12, .9, .05), flat('#5b6aa8')); lam.position.set(0, .45, -2.66); g.add(lam);
  const band = new THREE.Mesh(new THREE.BoxGeometry(12, .26, .05), painted(tileTex({ a: '#ff8ab8', b: '#eef3fb', rep: [40, 1] }))); band.position.set(0, 2.62, -2.66); g.add(band);
  // the cabinet and the TV
  const cab = new THREE.Mesh(new THREE.BoxGeometry(2.4, .55, .5), flat('#8a5a3a')); cab.position.set(0, .275, -2.38); g.add(cab);
  const ct = new THREE.Mesh(new THREE.BoxGeometry(2.5, .05, .56), flat('#6a4430')); ct.position.set(0, .575, -2.38); g.add(ct);
  const fr = new THREE.Mesh(new THREE.BoxGeometry(2.0, 1.16, .08), flat('#2a2f52')); fr.position.set(TV.x, TV.y, TV.z - .04); g.add(fr);
  const st = new THREE.Mesh(new THREE.BoxGeometry(.5, .3, .1), flat('#2a2f52')); st.position.set(0, .74, -2.42); g.add(st);
  const cv = document.createElement('canvas'); cv.width = 768; cv.height = 432; dyn.tvG = cv.getContext('2d'); dyn.tvT = new THREE.CanvasTexture(cv); dyn.tvT.colorSpace = THREE.SRGBColorSpace;
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(1.88, 1.06), new THREE.MeshBasicMaterial({ map: dyn.tvT, color: HDR(1.25, 1.25, 1.25) })); scr.position.copy(TV); g.add(scr);
  // side table with a bowl, plant, a floor lamp (key)
  const tb = new THREE.Mesh(new THREE.CylinderGeometry(.3, .3, .05, 24), flat('#f2ead8')); tb.position.set(1.7, .55, -1.6); g.add(tb);
  const tl = new THREE.Mesh(new THREE.CylinderGeometry(.04, .04, .52, 8), flat('#2a2f52')); tl.position.set(1.7, .27, -1.6); g.add(tl);
  const bowl = new THREE.Mesh(new THREE.CylinderGeometry(.16, .1, .1, 20), flat('#e2463f')); bowl.position.set(1.7, .63, -1.6); g.add(bowl);
  const pot = new THREE.Mesh(new THREE.CylinderGeometry(.2, .15, .38, 18), flat('#e8b23e')); pot.position.set(-2.3, .19, -2.1); g.add(pot);
  for (let i = 0; i < 6; i++) { const lf = new THREE.Mesh(new THREE.SphereGeometry(.22, 10, 8), flat('#3f9a5a')); lf.scale.set(.6, 1.4, .6); lf.position.set(-2.3 + Math.cos(i) * .16, .65 + (i % 3) * .14, -2.1 + Math.sin(i) * .14); lf.rotation.z = Math.cos(i) * .5; g.add(lf); }
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(.03, .03, 1.9, 8), flat('#2a2f52')); pole.position.set(LAMPS.x, .95, LAMPS.z); g.add(pole);
  const sh = new THREE.Mesh(new THREE.CylinderGeometry(.16, .3, .34, 22, 1, true), new THREE.MeshLambertMaterial({ color: '#f0c455', side: THREE.DoubleSide })); sh.position.set(LAMPS.x, LAMPS.y + .05, LAMPS.z); sh.userData.noShadow = true; g.add(sh);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(.08, 12, 8), new THREE.MeshBasicMaterial({ color: HDR(2.8, 2.05, 1.0) })); bulb.position.copy(LAMPS); g.add(bulb);
  const L = new THREE.Group();
  L.add(new THREE.HemisphereLight('#b3c0ff', '#7a7096', 1.2));
  const key = new THREE.SpotLight('#ffd49a', 9, 10, 1.15, .7, 1.3); key.position.set(LAMPS.x + .1, LAMPS.y + .3, LAMPS.z + .3); key.target.position.set(.1, 0, -.4);
  key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -.0015; key.shadow.radius = 4; L.add(key); L.add(key.target);
  const tvl = new THREE.PointLight('#9fc8ff', 3.2, 5, 1.4); tvl.position.set(0, 1.4, -1.9); L.add(tvl);
  const fill = new THREE.DirectionalLight('#b9c8ff', .5); fill.position.set(2, 3, 6); fill.target.position.set(0, 1, -1); L.add(fill); L.add(fill.target);
  scene.add(L); sets.sal = { g, L };
  shadows(g);
  dyn.aGlow = glow(scene, LAMPS.toArray(), '#ffc978', 1.0, .5);
}

// ---------------------------------------------------------------- MUTFAK (x = 200)
const COOK = { x: 0, z: -1.85 }, LAMPK = V(200, 2.95, -1.2), PL = V(199.55, .96, -1.05), PR = V(200.45, .96, -1.05);
function buildMutfak(scene) {
  const g = new THREE.Group(); g.position.x = 200; scene.add(g);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(12, 9), painted(tileTex({ a: '#d8def2', b: '#9aa4c8', rep: [16, 12] }))); fl.rotation.x = -Math.PI / 2; fl.position.set(0, 0, 0); g.add(fl);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(12, 6), flat('#b9b4ee')); wall.position.set(0, 3, -2.7); g.add(wall);
  const tiles = new THREE.Mesh(new THREE.BoxGeometry(12, 1.5, .04), painted(tileTex({ a: '#58b8a8', b: '#eef3fb', rep: [48, 6] }))); tiles.position.set(0, 1.55, -2.66); g.add(tiles);
  const shelf = new THREE.Mesh(new THREE.BoxGeometry(2.6, .06, .3), flat('#8a5a3a')); shelf.position.set(0, 2.55, -2.55); g.add(shelf);
  [['#e2463f', -1.0, .22], ['#f0c455', -.4, .3], ['#3f86d6', .3, .2], ['#58b848', .9, .26]].forEach(([c, x, r]) => { const p = new THREE.Mesh(new THREE.CylinderGeometry(r * .6, r * .5, r, 18), flat(c)); p.position.set(x, 2.58 + r / 2, -2.55); g.add(p); });
  // the counter with plates
  const ctr = new THREE.Mesh(new THREE.BoxGeometry(2.8, .9, .7), flat('#5b6aa8')); ctr.position.set(0, .45, -1.2); g.add(ctr);
  const top = new THREE.Mesh(new THREE.BoxGeometry(2.9, .06, .8), flat('#e8e2d2')); top.position.set(0, .93, -1.2); g.add(top);
  for (const x of [-.7, 0, .7]) { const d = new THREE.Mesh(new THREE.BoxGeometry(.6, .5, .04), flat('#7f8cc4')); d.position.set(x, .45, -.84); g.add(d); const k = new THREE.Mesh(new THREE.BoxGeometry(.2, .04, .04), flat('#f0c455')); k.position.set(x, .62, -.81); g.add(k); }
  for (const p of [PL, PR]) { const pl = new THREE.Mesh(new THREE.CylinderGeometry(.24, .2, .03, 26), flat('#fbf7ee')); pl.position.set(p.x - 200, p.y + .015, p.z); g.add(pl); }
  const pan = new THREE.Mesh(new THREE.CylinderGeometry(.22, .2, .1, 22), flat('#2a2f52')); pan.position.set(1.15, 1.01, -1.35); g.add(pan);
  // the lamp over the counter (key)
  const cord = new THREE.Mesh(new THREE.CylinderGeometry(.012, .012, 1.4, 6), flat('#2a2f52')); cord.position.set(0, LAMPK.y + .85, LAMPK.z); cord.userData.noShadow = true; g.add(cord);
  const shade = new THREE.Mesh(new THREE.CylinderGeometry(.08, .32, .22, 22, 1, true), new THREE.MeshLambertMaterial({ color: '#e2463f', side: THREE.DoubleSide })); shade.position.set(0, LAMPK.y + .1, LAMPK.z); shade.userData.noShadow = true; g.add(shade);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(.08, 14, 10), new THREE.MeshBasicMaterial({ color: HDR(2.7, 2.0, 1.0) })); bulb.position.set(0, LAMPK.y, LAMPK.z); g.add(bulb);
  const L = new THREE.Group();
  L.add(new THREE.HemisphereLight('#b3c0ff', '#7a7096', 1.35));
  const key = new THREE.SpotLight('#ffd49a', 8, 10, 1.05, .7, 1.3); key.position.copy(LAMPK); key.target.position.set(200, 0, -1.2);
  key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -.0015; key.shadow.radius = 4; L.add(key); L.add(key.target);
  const fill = new THREE.DirectionalLight('#b9c8ff', .6); fill.position.set(201, 3, 6); fill.target.position.set(200, 1, -1); L.add(fill); L.add(fill.target);
  scene.add(L); sets.mut = { g, L };
  shadows(g);
  dyn.kBeam = beam(scene, LAMPK.toArray(), [200, .1, -1.1], { r0: .14, r1: 1.6, color: '#ffe2a8', strength: .1 });
  dyn.kGlow = glow(scene, LAMPK.toArray(), '#ffc978', 1.1, .45);
}

// ---------------------------------------------------------------- CAST
export const LOOK = {
  kahraman: { hair: '#3a2a24', cloth: '#3f86d6', collar: true, height: 1.7 },
  arkadas: { hair: '#2a2024', hat: 'kulah', hatColor: '#e2463f', cloth: '#f0c455', pattern: 'stripes', bodyW: 220, headW: 288, headH: 260, height: 1.74 },
  asci: { mustache: '#2a1c18', hair: '#2a2024', hat: 'cook', cloth: '#f2f3f8', clothDark: '#b9bdd6', apron: true, bodyW: 236, headW: 284, headH: 256, height: 1.78 },
};

// ---------------------------------------------------------------- CAMERA
const SHOT = {
  hook: { pos: [0, 1.35, 3.3], look: [0, 1.3, -.9], fov: 54 },
  tv: { pos: [0, 1.45, -.3], look: [0, 1.45, -2.42], fov: 44 },
  hero: { pos: [HERO.x + .1, 1.55, 1.5], look: [HERO.x, 1.62, HERO.z], fov: 48 },
  fri: { pos: [FRI.x + .1, 1.55, 1.45], look: [FRI.x, 1.62, FRI.z], fov: 48 },
  wide: { pos: [0, 1.6, 4.0], look: [0, 1.25, -.9], fov: 56 },
  kit: { pos: [200, 1.55, 2.7], look: [200, 1.35, -1.3], fov: 52 },
  cook: { pos: [200.1, 1.65, .9], look: [200, 1.68, -1.85], fov: 46 },
  plate: { pos: [200.05, 1.55, .75], look: [200, 1.15, -1.05], fov: 46 },
};
function cameraPath() {
  const t = W;
  const keys = [
    { t: 0, ...SHOT.hook, creep: .16, drift: .006 },
    { t: t('sadece') - .02, dur: .2, move: 'whip', ...SHOT.tv, creep: .3, drift: .02 },
    { t: t('kare?') - .02, dur: .2, move: 'whip', ...SHOT.hero, creep: .3, drift: .02 },
    { t: t('Bakın,') + .1, dur: .3, move: 'whip', ...SHOT.wide, creep: .05, drift: .01 },
    { t: t('Arkadaşın') + .02, dur: .26, move: 'whip', ...SHOT.fri, creep: .2, drift: .02 },
    { t: t('En') + .02, dur: .26, move: 'whip', ...SHOT.hook, creep: .1, drift: .01 },
    { t: t('Oysa') + .05, dur: .34, move: 'whip', ...SHOT.kit, creep: .06, drift: .012 },
    { t: t('Saniyede') + .02, dur: .26, move: 'whip', ...SHOT.plate, creep: .2, drift: .02 },
    { t: t('Altmış', 2) + .02, dur: .26, move: 'whip', ...SHOT.cook, creep: .25, drift: .02 },
    { t: t('O') + .02, dur: .26, move: 'whip', ...SHOT.plate, creep: .18, drift: .02 },
    { t: t('Rockstar') + .02, dur: .28, move: 'whip', ...SHOT.kit, creep: .06, drift: .012 },
    { t: t('Bedeli') + .05, dur: .34, move: 'whip', ...SHOT.hero, creep: .2, drift: .02 },
    { t: t('Üstelik') + .02, dur: .28, move: 'whip', ...SHOT.wide, creep: .05, drift: .01 },
    { t: t('Çoğu') + .02, dur: .26, move: 'whip', ...SHOT.tv, creep: .2, drift: .02 },
    { t: t('Arkadaşın', 2) + .02, dur: .26, move: 'whip', ...SHOT.fri, creep: .2, drift: .02 },
    { t: t('"Peki') + .02, dur: .3, move: 'whip', ...SHOT.hook, creep: .16, drift: .006 },
  ];
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(.02, .4); cp.kick(t('altmış!"') + .05, .5); cp.kick(t('herhalde!"') + .05, .7); cp.kick(t('yarıya') + .05, .45); cp.kick(t('geç') + .05, .4);
  return cp;
}

// ---------------------------------------------------------------- SETUP
export async function setup(ctx) {
  W = wordTimes(ctx.words);
  DUR = Math.ceil((ctx.words[ctx.words.length - 1].end + .8) * FPS) / FPS;
  const { scene } = ctx;
  scene.background = new THREE.Color('#33407a');
  buildSalon(scene); buildMutfak(scene);
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  PF = new Parcaciklar(scene);
  PF.ekle('duman', { t: W('Altmış', 2) + .1, pos: [201.15, 1.1, -1.35], sure: 2.2 });
  PF.ekle('parilti', { t: W('ayrıntısını') + .02, pos: [200, 1.3, -1.0], sure: 1.2 });
  dyn.c30 = card(scene, .5, .5, burst('30', '#ffe15a', '#c8323a', .4));
  dyn.c30q = card(scene, .5, .5, burst('30?', '#ffe15a', '#c8323a', .32));
  dyn.pad = card(scene, .36, .26, drawPad, { pw: 384 });
  dyn.phone = card(scene, .3, .5, drawPhone, { pw: 320 });
  dyn.watch = dynCard(scene, .62, .7, drawWatch, { steps: 20, pw: 512 });
  dyn.plate = dynCard(scene, .7, .6, drawPlate, { steps: 1, pw: 512 });
  dyn.cmp = card(scene, 1.0, .62, drawCompare, { pw: 768 });
  dyn.icons = ['bina', 'araba', 'isik', 'golge'].map(k => card(scene, .3, .3, drawIcon(k), { pw: 256 }));
  dyn.lag = card(scene, .8, .42, drawLag, { pw: 640 });
  dyn.old = card(scene, 1.1, .6, drawOld, { pw: 768 });
  dyn.film = card(scene, .9, .54, drawFilm, { pw: 640 });
  dyn.q = card(scene, .34, .4, drawMark('?', '#ffe15a'), { pw: 256 });
  dyn.cam = cameraPath();
  const cue = (t, type, extra = {}) => CUES.push({ t: +t.toFixed(3), type, ...extra });
  cue(W('Oysa'), 'whoosh'); cue(W('Bedeli'), 'whoosh'); cue(W('"Peki'), 'whoosh');
  cue(.02, 'lock'); cue(W('sadece') - .04, 'rise', { dur: .25 }); cue(W('otuz') + .02, 'lock'); cue(W('kare?') - .04, 'rise', { dur: .25 });
  cue(W('Bakın,') + .05, 'rise', { dur: .3 }); cue(W('capcanlı.'), 'shimmer');
  cue(W('Arkadaşın'), 'rise', { dur: .3 }); cue(W('otuz', 2), 'lock'); cue(W('kahkaha'), 'boom'); cue(W('altmış!"'), 'lock'); cue(W('En'), 'rise', { dur: .3 }); cue(W('herhalde!"') + .05, 'boom');
  cue(W('aşçı'), 'stir', { dur: .8 }); cue(W('sıfırdan'), 'lock');
  cue(W('Saniyede'), 'rise', { dur: .3 }); cue(W('otuz', 4), 'pen', { dur: .8 }); cue(W('Altmış', 2), 'rise', { dur: .3 }); cue(W('yarıya'), 'boom'); cue(W('on'), 'pen', { dur: .6 });
  cue(W('O'), 'rise', { dur: .3 }); cue(W('sokaklar,'), 'lock'); cue(W('arabalar,'), 'lock'); cue(W('ışık'), 'lock'); cue(W('gölge'), 'lock');
  cue(W('Rockstar'), 'rise', { dur: .3 }); cue(W('ayrıntısını'), 'shimmer'); cue(W('Yani'), 'rise', { dur: .3 }); cue(W('dolu'), 'lock'); cue(W('yarım'), 'lock');
  cue(W('tuşa'), 'lock'); cue(W('geç'), 'scrape', { dur: .5 }); cue(W('Üstelik'), 'rise', { dur: .3 }); cue(W('otuz', 6), 'lock');
  cue(W('Çoğu'), 'rise', { dur: .3 }); cue(W('yirmi'), 'shimmer'); cue(W('susuyor,'), 'lock'); cue(W('kare', 4), 'lock');
}

export function overlay(g, t, ctx) { kancaYazisi(g, t, ctx.W, ctx.H, 'GTA 6 NEDEN 30 KARE?'); }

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
  const where = cam.position.x > 100 ? 'mut' : 'sal';
  vis('sal', where === 'sal'); vis('mut', where === 'mut');
  dyn.aGlow.visible = where === 'sal'; dyn.kBeam.visible = dyn.kGlow.visible = where === 'mut';
  for (const c of Object.values(cast)) c.hide();
  const cards = [dyn.c30, dyn.c30q, dyn.pad, dyn.phone, dyn.watch, dyn.plate, dyn.cmp, ...dyn.icons, dyn.lag, dyn.old, dyn.film, dyn.q];
  for (const m of cards) { m.visible = false; m.quaternion.copy(cam.quaternion); }
  const A = (w, n) => W(w, n) - 2 / FPS;
  const bl = (seed, ...swaps) => blinkAt(t, seed, swaps, FPS);
  const RT = V(1, 0, 0).applyQuaternion(cam.quaternion), UP = V(0, 1, 0).applyQuaternion(cam.quaternion);
  let look, grade = [1, 1, 1], face = [1, .985, .97];
  const tint = () => face.map((v, i) => v / grade[i]);
  const headAt = (x, z, r, u, y = 1.49) => V(x, y, z).addScaledVector(RT, r).addScaledVector(UP, u);

  if (where === 'sal') {
    grade = [1.0, .99, 1.02];
    const H = cast.kahraman, F = cast.arkadas, loop = t >= A('"Peki');
    const k = Math.floor(t * 15); if (k !== dyn.tvK) { dyn.tvK = k; drawCity(dyn.tvG, 768, 432, k); dyn.tvT.needsUpdate = true; }
    const inHook = t < A('Bakın,'), L2 = !inHook && t < A('Arkadaşın'), L3 = t >= A('Arkadaşın') && t < A('Sonra'), L4 = t >= A('Sonra') && t < A('En'), L5 = t >= A('En') && t < A('Oysa');
    const L12 = t >= A('Bedeli') && t < A('Üstelik'), L13 = t >= A('Üstelik') && t < A('Çoğu'), L14 = t >= A('Çoğu') && t < A('Arkadaşın', 2), L15 = t >= A('Arkadaşın', 2);
    // ---- you, with the pad
    const play = { armL: [60, -70], armR: [60, -70] };
    let hp = { expr: 'smile', look: -.2, lookY: .1, ...play, blink: bl(1, A('sadece'), A('kare?'), A('Bakın,'), A('Arkadaşın'), A('En'), A('Bedeli'), A('tuşa'), A('Üstelik'), A('"Peki')) };
    if (inHook) hp = t < A('kare?') ? { ...hp, expr: 'grin', gazeX: -.3, brow: .6 } : { ...hp, expr: 'surprised', brow: 1, mouth: .5, look: .4 };
    if (L2) hp = { ...hp, expr: 'grin', look: -.3, gazeY: .3, brow: .6, bob: Math.sin(t * 10) * 2 };
    if (L3 || L4) hp = { ...hp, expr: L4 ? 'smug' : 'neutral', look: .6, lid: .35 };
    if (L5) hp = { ...hp, expr: 'angry', brow: -.5, look: .7, lid: 0 };
    if (L12) hp = t > A('geç') ? { ...hp, expr: 'worried', brow: .8, look: -.2, sweat: 1 } : { ...hp, expr: 'focused', look: -.2, lid: .3 };
    if (L13) hp = { ...hp, expr: 'smile', look: -.1, lookY: .4, gazeY: 1 };
    if (L14) hp = { ...hp, expr: 'proud', look: -.1 };
    if (L15) hp = loop && t > A('kare', 4) ? { ...hp, expr: 'smug', look: .5, lid: .4, armL: [16, 10], armR: [58, -72] } : { ...hp, expr: 'smug', look: .6, lid: .3 };
    H.show(); H.place(HERO.x, 0, HERO.z, cam, tint()); H.draw({ ...hp, lit: -1, shade: COOL, rim: { color: WARM, a: .4 } }); H.castFrom(LAMPS);
    const hand = H.hand(-1) || headAt(HERO.x, HERO.z, -.1, -.5);
    if (!L13 && !L14) popCard(dyn.pad, -1, t, hand.clone().add(V(.12, .02, .05)), .9, false);
    // ---- the friend: laughs three times bigger, then goes quiet
    const talk = (a, b) => t > (typeof a === 'number' ? a : A(a)) - .04 && t < A(b) + .3;
    let fp = { expr: 'smile', look: -.4, armL: [16, 10], armR: [16, 10], blink: bl(2, A('Arkadaşın'), A('kahkaha'), A('En'), A('susuyor,'), A('"Peki')) };
    if (inHook) fp = { ...fp, expr: 'smug', lid: .35, look: -.6 };
    if (L3) fp = talk(A('otuz', 2), 'mi?"') ? { ...fp, expr: 'grin', mouth: flap(env, t), look: -.5, brow: .8, armR: [104, 28 + 10 * Math.sin(t * 12)] } : { ...fp, expr: 'laugh', laughMarks: .6, mouth: .4, bob: -Math.abs(Math.sin(t * 12)) * 5 };
    if (L4) fp = talk('"Telefonumdaki', 'altmış!"') ? { ...fp, expr: 'grin', mouth: flap(env, t), look: -.4, brow: 1, armR: [128, 24], bob: Math.sin(t * 9) * 3 } : { ...fp, expr: 'laugh', laughMarks: .9, mouth: .5 + .5 * Math.abs(Math.sin(t * 13)), bob: -Math.abs(Math.sin(t * 13)) * 10, armL: [28, -100], armR: [150, 22] };
    if (L5) fp = { ...fp, expr: 'laugh', laughMarks: 1, mouth: .6 + .4 * Math.abs(Math.sin(t * 15)), lean: -14 + Math.sin(t * 15) * 4, bob: -Math.abs(Math.sin(t * 15)) * 14, armL: [28, -100], armR: [28, -100], ...(talk('sonunda:', 'herhalde!"') ? { mouth: Math.max(.5, flap(env, t)) } : {}) };
    if (L12 || L13 || L14) fp = { ...fp, expr: L14 ? 'surprised' : 'smug', look: -.5, lid: L14 ? 0 : .3, brow: L14 ? .9 : .2, mouth: L14 ? .4 : 0 };
    if (L15) fp = t < A('"Peki') ? { ...fp, expr: t > A('susuyor,') ? 'surprised' : 'focused', look: -.5, brow: .7, mouth: t > A('susuyor,') ? .25 : 0, armL: [148, -128] }
      : (t > A('"Peki') - .04 && t < A('kare', 4) + .3) ? { ...fp, expr: 'smug', mouth: flap(env, t), look: -.5, lid: .2, brow: .6, armR: [104, 28 + 10 * Math.sin(t * 12)] } : { ...fp, expr: 'grin', look: -.5, armR: [104, 30] };
    F.show(); F.place(FRI.x, 0, FRI.z, cam, tint()); F.draw({ ...fp, lit: -1, shade: COOL, rim: { color: WARM, a: .4 } }); F.castFrom(LAMPS);
    // ---- cards
    if (inHook && t > A('otuz')) popCard(dyn.c30, A('otuz'), t, V(.25, 1.75, -2.2), .9);
    if (L3 && t > A('otuz', 2)) popCard(dyn.c30q, A('otuz', 2), t, headAt(FRI.x, FRI.z, -.34, .42), .55);
    if (L4 && t > A('altmış!"') - .15) popCard(dyn.phone, A('altmış!"') - .15, t, headAt(FRI.x, FRI.z, -.32, .32), .62);
    if (L12 && t > A('tuşa')) popCard(dyn.lag, A('tuşa'), t, headAt(HERO.x, HERO.z, 0, .72), .6);
    if (L13 && t > A('önceki')) popCard(dyn.old, A('önceki'), t, V(0, 2.35, -1.8), 1.0);
    if (L14 && t > A('sinema')) popCard(dyn.film, A('sinema'), t, V(0, 1.5, -2.25), 1.0);
    if (loop && t > A('kare', 4)) popCard(dyn.q, A('kare', 4), t, V(.05, 2.25, -1.6), 1.1);
    const f = (t > W('sadece') && t < W('kare?')) || L14 ? TV : L3 || L4 || L15 ? V(FRI.x, 1.5, FRI.z) : V(HERO.x, 1.5, HERO.z);
    look = { focus: cam.position.distanceTo(f), coc: 4, range: 3, sat: 1.22, lift: [.085, .085, .15], bloom: .85, vignette: .22 };
  } else {
    grade = [1.01, 1.0, 1.01];
    const C = cast.asci;
    const L6 = t < A('Saniyede'), L7 = t >= A('Saniyede') && t < A('Altmış', 2), L8 = t >= A('Altmış', 2) && t < A('O'), L9 = t >= A('O') && t < A('Rockstar');
    const L10 = t >= A('Rockstar') && t < A('Yani'), L11 = t >= A('Yani');
    let cp2 = { expr: 'focused', look: .2, lookY: -.3, gazeY: -.6, armL: [70, 40 + 20 * Math.sin(t * 16)], armR: [70, 40 - 20 * Math.sin(t * 16)], blink: bl(3, A('aşçı'), A('Saniyede'), A('Altmış', 2), A('yarıya'), A('O'), A('Rockstar'), A('Yani')) };
    if (L6 && t < A('aşçı')) cp2 = { ...cp2, expr: 'smile', look: .1, lookY: 0, gazeY: 0, armL: [16, 10], armR: [16, 10] };
    if (L7) cp2 = { ...cp2, expr: 'focused', lid: .3 };
    if (L8) cp2 = { ...cp2, expr: 'worried', brow: .9, sweat: 1, lid: 0, armL: [70, 40 + 40 * Math.sin(t * 30)], armR: [70, 40 - 40 * Math.sin(t * 30)], bob: Math.sin(t * 30) * 3 };
    if (L9) cp2 = { ...cp2, expr: 'focused', lid: .25 };
    if (L10) cp2 = { ...cp2, expr: 'proud', look: 0, lookY: 0, gazeY: 0, lid: .1, armL: [104, 28], armR: [104, 28] };
    if (L11) cp2 = { ...cp2, expr: 'smug', look: 0, lookY: 0, gazeY: 0, lid: .35, armL: [30, -100], armR: [30, -100] };
    C.show(); C.place(200 + COOK.x, 0, COOK.z, cam, tint()); C.draw({ ...cp2, lit: 1, shade: COOL, rim: { color: WARM, a: .4 } }); C.castFrom(LAMPK);
    const ch = (r, u) => headAt(200 + COOK.x, COOK.z, r, u, 1.55);
    // plates: one being filled
    const n = L6 ? (t > A('sıfırdan') ? 2 : 0) : L7 ? 3 : L8 ? 2 : L9 ? 1 + [['sokaklar,'], ['arabalar,'], ['ışık'], ['gölge']].filter(([w]) => t > A(w)).length + (t > A('gölge') + .3 ? 1 : 0) : 6;
    if (!L11 && (t > A('sıfırdan') || !L6)) { dyn.plate.userData.set(n); popCard(dyn.plate, L6 ? A('sıfırdan') : -1, t, V(200, 1.3, -.95), L10 ? 1.1 : .9, false); }
    if (L7 || L8) { const ms = L7 ? 33 : 16, sp = L7 ? 6 : 13; dyn.watch.userData.set(ms, ((t * sp) % 6.283)); popCard(dyn.watch, L7 ? A('otuz', 4) - .1 : A('Altmış', 2), t, L7 ? V(200.55, 1.95, -.95) : ch(.4, .5), L7 ? .75 : .6, !L7); }
    if (L9) [['sokaklar,', -.32], ['arabalar,', -.11], ['ışık', .11], ['gölge', .32]].forEach(([w, dx], i) => {
      if (t < A(w)) return; const fly = ramp(t, A(w), A(w) + .35);
      if (fly < 1) { popCard(dyn.icons[i], A(w), t, V(200 + dx, 1.9 - fly * .55, -.95), .7 * (1 - .5 * fly), false); }
    });
    if (L11) popCard(dyn.cmp, A('Yani') + .05, t, V(200, 1.85, -.95), 1.0, false);
    const f = L8 ? V(200, 1.6, COOK.z) : V(200, 1.25, -1.0);
    look = { focus: cam.position.distanceTo(f), coc: 4, range: 3, sat: 1.22, lift: [.085, .085, .15], bloom: .85, vignette: .22 };
  }
  look.tint = grade;
  look.blur = cp.moving > .15 ? 12 : 0;
  return look;
}
