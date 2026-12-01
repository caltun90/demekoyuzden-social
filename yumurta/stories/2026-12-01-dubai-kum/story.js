// Dubai çölün ortasında neden kum satın alıyor? (12:00 Short, 1 Aralık 2026). Yeni görünüm + viral iskelet v1.
// Dünya: (A) çöl şantiyesi (kum tepeleri, uzakta kuleler, vinç, betoniyer, "ithal kum" çuvalı), x = 0
//        (B) liman (deniz, rıhtım, kum yüklü gemi), x = 70
//        (C) kesit masası: betonun içi büyütülmüş (yuvarlak çöl taneleri çöker, köşeli taneler kenetlenir, bilye ve küp şeker), x = 200..216
// Üçlü tırmanma: kova, el arabası, kamyon. Kırılma: usta bakmaz, limana koşar. Döngü: son plan ilk planın kadrajı.
import * as THREE from 'three';
import { stoneTex, painted, flat, rng } from '/engine/src/paint.js';
import { Toon, Arm3D, PLUM, flap, blinkAt } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { kapakFontlari, kapakYazisi } from '/lib/kapak.js';
import { Parcaciklar } from '/engine/src/parcacik.js';

export const NAME = '2026-12-01-dubai-kum';
export const FPS = 30;
export let DUR = 35;
export const CUES = [];

const S = smoother;
const clamp01 = x => Math.max(0, Math.min(1, x));
const ramp = (t, a, b) => S((t - a) / (b - a));
const lin = (t, a, b) => clamp01((t - a) / (b - a));
const lerp = (a, b, k) => a + (b - a) * k;
const V = (...a) => new THREE.Vector3(...a);
const backOut = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2;
const bounceOut = x => { if (x <= 0) return 0; if (x >= 1) return 1; const n = 7.5625, d = 2.75; if (x < 1 / d) return n * x * x; if (x < 2 / d) return n * (x -= 1.5 / d) * x + .75; if (x < 2.5 / d) return n * (x -= 2.25 / d) * x + .9375; return n * (x -= 2.625 / d) * x + .984375; };
let W, PF, cast = {}, dyn = {}, T = {};

function wordTimes(words) {
  const norm = s => s.toLocaleLowerCase('tr-TR').replace(/[^\p{L}\p{N}]/gu, '');
  return (w, n = 1) => { let k = 0; for (const x of words) if (norm(x.word) === norm(w) && ++k === n) return x.start; throw new Error('word not found: ' + w); };
}
function shadows(g) {
  g.traverse(o => {
    if (!o.isMesh || o.isInstancedMesh) return;
    if (o.material.isMeshLambertMaterial) o.receiveShadow = true;
    if (/Box|Cylinder|Extrude|Lathe|Sphere|Icosahedron|Cone/.test(o.geometry.type) && !o.userData.noShadow) o.castShadow = true;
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
  m.layers.set(1); m.renderOrder = 30; m.visible = false; scene.add(m); dyn.cards.push(m); return m;
}
function roundCard(c, w, h) {
  c.fillStyle = '#fffaf0'; c.strokeStyle = PLUM; c.lineWidth = h * .06;
  c.beginPath(); c.roundRect(h * .05, h * .05, w - h * .1, h * .9, h * .22); c.fill(); c.stroke();
}
const box = (g, w, h, d, mat, x, y, z) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); g.add(m); return m; };
const cyl = (g, r0, r1, h, mat, x, y, z, seg = 16) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r0, r1, h, seg), mat); m.position.set(x, y, z); g.add(m); return m; };

// ---------------------------------------------------------------- dokular
const sandTex = rep => canvasTex(512, 512, (c, w, h) => {
  c.fillStyle = '#fdf0d4'; c.fillRect(0, 0, w, h); const R = rng(4);
  c.lineCap = 'round';
  for (let y = 10; y < h; y += 26) {                    // rüzgâr dalgacıkları
    c.strokeStyle = y % 52 < 26 ? 'rgba(214,170,110,.45)' : 'rgba(255,246,220,.7)'; c.lineWidth = 3;
    c.beginPath(); c.moveTo(0, y); for (let x = 0; x <= w; x += 16) c.lineTo(x, y + Math.sin(x / w * Math.PI * 4 + y) * 5); c.stroke();
  }
  for (let i = 0; i < 260; i++) { c.fillStyle = R() < .5 ? 'rgba(200,150,95,.3)' : 'rgba(255,250,230,.6)'; c.beginPath(); c.arc(R() * w, R() * h, 1 + R() * 2, 0, 6.29); c.fill(); }
}, rep);
const skyTex = () => canvasTex(64, 512, (c, w, h) => {
  const gr = c.createLinearGradient(0, 0, 0, h);
  gr.addColorStop(0, '#3f86e0'); gr.addColorStop(.5, '#7fbcf0'); gr.addColorStop(.82, '#cfe8f8'); gr.addColorStop(1, '#fff0d2'); c.fillStyle = gr; c.fillRect(0, 0, w, h);
});
const seaTex = rep => canvasTex(512, 512, (c, w, h) => {
  c.fillStyle = '#2a86c4'; c.fillRect(0, 0, w, h); const R = rng(5); c.lineCap = 'round';
  for (let i = 0; i < 240; i++) {
    const x = R() * w, y = R() * h, l = 12 + R() * 36;
    c.strokeStyle = R() < .6 ? 'rgba(200,240,255,.55)' : 'rgba(20,60,120,.35)'; c.lineWidth = 2 + R() * 3;
    c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + l / 2, y - 3, x + l, y); c.stroke();
  }
}, rep);
const glassTex = (base, line, seed) => canvasTex(128, 256, (c, w, h) => {
  c.fillStyle = base; c.fillRect(0, 0, w, h); const R = rng(seed);
  for (let y = 6; y < h; y += 16) for (let x = 6; x < w; x += 20) { c.fillStyle = R() < .25 ? 'rgba(255,255,255,.55)' : line; c.fillRect(x, y, 13, 9); }
});
const concreteTex = rep => canvasTex(512, 512, (c, w, h) => {
  c.fillStyle = '#c6d0e2'; c.fillRect(0, 0, w, h); const R = rng(13);
  for (let i = 0; i < 340; i++) { c.fillStyle = R() < .5 ? 'rgba(110,126,156,.28)' : 'rgba(236,242,252,.5)'; c.beginPath(); c.ellipse(R() * w, R() * h, 3 + R() * 12, 2 + R() * 8, R() * 3, 0, 6.29); c.fill(); }
  for (let i = 0; i < 60; i++) { c.fillStyle = 'rgba(92,104,134,.45)'; c.beginPath(); c.arc(R() * w, R() * h, 1.5 + R() * 2.5, 0, 6.29); c.fill(); }
}, rep);
const grainTex = (base, dark, light, seed) => canvasTex(256, 128, (c, w, h) => {
  c.fillStyle = base; c.fillRect(0, 0, w, h); const R = rng(seed);
  for (let i = 0; i < 26; i++) { c.fillStyle = R() < .5 ? dark : light; c.beginPath(); c.ellipse(R() * w, R() * h, 4 + R() * 9, 3 + R() * 6, R() * 3, 0, 6.29); c.fill(); }
});

