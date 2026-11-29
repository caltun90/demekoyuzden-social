// Ağlayınca burnun neden akar? Demek O Yüzden Short (yumurta stili), 29 Kasım 2026.
// Bilgi: gözyaşı, göz kapağının burun tarafındaki köşesinde duran minik deliklerden (punktum) gözyaşı kanalına girer
// ve burun boşluğuna iner. Ağlayınca bu yoldan çok daha fazla gözyaşı geçer, burundaki mukusla karışıp akar.
// Kaynaklar SCRIPT.md'de. Tek set: SALON (x≈0) koltuk, ayaklı lamba, pencere; şema kartları sağ duvarın önünde (x≈4,2).
import * as THREE from 'three';
import { stoneTex, woodTex, tileTex, carpetTex, painted, flat } from '/engine/src/paint.js';
import { Toon, PLUM, flap, blinkAt } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { glow } from '/engine/src/fx.js';
import { Parcaciklar } from '/engine/src/parcacik.js';
import { kancaYazisi } from '/lib/kanca.js';

export const NAME = '2026-11-29-aglayinca-burun';
export const FPS = 30;
export let DUR = 33;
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
const BLUE = '#6fc4ff', BLUE2 = '#c8ecff';
function drawMark(ch, col) {
  return (c, w, h) => { c.lineJoin = 'round'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = `900 ${h * .84}px ${FONT}`;
    c.strokeStyle = PLUM; c.lineWidth = 36; c.strokeText(ch, w / 2, h * .54); c.fillStyle = col; c.fillText(ch, w / 2, h * .54); };
}
// a tear drop, point up
function drop(c, x, y, r, a = 1) {
  c.save(); c.globalAlpha = a; c.fillStyle = BLUE; c.strokeStyle = PLUM; c.lineWidth = Math.max(2.5, r * .28); c.lineJoin = 'round';
  c.beginPath(); c.moveTo(x, y - r * 1.7); c.quadraticCurveTo(x + r * 1.15, y - r * .1, x + r * .8, y + r * .45); c.arc(x, y + r * .35, r * .82, .2, Math.PI - .2); c.quadraticCurveTo(x - r * 1.15, y - r * .1, x, y - r * 1.7); c.closePath(); c.fill(); c.stroke();
  c.fillStyle = BLUE2; c.beginPath(); c.arc(x - r * .25, y + r * .2, r * .22, 0, 6.29); c.fill(); c.restore();
}
// tears and a runny nose over a head. Canvas = 320 x 320 design units, origin at design (-160, 100). lv 0..3, ph 0..1, fx face slide
function drawTears(c, w, h, lv, ph, fx) {
  const s = w / 320; c.save(); c.scale(s, s); c.translate(160, -100); c.lineCap = c.lineJoin = 'round';
  const ex = [fx - 39, fx + 39], ey = 206, ny = 226;
  const stream = (pts, wd) => { c.strokeStyle = PLUM; c.lineWidth = wd + 7; c.beginPath(); pts.forEach((p, i) => i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])); c.stroke(); c.strokeStyle = BLUE; c.lineWidth = wd; c.stroke();
    c.strokeStyle = BLUE2; c.lineWidth = wd * .28; c.setLineDash([10, 16]); c.lineDashOffset = -ph * 26; c.stroke(); c.setLineDash([]); };
  if (lv >= .5 && lv < 1.5) {                                   // one drop, a small sniffle
    drop(c, ex[0], ey + 8 + ph * 46, 9); drop(c, fx + 3, ny + 6, 6, .9);
  } else if (lv >= 1.5 && lv < 2.5) {                           // two streams, the nose runs
    for (const [i, x] of ex.entries()) { const sg = i ? 1 : -1; stream([[x, ey], [x + sg * 4, ey + 40], [x + sg * 12, ey + 84]], 9); drop(c, x + sg * 13, ey + 96 + ((ph + i * .5) % 1) * 40, 8, 1 - ((ph + i * .5) % 1) * .7); }
    stream([[fx + 2, ny - 2], [fx + 3, ny + 24]], 8); drop(c, fx + 3, ny + 34 + ph * 34, 7, 1 - ph * .6);
  } else if (lv >= 2.5) {                                       // fountains
    for (const [i, x] of ex.entries()) { const sg = i ? 1 : -1, pts = []; for (let k = 0; k <= 10; k++) { const u = k / 10; pts.push([x + sg * (u * 96), ey - 4 - Math.sin(u * 2.6) * 34 + u * u * 150]); } stream(pts, 13);
      for (let k = 0; k < 3; k++) { const u = (ph + k / 3) % 1; drop(c, x + sg * (92 + u * 26), ey + 96 + u * 70, 9 - u * 3, 1 - u * .8); } }
    stream([[fx + 2, ny - 2], [fx + 3, ny + 30], [fx + 1, ny + 62]], 12);
    for (let k = 0; k < 2; k++) { const u = (ph + k / 2) % 1; drop(c, fx + 2, ny + 74 + u * 60, 9 - u * 2, 1 - u * .8); }
  }
  c.restore();
}
// a tissue
function drawTissue(c, w, h) {
  c.lineJoin = 'round'; c.strokeStyle = PLUM; c.lineWidth = w * .05; c.fillStyle = '#fbfaf6';
  c.beginPath(); c.moveTo(w * .12, h * .3); c.lineTo(w * .34, h * .1); c.lineTo(w * .5, h * .26); c.lineTo(w * .7, h * .08); c.lineTo(w * .9, h * .36); c.lineTo(w * .8, h * .62); c.lineTo(w * .9, h * .86); c.lineTo(w * .56, h * .78); c.lineTo(w * .36, h * .92); c.lineTo(w * .1, h * .74); c.lineTo(w * .2, h * .52); c.closePath(); c.fill(); c.stroke();
  c.strokeStyle = '#c9cfe6'; c.lineWidth = w * .025; c.beginPath(); c.moveTo(w * .34, h * .3); c.lineTo(w * .5, h * .56); c.lineTo(w * .7, h * .42); c.stroke();
}
// a tissue box: full (a tissue sticks out) or empty (upside down, a moth of dust)
function drawBox(full) {
  return (c, w, h) => { c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = w * .035;
    c.save(); if (!full) { c.translate(w / 2, h / 2); c.rotate(Math.PI - .25); c.translate(-w / 2, -h / 2); }
    if (full) { c.fillStyle = '#fbfaf6'; c.beginPath(); c.moveTo(w * .36, h * .5); c.quadraticCurveTo(w * .3, h * .16, w * .5, h * .08); c.quadraticCurveTo(w * .62, h * .26, w * .72, h * .14); c.quadraticCurveTo(w * .7, h * .4, w * .64, h * .5); c.closePath(); c.fill(); c.stroke(); }
    c.fillStyle = '#58b8a8'; c.beginPath(); c.roundRect(w * .08, h * .46, w * .84, h * .46, w * .05); c.fill(); c.stroke();
    c.fillStyle = '#ffe15a'; for (const [x, y] of [[.2, .62], [.36, .8], [.76, .64], [.62, .82]]) { c.beginPath(); c.arc(w * x, h * y, w * .035, 0, 6.29); c.fill(); }
    c.fillStyle = PLUM; c.beginPath(); c.ellipse(w * .5, h * .5, w * .2, h * .035, 0, 0, 6.29); c.fill();
    c.restore(); };
}
// a knitted scarf around the neck
function drawScarf(c, w, h) {
  c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = w * .03; c.fillStyle = '#e2463f';
  c.beginPath(); c.roundRect(w * .56, h * .3, w * .2, h * .64, w * .04); c.fill(); c.stroke();
  c.beginPath(); c.roundRect(w * .06, h * .06, w * .88, h * .42, h * .2); c.fill(); c.stroke();
  c.strokeStyle = '#ffd9d0'; c.lineWidth = w * .022; for (let x = .16; x < .9; x += .12) { c.beginPath(); c.moveTo(w * x, h * .14); c.lineTo(w * (x - .04), h * .4); c.stroke(); }
  c.strokeStyle = PLUM; c.lineWidth = w * .02; for (let x = .59; x < .76; x += .045) { c.beginPath(); c.moveTo(w * x, h * .9); c.lineTo(w * x, h * .99); c.stroke(); }
}
// a wool hat with a pompom
function drawBeanie(c, w, h) {
  c.lineJoin = 'round'; c.strokeStyle = PLUM; c.lineWidth = w * .028;
  c.fillStyle = '#fbfaf6'; c.beginPath(); c.arc(w * .5, h * .16, h * .14, 0, 6.29); c.fill(); c.stroke();
  c.fillStyle = '#3f86d6'; c.beginPath(); c.moveTo(w * .08, h * .8); c.quadraticCurveTo(w * .1, h * .22, w * .5, h * .22); c.quadraticCurveTo(w * .9, h * .22, w * .92, h * .8); c.closePath(); c.fill(); c.stroke();
  c.fillStyle = '#ffe15a'; c.beginPath(); c.roundRect(w * .03, h * .7, w * .94, h * .26, h * .1); c.fill(); c.stroke();
  c.strokeStyle = '#c89a2a'; c.lineWidth = w * .016; for (let x = .12; x < .92; x += .1) { c.beginPath(); c.moveTo(w * x, h * .75); c.lineTo(w * x, h * .92); c.stroke(); }
}
// a thermometer
function drawThermo(c, w, h) {
  c.save(); c.translate(w / 2, h / 2); c.rotate(-.5); c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = w * .05;
  c.fillStyle = '#fbfaf6'; c.beginPath(); c.roundRect(-w * .07, -h * .44, w * .14, h * .7, w * .07); c.fill(); c.stroke();
  c.fillStyle = '#e2463f'; c.beginPath(); c.arc(0, h * .3, w * .13, 0, 6.29); c.fill(); c.stroke(); c.fillRect(-w * .025, -h * .2, w * .05, h * .46);
  c.lineWidth = w * .025; for (let k = 0; k < 4; k++) { c.beginPath(); c.moveTo(w * .03, -h * .34 + k * h * .1); c.lineTo(w * .07, -h * .34 + k * h * .1); c.stroke(); }
  c.restore();
}
// a steaming glass of linden tea on a saucer
function drawTea(c, w, h) {
  c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = w * .04;
  c.fillStyle = '#fbfaf6'; c.beginPath(); c.ellipse(w * .5, h * .88, w * .4, h * .07, 0, 0, 6.29); c.fill(); c.stroke();
  c.fillStyle = '#f0c455'; c.beginPath(); c.moveTo(w * .3, h * .4); c.quadraticCurveTo(w * .42, h * .62, w * .32, h * .84); c.lineTo(w * .68, h * .84); c.quadraticCurveTo(w * .58, h * .62, w * .7, h * .4); c.closePath(); c.fill(); c.stroke();
  c.strokeStyle = '#fbfaf6'; c.lineWidth = w * .035; for (const x of [.4, .56]) { c.beginPath(); c.moveTo(w * x, h * .3); c.quadraticCurveTo(w * (x + .1), h * .2, w * x, h * .12); c.quadraticCurveTo(w * (x - .08), h * .06, w * (x + .02), h * .0); c.stroke(); }
}
// a little tap that sits on the nose
function drawTap(c, w, h, ph) {
  c.lineJoin = c.lineCap = 'round'; c.strokeStyle = PLUM; c.lineWidth = w * .04;
  c.strokeStyle = PLUM; c.lineWidth = w * .15; c.beginPath(); c.moveTo(w * .5, h * .5); c.lineTo(w * .5, h * .98); c.stroke(); c.strokeStyle = BLUE; c.lineWidth = w * .1; c.stroke();
  c.strokeStyle = BLUE2; c.lineWidth = w * .03; c.setLineDash([14, 18]); c.lineDashOffset = -ph * 32; c.stroke(); c.setLineDash([]);
  c.strokeStyle = PLUM; c.lineWidth = w * .04; c.fillStyle = '#c9d2e8';
  c.beginPath(); c.roundRect(w * .2, h * .22, w * .6, h * .2, w * .08); c.fill(); c.stroke();
  c.beginPath(); c.roundRect(w * .4, h * .38, w * .2, h * .16, w * .04); c.fill(); c.stroke();
  c.fillStyle = '#e2463f'; c.beginPath(); c.roundRect(w * .28, h * .04, w * .44, h * .1, w * .05); c.fill(); c.stroke(); c.fillStyle = '#c9d2e8'; c.beginPath(); c.roundRect(w * .45, h * .12, w * .1, h * .12, 4); c.fill(); c.stroke();
}
// the panel behind the diagrams
function panel(c, w, h) { c.lineJoin = 'round'; c.strokeStyle = PLUM; c.lineWidth = 14; c.fillStyle = '#fbf7ee'; c.beginPath(); c.roundRect(10, 10, w - 20, h - 20, 44); c.fill(); c.stroke(); }
// the tear duct: an eye, the tiny hole at its inner corner, the canal down into the nose. p = how far the tear has run, fl = flood, pu = pulse of the hole
function drawDuct(c, w, h, p, fl, pu, ph) {
  panel(c, w, h); c.lineJoin = c.lineCap = 'round';
  const X = x => w * x, Y = y => h * y;
  // the nose (front view) under the eye's inner corner
  c.fillStyle = '#ffe6da'; c.strokeStyle = PLUM; c.lineWidth = 12;
  c.beginPath(); c.moveTo(X(.6), Y(.2)); c.quadraticCurveTo(X(.56), Y(.5), X(.46), Y(.7)); c.quadraticCurveTo(X(.4), Y(.86), X(.56), Y(.86)); c.quadraticCurveTo(X(.68), Y(.92), X(.8), Y(.86)); c.quadraticCurveTo(X(.96), Y(.86), X(.9), Y(.7)); c.quadraticCurveTo(X(.8), Y(.5), X(.78), Y(.2)); c.closePath(); c.fill(); c.stroke();
  c.fillStyle = PLUM; for (const x of [.58, .79]) { c.beginPath(); c.ellipse(X(x), Y(.815), X(.045), Y(.02), 0, 0, 6.29); c.fill(); }
  // the eye
  c.fillStyle = '#ffffff'; c.lineWidth = 12; c.beginPath(); c.moveTo(X(.08), Y(.27)); c.quadraticCurveTo(X(.3), Y(.1), X(.55), Y(.28)); c.quadraticCurveTo(X(.3), Y(.42), X(.08), Y(.27)); c.closePath(); c.fill(); c.stroke();
  c.save(); c.clip(); c.fillStyle = '#5a8ad8'; c.beginPath(); c.arc(X(.31), Y(.265), X(.1), 0, 6.29); c.fill(); c.fillStyle = PLUM; c.beginPath(); c.arc(X(.31), Y(.265), X(.045), 0, 6.29); c.fill(); c.fillStyle = '#fff'; c.beginPath(); c.arc(X(.285), Y(.245), X(.02), 0, 6.29); c.fill(); c.restore();
  c.lineWidth = 9; for (const [x, a] of [[.16, -.5], [.26, -.2], [.36, .1], [.46, .4]]) { c.beginPath(); c.moveTo(X(x), Y(.185)); c.lineTo(X(x) + Math.sin(a) * 26, Y(.185) - 30); c.stroke(); }
  // the canal: from the corner hole, down inside the nose
  const path = () => { c.beginPath(); c.moveTo(X(.56), Y(.285)); c.quadraticCurveTo(X(.69), Y(.29), X(.69), Y(.42)); c.lineTo(X(.69), Y(.62)); c.quadraticCurveTo(X(.69), Y(.72), X(.62), Y(.77)); };
  c.strokeStyle = PLUM; c.lineWidth = 44; path(); c.stroke(); c.strokeStyle = '#ffd0c4'; c.lineWidth = 30; path(); c.stroke();
  const LEN = X(.2) + Y(.5);
  if (p > 0) { c.strokeStyle = BLUE; c.lineWidth = 14 + fl * 14; c.setLineDash([LEN * p, LEN * 2]); path(); c.stroke(); c.setLineDash([]);
    c.strokeStyle = BLUE2; c.lineWidth = 5; c.setLineDash([12, 22]); c.lineDashOffset = -ph * 34; if (p >= 1) { path(); c.stroke(); } c.setLineDash([]); }
  // the hole
  c.fillStyle = PLUM; c.beginPath(); c.arc(X(.56), Y(.285), 13, 0, 6.29); c.fill();
  if (pu > 0) { c.strokeStyle = '#ffb000'; c.lineWidth = 10; c.globalAlpha = Math.min(1, pu * 1.4); c.beginPath(); c.arc(X(.56), Y(.285), 28 + 14 * Math.sin(ph * 6.283), 0, 6.29); c.stroke(); c.globalAlpha = 1; }
  // tears on the lid when it floods, drops out of the nose once the tear arrives
  if (fl > 0) for (let k = 0; k < 3; k++) { const u = (ph + k / 3) % 1; drop(c, X(.18 + k * .13), Y(.4 + u * .2), 17, fl * (1 - u * .8)); }
  if (p >= 1) for (let k = 0; k < (fl > .5 ? 3 : 1); k++) { const u = (ph + k / 3) % 1; drop(c, X(.58), Y(.87 + u * .09), 15 + fl * 5, 1 - u * .7); }
}
// the sink: water in the bowl, the drain takes the extra away
function drawSink(c, w, h, p, ph) {
  panel(c, w, h); c.lineJoin = c.lineCap = 'round'; const X = x => w * x, Y = y => h * y;
  // tap and its stream
  c.strokeStyle = PLUM; c.lineWidth = 34; c.beginPath(); c.moveTo(X(.2), Y(.3)); c.lineTo(X(.2), Y(.14)); c.quadraticCurveTo(X(.2), Y(.1), X(.3), Y(.1)); c.lineTo(X(.46), Y(.1)); c.quadraticCurveTo(X(.52), Y(.1), X(.52), Y(.17)); c.stroke();
  c.strokeStyle = '#c9d2e8'; c.lineWidth = 20; c.stroke();
  c.strokeStyle = BLUE; c.lineWidth = 16; c.beginPath(); c.moveTo(X(.52), Y(.2)); c.lineTo(X(.52), Y(.4)); c.stroke(); c.strokeStyle = BLUE2; c.lineWidth = 5; c.setLineDash([12, 20]); c.lineDashOffset = -ph * 32; c.stroke(); c.setLineDash([]);
  // the bowl with water
  const bowl = () => { c.beginPath(); c.moveTo(X(.1), Y(.34)); c.lineTo(X(.9), Y(.34)); c.quadraticCurveTo(X(.86), Y(.6), X(.56), Y(.62)); c.lineTo(X(.44), Y(.62)); c.quadraticCurveTo(X(.14), Y(.6), X(.1), Y(.34)); c.closePath(); };
  c.fillStyle = '#eef3fb'; c.strokeStyle = PLUM; c.lineWidth = 13; bowl(); c.fill();
  c.save(); bowl(); c.clip(); c.fillStyle = BLUE; c.fillRect(0, Y(.42), w, h); c.fillStyle = BLUE2; for (let k = 0; k < 4; k++) c.fillRect(X(.16 + k * .2 + ph * .05), Y(.44), X(.08), 6); c.restore();
  bowl(); c.stroke();
  // the drain pipe
  const pipe = () => { c.beginPath(); c.moveTo(X(.5), Y(.62)); c.lineTo(X(.5), Y(.74)); c.quadraticCurveTo(X(.5), Y(.82), X(.62), Y(.82)); c.quadraticCurveTo(X(.72), Y(.82), X(.72), Y(.9)); c.lineTo(X(.72), Y(.97)); };
  c.strokeStyle = PLUM; c.lineWidth = 46; pipe(); c.stroke(); c.strokeStyle = '#c9d2e8'; c.lineWidth = 32; pipe(); c.stroke();
  const LEN = Y(.4) + X(.2);
  if (p > 0) { c.strokeStyle = BLUE; c.lineWidth = 18; c.setLineDash([LEN * p, LEN * 2]); pipe(); c.stroke(); c.setLineDash([]);
    if (p >= 1) { c.strokeStyle = BLUE2; c.lineWidth = 5; c.setLineDash([12, 22]); c.lineDashOffset = -ph * 34; pipe(); c.stroke(); c.setLineDash([]); } }
  c.fillStyle = PLUM; c.beginPath(); c.ellipse(X(.5), Y(.615), X(.07), Y(.012), 0, 0, 6.29); c.fill();
}
// grandma's bun and glasses
function drawBun(c, w, h) { c.strokeStyle = PLUM; c.lineWidth = w * .07; c.fillStyle = '#d8d8e6'; c.beginPath(); c.arc(w / 2, h / 2, w * .42, 0, 6.29); c.fill(); c.stroke(); c.strokeStyle = '#a8a8c0'; c.lineWidth = w * .04; c.beginPath(); c.arc(w * .5, h * .56, w * .22, 3.6, 5.6); c.stroke(); }
function drawGlasses(c, w, h) { c.strokeStyle = PLUM; c.lineWidth = h * .11; c.lineCap = 'round'; c.fillStyle = 'rgba(200,236,255,.22)';
  for (const x of [.27, .73]) { c.beginPath(); c.arc(w * x, h * .5, h * .4, 0, 6.29); c.fill(); c.stroke(); } c.beginPath(); c.moveTo(w * .44, h * .46); c.quadraticCurveTo(w * .5, h * .36, w * .56, h * .46); c.stroke(); }

