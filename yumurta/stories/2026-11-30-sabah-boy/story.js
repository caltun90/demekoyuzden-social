// Sabahları neden daha uzunsun? (19:00 Short, 30 Kasım 2026). Yeni görünüm: konuya özel dünya + kesit + küçük harf dev kelime kapak.
// Bilgi: omurların arasındaki diskler su dolu jöle gibidir; gün boyu ayaktayken vücut ağırlığı diskten suyu dışarı iter, boy
// kısalır; gece uzanınca yük kalkar, diskler suyu geri çeker. Bir çalışmada (Tyrrell ve ark., Spine 1985) sabah-akşam farkı
// ortalama 19,3 mm. Yükün olmadığı uzayda astronotların boyu yüzde 3'e kadar uzar (NASA). Kaynaklar SCRIPT.md'de.
// Setler: (1) YATAK ODASI: kapı pervazındaki boy cetveli, üstte gökyüzü penceresi (sabah / öğlen / akşam / gece), solda yatak.
//         (2) KESİT (x = 60): omurlar ve aralarındaki su dolu diskler, üstte ağırlık, yanda cetvel. (3) UZAY (x = -60).
// İskelet v1: kurulum (baban boyunu ölçer) -> üç vuruş (öğlen 1 cm aşağıda, akşam 2 cm aşağıda, ertesi sabah yine tepede;
// babanın tepkisi büyür, kırılmada donup kalır) -> kırılma (omurga kesiti, sünger) -> döngü (son plan = ilk plan).
// Cetveldeki santimler karikatür gibi büyütülmüştür (1 cm = 8 cm), gerçek sayıları seslendirme ve kaynak kartı verir.
import * as THREE from 'three';
import { woodTex, tileTex, carpetTex, painted, flat, rng } from '/engine/src/paint.js';
import { Toon, Arm3D, PLUM, flap, blinkAt } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { glow } from '/engine/src/fx.js';
import { Parcaciklar } from '/engine/src/parcacik.js';
import { kapakFontlari, kapakYazisi } from '/lib/kapak.js';

export const NAME = '2026-11-30-sabah-boy';
export const FPS = 30;
export let DUR = 46;
export const CUES = [];

const S = smoother;
const clamp01 = x => Math.max(0, Math.min(1, x));
const ramp = (t, a, b) => S((t - a) / (b - a));
const lerpN = (a, b, k) => a + (b - a) * k;
const V = (...a) => new THREE.Vector3(...a);
const HDR = (r, g, b) => new THREE.Color().setRGB(r, g, b);
const backOut = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2;
let W, PF, cast = {}, dyn = { cards: [] };

function wordTimes(words) {
  const norm = s => s.toLocaleLowerCase('tr-TR').replace(/[^\p{L}\p{N}]/gu, '');
  return (w, n = 1) => { let k = 0; for (const x of words) if (norm(x.word) === norm(w) && ++k === n) return x.start; throw new Error('word not found: ' + w + ' ' + n); };
}
function shadows(g) {
  g.traverse(o => {
    if (!o.isMesh || o.isInstancedMesh) return;
    if (o.material.isMeshLambertMaterial) o.receiveShadow = true;
    if (/Box|Cylinder|Extrude|Lathe|Sphere/.test(o.geometry.type) && !o.userData.noShadow && o.material.isMeshLambertMaterial) o.castShadow = true;
  });
}
function canvasTex(w, h, draw, rep) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); }
  return t;
}
// kameraya dönük kart (layer 1)
function card(scene, w, h, draw, { pw = 512 } = {}) {
  const t = canvasTex(pw, Math.round(pw * h / w), draw);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false }));
  m.layers.set(1); m.renderOrder = 20; m.visible = false; scene.add(m); dyn.cards.push(m); return m;
}
function dynCard(scene, w, h, draw, { pw = 512, steps = 30 } = {}) {
  const c = document.createElement('canvas'); c.width = pw; c.height = Math.round(pw * h / w); const g = c.getContext('2d');
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false }));
  m.layers.set(1); m.renderOrder = 20; m.visible = false; scene.add(m); dyn.cards.push(m);
  let key = null;
  m.userData.set = (...v) => { const q = v.map(x => Math.round(x * steps) / steps), k = q.join(','); if (k === key) return; key = k; g.clearRect(0, 0, c.width, c.height); draw(g, c.width, c.height, ...q); t.needsUpdate = true; };
  return m;
}
function popCard(m, at, t, pos, base = 1, wob = true) {
  const k = t - at; m.visible = k >= 0; if (!m.visible) return 0;
  const s = .15 + .85 * backOut(Math.min(1, k / .22)); m.scale.setScalar(base * s); m.position.copy(pos);
  if (wob) m.rotation.z = Math.sin(k * 30) * .2 * Math.exp(-k * 7) + Math.sin(k * 2.2) * .03;
  return s;
}