// ---------------------------------------------------------------- nesneler
const GOLD = ['#fff0c4', '#fbe4ac', '#fff6d6', '#f6d898'];
function sandHeap(g, r, h, x, y, z, col = '#fbe9bc') {
  const m = new THREE.Mesh(new THREE.SphereGeometry(r, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2), flat(col)); m.scale.y = h / r; m.position.set(x, y, z); g.add(m); return m;
}
function buildSack(scene) {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.SphereGeometry(.5, 24, 18), flat('#ecd9b4')); body.scale.set(.76, 1.08, .6); body.position.y = .54; g.add(body);
  const neck = cyl(g, .1, .17, .16, flat('#dcc49a'), 0, 1.12, 0, 12);
  const tie = cyl(g, .13, .13, .05, flat('#c8323a'), 0, 1.07, 0, 12);
  const knot = new THREE.Mesh(new THREE.SphereGeometry(.14, 12, 8), flat('#ecd9b4')); knot.scale.y = .6; knot.position.y = 1.24; g.add(knot);
  const lab = new THREE.Mesh(new THREE.PlaneGeometry(.52, .36), new THREE.MeshBasicMaterial({ map: canvasTex(416, 288, (c, w, h) => {
    c.fillStyle = '#fff6e2'; c.strokeStyle = PLUM; c.lineWidth = 12; c.beginPath(); c.roundRect(8, 8, w - 16, h - 16, 26); c.fill(); c.stroke();
    c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#2b5fa8'; c.font = `600 ${h * .25}px Kapak, sans-serif`; c.fillText('ithal', w / 2, h * .3);
    c.fillStyle = '#c8323a'; c.font = `800 ${h * .42}px Kapak, sans-serif`; c.fillText('kum', w / 2, h * .66);
  }), transparent: true })); lab.position.set(0, .62, .305); lab.userData.noShadow = true; g.add(lab);
  // fiyat etiketi: boyundan sarkar
  const tag = new THREE.Group(); tag.position.set(-.16, 1.06, .16); g.add(tag);
  const tp = new THREE.Mesh(new THREE.PlaneGeometry(.3, .22), new THREE.MeshBasicMaterial({ map: canvasTex(300, 220, (c, w, h) => {
    c.fillStyle = '#ffd23a'; c.strokeStyle = PLUM; c.lineWidth = 12; c.beginPath(); c.moveTo(40, 8); c.lineTo(w - 8, 8); c.lineTo(w - 8, h - 8); c.lineTo(40, h - 8); c.lineTo(8, h / 2); c.closePath(); c.fill(); c.stroke();
    c.fillStyle = PLUM; c.beginPath(); c.arc(48, h / 2, 10, 0, 6.29); c.fill();
    c.fillStyle = '#c8323a'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = `800 ${h * .56}px Kapak, sans-serif`; c.fillText('₺₺₺', w * .58, h * .54);
  }), transparent: true, side: THREE.DoubleSide })); tp.position.set(-.13, -.16, .05); tp.rotation.z = .5; tag.add(tp);
  dyn.tag = tag; scene.add(g); return g;
}
function buildBucket(scene) {            // orijin: sapın tepesi (elin tuttuğu yer)
  const g = new THREE.Group();
  const m = new THREE.Mesh(new THREE.CylinderGeometry(.16, .115, .26, 18), flat('#3a7ad8')); m.position.y = -.31; g.add(m);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(.16, .014, 6, 20), flat('#2b5fa8')); rim.rotation.x = Math.PI / 2; rim.position.y = -.18; g.add(rim);
  sandHeap(g, .15, .09, 0, -.185, 0);
  const h = new THREE.Mesh(new THREE.TorusGeometry(.16, .011, 6, 20, Math.PI), flat('#d8dce6')); h.position.y = -.18; h.scale.y = 1.1; g.add(h);
  scene.add(g); return g;
}
function buildBarrow(scene) {            // tekeri +x yönünde, sapları -x; orijin yerde, teknenin altı
  const g = new THREE.Group();
  const tray = new THREE.Mesh(new THREE.CylinderGeometry(.42, .27, .3, 4, 1), flat('#3f9a5a')); tray.rotation.y = Math.PI / 4; tray.scale.set(1.15, 1, .78); tray.position.set(0, .58, 0); g.add(tray);
  dyn.barrowSand = sandHeap(g, .36, .3, 0, .72, 0); dyn.barrowSand.scale.z = .8;
  const wh = new THREE.Mesh(new THREE.CylinderGeometry(.2, .2, .1, 18), flat('#34304a')); wh.rotation.x = Math.PI / 2; wh.position.set(.52, .2, 0); g.add(wh);
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(.07, .07, .12, 12), flat('#d8dce6')); hub.rotation.x = Math.PI / 2; hub.position.set(.52, .2, 0); g.add(hub);
  for (const s of [-1, 1]) {
    const bar = new THREE.Mesh(new THREE.CylinderGeometry(.022, .022, 1.5, 8), flat('#d8dce6')); bar.rotation.z = Math.PI / 2 - .2; bar.position.set(-.14, .47, s * .24); g.add(bar);
    const leg = new THREE.Mesh(new THREE.CylinderGeometry(.02, .02, .42, 8), flat('#d8dce6')); leg.position.set(-.3, .21, s * .24); g.add(leg);
    const grip = new THREE.Mesh(new THREE.CylinderGeometry(.032, .032, .2, 8), flat('#c8323a')); grip.rotation.z = Math.PI / 2 - .2; grip.position.set(-.8, .6, s * .24); g.add(grip);
  }
  g.scale.setScalar(.82); scene.add(g); return g;
}
function buildTruck(scene) {             // burnu +x; orijin yerde, ortada
  const g = new THREE.Group(), BL = flat('#3d6fd0'), DK = flat('#34304a'), GR = flat('#8894ac');
  box(g, 4.3, .3, 1.7, DK, 0, .72, 0);
  box(g, 1.25, 1.35, 1.8, BL, 1.5, 1.55, 0);
  box(g, .5, .7, 1.8, BL, 2.3, 1.2, 0);                                   // kaput
  const win = new THREE.Mesh(new THREE.PlaneGeometry(.8, .62), flat('#cfeaff')); win.position.set(1.5, 1.82, .905); g.add(win);
  const lamp = new THREE.Mesh(new THREE.CircleGeometry(.11, 12), new THREE.MeshBasicMaterial({ color: '#fff6c0' })); lamp.position.set(2.555, 1.25, .5); lamp.rotation.y = Math.PI / 2; g.add(lamp);
  box(g, 2.75, .95, 1.85, GR, -.65, 1.35, 0);                             // kasa
  box(g, 2.85, .1, 1.95, flat('#6f7a94'), -.65, 1.86, 0);
  const sh = sandHeap(g, 1.2, .85, -.65, 1.88, 0); sh.scale.z = .68;
  for (const x of [-1.5, -.55, 1.55]) for (const s of [-1, 1]) {
    const w = new THREE.Mesh(new THREE.CylinderGeometry(.44, .44, .34, 20), DK); w.rotation.x = Math.PI / 2; w.position.set(x, .44, s * .78); g.add(w);
    const hb = new THREE.Mesh(new THREE.CylinderGeometry(.18, .18, .36, 12), flat('#d8dce6')); hb.rotation.x = Math.PI / 2; hb.position.set(x, .44, s * .78); g.add(hb);
  }
  scene.add(g); return g;
}
function buildShip(scene) {              // burnu +x; orijin su hizasında, ortada
  const g = new THREE.Group();
  const sh = new THREE.Shape(); sh.moveTo(-4.2, 0); sh.lineTo(-4.4, 2.1); sh.lineTo(4.9, 2.1); sh.quadraticCurveTo(4.3, .6, 3.6, 0); sh.closePath();
  const hull = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 3, bevelEnabled: false, curveSegments: 12 }), flat('#27407a')); hull.position.z = -1.5; g.add(hull);
  box(g, 8.0, .34, 3.06, flat('#c8323a'), -.25, .12, 0);                   // su çizgisi bandı
  box(g, 9.2, .14, 3.1, flat('#f4efe4'), .2, 2.15, 0);                     // küpeşte
  box(g, 1.5, 1.7, 2.3, flat('#f6f3ee'), -3.3, 3.05, 0);                   // köprü üstü
  box(g, 1.54, .3, 2.34, flat('#7fb8e8'), -3.3, 3.4, 0);                   // cam bandı
  cyl(g, .3, .36, .9, flat('#f08a3a'), -3.5, 4.3, 0, 14);
  for (const [x, r, h] of [[-.9, 1.25, 1.5], [1.6, 1.4, 1.75], [3.5, .8, .9]]) { const s = sandHeap(g, r, h, x, 2.2, 0); s.scale.z = .85; }
  scene.add(g); return g;
}

