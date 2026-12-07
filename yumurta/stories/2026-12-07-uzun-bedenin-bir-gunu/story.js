// Bedeninin bir günü: sabahtan geceye 6 tuhaf şey. Demek O Yüzden uzun yatay video (yumurta stili, 16:9), 7 Aralık 2026.
// Format: bir günün hikâyesi. Tür: derinlik (Shorts konuları: sabah boy, yemek uykusu, beyaz saç, kellik, ağlayınca burun, sivrisinek).
// Bilgiler ve kaynaklar SCRIPT.md'de. Gerçek araştırmacılar ÇİZİLMEZ; laboratuvarda yalnızca katılımcılar var.
// Setler (x ekseninde 100 m arayla, set değişirken kamera whip yapar):
//   EV (x=0): yatak odası (yatak, komodinde çalar saat, sabah güneşli pencere), kapı pervazı + boy çizgisi cetveli,
//             sağda salon (kanepe, sehpa, televizyon); 5. bölümde gece.
//   OFİS (x=100): masa, yemek kabı, bilgisayar, duvar saati 13:30, şehir manzaralı pencere; patron.
//   BERBER (x=200): ayna (aynada yansıma çizimi), tezgâh, berber koltuğu, berber direği, vitrin; berber usta.
//   LAB (x=300): duvar monitörü (deney çizimleri), masada omurga modeli, sinek tüpleri, sağda sivrisinek koku düzeneği; katılımcılar.
//   BALKON (x=400): gece, ampul dizisi, korkuluk, uzakta şehir ve ay, çay masası; komşu.
// Zamanlama: her olay satıra ve satırdaki kelimeye bağlıdır (LS, LE, WI, WF); saniye elle yazılmaz.
import * as THREE from 'three';
import { stoneTex, woodTex, tileTex, painted, flat, rng } from '/engine/src/paint.js';
import { Toon, PLUM, flap, blinkAt } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { glow } from '/engine/src/fx.js';
import { Parcaciklar } from '/engine/src/parcacik.js';
import { kapakFontlari, kapakYazisi } from '/lib/kapak.js';

export const NAME = '2026-12-07-uzun-bedenin-bir-gunu';
export const ASPECT = '16:9';
export const FPS = 30;
export let DUR = 480;
export const CUES = [];

const S = smoother;
const clamp01 = x => Math.max(0, Math.min(1, x));
const lerpN = (a, b, k) => a + (b - a) * k;
const V = (...a) => new THREE.Vector3(...a);
const HDR = (r, g, b) => new THREE.Color().setRGB(r, g, b);
const backOut = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2;
const CREAM = '#fbf7ee', RED = '#e2463f', YEL = '#f2c23a', TEAL = '#3fb8a8', BLUE = '#3f86d6', GREEN = '#4ac86a', PINK = '#f4a3b8', ORANGE = '#f08a3a', GRAY = '#b9b2c6';
const FONT = '"Arial Black", "Segoe UI Black", "Noto Sans", sans-serif';
let PF, cast = {}, dyn = { cards: [] }, sets = {};
const OX = { ev: 0, ofis: 100, berber: 200, lab: 300, balkon: 400 };
const SETN = ['ev', 'ofis', 'berber', 'lab', 'balkon'];

// ---------------------------------------------------------------- time helpers (line / word of the script)
let WORDS = [], LF = [], LN = [];
const LS = i => WORDS[LF[i]].start;
const LE = i => WORDS[LF[i] + LN[i] - 1].end;
const WI = (i, k) => WORDS[LF[i] + (k < 0 ? LN[i] + k : k)].start;
const norm = s => s.toLocaleLowerCase('tr-TR').replace(/[^a-zçğıöşüâîû0-9]/g, '');
const WF = (i, s, n = 1) => { const q = norm(s); for (let k = 0; k < LN[i]; k++) if (norm(WORDS[LF[i] + k].word).startsWith(q) && --n === 0) return WORDS[LF[i] + k].start; return LS(i); };
const inL = (t, a, b = a) => t >= LS(a) - .15 && t < (b + 1 < LN.length ? LS(b + 1) - .15 : DUR);
const SEC0 = [11, 32, 54, 75, 93, 109, 127];
const secOf = t => { let s = 0; for (let k = 0; k < SEC0.length; k++) if (t >= LS(SEC0[k]) - .15) s = k + 1; return s; };   // 0 intro, 1..6, 7 outro
const CLOCKS = [['07:00', 'SABAH'], ['13:30', 'ÖĞLE'], ['17:00', 'AKŞAMÜSTÜ'], ['17:20', 'HÂLÂ BERBERDE'], ['21:00', 'AKŞAM'], ['23:00', 'GECE']];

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
function sign(g, w, h, draw, pos, { pw = 512, ry = 0, lit = true } = {}) {
  const c = document.createElement('canvas'); c.width = pw; c.height = Math.round(pw * h / w); draw(c.getContext('2d'), c.width, c.height);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), lit ? new THREE.MeshLambertMaterial({ map: t, transparent: true }) : new THREE.MeshBasicMaterial({ map: t, transparent: true }));
  m.position.set(...pos); m.rotation.y = ry; m.userData.noShadow = true; g.add(m); return m;
}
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
const lamp = c => new THREE.MeshBasicMaterial({ color: c });
function fitText(c, s, maxW, size, weight = 900) { let fs = size; c.font = `${weight} ${fs}px ${FONT}`; const m = c.measureText(s).width; if (m > maxW) { fs *= maxW / m; c.font = `${weight} ${fs}px ${FONT}`; } return fs; }
function inkText(c, s, x, y, size, fill = '#ffffff', { maxW = 1e9, align = 'center', stroke = PLUM, lw = .18 } = {}) {
  c.save(); c.textAlign = align; c.textBaseline = 'middle'; c.lineJoin = 'round';
  const fs = fitText(c, s, maxW, size); if (stroke) { c.strokeStyle = stroke; c.lineWidth = fs * lw; c.strokeText(s, x, y); }
  c.fillStyle = fill; c.fillText(s, x, y); c.restore(); return fs;
}
function arrow(c, x0, y0, x1, y1, col = RED, w = 10) {
  const a = Math.atan2(y1 - y0, x1 - x0); c.save(); c.lineCap = c.lineJoin = 'round';
  for (const [lw, cc] of [[w + 8, PLUM], [w, col]]) { c.strokeStyle = cc; c.lineWidth = lw; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1);
    c.moveTo(x1, y1); c.lineTo(x1 - Math.cos(a - .5) * w * 3, y1 - Math.sin(a - .5) * w * 3); c.moveTo(x1, y1); c.lineTo(x1 - Math.cos(a + .5) * w * 3, y1 - Math.sin(a + .5) * w * 3); c.stroke(); }
  c.restore();
}
function cross(c, x, y, r, a = 1) {
  if (a <= 0) return; c.save(); c.globalAlpha *= clamp01(a); c.lineCap = 'round';
  for (const [lw, col] of [[r * .42, PLUM], [r * .26, '#ff4a3f']]) { c.strokeStyle = col; c.lineWidth = lw; c.beginPath(); c.moveTo(x - r, y - r); c.lineTo(x + r, y + r); c.moveTo(x + r, y - r); c.lineTo(x - r, y + r); c.stroke(); }
  c.restore();
}
function tick(c, x, y, r, ok) {
  c.save(); c.lineCap = c.lineJoin = 'round';
  for (const [lw, col] of [[r * .5, PLUM], [r * .26, ok ? GREEN : '#ff4a3f']]) { c.strokeStyle = col; c.lineWidth = lw; c.beginPath();
    if (ok) { c.moveTo(x - r * .6, y); c.lineTo(x - r * .15, y + r * .45); c.lineTo(x + r * .65, y - r * .5); } else { c.moveTo(x - r * .5, y - r * .5); c.lineTo(x + r * .5, y + r * .5); c.moveTo(x + r * .5, y - r * .5); c.lineTo(x - r * .5, y + r * .5); }
    c.stroke(); }
  c.restore();
}
function personAt(c, x, y, r, col = BLUE, a = 1) {
  c.save(); c.globalAlpha *= a; c.fillStyle = col; c.strokeStyle = PLUM; c.lineWidth = r * .16;
  c.beginPath(); c.roundRect(x - r * .55, y - r * .1, r * 1.1, r * 1.3, r * .45); c.fill(); c.stroke();
  c.fillStyle = '#ffffff'; c.beginPath(); c.ellipse(x, y - r * .62, r * .55, r * .5, 0, 0, 6.29); c.fill(); c.stroke();
  c.fillStyle = PLUM; for (const d of [-.2, .2]) { c.beginPath(); c.arc(x + d * r, y - r * .6, r * .07, 0, 6.29); c.fill(); }
  c.restore();
}