// ---------------------------------------------------------------- SALON (x = 0)
const HERO = { x: -.42, z: -1.42, y: -.2 }, NINE = { x: .34, z: -1.42, y: -.146 }, LAMPS = V(-1.02, 2.0, -2.3), DIA = V(4.2, 1.83, -1.9);
function buildSalon(scene) {
  const g = new THREE.Group(); scene.add(g);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(16, 9), painted(woodTex({ base: '#a87a55', rep: [7, 4] }))); fl.rotation.x = -Math.PI / 2; fl.position.set(1, 0, .5); g.add(fl);
  const rug = new THREE.Mesh(new THREE.PlaneGeometry(3.0, 1.6), painted(carpetTex({ base: '#c8506a', band: '#f0c455' }))); rug.rotation.x = -Math.PI / 2; rug.position.set(0, .006, -.1); g.add(rug);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(16, 6), painted(stoneTex({ base: '#aab6ea', seam: '#93a0d8', bw: 512, bh: 64, rep: [4, 6], seed: 7 }))); wall.position.set(1, 3, -2.7); g.add(wall);
  const lam = new THREE.Mesh(new THREE.BoxGeometry(16, .8, .05), flat('#55629e')); lam.position.set(1, .4, -2.66); g.add(lam);
  const band = new THREE.Mesh(new THREE.BoxGeometry(16, .24, .05), painted(tileTex({ a: '#58b8a8', b: '#eef3fb', rep: [54, 1] }))); band.position.set(1, 2.72, -2.66); g.add(band);
  // the sofa
  const SO = '#58b8c4', SD = '#46a0ae';
  const seat = new THREE.Mesh(new THREE.BoxGeometry(2.0, .45, .8), flat(SO)); seat.position.set(-.05, .225, -1.3); g.add(seat);
  const back = new THREE.Mesh(new THREE.BoxGeometry(2.0, 1.2, .24), flat(SD)); back.position.set(-.05, .6, -1.8); g.add(back);
  for (const x of [-1.17, 1.07]) { const arm = new THREE.Mesh(new THREE.BoxGeometry(.26, .72, .92), flat(SD)); arm.position.set(x, .36, -1.34); g.add(arm); }
  for (const [x, c] of [[-.95, '#f0c455'], [.86, '#e2463f']]) { const p = new THREE.Mesh(new THREE.BoxGeometry(.34, .34, .12), flat(c)); p.position.set(x, .66, -1.62); p.rotation.z = x < 0 ? .25 : -.25; g.add(p); }
  // one blanket over both laps
  const bl = new THREE.Mesh(new THREE.BoxGeometry(1.5, .07, .56), painted(tileTex({ a: '#f0a8c0', b: '#fbf0f4', rep: [8, 3] }))); bl.position.set(-.04, .485, -1.16); g.add(bl);
  const bf = new THREE.Mesh(new THREE.BoxGeometry(1.5, .36, .05), painted(tileTex({ a: '#f0a8c0', b: '#fbf0f4', rep: [8, 2] }))); bf.position.set(-.04, .33, -.875); g.add(bf);
  // a bowl of popcorn on the arm
  const bowl = new THREE.Mesh(new THREE.CylinderGeometry(.15, .1, .12, 20), flat('#e2463f')); bowl.position.set(-1.17, .78, -1.2); g.add(bowl);
  for (let i = 0; i < 7; i++) { const pc = new THREE.Mesh(new THREE.SphereGeometry(.04, 8, 6), flat('#fff6c8')); pc.position.set(-1.17 + Math.cos(i * 2.1) * .08, .86 + (i % 2) * .03, -1.2 + Math.sin(i * 2.1) * .08); g.add(pc); }
  // a picture over the sofa, a window with the moon, a plant
  const pf = new THREE.Mesh(new THREE.BoxGeometry(.8, .6, .05), flat('#f0c455')); pf.position.set(-.3, 2.05, -2.64); g.add(pf);
  const pi = new THREE.Mesh(new THREE.BoxGeometry(.66, .46, .06), flat('#ff8ab8')); pi.position.set(-.3, 2.05, -2.63); g.add(pi);
  const wf = new THREE.Mesh(new THREE.BoxGeometry(1.1, 1.3, .06), flat('#eef3fb')); wf.position.set(1.9, 1.85, -2.64); g.add(wf);
  const wg = new THREE.Mesh(new THREE.PlaneGeometry(.94, 1.14), new THREE.MeshBasicMaterial({ color: '#232a5c' })); wg.position.set(1.9, 1.85, -2.6); g.add(wg);
  const moon = new THREE.Mesh(new THREE.CircleGeometry(.14, 24), new THREE.MeshBasicMaterial({ color: HDR(1.6, 1.5, 1.1) })); moon.position.set(2.08, 2.1, -2.59); g.add(moon);
  const wb = new THREE.Mesh(new THREE.BoxGeometry(.05, 1.14, .07), flat('#eef3fb')); wb.position.set(1.9, 1.85, -2.6); g.add(wb);
  const pot = new THREE.Mesh(new THREE.CylinderGeometry(.2, .15, .38, 18), flat('#e8b23e')); pot.position.set(2.75, .19, -2.1); g.add(pot);
  for (let i = 0; i < 6; i++) { const lf = new THREE.Mesh(new THREE.SphereGeometry(.22, 10, 8), flat('#3f9a5a')); lf.scale.set(.6, 1.4, .6); lf.position.set(2.75 + Math.cos(i) * .16, .65 + (i % 3) * .14, -2.1 + Math.sin(i) * .14); lf.rotation.z = Math.cos(i) * .5; g.add(lf); }
  // the floor lamp (key)
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(.03, .03, 1.9, 8), flat('#2a2f52')); pole.position.set(LAMPS.x, .95, LAMPS.z); g.add(pole);
  const sh = new THREE.Mesh(new THREE.CylinderGeometry(.16, .3, .34, 22, 1, true), new THREE.MeshLambertMaterial({ color: '#f0c455', side: THREE.DoubleSide })); sh.position.set(LAMPS.x, LAMPS.y + .05, LAMPS.z); sh.userData.noShadow = true; g.add(sh);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(.08, 12, 8), new THREE.MeshBasicMaterial({ color: HDR(2.8, 2.05, 1.0) })); bulb.position.copy(LAMPS); g.add(bulb);
  const L = new THREE.Group();
  L.add(new THREE.HemisphereLight('#c3ceff', '#8a80a6', 2.1));
  const key = new THREE.SpotLight('#ffd49a', 10, 12, 1.2, .7, 1.2); key.position.set(LAMPS.x + .1, LAMPS.y + .35, LAMPS.z + .6); key.target.position.set(.2, .4, -1.0);
  key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -.0015; key.shadow.radius = 4; L.add(key); L.add(key.target);
  dyn.tvl = new THREE.PointLight('#9fc8ff', 3.0, 6, 1.4); dyn.tvl.position.set(0, 1.0, 1.2); L.add(dyn.tvl);
  const fill = new THREE.DirectionalLight('#b9c8ff', .9); fill.position.set(2, 3, 6); fill.target.position.set(0, 1, -1); L.add(fill); L.add(fill.target);
  scene.add(L); sets.sal = { g, L };
  shadows(g);
  dyn.aGlow = glow(scene, LAMPS.toArray(), '#ffc978', 1.0, .5);
}