// ---------------------------------------------------------------- dünya
const SEN = [-.6, -1.2], USTA = [.75, -1.3], SACK = [1.3, -.72];
const PX = 70, X1 = 200, X2 = 208, X3 = 216;
function buildWorld(scene) {
  const g = new THREE.Group(); scene.add(g);
  const sky = new THREE.Mesh(new THREE.PlaneGeometry(900, 190), new THREE.MeshBasicMaterial({ map: skyTex(), depthWrite: false, fog: false }));
  sky.position.set(60, 78, -250); g.add(sky);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(800, 520), painted(sandTex([200, 130]))); ground.rotation.x = -Math.PI / 2; ground.position.set(40, 0, -160); g.add(ground);
  // kum tepeleri (şantiyenin arkasında, denizin solunda)
  const R = rng(7), DC = ['#fbeacb', '#f7dfb4', '#fdf1d8', '#f2d6a6'];
  for (let i = 0; i < 26; i++) {
    const r = 9 + R() * 17, sz = .7 + R() * .5, hh = .16 + R() * .15;
    const x = -125 + R() * (166 - r), z = -17 - r * sz - R() * 95;
    const d = new THREE.Mesh(new THREE.SphereGeometry(r, 28, 14, 0, Math.PI * 2, 0, Math.PI / 2), flat(DC[i % 4])); d.scale.set(1, hh, sz); d.position.set(x, -.05, z); d.userData.noShadow = true; g.add(d);
  }
  for (const [x, z, r, hh] of [[-5.2, -3.4, 2.6, .2], [4.6, -5.5, 3.2, .22], [-2.6, -7.5, 3.6, .2], [6.5, .5, 2.2, .16], [-6.5, 1.5, 2.4, .15]]) {
    const d = new THREE.Mesh(new THREE.SphereGeometry(r, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), flat('#fbeacb')); d.scale.set(1, hh, .8); d.position.set(x, -.03, z); d.userData.noShadow = true; g.add(d);
  }
  // uzakta kuleler (serin mavi cam) ve ince bir sivri kule
  const GC = [['#7fa9d8', 'rgba(40,70,130,.5)'], ['#9cc2e8', 'rgba(50,90,150,.45)'], ['#6b93c8', 'rgba(30,60,120,.5)'], ['#b4d4ee', 'rgba(60,100,160,.4)']];
  for (let k = 0; k < 15; k++) {
    const x = -66 + k * 7.2 + R() * 3, w = 4 + R() * 3.5, right = x > 12, h = right ? 17 + R() * 16 : 7 + R() * 9, c = GC[k % 4];
    const tex = glassTex(c[0], c[1], 30 + k); tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.repeat.set(1, Math.max(1, Math.round(h / 9)));
    const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, w), painted(tex)); b.position.set(x, h / 2, -150 - R() * 8); b.userData.noShadow = true; g.add(b);
  }
  let sy = 0; for (const [r0, r1, h] of [[2.2, 3.0, 20], [1.5, 2.2, 14], [.9, 1.5, 10], [.35, .9, 8], [.06, .3, 7]]) { const m = cyl(g, r0, r1, h, flat('#a9c8e6'), 27, sy + h / 2, -152, 14); m.userData.noShadow = true; sy += h; }
  // şantiye: beton iskelet (solda geride), kule vinç (sağda geride), betoniyer
  const CON = flat('#b4bdcf'), YEL = flat('#f8dc6a');
  for (let f = 1; f <= 2; f++) box(g, 4.2, .26, 4.4, CON, -8.4, f * 3 + .13, -10.5);
  for (const x of [-10.3, -8.4, -6.5]) for (const z of [-8.5, -12.5]) { box(g, .36, 6.2, .36, CON, x, 3.1, z); for (const dx of [-.1, .1]) cyl(g, .025, .025, .9, flat('#b8603a'), x + dx, 6.6, z, 6); }
  box(g, .8, 34, .8, YEL, 10.5, 17, -40);
  box(g, 20, .6, .7, YEL, 19, 33.4, -40); box(g, 6, .6, .7, YEL, 7.2, 33.4, -40); box(g, 2, 1.5, 1.4, flat('#8894ac'), 5.2, 32.8, -40);
  box(g, 1.5, 1.3, 1.3, flat('#f6f3ee'), 11, 32.2, -39.4);
  cyl(g, .04, .04, 12, flat('#34304a'), 22, 27, -40, 6); box(g, .7, .7, .7, flat('#c8323a'), 22, 20.8, -40);
  const mx = new THREE.Group(); mx.position.set(-9.5, 0, -6.5); g.add(mx);
  const drum = new THREE.Mesh(new THREE.CylinderGeometry(.34, .6, 1.05, 18), flat('#3fb8b0')); drum.rotation.z = -.7; drum.position.set(0, 1.25, 0); mx.add(drum);
  const band = new THREE.Mesh(new THREE.CylinderGeometry(.56, .6, .16, 18), flat('#f6f3ee')); band.rotation.z = -.7; band.position.set(-.2, 1.01, 0); mx.add(band);
  for (const s of [-1, 1]) { box(mx, .08, 1.0, .08, flat('#34304a'), -.35, .5, s * .45); const w = new THREE.Mesh(new THREE.CylinderGeometry(.22, .22, .1, 14), flat('#34304a')); w.rotation.x = Math.PI / 2; w.position.set(.45, .22, s * .5); mx.add(w); }
  box(mx, 1.1, .08, 1.0, flat('#34304a'), .05, .5, 0);
  // ---- liman
  const sea = new THREE.Mesh(new THREE.PlaneGeometry(100, 300), painted(seaTex([20, 60]))); sea.rotation.x = -Math.PI / 2; sea.position.set(92, .12, -155.5); g.add(sea);
  box(g, 32, .9, 1.6, painted(stoneTex({ base: '#d9dde6', seam: '#8a92a6', bw: 96, bh: 64, rep: [10, 1] })), PX, -.2, -5.3);
  for (const x of [PX - 3.2, PX + 3.4]) { cyl(g, .16, .2, .42, flat('#34304a'), x, .46, -5.0, 12); cyl(g, .24, .24, .08, flat('#34304a'), x, .7, -5.0, 12); }
  // ---- kesit masası: betonun içi
  const tb = box(g, 46, 6, 16, painted(concreteTex([10, 4])), X2, -2.985, 5.6);
  const back = new THREE.Mesh(new THREE.PlaneGeometry(70, 18), painted(concreteTex([9, 2.4]))); back.position.set(X2, 6, -2.42); g.add(back);
  const strip = box(g, 46, .12, .1, flat('#5d6c8c'), X2, .06, -2.36); strip.userData.noShadow = true;
  // ---- ışık: gün ışığı (ana) + gökyüzü dolgusu. Güneş kameranın bulunduğu seti izler (gölge alanı)
  const L = new THREE.Group();
  L.add(new THREE.HemisphereLight('#c6dcff', '#d8c0a0', 1.7));
  const sun = new THREE.DirectionalLight('#fff0d8', 3.1); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -16, right: 16, top: 18, bottom: -10, near: 1, far: 80 }); sun.shadow.bias = -.0006; sun.shadow.radius = 3; L.add(sun); L.add(sun.target);
  dyn.sun = sun; dyn.sunDir = V(14, -22, -16).normalize();
  scene.add(L);
  shadows(g);
  ground.castShadow = false; sea.castShadow = false; tb.castShadow = false;
}

