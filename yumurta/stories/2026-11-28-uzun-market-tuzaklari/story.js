// Markette beyninin kurduğu 5 tuzak: Demek O Yüzden uzun yatay video (yumurta stili, 16:9), 28 Kasım 2026.
// Format: bir günün hikâyesi, evden kasaya 5 durak. Tür: derinlik (Shorts: seri konum, çapa, bedava, yasak/kıtlık, bekleme).
// Bilgiler ve kaynaklar SCRIPT.md'de. Deneyleri yapan gerçek araştırmacılar ÇİZİLMEZ; deney odasında yalnızca katılımcılar var.
// Setler (x ekseninde 100 m arayla, kamera set değiştirirken whip yapar):
//   EV (x=0) sabah: kapı, pencere, buzdolabı, konsol;  MARKET (x=100): giriş rafı + kahve makinesi (x-7), kampanya afişi (x-2.5),
//   raf arası "SON 2 ÜRÜN" (x+2.5), kasalar ve kuyruk (x+7.5);  DENEY ODASI (x=200): masa, beyaz tahta, çark, çikolata, kavanoz;
//   HAVALİMANI (x=300): bagaj bandı.
// Komik yan karakter: market müdürü (koca bıyık, önlük); her tuzakta bıyık altından güler, göz kırpar, ellerini ovuşturur.
// Zamanlama: her olay satıra ve satırdaki kelimeye bağlıdır (LS, LE, WI); saniye elle yazılmaz.
import * as THREE from 'three';
import { stoneTex, woodTex, tileTex, wallTex, painted, flat, rng } from '/engine/src/paint.js';
import { Toon, PLUM, flap, blinkAt } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { glow } from '/engine/src/fx.js';
import { holedWall, vistaMat, dayGardenTex } from '/engine/src/vista.js';
import { Parcaciklar } from '/engine/src/parcacik.js';
import { kancaYazisi } from '/lib/kanca.js';

export const NAME = '2026-11-28-uzun-market-tuzaklari';
export const ASPECT = '16:9';
export const FPS = 30;
export let DUR = 437;
export const CUES = [];

const S = smoother;
const ramp = (t, a, b) => S((t - a) / (b - a));
const clamp01 = x => Math.max(0, Math.min(1, x));
const lerpN = (a, b, k) => a + (b - a) * k;
const V = (...a) => new THREE.Vector3(...a);
const HDR = (r, g, b) => new THREE.Color().setRGB(r, g, b);
const backOut = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2;
const CREAM = '#fbf7ee', RED = '#e2463f', YEL = '#f2c23a', TEAL = '#3fb8a8', BLUE = '#3f86d6', GRAY = '#b9b2c6', GREEN = '#4ac86a';
const FONT = '"Arial Black", "Segoe UI Black", "Noto Sans", sans-serif';
let PF, cast = {}, dyn = { cards: [] }, sets = {};
const OX = { ev: 0, market: 100, lab: 200, hava: 300 };

// ---------------------------------------------------------------- time helpers (line / word of the script)
let WORDS = [], LF = [], LN = [];
const LS = i => WORDS[LF[i]].start;                         // line i starts
const LE = i => WORDS[LF[i] + LN[i] - 1].end;               // line i ends
const WI = (i, k) => WORDS[LF[i] + (k < 0 ? LN[i] + k : k)].start;   // k-th word of line i (negative: from the end)
const WE = (i, k) => WORDS[LF[i] + (k < 0 ? LN[i] + k : k)].end;
const inL = (t, a, b = a) => t >= LS(a) - .15 && t < (b + 1 < LN.length ? LS(b + 1) - .15 : DUR);
function shadows(g) {
  g.traverse(o => {
    if (!o.isMesh || o.isInstancedMesh) return;
    if (o.material.isMeshLambertMaterial) o.receiveShadow = true;
    if (/Box|Cylinder|Torus|Cone|Sphere/.test(o.geometry.type) && !o.userData.noShadow && o.material.isMeshLambertMaterial) o.castShadow = true;
  });
}
function card(scene, w, h, draw, { pw = 512, layer = 1 } = {}) {
  const c = document.createElement('canvas'); c.width = pw; c.height = Math.round(pw * h / w); draw(c.getContext('2d'), c.width, c.height);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false }));
  m.layers.set(layer); m.renderOrder = 20; m.visible = false; scene.add(m); dyn.cards.push(m); return m;
}
function dynCard(scene, w, h, draw, { pw = 512, steps = 30, layer = 1, track = true } = {}) {
  const c = document.createElement('canvas'); c.width = pw; c.height = Math.round(pw * h / w); const g = c.getContext('2d');
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false }));
  m.layers.set(layer); m.renderOrder = 20; m.visible = false; scene.add(m); if (track) dyn.cards.push(m);
  let key = null;
  m.userData.set = (...v) => { const q = v.map(x => typeof x === 'number' ? Math.round(x * steps) / steps : x), k = q.join(','); if (k === key) return; key = k; g.clearRect(0, 0, c.width, c.height); draw(g, c.width, c.height, ...q); t.needsUpdate = true; };
  return m;
}
// a flat sign that is part of the set (lit like the world, stays where it is)
function sign(g, w, h, draw, pos, { pw = 512, ry = 0, lit = true } = {}) {
  const c = document.createElement('canvas'); c.width = pw; c.height = Math.round(pw * h / w); draw(c.getContext('2d'), c.width, c.height);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), lit ? new THREE.MeshLambertMaterial({ map: t, transparent: true }) : new THREE.MeshBasicMaterial({ map: t, transparent: true }));
  m.position.set(...pos); m.rotation.y = ry; m.userData.noShadow = true; g.add(m); return m;
}
function dynSign(g, w, h, draw, pos, { pw = 768, ry = 0, steps = 30 } = {}) {
  const c = document.createElement('canvas'); c.width = pw; c.height = Math.round(pw * h / w); const x = c.getContext('2d');
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshLambertMaterial({ map: t, emissive: '#ffffff', emissiveMap: t, emissiveIntensity: .35 }));
  m.position.set(...pos); m.rotation.y = ry; m.userData.noShadow = true; g.add(m);
  let key = null;
  m.userData.set = (...v) => { const q = v.map(z => typeof z === 'number' ? Math.round(z * steps) / steps : z), k = q.join(','); if (k === key) return; key = k; x.clearRect(0, 0, c.width, c.height); draw(x, c.width, c.height, ...q); t.needsUpdate = true; };
  return m;
}
const box = (g, w, h, d, mat, x, y, z) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); b.position.set(x, y, z); g.add(b); return b; };
const cyl = (g, r0, r1, h, mat, x, y, z, seg = 18) => { const b = new THREE.Mesh(new THREE.CylinderGeometry(r0, r1, h, seg), mat); b.position.set(x, y, z); g.add(b); return b; };
function fitText(c, s, maxW, size, weight = 900) { let fs = size; c.font = `${weight} ${fs}px ${FONT}`; const m = c.measureText(s).width; if (m > maxW) { fs *= maxW / m; c.font = `${weight} ${fs}px ${FONT}`; } return fs; }
function inkText(c, s, x, y, size, fill = '#ffffff', { maxW = 1e9, align = 'center', stroke = PLUM, lw = .18 } = {}) {
  c.save(); c.textAlign = align; c.textBaseline = 'middle'; c.lineJoin = 'round';
  const fs = fitText(c, s, maxW, size); if (stroke) { c.strokeStyle = stroke; c.lineWidth = fs * lw; c.strokeText(s, x, y); }
  c.fillStyle = fill; c.fillText(s, x, y); c.restore(); return fs;
}

// ---------------------------------------------------------------- small drawings (shared by 3D cards and the 2D overlay)
function bottleAt(c, x, y, r, col = '#5ec2c8', fill = 1) {
  c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = r * .14;
  const body = () => { c.beginPath(); c.roundRect(x - r * .5, y - r * .6, r, r * 1.6, r * .25); };
  c.fillStyle = '#eef3fb'; body(); c.fill();
  c.save(); body(); c.clip(); c.fillStyle = col; c.fillRect(x - r, y + r * 1.0 - r * 1.6 * fill, r * 2, r * 1.6 * fill); c.restore(); body(); c.stroke();
  c.fillStyle = '#f2c23a'; c.beginPath(); c.roundRect(x - r * .22, y - r * .9, r * .44, r * .32, r * .08); c.fill(); c.stroke();
}
function cookieAt(c, x, y, r) {
  c.fillStyle = '#d89a4a'; c.strokeStyle = PLUM; c.lineWidth = r * .16; c.beginPath(); c.arc(x, y, r, 0, 6.29); c.fill(); c.stroke();
  c.fillStyle = '#5a3420'; for (const [dx, dy] of [[-.35, -.2], [.3, -.32], [.1, .3], [-.3, .38], [.45, .15]]) { c.beginPath(); c.arc(x + dx * r, y + dy * r, r * .13, 0, 6.29); c.fill(); }
}
function clockAt(c, x, y, r, ang) {
  c.fillStyle = '#ffffff'; c.strokeStyle = PLUM; c.lineWidth = r * .12; c.beginPath(); c.arc(x, y, r, 0, 6.29); c.fill(); c.stroke();
  c.lineCap = 'round'; c.lineWidth = r * .1; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.sin(ang / 12) * r * .45, y - Math.cos(ang / 12) * r * .45); c.stroke();
  c.lineWidth = r * .07; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.sin(ang) * r * .7, y - Math.cos(ang) * r * .7); c.stroke();
}
function anchorAt(c, x, y, r) {
  c.save(); c.translate(x, y); c.lineCap = c.lineJoin = 'round';
  for (const [lw, col] of [[r * .34, PLUM], [r * .18, '#9aa6c8']]) { c.strokeStyle = col; c.lineWidth = lw;
    c.beginPath(); c.arc(0, -r * .78, r * .18, 0, 6.29); c.moveTo(0, -r * .6); c.lineTo(0, r * .8); c.moveTo(-r * .4, -r * .3); c.lineTo(r * .4, -r * .3);
    c.moveTo(-r * .75, r * .25); c.quadraticCurveTo(-r * .6, r * .95, 0, r * .85); c.quadraticCurveTo(r * .6, r * .95, r * .75, r * .25); c.stroke(); }
  c.restore();
}
function tick(c, x, y, r, ok) {
  c.lineCap = c.lineJoin = 'round';
  for (const [lw, col] of [[r * .5, PLUM], [r * .26, ok ? GREEN : '#ff4a3f']]) { c.strokeStyle = col; c.lineWidth = lw; c.beginPath();
    if (ok) { c.moveTo(x - r * .6, y); c.lineTo(x - r * .15, y + r * .45); c.lineTo(x + r * .65, y - r * .5); } else { c.moveTo(x - r * .5, y - r * .5); c.lineTo(x + r * .5, y + r * .5); c.moveTo(x + r * .5, y - r * .5); c.lineTo(x - r * .5, y + r * .5); }
    c.stroke(); }
}
function personAt(c, x, y, r, col = BLUE, a = 1) {
  c.save(); c.globalAlpha *= a; c.fillStyle = col; c.strokeStyle = PLUM; c.lineWidth = r * .16;
  c.beginPath(); c.roundRect(x - r * .55, y - r * .1, r * 1.1, r * 1.3, r * .45); c.fill(); c.stroke();
  c.fillStyle = '#ffffff'; c.beginPath(); c.ellipse(x, y - r * .62, r * .55, r * .5, 0, 0, 6.29); c.fill(); c.stroke();
  c.fillStyle = PLUM; for (const d of [-.2, .2]) { c.beginPath(); c.arc(x + d * r, y - r * .6, r * .07, 0, 6.29); c.fill(); }
  c.restore();
}
function bubbleFrame(c, w, h) {
  c.fillStyle = CREAM; c.strokeStyle = PLUM; c.lineWidth = 14; c.lineJoin = 'round';
  c.beginPath(); for (let k = 0; k < 10; k++) { const a = k / 10 * 6.283; c.arc(w / 2 + Math.cos(a) * w * .36, h / 2 + Math.sin(a) * h * .33, w * .13, 0, 6.29); } c.fill();
  c.beginPath(); c.ellipse(w / 2, h / 2, w * .42, h * .38, 0, 0, 6.29); c.fill();
}