// ---------------------------------------------------------------- CAST
export const LOOK = {
  kahraman: { hair: '#3a2a24', cloth: '#f09a32', collar: true, height: 1.7 },
  nine: { hair: '#d8d8e6', cloth: '#9a6ad0', clothDark: '#6a479a', buttons: '#ffe15a', bodyW: 236, headW: 286, headH: 250, height: 1.55 },
};

// ---------------------------------------------------------------- CAMERA
const SHOT = {
  hook: { pos: [-.1, 1.36, 1.38], look: [-.1, 1.2, -1.42], fov: 50 },
  hero: { pos: [HERO.x + .06, 1.34, .2], look: [HERO.x, 1.27, HERO.z], fov: 44 },
  nine: { pos: [NINE.x - .05, 1.28, .2], look: [NINE.x, 1.2, NINE.z], fov: 44 },
  wide: { pos: [-.12, 1.5, 1.95], look: [-.12, 1.14, -1.42], fov: 52 },
  dia: { pos: [DIA.x, 1.6, .6], look: [DIA.x, 1.6, -2.7], fov: 46 },
};
function cameraPath() {
  const t = W;
  const keys = [
    { t: 0, ...SHOT.hook, creep: .2, drift: .008 },
    { t: t('neden') - .02, dur: .2, move: 'whip', ...SHOT.hero, creep: .32, drift: .02 },
    { t: t('Bakın,') + .06, dur: .3, move: 'whip', ...SHOT.wide, creep: .07, drift: .012 },
    { t: t('bir', 2) - .04, dur: .26, move: 'whip', ...SHOT.hero, creep: .22, drift: .02 },
    { t: t('Anneannen') + .02, dur: .26, move: 'whip', ...SHOT.nine, creep: .22, drift: .02 },
    { t: t('Film', 2) + .02, dur: .28, move: 'whip', ...SHOT.hook, creep: .12, drift: .012 },
    { t: t('burnun', 2) - .04, dur: .24, move: 'whip', ...SHOT.hero, creep: .26, drift: .02 },
    { t: t('Finalde') + .02, dur: .28, move: 'whip', ...SHOT.wide, creep: .1, drift: .012 },
    { t: t('mendil', 2) - .04, dur: .24, move: 'whip', ...SHOT.nine, creep: .24, drift: .02 },
    { t: t('Çünkü') + .04, dur: .3, move: 'whip', ...SHOT.hero, creep: .24, drift: .02 },
    { t: t('göz') - .02, dur: .34, move: 'whip', ...SHOT.dia, creep: .05, drift: .006 },
    { t: t('Yani') + .04, dur: .34, move: 'whip', ...SHOT.hook, creep: .12, drift: .012 },
    { t: t('gözlerin') - .02, dur: .24, move: 'whip', ...SHOT.hero, creep: .24, drift: .02 },
    { t: t('Sonra') + .04, dur: .28, move: 'whip', ...SHOT.hook, creep: .2, drift: .008 },
  ];
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(.02, .4); cp.kick(t('sen!"') + .05, .45); cp.kick(t('musluk') + .05, .5); cp.kick(t('bitiyor!') + .05, .8); cp.kick(t('Tıpkı') + .03, .35); cp.kick(t('Bu') + .03, .35); cp.kick(t('sel') + .05, .5);
  return cp;
}