// kesit masasındaki taneler
const RG = .22, NB = 18;
function buildGrains(scene) {
  const g = new THREE.Group(); scene.add(g);
  // (1) yuvarlak çöl taneleri: 3 x 6 sütun, sonra 7-6-5 yığın
  const col = [], heap = [];
  for (let j = 0; j < 6; j++) for (const i of [1, 0, 2]) col.push([X1 + (i - 1) * RG * 2, RG + j * RG * 2, j]);
  for (const [n, y] of [[7, RG], [6, RG + .38], [5, RG + .76]]) {
    const row = []; for (let k = 0; k < n; k++) row.push([X1 + (k - (n - 1) / 2) * RG * 2, y]);
    row.sort((a, b) => Math.abs(a[0] - X1) - Math.abs(b[0] - X1)); heap.push(...row);
  }
  dyn.round = col.map((c, k) => {
    const m = new THREE.Mesh(new THREE.SphereGeometry(RG, 20, 14), painted(grainTex(GOLD[k % 4], 'rgba(190,130,60,.45)', 'rgba(255,240,200,.6)', 40 + k)));
    m.position.set(c[0], c[1], .2); g.add(m); return { m, c, h: heap[k] };
  });
  // kahraman tane: köşeliden yuvarlağa
  dyn.hero = [0, 1, 2].map(d => { const m = new THREE.Mesh(d < 2 ? new THREE.IcosahedronGeometry(.5, d) : new THREE.SphereGeometry(.5, 24, 16), d < 2 ? new THREE.MeshLambertMaterial({ color: '#f6d898', flatShading: true }) : painted(grainTex('#fbe4ac', 'rgba(190,130,60,.45)', 'rgba(255,240,200,.6)', 77))); m.visible = false; g.add(m); return m; });
  dyn.wind = [0, 1, 2, 3, 4].map(k => { const m = new THREE.Mesh(new THREE.PlaneGeometry(1.5 + (k % 3) * .5, .05), new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, opacity: .8, depthWrite: false })); m.layers.set(1); m.visible = false; scene.add(m); return m; });
  // (2) köşeli taneler: şaşırtmalı örgü
  const R = rng(21), BC = ['#f6dfb0', '#eccf98', '#fbe8c0', '#e4c188'];
  dyn.blocks = [];
  for (let j = 0; j < 6; j++) for (let i = 0; i < 3; i++) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(.43, .39, .43), new THREE.MeshLambertMaterial({ color: BC[(i + j * 2) % 4], flatShading: true }));
    const f = [X2 + (i - 1) * .44 + (j % 2 ? .11 : -.11), .2 + j * .4];
    dyn.blocks.push({ m, f, j, lo: [f[0] + (R() - .5) * 1.5, .2 + j * .2 + R() * .3 + Math.abs(R() - .5) * .5], rz: (R() - .5) * 1.8, ry: (R() - .5) * 1.4, fr: (R() - .5) * .07, d: R() }); g.add(m);
  }
  dyn.wave = new THREE.Mesh(new THREE.BoxGeometry(5.2, .16, 2.2), new THREE.MeshBasicMaterial({ color: '#4fb4e8', transparent: true, opacity: .78, depthWrite: false })); dyn.wave.layers.set(1); scene.add(dyn.wave);
  // üstüne konan yük: döşeme + minik kule (iki sette ayrı)
  dyn.load = [X1, X2].map(x => {
    const q = new THREE.Group(); box(q, 1.5, .1, .9, flat('#c4ccda'), 0, .05, 0);
    const tex = glassTex('#8fb8e6', 'rgba(40,70,130,.55)', 9); box(q, .46, .62, .46, painted(tex), 0, .41, 0); cyl(q, .015, .015, .22, flat('#34304a'), 0, .83, 0, 6);
    q.position.set(x, 9, .2); g.add(q); return q;
  });
  // (3) bilyeler ve küp şekerler
  const MC = ['#3f8fe0', '#e2463f', '#3fbf7a', '#f0b83a'];
  dyn.marbles = MC.map((c, k) => { const m = new THREE.Mesh(new THREE.SphereGeometry(.28, 24, 16), painted(grainTex(c, 'rgba(255,255,255,.55)', 'rgba(20,20,60,.25)', 60 + k))); g.add(m); return m; });
  dyn.sugar = [0, 1, 2, 3, 4].map(k => { const m = new THREE.Mesh(new THREE.BoxGeometry(.46, .46, .46), new THREE.MeshLambertMaterial({ color: '#ffffff', flatShading: true })); g.add(m); return m; });
  shadows(g);
}