// ---------------------------------------------------------------- small drawings (screens, charts)
// spine: 5 vertebrae with 4 blue discs; sq 0..1 squeezes the discs (water drops leave)
function spineAt(c, x, y, h, sq = 0, ph = 0) {
  c.save(); c.translate(x, y); c.lineJoin = 'round';
  const vh = h * .13, dh0 = h * .075, dh = dh0 * (1 - .45 * sq), w = h * .36;
  let yy = -h * .5 + (dh0 - dh) * 2;
  for (let k = 0; k < 5; k++) {
    c.fillStyle = '#f4ead6'; c.strokeStyle = PLUM; c.lineWidth = h * .014; c.beginPath(); c.roundRect(-w / 2, yy, w, vh, vh * .3); c.fill(); c.stroke();
    c.beginPath(); c.roundRect(w / 2 - 2, yy + vh * .25, w * .32, vh * .5, vh * .2); c.fill(); c.stroke();
    yy += vh;
    if (k < 4) {
      c.fillStyle = '#7fc4f0'; c.beginPath(); c.ellipse(0, yy + dh / 2, w * .48, dh / 2, 0, 0, 6.29); c.fill(); c.stroke();
      if (sq > .15) for (const s of [-1, 1]) { const d = ((ph * .7 + k * .23) % 1); c.globalAlpha = sq * (1 - d); c.fillStyle = '#5ab0f0';
        c.beginPath(); c.arc(s * (w * .55 + d * w * .5), yy + dh / 2 + d * h * .05, h * .018, 0, 6.29); c.fill(); c.globalAlpha = 1; }
      yy += dh;
    }
  }
  c.restore();
}
function astroAt(c, x, y, r) {
  c.save(); c.translate(x, y); c.strokeStyle = PLUM; c.lineWidth = r * .08; c.fillStyle = '#f2f4fa';
  c.beginPath(); c.roundRect(-r * .55, -r * .2, r * 1.1, r * 1.4, r * .35); c.fill(); c.stroke();
  c.beginPath(); c.arc(0, -r * .65, r * .55, 0, 6.29); c.fill(); c.stroke();
  c.fillStyle = '#3a4a8a'; c.beginPath(); c.ellipse(0, -r * .62, r * .38, r * .28, 0, 0, 6.29); c.fill(); c.stroke();
  c.fillStyle = 'rgba(255,255,255,.7)'; c.beginPath(); c.ellipse(-r * .14, -r * .7, r * .1, r * .06, -.4, 0, 6.29); c.fill();
  c.fillStyle = RED; c.fillRect(-r * .3, r * .1, r * .2, r * .14);
  c.restore();
}
function stomachBrain(c, x, y, r, xo = 0) {
  c.save(); c.translate(x, y); c.lineJoin = 'round'; c.strokeStyle = PLUM; c.lineWidth = r * .06;
  c.fillStyle = PINK; c.beginPath(); c.ellipse(-r * 1.1, -r * .55, r * .6, r * .42, 0, 0, 6.29); c.fill(); c.stroke();
  inkText(c, 'BEYİN', -r * 1.1, -r * 1.2, r * .22, PLUM, { stroke: null });
  c.fillStyle = '#f0a070'; c.beginPath(); c.moveTo(r * .6, -r * .2); c.bezierCurveTo(r * 1.6, -r * .5, r * 1.8, r * .7, r * 1.0, r * .75); c.bezierCurveTo(r * .5, r * .8, r * .7, r * .2, r * .6, -r * .2); c.fill(); c.stroke();
  inkText(c, 'MİDE', r * 1.15, r * 1.05, r * .22, PLUM, { stroke: null });
  arrow(c, -r * .5, -r * .3, r * .5, r * .2, RED, r * .1);
  inkText(c, 'KAN?', 0, -r * .5, r * .26, RED, { stroke: null });
  cross(c, 0, 0, r * .55, xo);
  c.restore();
}
function curve(c, x, y, w, h, k, dip = true) {
  c.save(); c.strokeStyle = PLUM; c.lineWidth = 6; c.beginPath(); c.moveTo(x, y); c.lineTo(x, y + h); c.lineTo(x + w, y + h); c.stroke();
  ['07', '13', '19'].forEach((s, i) => inkText(c, s, x + w * (.08 + i * .42), y + h + 28, 26, PLUM, { stroke: null }));
  c.strokeStyle = BLUE; c.lineWidth = 12; c.lineCap = 'round'; c.beginPath();
  const n = Math.max(2, Math.round(60 * clamp01(k)));
  for (let i = 0; i <= n; i++) { const u = i / 60, X = x + u * w; let v = .2 + .55 * Math.sin(u * Math.PI * .9); if (dip) v -= .28 * Math.exp(-(((u - .55) / .09) ** 2)); const Y = y + h - v * h; i ? c.lineTo(X, Y) : c.moveTo(X, Y); }
  c.stroke(); c.restore();
}
function barsAt(c, x, y, w, h, items, k, unit = null, max = 100) {
  const bw = w / items.length * .55;
  items.forEach(([lab, v, col], i) => {
    const cx = x + (i + .5) * w / items.length, bh = h * .7 * (v / max) * backOut(clamp01(k * 1.15 - i * .12));
    c.fillStyle = col; c.strokeStyle = PLUM; c.lineWidth = 8; c.beginPath(); c.roundRect(cx - bw / 2, y + h * .8 - bh, bw, Math.max(2, bh), 12); c.fill(); c.stroke();
    if (unit != null && k > .3) inkText(c, `${v}${unit}`, cx, y + h * .8 - bh - h * .08, h * .1, PLUM, { stroke: null });
    inkText(c, lab, cx, y + h * .9, h * .075, PLUM, { stroke: null, maxW: w / items.length * .95 });
  });
}
// hair follicle: root bulb with pigment cells (dep 0..1 empties them), strand going up (col)
function follicleAt(c, x, y, h, dep = 0, strand = '#3a2a24', tipCol = null, shrink = 0) {
  c.save(); c.translate(x, y); c.lineJoin = 'round';
  const s = 1 - .55 * shrink;
  c.fillStyle = '#f6d2c0'; c.fillRect(-h * .5, -h * .12, h, h * .62);                      // skin
  c.fillStyle = '#f0b8a0'; c.fillRect(-h * .5, -h * .12, h, h * .05);
  c.strokeStyle = PLUM; c.lineWidth = h * .012; c.beginPath(); c.moveTo(-h * .5, -h * .12); c.lineTo(h * .5, -h * .12); c.stroke();
  // sheath
  c.fillStyle = '#f9e4da'; c.beginPath(); c.roundRect(-h * .09 * s, -h * .12, h * .18 * s, h * .4 * s + h * .05, h * .05); c.fill(); c.stroke();
  // bulb
  c.fillStyle = '#ffd9c8'; c.beginPath(); c.ellipse(0, h * .3 * s, h * .13 * s, h * .1 * s, 0, 0, 6.29); c.fill(); c.stroke();
  const R = rng(5); for (let k = 0; k < 9; k++) { const a = R() * 6.28, rr = R() * h * .08 * s; if (k / 9 < dep) continue; c.fillStyle = '#6a3a24';
    c.beginPath(); c.arc(Math.cos(a) * rr, h * .3 * s + Math.sin(a) * rr * .6, h * .022 * s, 0, 6.29); c.fill(); }
  // the strand
  c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = h * .07 * s + 6; c.beginPath(); c.moveTo(0, h * .25 * s); c.lineTo(0, -h * .62); c.stroke();
  c.strokeStyle = strand; c.lineWidth = h * .07 * s; c.beginPath(); c.moveTo(0, h * .25 * s); c.lineTo(0, -h * .62); c.stroke();
  if (tipCol) { c.strokeStyle = tipCol; c.beginPath(); c.moveTo(0, -h * .38); c.lineTo(0, -h * .62); c.stroke(); }
  c.restore();
}
function mouseAt(c, x, y, r, white = 0) {
  c.save(); c.translate(x, y); c.strokeStyle = PLUM; c.lineWidth = r * .08;
  const col = `rgb(${Math.round(lerpN(58, 246, white))},${Math.round(lerpN(48, 244, white))},${Math.round(lerpN(56, 240, white))})`;
  c.fillStyle = col; c.beginPath(); c.ellipse(0, 0, r, r * .62, 0, 0, 6.29); c.fill(); c.stroke();
  c.beginPath(); c.ellipse(-r * .95, -r * .2, r * .45, r * .38, 0, 0, 6.29); c.fill(); c.stroke();
  for (const dx of [-1.05, -.7]) { c.fillStyle = '#f4a3b8'; c.beginPath(); c.arc(r * dx, -r * .62, r * .2, 0, 6.29); c.fill(); c.stroke(); }
  c.fillStyle = PLUM; c.beginPath(); c.arc(-r * 1.15, -r * .25, r * .07, 0, 6.29); c.fill();
  c.strokeStyle = '#f4a3b8'; c.lineWidth = r * .1; c.beginPath(); c.moveTo(r * .95, r * .1); c.quadraticCurveTo(r * 1.6, -r * .3, r * 1.8, r * .3); c.stroke();
  c.restore();
}
// head from above: crown thinning (k), back of the head dense
function headTop(c, x, y, r, k = 0, mv = 0) {
  c.save(); c.translate(x, y);
  c.fillStyle = '#f6dcc8'; c.strokeStyle = PLUM; c.lineWidth = r * .05; c.beginPath(); c.ellipse(0, 0, r * .78, r, 0, 0, 6.29); c.fill(); c.stroke();
  inkText(c, 'ALIN', 0, -r * 1.18, r * .14, PLUM, { stroke: null }); inkText(c, 'ENSE', 0, r * 1.18, r * .14, PLUM, { stroke: null });
  const R = rng(9);
  for (let n = 0; n < 420; n++) { const a = R() * 6.283, rr = Math.sqrt(R()), px = Math.cos(a) * rr * r * .74, py = Math.sin(a) * rr * r * .95;
    const top = Math.exp(-((px / (r * .38)) ** 2 + ((py + r * .05) / (r * .45)) ** 2)), front = Math.exp(-((px / (r * .5)) ** 2 + ((py + r * .85) / (r * .22)) ** 2));
    const thin = Math.min(1, (top + front * .8) * 1.4) * k; if (R() < thin) continue;
    c.strokeStyle = '#3a2a24'; c.lineWidth = r * .022; c.beginPath(); c.moveTo(px, py); c.lineTo(px + r * .03, py + r * .05); c.stroke(); }
  if (mv > 0) { const p0 = [0, r * .8], p1 = [0, -r * .05], u = clamp01(mv); arrow(c, p0[0] + r * .45, p0[1], p1[0] + r * .4, p1[1], GREEN, r * .05);
    for (let j = 0; j < 12; j++) { const R2 = rng(j + 30), px = (R2() - .5) * r * .45, py = (R2() - .5) * r * .4 + lerpN(p0[1], p1[1], u); c.strokeStyle = '#2a1a14'; c.lineWidth = r * .03; c.beginPath(); c.moveTo(px, py); c.lineTo(px + r * .03, py + r * .06); c.stroke(); } }
  c.restore();
}
function mosqAt(c, x, y, r, ph = 0, ko = 0) {
  c.save(); c.translate(x, y); c.strokeStyle = PLUM; c.lineWidth = r * .07; c.lineCap = 'round';
  const fl = Math.sin(ph * 40) * .25;
  c.fillStyle = 'rgba(220,235,255,.8)'; for (const s of [-1, 1]) { c.beginPath(); c.ellipse(r * .1, -r * .45, r * .55, r * .2, s * (.5 + fl), 0, 6.29); c.fill(); c.stroke(); }
  c.fillStyle = '#4a4a58'; c.beginPath(); c.ellipse(r * .45, 0, r * .55, r * .17, .15, 0, 6.29); c.fill(); c.stroke();
  c.beginPath(); c.arc(-r * .2, -r * .02, r * .2, 0, 6.29); c.fill(); c.stroke();
  c.beginPath(); c.arc(-r * .48, -r * .05, r * .14, 0, 6.29); c.fill(); c.stroke();
  c.beginPath(); c.moveTo(-r * .6, 0); c.lineTo(-r * 1.15, r * .18); c.stroke();
  for (const s of [-1, 1]) { c.beginPath(); c.moveTo(-r * .5, -r * .12); c.lineTo(-r * .85, -r * .45 * s - r * .1); c.stroke(); }
  for (let k = 0; k < 3; k++) { c.beginPath(); c.moveTo(-r * .15 + k * r * .15, r * .1); c.lineTo(-r * .3 + k * r * .25, r * .7); c.lineTo(-r * .45 + k * r * .3, r * .85); c.stroke(); }
  if (ko > 0) cross(c, -r * .8, -r * .35, r * .22, ko);
  c.restore();
}
function sockAt(c, x, y, r, col = '#f6e6d0', glowK = 0) {
  c.save(); c.translate(x, y); c.strokeStyle = PLUM; c.lineWidth = r * .1; c.fillStyle = col;
  if (glowK > 0) { c.save(); c.globalAlpha = glowK * .5; c.fillStyle = YEL; c.beginPath(); c.arc(0, 0, r * 1.5, 0, 6.29); c.fill(); c.restore(); c.fillStyle = col; }
  c.beginPath(); c.roundRect(-r * .35, -r, r * .7, r * 1.5, r * .2); c.fill(); c.stroke();
  c.beginPath(); c.roundRect(-r * .35, r * .2, r * 1.0, r * .5, r * .25); c.fill(); c.stroke();
  c.restore();
}
function eyeNose(c, x, y, r, flow = 0, over = 0, ph = 0) {
  c.save(); c.translate(x, y); c.lineJoin = c.lineCap = 'round';
  // face profile (front view, half)
  c.fillStyle = '#ffffff'; c.strokeStyle = PLUM; c.lineWidth = r * .05; c.beginPath(); c.ellipse(0, r * .2, r * 1.4, r * 1.5, 0, 0, 6.29); c.fill(); c.stroke();
  // eye
  c.fillStyle = '#ffffff'; c.beginPath(); c.ellipse(r * .55, -r * .35, r * .42, r * .25, 0, 0, 6.29); c.fill(); c.stroke();
  c.fillStyle = PLUM; c.beginPath(); c.arc(r * .6, -r * .35, r * .13, 0, 6.29); c.fill();
  // duct: puncta (inner corner) -> sac -> nose
  const P = [[r * .14, -r * .38], [-r * .02, -r * .3], [-r * .05, r * .05], [-r * .08, r * .5]];
  c.strokeStyle = '#7fc4f0'; c.lineWidth = r * .1; c.beginPath(); P.forEach(([px, py], i) => i ? c.lineTo(px, py) : c.moveTo(px, py)); c.stroke();
  c.strokeStyle = PLUM; c.lineWidth = r * .025; c.beginPath(); P.forEach(([px, py], i) => i ? c.lineTo(px - r * .05, py) : c.moveTo(px - r * .05, py)); c.stroke();
  c.beginPath(); P.forEach(([px, py], i) => i ? c.lineTo(px + r * .05, py) : c.moveTo(px + r * .05, py)); c.stroke();
  // nose
  c.strokeStyle = PLUM; c.lineWidth = r * .05; c.beginPath(); c.moveTo(-r * .2, -r * .3); c.quadraticCurveTo(-r * .05, r * .5, -r * .3, r * .65); c.quadraticCurveTo(-r * .45, r * .75, -r * .6, r * .62); c.stroke();
  // drops moving along the duct
  if (flow > 0) { const n = Math.round(2 + flow * 6); for (let k = 0; k < n; k++) { const u = (ph * (.4 + flow) + k / n) % 1, seg = u * 3, i = Math.min(2, Math.floor(seg)), f = seg - i;
    const px = lerpN(P[i][0], P[i + 1][0], f), py = lerpN(P[i][1], P[i + 1][1], f); c.fillStyle = '#3a9ae8'; c.beginPath(); c.arc(px, py, r * .045, 0, 6.29); c.fill(); }
    if (flow > .6) { c.fillStyle = '#3a9ae8'; c.beginPath(); c.ellipse(-r * .38, r * .72 + (ph % 1) * r * .25, r * .05, r * .08, 0, 0, 6.29); c.fill(); } }
  if (over > 0) for (let k = 0; k < 3; k++) { const u = (ph * .6 + k / 3) % 1; c.globalAlpha = over; c.fillStyle = '#3a9ae8'; c.beginPath(); c.ellipse(r * .75, -r * .1 + u * r * .9, r * .05, r * .08, 0, 0, 6.29); c.fill(); c.globalAlpha = 1; }
  c.restore();
}
// one universal drawing: monitor in the lab + chart on the overlay
function drawViz(c, w, h, mode, k = 1, ph = 0) {
  const M = Math.round(mode), cx = w / 2, cy = h / 2, u = Math.min(w, h);
  if (M === 0) { inkText(c, 'BEDENİN', cx, cy - u * .1, u * .14, TEAL, { stroke: null }); inkText(c, 'LABORATUVARI', cx, cy + u * .08, u * .09, '#bfe8ff', { stroke: null }); }
  else if (M === 1) { spineAt(c, cx - w * .12, cy, u * .86, k, ph); inkText(c, k > .3 ? 'GÜN İÇİNDE' : 'SABAH', cx + w * .26, cy - u * .1, u * .085, k > .3 ? RED : GREEN, { stroke: null }); inkText(c, k > .3 ? 'DİSKLER İNCELİR' : 'DİSKLER DOLU', cx + w * .26, cy + u * .04, u * .06, '#5a5070', { stroke: null, maxW: w * .4 }); }
  else if (M === 2) { const x = w * .12, y = h * .14, W = w * .78, H = h * .62; c.strokeStyle = PLUM; c.lineWidth = 6; c.beginPath(); c.moveTo(x, y); c.lineTo(x, y + H); c.lineTo(x + W, y + H); c.stroke();
    c.fillStyle = 'rgba(242,194,58,.45)'; c.fillRect(x + 4, y, W * .12, H);
    c.strokeStyle = RED; c.lineWidth = 12; c.lineCap = 'round'; c.beginPath(); const n = Math.round(50 * clamp01(k));
    for (let i = 0; i <= n; i++) { const q = i / 50, v = .54 * (1 - Math.exp(-q / .05)) + .46 * q; const X = x + q * W, Y = y + H * .1 + v * H * .7; i ? c.lineTo(X, Y) : c.moveTo(X, Y); } c.stroke();
    inkText(c, 'BOY', x - 5, y - 22, u * .06, PLUM, { stroke: null, align: 'left' }); inkText(c, 'KALKIŞ', x + W * .06, y + H + 30, u * .05, PLUM, { stroke: null }); inkText(c, 'AKŞAM', x + W * .92, y + H + 30, u * .05, PLUM, { stroke: null });
    if (k > .4) inkText(c, 'İLK SAAT: %54', x + W * .42, y + H * .25, u * .075, RED, { stroke: null }); if (k > .8) inkText(c, '-19 mm', x + W * .8, y + H * .62, u * .08, PLUM, { stroke: null }); }
  else if (M === 3) { astroAt(c, cx - w * .14, cy + h * .08, u * .22 * (1 + .03 * k)); arrow(c, cx + w * .12, cy + h * .3, cx + w * .12, cy - h * .28 - k * h * .04, GREEN, u * .02); inkText(c, '%3', cx + w * .3, cy, u * .2, GREEN); }
  else if (M === 4) { stomachBrain(c, cx, cy + h * .06, u * .3, k); }
  else if (M === 5) { curve(c, w * .1, h * .12, w * .8, h * .62, k); if (k > .7) { inkText(c, 'ÇUKUR', w * .54, h * .64, u * .07, RED, { stroke: null }); inkText(c, 'ÖĞLE YEMEĞİ YOK', cx, h * .06, u * .055, '#5a5070', { stroke: null }); } }
  else if (M === 6) { barsAt(c, w * .06, h * .05, w * .88, h * .9, [['PROTEİN', 90, RED], ['TUZ', 80, BLUE], ['ŞEKER', 10, YEL]], k); inkText(c, 'UYKU ARTIŞI', cx, h * .1, u * .06, '#5a5070', { stroke: null }); }
  else if (M === 7) { barsAt(c, w * .1, h * .05, w * .8, h * .9, [['HAFİF ÖĞLE (305 kcal)', 40, GREEN], ['AĞIR ÖĞLE (922 kcal)', 85, RED]], k); inkText(c, 'ŞERİTTEN KAYMA', cx, h * .1, u * .06, '#5a5070', { stroke: null }); }
  else if (M === 8) { follicleAt(c, cx, cy + h * .02, u * .8, k, k > .6 ? '#f6f2ea' : '#3a2a24', k > .6 ? null : null); inkText(c, k > .6 ? 'BOYASIZ TEL' : 'BOYA HÜCRELERİ', w * .78, h * .82, u * .055, PLUM, { stroke: null, maxW: w * .4 }); }
  else if (M === 9) { const bx = [cx - w * .2, cx + w * .2];
    bx.forEach((X, i) => { c.fillStyle = i ? '#ffe2cc' : '#e0f0ff'; c.strokeStyle = PLUM; c.lineWidth = 6; c.beginPath(); c.roundRect(X - w * .14, cy - h * .25, w * .28, h * .5, 30); c.fill(); c.stroke();
      inkText(c, i ? 'OLGUNLAŞMA' : 'BEKLEME', X, cy - h * .33, u * .055, PLUM, { stroke: null }); });
    for (let j = 0; j < 6; j++) { const stuck = j < Math.round(k * 4), q = stuck ? 0 : (Math.sin(ph * 1.6 + j * 1.3) + 1) / 2; const X = lerpN(bx[0], bx[1], q) + (j % 3 - 1) * w * .05, Y = cy + (Math.floor(j / 3) - .5) * h * .18;
      c.fillStyle = stuck ? GRAY : '#6a3a24'; c.beginPath(); c.arc(X, Y, u * .035, 0, 6.29); c.fill(); c.stroke(); }
    if (k > .5) inkText(c, 'SIKIŞIP KALIYOR', cx, h * .9, u * .065, RED, { stroke: null }); }
  else if (M === 10) { mouseAt(c, cx - w * .2, cy + h * .05, u * .17, 0); arrow(c, cx - w * .02, cy, cx + w * .1, cy, RED, u * .02); mouseAt(c, cx + w * .3, cy + h * .05, u * .17, k); inkText(c, 'ANİ STRES', cx + w * .04, cy - h * .25, u * .065, RED, { stroke: null }); }
  else if (M === 11) { // one strand lying: dark root side, white middle, dark again near the root
    const x0 = w * .1, x1 = w * .9, y = cy; c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = u * .06; c.beginPath(); c.moveTo(x0, y); c.lineTo(x1, y); c.stroke();
    const seg = (a, b, col) => { c.strokeStyle = col; c.lineWidth = u * .04; c.beginPath(); c.moveTo(lerpN(x0, x1, a), y); c.lineTo(lerpN(x0, x1, b), y); c.stroke(); };
    seg(0, .45, '#f6f2ea'); seg(.45, 1, '#3a2a24'); if (k > .3) seg(.2, .45, '#f6f2ea');
    inkText(c, 'UÇ', x0, y - h * .15, u * .05, PLUM, { stroke: null }); inkText(c, 'KÖK', x1, y - h * .15, u * .05, PLUM, { stroke: null });
    if (k > .5) { c.strokeStyle = GREEN; c.lineWidth = 8; c.beginPath(); c.roundRect(lerpN(x0, x1, .44), y - h * .12, (x1 - x0) * .3, h * .24, 20); c.stroke(); inkText(c, 'YENİDEN KOYU', lerpN(x0, x1, .6), y + h * .22, u * .06, GREEN, { stroke: null }); } }
  else if (M === 12) { headTop(c, cx, cy + h * .04, u * .38, .2 + .8 * k); }
  else if (M === 13) { [0, .5, 1].forEach((q, i) => follicleAt(c, w * (.2 + i * .3), cy + h * .05, u * .55, 0, '#3a2a24', null, q * k)); arrow(c, w * .1, h * .9, w * .9, h * .9, RED, u * .012); inkText(c, 'HER DÖNGÜDE', cx, h * .1, u * .06, '#5a5070', { stroke: null }); }
  else if (M === 14) { headTop(c, cx, cy + h * .04, u * .38, 1, k); }
  else if (M === 15) { barsAt(c, w * .15, h * .05, w * .7, h * .9, [['GENLER', 81, BLUE], ['DİĞER', 19, GRAY]], k, '%'); }
  else if (M === 16) { eyeNose(c, cx, cy - h * .04, u * .38, k, ph > 0 ? clamp01(k * 2 - 1) : 0, Math.abs(ph)); }
  else if (M === 17) { mosqAt(c, w * .14, cy, u * .08, ph);
    [['NEFES', '10 m+', .38, BLUE], ['ISI', 'cm', .62, ORANGE], ['TEN KOKUSU', 'yakın', .86, GREEN]].forEach(([a, b, q, col], i) => { if (k < i * .33) return; c.fillStyle = col; c.globalAlpha = .25; c.beginPath(); c.arc(w * q, cy, u * .14, 0, 6.29); c.fill(); c.globalAlpha = 1;
      inkText(c, a, w * q, cy - u * .03, u * .06, PLUM, { stroke: null, maxW: w * .22 }); inkText(c, b, w * q, cy + u * .06, u * .055, col, { stroke: null }); }); }
  else if (M === 18) { barsAt(c, w * .1, h * .05, w * .8, h * .9, [['33 NUMARA', 100, RED], ['EN AZ ÇEKEN', 1, GRAY]], k, null); sockAt(c, w * .3, h * .2, u * .07, '#f6e6d0', k); if (k > .7) inkText(c, '100 KAT', w * .62, h * .28, u * .1, RED); }
  else if (M === 19) { mosqAt(c, w * .3, cy, u * .14, ph, 1); arrow(c, w * .45, cy, w * .65, cy, GREEN, u * .02); sockAt(c, w * .78, cy, u * .1, '#f6e6d0', .8); inkText(c, 'YİNE AYNI KİŞİ', cx, h * .88, u * .065, GREEN, { stroke: null }); }
  else if (M === 20) { personAt(c, w * .35, cy + h * .08, u * .16, ORANGE); personAt(c, w * .65, cy + h * .08, u * .16, ORANGE); for (const q of [.35, .65]) mosqAt(c, w * q + u * .08, cy - h * .25 + Math.sin(ph * 3 + q * 9) * h * .03, u * .05, ph); inkText(c, 'KALITSAL', cx, h * .88, u * .07, RED, { stroke: null }); }
}
// the height marks on the door frame: mode 0 marks only, 1 mum's line glows, 2 morning mark + "UZUN", 3 hook: arrow down from morning to now
function drawMarks(c, w, h, mode, k) {
  c.fillStyle = '#f6efe0'; c.fillRect(0, 0, w, h);
  c.strokeStyle = PLUM; c.lineWidth = 6; c.strokeRect(3, 3, w - 6, h - 6);
  for (let y = 20; y < h; y += h / 40) { const big = Math.round(y / (h / 40)) % 5 === 0; c.strokeStyle = '#8a7a6a'; c.lineWidth = big ? 5 : 2; c.beginPath(); c.moveTo(0, y); c.lineTo(big ? w * .3 : w * .16, y); c.stroke(); }
  const M = Math.round(mode);
  const mark = (y, col, lab, a = 1) => { c.globalAlpha = a; c.strokeStyle = col; c.lineWidth = 12; c.beginPath(); c.moveTo(w * .05, y); c.lineTo(w * .95, y); c.stroke(); inkText(c, lab, w * .6, y - h * .035, w * .17, col, { stroke: '#ffffff', lw: .25 }); c.globalAlpha = 1; };
  for (const [y, lab] of [[.84, '8 YAŞ'], [.66, '12 YAŞ']]) mark(h * y, '#a08a7a', lab, .8);
  mark(h * .46, M === 1 ? RED : '#6a5a7a', 'AKŞAM');
  if (M >= 2) mark(h * .2, GREEN, 'SABAH');
  if (M === 3) { arrow(c, w * .25, h * .22, w * .25, h * (.22 + .2 * k), RED, w * .06); }
}
function drawClock(c, w, h, hh, mm) {
  c.fillStyle = '#ffffff'; c.strokeStyle = PLUM; c.lineWidth = w * .05; c.beginPath(); c.arc(w / 2, h / 2, w * .44, 0, 6.29); c.fill(); c.stroke();
  for (let k = 0; k < 12; k++) { const a = k / 12 * 6.283; c.lineWidth = w * .025; c.beginPath(); c.moveTo(w / 2 + Math.sin(a) * w * .36, h / 2 - Math.cos(a) * w * .36); c.lineTo(w / 2 + Math.sin(a) * w * .41, h / 2 - Math.cos(a) * w * .41); c.stroke(); }
  const am = mm / 60 * 6.283, ah = (hh % 12 + mm / 60) / 12 * 6.283; c.lineCap = 'round';
  c.lineWidth = w * .05; c.beginPath(); c.moveTo(w / 2, h / 2); c.lineTo(w / 2 + Math.sin(ah) * w * .22, h / 2 - Math.cos(ah) * w * .22); c.stroke();
  c.lineWidth = w * .03; c.beginPath(); c.moveTo(w / 2, h / 2); c.lineTo(w / 2 + Math.sin(am) * w * .33, h / 2 - Math.cos(am) * w * .33); c.stroke();
}
// the film on the TV: an old man closes the door of his house
function drawFilm(c, w, h, close, ph, night) {
  const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#f0a070'); g.addColorStop(1, '#ffe0b0'); c.fillStyle = g; c.fillRect(0, 0, w, h);
  c.fillStyle = '#6a9a6a'; c.fillRect(0, h * .78, w, h * .22);
  c.fillStyle = '#d8c0a0'; c.strokeStyle = PLUM; c.lineWidth = 5; c.fillRect(w * .42, h * .3, w * .4, h * .48); c.strokeRect(w * .42, h * .3, w * .4, h * .48);
  c.fillStyle = '#b8323a'; c.beginPath(); c.moveTo(w * .38, h * .32); c.lineTo(w * .62, h * .1); c.lineTo(w * .86, h * .32); c.closePath(); c.fill(); c.stroke();
  c.fillStyle = '#5a3a2a'; c.fillRect(w * .56, h * .5, w * .1 * (1 - close * .9), h * .28); c.strokeRect(w * .56, h * .5, w * .1, h * .28);
  personAt(c, w * .3 + close * w * .05, h * .66, h * .1, '#8a7a9a'); c.fillStyle = '#e8e8f0'; c.fillRect(w * .3 + close * w * .05 - h * .04, h * .53, h * .08, h * .02);
}
// the barber mirror: your reflection (egg face), a white strand ring in S3
function drawMirror(c, w, h, mode, ph) {
  const g = c.createLinearGradient(0, 0, w, h); g.addColorStop(0, '#a8c8dc'); g.addColorStop(1, '#6e98b4'); c.fillStyle = g; c.fillRect(0, 0, w, h);
  c.strokeStyle = 'rgba(255,255,255,.6)'; c.lineWidth = 14; c.beginPath(); c.moveTo(w * .08, h * .3); c.lineTo(w * .2, h * .1); c.moveTo(w * .85, h * .9); c.lineTo(w * .95, h * .75); c.stroke();
  const cx = w * .5, cy = h * .55, r = h * .3;
  c.fillStyle = '#f6f2ea'; c.strokeStyle = PLUM; c.lineWidth = 8; c.beginPath(); c.roundRect(cx - r * 1.1, cy + r * .7, r * 2.2, r * 1.2, r * .5); c.fill(); c.stroke();
  c.fillStyle = '#ffffff'; c.beginPath(); c.ellipse(cx, cy, r * .8, r, 0, 0, 6.29); c.fill(); c.stroke();
  c.fillStyle = '#3a2a24'; c.beginPath(); c.ellipse(cx, cy - r * .75, r * .62, r * .3, 0, Math.PI, 6.29); c.fill();
  c.fillStyle = PLUM; for (const d of [-.3, .3]) { c.beginPath(); c.arc(cx + d * r, cy - r * .05, r * (mode === 1 ? .12 : .08), 0, 6.29); c.fill(); }
  c.beginPath(); c.ellipse(cx, cy + r * .45, r * .14, r * (mode === 1 ? .14 : .05), 0, 0, 6.29); c.fill();
  if (mode === 1) { c.strokeStyle = '#ffffff'; c.lineWidth = 7; c.beginPath(); c.moveTo(cx + r * .15, cy - r * .95); c.quadraticCurveTo(cx + r * .3, cy - r * 1.3, cx + r * .2, cy - r * 1.5); c.stroke();
    c.strokeStyle = RED; c.lineWidth = 9; c.beginPath(); c.arc(cx + r * .22, cy - r * 1.22, r * .3 * (1 + .06 * Math.sin(ph * 8)), 0, 6.29); c.stroke(); }
  if (mode === 2) { c.fillStyle = 'rgba(255,255,255,.75)'; c.beginPath(); c.ellipse(cx, cy - r * .78, r * .3, r * .13, 0, 0, 6.29); c.fill(); }
}
function mosqCard(c, w, h, ph) { mosqAt(c, w / 2, h / 2, h * .32, ph); }