// ---------------------------------------------------------------- çizimler
const CREAM = '#fffaf0';
function roundCard(c, w, h, fill = CREAM) {
  c.fillStyle = fill; c.strokeStyle = PLUM; c.lineWidth = w * .022; c.lineJoin = 'round';
  c.beginPath(); c.roundRect(w * .03, h * .04, w * .94, h * .92, Math.min(w, h) * .14); c.fill(); c.stroke();
}
// günün saati rozeti: 0 sabah (doğan güneş), 1 öğlen (tam güneş), 2 akşam (hilal)
function drawTag(kind) {
  return (c, w, h) => {
    const bg = ['#ffe9b8', '#bfe6ff', '#3b3f8f'][kind];
    c.fillStyle = bg; c.strokeStyle = PLUM; c.lineWidth = w * .07; c.beginPath(); c.arc(w / 2, h / 2, w * .44, 0, 6.29); c.fill(); c.stroke();
    c.save(); c.beginPath(); c.arc(w / 2, h / 2, w * .4, 0, 6.29); c.clip();
    if (kind === 0) {
      c.strokeStyle = '#f08a24'; c.lineWidth = w * .05; c.lineCap = 'round';
      for (let k = 0; k < 5; k++) { const a = Math.PI * (1.12 + k * .19); c.beginPath(); c.moveTo(w / 2 + Math.cos(a) * w * .25, h * .62 + Math.sin(a) * w * .25); c.lineTo(w / 2 + Math.cos(a) * w * .36, h * .62 + Math.sin(a) * w * .36); c.stroke(); }
      c.fillStyle = '#ffb52e'; c.beginPath(); c.arc(w / 2, h * .62, w * .19, Math.PI, 0); c.fill();
      c.fillStyle = '#e58a3a'; c.fillRect(0, h * .62, w, h * .5);
    } else if (kind === 1) {
      c.strokeStyle = '#f08a24'; c.lineWidth = w * .05; c.lineCap = 'round';
      for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4; c.beginPath(); c.moveTo(w / 2 + Math.cos(a) * w * .25, h / 2 + Math.sin(a) * w * .25); c.lineTo(w / 2 + Math.cos(a) * w * .35, h / 2 + Math.sin(a) * w * .35); c.stroke(); }
      c.fillStyle = '#ffc93a'; c.beginPath(); c.arc(w / 2, h / 2, w * .18, 0, 6.29); c.fill();
    } else {
      c.fillStyle = '#ffe89a'; c.beginPath(); c.arc(w * .5, h * .5, w * .24, 0, 6.29); c.fill();
      c.fillStyle = bg; c.beginPath(); c.arc(w * .6, h * .43, w * .2, 0, 6.29); c.fill();
      c.fillStyle = '#fff6d0'; for (const [x, y] of [[.3, .3], [.7, .72], [.26, .66]]) { c.beginPath(); c.arc(w * x, h * y, w * .025, 0, 6.29); c.fill(); }
    }
    c.restore();
  };
}
const drawMark = (ch, col) => (c, w, h) => {
  c.font = `900 ${h * .9}px "Arial Black", sans-serif`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round';
  c.strokeStyle = PLUM; c.lineWidth = w * .16; c.strokeText(ch, w / 2, h * .54); c.fillStyle = col; c.fillText(ch, w / 2, h * .54);
};
function drawZzz(c, w, h) {
  c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round'; c.strokeStyle = PLUM; c.fillStyle = '#ffffff';
  for (const [x, y, s] of [[.25, .75, .26], [.5, .48, .34], [.76, .22, .42]]) { c.font = `900 ${h * s}px "Arial Black", sans-serif`; c.lineWidth = h * s * .22; c.strokeText('z', w * x, h * y); c.fillText('z', w * x, h * y); }
}
function drawNum(c, w, h) {
  roundCard(c, w, h); c.textAlign = 'center'; c.textBaseline = 'middle';
  c.fillStyle = '#e2463f'; c.font = `800 ${h * .56}px Kapak, sans-serif`; c.fillText('1,76', w / 2, h * .54);
}
const drawLabel = (text, fill, ink) => (c, w, h) => {
  // solunda küçük ok ucu olan etiket
  c.fillStyle = fill; c.strokeStyle = PLUM; c.lineWidth = h * .07; c.lineJoin = 'round';
  c.beginPath(); c.moveTo(w * .02, h * .5); c.lineTo(w * .1, h * .3); c.lineTo(w * .1, h * .12); c.quadraticCurveTo(w * .1, h * .06, w * .14, h * .06); c.lineTo(w * .94, h * .06); c.quadraticCurveTo(w * .98, h * .06, w * .98, h * .14);
  c.lineTo(w * .98, h * .86); c.quadraticCurveTo(w * .98, h * .94, w * .94, h * .94); c.lineTo(w * .14, h * .94); c.quadraticCurveTo(w * .1, h * .94, w * .1, h * .86); c.lineTo(w * .1, h * .7); c.closePath(); c.fill(); c.stroke();
  c.fillStyle = ink; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = `800 ${h * (text.length > 8 ? .4 : .46)}px Kapak, sans-serif`; c.fillText(text, w * .54, h * .53);
};
// ıslak sünger: p = 0 dolu, 1 sıkılmış
function drawSponge(c, w, h, p) {
  roundCard(c, w, h);
  const sw = w * (.5 + .08 * p), sh = h * (.3 - .15 * p), sx = w / 2 - sw / 2, base = h * .68, sy = base - sh;
  // damlalar ve su birikintisi
  c.fillStyle = '#4fb8ee'; c.strokeStyle = PLUM; c.lineWidth = w * .008;
  if (p > .05) {
    c.beginPath(); c.ellipse(w / 2, base + h * .1, w * (.12 + .2 * p), h * (.02 + .03 * p), 0, 0, 6.29); c.fill(); c.stroke();
    for (let k = 0; k < 6; k++) {
      const s = k % 2 ? 1 : -1, u = (p * 1.7 + k * .23) % 1, x = w / 2 + s * (sw * .5 + w * (.02 + .1 * u) + (k % 3) * w * .012), y = base - sh * .5 + h * (.02 + .2 * u * u) - h * .06 * u;
      c.beginPath(); c.moveTo(x, y - h * .035); c.quadraticCurveTo(x + w * .028, y + h * .012, x, y + h * .026); c.quadraticCurveTo(x - w * .028, y + h * .012, x, y - h * .035); c.fill(); c.stroke();
    }
  }
  // sünger
  c.fillStyle = '#f7cf4a'; c.lineWidth = w * .014; c.beginPath(); c.roundRect(sx, sy, sw, sh, h * .035); c.fill(); c.stroke();
  c.fillStyle = '#d9a82a'; const R = rng(4);
  for (let k = 0; k < 16; k++) { const x = sx + sw * (.08 + R() * .84), y = sy + sh * (.18 + R() * .64); c.beginPath(); c.ellipse(x, y, w * (.012 + R() * .014), Math.max(1, sh * (.05 + R() * .05)), 0, 0, 6.29); c.fill(); }
  // bastıran el
  const hy = sy - h * .045;
  c.strokeStyle = PLUM; c.lineCap = 'round'; c.lineWidth = w * .035; c.beginPath(); c.moveTo(w * .66, h * .08); c.quadraticCurveTo(w * .6, hy - h * .1, w * .52, hy); c.stroke();
  c.fillStyle = PLUM; c.beginPath(); c.ellipse(w * .5, hy, w * .085, h * .05, 0, 0, 6.29); c.fill();
  c.strokeStyle = '#e2463f'; c.lineWidth = w * .016;
  for (const s of [-1, 1]) { c.beginPath(); c.moveTo(w / 2 + s * w * .2, sy - h * (.2 - .08 * p)); c.lineTo(w / 2 + s * w * .2, sy - h * .07); c.lineTo(w / 2 + s * w * .2 - w * .025, sy - h * .1); c.moveTo(w / 2 + s * w * .2, sy - h * .07); c.lineTo(w / 2 + s * w * .2 + w * .025, sy - h * .1); c.stroke(); }
}
// kaynak kartı: st = 0 başlık, 1 sayı da görünür
function drawPaper(c, w, h, st) {
  roundCard(c, w, h); c.textAlign = 'center'; c.textBaseline = 'middle';
  c.fillStyle = PLUM; c.font = `600 ${h * .13}px Kapak, sans-serif`; c.fillText('sabah ile akşam farkı', w / 2, h * .2);
  if (st > .5) { c.fillStyle = '#e2463f'; c.font = `800 ${h * .4}px Kapak, sans-serif`; c.fillText('≈ 2 cm', w / 2, h * .52); }
  c.fillStyle = '#6a5a7a'; c.font = `600 ${h * .085}px Kapak, sans-serif`; c.fillText('Tyrrell ve ark., Spine, 1985', w / 2, h * .84);
}
function drawPct(c, w, h) {
  roundCard(c, w, h); c.textAlign = 'center'; c.textBaseline = 'middle';
  c.fillStyle = '#2f8f5a'; c.font = `800 ${h * .46}px Kapak, sans-serif`; c.fillText('+%3', w * .5, h * .4);
  c.fillStyle = PLUM; c.font = `600 ${h * .15}px Kapak, sans-serif`; c.fillText("'e kadar uzun", w / 2, h * .78);
}
function drawHelmet(c, w, h) {
  c.strokeStyle = '#eef4ff'; c.lineWidth = w * .05; c.beginPath(); c.arc(w / 2, h / 2, w * .45, 0, 6.29); c.stroke();
  c.strokeStyle = PLUM; c.lineWidth = w * .012; c.beginPath(); c.arc(w / 2, h / 2, w * .478, 0, 6.29); c.stroke(); c.beginPath(); c.arc(w / 2, h / 2, w * .424, 0, 6.29); c.stroke();
  c.fillStyle = 'rgba(190,225,255,.16)'; c.beginPath(); c.arc(w / 2, h / 2, w * .42, 0, 6.29); c.fill();
  c.strokeStyle = 'rgba(255,255,255,.8)'; c.lineWidth = w * .03; c.lineCap = 'round'; c.beginPath(); c.arc(w / 2, h / 2, w * .35, Math.PI * 1.08, Math.PI * 1.32); c.stroke();
}