export const LOOK = {
  sen: { hair: '#3a2a24', cloth: '#27b0a8', collar: true, pocket: true, height: 1.62, headW: 276, headH: 258 },
  usta: { hat: 'kulah', hatColor: '#f4c430', mustache: '#2a1c18', cloth: '#3565b8', buttons: '#f6d67a', collar: true, pocket: true, height: 1.74, headW: 290, headH: 264 },
};

const WIDE = { pos: [.3, 1.6, 5.8], look: [.3, 1.6, -1.3], fov: 52 }, CY = 1.02;
function cameraPath() {
  const keys = [
    { t: 0, ...WIDE, creep: .05, drift: 0 },
    { t: 1.0, dur: 1.0, pos: [.38, 1.6, 4.5], look: [.38, 1.6, -1.3], fov: 52, creep: .3, drift: .02 },                  // hızlı itme
    { t: T.l2 + .12, dur: .28, move: 'whip', pos: [-.1, 1.36, 1.75], look: [-.6, 1.36, -1.2], fov: 46, creep: .3, drift: .03 },
    { t: T.dort + .45, dur: .9, pos: [.2, 6.2, 10.5], look: [.2, .9, -14], fov: 60, creep: .22, drift: .05 },
    { t: T.l3 + .05, dur: .3, move: 'whip', pos: [.2, 1.45, 3.9], look: [.2, 1.42, -1.25], fov: 50, creep: .12, drift: .01 },
    { t: T.el + .1, dur: .4, pos: [-.12, 1.4, 4.7], look: [-.12, 1.3, -1.2], fov: 50, creep: .1, drift: .01 },
    { t: T.koca + .12, dur: .32, move: 'whip', pos: [-.6, 1.7, 6.8], look: [-.9, 1.6, -3], fov: 58, creep: .22, drift: .02 },
    { t: T.usta - .02, dur: .3, move: 'whip', pos: [.6, 1.5, 3.5], look: [.95, 1.45, -1.3], fov: 46, creep: .3, drift: .02 },
    { t: T.kos + .15, dur: .55, pos: [2.0, 1.5, 3.7], look: [3.3, 1.45, -1.3], fov: 48, creep: .2 },
    { t: T.port, dur: .42, move: 'whip', pos: [PX + .3, 1.6, 5.2], look: [PX + .3, 1.9, -6], fov: 56, creep: .18, drift: .008 },
    { t: T.cunku + .12, dur: .4, move: 'whip', pos: [X1, CY, 8], look: [X1, CY, 0], fov: 46, creep: .06, drift: 0 },
    { t: T.suyun + .02, dur: .42, move: 'whip', pos: [X2, CY, 8], look: [X2, CY, 0], fov: 46, creep: .06, drift: 0 },
    { t: T.tipki + .02, dur: .4, move: 'whip', pos: [X3, CY, 8], look: [X3, CY, 0], fov: 46, creep: .06, drift: 0 },
    { t: T.yani + .14, dur: .4, move: 'whip', ...WIDE, creep: .2, drift: 0 },                                             // döngü: ilk planın kadrajı
  ];
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(T.olmaz2 + .05, .35); cp.kick(T.fren, .6); cp.kick(T.land1, .45); cp.kick(T.land2, .55); cp.kick(T.devril + .32, .3);
  return cp;
}