// ---------------------------------------------------------------- the thought bubble (one card, many contents)
const ITEMS = ['SÜT', 'YUMURTA', 'EKMEK', 'DOMATES', 'PEYNİR', 'DETERJAN', 'MUZ'];
// mode 0: shopping list. a = how many items written, b = memory state (0 all, 1 first+last only, 2 middle fly away, 3 last fly, 4 first locked)
// mode 1: shortcut arrow; 2: anchor pulling a number line (a = adjust progress); 3: price scale with a glowing zero; 4: "?" question
// mode 5: free shipping truck; 6: crowd wants it (a = people); 7: "YASAK" jar; 8: clock (a = speed); 9: half shampoo; 10: pen + paper list
function drawBubble(c, w, h, mode, a, b, ph) {
  bubbleFrame(c, w, h);
  const M = Math.round(mode), cx = w / 2, cy = h / 2;
  c.lineJoin = c.lineCap = 'round';
  if (M === 0 || M === 10) {
    const n = Math.round(a * 7), B = Math.round(b);
    for (let i = 0; i < 7; i++) {
      if (i >= n) break;
      const y = h * .17 + i * h * .11, keep = B === 0 || (B >= 1 && (i === 0 || i === 6)) || (B === 4 && i < 2);
      let alpha = 1, dx = 0;
      if (B === 1 && !keep) alpha = .25;
      if (B === 2 && (i === 2 || i === 3)) { alpha = Math.max(0, 1 - ph); dx = ph * w * .3; }
      if (B === 2 && i > 0 && i < 6 && i !== 2 && i !== 3) alpha = .25;
      if (B === 3 && i >= 5) { alpha = Math.max(0, 1 - ph); dx = ph * w * .35; }
      if (B === 4) alpha = i < 2 ? 1 : i >= 5 ? .35 : .25;
      c.save(); c.globalAlpha = alpha; c.translate(dx, -dx * .3);
      c.fillStyle = keep || B === 0 ? PLUM : GRAY; c.font = `900 ${h * .088}px ${FONT}`; c.textAlign = 'left'; c.textBaseline = 'middle';
      c.fillText(`${i + 1}. ${ITEMS[i]}`, w * .25, y);
      if (B === 1 && !keep) { c.fillStyle = RED; c.font = `900 ${h * .09}px ${FONT}`; c.fillText('?', w * .72, y); }
      c.restore();
      if (B === 4 && i < 2) { c.fillStyle = YEL; c.strokeStyle = PLUM; c.lineWidth = 6; c.beginPath(); c.roundRect(w * .16, y - h * .03, h * .06, h * .06, 6); c.fill(); c.stroke(); }
      if (M === 10) { c.strokeStyle = BLUE; c.lineWidth = 5; c.beginPath(); c.moveTo(w * .25, y + h * .045); c.lineTo(w * .7, y + h * .045); c.stroke(); }
    }
  } else if (M === 1) {
    c.strokeStyle = PLUM; c.lineWidth = h * .07; c.beginPath(); c.moveTo(w * .25, h * .7); c.lineTo(w * .25, h * .4); c.quadraticCurveTo(w * .25, h * .3, w * .4, h * .3); c.lineTo(w * .68, h * .3); c.stroke();
    c.strokeStyle = YEL; c.lineWidth = h * .04; c.stroke();
    c.fillStyle = YEL; c.strokeStyle = PLUM; c.lineWidth = 10; c.beginPath(); c.moveTo(w * .66, h * .2); c.lineTo(w * .8, h * .3); c.lineTo(w * .66, h * .4); c.closePath(); c.fill(); c.stroke();
    c.setLineDash([16, 14]); c.strokeStyle = GRAY; c.lineWidth = 9; c.beginPath(); c.moveTo(w * .25, h * .7); c.bezierCurveTo(w * .25, h * .95, w * .8, h * .9, w * .78, h * .5); c.stroke(); c.setLineDash([]);
    inkText(c, 'KESTİRME', w * .52, h * .52, h * .1, PLUM, { stroke: null });
  } else if (M === 2) {
    const y = h * .42; c.strokeStyle = PLUM; c.lineWidth = 9; c.beginPath(); c.moveTo(w * .18, y); c.lineTo(w * .82, y); c.stroke();
    for (let k = 0; k <= 4; k++) { c.beginPath(); c.moveTo(w * (.18 + k * .16), y - 14); c.lineTo(w * (.18 + k * .16), y + 14); c.stroke(); }
    anchorAt(c, w * .26, h * .68, h * .14);
    const x = lerpN(w * .26, w * .5, a); c.fillStyle = RED; c.strokeStyle = PLUM; c.lineWidth = 8; c.beginPath(); c.moveTo(x, y - 18); c.lineTo(x - 18, y - 46); c.lineTo(x + 18, y - 46); c.closePath(); c.fill(); c.stroke();
    c.setLineDash([12, 12]); c.strokeStyle = GRAY; c.beginPath(); c.moveTo(x + 24, y - 32); c.lineTo(w * .76, y - 32); c.stroke(); c.setLineDash([]);
    inkText(c, 'DOĞRU?', w * .76, y - 70, h * .065, PLUM, { stroke: null });
  } else if (M === 3) {
    [['10 TL', .3, BLUE], ['1 TL', .5, TEAL], ['0', .72, YEL]].forEach(([s, x, col], k) => {
      const big = k === 2, r = big ? h * (.16 + .01 * Math.sin(ph * 8)) : h * .1;
      c.fillStyle = col; c.strokeStyle = PLUM; c.lineWidth = 10; c.beginPath(); c.arc(w * x, h * .5, r, 0, 6.29); c.fill(); c.stroke();
      inkText(c, s, w * x, h * .5, big ? h * .16 : h * .06, PLUM, { stroke: null });
    });
    inkText(c, 'BEDAVA!', w * .72, h * .8, h * .08, RED, { stroke: null });
  } else if (M === 4) {
    inkText(c, '?', cx, cy, h * .4, YEL);
  } else if (M === 5) {
    c.fillStyle = TEAL; c.strokeStyle = PLUM; c.lineWidth = 10; c.beginPath(); c.roundRect(w * .22, h * .35, w * .36, h * .26, 14); c.fill(); c.stroke();
    c.fillStyle = '#ffffff'; c.beginPath(); c.roundRect(w * .58, h * .42, w * .17, h * .19, 12); c.fill(); c.stroke();
    for (const x of [.32, .66]) { c.fillStyle = PLUM; c.beginPath(); c.arc(w * x, h * .64, h * .06, 0, 6.29); c.fill(); }
    inkText(c, 'ÜCRETSİZ KARGO', cx, h * .24, h * .075, RED, { stroke: null, maxW: w * .6 });
    c.globalAlpha = .9; bottleAt(c, w * .4, h * .76, h * .06, '#e0b050'); c.globalAlpha = 1;
  } else if (M === 6) {
    const n = Math.round(a * 4);
    for (let k = 0; k < n; k++) personAt(c, w * (.24 + k * .17), h * .62, h * .11, [BLUE, RED, TEAL, '#e0873a'][k]);
    cookieAt(c, cx, h * .3, h * .09);
    for (let k = 0; k < n; k++) { c.strokeStyle = PLUM; c.lineWidth = 6; c.beginPath(); c.moveTo(w * (.24 + k * .17), h * .48); c.lineTo(cx, h * .4); c.stroke(); }
  } else if (M === 7) {
    c.fillStyle = 'rgba(200,230,255,.6)'; c.strokeStyle = PLUM; c.lineWidth = 10; c.beginPath(); c.roundRect(w * .38, h * .3, w * .24, h * .4, 20); c.fill(); c.stroke();
    cookieAt(c, cx, h * .56, h * .07);
    c.save(); c.translate(cx, h * .36); c.rotate(-.12); c.fillStyle = RED; c.beginPath(); c.roundRect(-w * .16, -h * .06, w * .32, h * .12, 10); c.fill(); c.stroke();
    inkText(c, 'YASAK', 0, 0, h * .08, '#ffffff', { stroke: null }); c.restore();
    inkText(c, '♥', w * .7, h * .3 - Math.abs(Math.sin(ph * 5)) * h * .03, h * .14, '#ff5a7a');
  } else if (M === 8) {
    clockAt(c, cx, cy, h * .26, ph * (a * 6.283));
    if (a < .2) { c.strokeStyle = BLUE; c.lineWidth = 8; for (let k = 0; k < 3; k++) { c.beginPath(); c.arc(cx, cy, h * (.3 + k * .04), -1.2 + k * .2, -.6 + k * .2); c.stroke(); } inkText(c, 'z z', w * .74, h * .3, h * .07, BLUE, { stroke: null }); }
  } else if (M === 9) {
    bottleAt(c, cx, h * .52, h * .16, '#5ec2c8', .5);
    inkText(c, 'YARIM ŞİŞE', cx, h * .2, h * .075, PLUM, { stroke: null });
  }
}

// ---------------------------------------------------------------- EV (x = 0), morning
const EVH = { x: .3, z: -1.0 }, DOOR = { x: -1.9, z: -2.9 };
function buildEv(scene) {
  const g = new THREE.Group(); g.position.x = OX.ev; scene.add(g);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(10, 8), painted(woodTex({ base: '#c08a58', rep: [5, 4] }))); fl.rotation.x = -Math.PI / 2; g.add(fl);
  const rug = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 1.4), painted(tileTex({ a: '#e2463f', b: '#f2ead8', ink: '#2a1a2c', rep: [3, 2] }))); rug.rotation.x = -Math.PI / 2; rug.position.set(-.2, .006, -.6); g.add(rug);
  const WX = [.9, 2.3], WY = [1.05, 2.35];
  const back = holedWall(10, 3.2, [WX[0], WY[0], WX[1], WY[1]], painted(stoneTex({ base: '#b9cbe6', seam: '#a5b8d8', bw: 64, bh: 64, rep: [10 / 1.4, 3.2 / 1.4] })));
  back.position.set(0, 0, -3); back.castShadow = true; g.add(back);
  const out = new THREE.Mesh(new THREE.PlaneGeometry(1.7, 1.6), vistaMat(dayGardenTex(), { yaw: .4, az: Math.PI / 2, el: [-.15, .5], gain: 1.15 })); out.position.set((WX[0] + WX[1]) / 2, (WY[0] + WY[1]) / 2, -3.3); g.add(out);
  const fr = flat('#f6f2ea'); for (const [w, h, x, y] of [[1.56, .09, 1.6, WY[1] + .03], [1.56, .09, 1.6, WY[0] - .03], [.09, 1.38, WX[0] - .03, 1.7], [.09, 1.38, WX[1] + .03, 1.7], [.05, 1.3, 1.6, 1.7]]) box(g, w, h, .2, fr, x, y, -2.95);
  const side = new THREE.Mesh(new THREE.PlaneGeometry(8, 3.2), painted(stoneTex({ base: '#c6d4ea', seam: '#b0c0dc', bw: 64, bh: 64, rep: [6, 2.4] }))); side.position.set(-3.6, 1.6, 0); side.rotation.y = Math.PI / 2; g.add(side);
  const band = new THREE.Mesh(new THREE.BoxGeometry(10, .3, .04), painted(tileTex({ a: '#3f86d6', b: '#f2ead8', rep: [30, 1] }))); band.position.set(0, .95, -2.96); g.add(band);
  // the front door (left on the back wall) with a warm frame
  const door = box(g, 1.0, 2.1, .08, painted(woodTex({ base: '#9a5a3a', vertical: true })), DOOR.x, 1.05, DOOR.z); dyn.evDoor = door;
  for (const [w, h, x, y] of [[.1, 2.25, DOOR.x - .55, 1.12], [.1, 2.25, DOOR.x + .55, 1.12], [1.2, .1, DOOR.x, 2.22]]) box(g, w, h, .16, flat('#f6f2ea'), x, y, DOOR.z + .02);
  cyl(g, .035, .035, .05, flat('#e0b050'), DOOR.x + .36, 1.05, DOOR.z + .07);
  // fridge on the right with the list magnet
  box(g, .82, 1.85, .7, flat('#f2f5fa'), 3.0, .925, -2.55); box(g, .04, .5, .04, flat('#9aa6b8'), 2.65, 1.25, -2.18);
  box(g, .8, .02, .02, flat('#c8d0dc'), 3.0, 1.35, -2.19);
  sign(g, .3, .4, (c, w, h) => { c.fillStyle = '#fffbe6'; c.fillRect(0, 0, w, h); c.strokeStyle = BLUE; c.lineWidth = 6; for (let k = 0; k < 6; k++) { c.beginPath(); c.moveTo(w * .15, h * (.2 + k * .12)); c.lineTo(w * (.5 + (k % 3) * .12), h * (.2 + k * .12)); c.stroke(); } c.fillStyle = RED; c.beginPath(); c.arc(w * .5, h * .06, w * .07, 0, 6.29); c.fill(); }, [2.8, 1.55, -2.19], { pw: 256 });
  // a console table with keys, a plant and the half bottle of shampoo
  const wood = painted(woodTex({ base: '#8f6444' }));
  box(g, 1.3, .05, .42, wood, -.1, .82, -2.7); for (const x of [-.7, .5]) box(g, .05, .82, .4, wood, x, .41, -2.7);
  cyl(g, .12, .09, .22, flat('#d8573a'), -.55, .95, -2.7); const leaf = new THREE.Mesh(new THREE.SphereGeometry(.2, 12, 10), flat('#4a9a5a')); leaf.position.set(-.55, 1.2, -2.7); g.add(leaf);
  const halfB = new THREE.Group(); halfB.position.set(.25, .85, -2.62); g.add(halfB); dyn.halfBottle = halfB;
  const bm = new THREE.MeshLambertMaterial({ color: '#dff2f6', transparent: true, opacity: .75 });
  const bb = new THREE.Mesh(new THREE.CylinderGeometry(.07, .07, .26, 18), bm); bb.position.y = .13; halfB.add(bb);
  const liq = new THREE.Mesh(new THREE.CylinderGeometry(.066, .066, .12, 18), flat('#5ec2c8')); liq.position.y = .06; halfB.add(liq);
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(.03, .04, .06, 12), flat('#f2c23a')); cap.position.y = .29; halfB.add(cap);
  // a coat hook with an empty bag next to the door
  box(g, .5, .05, .05, wood, DOOR.x + 1.05, 1.75, -2.94);
  const L = new THREE.Group();
  L.add(new THREE.HemisphereLight('#d8e2ff', '#a090b8', 2.7));
  const sun = new THREE.DirectionalLight('#ffd49a', 3.6); sun.position.set(1.6 + 2.2, 4.2, -3 - 4.5); sun.target.position.set(.2, 0, -.6);
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5, near: .5, far: 20 }); sun.shadow.bias = -.0008; sun.shadow.normalBias = .02; sun.shadow.radius = 3;
  L.add(sun); L.add(sun.target);
  const fill = new THREE.PointLight('#ffc888', 5, 8, 1.4); fill.position.set(-.4, 2.6, .8); L.add(fill);
  const ceilL = new THREE.PointLight('#fff0dc', 4, 7, 1.4); ceilL.position.set(.8, 2.9, -1.4); L.add(ceilL);
  L.position.x = OX.ev; scene.add(L); sets.ev = { g, L }; dyn.evSun = V(OX.ev + 3.8, 4.2, -7.5);
  shadows(g);
}