// ---------------------------------------------------------------- SETUP
export async function setup(ctx) {
  W = wordTimes(ctx.words);
  DUR = Math.ceil((ctx.words[ctx.words.length - 1].end + .42) * FPS) / FPS;
  const { scene } = ctx;
  scene.background = new THREE.Color('#3a4484');
  buildSalon(scene);
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  PF = new Parcaciklar(scene);
  PF.ekle('kivilcim', { t: W('gözyaşı:') + .05, pos: [HERO.x + .3, 1.75, HERO.z + .1], olcek: .8 });
  const PXH = LOOK.kahraman.height / 916, PXN = LOOK.nine.height / 916;
  dyn.tears = dynCard(scene, 320 * PXH, 320 * PXH, drawTears, { pw: 640, steps: 30 });
  dyn.tissue = card(scene, .2, .2, drawTissue, { pw: 256 });
  dyn.tissue2 = card(scene, .2, .2, drawTissue, { pw: 256 });
  dyn.boxF = card(scene, .34, .3, drawBox(true), { pw: 384 });
  dyn.boxE = card(scene, .34, .3, drawBox(false), { pw: 384 });
  dyn.scarf = card(scene, 250 * PXH, 150 * PXH, drawScarf, { pw: 384 });
  dyn.beanie = card(scene, 300 * PXH, 170 * PXH, drawBeanie, { pw: 384 });
  dyn.thermo = card(scene, .3, .3, drawThermo, { pw: 256 });
  dyn.tea = card(scene, .24, .3, drawTea, { pw: 256 });
  dyn.tap = dynCard(scene, 120 * PXH, 150 * PXH, drawTap, { pw: 256, steps: 30 });
  dyn.duct = dynCard(scene, 1.0, 1.15, drawDuct, { pw: 720, steps: 30 });
  dyn.sink = dynCard(scene, 1.0, 1.15, drawSink, { pw: 720, steps: 30 });
  dyn.bun = card(scene, 96 * PXN, 96 * PXN, drawBun, { pw: 192 });
  dyn.glasses = card(scene, 190 * PXN, 78 * PXN, drawGlasses, { pw: 384 });
  dyn.q = card(scene, .3, .36, drawMark('?', '#ffe15a'), { pw: 256 });
  dyn.cam = cameraPath();
  const cue = (t, type, extra = {}) => CUES.push({ t: +t.toFixed(3), type, ...extra });
  cue(W('göz') - .1, 'whoosh'); cue(W('Yani'), 'whoosh'); cue(W('Sonra'), 'whoosh');
  cue(.02, 'lock'); cue(W('neden') - .04, 'rise', { dur: .25 }); cue(W('akar?') + .02, 'lock');
  cue(W('Bakın,') + .05, 'rise', { dur: .3 }); cue(W('damla') + .05, 'lock'); cue(W('çekiyorsun.'), 'scrape', { dur: .4 });
  cue(W('Anneannen'), 'rise', { dur: .3 }); cue(W('mendil'), 'lock'); cue(W('sen!"') + .05, 'boom');
  cue(W('Film', 2), 'rise', { dur: .3 }); cue(W('yaşlar'), 'lock'); cue(W('çoğalıyor,'), 'lock'); cue(W('musluk'), 'boom');
  cue(W('Finalde'), 'rise', { dur: .3 }); cue(W('hüngür'), 'lock'); cue(W('hüngür', 2), 'lock'); cue(W('bitiyor!') + .05, 'boom');
  cue(W('Çünkü'), 'rise', { dur: .3 }); cue(W('gözyaşı:'), 'shimmer'); cue(W('minik'), 'lock'); cue(W('kanalla'), 'pen', { dur: .8 }); cue(W('iniyor.'), 'lock');
  cue(W('Tıpkı'), 'lock'); cue(W('fazla'), 'pen', { dur: .7 }); cue(W('Bu'), 'lock'); cue(W('sel'), 'boom');
  cue(W('üşütmedin:'), 'lock'); cue(W('gözlerin'), 'rise', { dur: .3 }); cue(W('ağlıyor.'), 'shimmer'); cue(W('yine'), 'lock');
}