export async function setup(ctx) {
  W = wordTimes(ctx.words);
  const last = ctx.words[ctx.words.length - 1];
  DUR = Math.ceil((last.end + .45) * FPS) / FPS;
  T = { satin: W('satın'), l2: W("Dubai'de"), dort: W('dört'), l3: W('Ustaya'), uzat: W('uzatıyorsun'), bu: W('Bu'), el: W('el'), doldur: W('dolduruyorsun'),
    olmaz2: W('olmaz', 2), koca: W('Koca'), kamyon: W('kamyon'), usta: W('usta'), limana: W('limana'), kos: W('koşuyor'), port: W('limana', 2) - .1,
    ta: W('ta'), gemi: W('gemi'), gelmis: W('gelmiş'), cunku: W('Çünkü'), ruzgar: W('rüzgâr'), yuvar: W('yuvarlamış'), taneler: W('taneler'), bilye: W('bilye'), puruz: W('pürüzsüz'),
    beton: W('Betonun'), tutun: W('tutunamıyor'), kay: W('kayıyor'), suyun: W('Suyun'), koseli: W('köşeli'), taneler2: W('taneler', 2), kenet: W('kenetleniyor'),
    tipki: W('Tıpkı'), bilyeden: W('bilyeden'), kule: W('kule'), olmamasi: W('olmaması'), kup: W('küp'), olmasi: W('olması'), yani: W('Yani'), kose: W('köşe'), end: last.end };
  T.hookEnd = T.l2 - .08; T.fren = T.kamyon + .38; T.land1 = T.beton + .34; T.land2 = T.kenet + .5; T.devril = T.olmamasi + .02;
  const { scene } = ctx;
  scene.background = new THREE.Color('#bfe0f4');
  scene.fog = new THREE.Fog('#f3e2c6', 75, 300);
  await kapakFontlari();
  dyn.cards = [];
  buildWorld(scene); buildGrains(scene);
  dyn.sack = buildSack(scene); dyn.sack.position.set(SACK[0], 0, SACK[1]);
  dyn.bucket = buildBucket(scene); dyn.barrow = buildBarrow(scene); dyn.truck = buildTruck(scene); dyn.ship = buildShip(scene);
  for (const o of [dyn.sack, dyn.bucket, dyn.barrow, dyn.truck, dyn.ship]) shadows(o);
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  dyn.armR = new Arm3D(scene, cast.sen); dyn.armL = new Arm3D(scene, cast.sen);
  const label = (txt, col) => card(scene, 1.15, .42, (c, w, h) => { roundCard(c, w, h); c.fillStyle = col; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = `800 ${h * (txt.length > 9 ? .38 : .46)}px Kapak, sans-serif`; c.fillText(txt, w / 2, h * .54); }, { pw: 640 });
  dyn.lab1 = label('çöl kumu', '#c8323a'); dyn.lab2 = label('nehir kumu', '#2b5fa8');
  PF = new Parcaciklar(scene);
  PF.ekle('toz', { t: T.fren, pos: [-.1, 0, -2.75], olcek: 1.6 });
  PF.ekle('konfeti', { t: T.gelmis + .12, pos: [PX + .6, 2.3, -2.6], olcek: .9 });
  PF.ekle('toz', { t: T.land2 + .02, pos: [X2, 2.45, .5], olcek: .7 });
  dyn.cam = cameraPath();
  const cue = (t, type, extra = {}) => CUES.push({ t: +t.toFixed(3), type, ...extra });
  cue(T.l2 + .02, 'whoosh'); cue(T.l3 - .1, 'whoosh'); cue(T.koca, 'whoosh');
  cue(.05, 'rise', { dur: .9 }); cue(T.satin + .05, 'shimmer'); cue(T.dort, 'rise', { dur: .8 }); cue(T.uzat + .1, 'lock'); cue(T.bu + .15, 'cut');
  cue(T.doldur, 'scrape', { dur: .6 }); cue(T.olmaz2 + .05, 'boom'); cue(T.koca + .1, 'rise', { dur: .6 }); cue(T.fren, 'boom');
  cue(T.limana, 'rise', { dur: .7 }); cue(T.port - .3, 'rise', { dur: .4 }); cue(T.gemi, 'lock'); cue(T.gelmis + .1, 'shimmer');
  cue(T.cunku - .25, 'rise', { dur: .4 }); cue(T.ruzgar - .1, 'wind', { dur: 1.0 }); cue(T.bilye, 'lock'); cue(T.land1, 'boom'); cue(T.tutun, 'scrape', { dur: .7 });
  cue(T.suyun - .25, 'rise', { dur: .4 }); cue(T.koseli, 'lock'); cue(T.taneler2 + .2, 'rise', { dur: .7 }); cue(T.land2, 'boom');
  cue(T.tipki - .25, 'rise', { dur: .4 }); cue(T.devril + .3, 'cut'); cue(T.kup, 'lock'); cue(T.olmasi + .1, 'shimmer'); cue(T.yani - .2, 'rise', { dur: .4 }); cue(T.kose, 'boom');
}