// ---------------------------------------------------------------- MARKET (x = 100)
const MK = {
  shelfA: { x: -7.0, z: -2.0 },      // coffee machine display
  promo: { x: -2.5, z: -2.2 },       // "1 alana 1 bedava" poster + shampoo pyramid
  aisle: { x: 2.6, z: -2.6 },        // the shelf with the red "son 2 ürün" tag
  kasa: { x: 7.6, z: -2.4 },         // checkout counters
};
const PROD = ['#e2463f', '#f2c23a', '#3f86d6', '#3fb8a8', '#e0873a', '#8a4ab0', '#f6f2ea', '#4ac86a', '#d8488a'];
function shelfUnit(g, x, z, { w = 2.4, h = 2.0, rows = 4, seed = 3, gap = null } = {}) {
  const R = rng(seed), wood = flat('#eef1f6'), side = flat('#c9d2e2');
  box(g, w, h, .06, side, x, h / 2, z - .25);
  for (const s of [-1, 1]) box(g, .05, h, .5, side, x + s * w / 2, h / 2, z);
  for (let r = 0; r < rows; r++) {
    const y = .18 + r * (h - .2) / rows; box(g, w, .04, .5, wood, x, y, z);
    box(g, w, .07, .02, flat(r % 2 ? '#3fb8a8' : '#e2463f'), x, y + .02, z + .25);     // price strip
    let px = x - w / 2 + .1;
    while (px < x + w / 2 - .14) {
      const bw = .12 + R() * .14, bh = .16 + R() * .2, col = PROD[Math.floor(R() * PROD.length)];
      const skip = gap && r === gap.row && px > x + gap.x0 && px < x + gap.x1;
      if (!skip) { const b = box(g, bw, bh, .26 + R() * .1, flat(col), px + bw / 2, y + .02 + bh / 2, z - .02); b.userData.noShadow = R() < .6; }
      px += bw + .025;
    }
  }
}
function buildMarket(scene) {
  const g = new THREE.Group(); g.position.x = OX.market; scene.add(g);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(26, 14), painted(tileTex({ a: '#d6dcea', b: '#f4f6fb', ink: '#c2cadc', rep: [26, 14] }))); fl.rotation.x = -Math.PI / 2; fl.position.z = -.5; g.add(fl);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(26, 4.2), painted(stoneTex({ base: '#bfe3dc', seam: '#a9d2ca', bw: 96, bh: 64, rep: [16, 3] }))); wall.position.set(0, 2.1, -3.4); g.add(wall);
  const band = new THREE.Mesh(new THREE.BoxGeometry(26, .34, .05), painted(tileTex({ a: '#e2463f', b: '#f6f2ea', rep: [60, 1] }))); band.position.set(0, 2.9, -3.36); g.add(band);
  const ceil = new THREE.Mesh(new THREE.PlaneGeometry(26, 14), flat('#e8ecf4')); ceil.rotation.x = Math.PI / 2; ceil.position.set(0, 4.2, -.5); g.add(ceil);
  for (let x = -10; x <= 10; x += 2.5) for (const z of [-2.2, .6]) { const p = box(g, 1.4, .04, .3, new THREE.MeshBasicMaterial({ color: HDR(1.25, 1.22, 1.15) }), x, 4.17, z); p.userData.noShadow = true; }
  // aisle signs hanging from the ceiling
  for (const [x, s, col] of [[MK.shelfA.x, 'ELEKTRONİK', BLUE], [MK.promo.x, 'KAMPANYA', RED], [MK.aisle.x, 'KAHVALTILIK', TEAL], [MK.kasa.x, 'KASALAR', '#8a4ab0']]) {
    sign(g, 1.6, .42, (c, w, h) => { c.fillStyle = col; c.strokeStyle = PLUM; c.lineWidth = 10; c.beginPath(); c.roundRect(5, 5, w - 10, h - 10, 18); c.fill(); c.stroke(); inkText(c, s, w / 2, h / 2 + 2, h * .5, '#ffffff', { maxW: w * .86, stroke: null }); }, [x, 3.45, -2.8], { pw: 512 });
    for (const d of [-.6, .6]) cyl(g, .008, .008, .72, flat('#5a5a6a'), x + d, 3.84, -2.8, 4);
  }
  // shelves along the back wall
  for (const [x, seed] of [[-10.6, 1], [-4.8, 2], [-.2, 4], [4.9, 5], [11, 6]]) shelfUnit(g, x, -3.05, { w: 2.3, seed });
  // A: the coffee machine on a display table, the price card next to it
  const A = MK.shelfA;
  box(g, 1.3, .9, .7, flat('#e2e7f0'), A.x, .45, A.z); box(g, 1.34, .04, .74, flat('#3f86d6'), A.x, .9, A.z);
  const cm = new THREE.Group(); cm.position.set(A.x - .15, .92, A.z - .05); g.add(cm);
  const steel = flat('#c9d0dc'), black = flat('#2a2630');
  box(cm, .36, .5, .32, black, 0, .25, 0); box(cm, .38, .08, .36, steel, 0, .54, 0); box(cm, .28, .06, .2, steel, 0, .05, .12);
  box(cm, .1, .12, .1, steel, 0, .32, .2); cyl(cm, .05, .045, .09, flat('#f6f2ea'), 0, .13, .12);
  const lamp = new THREE.Mesh(new THREE.SphereGeometry(.02, 8, 6), new THREE.MeshBasicMaterial({ color: HDR(2, .5, .4) })); lamp.position.set(.12, .45, .165); cm.add(lamp);
  dyn.price = dynSign(g, .62, .44, drawPrice, [A.x + .42, 1.18, A.z + .2], { pw: 640, ry: -.12 });
  box(g, .03, .32, .03, flat('#5a5a6a'), A.x + .42, 1.0, A.z + .18);
  // B: the big poster on two poles + a pyramid of shampoo bottles
  const B = MK.promo;
  dyn.poster = dynSign(g, 2.1, 1.3, drawPoster, [B.x, 2.0, B.z - .05], { pw: 900 });
  for (const s of [-1, 1]) cyl(g, .03, .03, 2.6, flat('#5a5a6a'), B.x + s * 1.0, 1.3, B.z - .08, 8);
  box(g, 1.6, .5, .8, flat('#f2c23a'), B.x, .25, B.z + .45);
  const shm = flat('#5ec2c8'), shc = flat('#f2c23a');
  dyn.shampoos = [];
  for (let r = 0; r < 3; r++) for (let k = 0; k < 4 - r; k++) for (let d = 0; d < 2; d++) {
    const x = B.x + (k - (3 - r) / 2) * .2, y = .5 + .13 + r * .27, z = B.z + .3 + d * .22;
    const b = cyl(g, .07, .075, .26, r % 2 ? flat('#e2463f') : shm, x, y, z, 14); const c = cyl(g, .03, .035, .06, shc, x, y + .16, z, 10);
    if (r === 2) dyn.shampoos.push(b, c);
  }
  // C: the aisle shelf with an almost empty slot, two items and the red tag
  const C = MK.aisle;
  shelfUnit(g, C.x, C.z, { w: 2.6, seed: 9, gap: { row: 2, x0: -.55, x1: .55 } });
  dyn.last2 = [];
  for (const dx of [-.12, .12]) { const b = box(g, .18, .26, .3, flat('#8a4ab0'), C.x + dx, .18 + 2 * (2.0 - .2) / 4 + .15, C.z - .02); dyn.last2.push(b); }
  dyn.tag = sign(g, .5, .22, (c, w, h) => { c.fillStyle = RED; c.strokeStyle = PLUM; c.lineWidth = 8; c.beginPath(); c.roundRect(4, 4, w - 8, h - 8, 12); c.fill(); c.stroke(); inkText(c, 'SON 2 ÜRÜN!', w / 2, h / 2 + 2, h * .5, '#ffffff', { maxW: w * .86, stroke: null }); }, [C.x + .34, .18 + 2 * (2.0 - .2) / 4 + .07, C.z + .27], { pw: 512, lit: false });
  // D: three checkout counters, the register, a wall clock
  const D = MK.kasa;
  dyn.counters = [];
  for (const k of [0, 1, 2]) {
    const x = D.x + (k - 1) * 1.9;
    box(g, .7, .9, 1.7, flat('#e9edf5'), x + .6, .45, D.z + .4); box(g, .62, .03, 1.5, black, x + .6, .91, D.z + .4);
    box(g, .3, .3, .25, flat('#3a4a6a'), x + .6, 1.08, D.z - .25); box(g, .26, .18, .03, new THREE.MeshBasicMaterial({ color: HDR(.6, 1.1, 1.2) }), x + .6, 1.18, D.z - .37);
    sign(g, .28, .28, (c, w, h) => { c.fillStyle = YEL; c.strokeStyle = PLUM; c.lineWidth = 8; c.beginPath(); c.arc(w / 2, h / 2, w * .42, 0, 6.29); c.fill(); c.stroke(); inkText(c, String(k + 1), w / 2, h / 2 + 2, h * .5, PLUM, { stroke: null }); }, [x + .6, 2.1, D.z + .4], { pw: 256, lit: false });
    cyl(g, .01, .01, 1.0, flat('#5a5a6a'), x + .6, 2.7, D.z + .4, 4);
  }
  dyn.mkClock = dynSign(g, .7, .7, (c, w, h, ang) => clockAt(c, w / 2, h / 2, w * .44, ang), [D.x + .2, 2.55, -3.35], { pw: 384 });
  const L = new THREE.Group();
  L.add(new THREE.HemisphereLight('#e4ecff', '#9a9ab8', 2.0));
  const key = new THREE.DirectionalLight('#fff0d8', 1.9); key.position.set(-4, 8, 6); key.target.position.set(0, 0, -1.5);
  key.castShadow = true; key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -13, right: 13, top: 6, bottom: -6, near: .5, far: 25 }); key.shadow.bias = -.0008; key.shadow.normalBias = .03; key.shadow.radius = 3;
  L.add(key); L.add(key.target);
  for (const x of [-7, -2.5, 2.6, 7.6]) { const p = new THREE.PointLight('#ffe8c8', 2.4, 6, 1.6); p.position.set(x, 3.6, 0); L.add(p); }
  L.position.x = OX.market; scene.add(L); sets.market = { g, L }; dyn.mkKey = V(OX.market - 4, 8, 6);
  shadows(g);
}
function drawPrice(c, w, h, strike, show700, glow) {
  c.fillStyle = '#ffffff'; c.strokeStyle = PLUM; c.lineWidth = 12; c.beginPath(); c.roundRect(6, 6, w - 12, h - 12, 26); c.fill(); c.stroke();
  c.fillStyle = YEL; c.beginPath(); c.roundRect(6, 6, w - 12, h * .22, [26, 26, 0, 0]); c.fill(); c.stroke();
  inkText(c, 'KAHVE MAKİNESİ', w / 2, h * .12, h * .1, PLUM, { stroke: null, maxW: w * .8 });
  inkText(c, '1.200 TL', w / 2, h * .42, h * .19, '#8a8496', { stroke: null });
  if (strike > 0) { c.strokeStyle = RED; c.lineWidth = h * .045; c.lineCap = 'round'; c.beginPath(); c.moveTo(w * .2, h * .48); c.lineTo(w * (.2 + .6 * strike), h * .36); c.stroke(); }
  if (show700 > 0) { c.save(); c.globalAlpha = show700; const s = 1 + glow * .06; c.translate(w / 2, h * .74); c.scale(s, s); inkText(c, '700 TL', 0, 0, h * .3, RED, { stroke: PLUM, lw: .08 }); c.restore(); }
}
function drawPoster(c, w, h, pop) {
  c.fillStyle = YEL; c.strokeStyle = PLUM; c.lineWidth = 16; c.beginPath(); c.roundRect(8, 8, w - 16, h - 16, 30); c.fill(); c.stroke();
  c.fillStyle = RED; c.beginPath(); c.roundRect(8, 8, w - 16, h * .3, [30, 30, 0, 0]); c.fill(); c.stroke();
  inkText(c, 'KAMPANYA!', w / 2, h * .17, h * .17, '#ffffff', { stroke: null });
  inkText(c, '1 ALANA', w * .5, h * .46, h * .17, PLUM, { stroke: null });
  const s = 1 + pop * .12; c.save(); c.translate(w * .5, h * .72); c.scale(s, s); c.rotate(-.04); inkText(c, '1 BEDAVA!', 0, 0, h * .24, RED, { stroke: PLUM, lw: .1 }); c.restore();
  bottleAt(c, w * .12, h * .6, h * .1); bottleAt(c, w * .88, h * .6, h * .1);
}