// ---------------------------------------------------------------- EV (x = 0): bedroom + living room
const EV = { door: { x: 1.4, z: -2.75 }, me: { x: 1.35, z: -2.35 }, bed: { x: -2.7, z: -1.9 }, sofa: { x: 4.6, z: -.45 }, tv: { x: 4.6, z: -3.1 } };
function buildEv(scene) {
  const g = new THREE.Group(); g.position.x = OX.ev; scene.add(g);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(16, 10), painted(woodTex({ base: '#c49a6c', rep: [8, 5] }))); fl.rotation.x = -Math.PI / 2; g.add(fl);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(16, 3.4), painted(stoneTex({ base: '#c4d4ea', seam: '#b0c2dc', bw: 64, bh: 64, rep: [12, 2.6] }))); wall.position.set(0, 1.7, -3.2); g.add(wall);
  const band = new THREE.Mesh(new THREE.BoxGeometry(16, .9, .04), painted(woodTex({ base: '#9a7a5a', rep: [8, 1], vertical: true }))); band.position.set(0, .45, -3.16); g.add(band);
  // window (morning sun / night)
  const pane = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 1.3), new THREE.MeshBasicMaterial({ color: HDR(1.7, 1.5, 1.1) })); pane.position.set(-1.0, 1.9, -3.17); g.add(pane); dyn.evPane = pane;
  for (const [w, h, x, y] of [[1.66, .09, -1.0, 2.58], [1.66, .09, -1.0, 1.22], [.09, 1.4, -1.8, 1.9], [.09, 1.4, -.2, 1.9], [.05, 1.3, -1.0, 1.9]]) box(g, w, h, .12, flat('#f6f2ea'), x, y, -3.12);
  // curtains
  for (const s of [-1, 1]) { const cu = box(g, .35, 1.7, .06, flat('#e2a03f'), -1.0 + s * .95, 1.85, -3.05); cu.userData.noShadow = true; }
  // bed + nightstand + alarm clock
  const B = EV.bed, wood = painted(woodTex({ base: '#8a5a3a' }));
  box(g, 1.5, .35, 2.1, wood, B.x, .18, B.z + .2); box(g, 1.5, .9, .12, wood, B.x, .45, B.z - .85);
  box(g, 1.42, .18, 2.0, flat('#f6f2ea'), B.x, .44, B.z + .2); box(g, 1.44, .12, 1.3, flat('#3f86d6'), B.x, .56, B.z + .55); box(g, .9, .14, .4, flat('#ffffff'), B.x, .58, B.z - .55);
  box(g, .5, .55, .45, wood, B.x + 1.05, .275, B.z - .55);
  dyn.alarm = new THREE.Group(); dyn.alarm.position.set(B.x + 1.05, .55, B.z - .5); g.add(dyn.alarm);
  cyl(dyn.alarm, .09, .09, .07, flat(RED), 0, .1, 0, 24).rotation.x = Math.PI / 2; for (const s of [-1, 1]) ball(dyn.alarm, .035, flat(YEL), s * .06, .2, 0);
  sign(dyn.alarm, .14, .14, (c, w, h) => drawClock(c, w, h, 7, 0), [0, .1, .04], { pw: 256 });
  // door frame + height marks
  const D = EV.door, fr = flat('#f6f2ea');
  box(g, 1.3, 2.25, .05, flat('#3a3050'), D.x, 1.125, -3.17);
  for (const s of [-1, 1]) box(g, .14, 2.3, .16, fr, D.x + s * .72, 1.15, -3.1); box(g, 1.58, .14, .16, fr, D.x, 2.32, -3.1);
  dyn.marks = dynSign(g, .42, 1.25, drawMarks, [D.x + .72, 1.5, -3.0], { pw: 360, steps: 20, glowK: .15 });
  // living room: TV, sofa, coffee table, floor lamp
  const T = EV.tv; box(g, 1.9, 1.15, .08, flat('#1a1a24'), T.x, 1.65, T.z); box(g, 1.6, .45, .45, wood, T.x, .225, T.z + .25);
  dyn.tv = dynSign(g, 1.8, 1.05, drawFilm, [T.x, 1.65, T.z + .05], { pw: 640, steps: 10, glowK: .9 });
  const SF = EV.sofa, sc = flat('#d8488a');
  box(g, 2.4, .42, .75, sc, SF.x, .21, SF.z); box(g, 2.4, .85, .25, sc, SF.x, .45, SF.z + .45); for (const s of [-1, 1]) box(g, .25, .62, .9, sc, SF.x + s * 1.25, .31, SF.z + .05);
  box(g, 1.0, .06, .55, wood, SF.x, .42, SF.z - .95); for (const [x, z] of [[-.42, -.22], [.42, -.22], [-.42, .22], [.42, .22]]) box(g, .05, .42, .05, wood, SF.x + x, .21, SF.z - .95 + z);
  cyl(g, .02, .02, 1.5, flat('#3a3a4a'), SF.x + 1.75, .75, SF.z - .2, 8); const shade = cyl(g, .12, .22, .3, flat('#f2c23a'), SF.x + 1.75, 1.55, SF.z - .2, 18); shade.userData.noShadow = true;
  dyn.evLampBulb = ball(g, .06, lamp(HDR(2, 1.6, 1)), SF.x + 1.75, 1.45, SF.z - .2); dyn.evLampBulb.userData.noShadow = true;
  // wall frames
  for (const [x, col] of [[-3.8, '#3fb8a8'], [3.0, '#e2463f']]) { box(g, .55, .7, .04, flat('#5a3a2a'), x, 2.1, -3.15); box(g, .45, .6, .02, flat(col), x, 2.1, -3.12); }
  const L = new THREE.Group();
  dyn.evHemi = new THREE.HemisphereLight('#e0e8ff', '#a090b8', 2.2); L.add(dyn.evHemi);
  const sun = new THREE.DirectionalLight('#ffd8a0', 2.6); sun.position.set(-3, 5, 2); sun.target.position.set(0, 0, -2);
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -8, right: 8, top: 5, bottom: -4, near: .5, far: 20 }); sun.shadow.bias = -.0008; sun.shadow.normalBias = .03; sun.shadow.radius = 3;
  L.add(sun); L.add(sun.target); dyn.evSun = sun;
  dyn.evLamp = new THREE.PointLight('#ffc070', 0, 6, 1.4); dyn.evLamp.position.set(SF.x + 1.75, 1.45, SF.z - .2); L.add(dyn.evLamp);
  dyn.evTvL = new THREE.PointLight('#9ab8ff', 2, 5, 1.5); dyn.evTvL.position.set(T.x, 1.6, T.z + .8); L.add(dyn.evTvL);
  L.position.x = OX.ev; scene.add(L); sets.ev = { g, L }; dyn.evKey = V(OX.ev - 3, 5, 2);
  shadows(g);
}