// ---------------------------------------------------------------- YATAK ODASI
const HX = .2, HZ = -2.0, DX = .92, DZ = -1.9, WALL = -2.4, XR = .47;
const HERO_H = 1.72, HEAD_H = 258;
const heroTop = sy => (1000 - (200 - HEAD_H / 2)) * (HERO_H / 916) * sy;      // kafanın tepesi (m)
const SY = [1, .955, .91];                                                     // sabah, öğlen, akşam (dikey ezilme, karikatür)
const MY = SY.map(s => heroTop(s) + .012), TICK = MY[0] - MY[1];
const MCOL = ['#e2463f', '#f08a24', '#5a4fcf'], XL = [HX - .34, HX - .49, HX - .64];
const WIN = V(-.2, 2.68, WALL + .01), WIN2 = V(-3.0, 2.2, WALL + .01);
const BED = { x: -2.9, z: -1.85, sole: -2.05, y: .7 };
const skyTex = kind => canvasTex(256, 192, (c, w, h) => {
  const G = [['#ffd98a', '#ffeecf', '#bfe3ff'], ['#4f9ff0', '#8cc8ff', '#d6efff'], ['#5a3f8f', '#e8734a', '#ffc27a'], ['#0f1640', '#1c2a66', '#2c3c86']][kind];
  const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, G[kind === 0 ? 2 : 0]); gr.addColorStop(.6, G[1]); gr.addColorStop(1, G[kind === 0 ? 0 : 2]); c.fillStyle = gr; c.fillRect(0, 0, w, h);
  if (kind === 3) {
    c.fillStyle = '#fff6d0'; const R = rng(8); for (let k = 0; k < 26; k++) { c.beginPath(); c.arc(R() * w, R() * h, 1 + R() * 1.6, 0, 6.29); c.fill(); }
    c.fillStyle = '#ffe89a'; c.beginPath(); c.arc(w * .68, h * .42, h * .2, 0, 6.29); c.fill(); c.fillStyle = '#16205a'; c.beginPath(); c.arc(w * .76, h * .36, h * .17, 0, 6.29); c.fill();
  } else {
    const [sx, sy, col] = [[.24, .74, '#fff2b0'], [.6, .3, '#fffbe0'], [.78, .8, '#ffd27a']][kind];
    const g2 = c.createRadialGradient(w * sx, h * sy, 0, w * sx, h * sy, h * .5); g2.addColorStop(0, 'rgba(255,255,230,.95)'); g2.addColorStop(1, 'rgba(255,255,230,0)'); c.fillStyle = g2; c.fillRect(0, 0, w, h);
    c.fillStyle = col; c.beginPath(); c.arc(w * sx, h * sy, h * .15, 0, 6.29); c.fill();
    c.fillStyle = 'rgba(255,255,255,.8)'; for (const [x, y, r] of kind === 1 ? [[.2, .6, 20], [.3, .64, 26], [.4, .6, 18]] : [[.62, .34, 16], [.72, .38, 20]]) { c.beginPath(); c.arc(w * x, h * y, r, 0, 6.29); c.fill(); }
  }
});
function windowAt(g, P, w, h) {
  const mk = () => new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: dyn.sky[0], transparent: true }));
  const a = mk(), b = mk(); a.position.copy(P); b.position.copy(P); b.position.z += .004; g.add(a); g.add(b);
  const fr = flat('#f6f1e6');
  for (const [bw, bh, x, y] of [[w + .16, .08, 0, h / 2 + .03], [w + .2, .1, 0, -h / 2 - .04], [.08, h + .1, -w / 2 - .03, 0], [.08, h + .1, w / 2 + .03, 0], [.04, h, 0, 0]]) { const m = new THREE.Mesh(new THREE.BoxGeometry(bw, bh, .09), fr); m.position.set(P.x + x, P.y + y, P.z + .05); m.userData.noShadow = true; g.add(m); }
  return [a, b];
}
function buildOda(scene) {
  const g = new THREE.Group(); scene.add(g);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(16, 9), painted(woodTex({ base: '#c79a68', rep: [7, 4] }))); fl.rotation.x = -Math.PI / 2; fl.position.set(-1, 0, 1.5); g.add(fl);
  const rug = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 2.2), painted(carpetTex({ base: '#2f8f8a', band: '#f0c455', rows: 2 }))); rug.rotation.x = -Math.PI / 2; rug.position.set(.2, .006, -.9); g.add(rug);
  // duvar: serin açık mavi duvar kâğıdı, altta krem lambri
  const paper = canvasTex(256, 256, (c, w, h) => {
    c.fillStyle = '#c4dbe8'; c.fillRect(0, 0, w, h); c.fillStyle = '#b3cfe0';
    for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { const px = x * 64 + (y % 2 ? 32 : 0) + 16, py = y * 64 + 32; c.beginPath(); c.moveTo(px, py - 12); c.lineTo(px + 9, py); c.lineTo(px, py + 12); c.lineTo(px - 9, py); c.closePath(); c.fill(); }
  }, [14, 4]);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(16, 3.6), painted(paper)); wall.position.set(-1, 1.8, WALL); g.add(wall);
  const lam = new THREE.Mesh(new THREE.BoxGeometry(16, .9, .04), painted(woodTex({ base: '#efe6d2', plank: 40, vertical: true, rep: [30, 1] }))); lam.position.set(-1, .45, WALL + .03); g.add(lam);
  const rail = new THREE.Mesh(new THREE.BoxGeometry(16, .07, .08), flat('#f8f3e8')); rail.position.set(-1, .93, WALL + .05); g.add(rail);
  // kapı: pervaz (cetvel bunun üstünde) ve arkasında loş koridor
  const hall = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 2.1), new THREE.MeshBasicMaterial({ map: canvasTex(128, 256, (c, w, h) => {
    const gr = c.createLinearGradient(0, 0, w, 0); gr.addColorStop(0, '#4a3f66'); gr.addColorStop(1, '#6a5a86'); c.fillStyle = gr; c.fillRect(0, 0, w, h);
    c.fillStyle = '#3a304f'; c.fillRect(0, h * .82, w, h * .18); c.fillStyle = '#ffd9a0'; c.globalAlpha = .25; c.fillRect(w * .55, h * .2, w * .3, h * .3);
  }) })); hall.position.set(1.05, 1.05, WALL + .012); g.add(hall);
  const trim = flat('#f6f1e6');
  for (const [w, h, x, y] of [[.12, 2.2, .49, 1.1], [.12, 2.2, 1.61, 1.1], [1.24, .12, 1.05, 2.16]]) { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, .1), trim); m.position.set(x, y, WALL + .05); g.add(m); }
  // boy cetveli: tahta şerit, santimler büyütülmüş (1 cm = TICK)
  const CH0 = .3, CH1 = 2.14, CW = .4;
  const board = new THREE.Mesh(new THREE.BoxGeometry(CW + .06, CH1 - CH0 + .06, .03), flat('#b8864a')); board.position.set(HX, (CH0 + CH1) / 2, WALL + .035); g.add(board);
  const chart = new THREE.Mesh(new THREE.PlaneGeometry(CW, CH1 - CH0), painted(canvasTex(256, Math.round(256 * (CH1 - CH0) / CW), (c, w, h) => {
    c.fillStyle = '#fbf0cf'; c.fillRect(0, 0, w, h);
    const Y = y => (CH1 - y) / (CH1 - CH0) * h;
    c.strokeStyle = PLUM; c.fillStyle = PLUM; c.textAlign = 'right'; c.textBaseline = 'middle'; c.font = `800 ${TICK * .52 / (CH1 - CH0) * h}px sans-serif`;
    for (let n = 158; n <= 180; n++) {
      const y = Y(MY[0] - (176 - n) * TICK);
      c.lineWidth = 5; c.beginPath(); c.moveTo(0, y); c.lineTo(w * .36, y); c.stroke(); c.fillText(String(n), w * .93, y - TICK * .3 / (CH1 - CH0) * h);
      c.lineWidth = 3; c.beginPath(); c.moveTo(0, y + TICK / 2 / (CH1 - CH0) * h); c.lineTo(w * .2, y + TICK / 2 / (CH1 - CH0) * h); c.stroke();
    }
  }))); chart.position.set(HX, (CH0 + CH1) / 2, WALL + .052); g.add(chart);
  dyn.chart = [board, chart];
  // çizgiler ve rozetler (duvarda)
  dyn.marks = MY.map((y, k) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(1, .016, .004), new THREE.MeshBasicMaterial({ color: MCOL[k] })); m.position.set(0, y, WALL + .062); m.userData.len = XR - XL[k]; scene.add(m);
    const tg = new THREE.Mesh(new THREE.PlaneGeometry(.14, .14), new THREE.MeshBasicMaterial({ map: canvasTex(160, 160, drawTag(k)), transparent: true })); tg.position.set(XL[k] - .055, y, WALL + .066); tg.layers.set(1); tg.renderOrder = 6; scene.add(tg);
    m.layers.set(1); m.renderOrder = 5; return { m, tg };
  });
  // pencereler: gökyüzü günün saatine göre değişir
  dyn.sky = [0, 1, 2, 3].map(skyTex);
  dyn.panes = [windowAt(g, WIN, 1.0, .64), windowAt(g, WIN2, 1.1, 1.0)];
  dyn.winGlow = glow(scene, [WIN.x, WIN.y, WIN.z + .15], '#ffd28a', 1.6, .08);
  // yatak (solda): karyola, şilte, yastık, yorgan
  const bedW = painted(woodTex({ base: '#a8743e', rep: [2, 1] }));
  const fr = new THREE.Mesh(new THREE.BoxGeometry(2.5, .3, 1.05), bedW); fr.position.set(BED.x, .15, BED.z); g.add(fr);
  const hb = new THREE.Mesh(new THREE.BoxGeometry(.1, 1.1, 1.1), bedW); hb.position.set(BED.x - 1.27, .55, BED.z); g.add(hb);
  const mt = new THREE.Mesh(new THREE.BoxGeometry(2.4, .2, .98), flat('#eef2fb')); mt.position.set(BED.x, .4, BED.z); g.add(mt);
  const pil = new THREE.Mesh(new THREE.BoxGeometry(.62, .16, .3), flat('#ffffff')); pil.position.set(BED.sole - 1.5, .58, BED.z - .28); g.add(pil);
  const bl = new THREE.Mesh(new THREE.BoxGeometry(1.34, .4, 1.0), painted(tileTex({ a: '#e8553a', b: '#f6d9a8', rep: [7, 2] }))); bl.position.set(BED.sole - .58, .7, BED.z + .02); g.add(bl);
  const fold = new THREE.Mesh(new THREE.BoxGeometry(.16, .42, 1.02), flat('#fbf7ee')); fold.position.set(BED.sole - 1.27, .705, BED.z + .02); g.add(fold);
  // ışık
  const L = new THREE.Group();
  dyn.hemi = new THREE.HemisphereLight('#c0ccff', '#8a7a9a', 1.5); L.add(dyn.hemi);
  const KEYP = V(-2.4, 3.3, 1.4); dyn.keyP = KEYP;
  const key = new THREE.SpotLight('#ffd9a0', 13, 15, 1.0, .6, 1.3); key.position.copy(KEYP); key.target.position.set(.3, 1.0, -2.0);
  key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -.0015; key.shadow.radius = 4; L.add(key); L.add(key.target); dyn.key = key;
  const bedL = new THREE.SpotLight('#9fb4ff', 7, 12, .9, .7, 1.3); bedL.position.set(-3.6, 3.2, 1.2); bedL.target.position.set(BED.x, .5, BED.z); L.add(bedL); L.add(bedL.target); dyn.bedL = bedL;
  dyn.fill = new THREE.DirectionalLight('#b9c8ff', .7); dyn.fill.position.set(2, 3, 6); dyn.fill.target.position.set(0, 1, -1); L.add(dyn.fill); L.add(dyn.fill.target);
  scene.add(L);
  shadows(g);
}