const TINT = [1, .99, .965], LIT = { lit: -1, shade: '#d6dcf6', rim: { color: '#ffdca0', a: .34 } };
const fit = (cam, ref) => Math.tan(cam.fov * Math.PI / 360) / Math.tan(ref * Math.PI / 360);
export function frame(t, ctx) {
  const { cam, env } = ctx;
  const cp = dyn.cam.apply(cam, t);
  PF.guncelle(t);
  const A = (x) => x - 2 / FPS;
  const bl = (seed, ...swaps) => blinkAt(t, seed, swaps, FPS);
  for (const c of Object.values(cast)) c.hide();
  for (const m of dyn.cards) { m.visible = false; m.quaternion.copy(cam.quaternion); }
  dyn.armR.hide(); dyn.armL.hide();
  // güneş kameranın setini izler
  const sx = cam.position.x < 35 ? 0 : cam.position.x < 135 ? PX : cam.position.x;
  dyn.sun.position.set(sx - 14, 22, 16); dyn.sun.target.position.set(sx, 0, -6); dyn.sun.target.updateMatrixWorld();
  const site = cam.position.x < 35, port = !site && cam.position.x < 135;
  const fin = t >= T.yani;                                       // son plan: ilk planın aynısı
  let focus = V(.3, 1.4, -1.3);

  // ---------------- (A) şantiye
  const barrowOn = t > A(T.el) - .12 && !fin, truckOn = t > T.koca + .1 && !fin;
  dyn.sack.visible = true;
  const pat = fin ? Math.max(0, Math.sin((t - T.kose) * 16)) * (t > T.kose ? 1 - lin(t, T.kose, T.kose + .6) : 0) : Math.max(0, Math.sin((t - T.satin) * 18)) * (t > T.satin ? 1 - lin(t, T.satin, T.satin + .5) : 0);
  dyn.sack.scale.set(1 + pat * .05, 1 - pat * .06, 1 + pat * .05);
  dyn.tag.rotation.z = Math.sin(t * 5) * .1 + pat * .5;
  // kamyon
  dyn.truck.visible = truckOn;
  if (truckOn) {
    const u = lin(t, T.koca + .1, T.fren), e = 1 - (1 - u) ** 3, rock = t > T.fren ? Math.exp(-(t - T.fren) * 7) * Math.sin((t - T.fren) * 22) * .035 : 0;
    dyn.truck.position.set(lerp(-13, -1.75, e), 0, -3.9); dyn.truck.rotation.z = -rock;
  }
  // el arabası
  dyn.barrow.visible = barrowOn;
  if (barrowOn) {
    const u = backOut(lin(t, A(T.el) - .12, A(T.el) + .3));
    dyn.barrow.position.set(lerp(-2.6, .2, u), 0, -1.02); dyn.barrowSand.scale.y = (.3 / .36) * Math.max(.05, backOut(lin(t, T.doldur - .05, T.doldur + .45)));
  }
  if (site) {
    const H = cast.sen, U = cast.usta;
    // ---- sen
    const hook = t < T.hookEnd, l2 = t >= T.hookEnd && t < A(T.l3), offer = t >= A(T.l3) && t < A(T.el) - .12, barrow = barrowOn && t < A(T.koca), truckB = t >= A(T.koca) && !fin;
    H.show(); H.place(SEN[0], 0, SEN[1], cam, TINT); H.castFrom(dyn.sunDir, true);
    let hx = { expr: 'worried', look: .55, lookY: 0 }, bucketAt = null;
    const handLow = V(SEN[0] + .34, .82, SEN[1] + .12);
    if (hook || fin) { hx = { expr: fin && t > A(T.kose) ? 'surprised' : 'worried', look: .6, lookY: -.1 }; bucketAt = handLow; }
    else if (l2) { hx = { expr: 'surprised', look: Math.sin((t - T.l2) * 3.6) * .85, lookY: .15 }; bucketAt = handLow; }
    else if (offer) {
      const u = backOut(lin(t, A(T.uzat) - .3, A(T.uzat) + .05)), d = ramp(t, A(T.bu) + .25, A(T.bu) + .6);
      hx = { expr: t > A(T.bu) + .1 ? 'worried' : 'smile', look: .7, lookY: 0, sweat: t > A(T.bu) + .3 ? .8 : 0 };
      bucketAt = handLow.clone().lerp(V(SEN[0] + .66, 1.2, SEN[1] + .1), u * (1 - d));
    } else if (barrow) hx = { expr: t > A(T.olmaz2) ? 'worried' : t > A(T.doldur) + .2 ? 'proud' : 'focused', look: .65, lookY: t > A(T.olmaz2) ? 0 : -.2, sweat: t > A(T.olmaz2) + .2 ? .9 : 0 };
    else if (truckB) hx = { expr: t > A(T.usta) ? 'surprised' : 'proud', look: t > A(T.usta) ? .7 : .3, lookY: 0 };
    const tada = truckB && t < A(T.usta);
    H.draw({ ...hx, blink: bl(3, A(T.l2), A(T.l3), A(T.bu), A(T.el), A(T.olmaz2), A(T.koca), A(T.usta), A(T.kose)), noArmR: !!bucketAt || barrow, noArmL: barrow,
      armL: tada ? [128, 18] : [16, 8], armR: tada ? [40, 20] : [16, 8], bob: tada ? -Math.abs(Math.sin(t * 9)) * 5 : 0, ...LIT });
    dyn.bucket.visible = !!bucketAt;
    if (bucketAt) { dyn.bucket.position.copy(bucketAt); dyn.bucket.rotation.z = Math.sin(t * 3) * .04; dyn.armR.set(1, bucketAt, { tint: TINT }); }
    if (barrow) { const bx = dyn.barrow.position.x; dyn.armR.set(1, V(bx - .7, .52, -1.02 + .2), { tint: TINT }); dyn.armL.set(-1, V(bx - .7, .52, -1.02 - .2), { tint: TINT }); }
    // ---- usta
    const say1 = t > A(T.bu) && t < T.bu + .75, say2 = t > A(T.olmaz2) && t < T.olmaz2 + .85, mad = t > A(T.olmaz2) && t < A(T.koca);
    const away = t >= A(T.kamyon) + .25 && !fin, run = t >= A(T.limana) && !fin;
    const rx = run ? USTA[0] + ((t - A(T.limana)) ** 1.6) * 5.2 : USTA[0];
    U.show(); U.place(rx, 0, USTA[1], cam, TINT); U.castFrom(dyn.sunDir, true);
    let ux = { expr: 'smug', look: -.5, armL: [16, 8], armR: [52, 46] };
    if (hook || fin) { const joy = fin ? t > A(T.kose) : t > A(T.satin); ux = { expr: joy ? 'grin' : 'smug', look: -.45, armL: [16, 8], armR: [52 + pat * 14, 46], bob: -pat * 5 }; }
    else if (run) { const s = Math.sin(t * 19); ux = { expr: 'grin', look: .9, armL: [30 + s * 48, 70], armR: [30 - s * 48, 70], lean: 9, bob: -Math.abs(s) * 9 }; }
    else if (away) ux = { expr: 'surprised', look: .95, lookY: .15, armL: [16, 8], armR: t > A(T.usta) ? [150, -112] : [16, 8], lean: t > A(T.usta) ? 3 : 0 };
    else if (say1) ux = { expr: 'focused', look: -.5 + Math.sin((t - T.bu) * 17) * .4, mouth: flap(env, t), armL: [112 + Math.sin(t * 17) * 16, 38], armR: [16, 8], brow: -.2 };
    else if (mad) { const j = say2 ? Math.abs(Math.sin(t * 14)) : 0; ux = { expr: 'angry', look: -.6, mouth: say2 ? flap(env, t) : 0, armL: [150, 22], armR: [150, 22], bob: -j * 11, brow: -.5, lean: -3 }; }
    else if (barrowOn) ux = { expr: 'smug', look: -.65, lid: .5, armL: [16, 8], armR: [16, 8] };
    else if (l2 || offer) ux = { expr: t > A(T.uzat) ? 'focused' : 'neutral', look: -.65, armL: [16, 8], armR: [16, 8] };
    U.draw({ ...ux, blink: bl(5, A(T.satin), A(T.bu), A(T.el), A(T.olmaz2), A(T.kamyon) + .25, A(T.limana), A(T.kose)), ...LIT });
    if (t > T.l2 && t < T.l3) focus = V(SEN[0], 1.36, SEN[1]);
    if (t > T.dort + .2 && t < T.l3) focus = V(0, 1, -4);
  }
  // ---------------- (B) liman
  const su = lin(t, T.port - .3, T.gemi + .1), se = 1 - (1 - su) ** 3;
  dyn.ship.position.set(lerp(PX + 15, PX + 1.3, se), -.12 + Math.sin(t * 1.5) * .04, -9.2); dyn.ship.rotation.z = Math.sin(t * 1.1) * .012;
  if (port) {
    const U = cast.usta, u = lin(t, T.port - .15, T.ta + .1), s = Math.sin(t * 19), arrived = u >= 1, joy = t > A(T.gelmis);
    const hop = arrived ? Math.abs(Math.sin((t - T.ta) * (joy ? 11 : 7))) : 0;
    U.show(); U.place(lerp(PX - 3.4, PX - .45, u), hop * (joy ? .16 : .07), -1.1, cam, TINT); U.castFrom(dyn.sunDir, true);
    U.draw(arrived ? { expr: joy ? 'laugh' : 'grin', look: .6, lookY: .2, mouth: joy ? .5 + .5 * Math.abs(Math.sin(t * 13)) : 0, laughMarks: joy ? .9 : 0, armL: [128, 20], armR: [128, 20], blink: bl(5, A(T.gelmis)), ...LIT }
      : { expr: 'grin', look: .9, armL: [30 + s * 48, 70], armR: [30 - s * 48, 70], lean: 9, bob: -Math.abs(s) * 9, blink: bl(5), ...LIT });
    focus = V(PX - .45, 1.5, -1.1);
  }
  // ---------------- (C) kesit masası
  const inC = cam.position.x > 135;
  // (1) kahraman tane: köşeliden yuvarlağa yuvarlanır
  const hu = lin(t, T.cunku + .25, T.yuvar + .45), hOut = lin(t, T.taneler - .28, T.taneler + .12);
  const hxp = X1 - 2.6 + hu * 2.7 + hOut * hOut * 4.4, stage = hu < .38 ? 0 : hu < .72 ? 1 : 2;
  dyn.hero.forEach((m, k) => { m.visible = inC && k === stage && t > T.cunku + .2 && hOut < 1; m.position.set(hxp, .5, .25); m.rotation.z = -(hxp - X1) / .5; });
  dyn.wind.forEach((m, k) => {
    const ph = ((t - T.cunku) * 1.5 + k * .23) % 1; m.visible = inC && t > T.cunku + .3 && t < T.taneler; m.quaternion.copy(cam.quaternion);
    m.position.set(X1 - 2.6 + ph * 5.2, .5 + k * .52 + Math.sin(ph * 6 + k) * .06, .9); m.material.opacity = .75 * Math.sin(ph * Math.PI);
  });
  // yuvarlak taneler: dökülür, yük biner, çöker
  const slump = t - (T.tutun + .02);
  dyn.round.forEach(({ m, c, h }, k) => {
    const d = lin(t, T.taneler - .12 + c[2] * .085 + (k % 3) * .02, T.taneler + .3 + c[2] * .085 + (k % 3) * .02);
    const s = S(clamp01((slump - (5 - c[2]) * .035) / .62));
    m.visible = inC && d > 0;
    const x = lerp(c[0], h[0], s), y = lerp(c[1] + (1 - bounceOut(d)) * 4.6, h[1], s) + Math.sin(s * Math.PI) * .08;
    m.position.set(x, y, .2); m.rotation.z = -(x - c[0]) / RG - k;
  });
  {
    const q = dyn.load[0], d = lin(t, T.beton - .02, T.land1), s = S(clamp01(slump / .62)), k = ramp(t, T.kay - .05, T.kay + .5);
    q.visible = inC && d > 0 && t < T.suyun + .3;
    q.position.set(X1 + s * .25 + k * 1.75, lerp(lerp(7, 6 * RG * 2, d * d), 1.2, s) - k * .9, .2); q.rotation.z = -s * .2 - k * .95;
  }
  // köşeli taneler: suyla gelir, kenetlenir
  const arrive = lin(t, T.suyun - .25, T.suyun + .5), ae = 1 - (1 - arrive) ** 3;
  dyn.wave.visible = inC && arrive > 0 && t < T.taneler2; dyn.wave.position.set(X2 + (1 - ae) * 7 + ramp(t, T.koseli - .1, T.taneler2) * 7, .08, .3);
  dyn.blocks.forEach(b => {
    const lock = S(clamp01((t - (T.taneler2 + .12) - b.j * .07 - b.d * .05) / .42)), wob = (1 - lock) * Math.sin(t * 7 + b.d * 9) * .08;
    const spin = (1 - lock) * (ramp(t, T.koseli - .1, T.koseli + .35) * Math.PI / 2);
    b.m.visible = inC && arrive > 0;
    b.m.position.set(lerp(b.lo[0] + (1 - ae) * 7, b.f[0], lock), lerp(b.lo[1], b.f[1], lock), .2);
    b.m.rotation.set(0, (1 - lock) * b.ry + spin, lerp(b.rz + wob, b.fr, lock));
  });
  {
    const q = dyn.load[1], d = lin(t, T.land2 - .32, T.land2);
    q.visible = inC && d > 0; q.position.set(X2, lerp(7, 2.4, d * d), .2); q.rotation.z = 0;
  }
  // bilyeler: kule olmaz; küp şeker: olur
  const MB = X3 - .72, fall = t - T.devril;
  dyn.marbles.forEach((m, k) => {
    const wob = k ? Math.sin(t * 13 + k) * .035 * k * lin(t, T.kule - .1, T.devril) : 0, dst = [0, -.52, .58, -.92][k], u = clamp01((fall - (3 - k) * .05) / .46);
    m.visible = inC;
    const x = MB + wob + dst * (k ? u : 0), y = k ? lerp(.28 + k * .56, .28, u * u) + (u > 0 && u < 1 ? 0 : 0) + (u >= 1 ? Math.abs(Math.sin((fall - .5) * 9)) * .1 * Math.exp(-(fall - .5) * 5) : 0) : .28;
    m.position.set(x, y, .2); m.rotation.z = -dst * u * 3.2;
  });
  dyn.sugar.forEach((m, k) => {
    const t0 = T.kup - .05 + k * (T.olmasi - T.kup) / 4.4, u = lin(t, t0, t0 + .2);
    m.visible = inC && u > 0; m.position.set(X3 + .95, .23 + k * .46 + (1 - u) * .7, .2); m.scale.setScalar(Math.max(.05, backOut(u))); m.rotation.y = (k % 2 ? .22 : -.14);
  });
  // etiketler
  if (inC && t > T.cunku + .45 && t < T.suyun) { const u = backOut(lin(t, T.cunku + .45, T.cunku + .8)); dyn.lab1.visible = true; dyn.lab1.scale.setScalar(Math.max(.05, u)); dyn.lab1.position.set(X1 - 1.0, 3.22, .2); }
  if (inC && t > T.suyun + .35 && t < T.tipki) { const u = backOut(lin(t, T.suyun + .35, T.suyun + .7)); dyn.lab2.visible = true; dyn.lab2.scale.setScalar(Math.max(.05, u)); dyn.lab2.position.set(X2 - 1.0, 3.22, .2); }
  if (inC) focus = V(cam.position.x, 1.2, .2);
  const dist = cam.position.distanceTo(focus);
  return { captions: true, focus: dist, coc: inC ? 1.2 : 2.6, range: inC ? 6 : 3.5, sat: 1.16, lift: [.07, .065, .1], bloom: .5, vignette: .16, contrast: 1.08, tint: [1.02, 1.0, .98], blur: cp.moving > .15 ? 6 : 0 };
}

export function overlay(g, t, ctx) {
  kapakYazisi(g, t, ctx.W, ctx.H, { ust: 'çölün ortasında', dev: 'dubai', alt: 'neden kum alıyor?', until: T.hookEnd - .25, fade: .25 });
}