// ---------------------------------------------------------------- OFİS (x = 100)
const OF = { desk: { x: 0, z: -1.2 }, me: { x: 0, z: -1.65 }, boss: { x: 1.25, z: -1.95 } };
function buildOfis(scene) {
  const g = new THREE.Group(); g.position.x = OX.ofis; scene.add(g);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(14, 10), painted(tileTex({ a: '#9aa6c0', b: '#b6c0d6', ink: '#8a96b0', rep: [14, 10] }))); fl.rotation.x = -Math.PI / 2; g.add(fl);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(14, 3.4), painted(stoneTex({ base: '#d8e2ee', seam: '#c4d0e0', bw: 96, bh: 64, rep: [10, 2.6] }))); wall.position.set(0, 1.7, -3.2); g.add(wall);
  // big window with the city
  sign(g, 3.6, 1.6, (c, w, h) => { const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#8fd0ff'); gr.addColorStop(1, '#e8f6ff'); c.fillStyle = gr; c.fillRect(0, 0, w, h);
    const R = rng(3); for (let k = 0; k < 14; k++) { const bw = w * (.05 + R() * .06), bh = h * (.25 + R() * .55), x = k * w / 13 - bw / 2; c.fillStyle = ['#7a8ab8', '#8a9ac4', '#6a7aa8'][k % 3]; c.fillRect(x, h - bh, bw, bh);
      c.fillStyle = 'rgba(255,255,255,.55)'; for (let y = h - bh + 10; y < h - 10; y += 22) for (let xx = x + 6; xx < x + bw - 8; xx += 16) c.fillRect(xx, y, 8, 10); }
    c.strokeStyle = '#f6f2ea'; c.lineWidth = 16; c.strokeRect(0, 0, w, h); c.beginPath(); c.moveTo(w / 3, 0); c.lineTo(w / 3, h); c.moveTo(w * 2 / 3, 0); c.lineTo(w * 2 / 3, h); c.stroke(); }, [.8, 1.95, -3.17], { pw: 1024, lit: false });
  sign(g, .6, .6, (c, w, h) => drawClock(c, w, h, 13, 30), [-2.0, 2.35, -3.15], { pw: 256 });
  // desks
  const D = OF.desk, top = flat('#f2ead8'), side = flat('#7a8aa8');
  box(g, 1.8, .05, .8, top, D.x, .76, D.z); box(g, 1.8, .72, .05, side, D.x, .37, D.z + .38); for (const s of [-1, 1]) box(g, .05, .74, .78, side, D.x + s * .88, .37, D.z);
  box(g, .7, .42, .04, flat('#2a2a3a'), D.x - .45, 1.05, D.z - .3); box(g, .64, .36, .02, lamp(HDR(.7, 1.0, 1.3)), D.x - .45, 1.05, D.z - .27); cyl(g, .03, .03, .2, flat('#2a2a3a'), D.x - .45, .86, D.z - .3, 8);
  // lunch: a big plate (rice + kebab), a glass of ayran
  cyl(g, .2, .18, .03, flat('#ffffff'), D.x + .35, .8, D.z + .05, 24); ball(g, .12, flat('#f6f0dc'), D.x + .3, .81, D.z + .05, 1, .4, 1); for (const dx of [.38, .45]) box(g, .05, .05, .22, flat('#9a4a2a'), D.x + dx, .84, D.z + .05);
  cyl(g, .04, .035, .12, flat('#ffffff'), D.x + .65, .84, D.z - .1, 12);
  // other desks in the back
  for (const x of [-3.0, 3.2]) { box(g, 1.6, .05, .75, top, x, .76, -2.4); box(g, 1.6, .72, .05, side, x, .37, -2.03); box(g, .6, .38, .04, flat('#2a2a3a'), x, 1.02, -2.6); }
  // plant
  cyl(g, .18, .14, .4, flat('#c86a3a'), -1.6, .2, -2.6, 14); ball(g, .32, flat('#4a9a5a'), -1.6, .65, -2.6, 1, 1.2, 1);
  const L = new THREE.Group();
  L.add(new THREE.HemisphereLight('#e4ecff', '#8a9ab8', 2.1));
  const key = new THREE.DirectionalLight('#fff0d8', 2.4); key.position.set(2, 6, 4); key.target.position.set(0, 0, -1.5);
  key.castShadow = true; key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -6, right: 6, top: 5, bottom: -4, near: .5, far: 20 }); key.shadow.bias = -.0008; key.shadow.normalBias = .03; key.shadow.radius = 3;
  L.add(key); L.add(key.target);
  const win = new THREE.PointLight('#cfe8ff', 4, 7, 1.5); win.position.set(.8, 2.0, -2.4); L.add(win);
  L.position.x = OX.ofis; scene.add(L); sets.ofis = { g, L }; dyn.ofKey = V(OX.ofis + 2, 6, 4);
  shadows(g);
  for (const x of [-1.5, 1.5]) { const p = box(scene, 1.2, .06, .3, lamp(HDR(2, 1.9, 1.6)), OX.ofis + x, 3.2, -1.2); p.userData.noShadow = true; }
}

// ---------------------------------------------------------------- BERBER (x = 200): the chair faces the mirror (-z); we film from the mirror side
const BR = { chair: { x: 0, z: -1.5 }, usta: { x: .85, z: -1.05 } };
function buildBerber(scene) {
  const g = new THREE.Group(); g.position.x = OX.berber; scene.add(g);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(12, 10), painted(tileTex({ a: '#2a2a3a', b: '#f2ead8', ink: '#1a1a24', rep: [12, 10] }))); fl.rotation.x = -Math.PI / 2; fl.position.z = .5; g.add(fl);
  const back = new THREE.Mesh(new THREE.PlaneGeometry(12, 3.4), painted(stoneTex({ base: '#a8dcd0', seam: '#94ccc0', bw: 64, bh: 64, rep: [9, 2.6] }))); back.position.set(0, 1.7, -3.2); g.add(back);
  const front = new THREE.Mesh(new THREE.PlaneGeometry(12, 3.4), painted(stoneTex({ base: '#a8dcd0', seam: '#94ccc0', bw: 64, bh: 64, rep: [9, 2.6] }))); front.position.set(0, 1.7, 2.6); front.rotation.y = Math.PI; g.add(front);
  for (const s of [-1, 1]) { const sw = new THREE.Mesh(new THREE.PlaneGeometry(6, 3.4), flat('#98ccc0')); sw.position.set(s * 4.5, 1.7, -.3); sw.rotation.y = -s * Math.PI / 2; g.add(sw); }
  // mirror + counter (back wall)
  box(g, 2.6, 1.5, .06, flat('#c8a050'), 0, 1.8, -3.16); dyn.mirror = dynSign(g, 2.45, 1.35, drawMirror, [0, 1.8, -3.12], { pw: 800, steps: 10, glowK: .05 });
  box(g, 3.2, .85, .5, painted(woodTex({ base: '#8a5a3a' })), 0, .425, -2.95); box(g, 3.3, .05, .55, flat('#f6f2ea'), 0, .87, -2.95);
  for (const [x, col] of [[-1.2, BLUE], [-1.05, GREEN], [-.9, RED], [1.0, YEL], [1.15, TEAL]]) { cyl(g, .045, .05, .2, flat(col), x, .99, -2.9, 12); cyl(g, .015, .015, .05, flat('#3a3a4a'), x, 1.11, -2.9, 6); }
  // front wall (seen behind the hero): shop window + barber pole + door
  sign(g, 2.4, 1.3, (c, w, h) => { const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#ffb070'); gr.addColorStop(1, '#ffe2b0'); c.fillStyle = gr; c.fillRect(0, 0, w, h);
    c.fillStyle = '#c4a08a'; c.fillRect(0, h * .6, w, h * .4); c.fillStyle = '#8a6a5a'; for (let x = 0; x < w; x += w / 6) c.fillRect(x + 10, h * .25, w / 8, h * .35);
    inkText(c, 'BERBER', w / 2, h * .14, h * .12, RED, { stroke: '#ffffff' }); c.strokeStyle = '#f6f2ea'; c.lineWidth = 16; c.strokeRect(0, 0, w, h); }, [-.6, 1.75, 2.57], { pw: 800, ry: Math.PI, lit: false });
  box(g, .9, 2.1, .06, flat('#5a3a2a'), 1.7, 1.05, 2.56);
  const pole = new THREE.Group(); pole.position.set(2.5, 1.6, 2.4); g.add(pole); dyn.pole = pole;
  const ptex = (() => { const c = document.createElement('canvas'); c.width = 128; c.height = 256; const x = c.getContext('2d'); x.fillStyle = '#ffffff'; x.fillRect(0, 0, 128, 256);
    for (let k = -4; k < 12; k++) { x.fillStyle = k % 2 ? RED : BLUE; x.beginPath(); x.moveTo(0, k * 40); x.lineTo(128, k * 40 + 60); x.lineTo(128, k * 40 + 80); x.lineTo(0, k * 40 + 20); x.fill(); }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapT = THREE.RepeatWrapping; return t; })();
  dyn.poleTex = ptex; const pc = new THREE.Mesh(new THREE.CylinderGeometry(.09, .09, .8, 20), new THREE.MeshLambertMaterial({ map: ptex, emissive: '#ffffff', emissiveMap: ptex, emissiveIntensity: .3 })); pole.add(pc);
  ball(pole, .1, flat('#e0c060'), 0, .45, 0); ball(pole, .1, flat('#e0c060'), 0, -.45, 0);
  // the chair (seat block hides the legs of the seated hero)
  const C = BR.chair; box(g, .8, .5, .7, flat('#b8323a'), C.x, .25, C.z - .05); box(g, .7, .9, .14, flat('#b8323a'), C.x, .75, C.z + .38); cyl(g, .08, .12, .2, flat('#c0c0c8'), C.x, .1, C.z, 12);
  for (const s of [-1, 1]) box(g, .1, .12, .6, flat('#3a2a3a'), C.x + s * .42, .58, C.z - .05);
  // lamps on the wall
  for (const x of [-1.6, 1.6]) { box(g, .08, .3, .12, flat('#c8a050'), x, 2.5, -3.12); const b = ball(g, .08, lamp(HDR(2, 1.7, 1.1)), x, 2.72, -3.05); b.userData.noShadow = true; }
  const L = new THREE.Group();
  L.add(new THREE.HemisphereLight('#e0f0ff', '#8a9ab8', 2.1));
  const key = new THREE.DirectionalLight('#ffe8c8', 2.4); key.position.set(-2, 5, -4); key.target.position.set(0, .8, -1);
  key.castShadow = true; key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -6, right: 6, top: 5, bottom: -4, near: .5, far: 20 }); key.shadow.bias = -.0008; key.shadow.normalBias = .03; key.shadow.radius = 3;
  L.add(key); L.add(key.target);
  const warm = new THREE.PointLight('#ffb070', 4, 7, 1.4); warm.position.set(0, 2.4, 1.8); L.add(warm);
  const mir = new THREE.PointLight('#d0f0ff', 1.2, 5, 1.5); mir.position.set(0, 1.8, -2.5); L.add(mir);
  L.position.x = OX.berber; scene.add(L); sets.berber = { g, L }; dyn.brKey = V(OX.berber - 2, 5, -4);
  shadows(g);
}