export function overlay(g, t, ctx) { kancaYazisi(g, t, ctx.W, ctx.H, 'AĞLAYINCA BURNUN NEDEN AKAR?', { size: 84 }); }

// ---------------------------------------------------------------- PER FRAME
const COOL = '#d6d6f6', WARM = '#ffcf8a';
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
  dyn.tvl.intensity = 2.6 + .9 * Math.sin(t * 7.3) * Math.sin(t * 2.9) + (Math.floor(t * 3) % 5 === 0 ? .8 : 0);
  for (const c of Object.values(cast)) c.hide();
  const cards = [dyn.tears, dyn.tissue, dyn.tissue2, dyn.boxF, dyn.boxE, dyn.scarf, dyn.beanie, dyn.thermo, dyn.tea, dyn.tap, dyn.duct, dyn.sink, dyn.bun, dyn.glasses, dyn.q];
  for (const m of cards) { m.visible = false; m.quaternion.copy(cam.quaternion); }
  const A = (w, n) => W(w, n) - 2 / FPS;
  const bl = (seed, ...swaps) => blinkAt(t, seed, swaps, FPS);
  const tint = [1, .985, .97];
  const H = cast.kahraman, N = cast.nine;
  const ph = (t * 1.6) % 1;

  // ---- which beat are we in
  const inHook = t < A('Bakın,'), L1 = !inHook && t < A('Anneannen'), L2 = t >= A('Anneannen') && t < A('Film', 2), L3 = t >= A('Film', 2) && t < A('Finalde');
  const L4 = t >= A('Finalde') && t < A('Çünkü'), L5 = t >= A('Çünkü') && t < A('Tıpkı'), L6 = t >= A('Tıpkı') && t < A('Bu'), L7 = t >= A('Bu') && t < A('Yani');
  const L8 = t >= A('Yani') && t < A('Sonra'), L9 = t >= A('Sonra');
  const onDia = cam.position.x > 2.2;
  // tears: 3 on the cover and at the end (the loop), 0 → 1 → 2 → 3 as the film gets sadder
  let lv = 0;
  if (inHook || L9) lv = 3;
  else if (L1) lv = t > A('damla') ? 1 : 0;
  else if (L2) lv = 1;
  else if (L3) lv = t > A('yaşlar') ? 2 : 1;
  else if (L4) lv = t > A('hüngür') ? 3 : 2;
  else lv = 2;
  const scarfOn = (L3 && t > A('çoğalıyor,')) || L4 || L5 || L6 || L7 || L8, beanieOn = (L4 && t > A('hüngür', 2)) || L5 || L6 || L7 || L8;

  // ---- you on the sofa
  const sob = lv >= 3 ? Math.abs(Math.sin(t * 11)) : 0;
  let hp = { expr: 'neutral', look: .05, armL: [14, 10], armR: [14, 10], blink: bl(1, A('neden'), A('Bakın,'), A('bir', 2), A('Anneannen'), A('Film', 2), A('Finalde'), A('Çünkü'), A('Yani'), A('Sonra')) };
  const cryPose = { expr: 'worried', brow: 1, mouth: .55 + .45 * sob, bob: -sob * 7, armR: [120, 108], look: .05 };
  if (inHook || L9) hp = { ...hp, ...cryPose };
  if (L1) hp = t < A('bir', 2) ? { ...hp, expr: 'focused', lid: -.1, brow: .6, look: .05 } : t > A('burnunu') ? { ...hp, expr: 'worried', brow: .8, mouth: .1, bob: -Math.max(0, Math.sin((t - A('burnunu')) * 16)) * 5, look: .05 } : { ...hp, expr: 'worried', brow: .8, look: .05 };
  if (L2) hp = { ...hp, expr: 'worried', brow: .6, look: .45, armR: t > A('uzatıyor:') ? [150, 60] : [14, 10] };
  if (L3) hp = { ...hp, expr: 'worried', brow: 1, mouth: .3 + .2 * Math.abs(Math.sin(t * 8)), look: .05, bob: -Math.abs(Math.sin(t * 8)) * 3 };
  if (L4) hp = { ...hp, ...cryPose, mouth: .6 + .4 * Math.abs(Math.sin(t * 12)), bob: -Math.abs(Math.sin(t * 12)) * 9, armL: [150, 30], armR: [150, 30] };
  if (L5) hp = { ...hp, expr: 'surprised', brow: .8, mouth: .3, look: t > A('gözyaşı:') ? .3 : .05, lookY: t > A('gözyaşı:') ? -.4 : 0 };
  if (L8) hp = t > A('gözlerin') ? { ...hp, expr: 'smug', lid: .1, look: .05, brow: .5 } : { ...hp, expr: 'smug', look: .5, lid: .2 };
  const hy = HERO.y;
  H.show(); H.place(HERO.x, hy, HERO.z, cam, tint); H.draw({ ...hp, lit: -1, shade: COOL, rim: { color: WARM, a: .4 } }); H.castFrom(LAMPS);
  const fxH = (hp.look || 0) * 27.6, bobH = hp.bob || 0;
  if (lv > 0 && !onDia) { dyn.tears.userData.set(lv, ph, fxH / 30 * 30); dyn.tears.visible = true; dyn.tears.scale.setScalar(1); dyn.tears.position.copy(H.toWorld(0, 260 + bobH, .02)); }
  if (scarfOn) popCard(dyn.scarf, A('çoğalıyor,'), t, H.toWorld(0, 345 + bobH, .03), 1, false);
  if (beanieOn) popCard(dyn.beanie, A('hüngür', 2), t, H.toWorld(0, 62 + bobH, .03), 1, false);
  if (L3 && t > A('musluk')) { dyn.tap.userData.set(ph); popCard(dyn.tap, A('musluk'), t, H.toWorld(fxH, 262 + bobH, .04), 1, false); }
  const hr = H.hand(1);
  if ((inHook || L9 || (L2 && t > A('uzatıyor:') + .15)) && hr) popCard(dyn.tissue, L2 ? A('uzatıyor:') + .15 : -1, t, hr.clone().add(V(.01, .04, .03)), .85, false);
  if (L4 && t < A('mendil', 2)) for (const [i, m] of [dyn.tissue, dyn.tissue2].entries()) { const u = ((t * 1.3 + i * .5) % 1); m.visible = true; m.scale.setScalar(.9); m.material.opacity = 1 - u * .8; m.rotation.z = 0; m.rotateZ(u * 5 * (i ? 1 : -1)); m.position.copy(H.toWorld((i ? 1 : -1) * (120 + u * 160), 200 - Math.sin(u * 3.14) * 190 + u * 120, .05)); }

  // ---- grandma: a tissue, then a scarf and a thermometer, then a wool hat and linden tea; then she goes quiet
  const talk = (a, b) => t > A(a) - .04 && t < A(b) + .35;
  let np = { expr: 'worried', look: -.5, brow: .4, armL: [16, 10], armR: [16, 10], blink: bl(2, A('Anneannen'), A('sen!"'), A('Film', 2), A('Finalde'), A('bitiyor!'), A('Çünkü'), A('Yani'), A('Sonra')) };
  if (inHook || L9) np = { ...np, expr: 'worried', brow: .9, armL: [120, 40] };
  if (L1) np = { ...np, expr: 'smile', look: 0, lookY: -.2, brow: 0 };
  if (L2) np = talk('"Üşütmüşsün', 'sen!"') ? { ...np, expr: 'worried', mouth: flap(env, t), brow: 1, armL: [100, 40], armR: [150, 20 + 12 * Math.sin(t * 14)], bob: Math.sin(t * 10) * 2 } : { ...np, expr: 'worried', brow: .7, armL: [112, 46] };
  if (L3) np = { ...np, expr: 'worried', brow: 1, sweat: t > A('çoğalıyor,') ? 1 : 0, armL: [118, 44], armR: [60, -60], bob: Math.sin(t * 12) * 3, mouth: .2 };
  if (L4) np = t > A('bitiyor!') ? { ...np, expr: 'surprised', brow: 1, mouth: .6, sweat: 1, armL: [150, 24], armR: [150, 24], bob: Math.sin(t * 22) * 3 } : { ...np, expr: 'worried', brow: 1, sweat: 1, mouth: .4, armL: [118 + 14 * Math.sin(t * 18), 44], armR: [118 - 14 * Math.sin(t * 18), 44], bob: Math.sin(t * 18) * 5 };
  if (L5 || L6 || L7) np = { ...np, expr: 'surprised', brow: .9, mouth: .12, look: -.4, sweat: 0 };
  if (L8) np = { ...np, expr: 'smile', brow: .8, sweat: 1, look: -.45, lid: .1, armL: [150, -110] };
  N.show(); N.place(NINE.x, NINE.y, NINE.z, cam, tint); N.draw({ ...np, lit: -1, shade: COOL, rim: { color: WARM, a: .35 } }); N.castFrom(LAMPS);
  const fxN = (np.look || 0) * 28.6, bobN = np.bob || 0;
  dyn.bun.visible = dyn.glasses.visible = true; dyn.bun.scale.setScalar(1); dyn.glasses.scale.setScalar(1);
  dyn.bun.position.copy(N.toWorld(-fxN * .6, 62 + bobN, .015)); dyn.glasses.position.copy(N.toWorld(fxN, 190 + bobN + (np.lookY || 0) * 11, .02));
  const nl = N.hand(-1), nr = N.hand(1);
  if ((inHook || L9) && nl) popCard(dyn.boxF, -1, t, nl.clone().add(V(-.02, .1, .03)), .9, false);
  if (L2 && nl && t < A('uzatıyor:') + .15 && t > A('mendil') - .1) popCard(dyn.tissue2, A('mendil') - .1, t, nl.clone().add(V(-.04, .04, .03)), 1, false);
  if (L3 && nl && t > A('çoğalıyor,') + .1) popCard(dyn.thermo, A('çoğalıyor,') + .1, t, nl.clone().add(V(-.08, .08, .03)), 1);
  if (L4 && t < A('mendil', 2) && nr) popCard(dyn.tea, A('Finalde') + .1, t, nr.clone().add(V(.02, .12, .03)), 1, false);
  if (L4 && t >= A('mendil', 2) && nl) { const empty = t > A('bitiyor!'); popCard(empty ? dyn.boxE : dyn.boxF, empty ? A('bitiyor!') : -1, t, nl.clone().add(V(.1, .16 + (empty ? Math.sin(t * 22) * .02 : 0), .03)), 1, empty); }

  // ---- the diagrams on the right wall
  if (onDia) {
    if (L6) { dyn.sink.userData.set(ramp(t, A('fazla'), A('boşalır.') + .1), ph); popCard(dyn.sink, A('Tıpkı') + .03, t, DIA, 1, false); }
    else {
      const p = L7 ? 1 : ramp(t, A('kanalla'), A('iniyor.') + .15), fl = L7 ? ramp(t, A('ağlayınca', 2), A('sel') + .1) : 0, pu = L7 ? 0 : ramp(t, A('minik') - .1, A('minik') + .15) * (1 - ramp(t, A('kanalla') + .3, A('kanalla') + .7));
      dyn.duct.userData.set(p, fl, pu, ph); popCard(dyn.duct, L7 ? A('Bu') + .03 : -1, t, DIA, 1, false);
    }
  }
  const f = onDia ? DIA : (L2 || (L4 && t >= A('mendil', 2))) ? V(NINE.x, 1.25, NINE.z) : V(HERO.x, 1.3, HERO.z);
  const look = { focus: cam.position.distanceTo(f), coc: 4, range: 3, sat: 1.2, lift: [.085, .085, .15], bloom: .85, vignette: .22 };
  look.tint = [1.0, .99, 1.03];
  look.blur = cp.moving > .15 ? 12 : 0;
  return look;
}