// ---------------------------------------------------------------- DENEY ODASI (x = 200)
const LB = { table: { x: 0, z: -1.25 } };
function buildLab(scene) {
  const g = new THREE.Group(); g.position.x = OX.lab; scene.add(g);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(10, 8), painted(tileTex({ a: '#c9d6ee', b: '#e6ecf8', ink: '#b2c0dc', rep: [10, 8] }))); fl.rotation.x = -Math.PI / 2; g.add(fl);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(10, 3.4), painted(stoneTex({ base: '#c8c2ee', seam: '#b4aee0', bw: 64, bh: 64, rep: [8, 2.6] }))); wall.position.set(0, 1.7, -3); g.add(wall);
  const side = new THREE.Mesh(new THREE.PlaneGeometry(8, 3.4), painted(stoneTex({ base: '#d2cdf2', seam: '#bcb6e6', bw: 64, bh: 64, rep: [6, 2.6] }))); side.position.set(3.8, 1.7, 0); side.rotation.y = -Math.PI / 2; g.add(side);
  const band = new THREE.Mesh(new THREE.BoxGeometry(10, .26, .04), painted(tileTex({ a: '#3fb8a8', b: '#f2ead8', rep: [30, 1] }))); band.position.set(0, .9, -2.96); g.add(band);
  // the whiteboard
  const fb = box(g, 2.9, 1.65, .06, flat('#7a7a8a'), 3.77, 1.85, -1.2); fb.rotation.y = -Math.PI / 2;
  dyn.board = dynSign(g, 2.8, 1.55, drawBoard, [3.72, 1.85, -1.2], { pw: 1100, ry: -Math.PI / 2 });
  // a lamp over the table, the table
  const wood = painted(woodTex({ base: '#b07a50' }));
  box(g, 2.8, .06, .9, wood, LB.table.x, .76, LB.table.z); for (const [x, z] of [[-1.3, -.38], [1.3, -.38], [-1.3, .38], [1.3, .38]]) box(g, .05, .76, .05, wood, x, .38, LB.table.z + z);
  const shade = new THREE.Mesh(new THREE.ConeGeometry(.32, .26, 24, 1, true), flat('#3a7a6a', { side: THREE.DoubleSide })); shade.position.set(0, 2.75, -1.1); g.add(shade);
  cyl(g, .008, .008, .7, flat('#3a3a4a'), 0, 3.2, -1.1, 4);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(.07, 12, 10), new THREE.MeshBasicMaterial({ color: HDR(2, 1.7, 1.1) })); bulb.position.set(0, 2.66, -1.1); bulb.userData.noShadow = true; g.add(bulb);
  // props on the table (shown per section)
  const P = dyn.lab = {};
  // the wheel of fortune on a stand
  P.wheel = new THREE.Group(); P.wheel.position.set(LB.table.x, .79, LB.table.z - .1); g.add(P.wheel);
  box(P.wheel, .1, .5, .1, flat('#5a5a6a'), 0, .25, 0);
  P.disc = new THREE.Mesh(new THREE.CylinderGeometry(.42, .42, .05, 48), [flat('#e0b050'), new THREE.MeshLambertMaterial({ map: wheelTex() }), flat('#e0b050')]);
  P.disc.rotation.x = Math.PI / 2; P.disc.position.set(0, .82, .08); P.wheel.add(P.disc);
  const ptr = new THREE.Mesh(new THREE.ConeGeometry(.05, .14, 3), flat(RED)); ptr.rotation.z = Math.PI; ptr.position.set(0, 1.3, .12); P.wheel.add(ptr);
  // chocolates: two trays with price cards
  P.choc = new THREE.Group(); P.choc.position.set(LB.table.x, .79, LB.table.z); g.add(P.choc);
  for (const [s, col, big] of [[-1, '#5a3420', 1], [1, '#a86a3a', 0]]) {
    box(P.choc, .6, .03, .4, flat('#f6f2ea'), s * .55, .015, 0);
    for (let k = 0; k < 6; k++) { const m = big ? new THREE.Mesh(new THREE.SphereGeometry(.045, 12, 10), flat(col)) : new THREE.Mesh(new THREE.ConeGeometry(.04, .06, 12), flat('#c8ccd8')); m.position.set(s * .55 + ((k % 3) - 1) * .15, .06, (Math.floor(k / 3) - .5) * .14); P.choc.add(m); }
  }
  P.chocCards = [-1, 1].map(s => dynSign(g, .42, .3, drawChocCard, [LB.table.x + s * .55, 1.12, LB.table.z + .28], { pw: 420 }));
  // cookie jars: left 10 cookies, right 2 (and later 10 -> 2)
  P.jars = new THREE.Group(); P.jars.position.set(LB.table.x, .79, LB.table.z); g.add(P.jars);
  const glass = new THREE.MeshLambertMaterial({ color: '#eef8ff', transparent: true, opacity: .16, depthWrite: false });
  P.cookies = [[], []];
  for (const [j, s] of [[0, -1], [1, 1]]) {
    const jar = new THREE.Mesh(new THREE.CylinderGeometry(.17, .17, .42, 24, 1, true), glass); jar.position.set(s * .5, .21, 0); jar.userData.noShadow = true; P.jars.add(jar);
    cyl(P.jars, .18, .18, .05, flat(j ? RED : BLUE), s * .5, .45, 0, 24);
    for (let k = 0; k < 10; k++) { const ck = new THREE.Mesh(new THREE.CylinderGeometry(.055, .055, .025, 16), flat('#d89a4a')); ck.position.set(s * .5 + ((k % 2) - .5) * .1, .03 + Math.floor(k / 2) * .04, ((k % 3) - 1) * .04); ck.rotation.z = (k % 3 - 1) * .3; P.jars.add(ck); P.cookies[j].push(ck); }
  }
  P.jarCards = [0, 1].map(j => dynSign(g, .34, .2, (c, w, h, n) => { c.fillStyle = '#ffffff'; c.strokeStyle = PLUM; c.lineWidth = 8; c.beginPath(); c.roundRect(4, 4, w - 8, h - 8, 12); c.fill(); c.stroke(); inkText(c, `${Math.round(n)} KURABİYE`, w / 2, h / 2 + 2, h * .4, PLUM, { stroke: null, maxW: w * .86 }); }, [LB.table.x + (j ? .5 : -.5), 1.38, LB.table.z + .05], { pw: 340 }));
  // the anchoring auction: a wine bottle and a keyboard
  P.auction = new THREE.Group(); P.auction.position.set(LB.table.x, .79, LB.table.z); g.add(P.auction);
  cyl(P.auction, .05, .05, .3, flat('#6a1a3a'), -.45, .15, 0, 16); cyl(P.auction, .02, .025, .12, flat('#6a1a3a'), -.45, .36, 0, 10);
  box(P.auction, .5, .03, .18, flat('#2a2630'), .4, .015, 0);
  for (let k = 0; k < 10; k++) box(P.auction, .035, .012, .035, flat('#e6e8f0'), .4 - .2 + k * .045, .036, -.03);
  const L = new THREE.Group();
  L.add(new THREE.HemisphereLight('#d4d8ff', '#8a84aa', 1.8));
  const spot = new THREE.SpotLight('#ffe0b0', 14, 8, .95, .55, 1.3); spot.position.set(0, 2.66, -1.1); spot.target.position.set(0, .7, -1.0);
  spot.castShadow = true; spot.shadow.mapSize.set(2048, 2048); spot.shadow.bias = -.0012; spot.shadow.radius = 4; L.add(spot); L.add(spot.target);
  const fill = new THREE.DirectionalLight('#b8c4ff', .9); fill.position.set(2, 3, 6); fill.target.position.set(0, 1, -1); L.add(fill); L.add(fill.target);
  L.position.x = OX.lab; scene.add(L); sets.lab = { g, L }; dyn.labKey = V(OX.lab, 2.66, -1.1);
  shadows(g);
  glow(scene, [OX.lab, 2.66, -1.1], '#ffd8a0', 1.0, .3);
}
function wheelTex() {
  const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d');
  const n = 20; for (let k = 0; k < n; k++) { g.fillStyle = [RED, YEL, BLUE, TEAL][k % 4]; g.beginPath(); g.moveTo(256, 256); g.arc(256, 256, 250, k / n * 6.283, (k + 1) / n * 6.283); g.closePath(); g.fill(); }
  g.strokeStyle = PLUM; g.lineWidth = 8; g.beginPath(); g.arc(256, 256, 248, 0, 6.29); g.stroke();
  g.fillStyle = '#ffffff'; g.font = `900 34px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle';
  for (let k = 0; k < n; k++) { const a = (k + .5) / n * 6.283; g.save(); g.translate(256 + Math.cos(a) * 190, 256 + Math.sin(a) * 190); g.rotate(a + Math.PI / 2); g.fillText(String(k * 5), 0, 0); g.restore(); }
  g.fillStyle = '#ffffff'; g.beginPath(); g.arc(256, 256, 40, 0, 6.29); g.fill(); g.stroke();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
// numbers on the wheel: segment k shows k*5; 10 is segment 2, 65 is segment 13. Angle that puts segment k under the pointer (top).
const wheelAngle = k => Math.PI + (k + .5) / 20 * 6.283;    // top of the disc shows canvas angle (psi - pi)
function drawChocCard(c, w, h, txt, hot) {
  c.fillStyle = hot ? YEL : '#ffffff'; c.strokeStyle = PLUM; c.lineWidth = 10; c.beginPath(); c.roundRect(5, 5, w - 10, h - 10, 18); c.fill(); c.stroke();
  inkText(c, String(txt), w / 2, h / 2 + 2, h * .42, hot ? RED : PLUM, { stroke: null, maxW: w * .86 });
}
// mode 0: list of words; 1: serial position curve (a = drawn, b = recency drop); 2: "count 30 s"; 3: the UN question;
// 4: last two digits; 5: Maister's rules; 6: blank
function drawBoard(c, w, h, mode, a, b) {
  c.fillStyle = '#fbfcff'; c.fillRect(0, 0, w, h); c.strokeStyle = '#d4dcec'; c.lineWidth = 3; for (let x = 0; x < w; x += 60) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, h); c.stroke(); }
  const M = Math.round(mode); c.lineJoin = c.lineCap = 'round';
  const pen = (col, lw = 10) => { c.strokeStyle = col; c.lineWidth = lw; };
  if (M === 0) {
    const words = ['ELMA', 'KAPI', 'BULUT', 'KALEM', 'TUZ', 'ŞAPKA', 'NEHİR', 'BARDAK', 'KEDİ', 'TAŞ', 'MASA', 'ÇİÇEK', 'YOL', 'SAAT', 'KUM'];
    const n = Math.round(a * words.length);
    words.slice(0, n).forEach((s, k) => { c.fillStyle = BLUE; c.font = `900 ${h * .08}px ${FONT}`; c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillText(`${k + 1}. ${s}`, w * (.08 + Math.floor(k / 5) * .31), h * (.22 + (k % 5) * .15)); });
    inkText(c, 'KELİME LİSTESİ', w / 2, h * .08, h * .07, RED, { stroke: null });
  } else if (M === 1) {
    const X0 = w * .1, X1 = w * .92, Y0 = h * .84, Y1 = h * .14;
    pen(PLUM, 8); c.beginPath(); c.moveTo(X0, Y1); c.lineTo(X0, Y0); c.lineTo(X1, Y0); c.stroke();
    c.fillStyle = PLUM; c.font = `900 ${h * .055}px ${FONT}`; c.textAlign = 'center'; c.fillText('LİSTEDEKİ SIRA', (X0 + X1) / 2, h * .95);
    c.save(); c.translate(w * .05, (Y0 + Y1) / 2); c.rotate(-Math.PI / 2); c.fillText('HATIRLANMA', 0, 0); c.restore();
    c.fillText('BAŞ', X0 + w * .06, Y0 - h * .04); c.fillText('SON', X1 - w * .05, Y0 - h * .04);
    const f = (u, drop) => { const pr = .55 * Math.exp(-u * 7), rc = (1 - drop) * .6 * Math.exp(-(1 - u) * 9); return .25 + pr + rc; };
    const N = 60, upto = Math.round(a * N);
    if (b > 0) { c.setLineDash([16, 14]); pen(GRAY, 9); c.beginPath(); for (let k = 0; k <= N; k++) { const u = k / N, x = lerpN(X0, X1, u), y = lerpN(Y0, Y1, f(u, 0)); k ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke(); c.setLineDash([]); }
    pen(b > 0 ? RED : BLUE, 14); c.beginPath();
    for (let k = 0; k <= upto; k++) { const u = k / N, x = lerpN(X0, X1, u), y = lerpN(Y0, Y1, f(u, b)); k ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke();
    if (b > .5) inkText(c, '30 SN SAYDIKTAN SONRA', w * .66, h * .2, h * .06, RED, { stroke: null });
  } else if (M === 2) {
    inkText(c, '30 SANİYE SAY:', w / 2, h * .25, h * .12, PLUM, { stroke: null });
    inkText(c, String(Math.floor(a * 30) + 1), w / 2, h * .62, h * .36, RED, { stroke: null });
  } else if (M === 3) {
    inkText(c, 'BM ÜLKELERİNİN', w / 2, h * .3, h * .11, PLUM, { stroke: null });
    inkText(c, 'YÜZDE KAÇI AFRİKA\'DAN?', w / 2, h * .5, h * .11, PLUM, { stroke: null, maxW: w * .9 });
    inkText(c, '% ?', w / 2, h * .76, h * .18, RED, { stroke: null });
  } else if (M === 4) {
    inkText(c, 'SOSYAL GÜVENLİK NO', w / 2, h * .18, h * .09, PLUM, { stroke: null });
    inkText(c, '•••-••-••', w * .38, h * .45, h * .15, GRAY, { stroke: null });
    c.fillStyle = YEL; c.beginPath(); c.roundRect(w * .62, h * .33, w * .2, h * .24, 18); c.fill(); inkText(c, a > .5 ? '87' : '12', w * .72, h * .45, h * .16, RED, { stroke: null });
    inkText(c, 'BU KADAR DOLAR VERİR MİSİN?', w / 2, h * .76, h * .075, BLUE, { stroke: null, maxW: w * .86 });
  } else if (M === 5) {
    inkText(c, 'KUYRUK KURALLARI', w / 2, h * .14, h * .09, RED, { stroke: null });
    const R = ['1. BOŞ GEÇEN BEKLEME DAHA UZUN GELİR', '2. BELİRSİZ BEKLEME DAHA UZUN GELİR'];
    R.slice(0, Math.round(a * 2)).forEach((s, k) => inkText(c, s, w * .5, h * (.4 + k * .22), h * .07, PLUM, { stroke: null, maxW: w * .9 }));
  }
}

// ---------------------------------------------------------------- HAVALİMANI (x = 300)
function buildHava(scene) {
  const g = new THREE.Group(); g.position.x = OX.hava; scene.add(g);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(20, 12), painted(tileTex({ a: '#cfd6e6', b: '#e8edf6', ink: '#bcc6da', rep: [10, 6] }))); fl.rotation.x = -Math.PI / 2; g.add(fl);
  const WX = [-6, 6], WY = [.6, 3.4];
  const back = holedWall(20, 4.2, [WX[0], WY[0], WX[1], WY[1]], painted(stoneTex({ base: '#c6cfe6', rep: [20 / 1.6, 4.2 / 1.6] })));
  back.position.set(0, 0, -4); g.add(back);
  const sky = new THREE.Mesh(new THREE.PlaneGeometry(13, 3.2), vistaMat(dayGardenTex({ seed: 44 }), { yaw: 0, az: Math.PI / 2, el: [-.1, .4], gain: 1.2 })); sky.position.set(0, 2.0, -4.4); g.add(sky);
  for (let x = -6; x <= 6; x += 1.5) box(g, .08, 2.8, .12, flat('#e8ecf4'), x, 2.0, -3.95);
  // the baggage carousel: an oval belt
  const belt = flat('#3a3a4a'), rim = flat('#c9d0dc');
  box(g, 5.0, .4, 1.2, rim, 0, .2, -1.6); box(g, 4.9, .04, 1.0, belt, 0, .42, -1.6);
  for (const s of [-1, 1]) { const e = new THREE.Mesh(new THREE.CylinderGeometry(.6, .6, .4, 28), rim); e.position.set(s * 2.5, .2, -1.6); g.add(e); const t = new THREE.Mesh(new THREE.CylinderGeometry(.5, .5, .042, 28), belt); t.position.set(s * 2.5, .42, -1.6); g.add(t); }
  dyn.bags = []; const R = rng(12);
  for (let k = 0; k < 9; k++) { const b = box(g, .34 + R() * .16, .22 + R() * .1, .26, flat([RED, BLUE, TEAL, YEL, '#8a4ab0', '#2a2630'][k % 6]), 0, .55, -1.6); dyn.bags.push(b); }
  sign(g, 1.8, .5, (c, w, h) => { c.fillStyle = YEL; c.strokeStyle = PLUM; c.lineWidth = 10; c.beginPath(); c.roundRect(5, 5, w - 10, h - 10, 18); c.fill(); c.stroke(); inkText(c, 'BAGAJ', w / 2, h / 2 + 2, h * .55, PLUM, { stroke: null }); }, [0, 3.55, -3.85], { pw: 512, lit: false });
  // a long corridor to the far gate on the right (the longer walk)
  box(g, 6, .02, 1.6, flat('#b8c4dc'), 6.5, .011, 1.2);
  sign(g, 1.4, .4, (c, w, h) => { c.fillStyle = BLUE; c.strokeStyle = PLUM; c.lineWidth = 9; c.beginPath(); c.roundRect(5, 5, w - 10, h - 10, 16); c.fill(); c.stroke(); inkText(c, 'KAPI 42 →', w / 2, h / 2 + 2, h * .5, '#ffffff', { stroke: null }); }, [8.5, 3.0, -3.85], { pw: 512, lit: false });
  const L = new THREE.Group();
  L.add(new THREE.HemisphereLight('#dfe8ff', '#9aa0b8', 2.1));
  const sun = new THREE.DirectionalLight('#ffe4b8', 2.4); sun.position.set(3, 6, -9); sun.target.position.set(0, 0, -1);
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -10, right: 10, top: 6, bottom: -6, near: .5, far: 25 }); sun.shadow.bias = -.0008; sun.shadow.normalBias = .03; sun.shadow.radius = 3;
  L.add(sun); L.add(sun.target);
  L.position.x = OX.hava; scene.add(L); sets.hava = { g, L }; dyn.havaSun = V(OX.hava + 3, 6, -9);
  shadows(g);
}

// ---------------------------------------------------------------- CAST
export const LOOK = {
  kahraman: { hair: '#3a2a24', cloth: '#2d7466', collar: true, buttons: '#e0b050', height: 1.7 },
  mudur: { mustache: '#2a1c18', hair: '#2a2024', cloth: '#c8463a', apron: true, buttons: '#e0b050', height: 1.8, headW: 284, headH: 258, bodyW: 220 },
  denek1: { hair: '#6a3a24', cloth: '#e0873a', pattern: 'stripes', height: 1.62 },
  denek2: { hair: '#2a2024', cloth: '#6a3a7a', buttons: '#e0b050', height: 1.68, headW: 258, headH: 242 },
  denek3: { beard: '#5a3a2a', beardLen: .5, hair: '#5a3a2a', cloth: '#3f86d6', pocket: true, height: 1.76 },
  yolcu1: { hair: '#8a5a3a', cloth: '#d8488a', height: 1.6 },
  yolcu2: { mustache: '#3a2a24', hair: '#3a2a24', cloth: '#4ac86a', height: 1.74 },
  yolcu3: { hair: '#2a2024', cloth: '#f2c23a', pattern: 'stripes', height: 1.66 },
  yolcu4: { hair: '#4a3a5a', cloth: '#8a8aa8', buttons: '#f6f2ea', height: 1.72, headW: 262 },
};

// ---------------------------------------------------------------- CAMERA
// a shot: where (set) and what. Positions are local to the set (x is added).
const SHOTS = {
  ev: {
    hero: { pos: [1.0, 1.58, 1.5], look: [.55, 1.58, -1.0], fov: 40 },
    heroW: { pos: [.6, 1.6, 3.2], look: [.1, 1.3, -1.2], fov: 46 },
    bubble: { pos: [1.25, 1.66, 1.35], look: [.95, 1.66, -1.0], fov: 40 },
    door: { pos: [.2, 1.5, 2.2], look: [-1.6, 1.3, -2.4], fov: 44 },
    bottle: { pos: [.55, 1.1, -1.55], look: [.25, .95, -2.62], fov: 34 },
    fridge: { pos: [1.4, 1.55, .6], look: [2.6, 1.35, -2.2], fov: 42 },
  },
  market: {
    hookP: { pos: [-2.75, 1.5, 1.25], look: [-2.85, 1.55, -1.2], fov: 46 },
    entrance: { pos: [-9.6, 1.7, 2.6], look: [-7.2, 1.25, -1.2], fov: 46 },
    coffee: { pos: [-6.3, 1.35, .3], look: [-6.9, 1.12, -2.0], fov: 38 },
    price: { pos: [-6.8, 1.24, -.9], look: [-6.58, 1.18, -1.8], fov: 36 },
    heroA: { pos: [-5.05, 1.6, 1.4], look: [-5.45, 1.58, -.75], fov: 40 },
    mudurA: { pos: [-7.6, 1.6, .6], look: [-8.25, 1.55, -1.7], fov: 40 },
    wide: { pos: [0, 2.6, 7.5], look: [0, 1.4, -2], fov: 52 },
    wideR: { pos: [4, 2.4, 6.5], look: [3, 1.3, -2], fov: 50 },
    promo: { pos: [-2.0, 1.6, 2.4], look: [-2.4, 1.5, -1.6], fov: 46 },
    heroB: { pos: [-1.35, 1.6, 1.45], look: [-1.65, 1.58, -.8], fov: 40 },
    mudurB: { pos: [-3.1, 1.55, .9], look: [-3.55, 1.5, -1.1], fov: 40 },
    aisle: { pos: [3.2, 1.45, .4], look: [2.8, 1.2, -2.5], fov: 40 },
    tag: { pos: [3.0, 1.22, -1.55], look: [2.85, 1.15, -2.4], fov: 34 },
    heroC: { pos: [3.95, 1.6, 1.05], look: [3.5, 1.58, -1.3], fov: 40 },
    kasa: { pos: [3.4, 1.9, 3.8], look: [6.8, 1.2, -1.5], fov: 48 },
    queue: { pos: [2.6, 1.5, 1.4], look: [4.2, 1.35, -1.1], fov: 40 },
    heroD: { pos: [2.75, 1.6, 1.0], look: [3.55, 1.58, -1.05], fov: 40 },
    clock: { pos: [6.6, 2.0, -.6], look: [7.8, 2.45, -3.3], fov: 38 },
    mudurD: { pos: [7.35, 1.55, -.35], look: [6.85, 1.55, -2.95], fov: 40 },
    lanes: { pos: [7.6, 3.2, 4.8], look: [7.4, .9, -1.2], fov: 50 },
    exit: { pos: [3.0, 1.6, 2.2], look: [4.6, 1.3, -.6], fov: 44 },
  },
  lab: {
    wide: { pos: [0, 1.75, 3.0], look: [0, 1.4, -1.6], fov: 50 },
    board: { pos: [1.05, 1.85, -1.2], look: [3.72, 1.85, -1.2], fov: 44 },
    table: { pos: [.4, 1.5, 1.0], look: [0, 1.0, -1.25], fov: 40 },
    people: { pos: [-.3, 1.55, 1.6], look: [0, 1.4, -2.0], fov: 42 },
    wheel: { pos: [.25, 1.68, .3], look: [0, 1.7, -1.3], fov: 42 },
    jars: { pos: [.15, 1.5, .85], look: [0, 1.15, -1.3], fov: 44 },
  },
  hava: {
    belt: { pos: [-1.0, 1.8, 3.8], look: [0, .8, -1.6], fov: 48 },
    people: { pos: [.6, 1.5, 1.8], look: [0, 1.3, -.6], fov: 42 },
    walk: { pos: [3.5, 1.9, 5.0], look: [6.5, 1.0, 1.0], fov: 50 },
    wide: { pos: [2, 2.6, 7.0], look: [2, 1.1, -1.5], fov: 54 },
  },
};
// [line, set, shot, how: 'w' whip (default when the set changes), 'g' glide, 'c' cut, opts]
const PLAN = [
  [0, 'market', 'hookP', 'c', { creep: .55, drift: .02 }],
  [1, 'market', 'entrance'], [2, 'market', 'kasa', 'w'], [3, 'market', 'heroD', 'g'], [4, 'market', 'mudurD', 'w'], [5, 'market', 'heroD', 'w'],
  [6, 'market', 'heroD', 'g', { pos: [2.3, 1.7, 1.2], look: [3.2, 1.75, -1.05] }], [7, 'market', 'wide', 'w', { creep: .05, drift: .3 }], [8, 'market', 'wideR', 'g', { creep: .05, drift: .3 }],
  [9, 'lab', 'table'], [10, 'ev', 'heroW'],
  // 1. durak: ev, list
  [11, 'ev', 'hero', 'g'], [12, 'ev', 'bubble', 'g'], [13, 'market', 'heroA'], [14, 'market', 'heroA', 'g', { pos: [-5.4, 1.9, .9], look: [-5.6, 2.0, -.9] }], [15, 'market', 'heroA', 'g'],
  [16, 'ev', 'hero'], [17, 'ev', 'bubble', 'g'], [18, 'lab', 'wide'], [19, 'lab', 'people', 'g'], [20, 'lab', 'board', 'w'], [22, 'lab', 'people', 'w'],
  [23, 'lab', 'wide', 'g'], [24, 'lab', 'board', 'g'], [25, 'lab', 'board', 'g', { fov: 40 }], [27, 'ev', 'bubble'], [29, 'ev', 'hero', 'g'], [30, 'lab', 'people'],
  [31, 'ev', 'fridge'], [32, 'ev', 'hero', 'w'],
  // 2. durak: çapa
  [34, 'market', 'entrance'], [35, 'market', 'coffee', 'g'], [36, 'market', 'price', 'g'], [37, 'market', 'heroA', 'w'], [39, 'market', 'mudurA', 'w'], [40, 'market', 'price', 'w'],
  [41, 'market', 'heroA', 'w'], [42, 'lab', 'wide'], [43, 'lab', 'wheel', 'g'], [44, 'lab', 'board', 'w'], [45, 'lab', 'people', 'w'], [47, 'lab', 'wheel', 'w'],
  [49, 'lab', 'board'], [50, 'lab', 'table', 'w'], [51, 'lab', 'people', 'w'], [53, 'market', 'heroA'], [56, 'market', 'coffee', 'w'], [58, 'market', 'heroA', 'g'],
  // 3. durak: bedava
  [59, 'market', 'promo'], [60, 'market', 'heroB', 'g'], [61, 'ev', 'bottle'], [62, 'market', 'heroB'], [63, 'market', 'heroB', 'g', { pos: [-1.1, 1.95, 1.2], look: [-1.55, 2.0, -.8] }],
  [65, 'lab', 'wide'], [66, 'lab', 'table', 'g'], [67, 'lab', 'table', 'g', { fov: 44 }], [68, 'lab', 'people', 'w'], [70, 'lab', 'table', 'w'], [72, 'lab', 'table', 'g', { fov: 44 }], [73, 'lab', 'people', 'w'],
  [74, 'market', 'mudurB'], [75, 'market', 'heroB', 'w'], [76, 'market', 'heroB', 'g', { pos: [-1.1, 1.95, 1.2], look: [-1.55, 2.0, -.8] }], [78, 'market', 'heroB', 'g'], [79, 'market', 'promo', 'w'],
  // 4. durak: kıtlık
  [81, 'market', 'tag'], [82, 'market', 'heroC', 'w'], [83, 'market', 'aisle', 'w'], [84, 'market', 'heroC', 'g', { pos: [4.2, 1.9, .8], look: [3.6, 1.95, -1.3] }],
  [85, 'lab', 'wide'], [86, 'lab', 'jars', 'g'], [87, 'lab', 'people', 'w'], [89, 'lab', 'jars', 'w'], [90, 'lab', 'jars', 'g', { fov: 34 }], [91, 'lab', 'people', 'w'],
  [93, 'market', 'heroC'], [94, 'market', 'heroC', 'g', { pos: [4.2, 1.9, .8], look: [3.6, 1.95, -1.3] }], [98, 'market', 'aisle', 'w'], [99, 'market', 'heroC', 'g'],
  // 5. durak: kasa
  [101, 'market', 'kasa'], [102, 'market', 'queue', 'g'], [103, 'market', 'clock', 'w'], [104, 'market', 'heroD', 'w'], [105, 'market', 'clock', 'w'], [106, 'market', 'heroD', 'w'],
  [107, 'market', 'heroD', 'g', { pos: [2.3, 1.7, 1.2], look: [3.2, 1.75, -1.05] }], [108, 'lab', 'board'], [111, 'market', 'lanes'], [113, 'market', 'queue', 'g'],
  [114, 'hava', 'wide'], [115, 'hava', 'people', 'g'], [117, 'hava', 'belt', 'w'], [118, 'hava', 'walk', 'w'], [120, 'hava', 'wide', 'g'], [121, 'hava', 'people', 'w'], [123, 'hava', 'belt', 'g'],
  [124, 'market', 'heroD'], [125, 'market', 'heroD', 'g', { pos: [2.3, 1.7, 1.2], look: [3.2, 1.75, -1.05] }], [126, 'market', 'queue', 'w'], [127, 'market', 'heroD', 'g'],
  // dönüş: ev
  [128, 'ev', 'door'], [129, 'ev', 'heroW', 'g'], [131, 'ev', 'hero', 'g'], [133, 'market', 'mudurD'], [134, 'ev', 'hero'], [135, 'ev', 'bubble', 'g'], [136, 'ev', 'hero', 'g'], [137, 'ev', 'heroW', 'w'],
];
let SETAT = [];                         // [t, set] for frame()
function cameraPath() {
  const keys = []; let prevSet = null;
  for (const [i, set, shot, how, o = {}] of PLAN) {
    const base = SHOTS[set][shot], ox = OX[set];
    const pos = (o.pos || base.pos).slice(), look = (o.look || base.look).slice(); pos[0] += ox; look[0] += ox;
    const t0 = i === 0 ? 0 : Math.max(0, LS(i) - .2);
    const mv = how || (set === prevSet ? 'g' : 'w');
    // long holds creep less (the lens would end far too tight on a 10 s hold)
    const nxt = PLAN[PLAN.findIndex(p => p[0] === i) + 1], hold = nxt ? LS(nxt[0]) - LS(i) : 4;
    const k = { t: t0, pos, look, fov: o.fov || base.fov, creep: o.creep ?? Math.min(.12, 6 / Math.max(1, hold * FPS) * 1.2), drift: o.drift ?? .05 };
    if (i) { k.move = mv === 'c' ? 'cut' : mv === 'w' ? 'whip' : 'glide'; k.dur = mv === 'w' ? .32 : mv === 'g' ? .9 : 0; if (mv === 'g') k.t = t0 + .45; }
    keys.push(k); SETAT.push([k.t - (k.dur || 0) / 2, set]); prevSet = set;
  }
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(WI(0, 2) + .02, .5); cp.kick(WI(59, -1) + .05, .5); cp.kick(WI(81, -1) + .05, .4); cp.kick(WI(105, -1), .4);
  return cp;
}

// ---------------------------------------------------------------- SETUP
export async function setup(ctx) {
  WORDS = ctx.words;
  const lines = await (await fetch(`/stories/${NAME}/voice/script.txt`)).text();
  let k = 0; for (const l of lines.split('\n').map(s => s.trim()).filter(Boolean)) { const n = l.split(/\s+/).length; LF.push(k); LN.push(n); k += n; }
  if (k !== WORDS.length) throw new Error(`script ${k} kelime, words.json ${WORDS.length}`);
  DUR = Math.ceil((LE(LN.length - 1) + .8) * FPS) / FPS;
  const { scene } = ctx;
  scene.background = new THREE.Color('#2e3a6e');
  buildEv(scene); buildMarket(scene); buildLab(scene); buildHava(scene);
  for (const [n, l] of Object.entries(LOOK)) cast[n] = new Toon(l, scene);
  dyn.bubble = dynCard(scene, 1.1, .88, drawBubble, { pw: 760, steps: 20 });
  dyn.dots = [.045, .07].map(r => card(scene, r * 2, r * 2, (c, w) => { c.fillStyle = CREAM; c.strokeStyle = PLUM; c.lineWidth = 16; c.beginPath(); c.arc(w / 2, w / 2, w * .42, 0, 6.29); c.fill(); c.stroke(); }, { pw: 128 }));
  dyn.anchor = card(scene, .32, .32, (c, w, h) => anchorAt(c, w / 2, h / 2, w * .4), { pw: 256 });
  dyn.sweat = card(scene, .1, .14, (c, w, h) => { c.fillStyle = '#9fd4ff'; c.strokeStyle = PLUM; c.lineWidth = 8; c.beginPath(); c.moveTo(w / 2, 6); c.quadraticCurveTo(w - 6, h * .6, w / 2, h - 6); c.quadraticCurveTo(6, h * .6, w / 2, 6); c.fill(); c.stroke(); }, { pw: 128 });
  // shopping bags (3D, carried at the hands)
  dyn.bagsH = [0, 1].map(s => { const g = new THREE.Group(); const b = new THREE.Mesh(new THREE.BoxGeometry(.3, .34, .16), flat('#f6f2ea')); b.position.y = -.2; g.add(b);
    const items = [[-.06, '#e2463f', .12], [.05, '#f2c23a', .1], [.0, '#3fb8a8', .14]]; for (const [x, col, hh] of items) { const it = new THREE.Mesh(new THREE.BoxGeometry(.08, hh, .06), flat(col)); it.position.set(x, -.03 + hh / 2, 0); g.add(it); }
    const hnd = new THREE.Mesh(new THREE.TorusGeometry(.07, .008, 6, 16, Math.PI), flat('#c8c0b0')); hnd.position.y = -.03; g.add(hnd);
    g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.layers.set(0); } }); g.visible = false; scene.add(g); return g; });
  dyn.basket = (() => { const g = new THREE.Group(); const b = new THREE.Mesh(new THREE.BoxGeometry(.36, .2, .24), flat('#e2463f')); b.position.y = -.14; g.add(b);
    dyn.basketItems = [0, 1].map(k => { const it = new THREE.Mesh(new THREE.CylinderGeometry(.04, .045, .2, 12), flat('#5ec2c8')); it.position.set(-.06 + k * .12, -.02, 0); it.visible = false; g.add(it); return it; });
    g.visible = false; scene.add(g); return g; })();
  PF = new Parcaciklar(scene);
  PF.ekle('konfeti', { t: WI(59, -1) + .05, pos: [OX.market + MK.promo.x, 2.4, MK.promo.z + .6], olcek: .9 });
  PF.ekle('kivilcim', { t: WI(136, -1), pos: [OX.ev + EVH.x + .35, 1.95, EVH.z + .2], olcek: .8 });
  dyn.cam = cameraPath();
  // sound cues
  const cue = (t, type, extra = {}) => CUES.push({ t: +t.toFixed(3), type, ...extra });
  cue(0, 'rise', { dur: .3 }); cue(WI(0, 2), 'boom');
  for (const [i, , , how] of PLAN) if (i && how !== 'g') cue(LS(i) - .25, 'whoosh');
  for (const i of [16, 40, 62, 83, 106]) cue(LS(i) + .05, 'lock');
  for (const i of [11, 34, 59, 81, 101]) cue(LS(i) - 1.2, 'shimmer');
  cue(WI(59, -1), 'shimmer'); cue(WI(36, 4), 'pen'); cue(WI(105, -1), 'boom');
  for (const i of [31, 56, 79, 98, 126]) cue(LS(i), 'rise', { dur: .4 });
  cue(WI(136, -1), 'shimmer'); cue(LS(128) - .3, 'whoosh');
}

// ---------------------------------------------------------------- PER FRAME
const vis = (s, on) => { sets[s].g.visible = on; sets[s].L.visible = on; };
function popCard(m, at, t, pos, base = 1, wob = true) {
  const k = t - at; m.visible = k >= 0; if (!m.visible) return 0;
  const s = .15 + .85 * backOut(Math.min(1, k / .2)); m.scale.setScalar(base * s); m.position.copy(pos);
  if (wob) m.rotation.z = Math.sin(k * 30) * .2 * Math.exp(-k * 7) + Math.sin(k * 2.2) * .03;
  return s;
}
const bl = (t, seed, ...swaps) => blinkAt(t, seed, swaps, FPS);
// the hero's bubble: which content, when (line ranges)
function bubbleState(t) {
  const listA = clamp01((t - WI(12, 0)) / Math.max(.5, LE(12) - WI(12, 0)) * 1.05);
  if (inL(t, 6)) return [1, 0, 0];
  if (inL(t, 11, 12)) return [0, t < LS(12) ? 0 : listA, 0];
  if (inL(t, 13)) return [0, 1, t > WI(13, 4) ? 1 : 0];
  if (inL(t, 14)) return [0, 1, 1];
  if (inL(t, 15)) return [0, 1, 2, clamp01((t - LS(15) - .3) / 1.2)];
  if (inL(t, 16, 17)) return [0, 1, 1];
  if (inL(t, 27)) return [0, 1, 3, clamp01((t - WI(27, -3)) / 1.0)];
  if (inL(t, 28)) return [0, 1, 4];
  if (inL(t, 29)) return [0, 1, 1];
  if (inL(t, 32, 33)) return [10, clamp01((t - LS(32)) / 2.2), 0];
  if (inL(t, 38)) return [4, 0, 0];
  if (inL(t, 41)) return [2, clamp01((t - LS(41)) / 2.5) * .6, 0];
  if (inL(t, 53, 55)) return [2, Math.min(.5, clamp01((t - LS(54)) / 2.4) * .5), 0];
  if (inL(t, 58)) return [4, 0, 0];
  if (inL(t, 63, 64)) return [3, 0, 0];
  if (inL(t, 76, 77)) return [3, 0, 0];
  if (inL(t, 78)) return [5, 0, 0];
  if (inL(t, 80)) return [4, 0, 0];
  if (inL(t, 84)) return [6, 1, 0];
  if (inL(t, 93, 94)) return [6, clamp01((t - LS(94)) / 2), 0];
  if (inL(t, 96, 97)) return [7, 0, 0];
  if (inL(t, 107)) return [8, .03, 0];
  if (inL(t, 125)) return [8, .03, 0];
  if (inL(t, 127)) return [8, 1, 0];
  if (inL(t, 132)) return [1, 0, 0];
  if (inL(t, 135)) return [3, 0, 0];
  return null;
}
function heroPlace(set, t) {
  // where the hero stands in each set (local), and what he carries
  if (set === 'ev') {
    if (inL(t, 128)) { const u = ramp(t, LS(128) - .2, LE(128)); return { p: [lerpN(DOOR.x + .1, EVH.x - .3, u), 0, lerpN(DOOR.z + .5, EVH.z, u)], bags: true }; }
    if (t > LS(128)) return { p: [EVH.x - .3, 0, EVH.z], bags: t < LS(133) };
    return { p: [EVH.x, 0, EVH.z] };
  }
  if (set === 'market') {
    if (inL(t, 0)) return { p: [MK.promo.x - 1.0, 0, MK.promo.z + 1.5], bags: true };
    if (inL(t, 1)) { const u = ramp(t, LS(1) - .2, LE(1) + .3); return { p: [lerpN(-10.2, -8.2, u), 0, lerpN(1.2, .2, u)], walk: true }; }
    if (t < LS(11)) return { p: [3.25, 0, -1.05], bags: true, zone: 'D' };
    if (t < LS(59)) {
      if (inL(t, 34)) { const u = ramp(t, LS(34) - .2, LE(34) + .4); return { p: [lerpN(-9.8, -8.0, u), 0, lerpN(1.0, .1, u)], walk: true }; }
      return { p: [-5.75, 0, -.75] };
    }
    if (t < LS(81)) return { p: [-1.95, 0, -.8], basket: true };
    if (t < LS(101)) return { p: [3.2, 0, -1.3], basket: true };
    if (t < LS(128)) return { p: [3.25, 0, -1.05], basket: true, zone: 'D' };
    return { p: [3.25, 0, -1.05], bags: true };
  }
  return null;
}
export function frame(t, ctx) {
  const { cam, env } = ctx;
  const cp = dyn.cam.apply(cam, t);
  const set = ['ev', 'market', 'lab', 'hava'][Math.max(0, Math.min(3, Math.round(cam.position.x / 100)))];
  for (const s of Object.keys(sets)) vis(s, s === set);
  for (const c of Object.values(cast)) c.hide();
  for (const m of dyn.cards) { m.visible = false; m.quaternion.copy(cam.quaternion); }
  for (const b of dyn.bagsH) b.visible = false; dyn.basket.visible = false;
  const ox = OX[set], RT = V(1, 0, 0).applyQuaternion(cam.quaternion), UP = V(0, 1, 0).applyQuaternion(cam.quaternion);
  const tint = [1, 1, 1];
  const H = cast.kahraman;
  let focusP = null;
  // ---------------- the hero
  const hp = heroPlace(set, t);
  if (hp) {
    const [x, y, z] = hp.p; H.show(); H.place(ox + x, y, z, cam, tint);
    let expr = 'neutral', armR = [12, 8], armL = [12, 8], look = .2, lookY = 0, sweat = 0, lid = 0, brow = 0, bob = 0;
    const wb = hp.walk ? Math.sin(t * 9) : 0;
    if (hp.walk) { bob = -Math.abs(wb) * 8; armR = [20 + wb * 18, 10]; armL = [20 - wb * 18, 10]; expr = 'smile'; }
    if (hp.bags) { armR = [14, 4]; armL = [14, 4]; }
    if (inL(t, 0)) { expr = 'grin'; look = .1; }
    if (inL(t, 2)) { expr = 'smile'; }
    if (inL(t, 3)) { expr = 'worried'; sweat = 1; look = -.4; lookY = .5; }
    if (inL(t, 5, 6)) { expr = inL(t, 6) ? 'focused' : 'neutral'; look = .5; lookY = -.3; }
    if (inL(t, 11, 12)) { expr = 'focused'; lookY = -.5; look = .4; }
    if (inL(t, 13)) { expr = 'smile'; look = .4; lookY = -.4; }
    if (inL(t, 14, 15)) { expr = 'worried'; look = .5; lookY = -.5; sweat = inL(t, 15) ? 1 : 0; }
    if (inL(t, 16, 17)) { expr = 'surprised'; look = .3; }
    if (inL(t, 27, 29)) { expr = inL(t, 28) ? 'smile' : 'focused'; look = .5; lookY = -.5; }
    if (inL(t, 31, 33)) { expr = 'proud'; armR = [70 + 10 * Math.sin(t * 6), 100]; look = .6; lookY = .4; }
    if (inL(t, 34)) { expr = 'smile'; }
    if (inL(t, 37)) { expr = 'grin'; look = -.6; armR = [120, 40]; }
    if (inL(t, 38)) { expr = 'focused'; look = .3; lookY = -.3; }
    if (inL(t, 41)) { expr = 'worried'; look = .4; lookY = -.5; }
    if (inL(t, 53, 55)) { expr = 'focused'; look = .4; lookY = -.5; }
    if (inL(t, 56, 58)) { expr = 'smug'; lid = .3; look = -.5; armR = [140, 60]; brow = .5; }
    if (inL(t, 60)) { expr = 'grin'; armR = [60, 30]; }
    if (inL(t, 62, 64)) { expr = 'surprised'; look = .4; lookY = -.3; }
    if (inL(t, 75, 78)) { expr = inL(t, 78) ? 'worried' : 'focused'; look = .4; lookY = -.5; }
    if (inL(t, 79, 80)) { expr = 'smug'; lid = .3; look = -.4; brow = .5; }
    if (inL(t, 81, 82)) { expr = 'surprised'; look = -.6; armR = inL(t, 82) ? [80, 20] : armR; }
    if (inL(t, 84)) { expr = 'focused'; look = .4; lookY = -.5; }
    if (inL(t, 93, 97)) { expr = inL(t, 97) ? 'grin' : 'focused'; look = .4; lookY = -.5; }
    if (inL(t, 98, 100)) { expr = 'smile'; lid = inL(t, 100) ? .8 : 0; look = .1; }
    if (inL(t, 101, 102)) { expr = 'neutral'; look = .5; }
    if (inL(t, 103, 104)) { expr = 'worried'; armL = [80, 140]; look = -.2; lookY = .4; }
    if (inL(t, 105, 107)) { expr = 'angry'; sweat = 1; brow = -.5; look = .4; lookY = -.4; }
    if (inL(t, 124, 125)) { expr = 'worried'; sweat = 1; look = .4; lookY = -.5; }
    if (inL(t, 126, 127)) { expr = 'smile'; armR = [70 + 8 * Math.sin(t * 3), 110]; look = .3; lookY = .3; }
    if (inL(t, 128)) { expr = 'smile'; }
    if (inL(t, 129, 132)) { expr = inL(t, 131, 132) ? 'smile' : 'proud'; look = .3; }
    if (inL(t, 134)) { expr = 'focused'; look = .3; lookY = -.4; }
    if (inL(t, 135)) { expr = 'smug'; lid = .3; armR = [150, 30]; }
    if (inL(t, 136)) { expr = 'proud'; armR = [160, 20]; }
    if (t > LS(137)) { expr = t > LS(139) ? 'grin' : 'smile'; armR = t > LS(139) ? [160 + 20 * Math.sin(t * 10), 10] : [12, 8]; look = 0; }
    const swaps = [0, 2, 3, 5, 11, 13, 14, 16, 27, 31, 34, 37, 38, 41, 53, 56, 60, 62, 75, 79, 81, 84, 93, 98, 101, 103, 105, 124, 126, 128, 129, 134, 135, 136, 137].map(i => LS(i));
    H.draw({ expr, look, lookY, lid, brow, sweat, bob, armR, armL, blink: lid > .6 ? 0 : bl(t, 1, ...swaps), lit: -1, shade: '#e3def2', rim: { color: '#ffe2b0', a: .3 } });
    H.castFrom(set === 'ev' ? dyn.evSun : dyn.mkKey);
    if (hp.bags) for (const s of [-1, 1]) { const hpos = H.hand(s); if (hpos) { dyn.bagsH[s < 0 ? 0 : 1].visible = true; dyn.bagsH[s < 0 ? 0 : 1].position.copy(hpos); dyn.bagsH[s < 0 ? 0 : 1].rotation.y = H.mesh.rotation.y; } }
    if (hp.basket) { const hpos = H.hand(1); if (hpos) { dyn.basket.visible = true; dyn.basket.position.copy(hpos); dyn.basket.rotation.y = H.mesh.rotation.y; dyn.basketItems.forEach((it, k) => it.visible = t > WI(60, 1) + k * .3); } }
    // the bubble
    const bs = bubbleState(t);
    if (bs) {
      const head = V(ox + x, 1.52, z), at = (r, u) => head.clone().addScaledVector(RT, r).addScaledVector(UP, u);
      let since = 0; for (let i = LN.length - 1; i >= 0; i--) if (t >= LS(i) - .15) { since = LS(i) - .15; break; }
      const ph = bs[3] ?? ((t - since) % 10);
      dyn.bubble.userData.set(bs[0], bs[1], bs[2], ph);
      dyn.dots.forEach((m, i) => popCard(m, since + i * .08, t, at(.2 + i * .1, .1 + i * .05), 1, false));
      popCard(dyn.bubble, since + .18, t, at(.88, .2), 1, false);
      dyn.bubble.position.y += Math.sin(t * 2) * .01;
      focusP = H.mesh.position.clone().setY(1.5);
    }
    if (sweat && (set === 'market')) { /* drawn on the face by Toon */ }
  }
  // ---------------- the manager (comic side character)
  const MD = cast.mudur;
  if (set === 'market') {
    let mp = null, st = {};
    if (t < LS(11)) mp = [MK.kasa.x + .6 - 1.9 + .55, 0, MK.kasa.z - .55];
    else if (t > LS(34) && t < LS(59)) mp = [-8.25, 0, -1.7];
    else if (t > LS(59) && t < LS(81)) mp = [-3.55, 0, -1.1];
    else if (t > LS(81) && t < LS(101)) mp = [1.0, 0, -2.0];
    else if (t > LS(101)) mp = [MK.kasa.x + .6 - 1.9 + .55, 0, MK.kasa.z - .55];
    if (mp) {
      MD.show(); MD.place(ox + mp[0], 0, mp[2], cam, tint);
      const laugh = inL(t, 4) || inL(t, 133), wink = inL(t, 39), rub = inL(t, 74);
      MD.draw({ expr: laugh ? 'laugh' : wink ? 'smug' : rub ? 'smug' : 'proud', laughMarks: laugh ? .9 : 0, lid: wink ? .85 : rub ? .4 : 0, brow: wink || rub ? .7 : 0, look: -.5,
        bob: laugh ? -Math.abs(Math.sin(t * 12)) * 10 : 0, mouth: laugh ? .5 + .5 * Math.abs(Math.sin(t * 12)) : 0,
        armR: rub ? [70 + 12 * Math.sin(t * 16), 120] : laugh ? [30, 60] : [16, 10], armL: rub ? [70 - 12 * Math.sin(t * 16), 120] : laugh ? [150, 20] : [16, 10],
        blink: wink ? 0 : bl(t, 3, LS(4), LS(39), LS(74), LS(133)), lit: -1, shade: '#e3def2', rim: { color: '#fff0d0', a: .3 } });
      MD.castFrom(dyn.mkKey);
      if (laugh || wink || rub) focusP = MD.mesh.position.clone().setY(1.55);
    }
    // the queue at the checkout (from the intro and the 5th stop)
    const Q = ['yolcu1', 'yolcu2', 'yolcu3', 'yolcu4'];
    if (t < LS(11) || t > LS(101)) Q.forEach((n, k) => {
      const P = cast[n]; P.show();
      let qx = MK.kasa.x - 1.9 + .2 - k * .62 + (k === 3 ? 0 : 0), qz = -1.05;
      const fast = inL(t, 112, 113) && k >= 2;           // the other lane moves on
      if (fast) { qx += 1.9; qz = -1.05 + .05; }
      P.place(ox + qx, 0, qz, cam, tint);
      P.draw({ expr: inL(t, 102) ? 'neutral' : k % 2 ? 'worried' : 'neutral', look: -.6, lookY: k === 1 ? .4 : 0, armR: k === 0 ? [80, 140] : [14, 8], blink: bl(t, 10 + k), lit: -1, shade: '#e3def2' });
      P.castFrom(dyn.mkKey);
    });
    // the price card: struck through on "bin iki yüz", 700 on "yedi yüz"
    dyn.price.userData.set(clamp01((t - WI(36, 4)) / .35), clamp01((t - WI(36, 7)) / .25), inL(t, 37) || inL(t, 40) ? (Math.sin(t * 8) + 1) / 2 : 0);
    dyn.poster.userData.set(inL(t, 59) ? clamp01(1 - Math.abs(t - WI(59, -1) - .1) * 3) : 0);
    // the anchor drops on the price ("çapa etkisi")
    if (inL(t, 40)) { const at = WI(40, 2), k2 = clamp01((t - at) / .35); popCard(dyn.anchor, at, t, V(ox + MK.shelfA.x + .42, lerpN(1.7, 1.26, k2 * k2), MK.shelfA.z + .36), 1, true); }
    // the clock: frozen, then running
    const ang = inL(t, 103, 107) ? 1.2 + Math.sin(t * 40) * .005 : t * .8;
    dyn.mkClock.userData.set(ang);
    dyn.last2.forEach(b => b.visible = true);
  }
  // ---------------- the lab: participants and props per experiment
  if (set === 'lab') {
    const D = ['denek1', 'denek2', 'denek3'], P = dyn.lab;
    const sec = t < LS(11) ? 3 : t < LS(34) ? 1 : t < LS(59) ? 2 : t < LS(81) ? 3 : t < LS(101) ? 4 : 5;
    D.forEach((n, k) => {
      const C2 = cast[n]; C2.show(); C2.place(OX.lab + (k - 1) * .95, 0, LB.table.z - .75, cam, tint);
      let expr = 'neutral', armR = [14, 8], look = 0, lookY = 0, mouth = 0, sweat = 0;
      if (sec === 1) { if (inL(t, 19) || inL(t, 24)) { expr = 'focused'; armR = [40, 120]; lookY = .7; } if (inL(t, 22)) { expr = 'worried'; } if (inL(t, 24)) mouth = .3 + .3 * Math.abs(Math.sin(t * 9 + k)); if (inL(t, 30)) expr = k === 1 ? 'neutral' : 'smile'; }
      if (sec === 2) { if (inL(t, 44, 46)) { expr = 'focused'; look = k - 1; } if (inL(t, 47, 48)) { expr = 'surprised'; armR = [120, 60]; } if (inL(t, 50, 51)) { expr = k === 2 ? 'grin' : 'focused'; armR = k === 2 ? [150, 30] : armR; } }
      if (sec === 3) { if (inL(t, 66, 67)) { expr = k === 0 ? 'smile' : 'focused'; look = -.5; } if (inL(t, 68)) expr = 'smile'; if (inL(t, 70, 73)) { expr = k === 2 ? 'grin' : 'surprised'; look = .5; armR = k === 2 ? [100, 40] : armR; } }
      if (sec === 4) { if (inL(t, 87, 88)) { expr = k === 1 ? 'grin' : 'smile'; mouth = .3 * Math.abs(Math.sin(t * 8 + k)); } if (inL(t, 90, 92)) { expr = k === 2 ? 'grin' : 'surprised'; armR = k === 2 ? [90, 30] : armR; } }
      if (sec === 5) { expr = 'focused'; lookY = -.4; }
      C2.draw({ expr, look, lookY, armR, mouth, sweat, blink: bl(t, 20 + k), lit: 1, shade: '#e3def2', rim: { color: '#ffe0b0', a: .35 } });
      C2.castFrom(dyn.labKey);
    });
    // props
    P.wheel.visible = sec === 2 && t < LS(49); P.choc.visible = sec === 3; P.jars.visible = sec === 4; P.auction.visible = sec === 2 && t >= LS(49);
    for (const c of P.chocCards) c.visible = sec === 3; for (const c of P.jarCards) c.visible = sec === 4;
    if (sec === 2) {
      // spin 1 stops on 10 (segment 2), spin 2 on 65 (segment 13)
      const s1 = LS(43), s2 = WI(43, 6);
      const target = t < s2 ? wheelAngle(2) - 6.283 * 3 : wheelAngle(13) - 6.283 * 6;
      const from = t < s2 ? 0 : wheelAngle(2) - 6.283 * 3, t0 = t < s2 ? s1 - .8 : s2 - .1, d = 1.4;
      P.disc.rotation.y = t < t0 ? from : lerpN(from, target, 1 - Math.pow(1 - clamp01((t - t0) / d), 3));
    }
    if (sec === 3) {
      const after = t < LS(11) || t > WI(70, 0);
      P.chocCards[0].userData.set(after ? '14 SENT' : '15 SENT', 0); P.chocCards[1].userData.set(after ? 'BEDAVA' : '1 SENT', after ? 1 : 0);
    }
    if (sec === 4) {
      const third = t > LS(90);
      const n0 = third ? Math.max(2, 10 - Math.floor(clamp01((t - WI(90, -4)) / 1.0) * 8)) : 10, n1 = 2;
      P.cookies[0].forEach((c, k) => c.visible = k < n0); P.cookies[1].forEach((c, k) => c.visible = k < n1);
      P.jarCards[0].userData.set(n0); P.jarCards[1].userData.set(n1);
    }
    // the whiteboard
    let bm = [6, 0, 0];
    if (inL(t, 18, 19)) bm = [0, clamp01((t - LS(18)) / 4), 0];
    else if (inL(t, 20, 22)) bm = [1, clamp01((t - LS(20)) / (LE(20) - LS(20))), 0];
    else if (inL(t, 23)) bm = [1, 1, 0];
    else if (inL(t, 24)) bm = [2, clamp01((t - LS(24)) / (LE(24) - LS(24))), 0];
    else if (inL(t, 25, 33)) bm = [1, 1, clamp01((t - LS(25)) / 1.2)];
    else if (sec === 2 && t < LS(49)) bm = [3, 0, 0];
    else if (sec === 2) bm = [4, inL(t, 51) ? 1 : 0, 0];
    else if (sec === 5) bm = [5, t > LS(110) ? 1 : t > LS(109) ? .5 : 0, 0];
    dyn.board.userData.set(...bm);
  }
  // ---------------- the airport
  if (set === 'hava') {
    const walk = inL(t, 118, 120), happy = inL(t, 121, 123);
    ['yolcu1', 'yolcu2', 'yolcu3', 'kahraman'].forEach((n, k) => {
      const P = cast[n]; P.show();
      let px = -1.6 + k * 1.05, pz = -.55;
      if (walk) { const u = clamp01((t - LS(118) - k * .3) / (LE(120) - LS(118))); px = lerpN(9.5, 1.5 + k * .6, u); pz = 1.2 + (k % 2) * .4; }
      P.place(OX.hava + px, 0, pz, cam, tint);
      const wb = walk ? Math.sin(t * 9 + k) : 0;
      P.draw({ expr: happy ? 'smile' : walk ? 'neutral' : (k % 2 ? 'angry' : 'worried'), look: walk ? -.8 : .2, lookY: walk ? 0 : .5, bob: walk ? -Math.abs(wb) * 8 : 0,
        armR: walk ? [20 + wb * 18, 10] : k === 3 ? [80, 140] : [14, 8], armL: walk ? [20 - wb * 18, 10] : [14, 8], blink: bl(t, 30 + k), lit: 1, shade: '#e3def2' });
      P.castFrom(dyn.havaSun);
    });
    // bags travel round the oval belt (they only start once the walk is longer)
    const sp = walk || happy ? .35 : .08;
    dyn.bags.forEach((b, k) => { const u = ((t * sp * .1 + k / dyn.bags.length) % 1) * 2 * (5 + Math.PI * .5), a = 5, r = .5;
      let x, z; if (u < a) { x = -2.5 + u; z = -1.6 + r; } else if (u < a + Math.PI * r) { const q = (u - a) / r; x = 2.5 + Math.sin(q) * r; z = -1.6 + Math.cos(q) * r; } else if (u < 2 * a + Math.PI * r) { x = 2.5 - (u - a - Math.PI * r); z = -1.6 - r; } else { const q = (u - 2 * a - Math.PI * r) / r; x = -2.5 - Math.sin(q) * r; z = -1.6 - Math.cos(q) * r; }
      b.position.set(x, .56, z); b.visible = !(inL(t, 114, 117)) || k % 3 === 0; });
  }
  PF.guncelle(t);
  const F = focusP || cp.look;
  const look = { focus: cam.position.distanceTo(F), coc: 5, range: 1.8, sat: 1.25, lift: [.1, .095, .17], bloom: .6, vignette: .2, tint: [1, 1, 1] };
  look.blur = cp.moving > .15 ? 10 : 0;
  return look;
}

// ---------------------------------------------------------------- 2D OVERLAY (titles, sources, charts, "BU NEDEN ÖNEMLİ?")
function panel(g, x, y, w, h, col = CREAM, a = 1) {
  g.save(); g.globalAlpha *= a; g.fillStyle = 'rgba(20,12,30,.28)'; g.beginPath(); g.roundRect(x + 8, y + 12, w, h, 28); g.fill();
  g.fillStyle = col; g.strokeStyle = PLUM; g.lineWidth = 10; g.beginPath(); g.roundRect(x, y, w, h, 28); g.fill(); g.stroke(); g.restore();
}
const appear = (t, a, b, fi = .25, fo = .25) => t < a || t > b ? 0 : Math.min(1, (t - a) / fi, (b - t) / fo);
const slideIn = (t, a) => 1 - backOut(clamp01((t - a) / .35));
const SOURCES = [
  [18, 21, 'Murdock, 1962', 'Journal of Experimental Psychology'],
  [23, 26, 'Glanzer ve Cunitz, 1966', 'J. of Verbal Learning and Verbal Behavior'],
  [42, 48, 'Tversky ve Kahneman, 1974', 'Science'],
  [49, 52, 'Ariely, Loewenstein ve Prelec, 2003', 'Quarterly Journal of Economics'],
  [65, 73, 'Shampanier, Mazar ve Ariely, 2007', 'Marketing Science'],
  [85, 92, 'Worchel, Lee ve Adewole, 1975', 'J. of Personality and Social Psychology'],
  [95, 97, 'Brehm, 1966', 'A Theory of Psychological Reactance'],
  [108, 110, 'Maister, 1985', 'The Psychology of Waiting Lines (Harvard)'],
  [114, 123, 'Stone, 2012', 'The New York Times'],
];
const NAMES = [[16, 'SERİ KONUM ETKİSİ'], [40, 'ÇAPA ETKİSİ'], [62, 'SIFIR FİYAT ETKİSİ'], [83, 'KITLIK ETKİSİ'], [106, 'BEKLEME PSİKOLOJİSİ']];
const STOPS = [[11, '1. DURAK', 'EVDE'], [34, '2. DURAK', 'İLK RAF'], [59, '3. DURAK', 'KAMPANYA'], [81, '4. DURAK', 'RAF ARASI'], [101, '5. DURAK', 'KASA']];
const MATTERS = [[31, 33, 'En önemlisini başa koy.', 'Ya da en iyisi: yaz.'], [56, 58, 'Üstü çizili fiyat bir çapa olabilir.', 'Sor: Ben kaç verirdim?'],
  [79, 80, 'Bedava olmasaydı', 'da ister miydim?'], [98, 100, '"Son 2 ürün" bir baskı olabilir.', 'Almadan önce bir nefes al.'], [126, 127, 'Kuyrukta aklını', 'bir şeyle meşgul et.']];
function bars(g, x, y, w, h, items, k, { max = 100, unit = '%' } = {}) {
  // items: [label, value, color]; k: 0..1 grow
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
  if (t < 2.5) kancaYazisi(g, t, Wd, Hd, 'BEDAVA BEYNİNİ KANDIRIYOR');
  g.save(); g.scale(s, s);
  const W2 = Wd / s;
  // hook text
  // the title after the intro (in the pause before stop 1)
  { const a = appear(t, LE(10) + .1, LS(11) - .25, .25, .3); if (a > 0) {
    g.save(); g.globalAlpha = a; g.fillStyle = 'rgba(30,24,60,.55)'; g.fillRect(0, 0, W2, 1080);
    const k = backOut(clamp01((t - LE(10) - .1) / .4)); g.translate(W2 / 2, 470); g.scale(k, k);
    inkText(g, 'MARKETTE BEYNİNİN KURDUĞU', 0, -70, 84, '#ffffff', { maxW: 1600 }); inkText(g, '5 TUZAK', 0, 60, 190, YEL);
    g.restore(); } }
  // the five traps teaser (line 7-8)
  { const a = appear(t, WI(7, 6), LE(8) + .2); if (a > 0) {
    const icons = ['LİSTE', 'ÇAPA', 'BEDAVA', 'SON 2', 'KUYRUK'];
    icons.forEach((s2, k) => { const at = WI(7, 6) + k * .28, kk = backOut(clamp01((t - at) / .3)); if (kk <= 0) return;
      g.save(); g.globalAlpha = a; g.translate(W2 / 2 + (k - 2) * 250, 190); g.scale(kk, kk); panel(g, -105, -60, 210, 120, [YEL, '#bfe3ff', '#ffd0d0', '#d8f2e8', '#e8dcff'][k]);
      inkText(g, `${k + 1}`, -62, 0, 60, RED, { stroke: null }); inkText(g, s2, 28, 0, 38, PLUM, { stroke: null, maxW: 120 }); g.restore(); });
  } }
  // stop cards (top left), at the start of each stop
  for (const [i, a1, b1] of STOPS) { const a = appear(t, LS(i) - 1.6, LS(i) + 2.6, .3, .4); if (a <= 0) continue;
    const dx = -slideIn(t, LS(i) - 1.6) * 520; g.save(); g.globalAlpha = a; g.translate(dx, 0);
    panel(g, 60, 50, 440, 150, YEL); inkText(g, a1, 280, 98, 56, RED, { stroke: null }); inkText(g, b1, 280, 158, 50, PLUM, { stroke: null, maxW: 380 });
    for (let k = 0; k < 5; k++) { g.fillStyle = k <= STOPS.findIndex(q => q[0] === i) ? RED : '#ffffff'; g.strokeStyle = PLUM; g.lineWidth = 5; g.beginPath(); g.arc(120 + k * 50, 226, 13, 0, 6.29); g.fill(); g.stroke(); }
    g.restore(); }
  // the name of each trap (top centre)
  for (const [i, name] of NAMES) { const a = appear(t, WI(i, 2) - .05, LE(i + 1) + .2, .15, .3); if (a <= 0) continue;
    const k = backOut(clamp01((t - WI(i, 2) + .05) / .3)); g.save(); g.globalAlpha = a; g.translate(W2 / 2, 130); g.scale(k, k);
    const fs = 86; g.font = `900 ${fs}px ${FONT}`; const tw = Math.min(1500, g.measureText(name).width + 110); panel(g, -tw / 2, -78, tw, 156, '#ffffff');
    inkText(g, name, 0, 4, fs, RED, { stroke: null, maxW: tw - 80 }); g.restore(); }
  // sources (top right)
  for (const [a0, b0, who, where] of SOURCES) { const a = appear(t, LS(a0) + .2, LE(b0) + .2, .3, .3); if (a <= 0) continue;
    const dx = slideIn(t, LS(a0) + .2) * 700; g.save(); g.globalAlpha = a; g.translate(dx, 0);
    const w = 640; panel(g, W2 - w - 60, 54, w, 128, '#ffffff'); g.fillStyle = BLUE; g.beginPath(); g.roundRect(W2 - w - 60, 54, 22, 128, [28, 0, 0, 28]); g.fill();
    inkText(g, 'KAYNAK', W2 - w + 10, 84, 26, BLUE, { stroke: null, align: 'left' });
    inkText(g, who, W2 - w + 10, 122, 40, PLUM, { stroke: null, align: 'left', maxW: w - 100 }); inkText(g, where, W2 - w + 10, 160, 28, '#5a5070', { stroke: null, align: 'left', maxW: w - 100 });
    g.restore(); }
  // charts (right side, under the source card)
  const chart = (a, title, fn) => { if (a <= 0) return; g.save(); g.globalAlpha = a; const x = W2 - 700, y = 210, w = 640, h = 420; panel(g, x, y, w, h, CREAM); inkText(g, title, x + w / 2, y + 50, 38, PLUM, { stroke: null, maxW: w - 60 }); fn(x + 30, y + 80, w - 60, h - 100); g.restore(); };
  chart(appear(t, LS(45), LE(48) + .2), 'ORTANCA TAHMİN', (x, y, w, h) => bars(g, x, y, w, h, [['ÇARKTA 10', 25, BLUE], ['ÇARKTA 65', 45, RED]], clamp01((t - LS(45)) / .8), { max: 50 }));
  chart(appear(t, LS(51), LE(52) + .2), 'TEKLİF (ÖRNEK ÜRÜNDE)', (x, y, w, h) => bars(g, x, y, w, h, [['SON İKİ HANE KÜÇÜK', 30, BLUE], ['SON İKİ HANE BÜYÜK', 95, RED]], clamp01((t - LS(51)) / .8), { max: 100, unit: null }));
  chart(appear(t, LS(67), LE(69) + .2), '15 SENT ve 1 SENT', (x, y, w, h) => bars(g, x, y, w, h, [['TRÜF', 73, '#5a3420'], ['KÜÇÜK ÇİKOLATA', 27, '#c8ccd8']], clamp01((t - LS(67)) / .8)));
  chart(appear(t, LS(73), LE(73) + .3), '14 SENT ve BEDAVA', (x, y, w, h) => bars(g, x, y, w, h, [['TRÜF', 31, '#5a3420'], ['BEDAVA ÇİKOLATA', 69, RED]], clamp01((t - LS(73)) / .8)));
  chart(appear(t, LS(91), LE(92) + .2), 'KURABİYE NE KADAR ÇEKİCİ?', (x, y, w, h) => bars(g, x, y, w, h, [['10 KURABİYE', 40, BLUE], ['2 KURABİYE', 62, TEAL], ['10\'DAN 2\'YE', 85, RED]], clamp01((t - LS(91)) / .8), { unit: null }));
  chart(appear(t, LS(112), LE(113) + .2), 'SENİN KUYRUĞUN EN HIZLI MI?', (x, y, w, h) => {
    for (let k = 0; k < 3; k++) { const cx = x + (k + .5) * w / 3; for (let q = 0; q < 3; q++) personAt(g, cx, y + 70 + q * 70, 26, k === 0 ? RED : GRAY);
      inkText(g, `${k + 1}. KASA`, cx, y + h - 40, 30, PLUM, { stroke: null }); }
    if (t > WI(112, -2)) inkText(g, '1/3', x + w / 6, y + h * .55, 90, RED);
  });
  chart(appear(t, LS(117), LE(117) + .4), 'ÖNCE (DAKİKA)', (x, y, w, h) => bars(g, x, y, w, h, [['YÜRÜME', 1, TEAL], ['BOŞ BEKLEME', 7, RED]], clamp01((t - LS(117)) / .8), { max: 8, unit: ' dk' }));
  chart(appear(t, LS(120), LE(122) + .2), 'SONRA', (x, y, w, h) => bars(g, x, y, w, h, [['YÜRÜME (6 KAT)', 6, TEAL], ['BOŞ BEKLEME', 2, RED]], clamp01((t - LS(120)) / .8), { max: 8, unit: null }));
  // notes (bottom left, above the captions)
  const note = (a, s1) => { if (a <= 0) return; g.save(); g.globalAlpha = a; panel(g, 60, 700, 760, 92, '#ffffff'); inkText(g, s1, 440, 746, 34, '#5a5070', { stroke: null, maxW: 700 }); g.restore(); };
  note(appear(t, LS(52), LE(52) + .4), 'Sonraki bazı tekrarlarda etki daha küçük çıktı.');
  note(appear(t, LS(123), LE(123) + .3), 'Haberden bir örnek, bilimsel bir deney değil.');
  // "BU NEDEN ÖNEMLİ?"
  for (const [a0, b0, l1, l2] of MATTERS) { const a = appear(t, LS(a0), LE(b0) + .3, .2, .35); if (a <= 0) continue;
    const k = backOut(clamp01((t - LS(a0)) / .35)); g.save(); g.globalAlpha = a; g.translate(W2 / 2, 330); g.scale(k, k);
    panel(g, -470, -150, 940, 300, YEL); inkText(g, 'BU NEDEN ÖNEMLİ?', 0, -78, 64, RED, { stroke: null });
    if (t > LS(a0 + 1) - .2) { inkText(g, l1, 0, 12, 50, PLUM, { stroke: null, maxW: 860 }); inkText(g, l2, 0, 82, 50, PLUM, { stroke: null, maxW: 860 }); }
    g.restore(); }
  // the recap of the five traps (line 129-130)
  { const a = appear(t, LS(129), LE(131) + .2); if (a > 0) {
    const R = [['Ortası unutulan liste', 0], ['Aklına takılan ilk fiyat', 3], ['Karşı konulmaz bedava', 7], ['Son iki ürün', 10], ['Bitmeyen kuyruk', 13]];
    g.save(); g.globalAlpha = a; panel(g, W2 - 760, 130, 700, 500, CREAM); inkText(g, '5 DURAK, 5 TUZAK', W2 - 410, 190, 52, RED, { stroke: null });
    R.forEach(([s2, wk], k) => { const at = WI(130, wk) - .05; if (t < at) return; const kk = backOut(clamp01((t - at) / .3));
      g.save(); g.translate(W2 - 690, 270 + k * 78); g.scale(kk, kk); tick(g, 0, 0, 26, true); inkText(g, s2, 46, 0, 40, PLUM, { stroke: null, align: 'left', maxW: 560 }); g.restore(); });
    g.restore(); } }
  // end card
  { const a = appear(t, LS(137), DUR + 1, .3, .3); if (a > 0) {
    g.save(); g.globalAlpha = a; panel(g, W2 / 2 - 560, 70, 1120, 210, '#ffffff');
    inkText(g, 'Senin başına en çok hangisi geliyor?', W2 / 2, 140, 54, PLUM, { stroke: null, maxW: 1040 });
    if (t > LS(138) - .1) inkText(g, 'YORUMLARA YAZ!', W2 / 2, 218, 64, RED, { stroke: null });
    g.restore(); } }
  g.restore();
}