// ---------------------------------------------------------------- LAB (x = 300)
const LB = { table: { x: 0, z: -1.1 }, spine: { x: -.5, z: -1.1 }, box: { x: 2.9, z: -1.7 } };
function buildLab(scene) {
  const g = new THREE.Group(); g.position.x = OX.lab; scene.add(g);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(12, 9), painted(tileTex({ a: '#cfdcee', b: '#eaf0f8', ink: '#b6c4da', rep: [12, 9] }))); fl.rotation.x = -Math.PI / 2; g.add(fl);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(12, 3.6), painted(stoneTex({ base: '#b4dcd8', seam: '#9ccac6', bw: 64, bh: 64, rep: [9, 2.7] }))); wall.position.set(0, 1.8, -3.2); g.add(wall);
  const band = new THREE.Mesh(new THREE.BoxGeometry(12, .26, .04), painted(tileTex({ a: '#3f86d6', b: '#f2ead8', rep: [36, 1] }))); band.position.set(0, .95, -3.16); g.add(band);
  box(g, 2.75, 1.65, .1, flat('#2a2a3a'), 0, 2.15, -3.12);
  dyn.monitor = dynSign(g, 2.6, 1.5, (c, w, h, ...a) => { c.fillStyle = '#f6f2ea'; c.fillRect(0, 0, w, h); drawViz(c, w, h, ...a); c.strokeStyle = TEAL; c.lineWidth = 10; c.strokeRect(5, 5, w - 10, h - 10); }, [0, 2.15, -3.06], { pw: 900, steps: 20, glowK: .12 });
  const wood = painted(woodTex({ base: '#b88a5a' })), T = LB.table;
  box(g, 1.9, .06, .9, wood, T.x, .8, T.z); for (const [x, z] of [[-.88, -.38], [.88, -.38], [-.88, .38], [.88, .38]]) box(g, .05, .8, .05, wood, T.x + x, .4, T.z + z);
  // spine model (5 vertebrae + 4 discs that squeeze)
  const SP = new THREE.Group(); SP.position.set(T.x + LB.spine.x, .83, T.z); g.add(SP); dyn.spine = [];
  cyl(SP, .12, .14, .04, flat('#5a5a6a'), 0, .02, 0, 18);
  for (let k = 0; k < 5; k++) { const v = cyl(SP, .09, .09, .07, flat('#f4ead6'), 0, 0, 0, 18); const d = k < 4 ? cyl(SP, .085, .085, .035, flat('#7fc4f0'), 0, 0, 0, 18) : null; dyn.spine.push([v, d]); }
  // fly vials
  for (let k = 0; k < 6; k++) { const x = T.x + .1 + k * .1; const gl = cyl(g, .028, .028, .2, new THREE.MeshLambertMaterial({ color: '#dff4ff', transparent: true, opacity: .45, depthWrite: false }), x, .93, T.z + .1, 10); gl.userData.noShadow = true;
    cyl(g, .029, .029, .04, flat('#f2c23a'), x, 1.04, T.z + .1, 10); ball(g, .012, flat('#3a2a24'), x, .86, T.z + .1); }
  // microscope
  const MS = new THREE.Group(); MS.position.set(T.x + .75, .83, T.z - .15); g.add(MS); box(MS, .22, .04, .18, flat('#3a3a4a'), 0, .02, 0); box(MS, .05, .32, .05, flat('#3a3a4a'), -.07, .18, 0); cyl(MS, .03, .03, .2, flat('#e0e4ea'), 0, .3, 0, 10).rotation.z = .4;
  // mosquito odour box (right): a glass box with two tunnels and two "stockings"
  const B = LB.box; box(g, 1.7, .85, .65, painted(woodTex({ base: '#8f6444' })), B.x, .425, B.z);
  const glass = new THREE.MeshLambertMaterial({ color: '#cfefff', transparent: true, opacity: .25, depthWrite: false });
  const gb = box(g, .6, .5, .5, glass, B.x, 1.1, B.z); gb.userData.noShadow = true;
  for (const s of [-1, 1]) { const tu = cyl(g, .07, .07, .45, glass, B.x + s * .52, 1.1, B.z, 12); tu.rotation.z = Math.PI / 2; tu.userData.noShadow = true; box(g, .14, .26, .12, flat(s < 0 ? '#f6e6d0' : '#e8d8c4'), B.x + s * .82, 1.1, B.z); }
  dyn.labMosq = []; for (let k = 0; k < 5; k++) { const m = ball(g, .018, flat('#2a2a3a'), B.x, 1.1, B.z); m.userData.noShadow = true; dyn.labMosq.push(m); }
  const L = new THREE.Group();
  L.add(new THREE.HemisphereLight('#e4ecff', '#8a9ab8', 2.0));
  const key = new THREE.DirectionalLight('#fff0d8', 2.2); key.position.set(-3, 6, 5); key.target.position.set(0, 0, -1.5);
  key.castShadow = true; key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -6, right: 6, top: 5, bottom: -4, near: .5, far: 20 }); key.shadow.bias = -.0008; key.shadow.normalBias = .03; key.shadow.radius = 3;
  L.add(key); L.add(key.target);
  const lp = new THREE.PointLight('#ffe2b8', 4, 6, 1.5); lp.position.set(0, 2.9, -.6); L.add(lp);
  const mon = new THREE.PointLight('#7fd0ff', 3, 5, 1.6); mon.position.set(0, 2.1, -2.4); L.add(mon);
  L.position.x = OX.lab; scene.add(L); sets.lab = { g, L }; dyn.labKey = V(OX.lab - 3, 6, 5);
  shadows(g);
  const shade = new THREE.Mesh(new THREE.ConeGeometry(.3, .24, 24, 1, true), flat('#3a7a6a', { side: THREE.DoubleSide })); shade.position.set(OX.lab, 3.05, -.6); scene.add(shade); sets.lab.shade = shade;
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(.06, 12, 10), lamp(HDR(2, 1.7, 1.1))); bulb.position.set(OX.lab, 2.96, -.6); scene.add(bulb); sets.lab.bulb = bulb;
}

// ---------------------------------------------------------------- BALKON (x = 400): night, we look out from the house (+z)
const BK = { me: { x: -.65, z: .15 }, komsu: { x: .7, z: .15 }, table: { x: 0, z: -.45 } };
function buildBalkon(scene) {
  const g = new THREE.Group(); g.position.x = OX.balkon; scene.add(g);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(8, 5), painted(tileTex({ a: '#b86a4a', b: '#c87a5a', ink: '#8a4a3a', rep: [8, 5] }))); fl.rotation.x = -Math.PI / 2; fl.position.z = -.5; g.add(fl);
  // railing at the edge (z = 1.4)
  box(g, 6, .08, .08, flat('#3a3a4a'), 0, 1.0, 1.4); box(g, 6, .06, .06, flat('#3a3a4a'), 0, .15, 1.4);
  for (let x = -2.9; x <= 2.9; x += .2) box(g, .025, .85, .025, flat('#3a3a4a'), x, .575, 1.4);
  for (const s of [-1, 1]) box(g, .12, 2.8, .12, flat('#e8e0d0'), s * 3.0, 1.4, 1.4);
  box(g, 6.2, .14, 3.6, flat('#e8e0d0'), 0, 2.85, -.3);
  // the night outside: city and moon on a far plane
  sign(g, 60, 26, (c, w, h) => { const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#0e1236'); gr.addColorStop(1, '#3a2a6a'); c.fillStyle = gr; c.fillRect(0, 0, w, h);
    const R = rng(12); c.fillStyle = '#ffffff'; for (let k = 0; k < 140; k++) { c.globalAlpha = .3 + R() * .6; c.beginPath(); c.arc(R() * w, R() * h * .55, 1 + R() * 2, 0, 6.29); c.fill(); } c.globalAlpha = 1;
    c.fillStyle = '#fff6d8'; c.beginPath(); c.arc(w * .66, h * .22, h * .05, 0, 6.29); c.fill(); c.fillStyle = 'rgba(255,240,200,.15)'; c.beginPath(); c.arc(w * .66, h * .22, h * .1, 0, 6.29); c.fill();
    for (let k = 0; k < 40; k++) { const bw = w * (.015 + R() * .03), bh = h * (.08 + R() * .22), x = k * w / 39 - bw / 2; c.fillStyle = '#1a1a3a'; c.fillRect(x, h * .78 - bh, bw, bh + h * .22);
      c.fillStyle = '#ffd27a'; for (let y = h * .78 - bh + 8; y < h * .76; y += 18) for (let xx = x + 4; xx < x + bw - 6; xx += 12) if (R() < .4) c.fillRect(xx, y, 5, 8); } }, [0, 3.0, 22], { pw: 2048, ry: Math.PI, lit: false });
  // string lights
  dyn.bulbs = []; for (let k = 0; k < 16; k++) { const x = -2.9 + k * 5.8 / 15, y = 2.6 - Math.sin(k / 15 * Math.PI) * .3; const b = ball(g, .045, lamp(HDR(2.2, 1.6, .8)), x, y, 1.25); b.userData.noShadow = true; dyn.bulbs.push(b); }
  // table with two tea glasses (front panel hides the legs of the seated)
  const T = BK.table; box(g, 1.5, .05, .6, painted(woodTex({ base: '#8a5a3a' })), T.x, .7, T.z); box(g, 1.5, .66, .04, painted(woodTex({ base: '#7a4a2a' })), T.x, .35, T.z - .29);
  for (const dx of [-.35, .35]) { cyl(g, .035, .028, .1, new THREE.MeshLambertMaterial({ color: '#c8482a', transparent: true, opacity: .85 }), T.x + dx, .78, T.z, 12); cyl(g, .05, .05, .01, flat('#f6f2ea'), T.x + dx, .73, T.z, 14); }
  for (const p of [BK.me, BK.komsu]) { box(g, .5, .45, .45, flat('#3a7a6a'), p.x, .225, p.z + .1); box(g, .5, .5, .06, flat('#3a7a6a'), p.x, .7, p.z + .35); }
  // pot plant
  cyl(g, .16, .12, .3, flat('#c86a3a'), 2.4, .15, .9, 14); ball(g, .26, flat('#3a8a4a'), 2.4, .5, .9, 1, 1.3, 1);
  const L = new THREE.Group();
  L.add(new THREE.HemisphereLight('#7a8ad8', '#3a2a5a', 1.5));
  const moon = new THREE.DirectionalLight('#aac0ff', 1.2); moon.position.set(3, 6, 8); moon.target.position.set(0, 0, 0); moon.castShadow = true; moon.shadow.mapSize.set(2048, 2048);
  Object.assign(moon.shadow.camera, { left: -5, right: 5, top: 5, bottom: -3, near: .5, far: 20 }); moon.shadow.bias = -.0008; moon.shadow.normalBias = .03; moon.shadow.radius = 3; L.add(moon); L.add(moon.target);
  const warm = new THREE.PointLight('#ffb060', 7, 6, 1.4); warm.position.set(0, 2.4, .6); L.add(warm);
  const door = new THREE.PointLight('#ffd0a0', 4, 6, 1.4); door.position.set(0, 1.6, -2.4); L.add(door);
  L.position.x = OX.balkon; scene.add(L); sets.balkon = { g, L }; dyn.bkKey = V(OX.balkon, 2.4, .6);
  shadows(g);
}

// ---------------------------------------------------------------- CAST
export const LOOK = {
  kahraman: { hair: '#3a2a24', cloth: '#2d7466', collar: true, buttons: '#e0b050', height: 1.7 },
  onluk: { hair: '#3a2a24', cloth: '#f6f2ea', clothDark: '#cfc8dc', collar: false, height: 1.7 },
  gece: { hair: '#3a2a24', cloth: '#2a3a7a', collar: true, height: 1.7 },
  patron: { mustache: '#2a1c18', hair: '#2a2024', cloth: '#3a3a5a', trim: '#e2463f', buttons: '#f2c23a', height: 1.82, headW: 296, headH: 266, bodyW: 236 },
  usta: { mustache: '#1e1418', hair: '#1e1418', cloth: '#f6f2ea', buttons: '#3fb8a8', pocket: true, height: 1.78, headW: 290, headH: 262, bodyW: 214 },
  komsu: { mustache: '#9a929e', hair: '#9a929e', cloth: '#e0873a', pattern: 'hstripes', stripe: '#f6f2ea', height: 1.72, headW: 284, headH: 260, bodyW: 220 },
  denek1: { hair: '#6a3a24', cloth: '#e0873a', pattern: 'stripes', height: 1.62 },
  denek2: { hair: '#2a2024', cloth: '#6a3a7a', buttons: '#e0b050', height: 1.68, headW: 258, headH: 242 },
  denek3: { beard: '#5a3a2a', beardLen: .5, hair: '#5a3a2a', cloth: '#3f86d6', pocket: true, height: 1.76 },
};