// ---------------------------------------------------------------- KESİT: omurga (x = 60)
const SX = 60, NV = 5, VH = .62, DH = .36, VR = .6, DR = .56, COLH = NV * VH + (NV - 1) * DH, PIV = .9 + COLH / 2;
const colTop = s => -COLH / 2 + NV * VH + (NV - 1) * DH * s;                  // pivot yerel koordinatında sütunun tepesi
function buildOmurga(scene) {
  const g = new THREE.Group(); g.position.set(SX, 0, 0); scene.add(g);
  const bg = new THREE.Mesh(new THREE.PlaneGeometry(70, 50), new THREE.MeshBasicMaterial({ map: canvasTex(64, 256, (c, w, h) => { const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#5a63c4'); gr.addColorStop(1, '#39408f'); c.fillStyle = gr; c.fillRect(0, 0, w, h); }) })); bg.position.set(0, 4, -1.4); g.add(bg);
  dyn.night = new THREE.Mesh(new THREE.PlaneGeometry(70, 50), new THREE.MeshBasicMaterial({ map: canvasTex(512, 512, (c, w, h) => {
    c.fillStyle = '#121840'; c.fillRect(0, 0, w, h); const R = rng(12); c.fillStyle = '#fff6d0'; for (let k = 0; k < 50; k++) { c.beginPath(); c.arc(R() * w, R() * h, .8 + R() * 1.6, 0, 6.29); c.fill(); }
  }, [3, 2]), transparent: true, opacity: 0, depthWrite: false })); dyn.night.position.set(0, 4, -1.3); g.add(dyn.night);
  const P = new THREE.Group(); P.position.set(0, PIV, 0); g.add(P); dyn.piv = P;
  // gövde silüeti (içinde olduğumuz belli olsun)
  const sil = new THREE.Mesh(new THREE.PlaneGeometry(5.2, 7.4), new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, map: canvasTex(512, 728, (c, w, h) => {
    c.fillStyle = 'rgba(150,165,255,.38)'; c.strokeStyle = 'rgba(215,225,255,.6)'; c.lineWidth = 8; c.setLineDash([22, 16]);
    c.beginPath(); c.moveTo(w * .4, h * .02); c.lineTo(w * .6, h * .02); c.quadraticCurveTo(w * .62, h * .1, w * .86, h * .13); c.quadraticCurveTo(w * .97, h * .16, w * .95, h * .3);
    c.quadraticCurveTo(w * .86, h * .55, w * .88, h * .98); c.lineTo(w * .12, h * .98); c.quadraticCurveTo(w * .14, h * .55, w * .05, h * .3); c.quadraticCurveTo(w * .03, h * .16, w * .14, h * .13); c.quadraticCurveTo(w * .38, h * .1, w * .4, h * .02); c.closePath(); c.fill(); c.stroke();
  }) })); sil.position.set(0, .15, -.95); P.add(sil);
  // omurlar ve diskler
  const bone = flat('#f6ecd6'), boneD = flat('#e2d3b4'), jel = new THREE.MeshLambertMaterial({ color: '#4fc6f2', emissive: '#0a3a66', emissiveIntensity: .5 });
  dyn.vert = []; dyn.disc = [];
  for (let i = 0; i < NV; i++) {
    const v = new THREE.Group(); P.add(v);
    const b = new THREE.Mesh(new THREE.CylinderGeometry(VR, VR, VH, 30), bone); v.add(b);
    for (const s of [-1, 1]) { const pl = new THREE.Mesh(new THREE.CylinderGeometry(VR + .03, VR + .03, .07, 30), boneD); pl.position.y = s * (VH / 2 - .035); v.add(pl); }
    const pr = new THREE.Mesh(new THREE.BoxGeometry(.6, .2, .3), bone); pr.position.set(-VR - .22, -.06, 0); pr.rotation.z = .3; v.add(pr);
    dyn.vert.push(v);
    if (i < NV - 1) { const d = new THREE.Mesh(new THREE.CylinderGeometry(DR, DR, DH, 30), jel); P.add(d); dyn.disc.push(d);
      const hi = new THREE.Mesh(new THREE.PlaneGeometry(.5, .09), new THREE.MeshBasicMaterial({ color: '#d8f6ff', transparent: true, opacity: .8 })); hi.position.set(-.12, .07, DR + .01); hi.layers.set(1); d.add(hi); }
  }
  // su damlaları
  const R = rng(9), dm = new THREE.MeshBasicMaterial({ color: '#8fe2ff' });
  dyn.drops = [];
  for (let k = 0; k < 28; k++) { const m = new THREE.Mesh(new THREE.SphereGeometry(.07 + R() * .05, 10, 8), dm); m.layers.set(1); m.visible = false; P.add(m); dyn.drops.push({ m, d: k % (NV - 1), side: k % 2 ? 1 : -1, ph: R(), z: (R() - .5) * .5, up: R() }); }
  // cetvel, sabah çizgisi, gösterge
  const RG = new THREE.Group(); P.add(RG); dyn.rulerG = RG;
  const ruler = new THREE.Mesh(new THREE.PlaneGeometry(.26, COLH + 1.1), new THREE.MeshBasicMaterial({ map: canvasTex(64, 1024, (c, w, h) => {
    c.fillStyle = '#fbf0cf'; c.fillRect(0, 0, w, h); c.strokeStyle = PLUM; for (let k = 0; k < 44; k++) { const y = k / 44 * h; c.lineWidth = k % 4 ? 3 : 6; c.beginPath(); c.moveTo(0, y); c.lineTo(w * (k % 4 ? .35 : .65), y); c.stroke(); }
  }) })); ruler.position.set(1.12, .4, .3); RG.add(ruler);
  const dash = new THREE.Mesh(new THREE.PlaneGeometry(2.6, .05), new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, opacity: .9 })); dash.position.set(.35, colTop(1) + .02, .32); RG.add(dash);
  const mkTag = k => { const m = new THREE.Mesh(new THREE.PlaneGeometry(.5, .5), new THREE.MeshBasicMaterial({ map: canvasTex(160, 160, drawTag(k)), transparent: true })); m.layers.set(1); m.renderOrder = 8; RG.add(m); return m; };
  dyn.tagAm = mkTag(0); dyn.tagAm.position.set(1.72, colTop(1) + .02, .34);
  dyn.tagPm = mkTag(2);
  dyn.ptr = new THREE.Mesh(new THREE.ConeGeometry(.16, .34, 3), new THREE.MeshBasicMaterial({ color: '#e2463f' })); dyn.ptr.rotation.z = Math.PI / 2; RG.add(dyn.ptr);
  for (const m of [ruler, dash, dyn.ptr]) { m.layers.set(1); m.renderOrder = 7; }
  // ağırlık: gün boyu sütunun üstünde
  const wg = new THREE.Group(); g.add(wg); dyn.weight = wg;
  const sh = new THREE.Shape(); sh.moveTo(-.85, 0); sh.lineTo(.85, 0); sh.lineTo(.62, .95); sh.lineTo(-.62, .95); sh.closePath();
  const wb = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: .9, bevelEnabled: true, bevelThickness: .05, bevelSize: .05, bevelSegments: 2 }), flat('#565b7e')); wb.position.z = -.45; wg.add(wb);
  const wh = new THREE.Mesh(new THREE.TorusGeometry(.26, .07, 10, 24, Math.PI), flat('#454a6a')); wh.position.y = .98; wg.add(wh);
  const kg = new THREE.Mesh(new THREE.PlaneGeometry(1.0, .56), new THREE.MeshBasicMaterial({ transparent: true, map: canvasTex(256, 144, (c, w, h) => { c.fillStyle = '#f4f1ff'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = `900 ${h * .8}px "Arial Black", sans-serif`; c.fillText('KG', w / 2, h * .55); }) })); kg.position.set(0, .46, .52); kg.layers.set(1); wg.add(kg);
  const sp = new THREE.SpotLight('#fff1dc', 2.6, 46, .6, .5, 0); sp.position.set(-6, 10, 13); sp.target.position.set(0, 3, 0); g.add(sp); g.add(sp.target);
}