// ---------------------------------------------------------------- CAMERA
const SHOTS = {
  ev: {
    hook: { pos: [1.5, 1.66, -.55], look: [1.66, 1.68, -2.75], fov: 42 },
    door: { pos: [.85, 1.55, .9], look: [1.35, 1.3, -2.6], fov: 42 },
    marks: { pos: [2.0, 1.62, -1.75], look: [2.08, 1.55, -2.95], fov: 40 },
    wide: { pos: [-.2, 2.2, 4.6], look: [-.2, 1.2, -2.0], fov: 52 },
    bed: { pos: [-1.6, 1.55, 1.0], look: [-2.3, 1.0, -1.9], fov: 46 },
    sofa: { pos: [4.6, 1.32, -2.35], look: [4.6, 1.05, -.4], fov: 46 },
    close: { pos: [4.4, 1.36, -2.05], look: [4.6, 1.22, -.4], fov: 38 },
    tv: { pos: [4.0, 1.55, 1.3], look: [4.6, 1.5, -3.0], fov: 44 },
  },
  ofis: {
    wide: { pos: [0, 2.0, 4.4], look: [0, 1.2, -1.8], fov: 50 },
    hero: { pos: [.3, 1.35, .85], look: [0, 1.15, -1.6], fov: 40 },
    food: { pos: [.5, 1.35, .05], look: [.25, .9, -1.1], fov: 40 },
    patron: { pos: [.5, 1.55, 1.0], look: [1.15, 1.45, -1.9], fov: 40 },
    two: { pos: [.6, 1.6, 2.4], look: [.6, 1.3, -1.7], fov: 44 },
    clock: { pos: [-1.3, 2.05, .3], look: [-2.0, 2.3, -3.1], fov: 40 },
  },
  berber: {
    hero: { pos: [.05, 1.32, -2.65], look: [0, 1.22, -1.2], fov: 42 },
    two: { pos: [-.35, 1.5, -2.85], look: [.35, 1.35, -1.2], fov: 50 },
    usta: { pos: [.45, 1.55, -2.45], look: [.85, 1.5, -1.05], fov: 40 },
    mirror: { pos: [-.6, 1.75, -1.1], look: [0, 1.8, -3.1], fov: 42 },
    wide: { pos: [-1.6, 1.8, -2.9], look: [.4, 1.3, .5], fov: 54 },
  },
  lab: {
    wide: { pos: [0, 2.0, 4.8], look: [0, 1.3, -1.5], fov: 52 },
    monitor: { pos: [0, 1.95, .2], look: [0, 2.1, -3.06], fov: 46 },
    table: { pos: [.2, 1.5, .6], look: [0, .95, -1.1], fov: 42 },
    people: { pos: [-.2, 1.6, 2.4], look: [0, 1.35, -1.6], fov: 44 },
    box: { pos: [2.55, 1.4, .3], look: [2.9, 1.1, -1.7], fov: 38 },
  },
  balkon: {
    wide: { pos: [0, 1.75, -3.4], look: [0, 1.05, .6], fov: 54 },
    two: { pos: [0, 1.35, -2.5], look: [0, 1.05, .2], fov: 46 },
    hero: { pos: [-.4, 1.25, -1.6], look: [-.65, 1.1, .2], fov: 40 },
    komsu: { pos: [.45, 1.25, -1.6], look: [.7, 1.1, .2], fov: 40 },
    mosq: { pos: [-.5, 1.22, -1.05], look: [-.65, 1.15, .2], fov: 38 },
  },
};
const PLAN = [
  [0, 'ev', 'hook', 'c', { creep: .5, drift: .05 }],
  [1, 'ev', 'door', 'w'], [2, 'ev', 'marks', 'g'], [3, 'ev', 'wide', 'w'],
  [4, 'ofis', 'hero', 'w'], [5, 'berber', 'mirror', 'w'], [6, 'berber', 'usta', 'w'], [7, 'ev', 'close', 'w'], [8, 'balkon', 'mosq', 'w'], [9, 'balkon', 'wide', 'g'], [10, 'lab', 'box', 'w'],
  // 1. sabah: boy
  [11, 'ev', 'bed'], [12, 'ev', 'door', 'w'], [13, 'ev', 'marks', 'w'], [14, 'ev', 'hook', 'w'], [15, 'ev', 'door', 'w'], [16, 'ev', 'wide', 'w'], [17, 'lab', 'table', 'w'],
  [18, 'lab', 'table', 'g', { pos: [-.35, 1.25, -.2], look: [-.5, 1.0, -1.1], fov: 36 }], [19, 'ev', 'wide', 'w'], [20, 'lab', 'table', 'w', { pos: [-.35, 1.25, -.2], look: [-.5, 1.0, -1.1], fov: 36 }], [21, 'ev', 'bed', 'w'],
  [22, 'lab', 'wide', 'w'], [23, 'lab', 'monitor', 'g'], [24, 'lab', 'people', 'w'], [25, 'lab', 'monitor', 'w'], [26, 'ev', 'door', 'w'], [27, 'ev', 'wide', 'w'], [28, 'lab', 'monitor', 'w'], [29, 'ev', 'hook', 'w'], [30, 'ev', 'door', 'g'], [31, 'ofis', 'wide', 'w'],
  // 2. öğle: yemek uykusu
  [32, 'ofis', 'hero'], [33, 'ofis', 'food', 'w'], [34, 'ofis', 'patron', 'w'], [35, 'ofis', 'two', 'w'], [36, 'ofis', 'hero', 'w'], [37, 'ofis', 'wide', 'g'], [38, 'ofis', 'hero', 'w'],
  [39, 'lab', 'people', 'w'], [40, 'lab', 'monitor', 'w'], [41, 'ofis', 'clock', 'w'], [42, 'ofis', 'hero', 'w'], [43, 'ofis', 'wide', 'g'], [44, 'lab', 'table', 'w'], [45, 'lab', 'monitor', 'w'], [46, 'lab', 'table', 'w'], [47, 'lab', 'monitor', 'w'],
  [48, 'ofis', 'food', 'w'], [49, 'ofis', 'hero', 'w'], [50, 'ofis', 'patron', 'w'], [51, 'ofis', 'two', 'g'], [52, 'ofis', 'hero', 'w'], [53, 'berber', 'wide', 'w'],
  // 3. berber: beyaz saç
  [54, 'berber', 'two'], [55, 'berber', 'usta', 'w'], [56, 'berber', 'hero', 'w'], [57, 'berber', 'mirror', 'w'], [58, 'berber', 'hero', 'w'], [59, 'berber', 'two', 'g'], [60, 'berber', 'mirror', 'w'], [61, 'berber', 'hero', 'w'], [62, 'berber', 'wide', 'w'],
  [63, 'lab', 'wide', 'w'], [64, 'lab', 'monitor', 'g'], [65, 'lab', 'monitor', 'g', { fov: 36 }], [66, 'berber', 'hero', 'w'], [67, 'lab', 'monitor', 'w'], [68, 'lab', 'people', 'w'], [69, 'lab', 'wide', 'w'], [70, 'lab', 'monitor', 'w'], [71, 'lab', 'people', 'w'], [72, 'berber', 'two', 'w'], [73, 'berber', 'usta', 'w'],
  // 4. berber: kellik
  [74, 'berber', 'hero', 'w'], [75, 'berber', 'two', 'w'], [76, 'berber', 'usta', 'w'], [77, 'berber', 'hero', 'w'], [78, 'lab', 'wide', 'w'], [79, 'lab', 'people', 'w'], [80, 'berber', 'mirror', 'w'], [81, 'lab', 'monitor', 'w'], [82, 'berber', 'hero', 'w'],
  [83, 'lab', 'monitor', 'w'], [84, 'berber', 'usta', 'w'], [85, 'lab', 'wide', 'w'], [86, 'lab', 'monitor', 'g'], [87, 'berber', 'two', 'w'], [88, 'berber', 'hero', 'w'], [89, 'berber', 'mirror', 'w'], [90, 'lab', 'people', 'w'], [91, 'berber', 'two', 'w'], [92, 'ev', 'tv', 'w'],
  // 5. akşam: film, gözyaşı
  [93, 'ev', 'sofa'], [94, 'ev', 'tv', 'w'], [95, 'ev', 'close', 'w'], [96, 'ev', 'sofa', 'g'], [97, 'lab', 'monitor', 'w'], [98, 'ev', 'close', 'w'], [99, 'lab', 'monitor', 'w'], [100, 'ev', 'close', 'w'], [101, 'ev', 'sofa', 'w'],
  [102, 'ev', 'close', 'w'], [103, 'lab', 'monitor', 'w'], [104, 'ev', 'sofa', 'w'], [105, 'ev', 'tv', 'w'], [106, 'ev', 'sofa', 'g'], [107, 'ev', 'close', 'w'], [108, 'balkon', 'wide', 'w'],
  // 6. gece: sivrisinek
  [109, 'balkon', 'two'], [110, 'balkon', 'komsu', 'w'], [111, 'balkon', 'mosq', 'w'], [112, 'balkon', 'komsu', 'w'], [113, 'balkon', 'hero', 'w'], [114, 'lab', 'box', 'w'], [115, 'balkon', 'wide', 'w'], [116, 'balkon', 'mosq', 'w'],
  [117, 'lab', 'people', 'w'], [118, 'lab', 'box', 'w'], [119, 'lab', 'monitor', 'w'], [120, 'lab', 'people', 'w'], [121, 'lab', 'monitor', 'w'], [122, 'lab', 'box', 'w'], [123, 'lab', 'monitor', 'w'], [124, 'balkon', 'hero', 'w'], [125, 'balkon', 'two', 'w'], [126, 'balkon', 'wide', 'g'],
  // kapanış
  [127, 'ev', 'door', 'w'], [127, 'ofis', 'hero', 'w', { w: 2 }], [127, 'berber', 'mirror', 'w', { w: 5 }], [127, 'balkon', 'mosq', 'w', { w: 10 }], [128, 'balkon', 'two', 'w'], [129, 'balkon', 'hero', 'g'], [130, 'balkon', 'wide', 'g'],
];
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
    keys.push(k); prevSet = set;
  }
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(WI(0, 3) + .02, .6);
  cp.kick(WF(15, 'uzamışım') + .03, .4);
  cp.kick(WF(56, 'beyaz') + .03, .45);
  cp.kick(WF(111, 'seni') + .03, .4);
  return cp;
}

// ---------------------------------------------------------------- CHARTS (overlay) and the lab monitor share one schedule
// [mode, from line, to line, title]
const CHARTS = [
  [1, 17, 21, 'OMURGANIN DİSKLERİ'], [2, 22, 26, 'GÜN BOYU BOYUN'], [3, 28, 29, 'UZAYDA BOY'],
  [4, 35, 37, '"KAN MİDEYE KAÇAR" MI?'], [5, 40, 43, 'UYANIKLIK GÜN BOYU'], [6, 45, 48, 'SİNEKLERDE YEMEK SONRASI UYKU'], [7, 50, 50, 'UYKUSUZ SÜRÜCÜLER'],
  [8, 59, 62, 'SAÇ KÖKÜ'], [9, 63, 65, 'BOYA KÖK HÜCRELERİ (FARE)'], [10, 67, 68, 'ANİ STRES (FARE)'], [11, 70, 72, 'TEK BİR SAÇ TELİ'],
  [12, 75, 77, 'TEPEDEN BAKINCA'], [13, 81, 84, 'HORMONA HASSAS KÖK'], [14, 85, 88, 'ENSEDEN TEPEYE'], [15, 90, 90, 'İKİZ ÇALIŞMASI'],
  [16, 97, 105, 'GÖZYAŞININ YOLU'], [17, 115, 116, 'SİVRİSİNEK SENİ NASIL BULUR?'], [18, 117, 121, 'NAYLON ÇORAP DENEYİ'], [19, 122, 123, 'KOKU GENLERİ KAPALI'], [20, 124, 124, 'İKİZLERDE DE'],
];
function chartK(mode, t) {
  const C = CHARTS.find(c => c[0] === mode); const a = LS(C[1]), b = LE(C[2]);
  if (mode === 1) return inL(t, 19, 20) ? clamp01((t - LS(19)) / 3) : inL(t, 21) ? 1 - clamp01((t - LS(21)) / 1.5) : 0;
  if (mode === 16) return inL(t, 97, 102) ? .25 : inL(t, 103, 105) ? .25 + .75 * clamp01((t - LS(103)) / 1.5) : .25;
  if (mode === 18) return clamp01((t - LS(119)) / 1.2);
  if (mode === 9) return clamp01((t - LS(65)) / 1.2);
  if (mode === 10) return clamp01((t - WF(67, 'tükettiği')) / 1.5);
  if (mode === 11) return clamp01((t - LS(71)) / 1.0);
  if (mode === 12) return clamp01((t - LS(75)) / 2);
  if (mode === 13) return clamp01((t - LS(83)) / 3);
  if (mode === 14) return clamp01((t - LS(86)) / 2);
  if (mode === 4) return clamp01((t - LS(36)) / .4);
  if (mode === 8) return clamp01((t - LS(62)) / 2);
  return clamp01((t - a) / Math.max(1.2, Math.min(3, (b - a) * .6)));
}
function vizAt(t) {
  let best = null;
  for (const C of CHARTS) { if (t >= LS(C[1]) - .3 && t <= LE(C[2]) + .4) return [C[0], chartK(C[0], t), t]; if (t > LE(C[2])) best = C; }
  if (best && secOf(t) === secOf(LS(best[1]))) return [best[0], chartK(best[0], LE(best[2])), t];
  const nx = CHARTS.find(C => LS(C[1]) > t); if (nx && secOf(t) === secOf(LS(nx[1]))) return [nx[0], 0, t];
  return [0, 0, 0];
}

// ---------------------------------------------------------------- SETUP
export async function setup(ctx) {
  WORDS = ctx.words;
  const lines = await (await fetch(`/stories/${NAME}/voice/script.txt`)).text();
  let k = 0; for (const l of lines.split('\n').map(s => s.trim()).filter(Boolean)) { const n = l.split(/\s+/).length; LF.push(k); LN.push(n); k += n; }
  if (k !== WORDS.length) throw new Error(`script ${k} kelime, words.json ${WORDS.length}`);
  DUR = Math.ceil((LE(LN.length - 1) + 1.4) * FPS) / FPS;
  await kapakFontlari();
  const { scene } = ctx;
  scene.background = new THREE.Color('#1e2456');
  buildEv(scene); buildOfis(scene); buildBerber(scene); buildLab(scene); buildBalkon(scene);
  for (const [n, l] of Object.entries(LOOK)) cast[n] = new Toon(l, scene);
  dyn.mosq = []; for (let i = 0; i < 6; i++) dyn.mosq.push(dynCard(scene, .22, .17, mosqCard, { pw: 200, steps: 6 }));
  PF = new Parcaciklar(scene);
  PF.ekle('parilti', { t: WF(56, 'beyaz') + .05, pos: [OX.berber + BR.chair.x + .12, 1.62, BR.chair.z - .2], olcek: .6, sure: 1.4 });
  PF.ekle('kivilcim', { t: WF(125, 'seçtiriyor') + .05, pos: [OX.balkon + BK.me.x, 1.95, BK.me.z - .1], olcek: .7 });
  dyn.cam = cameraPath();
  dyn.hookEnd = LE(0) + .05;
  const cue = (t, type, extra = {}) => CUES.push({ t: +t.toFixed(3), type, ...extra });
  cue(0, 'rise', { dur: .3 }); cue(WI(0, 3), 'boom');
  PLAN.forEach((p, n) => { if (n && p[3] !== 'g' && p[3] !== 'c') cue(planT(p) - .25, 'whoosh'); });
  for (const i of SEC0.slice(0, 6)) cue(LS(i) - 1.3, 'pen');
  for (const i of [30, 52, 73, 91, 107, 126]) cue(LS(i), 'rise', { dur: .4 });
  cue(WF(11, 'alarm'), 'lock'); cue(WF(15, 'uzamışım'), 'shimmer'); cue(WF(56, 'beyaz'), 'shimmer'); cue(WF(56, 'beyaz'), 'boom');
  cue(WF(111, 'seni'), 'boom'); cue(WF(125, 'seçtiriyor'), 'shimmer'); cue(WF(119, 'yüz'), 'boom');
}

// ---------------------------------------------------------------- PER FRAME
const vis = (s, on) => { sets[s].g.visible = on; sets[s].L.visible = on; if (sets[s].shade) { sets[s].shade.visible = on; sets[s].bulb.visible = on; } };
const bl = (t, seed, ...swaps) => blinkAt(t, seed, swaps, FPS);
const anyIn = (t, list) => list.some(i => inL(t, i));
export function frame(t, ctx) {
  const { cam, env } = ctx;
  const cp = dyn.cam.apply(cam, t);
  const set = SETN[Math.max(0, Math.min(4, Math.round(cam.position.x / 100)))]; dyn.curSet = set;
  for (const s of SETN) vis(s, s === set);
  for (const c of Object.values(cast)) c.hide();
  for (const m of dyn.cards) { m.visible = false; m.quaternion.copy(cam.quaternion); }
  const ox = OX[set], tint = [1, 1, 1], s = secOf(t);
  let focusP = null;
  const mouthOn = (a, b) => t > a && t < b ? flap(env, t) : 0;
  // ================= EV
  if (set === 'ev') {
    const night = s === 5 || inL(t, 7) || inL(t, 92);
    dyn.evPane.material.color.copy(night ? HDR(.12, .16, .4) : HDR(1.7, 1.5, 1.1));
    dyn.evSun.intensity = night ? .4 : 2.6; dyn.evHemi.intensity = night ? 1.6 : 2.2; dyn.evLamp.intensity = night ? 6 : 0; dyn.evTvL.intensity = night ? 5 : 1.5;
    dyn.evLampBulb.material.color.copy(night ? HDR(2.2, 1.7, 1) : HDR(.8, .7, .6));
    // alarm shakes on line 11
    const ring = inL(t, 11) && t < LE(11) + .3; dyn.alarm.rotation.z = ring ? Math.sin(t * 60) * .12 : 0;
    // marks: 3 hook / recap, 1 mum's line, 2 morning mark
    const mm = inL(t, 0) || inL(t, 29) ? 3 : inL(t, 13) ? 1 : (inL(t, 14, 15) || s === 7) ? 2 : (s === 1 && t > LS(16)) ? 3 : 0;
    dyn.marks.userData.set(mm, inL(t, 0) ? clamp01((t - .2) / 1.2) : 1);
    dyn.tv.userData.set(inL(t, 94) ? clamp01((t - WF(94, 'kapısını')) / 1.2) : t > LS(95) ? 1 : 0, 0, night ? 1 : 0);
    const H = cast[night ? 'gece' : 'kahraman']; H.show();
    if (night) {
      // on the sofa: seated (the seat block hides the legs)
      H.place(ox + EV.sofa.x, -.32, EV.sofa.z - .05, cam, tint);
      const cry = inL(t, 95, 96) || inL(t, 103, 106) || inL(t, 7);
      H.draw({ expr: cry ? 'worried' : inL(t, 96) ? 'surprised' : inL(t, 105, 107) ? 'smile' : 'focused', look: 0, lookY: .2, sweat: cry ? .6 + .4 * Math.abs(Math.sin(t * 3)) : 0,
        armR: inL(t, 95) ? [120, 140] : [30, 60], armL: [30, 60], blink: bl(t, 2, LS(101)), lit: -1, shade: '#d8d0f0', rim: { color: '#9ab8ff', a: .5 } });
      H.castFrom(dyn.evKey);
      if (inL(t, 101)) { const blink = (t * 2) % 1 < .12 ? 1 : 0; H.draw({ expr: 'focused', blink, lookY: .2, armR: [30, 60], armL: [30, 60], lit: -1, shade: '#d8d0f0' }); }
    } else {
      // morning: by the bed on line 11, otherwise at the door frame
      const atBed = inL(t, 11) || inL(t, 18) || inL(t, 21);
      const walk = inL(t, 12) ? clamp01((t - LS(12)) / 1.6) : 1;
      let x = atBed ? EV.bed.x + 1.0 : lerpN(EV.bed.x + 1.0, EV.me.x, inL(t, 12) ? walk : 1), z = atBed ? EV.bed.z + .9 : lerpN(EV.bed.z + .9, EV.me.z, inL(t, 12) ? walk : 1);
      const bob = inL(t, 12) && walk < 1 ? -Math.abs(Math.sin(t * 11)) * 12 : inL(t, 15) ? -Math.abs(Math.sin(t * 12)) * 10 : 0;
      const shrink = inL(t, 0) ? 1 - .03 * clamp01((t - .25) / 1.1) : inL(t, 16) ? 1 - .03 * clamp01((t - LS(16)) / 1.5) : 1;
      H.place(ox + x, 0, z, cam, tint, shrink);
      let expr = 'neutral', armR = [14, 8], armL = [14, 8], look = 0, lookY = 0, sweat = 0;
      if (inL(t, 0)) { expr = t < .6 ? 'smug' : 'surprised'; lookY = .5; look = -.3; sweat = t > 1.0 ? 1 : 0; }
      if (inL(t, 1, 3)) { expr = 'smile'; look = .2; }
      if (inL(t, 11)) { expr = t < WF(11, 'alarm') ? 'neutral' : 'surprised'; armR = [100, 60]; }
      if (inL(t, 12)) { expr = 'smile'; armR = [40 + 30 * Math.sin(t * 11), 20]; armL = [40 - 30 * Math.sin(t * 11), 20]; }
      if (inL(t, 13, 14)) { expr = 'focused'; look = -.5; lookY = .5; }
      if (inL(t, 15)) { expr = 'grin'; armR = [160 + 15 * Math.sin(t * 12), 10]; armL = [160 - 15 * Math.sin(t * 12), 10]; }
      if (inL(t, 16)) { expr = 'worried'; sweat = 1; lookY = .4; look = -.4; }
      if (inL(t, 18) || inL(t, 21)) { expr = 'smile'; armR = [70, 120]; }
      if (inL(t, 19)) { expr = 'focused'; }
      if (inL(t, 26, 27)) { expr = 'surprised'; look = -.3; lookY = .3; sweat = 1; }
      if (inL(t, 29, 30)) { expr = inL(t, 30) ? 'proud' : 'smug'; look = -.4; lookY = .4; armR = inL(t, 30) ? [70, 110] : [14, 8]; }
      if (s === 7) { expr = t > LS(129) ? 'grin' : 'smile'; }
      H.draw({ expr, look, lookY, sweat, bob, armR, armL, blink: bl(t, 1, LS(13), LS(26)), lit: -1, shade: '#e3def2', rim: { color: '#ffe6c0', a: .3 } });
      H.castFrom(dyn.evKey);
    }
  }
  // ================= OFİS
  if (set === 'ofis') {
    const H = cast.kahraman; H.show(); H.place(ox + OF.me.x, -.34, OF.me.z, cam, tint);
    const sleepy = s === 2 && !inL(t, 39, 47) || inL(t, 4) || (s === 7);
    const nod = sleepy && (inL(t, 33) || inL(t, 37) || inL(t, 43) || inL(t, 4)) ? (Math.sin(t * 2.2) > .6 ? 1 : 0) : 0;
    let expr = sleepy ? 'neutral' : 'focused', lid = sleepy ? .55 : 0, lookY = sleepy ? -.3 : 0;
    if (inL(t, 34)) { expr = 'worried'; lid = 0; lookY = .2; }
    if (inL(t, 48, 49)) { expr = inL(t, 49) ? 'smug' : 'surprised'; lid = 0; }
    if (inL(t, 52)) { expr = 'proud'; lid = 0; }
    H.draw({ expr, lid, lookY, look: inL(t, 34) ? .5 : 0, tilt: nod ? 14 : 0, armR: [40, 70], armL: [40, 70], blink: nod ? 1 : bl(t, 3), lit: -1, shade: '#e3def2' });
    H.castFrom(dyn.ofKey);
    // the boss walks in for 34-37 and 50-51
    if (inL(t, 34, 37) || inL(t, 50, 51)) {
      const P = cast.patron; P.show();
      const a0 = inL(t, 34, 37) ? LS(34) : LS(50), walk = clamp01((t - a0 + .2) / 1.2);
      P.place(ox + lerpN(3.2, OF.boss.x, walk), 0, OF.boss.z, cam, tint);
      const talk = mouthOn(WF(34, 'kan'), LE(34));
      const laugh = inL(t, 34) && t > LE(34) - .2 || inL(t, 35);
      P.draw({ expr: inL(t, 36, 37) ? 'surprised' : laugh ? 'laugh' : 'smug', laughMarks: laugh ? .8 : 0, lid: !laugh ? .25 : 0, mouth: laugh ? .5 + .5 * Math.abs(Math.sin(t * 12)) : talk, bob: walk < 1 ? -Math.abs(Math.sin(t * 10)) * 10 : laugh ? -Math.abs(Math.sin(t * 12)) * 8 : 0,
        look: -.5, armR: laugh ? [30, 60] : walk < 1 ? [40 + 25 * Math.sin(t * 10), 20] : [70, 110], armL: [16, 10], blink: bl(t, 7), lit: 1, shade: '#e3def2' });
      P.castFrom(dyn.ofKey);
      if (laugh) focusP = P.mesh.position.clone().setY(1.6);
    }
  }
  // ================= BERBER (we look from the mirror side: the hero faces us)
  if (set === 'berber') {
    const front = cam.position.z < -1.5;
    dyn.poleTex.offset.y = (t * .4) % 1;
    dyn.mirror.userData.set(inL(t, 56, 59) || inL(t, 5) ? 1 : (s === 4 || inL(t, 127)) ? 2 : 0, t % 10);
    const H = cast.onluk; H.show(); H.place(ox + BR.chair.x, -.3, BR.chair.z - .12, cam, tint);
    let expr = 'smile', look = 0, lookY = 0, sweat = 0, armR = [30, 60];
    if (inL(t, 5) || inL(t, 56, 57)) { expr = 'surprised'; sweat = inL(t, 57) ? 1 : 0; lookY = .2; }
    if (inL(t, 58)) { expr = 'worried'; }
    if (inL(t, 66)) { expr = 'worried'; sweat = 1; }
    if (inL(t, 74, 76)) { expr = inL(t, 76) ? 'proud' : 'worried'; look = .3; }
    if (inL(t, 77)) { expr = 'focused'; }
    if (inL(t, 82, 84)) { expr = 'worried'; sweat = 1; }
    if (inL(t, 87, 89)) { expr = 'surprised'; }
    if (inL(t, 91)) { expr = 'proud'; }
    if (inL(t, 72, 73)) { expr = 'smile'; }
    H.draw({ expr, look, lookY, sweat, armR, armL: [30, 60], blink: bl(t, 4, LS(56), LS(75)), lit: 1, shade: '#e3def2', rim: { color: '#ffd0a0', a: .3 } });
    H.castFrom(dyn.brKey);
    if (front || !inL(t, 57)) {
      const U = cast.usta; U.show();
      const holdMirror = inL(t, 75, 76), snip = !holdMirror && !inL(t, 55, 57) && (s === 3 || s === 4);
      U.place(ox + BR.usta.x, 0, BR.usta.z, cam, tint);
      const talk = Math.max(mouthOn(WF(56, 'bak'), LE(56)), mouthOn(WF(76, 'dedenden'), LE(76)));
      const laugh = inL(t, 76) && t > WF(76, 'ensen');
      U.draw({ expr: laugh ? 'laugh' : inL(t, 55, 56) ? 'smug' : holdMirror ? 'proud' : inL(t, 6) || inL(t, 74) ? 'focused' : 'smile', laughMarks: laugh ? .7 : 0, lid: inL(t, 55, 56) ? .3 : 0, mouth: laugh ? .5 + .4 * Math.abs(Math.sin(t * 12)) : talk, look: -.6, lookY: .2,
        armR: holdMirror ? [150, 40] : inL(t, 55, 56) ? [110, 30] : snip ? [80 + 10 * Math.sin(t * 14), 70] : [20, 10], armL: holdMirror ? [140, 40] : [20, 10], blink: bl(t, 9), lit: 1, shade: '#e3def2' });
      U.castFrom(dyn.brKey);
      if (inL(t, 76) && laugh) focusP = U.mesh.position.clone().setY(1.55);
    }
  }
  // ================= LAB
  if (set === 'lab') {
    dyn.monitor.userData.set(...vizAt(t));
    // the spine model: discs squeeze with the chart
    const sq = s === 1 ? chartK(1, t) : 0; let y = .04;
    dyn.spine.forEach(([v, d]) => { v.position.y = y + .035; y += .07; if (d) { const h = .035 * (1 - .5 * sq); d.scale.y = 1 - .5 * sq; d.position.y = y + h / 2; y += h; } });
    // mosquitoes in the odour box: drift towards the left stocking ("33")
    const B = LB.box, pull = s === 6 ? clamp01((t - LS(118)) / 2) : 0;
    dyn.labMosq.forEach((m, k) => { const a = t * (3 + k * .7) + k * 2; m.position.set(OX.lab + B.x + Math.sin(a) * .18 * (1 - pull) - pull * (.45 + .05 * Math.sin(a)), 1.1 + Math.sin(a * 1.3) * .12, B.z + Math.cos(a) * .12); });
    // participants: in S1 they are measured; in S6 they wear stockings (blue arms)
    ['denek1', 'denek2', 'denek3'].forEach((n, k) => {
      const C = cast[n]; C.show(); C.place(ox + (k - 1) * 1.0 + .2, 0, LB.table.z - .95, cam, tint);
      let expr = 'neutral', armR = [14, 8], look = .2 - k * .2, lookY = 0, sweat = 0;
      if (s === 1) { expr = inL(t, 24) ? 'surprised' : 'focused'; lookY = .4; }
      if (s === 2) { expr = inL(t, 41) ? 'neutral' : 'smile'; }
      if (s === 3) { expr = inL(t, 71) ? 'surprised' : 'focused'; armR = inL(t, 71) && k === 1 ? [120, 90] : armR; }
      if (s === 4) { expr = inL(t, 90) ? 'smile' : 'focused'; }
      if (s === 6 || s === 0) { expr = inL(t, 120) && k === 0 ? 'grin' : inL(t, 117) ? 'smile' : 'focused'; armR = [60, 40]; sweat = inL(t, 120) && k === 0 ? 1 : 0; }
      C.draw({ expr, look, lookY, armR, sweat, blink: bl(t, 20 + k), lit: -1, shade: '#e3def2', rim: { color: '#bfe8ff', a: .3 } });
      C.castFrom(dyn.labKey);
    });
  }
  // ================= BALKON
  if (set === 'balkon') {
    dyn.bulbs.forEach((b, k) => b.scale.setScalar(1 + .15 * Math.sin(t * 3 + k)));
    const H = cast.gece, K = cast.komsu; H.show(); K.show();
    H.place(ox + BK.me.x, -.32, BK.me.z, cam, tint); K.place(ox + BK.komsu.x, -.32, BK.komsu.z, cam, tint);
    const itchy = s === 6 && !inL(t, 125, 126) || inL(t, 8) || (s === 7 && t < LS(128));
    const slap = itchy && Math.sin(t * 2.6) > .85;
    let he = itchy ? (slap ? 'angry' : 'worried') : 'smile';
    if (inL(t, 125, 126)) he = 'proud'; if (s === 7 && t > LS(128)) he = t > LS(130) - .1 ? 'grin' : 'smile';
    H.draw({ expr: he, sweat: itchy ? .8 : 0, look: .3, lookY: .1, armR: slap ? [150, 60] : [40, 70], armL: [40, 70], bob: slap ? -6 : 0, blink: bl(t, 5), lit: 1, shade: '#c8c0e8', rim: { color: '#ffc070', a: .45 } });
    const laugh = inL(t, 112) || inL(t, 110) && t > LS(110) + 1;
    K.draw({ expr: laugh ? 'laugh' : inL(t, 113) ? 'surprised' : 'smile', laughMarks: laugh ? .8 : 0, mouth: laugh ? .5 + .4 * Math.abs(Math.sin(t * 12)) : mouthOn(WF(112, 'senin'), LE(112)), bob: laugh ? -Math.abs(Math.sin(t * 12)) * 8 : 0,
      look: -.4, armR: laugh ? [30, 60] : [40, 70], armL: [40, 70], blink: bl(t, 6), lit: 1, shade: '#c8c0e8', rim: { color: '#ffc070', a: .45 } });
    H.castFrom(dyn.bkKey); K.castFrom(dyn.bkKey);
    if (laugh) focusP = K.mesh.position.clone().setY(1.3);
    // mosquitoes around your head (more after line 110)
    const n = itchy ? (t > LS(110) ? 5 : 3) : inL(t, 125, 126) ? 2 : 0;
    const RT = V(1, 0, 0).applyQuaternion(cam.quaternion), UP = V(0, 1, 0).applyQuaternion(cam.quaternion);
    const head = H.mesh.position.clone().setY(H.mesh.position.y + 1.7 * .86 - .32);
    dyn.mosq.forEach((m, k) => { if (k >= n) return; const a = t * (2.2 + k * .5) + k * 1.7; m.visible = true;
      m.position.copy(head).addScaledVector(RT, Math.cos(a) * (.32 + .05 * k)).addScaledVector(UP, Math.sin(a * 1.3) * .22 + .05);
      m.scale.set(Math.cos(a) > 0 ? -1 : 1, 1, 1); m.userData.set(t * 3 % 1); });
  }
  PF.guncelle(t);
  const F = focusP || cp.look;
  const look = { captions: t > dyn.hookEnd, focus: cam.position.distanceTo(F), coc: 4, range: 2.2, sat: 1.2, lift: [.09, .085, .15], bloom: .6, vignette: .2, tint: [1, 1, 1] };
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
  [22, 25, 'Tyrrell, Reilly ve Troup, 1985', 'Spine dergisi'],
  [28, 29, 'NASA (Scientific American)', 'Chang ve ark., 2016, Spine'],
  [36, 37, 'Bazar, Yun ve Lee, 2004', 'Medical Hypotheses'],
  [40, 43, 'Monk ve ark., 1996; Monk, 2005', 'Chronobiology International'],
  [45, 48, 'Murphy ve ark., 2016', 'eLife'],
  [50, 50, 'Reyner, Wells, Mortlock ve Horne, 2012', 'Physiology & Behavior'],
  [59, 62, 'Nahm, Navarini ve Kelly, 2013', 'Int. Journal of Trichology'],
  [63, 65, 'Sun ve ark., 2023 (NYU)', 'Nature'],
  [67, 68, 'Zhang ve ark., 2020 (Harvard)', 'Nature'],
  [70, 72, 'Rosenberg ve ark., 2021 (Columbia)', 'eLife'],
  [78, 80, 'Hamilton, 1942', 'American Journal of Anatomy'],
  [81, 84, 'StatPearls: Androgenetic Alopecia', 'NCBI (ABD Ulusal Sağlık Enstitüleri)'],
  [85, 88, 'Orentreich, 1959', 'Annals of the N.Y. Academy of Sciences'],
  [90, 90, 'Nyholt ve ark., 2003', 'J. of Investigative Dermatology'],
  [98, 104, 'Cleveland Clinic', 'Amerikan Oftalmoloji Akademisi'],
  [106, 106, 'Vingerhoets ve Bylsma, 2016', 'Emotion Review'],
  [114, 116, 'CDC; van Breugel ve ark., 2015', 'Current Biology'],
  [117, 123, 'De Obaldia ve ark., 2022 (Rockefeller)', 'Cell'],
  [124, 124, 'Fernández-Grandon ve ark., 2015', 'PLOS ONE'],
];
const NAMES = [[17, 'OMURGA DİSKLERİ'], [43, 'ÖĞLEDEN SONRA ÇUKURU'], [82, 'DHT'], [88, 'BAĞIŞÇI BASKINLIĞI'], [99, 'GÖZYAŞI KANALI'], [121, 'KARBOKSİLİK ASİTLER']];
const MATTERS = [[30, 30, 'Boyları karşılaştıracaksan', 'ikisini de aynı saatte ölç.'], [52, 52, 'Öğleden sonraki ağırlık', 'tembellik değil, vücut saati.'],
  [73, 73, 'Dışarı çıkmış bir tel', 'bir gecede rengini kaybedemez.'], [91, 91, 'Kellik bakım hatası değil:', 'kökün hormona hassasiyeti.'],
  [107, 107, 'Gözün ve burnun', 'tek bir sistemin iki ucu.'], [126, 126, 'Tatlı kan yok,', 'ama sivrisinek mıknatısı var.']];