// ---------------------------------------------------------------- UZAY (x = -60)
const UX = -60;
function buildUzay(scene) {
  const g = new THREE.Group(); g.position.set(UX, 0, 0); scene.add(g);
  const bg = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.MeshBasicMaterial({ map: canvasTex(1024, 1024, (c, w, h) => {
    const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#0a0f30'); gr.addColorStop(1, '#1b2466'); c.fillStyle = gr; c.fillRect(0, 0, w, h);
    const R = rng(33); for (let k = 0; k < 420; k++) { c.fillStyle = R() < .2 ? '#ffe9b0' : '#ffffff'; c.globalAlpha = .4 + R() * .6; c.beginPath(); c.arc(R() * w, R() * h, .5 + R() * 1.5, 0, 6.29); c.fill(); } c.globalAlpha = 1;
  }) })); bg.position.set(0, 2, -6); g.add(bg);
  const earth = new THREE.Mesh(new THREE.CircleGeometry(5, 64), new THREE.MeshBasicMaterial({ map: canvasTex(512, 512, (c, w, h) => {
    c.fillStyle = '#2f7fd8'; c.fillRect(0, 0, w, h); c.fillStyle = '#4fb86a'; const R = rng(5);
    for (let k = 0; k < 9; k++) { c.beginPath(); c.ellipse(R() * w, R() * h * .5, 30 + R() * 70, 16 + R() * 40, R() * 3, 0, 6.29); c.fill(); }
    c.fillStyle = 'rgba(255,255,255,.75)'; for (let k = 0; k < 12; k++) { c.beginPath(); c.ellipse(R() * w, R() * h * .5, 20 + R() * 60, 6 + R() * 10, 0, 0, 6.29); c.fill(); }
    const gr = c.createRadialGradient(w / 2, h / 2, w * .4, w / 2, h / 2, w * .5); gr.addColorStop(0, 'rgba(160,220,255,0)'); gr.addColorStop(1, 'rgba(190,235,255,.9)'); c.fillStyle = gr; c.fillRect(0, 0, w, h);
  }) })); earth.position.set(.9, -5.0, -4); g.add(earth);
}

// ---------------------------------------------------------------- KADRO
export const LOOK = {
  sen: { hair: '#3a2a24', cloth: '#f0b83a', pattern: 'stripes', collar: true, height: HERO_H, headW: 276, headH: HEAD_H },
  baba: { hair: '#4a3a34', mustache: '#3a2a24', cloth: '#3f8f6a', buttons: '#f6d67a', collar: true, pocket: true, height: 1.62, headW: 290, headH: 264 },
};

// ---------------------------------------------------------------- KAMERA
const SHOT = {
  wide: { pos: [.3, 1.75, 2.1], look: [.3, 1.6, -2.0], fov: 46 },
  hookClose: { pos: [-.03, 1.42, .75], look: [-.03, 1.34, HZ], fov: 42 },
  close: { pos: [-.02, 1.42, .9], look: [-.03, 1.32, HZ], fov: 42 },
  dad: { pos: [DX - .34, 1.45, .3], look: [DX - .1, 1.4, DZ], fov: 40 },
  two: { pos: [.5, 1.55, 1.6], look: [.5, 1.45, -2.0], fov: 44 },
  bed: { pos: [-3.0, 1.05, 2.6], look: [-3.0, .92, BED.z], fov: 40 },
  spWide: { pos: [SX + .1, 2.8, 12.5], look: [SX + .1, 2.4, 0], fov: 46 },
  spMid: { pos: [SX + .9, 2.1, 7.6], look: [SX + .85, 1.6, 0], fov: 44 },
  spLie: { pos: [SX, 1.6, 13.5], look: [SX, 1.22, 0], fov: 46 },
  space: { pos: [UX, 1.25, 4.6], look: [UX, 1.12, 0], fov: 44 },
};
function cameraPath() {
  const t = W;
  const keys = [
    { t: 0, ...SHOT.wide, creep: .3, drift: .02 },                                                       // kapak: cetvel, üç çizgi, şaşkın baba
    { t: t('dün') + .1, dur: .2, move: 'whip', ...SHOT.hookClose, creep: .32, drift: .012 },             // akşam çizgisi -> sabah çizgisi
    { t: t('sabah', 2) + .12, dur: .28, move: 'whip', ...SHOT.wide, creep: .22, drift: .02 },            // kurulum
    { t: t('çizgi') - .1, dur: .45, ...SHOT.close, creep: .25, drift: .012 },                            // 1: öğlen
    { t: t('baban', 2) + .08, dur: .26, move: 'whip', ...SHOT.dad, creep: .3, drift: .015 },
    { t: t('akşam') + .1, dur: .28, move: 'whip', ...SHOT.wide, pos: [.34, 1.72, 1.9], creep: .2, drift: .02 },   // 2: akşam
    { t: t('çizgi', 2) - .1, dur: .45, ...SHOT.close, creep: .25, drift: .012 },
    { t: t('baban', 3) + .08, dur: .26, move: 'whip', ...SHOT.two, creep: .3, drift: .02 },
    { t: t('ertesi') + .1, dur: .28, move: 'whip', ...SHOT.wide, creep: .22, drift: .02 },               // 3: ertesi sabah (kalıp kırılır)
    { t: t('çizgi', 3) - .05, dur: .45, ...SHOT.two, creep: .3, drift: .012 },                           // çizgi tepede, baba donup kalır
    { t: t('çünkü') + .14, dur: .3, move: 'whip', ...SHOT.spWide, creep: .12, drift: .012 },             // kırılma: kesit
    { t: t('kemiklerin') - .02, dur: .6, ...SHOT.spMid, creep: .14, drift: .012 },
    { t: t('gün') + .12, dur: .6, ...SHOT.spWide, creep: .1, drift: .01 },
    { t: t('uzanınca') + .12, dur: .55, ...SHOT.spLie, creep: .04, drift: .006 },
    { t: t('yükün') + .16, dur: .3, move: 'whip', ...SHOT.space, creep: .2, drift: .015 },
    { t: t('yani') + .1, dur: .3, move: 'whip', ...SHOT.two, creep: .25, drift: .02 },
    { t: t('her') + .08, dur: .28, move: 'whip', ...SHOT.bed, creep: .2, drift: .015 },
    { t: t('ve') + .08, dur: .28, move: 'whip', ...SHOT.wide, fov: 49.2, creep: .1, drift: 0 },          // döngü: ilk planın kadrajı
  ];
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(t('daha') + .06, .45); cp.kick(t('bozuk') + .05, .6); cp.kick(t('eriyorsun') + .05, .5); cp.kick(t('tepede') + .05, .5);
  cp.kick(t('ağırlığı') + .02, .9); cp.kick(t('uyanıyorsun') + .1, .35);
  return cp;
}