const NOTES = [[37, 38, 'Beden, beyne giden kanı sıkı korur.'], [68, 69, 'Fare deneyi; insanda aynısı gösterilmedi.'], [72, 73, 'Birkaç kişide, birkaç telde görüldü.'], [118, 121, 'Deney Aedes aegypti sivrisineğiyle yapıldı.']];
export function overlay(g, t, ctx) {
  const Wd = ctx.W, Hd = ctx.H, s = Hd / 1080;
  kapakYazisi(g, t, Wd, Hd, { ust: 'şu an', dev: 'kısasın', alt: 'sabahkinden', until: dyn.hookEnd, fade: .25, y: .1 });
  g.save(); g.scale(s, s);
  const W2 = Wd / s;
  // title after the intro
  { const a = appear(t, LE(10) - .3, LS(11) + 1.6, .25, .3); if (a > 0) {
    g.save(); g.globalAlpha = a; g.fillStyle = 'rgba(30,24,60,.45)'; g.fillRect(0, 0, W2, 1080);
    const k = backOut(clamp01((t - LE(10) + .3) / .4)); g.translate(W2 / 2, 440); g.scale(k, k);
    inkText(g, 'BEDENİNİN BİR GÜNÜ', 0, -60, 120, YEL, { maxW: 1600 }); inkText(g, 'SABAHTAN GECEYE 6 TUHAF ŞEY', 0, 70, 70, '#ffffff', { maxW: 1500 });
    g.restore(); } }
  // clock cards (top left) at each section
  SEC0.slice(0, 6).forEach((i, n) => { const a = appear(t, LS(i) - 1.5, LS(i) + 2.2, .3, .4); if (a <= 0) return;
    const dx = -slideIn(t, LS(i) - 1.5) * 560; g.save(); g.globalAlpha = a; g.translate(dx, 0);
    panel(g, 60, 50, 460, 160, YEL); inkText(g, CLOCKS[n][0], 190, 112, 70, RED, { stroke: null }); inkText(g, CLOCKS[n][1], 390, 112, 40, PLUM, { stroke: null, maxW: 220 });
    for (let k = 0; k < 6; k++) { g.fillStyle = k <= n ? RED : '#ffffff'; g.strokeStyle = PLUM; g.lineWidth = 5; g.beginPath(); g.arc(150 + k * 50, 176, 13, 0, 6.29); g.fill(); g.stroke(); }
    g.restore(); });
  // name cards (top left)
  for (const [i, name] of NAMES) { const a = appear(t, LS(i) + .1, LE(i) + .6, .15, .3); if (a <= 0) continue;
    const k = backOut(clamp01((t - LS(i) - .1) / .3)); g.save(); g.globalAlpha = a; g.translate(60, 54); g.scale(k, k);
    const fs = 58; g.font = `900 ${fs}px ${FONT}`; const tw = Math.min(900, g.measureText(name).width + 90); panel(g, 0, 0, tw, 120, '#ffffff');
    inkText(g, name, tw / 2, 62, fs, RED, { stroke: null, maxW: tw - 70 }); g.restore(); }
  // sources (top right)
  for (const [a0, b0, who, where] of SOURCES) { const a = appear(t, LS(a0) + .2, LE(b0) + .2, .3, .3); if (a <= 0) continue;
    const dx = slideIn(t, LS(a0) + .2) * 780; g.save(); g.globalAlpha = a; g.translate(dx, 0);
    const w = 720; panel(g, W2 - w - 60, 54, w, 128, '#ffffff'); g.fillStyle = BLUE; g.beginPath(); g.roundRect(W2 - w - 60, 54, 22, 128, [28, 0, 0, 28]); g.fill();
    inkText(g, 'KAYNAK', W2 - w + 10, 84, 26, BLUE, { stroke: null, align: 'left' });
    inkText(g, who, W2 - w + 10, 122, 38, PLUM, { stroke: null, align: 'left', maxW: w - 100 }); inkText(g, where, W2 - w + 10, 160, 28, '#5a5070', { stroke: null, align: 'left', maxW: w - 100 });
    g.restore(); }
  // charts (right, under the source card): not while the lab monitor shows the same drawing
  if (dyn.curSet !== 'lab') for (const [mode, a0, b0, title] of CHARTS) { const a = appear(t, LS(a0), LE(b0) + .3); if (a <= 0) continue;
    g.save(); g.globalAlpha = a; const x = W2 - 700, y = 210, w = 640, h = 440; panel(g, x, y, w, h, CREAM); inkText(g, title, x + w / 2, y + 48, 36, PLUM, { stroke: null, maxW: w - 60 });
    g.save(); g.translate(x + 20, y + 80); drawViz(g, w - 40, h - 100, mode, chartK(mode, t), mode === 16 ? (t > LS(103) ? t : -t) : t); g.restore(); g.restore(); }
  // notes (bottom left, above the captions)
  for (const [a0, b0, s1] of NOTES) { const a = appear(t, LS(a0), LE(b0) + .3); if (a <= 0) continue; g.save(); g.globalAlpha = a; panel(g, 60, 700, 820, 92, '#ffffff'); inkText(g, s1, 470, 746, 34, '#5a5070', { stroke: null, maxW: 760 }); g.restore(); }
  // "BU NEDEN ÖNEMLİ?"
  for (const [a0, b0, l1, l2] of MATTERS) { const a = appear(t, LS(a0), LE(b0) + 1.2, .2, .35); if (a <= 0) continue;
    const k = backOut(clamp01((t - LS(a0)) / .35)); g.save(); g.globalAlpha = a; g.translate(W2 / 2, 330); g.scale(k, k);
    panel(g, -520, -150, 1040, 300, YEL); inkText(g, 'BU NEDEN ÖNEMLİ?', 0, -78, 64, RED, { stroke: null });
    if (t > LS(a0) + .35) { inkText(g, l1, 0, 12, 50, PLUM, { stroke: null, maxW: 940 }); inkText(g, l2, 0, 82, 50, PLUM, { stroke: null, maxW: 940 }); }
    g.restore(); }
  // the recap sheet (127)
  { const a = appear(t, LS(127), LE(128) + .3); if (a > 0) {
    const R = [['07:00', 'Boyun daha uzun'], ['13:30', 'Öğle uykusu'], ['17:00', 'Beyaz tel'], ['17:20', 'Tepeden kellik'], ['21:00', 'Akan burun'], ['23:00', 'Sivrisinek seni seçer']];
    g.save(); g.globalAlpha = a; panel(g, 80, 110, 760, 560, CREAM); inkText(g, 'BİR GÜNDE 6 TUHAF ŞEY', 460, 170, 48, RED, { stroke: null });
    R.forEach(([h1, s2], k) => { const at = LS(127) + .3 + k * .35; if (t < at) return; const kk = backOut(clamp01((t - at) / .3));
      g.save(); g.translate(130, 250 + k * 68); g.scale(kk, kk); tick(g, 0, 0, 24, true); inkText(g, h1, 44, 0, 34, BLUE, { stroke: null, align: 'left' }); inkText(g, s2, 170, 0, 38, PLUM, { stroke: null, align: 'left', maxW: 560 }); g.restore(); });
    g.restore(); } }
  // end card
  { const a = appear(t, LS(130), DUR + 1, .3, .3); if (a > 0) {
    g.save(); g.globalAlpha = a; panel(g, W2 / 2 - 560, 70, 1120, 180, '#ffffff');
    inkText(g, 'Bir sonraki videoda', W2 / 2, 128, 56, PLUM, { stroke: null, maxW: 1040 });
    inkText(g, 'GÖRÜŞMEK ÜZERE!', W2 / 2, 200, 64, RED, { stroke: null });
    g.restore(); } }
  g.restore();
}