// ---------------------------------------------------------------- KURULUM
export async function setup(ctx) {
  W = wordTimes(ctx.words);
  DUR = Math.ceil((ctx.words[ctx.words.length - 1].end + .45) * FPS) / FPS;          // son sözden sonra boş kare yok (döngü)
  const { scene } = ctx;
  scene.background = new THREE.Color('#39408f');
  await kapakFontlari();
  buildOda(scene); buildOmurga(scene); buildUzay(scene);
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  dyn.arm = new Arm3D(scene, cast.baba);
  // kalem (babanın elinde, ucu çizgide)
  const pen = new THREE.Group(); const pm = new THREE.MeshBasicMaterial({ color: '#f2c230' });
  const pb = new THREE.Mesh(new THREE.CylinderGeometry(.013, .013, .19, 8), pm); pb.position.y = .125; pen.add(pb);
  const pt = new THREE.Mesh(new THREE.ConeGeometry(.013, .035, 8), new THREE.MeshBasicMaterial({ color: PLUM })); pt.rotation.x = Math.PI; pt.position.y = .0175; pen.add(pt);
  pen.traverse(o => o.layers.set(1)); pen.rotation.z = -.9; scene.add(pen); dyn.pen = pen;
  // kartlar
  dyn.num = card(scene, .36, .2, drawNum, { pw: 360 });
  dyn.q = card(scene, .26, .32, drawMark('?', '#ffe15a'), { pw: 256 });
  dyn.bang = card(scene, .24, .34, drawMark('!', '#ff5a4a'), { pw: 256 });
  dyn.zzz = card(scene, .6, .6, drawZzz, { pw: 320 });
  dyn.lblBone = card(scene, 1.1, .44, drawLabel('kemik', '#fff6e0', PLUM), { pw: 500 });
  dyn.lblDisc = card(scene, 1.7, .44, drawLabel('su dolu yastık', '#bfeeff', '#12456e'), { pw: 800 });
  dyn.sponge = dynCard(scene, 3.5, 3.0, drawSponge, { pw: 700, steps: 24 });
  dyn.paper = dynCard(scene, 3.9, 2.0, drawPaper, { pw: 880, steps: 1 });
  dyn.moon = card(scene, 1.1, 1.1, drawTag(2), { pw: 256 });
  dyn.pct = card(scene, .62, .41, drawPct, { pw: 520 });
  dyn.helmet = card(scene, .8, .8, drawHelmet, { pw: 512 });
  PF = new Parcaciklar(scene);
  PF.ekle('kivilcim', { t: W('tepede') + .05, pos: [XR - .1, MY[0] + .02, WALL + .35], olcek: .7 });
  PF.ekle('parilti', { t: W('yeniden') - .05, pos: [BED.sole - .9, 1.0, BED.z + .3], sure: 1.1, olcek: .9 });
  dyn.cam = cameraPath();
  const cue = (t, type, extra = {}) => CUES.push({ t: +t.toFixed(3), type, ...extra });
  cue(W('dün') + .02, 'whoosh'); cue(W('daha') + .04, 'boom'); cue(W('sabah', 2) + .02, 'whoosh');
  cue(W('ölçüyor') + .1, 'lock'); cue(W('bir') - .02, 'shimmer');
  cue(W('öğlen'), 'rise', { dur: .3 }); cue(W('çizgi') - .1, 'lock'); cue(W('aşağıda') + .05, 'cut');
  cue(W('baban', 2), 'whoosh'); cue(W('bozuk') + .05, 'boom');
  cue(W('akşam'), 'whoosh'); cue(W('çizgi', 2) - .1, 'lock'); cue(W('aşağıda', 2) + .05, 'cut');
  cue(W('baban', 3), 'whoosh'); cue(W('telaşlanıyor'), 'rise', { dur: .5 }); cue(W('eriyorsun') + .05, 'boom');
  cue(W('ertesi'), 'whoosh'); cue(W('çizgi', 3), 'rise', { dur: .5 }); cue(W('tepede') + .05, 'shimmer'); cue(W('tepede') + .35, 'cut');
  cue(W('çünkü') + .02, 'whoosh'); cue(W('su'), 'lock'); cue(W('jöle'), 'lock');
  cue(W('vücudunun'), 'rise', { dur: .5 }); cue(W('ağırlığı') + .02, 'boom'); cue(W('sıkıp'), 'wind', { dur: .7 });
  cue(W('tıpkı') + .02, 'rise', { dur: .3 }); cue(W('bastırmak') + .1, 'lock');
  cue(W('gece') + .02, 'whoosh'); cue(W('kalkıyor') + .15, 'boom'); cue(W('geri'), 'rise', { dur: .5 }); cue(W('şişiyor') + .1, 'shimmer');
  cue(W('araştırmada'), 'lock'); cue(W('iki', 2), 'boom');
  cue(W('yükün') + .02, 'whoosh'); cue(W('boyu', 2), 'rise', { dur: .7 }); cue(W('uzuyor') + .05, 'shimmer');
  cue(W('yani'), 'whoosh'); cue(W('her'), 'whoosh'); cue(W('yeniden'), 'shimmer');
  cue(W('ve'), 'whoosh'); cue(W('uyanıyorsun') + .1, 'boom');
}

export function overlay(g, t, ctx) {
  const until = W('dün') - .12, fade = .14;
  if (t < until + fade) {                                   // kapak yazısının arkasında hafif koyuluk (pencere parlak, yazı okunsun)
    const a = t < until ? 1 : 1 - (t - until) / fade, gr = g.createLinearGradient(0, 0, 0, ctx.H * .5);
    gr.addColorStop(0, `rgba(22,16,48,${.62 * a})`); gr.addColorStop(.78, `rgba(22,16,48,${.5 * a})`); gr.addColorStop(1, 'rgba(22,16,48,0)');
    g.fillStyle = gr; g.fillRect(0, 0, ctx.W, ctx.H * .5);
  }
  kapakYazisi(g, t, ctx.W, ctx.H, { ust: 'her sabah', dev: 'uzuyorsun', alt: 'akşama neden kısalıyorsun?', until: W('dün') - .12, fade: .14 });
}

// ---------------------------------------------------------------- KARE
// günün saati: 0 sabah, 1 öğlen, 2 akşam, 3 gece
const TOD = [
  { key: '#ffd9a0', ki: 13, hemi: 1.5, fill: .7, face: [1, .985, .96], rim: '#ffcf8a', lift: [.085, .08, .13], tint: [1.02, 1.0, .98], pane: [1.12, 1.08, 1.0] },
  { key: '#fff6e6', ki: 14, hemi: 1.62, fill: .85, face: [1, 1, 1], rim: '#fff2c8', lift: [.08, .085, .12], tint: [1, 1.0, 1.0], pane: [1.15, 1.15, 1.15] },
  { key: '#ff9a5a', ki: 11, hemi: 1.1, fill: .45, face: [1, .92, .85], rim: '#ff9a5a', lift: [.1, .07, .14], tint: [1.05, .98, .95], pane: [1.12, 1.0, .92] },
  { key: '#8fa8ff', ki: 6.5, hemi: .7, fill: .3, face: [.74, .8, 1], rim: '#9fb4ff', lift: [.055, .065, .16], tint: [.93, .97, 1.08], pane: [.9, .95, 1.1] },
];
const mixA = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
const CA = new THREE.Color(), CB = new THREE.Color();
export function frame(t, ctx) {
  const { cam, env } = ctx;
  const cp = dyn.cam.apply(cam, t);
  PF.guncelle(t);
  for (const c of Object.values(cast)) c.hide();
  for (const m of dyn.cards) { m.visible = false; m.quaternion.copy(cam.quaternion); }
  dyn.arm.hide(); dyn.pen.visible = false;
  const A = (w, n) => W(w, n) - 2 / FPS;
  const bl = (seed, ...swaps) => blinkAt(t, seed, swaps, FPS);
  // ---- zaman çizelgesi
  const hookEnd = W('sabah', 2) - .06, tHookC = W('dün'), tPop = W('daha') + .04;
  const tM = [W('ölçüyor') + .1, W('çizgi') - .12, W('çizgi', 2) - .12], tRe = W('çizgi', 3) - .05, tTop = W('tepede');
  const tSp = W('çünkü'), tSpace = W('yükün'), tRoom2 = W('yani') - .05, tBed = W('her') - .06, tFin = W('ve') - .06;
  const inSpine = t >= tSp && t < tSpace, inSpace = t >= tSpace && t < tRoom2, inBed = t >= tBed && t < tFin, fin = t >= tFin, hook = t < hookEnd;
  // ---- günün saati (pencere, ışık, yüz rengi)
  const TK = [[0, 0, .01], [tHookC + .12, 2, .12], [tPop - .05, 0, .12], [A('öğlen') - .1, 1, .35], [A('akşam') - .1, 2, .35], [A('ertesi') - .08, 3, .18], [W('sabah', 3) - .1, 0, .25],
    [tRoom2 - .1, 2, .05], [tBed, 3, .1], [tFin, 0, .12]];
  let ia = 0, ib = 0, kk = 1;
  for (const [tt, i, f] of TK) if (t >= tt) { ia = ib; ib = i; kk = clamp01((t - tt) / f); }
  const Ta = TOD[ia], Tb = TOD[ib];
  dyn.key.color.copy(CA.set(Ta.key).lerp(CB.set(Tb.key), kk)); dyn.key.intensity = lerpN(Ta.ki, Tb.ki, kk);
  dyn.hemi.intensity = inSpine ? 1.55 : lerpN(Ta.hemi, Tb.hemi, kk); dyn.fill.intensity = inSpine ? .5 : lerpN(Ta.fill, Tb.fill, kk);
  dyn.bedL.intensity = inBed ? 9 : 0;
  for (const [pa, pb] of dyn.panes) { pa.material.map = dyn.sky[ia]; pa.material.color.setRGB(...Ta.pane); pb.material.map = dyn.sky[ib]; pb.material.color.setRGB(...Tb.pane); pb.material.opacity = kk; }
  dyn.winGlow.material.opacity = .08 * lerpN(ia === 3 ? .3 : 1, ib === 3 ? .3 : 1, kk);
  const face = mixA(Ta.face, Tb.face, kk), grade = inSpine || inSpace ? [1, 1, 1.02] : mixA(Ta.tint, Tb.tint, kk), tint = face.map((v, i) => v / grade[i]);
  const rimC = '#' + CA.set(Ta.rim).lerp(CB.set(Tb.rim), kk).getHexString();
  const lit = { lit: -1, shade: ib === 3 && kk > .5 ? '#c2c8f2' : '#d9d9f6', rim: { color: rimC, a: .38 } };
  const H = cast.sen, D = cast.baba;
  let focus = V(HX, 1.5, HZ);

  // ---- çizgiler ve rozetler
  const reP = t > tRe && t < tRe + .5 ? Math.sin((t - tRe) / .5 * Math.PI) : 0;
  dyn.marks.forEach(({ m, tg }, k) => {
    const full = hook || fin || t >= tRoom2, p = full ? 1 : clamp01((t - tM[k]) / .28);
    m.visible = p > 0 && !inSpine && !inSpace; tg.visible = m.visible && p >= 1;
    const len = m.userData.len * Math.max(.02, p); m.scale.set(len, k === 0 ? 1 + 1.6 * reP : 1, 1); m.position.x = XR - len / 2;
    if (tg.visible && !full) { const s = .2 + .8 * backOut(clamp01((t - tM[k] - .28) / .2)); tg.scale.setScalar(s); } else tg.scale.setScalar(1);
  });
  // "bu bozuk!": cetvel sarsılır
  const shk = t > W('bozuk') ? Math.sin((t - W('bozuk')) * 46) * .025 * Math.exp(-(t - W('bozuk')) * 6) : 0;
  for (const m of dyn.chart) m.rotation.z = shk;

  // ---- ODA: sen ve baban
  if (!inSpine && !inSpace && !inBed) {
    // boyun (dikey ezilme)
    let sy = 1;
    if (hook) sy = t < tHookC + .1 ? 1 : t < tPop ? lerpN(1, SY[2], ramp(t, tHookC + .1, tHookC + .24)) : lerpN(SY[2], 1, backOut(clamp01((t - tPop) / .24)));
    else if (t < A('öğlen')) sy = 1;
    else if (t < A('akşam')) sy = lerpN(1, SY[1], ramp(t, A('öğlen'), A('öğlen') + .45));
    else if (t < W('sabah', 3) - .1) sy = lerpN(SY[1], SY[2], ramp(t, A('akşam'), A('akşam') + .45));
    else if (t < tSp) sy = lerpN(SY[2], 1, backOut(clamp01((t - W('sabah', 3) + .1) / .3)));
    else if (!fin) sy = SY[2];
    // sen
    let hp = { expr: 'smile', look: .3, lookY: 0, armL: [14, 8], armR: [14, 8], blink: bl(1, tHookC, tPop, A('ölçüyor'), A('öğlen'), A('aşağıda'), A('akşam'), A('aşağıda', 2), A('eriyorsun'), W('sabah', 3), tTop, tRoom2, tFin) };
    const upLook = { look: .15, lookY: -.5, gazeY: -1 };
    if (hook || fin) hp = t >= tHookC + .1 && t < tPop && hook ? { ...hp, expr: 'worried', ...upLook, brow: .8 } : { ...hp, expr: 'surprised', ...upLook, brow: 1, mouth: .3, armL: [26, -30], armR: [26, -30] };
    else if (t < A('öğlen')) hp = t > A('bir') ? { ...hp, expr: 'proud', look: .5, brow: .5 } : { ...hp, expr: 'smile', look: .1, lid: .1 };
    else if (t < A('baban', 2)) hp = t > A('aşağıda') - .2 ? { ...hp, expr: 'worried', ...upLook, brow: .6 } : { ...hp, expr: 'neutral', look: .1 };
    else if (t < A('akşam')) hp = { ...hp, expr: 'neutral', look: .7, armL: [40, -70], armR: [40, -70], brow: .6 };
    else if (t < A('baban', 3)) hp = t > A('neredeyse') ? { ...hp, expr: 'worried', ...upLook, brow: .9, sweat: ramp(t, A('neredeyse'), A('neredeyse') + .4) } : { ...hp, expr: 'neutral', look: .1, lid: .3 };
    else if (t < A('ertesi')) hp = { ...hp, expr: t > A('eriyorsun') ? 'surprised' : 'worried', look: .2, lookY: .6, gazeY: 1, brow: 1, mouth: t > A('eriyorsun') ? .5 : .1, sweat: 1, armL: [70, -40], armR: [70, -40], bob: t > A('eriyorsun') ? Math.sin(t * 30) * 3 : 0 };
    else if (t < tSp) hp = t < W('sabah', 3) - .1 ? { ...hp, expr: 'neutral', blink: 1, look: 0 } : t < tTop ? { ...hp, expr: 'smile', look: .1, lid: 0 } : { ...hp, expr: 'grin', look: .5, brow: .7, armL: [150, 24], armR: [150, 24], bob: -Math.abs(Math.sin((t - tTop) * 11)) * 5 };
    else hp = { ...hp, expr: 'smile', look: .6, brow: .4 };
    H.show(); H.place(HX, 0, HZ, cam, tint); H.mesh.rotation.z = 0; H.mesh.scale.y = sy; H.caster.scale.y = sy; H.draw({ ...hp, ...lit }); H.castFrom(dyn.keyP);

    // baban
    const Q = [[W('bir') - .04, W('altı') + .5], [W('bu', 2) - .04, W('bozuk') + .45], [W('evladım') - .04, W('eriyorsun') + .6]];
    const talk = Q.some(([a, b]) => t > a && t < b);
    let mk = -1;                                                              // hangi çizgide kalem var
    if (hook || fin) mk = 0;
    else if (t > A('baban') && t < A('öğlen')) mk = 0;
    else if (t > A('ölçüyor', 2) - .25 && t < A('baban', 2)) mk = 1;
    else if (t > A('ölçüyor', 3) - .25 && t < A('baban', 3)) mk = 2;
    else if (t > A('ölçüyor', 4) - .25 && t < tSp) mk = 0;
    let dp = { expr: 'neutral', look: -.6, lookY: 0, armL: [14, 8], armR: [14, 8], blink: bl(2, tHookC, A('ölçüyor'), A('bir'), A('öğlen'), A('aşağıda'), A('baban', 2), A('bu', 2), A('akşam'), A('aşağıda', 2), A('telaşlanıyor'), A('evladım'), A('ertesi'), tTop, tRoom2, tFin) };
    const frozen = { ...dp, expr: 'surprised', look: -.5, lookY: -.25, gazeY: -.6, brow: 1, mouth: .32 };
    if (hook || fin) dp = frozen;
    else if (t < A('öğlen')) dp = t > A('bir') ? { ...dp, expr: 'proud', look: -.3, brow: .5, armR: [150, 20] } : { ...dp, expr: 'focused', look: -.6, lookY: -.3 };
    else if (t < A('baban', 2)) dp = t > A('santim') ? { ...dp, expr: 'worried', look: -.6, lookY: -.3, brow: .7 } : { ...dp, expr: 'focused', look: -.6, lookY: -.3 };
    else if (t < A('akşam')) dp = { ...dp, expr: 'angry', look: -.75, brow: -.5, armL: [96, t > A('bu', 2) ? -6 + 10 * Math.sin(t * 22) : 10], armR: [30, -100], bob: t > W('bozuk') ? -Math.abs(Math.sin((t - W('bozuk')) * 16)) * 8 * Math.exp(-(t - W('bozuk')) * 3) : 0 };
    else if (t < A('baban', 3)) dp = t > A('neredeyse') ? { ...dp, expr: 'worried', look: -.6, lookY: -.2, brow: 1, sweat: ramp(t, A('neredeyse'), A('neredeyse') + .5) } : { ...dp, expr: 'focused', look: -.6, lookY: -.2 };
    else if (t < A('ertesi')) dp = { ...dp, expr: t > A('evladım') ? 'surprised' : 'worried', look: -.8, brow: 1, sweat: 1, armL: [150, 26 + 16 * Math.sin(t * 17)], armR: [150, 26 - 16 * Math.sin(t * 17)], bob: Math.sin(t * 28) * 4, tilt: Math.sin(t * 9) * 4 };
    else if (t < tSp) dp = t < tTop ? { ...dp, expr: 'worried', look: -.6, lookY: -.3, brow: .6, sweat: .6 } : frozen;                       // kırılma: susar, donar
    else dp = { ...dp, expr: 'smile', look: -.6, brow: .4, sweat: Math.max(0, 1 - (t - tRoom2) * 1.2), armR: [150, -118] };              // "yani erimiyorsun": alnını siler
    if (talk) dp = { ...dp, mouth: flap(env, t) };
    D.show(); D.place(DX, 0, DZ, cam, tint);
    D.draw({ ...dp, ...(mk >= 0 ? { noArmL: true } : {}), ...lit }); D.castFrom(dyn.keyP);
    if (mk >= 0) {
      const tip = V(XR + .005 + Math.sin(t * 31) * .004 * (t > tM[mk] && t < tM[mk] + .3 ? 1 : 0), MY[mk] + (mk === 0 ? reP * .01 : 0), WALL + .075);
      dyn.pen.visible = true; dyn.pen.position.copy(tip);
      dyn.arm.set(-1, tip.clone().add(V(.094, .075, .03)), { sag: .05, tint });
    }
    if (!hook && !fin && t > A('yetmiş') - .1 && t < A('öğlen') - .1) popCard(dyn.num, A('yetmiş') - .1, t, V(HX - .02, MY[0] + .2, WALL + .2), 1);
    if (t > tTop + .2 && t < tSp) popCard(dyn.q, tTop + .2, t, V(DX + .12, 1.86, DZ + .05));
    if (t > A('eriyorsun') && t < A('ertesi')) popCard(dyn.bang, A('eriyorsun'), t, V(DX - .02, 1.9, DZ + .05));
    focus = t >= A('baban', 2) && t < A('akşam') ? V(DX, 1.4, DZ) : V(HX, 1.6, HZ);
  }

  // ---- YATAK: gece yeniden dolarsın
  if (inBed) {
    const sy = lerpN(SY[2], 1, ramp(t, A('yeniden') - .1, W('doluyorsun') + .25));
    H.show(); H.place(BED.sole, BED.y, BED.z, cam, tint); H.mesh.rotation.z = Math.PI / 2; H.mesh.scale.y = sy; H.shadow.visible = false; H.caster.visible = false;
    H.draw({ expr: 'smile', blink: 1, look: 0, mouth: 0, armL: [10, 6], armR: [10, 6], ...lit });
    const s = popCard(dyn.zzz, tBed + .12, t, V(BED.sole - 1.5 * sy + .45, 1.5, BED.z + .1), 1, false); if (s) dyn.zzz.rotation.z = Math.sin(t * 2.4) * .08;
    focus = V(BED.sole - 1.2, .7, BED.z);
  }

  // ---- KESİT: omurlar, diskler, ağırlık
  {
    const tW0 = A('vücudunun') - .1, tW1 = W('ağırlığı') + .02, tSq1 = W('çıkarıyor') + .25, tLie = A('uzanınca'), tLie1 = tLie + .5;
    const tRe0 = W('yastıklar', 2) - .1, tRe1 = W('şişiyor') + .35;
    let s = 1;
    if (t > tW1) s = lerpN(1, .5, ramp(t, tW1, tSq1));
    if (t > tRe0) s = lerpN(.5, 1, backOut(clamp01((t - tRe0) / (tRe1 - tRe0))) * .97 + .03 * clamp01((t - tRe0) / (tRe1 - tRe0)));
    const hit = t > tW1 ? Math.exp(-(t - tW1) * 5) * Math.sin((t - tW1) * 24) * .04 : 0;
    let y = -COLH / 2;
    for (let i = 0; i < NV; i++) {
      dyn.vert[i].position.set(0, y + VH / 2, 0); y += VH;
      if (i < NV - 1) {
        const wob = 1 + (t < tW1 ? .035 * Math.sin(t * 8 + i * 1.7) * (t > A('jöle') - .1 && t < A('gün') ? 2.2 : 1) : 0) + hit * (i % 2 ? 1 : -1);
        const sd = Math.max(.3, s * (1 + (wob - 1) * -.8)), d = dyn.disc[i];
        d.scale.set((1 + (1 - s) * .32) * wob, sd, (1 + (1 - s) * .32) * wob); d.position.set(0, y + DH * sd / 2, 0); d.userData.y = d.position.y; y += DH * sd;
      }
    }
    const top = y;
    // damlalar: sıkılınca dışarı, gece geri
    for (const dr of dyn.drops) {
      const d = dyn.disc[dr.d]; let vis = false, px = 0, py = 0;
      const u = (t - (W('suyunu') - .15) - dr.ph * .95) / .6, v = (t - tRe0 - dr.ph * .8) / .5;
      if (u > 0 && u < 1) { vis = true; px = dr.side * (DR + .1 + u * (1.0 + dr.up * .5)); py = d.userData.y + .4 * u * dr.up - 1.5 * u * u; }
      else if (v > 0 && v < 1) { vis = true; const q = 1 - S(v); px = dr.side * (DR + .05 + q * (1.0 + dr.up * .5)); py = d.userData.y + (dr.up - .5) * .5 * q; }
      dr.m.visible = vis && inSpine; if (vis) dr.m.position.set(px, py, dr.z + .3);
    }
    // cetvel ve gösterge (ilk yakın planda etiketlere yer açmak için gizli)
    const rv = t > A('gün') - .1; dyn.rulerG.visible = rv;
    dyn.ptr.position.set(.86, top, .34);
    dyn.tagPm.visible = top < colTop(1) - .3; dyn.tagPm.position.set(1.72, top, .36);
    // yatma: sütun yana döner
    const th = ramp(t, tLie, tLie1) * Math.PI / 2;
    dyn.piv.rotation.z = -th; dyn.tagAm.rotation.z = th; dyn.tagPm.rotation.z = th;
    dyn.night.material.opacity = .88 * ramp(t, A('gece') - .1, A('gece') + .5);
    // ağırlık: iner, sıkar; yatınca devrilip düşer
    const wg = dyn.weight; wg.visible = inSpine && t > tW0 - .2;
    if (t < tLie) { const k = clamp01((t - tW0) / (tW1 - tW0)); wg.position.set(0, PIV + top + (1 - k * k) * 5 + hit * 2, 0); wg.rotation.z = 0; }
    else { const r = COLH / 2 - (NV - 1) * DH * .5, fall = Math.max(0, t - tLie - .3); wg.position.set(Math.sin(th) * r + fall * 1.2, PIV + Math.cos(th) * r - 16 * fall * fall, 0); wg.rotation.z = -th - fall * 3; }
    if (inSpine) {
      if (t > A('kemiklerin') + .05 && t < A('gün') - .05) popCard(dyn.lblBone, A('kemiklerin') + .05, t, V(SX + 1.25, PIV + dyn.vert[2].position.y, .5), 1, false);
      if (t > A('su') - .05 && t < A('gün') - .05) popCard(dyn.lblDisc, A('su') - .05, t, V(SX + 1.56, PIV + dyn.disc[0].userData.y, .5), 1, false);
      if (t > A('tıpkı') && t < A('gece') - .05) { dyn.sponge.userData.set(ramp(t, A('süngere') + .1, W('bastırmak') + .35)); popCard(dyn.sponge, A('tıpkı'), t, V(SX + .1, 3.4, 2.2), 1, false); }
      if (t > A('gece') + .2) popCard(dyn.moon, A('gece') + .2, t, V(SX - 1.9, 5.25, .6), 1, false);
      if (t > A('araştırmada') - .1) { dyn.paper.userData.set(t > A('iki', 2) - .05 ? 1 : 0); const sc = popCard(dyn.paper, A('araştırmada') - .1, t, V(SX, .75, 1.5), 1, false); if (sc && t > A('iki', 2) - .05) dyn.paper.scale.multiplyScalar(1 + .06 * Math.exp(-(t - A('iki', 2)) * 8)); }
      focus = V(SX, 3, 0);
    }
  }

  // ---- UZAY: yük yok, boy uzar
  if (inSpace) {
    const sy = lerpN(1, 1.12, ramp(t, A('boyu', 2) - .1, W('uzuyor') + .3)), fy = .08 * Math.sin(t * 1.5);
    const tU = [.86, .9, 1.06];
    H.show(); H.place(UX - .26, fy, 0, cam, tU); H.mesh.rotation.z = 0; H.mesh.scale.y = sy; H.shadow.visible = false; H.caster.visible = false;
    H.draw({ expr: t > A('yüzde') ? 'grin' : 'surprised', look: .2, lookY: -.2, brow: .9, mouth: .3, armL: [70 + 8 * Math.sin(t * 1.9), 12], armR: [40 - 6 * Math.sin(t * 1.7), 10], blink: bl(5, A('uzayda'), A('yüzde')), lit: -1, shade: '#c8d2f6', rim: { color: '#9fd0ff', a: .45 } });
    const hc = V(UX - .26, fy + 800 * (HERO_H / 916) * sy, .03);
    dyn.helmet.visible = true; dyn.helmet.position.copy(hc); dyn.helmet.scale.setScalar(1);
    if (t > A('yüzde') - .05) popCard(dyn.pct, A('yüzde') - .05, t, V(UX + .44, 1.0, .2), 1);
    focus = V(UX, 1.3, 0);
  }

  const look = { focus: cam.position.distanceTo(focus), coc: inSpine ? 2 : 4.5, range: inSpine ? 8 : 2.8, sat: 1.26, lift: inSpine || inSpace ? [.07, .07, .12] : mixA(Ta.lift, Tb.lift, kk), bloom: .8, vignette: .2, contrast: 1.07 };
  look.tint = grade;
  look.blur = cp.moving > .15 ? 8 : 0;
  return look;
}
