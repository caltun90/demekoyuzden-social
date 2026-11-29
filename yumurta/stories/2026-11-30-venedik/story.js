// Venedik suyun üstünde nasıl duruyor? (12:00 Short, 30 Kasım 2026). Yeni görünümün ilk videosu (Cem 29 Kasım 2026'da onayladı).
// Fark: (1) konuya özel dünya: kanal, köprü, kubbe, gondol; (2) kesit sahnesi: suyun altındaki kazık ormanı görünür;
// (3) kapakta tek kelime dev, hepsi küçük harf (lib/kapak.js). Kapak yazısı aşağıda (y .55), kanca altyazısı onun üstünde (.465).
// Set: kesit düzlemi z = 0. Üstte gün ışığında kanal (x -3..3) ve iki yanda binalar; y < 0 altında su, çamur, kil ve kazıklar.
import * as THREE from 'three';
import { stoneTex, woodTex, wallTex, painted, flat, rng } from '/engine/src/paint.js';
import { Toon, PLUM, blinkAt } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { voussoirArch, spandrel } from '/engine/src/props.js';
import { kapakFontlari, kapakYazisi } from '/lib/kapak.js';
import { groupWords, drawCaption } from '/engine/src/captions.js';

export const NAME = '2026-11-30-venedik';
export const FPS = 30;
export let DUR = 38;
export const CUES = [];

const S = smoother;
const ramp = (t, a, b) => S((t - a) / (b - a));
const V = (...a) => new THREE.Vector3(...a);
const HDR = (r, g, b) => new THREE.Color().setRGB(r, g, b);
const backOut = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2;
let W, cast = {}, dyn = {};

function wordTimes(words) {
  const norm = s => s.toLocaleLowerCase('tr-TR').replace(/[^\p{L}\p{N}]/gu, '');
  return (w, n = 1) => { let k = 0; for (const x of words) if (norm(x.word) === norm(w) && ++k === n) return x.start; throw new Error('word not found: ' + w); };
}
function shadows(g) {
  g.traverse(o => {
    if (!o.isMesh || o.isInstancedMesh) return;
    if (o.material.isMeshLambertMaterial) o.receiveShadow = true;
    if (/Box|Cylinder|Extrude|Lathe|Sphere/.test(o.geometry.type) && !o.userData.noShadow) o.castShadow = true;
  });
}
function canvasTex(w, h, draw, rep) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); }
  return t;
}
function card(scene, w, h, draw, { pw = 512, hdr = null } = {}) {
  const t = canvasTex(pw, Math.round(pw * h / w), draw);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, depthTest: false, color: hdr || 0xffffff }));
  m.layers.set(1); m.renderOrder = 30; m.visible = false; scene.add(m); return m;
}
function roundCard(c, w, h) {
  c.fillStyle = '#fffaf0'; c.strokeStyle = PLUM; c.lineWidth = w * .03;
  c.beginPath(); c.roundRect(w * .03, h * .03, w * .94, h * .94, w * .08); c.fill(); c.stroke();
}

// ---------------------------------------------------------------- dokular
const waterTex = rep => canvasTex(512, 512, (c, w, h) => {
  const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#2f9ab0'); gr.addColorStop(1, '#2a86a4'); c.fillStyle = gr; c.fillRect(0, 0, w, h);
  const R = rng(5); c.lineCap = 'round';
  for (let i = 0; i < 260; i++) {
    const x = R() * w, y = R() * h, l = 10 + R() * 34;
    c.strokeStyle = R() < .6 ? 'rgba(210,245,250,.55)' : 'rgba(20,70,100,.35)'; c.lineWidth = 2 + R() * 3;
    c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + l / 2, y - 3, x + l, y); c.stroke();
  }
}, rep);
const skyTex = () => canvasTex(64, 512, (c, w, h) => {
  const gr = c.createLinearGradient(0, 0, 0, h);
  gr.addColorStop(0, '#2f6fd0'); gr.addColorStop(.45, '#6fb2ee'); gr.addColorStop(.8, '#bfe0f4'); gr.addColorStop(1, '#ffe3b0'); c.fillStyle = gr; c.fillRect(0, 0, w, h);
});
const mudTex = rep => canvasTex(512, 512, (c, w, h) => {
  c.fillStyle = '#5e4030'; c.fillRect(0, 0, w, h); const R = rng(11);
  for (let i = 0; i < 500; i++) { c.fillStyle = R() < .5 ? 'rgba(60,38,26,.35)' : 'rgba(140,100,70,.3)'; c.beginPath(); c.ellipse(R() * w, R() * h, 4 + R() * 18, 2 + R() * 7, R() * 3, 0, 6.29); c.fill(); }
  for (let i = 0; i < 90; i++) { c.fillStyle = R() < .5 ? '#9a8a78' : '#4a3a30'; c.beginPath(); c.arc(R() * w, R() * h, 1.5 + R() * 3, 0, 6.29); c.fill(); }
  c.strokeStyle = 'rgba(40,24,16,.35)'; c.lineWidth = 3; for (let y = 40; y < h; y += 70 + R() * 30) { c.beginPath(); c.moveTo(0, y); for (let x = 0; x <= w; x += 32) c.lineTo(x, y + Math.sin(x * .03 + y) * 6); c.stroke(); }
}, rep);
const clayTex = rep => canvasTex(512, 256, (c, w, h) => {
  c.fillStyle = '#8a8278'; c.fillRect(0, 0, w, h); const R = rng(17);
  for (let i = 0; i < 300; i++) { c.fillStyle = R() < .5 ? 'rgba(90,84,80,.35)' : 'rgba(180,170,150,.3)'; c.beginPath(); c.ellipse(R() * w, R() * h, 6 + R() * 22, 2 + R() * 6, 0, 0, 6.29); c.fill(); }
}, rep);
const poleTex = (a, b) => canvasTex(64, 256, (c, w, h) => {
  c.fillStyle = b; c.fillRect(0, 0, w, h); c.fillStyle = a;
  for (let y = -h; y < h * 2; y += 64) { c.beginPath(); c.moveTo(0, y); c.lineTo(w, y - 40); c.lineTo(w, y - 8); c.lineTo(0, y + 32); c.closePath(); c.fill(); }
});

// ---------------------------------------------------------------- dünya
const CANAL = 1.9, CUT = 0, BED = -2.4, LAND = -.6, CLAY = -7;
const PAL = ['#e9a66b', '#d8735a', '#f0d39a', '#e7b3a3', '#c9573f', '#f2e2c4', '#e8c07a'];
function building(g, { x0, x1, z0, z1, h, col, seed, frontFacade = true }) {
  const wd = x1 - x0, dp = z0 - z1, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
  const root = g; g = new THREE.Group(); root.add(g);
  const tex = wallTex({ base: col, frame: '#3e4a3a', glass: '#7fa8c8', w: 768, h: 512, cols: 3, rows: [0, 1], seed, rep: [Math.max(1, Math.round(dp / 6)), Math.max(1, Math.round((h - LAND) / 5.5))] });
  const m = new THREE.Mesh(new THREE.BoxGeometry(wd, h - LAND, dp), painted(tex)); m.position.set(cx, (h + LAND) / 2, cz); g.add(m);
  // Istria taşı taban (su hizasında beyaz bant) ve yosunlu su çizgisi
  const base = new THREE.Mesh(new THREE.BoxGeometry(wd + .12, 1.0, dp + .12), flat('#ece6da')); base.position.set(cx, LAND + .5, cz); g.add(base);
  const alg = new THREE.Mesh(new THREE.BoxGeometry(wd + .14, .28, dp + .14), flat('#4f6a4a')); alg.position.set(cx, .08, cz); g.add(alg);
  const cor = new THREE.Mesh(new THREE.BoxGeometry(wd + .3, .25, dp + .3), flat('#f4efe4')); cor.position.set(cx, h + .12, cz); g.add(cor);
  // Venedik bacası: ters koni
  const R = rng(seed * 7);
  for (let k = 0; k < 2; k++) if (R() < .7) {
    const px = x0 + .6 + R() * (wd - 1.2), pz = z1 + .8 + R() * (dp - 1.6);
    const st = new THREE.Mesh(new THREE.CylinderGeometry(.18, .2, 1.3, 10), flat('#c96a4a')); st.position.set(px, h + .9, pz); g.add(st);
    const fun = new THREE.Mesh(new THREE.CylinderGeometry(.45, .2, .6, 12), flat('#d87a56')); fun.position.set(px, h + 1.8, pz); g.add(fun);
  }
  return g;
}
function gondola(scene) {
  const g = new THREE.Group();
  const sh = new THREE.Shape(); sh.moveTo(-5.3, 1.0); sh.quadraticCurveTo(0, .1, 5.0, .8); sh.lineTo(4.6, .55); sh.quadraticCurveTo(0, -.4, -4.9, .55); sh.closePath();
  const hull = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 1.35, bevelEnabled: true, bevelThickness: .05, bevelSize: .05, bevelSegments: 1, curveSegments: 24 }), flat('#1e1b26'));
  hull.position.z = -.675; g.add(hull);
  const seat = new THREE.Mesh(new THREE.BoxGeometry(1.1, .22, 1.0), flat('#b8323a')); seat.position.set(-.4, .42, 0); g.add(seat);
  const gold = new THREE.Mesh(new THREE.BoxGeometry(1.15, .06, 1.05), flat('#e0b050')); gold.position.set(-.4, .55, 0); g.add(gold);
  const fs = new THREE.Shape(); fs.moveTo(0, 0); fs.lineTo(.12, 0); fs.lineTo(.16, .7); for (let k = 0; k < 6; k++) { fs.lineTo(.42, .64 - k * .1); fs.lineTo(.42, .6 - k * .1); fs.lineTo(.16, .62 - k * .1); }
  fs.lineTo(.2, .95); fs.quadraticCurveTo(.05, 1.05, -.06, .9); fs.closePath();
  const ferro = new THREE.Mesh(new THREE.ExtrudeGeometry(fs, { depth: .05, bevelEnabled: false }), flat('#d8dce6')); ferro.position.set(-5.4, .85, -.025); ferro.scale.set(-1, 1, 1); g.add(ferro);
  g.rotation.y = -Math.PI / 2; scene.add(g); return g;
}
function buildWorld(scene) {
  const g = new THREE.Group(); scene.add(g);
  const sky = new THREE.Mesh(new THREE.PlaneGeometry(400, 120), new THREE.MeshBasicMaterial({ map: skyTex(), depthWrite: false }));
  sky.position.set(0, 50, -170); g.add(sky);
  // kanal suyu (üst yüzey) ve uzaktaki lagün
  const water = new THREE.Mesh(new THREE.PlaneGeometry(CANAL * 2, 120), painted(waterTex([1.5, 24]))); water.rotation.x = -Math.PI / 2; water.position.set(0, 0, -60); g.add(water);
  const lag = new THREE.Mesh(new THREE.PlaneGeometry(260, 80), painted(waterTex([30, 10]))); lag.rotation.x = -Math.PI / 2; lag.position.set(0, -.02, -150); g.add(lag);
  // iki yanda binalar (kesitten geriye)
  const R = rng(3);
  for (const side of [-1, 1]) {
    let z = CUT - .03, i = side < 0 ? 0 : 3;
    while (z > -118) {
      const dp = 5 + R() * 4, h = 9 + R() * 8;
      const x0 = side < 0 ? -CANAL - 9 : CANAL, x1 = side < 0 ? -CANAL : CANAL + 9;
      const b = building(g, { x0, x1, z0: z, z1: z - dp, h, col: PAL[i++ % PAL.length], seed: 10 + i });
      if (side < 0 && !dyn.frontLeft) dyn.frontLeft = b;
      z -= dp + (R() < .25 ? 1.2 : 0);
    }
  }
  // su kapısı ve iskele (sağ binada, komşunun durduğu yer)
  const land = new THREE.Mesh(new THREE.BoxGeometry(.9, .4, 2.2), painted(stoneTex({ base: '#e6dfd2', seam: '#9a8f80', bw: 96, bh: 96 }))); land.position.set(CANAL - .45, .1, -4.2); g.add(land);
  const door = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 2.4), flat('#3a2a2a')); door.position.set(CANAL + .07, 1.5, -4.2); door.rotation.y = -Math.PI / 2; g.add(door);
  const darch = new THREE.Mesh(new THREE.CircleGeometry(.7, 20, 0, Math.PI), flat('#3a2a2a')); darch.position.set(CANAL + .07, 2.7, -4.2); darch.rotation.y = -Math.PI / 2; g.add(darch);
  // bağlama direkleri (briccole): çizgili
  const pt = [poleTex('#c8323a', '#f4efe4'), poleTex('#2b4f9a', '#f4efe4')];
  for (const [x, z, k] of [[-1, -9, 0], [1, -12, 1], [-1, -17, 1], [1, -21, 0], [-1, -38, 0], [1, -44, 1]].map(([s, z, k]) => [s * (CANAL - .3), z, k])) {
    const p = new THREE.Mesh(new THREE.CylinderGeometry(.1, .11, 4.2, 10), painted(pt[k])); p.position.set(x, .9, z); g.add(p);
    const cap = new THREE.Mesh(new THREE.SphereGeometry(.13, 10, 8), flat(k ? '#2b4f9a' : '#c8323a')); cap.position.set(x, 3.05, z); g.add(cap);
  }
  // taş köprü
  const br = new THREE.Group(); br.position.set(0, .15, -30); g.add(br);
  const ar = voussoirArch({ span: CANAL * 2 - .2, rise: 2.0, thick: .6, depth: 3, n: 15, colors: ['#efe6d6', '#d6c9b2'] }); br.add(ar);
  const smat = painted(stoneTex({ base: '#ece2cf', seam: '#a8987e', bw: 128, bh: 64, rep: [3, 1] }));
  for (const s of [-1, 1]) { const sp = spandrel({ width: CANAL * 2 + .6, height: 3.0, span: CANAL * 2 - .2, rise: 2.0, thick: .6, mat: smat }); sp.position.z = s * 1.5; if (s < 0) sp.rotation.y = Math.PI; br.add(sp); }
  const deck = new THREE.Mesh(new THREE.BoxGeometry(CANAL * 2 + .8, .3, 3.2), flat('#f4ecdc')); deck.position.y = 3.1; br.add(deck);
  for (let k = 0; k < 13; k++) for (const s of [-1, 1]) { const b = new THREE.Mesh(new THREE.CylinderGeometry(.06, .08, .7, 8), flat('#f4ecdc')); b.position.set(-CANAL + .1 + k * (CANAL * 2 - .2) / 12, 3.6, s * 1.45); br.add(b); }
  for (const s of [-1, 1]) { const r = new THREE.Mesh(new THREE.BoxGeometry(CANAL * 2 + .6, .12, .2), flat('#f4ecdc')); r.position.set(0, 4.0, s * 1.45); br.add(r); }
  // kanalın ucunda kubbeli kilise (lagünün karşı kıyısı)
  const ch = new THREE.Group(); ch.position.set(1.5, 0, -150); g.add(ch);
  const wallM = flat('#f6f3ee');
  const drum = new THREE.Mesh(new THREE.CylinderGeometry(9, 10, 14, 8), wallM); drum.position.y = 7; ch.add(drum);
  const drum2 = new THREE.Mesh(new THREE.CylinderGeometry(7, 7.4, 5, 24), wallM); drum2.position.y = 16.5; ch.add(drum2);
  const dome = new THREE.Mesh(new THREE.SphereGeometry(7.2, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), flat('#e4e9f0')); dome.position.y = 19; dome.scale.y = 1.25; ch.add(dome);
  const lant = new THREE.Mesh(new THREE.CylinderGeometry(1.2, 1.4, 3, 12), wallM); lant.position.y = 29.5; ch.add(lant);
  const ld = new THREE.Mesh(new THREE.SphereGeometry(1.3, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2), flat('#c9d2de')); ld.position.y = 31; ch.add(ld);
  for (const s of [-1, 1]) { const tw = new THREE.Mesh(new THREE.CylinderGeometry(1.4, 1.6, 22, 12), wallM); tw.position.set(s * 14, 11, -6); ch.add(tw); const tc = new THREE.Mesh(new THREE.ConeGeometry(1.8, 4, 12), flat('#c9d2de')); tc.position.set(s * 14, 24, -6); ch.add(tc); }
  const steps = new THREE.Mesh(new THREE.BoxGeometry(24, 1.2, 6), wallM); steps.position.set(0, .6, 9); ch.add(steps);
  dyn.church = ch;

  // ---------------- kesit: suyun altı (z = 0 düzlemi kesik yüz)
  const U = new THREE.Group(); g.add(U); dyn.under = U;
  const mud = (x0, x1, top) => { const m = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, top - CLAY, 40), painted(mudTex([(x1 - x0) / 4, (top - CLAY) / 4]))); m.position.set((x0 + x1) / 2, (top + CLAY) / 2, CUT - 20); U.add(m); return m; };
  mud(-22, -CANAL, LAND); mud(-CANAL, CANAL, BED); mud(CANAL, 22, LAND);
  const clay = new THREE.Mesh(new THREE.BoxGeometry(44, 3, 40), painted(clayTex([6, 1]))); clay.position.set(0, CLAY - 1.5, CUT - 20); U.add(clay);
  // kanal suyu: kesik yüzde yarı saydam mavi, içinde iki balık
  const wf = canvasTex(256, 128, (c, w, h) => {
    const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, 'rgba(70,175,205,.78)'); gr.addColorStop(1, 'rgba(25,80,120,.9)'); c.fillStyle = gr; c.fillRect(0, 0, w, h);
    c.strokeStyle = 'rgba(220,250,255,.9)'; c.lineWidth = 4; c.beginPath(); c.moveTo(0, 2); c.lineTo(w, 2); c.stroke();
    for (const [x, y, s] of [[70, 70, 1], [180, 95, -1]]) { c.fillStyle = 'rgba(240,170,60,.9)'; c.beginPath(); c.ellipse(x, y, 13, 6, 0, 0, 6.29); c.fill(); c.beginPath(); c.moveTo(x - s * 12, y); c.lineTo(x - s * 22, y - 7); c.lineTo(x - s * 22, y + 7); c.closePath(); c.fill(); }
    c.fillStyle = 'rgba(230,250,255,.55)'; for (let k = 0; k < 10; k++) { c.beginPath(); c.arc(20 + k * 23, 20 + (k * 37) % 90, 2 + k % 3, 0, 6.29); c.fill(); }
  });
  const wface = new THREE.Mesh(new THREE.PlaneGeometry(CANAL * 2, -BED), new THREE.MeshBasicMaterial({ map: wf, transparent: true, depthWrite: false }));
  wface.position.set(0, BED / 2, CUT + .01); wface.renderOrder = 5; U.add(wface);
  // kanal duvarları (suyun altında, taş)
  for (const s of [-1, 1]) { const wl = new THREE.Mesh(new THREE.BoxGeometry(.4, -BED + .2, 40), painted(stoneTex({ base: '#b8a890', seam: '#6a5a4a', bw: 96, bh: 48, rep: [6, 1] }))); wl.position.set(s * (CANAL + .2), BED / 2, CUT - 20); U.add(wl); }
  // kazıklar: binaların altında, kesik yüzde yarısı görünen ağaç gövdeleri (meşe, karaçam)
  const wt = woodTex({ base: '#c89052', plank: 32, vertical: true, rep: [1, 3] });
  dyn.piles = { L: [], R: [] };
  for (const [side, xs] of [['L', [-21, -CANAL - .5]], ['R', [CANAL + .5, 21]]]) {
    for (let x = xs[0]; x <= xs[1]; x += .52) {
      const len = LAND - .3 - (CLAY - .5) + (Math.sin(x * 3.1) * .15);
      const geo = new THREE.CylinderGeometry(.15, .12, len, 12); geo.translate(0, -len / 2, 0);
      const p = new THREE.Mesh(geo, painted(wt));
      p.position.set(x, LAND - .3, CUT); U.add(p); dyn.piles[side].push(p);
      const tip = new THREE.Mesh(new THREE.ConeGeometry(.12, .3, 12), painted(wt)); tip.rotation.x = Math.PI; tip.position.y = -len - .15; p.add(tip);
    }
    // kazıkların üstünde ahşap platform (zatterone)
    const pl = new THREE.Mesh(new THREE.BoxGeometry(xs[1] - xs[0] + .6, .3, 40), painted(woodTex({ base: '#8a5a32', plank: 48, rep: [6, 1] })));
    pl.position.set((xs[0] + xs[1]) / 2, LAND - .15, CUT - 20 + .06); U.add(pl);
  }
  // ışık
  const L = new THREE.Group();
  L.add(new THREE.HemisphereLight('#bcd6ff', '#8a7060', 1.9));
  const sun = new THREE.DirectionalLight('#ffd9a0', 3.2); sun.position.set(-14, 22, 16); sun.target.position.set(0, 0, -6); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -16, right: 16, top: 18, bottom: -10, near: 1, far: 70 }); sun.shadow.bias = -.0006; sun.shadow.radius = 3; L.add(sun); L.add(sun.target);
  dyn.sunDir = V(14, -22, -16).normalize();
  scene.add(L);
  shadows(g);
  wface.castShadow = false;
}

export const LOOK = {
  gond: { hat: 'hasir', hatColor: '#ecca72', ribbon: '#b8323a', cloth: '#f6f2ea', pattern: 'hstripes', stripe: '#23336e', height: 1.72, headW: 270, headH: 252 },
  komsu: { hair: '#2a2024', mustache: '#2a1c18', cloth: '#3a7ab8', buttons: '#e0b050', collar: true, height: 1.74, headW: 284, headH: 262 },
};
const GOND_Z = -1.0, GOND_X = -.15;

function cameraPath() {
  const t = W, WIDE = { pos: [.2, .9, 12.0], look: [.2, -.5, 0], fov: 60 };
  const keys = [
    { t: 0, ...WIDE, creep: .22, drift: .02 },
    { t: t('Bakın,') + .25, dur: .3, move: 'whip', pos: [1.25, 1.5, 3.0], look: [-.3, 1.0, -1.8], fov: 46, creep: .3, drift: .03 },
    { t: t('Taş') + .15, dur: .3, move: 'whip', pos: [-5.6, 2.2, 19], look: [-5.6, -.8, 0], fov: 50, creep: .25, drift: .03 },
    { t: t('ustalar') + .1, dur: .8, pos: [-5.4, -1.6, 12.5], look: [-5.4, -3.0, 0], fov: 50, creep: .28, drift: .03 },
    { t: t('Tek') + .15, dur: .3, move: 'whip', pos: [1.2, 2.6, -60], look: [1.5, 14, -150], fov: 40, creep: .3, drift: .02 },
    { t: t('Komşu') + .05, dur: .3, move: 'whip', pos: [-1.5, 1.6, 3.4], look: [.9, 1.2, -3.4], fov: 46, creep: .3, drift: .04 },
    { t: t('Ama') + .15, dur: .3, move: 'whip', ...WIDE, creep: .25 },
    { t: t('Bakın,', 2) + .25, dur: .3, move: 'whip', pos: [5.6, -3.2, 6.2], look: [5.9, -3.9, 0], fov: 46, creep: .3, drift: .03 },
    { t: t('mantar') - .1, dur: 1.2, pos: [6.0, -3.7, 5.8], look: [6.4, -4.4, 0], fov: 46, creep: .2 },
    { t: t('Çamurun') + .1, dur: 1.0, pos: [5.6, -5.0, 5.6], look: [5.9, -5.9, 0], fov: 46, creep: .3 },
    { t: t('Yani') + .25, dur: .4, move: 'whip', pos: [-.4, 1.6, 16.5], look: [-.4, .4, 0], fov: 52, creep: .2, drift: .04 },
  ];
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(t('batar.') + .03, .4); cp.kick(t('çaktı.') + .03, .5);
  return cp;
}

export async function setup(ctx) {
  W = wordTimes(ctx.words); dyn.groups = groupWords(ctx.words); dyn.hookEnd = W('Bakın,') - .08;
  DUR = Math.ceil((ctx.words[ctx.words.length - 1].end + .7) * FPS) / FPS;
  const { scene } = ctx;
  scene.background = new THREE.Color('#bfe0f4');
  scene.fog = new THREE.Fog('#cfe6f4', 60, 190);
  await kapakFontlari();
  buildWorld(scene);
  dyn.gondola = gondola(scene); dyn.gondola.position.set(GOND_X, -.28, GOND_Z - 4.2);
  dyn.oar = new THREE.Mesh(new THREE.CylinderGeometry(.035, .035, 3.6, 8), flat('#b8864a')); scene.add(dyn.oar);
  dyn.blade = new THREE.Mesh(new THREE.BoxGeometry(.05, .7, .16), flat('#b8864a')); scene.add(dyn.blade);
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  dyn.milyon = card(scene, 6, 3.2, (c, w, h) => {
    roundCard(c, w, h); c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillStyle = '#c8323a'; c.font = `800 ${h * .3}px Kapak, sans-serif`; c.fillText('1.000.000+', w / 2, h * .44);
    c.fillStyle = PLUM; c.font = `600 ${h * .16}px Kapak, sans-serif`; c.fillText('ağaç kazığı', w / 2, h * .74);
  }, { pw: 900 });
  dyn.o2 = card(scene, 1.5, 1.5, (c, w, h) => {
    c.fillStyle = 'rgba(220,245,255,.95)'; c.strokeStyle = PLUM; c.lineWidth = w * .04; c.beginPath(); c.arc(w / 2, h / 2, w * .44, 0, 6.29); c.fill(); c.stroke();
    c.fillStyle = '#2b5fa8'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = `800 ${w * .34}px Kapak, sans-serif`; c.fillText('O₂', w / 2, h / 2);
    c.strokeStyle = '#d83a3a'; c.lineWidth = w * .07; c.lineCap = 'round'; c.beginPath(); c.moveTo(w * .2, h * .8); c.lineTo(w * .8, h * .2); c.stroke();
  });
  dyn.mikrop = card(scene, 2.2, 1.3, (c, w, h) => {
    roundCard(c, w, h);
    const blob = (x, y, r, col, sad) => {
      c.fillStyle = col; c.strokeStyle = PLUM; c.lineWidth = r * .12; c.beginPath();
      for (let k = 0; k <= 24; k++) { const a = k / 24 * 6.283, rr = r * (1 + .12 * Math.sin(a * 5)); k ? c.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr) : c.moveTo(x + rr, y); }
      c.closePath(); c.fill(); c.stroke();
      c.fillStyle = PLUM; for (const s of [-1, 1]) { c.beginPath(); c.arc(x + s * r * .32, y - r * .1, r * .11, 0, 6.29); c.fill(); }
      c.lineWidth = r * .09; c.beginPath(); if (sad) c.arc(x, y + r * .45, r * .25, 3.6, 5.8); else c.arc(x, y + r * .15, r * .25, .3, 2.8); c.stroke();
    };
    dyn.drawMikrop = sad => { c.clearRect(0, 0, w, h); roundCard(c, w, h); blob(w * .27, h * .5, h * .22, '#7ccf6a', sad); blob(w * .52, h * .42, h * .17, '#f0c24a', sad); blob(w * .75, h * .54, h * .2, '#b98be0', sad); };
    dyn.drawMikrop(false);
  });
  dyn.vakum = card(scene, 1.9, 1.5, (c, w, h) => {
    roundCard(c, w, h);
    c.fillStyle = 'rgba(200,230,245,.75)'; c.strokeStyle = PLUM; c.lineWidth = w * .02;
    c.beginPath(); c.roundRect(w * .16, h * .16, w * .68, h * .62, w * .05); c.fill(); c.stroke();
    c.fillStyle = '#b8323a'; c.beginPath(); c.roundRect(w * .24, h * .34, w * .52, h * .24, h * .12); c.fill(); c.stroke();
    c.fillStyle = '#f2d9c0'; for (const [x, y] of [[.34, .42], [.47, .5], [.6, .4], [.68, .5]]) { c.beginPath(); c.arc(w * x, h * y, w * .018, 0, 6.29); c.fill(); }
    c.strokeStyle = 'rgba(255,255,255,.9)'; c.lineWidth = w * .012; for (const x of [.22, .3, .74]) { c.beginPath(); c.moveTo(w * x, h * .2); c.lineTo(w * (x + .04), h * .74); c.stroke(); }
    c.fillStyle = PLUM; c.font = `800 ${h * .12}px Kapak, sans-serif`; c.textAlign = 'center'; c.fillText('vakumlu', w / 2, h * .9);
  });
  dyn.cam = cameraPath();
  const cue = (t, type, extra = {}) => CUES.push({ t: +t.toFixed(3), type, ...extra });
  cue(W('Bakın,') + .05, 'whoosh'); cue(W('Taş') - .05, 'whoosh'); cue(W('Tek') - .05, 'whoosh'); cue(W('Komşu') - .1, 'whoosh');
  cue(W('çaktı.') + .03, 'boom'); cue(W('güldü:') - .1, 'laugh', { dur: 2 }); cue(W('Yani'), 'whoosh');
}

const TINT = [1, .99, .97];
const fit = (cam, ref) => Math.tan(cam.fov * Math.PI / 360) / Math.tan(ref * Math.PI / 360);   // kart ekranda hep aynı boyda kalsın (kamera yavaşça yakınlaşsa da)
export function frame(t, ctx) {
  const { cam } = ctx;
  const cp = dyn.cam.apply(cam, t);
  const A = (w, n) => W(w, n) - 2 / FPS;
  const bl = (seed, ...swaps) => blinkAt(t, seed, swaps, FPS);
  for (const c of Object.values(cast)) c.hide();
  for (const m of [dyn.milyon, dyn.o2, dyn.mikrop, dyn.vakum]) { m.visible = false; m.quaternion.copy(cam.quaternion); }
  // gondol hafifçe sallanır ve yavaşça ilerler
  const bob = Math.sin(t * 1.6) * .03, glide = -t * .05;
  dyn.gondola.position.set(GOND_X, -.28 + bob, GOND_Z - 4.2 + glide); dyn.gondola.rotation.z = Math.sin(t * 1.1) * .015;
  // sol binanın batması (3. satır) ve kazıkların çakılması (4. satır)
  const sink = ramp(t, A('Taş'), A('batar.') + .3) * (1 - ramp(t, A('ustalar'), A('ustalar') + .4));
  dyn.frontLeft.position.y = -1.0 * sink + (sink > .02 ? Math.sin(t * 9) * .02 * sink : 0); dyn.frontLeft.rotation.z = .045 * sink;
  const drop0 = A('milyonlarca') - .2, nL = dyn.piles.L.length;
  dyn.piles.L.forEach((p, i) => {
    const k = nL - 1 - i;                                   // kanala en yakın kazık önce çakılır
    const hidden = t > A('Taş') - .1 && t < drop0 + k * .04;
    p.visible = !hidden;
    const u = Math.min(1, Math.max(0, (t - drop0 - k * .04) / .3));
    p.scale.y = t > drop0 && t < drop0 + 3 ? Math.max(.02, u) : 1;
  });
  // gondolcu: kürek çeker, başta suya bakar (kapak), komşu gülünce bozulur
  const gz = GOND_Z + glide, gx = GOND_X + .1;
  cast.gond.show(); cast.gond.place(gx, .22 + bob, gz, cam, TINT); cast.gond.castFrom(dyn.sunDir, true);
  const row = Math.sin(t * 2.2);
  const insulted = t > A('güldü:') + .3 && t < A('Ama');
  const proud = t > A('Ama') - .1;
  cast.gond.draw({ expr: insulted ? 'angry' : proud ? 'smug' : t < A('Bakın,') + .3 ? 'surprised' : 'worried', look: insulted ? .7 : -.35, lookY: t < A('Komşu') ? .55 : 0,
    blink: bl(3, A('güldü:')), armR: [70 + row * 12, 70], armL: [60 + row * 12, 80], bob: -Math.abs(row) * 3, brow: insulted ? -.4 : 0, lit: -1, shade: '#d8e0f4', rim: { color: '#ffd9a0', a: .35 } });
  // kürek: gondolcunun ellerinden suya
  const hand = V(gx - .3, 1.3 + bob, gz - .1), wet = V(gx - 1.05 - row * .12, -.4, gz - .7 + row * .4);
  const dir = wet.clone().sub(hand), len = dir.length() + .35; dir.normalize();
  dyn.oar.scale.y = len / 3.6; dyn.oar.position.copy(hand).addScaledVector(dir, len / 2 - .35); dyn.oar.quaternion.setFromUnitVectors(V(0, 1, 0), dir);
  dyn.blade.position.copy(wet).add(V(0, .15, 0)); dyn.blade.quaternion.copy(dyn.oar.quaternion);
  // komşu: su kapısının iskelesinde güler
  if (t > A('Komşu') - .5 && t < A('Ama') + .2) {
    cast.komsu.show(); cast.komsu.place(CANAL - .45, .3, -4.2, cam, TINT); cast.komsu.castFrom(dyn.sunDir, true);
    const laugh = t > A('güldü:') - .05;
    cast.komsu.draw({ expr: laugh ? 'laugh' : 'smug', mouth: laugh ? .5 + .5 * Math.abs(Math.sin(t * 13)) : 0, laughMarks: laugh ? .9 : 0, look: -.7,
      blink: bl(5, A('güldü:')), armR: laugh ? [150, 20] : [18, 10], armL: laugh ? [100, 120] : [18, 10], bob: laugh ? -Math.abs(Math.sin(t * 13)) * 10 : 0, lit: -1, shade: '#d8e0f4', rim: { color: '#ffd9a0', a: .35 } });
  }
  // kartlar
  if (t > A('milyondan') - .15 && t < A('Komşu')) {
    const u = backOut(Math.min(1, (t - A('milyondan') + .15) / .45));
    dyn.milyon.visible = true; dyn.milyon.scale.setScalar(Math.max(.05, u) * .45 * fit(cam, 40));
    dyn.milyon.position.copy(cam.position).add(V(0, -2.35 * fit(cam, 40), -11).applyQuaternion(cam.quaternion));
  }
  if (t > A('mantar') - .1 && t < A('Tıpkı')) {
    const u = backOut(Math.min(1, (t - A('mantar') + .1) / .45)), sad = t > A('Çamurun') + .3;
    if (dyn.mikropSad !== sad) { dyn.mikropSad = sad; const cv = dyn.mikrop.material.map.image, c = cv.getContext('2d'); dyn.drawMikrop.call(null, sad); dyn.mikrop.material.map.needsUpdate = true; }
    dyn.mikrop.visible = true; dyn.mikrop.scale.setScalar(Math.max(.05, u) * .62 * fit(cam, 46));
    dyn.mikrop.position.copy(cam.position).add(V(0, -.1 * fit(cam, 46), -4.2).applyQuaternion(cam.quaternion));
  }
  if (t > A('Tıpkı') - .1 && t < A('Yani')) {
    const u = backOut(Math.min(1, (t - A('Tıpkı') + .1) / .45));
    dyn.vakum.visible = true; dyn.vakum.scale.setScalar(Math.max(.05, u) * .6 * fit(cam, 46));
    dyn.vakum.position.copy(cam.position).add(V(0, -.05 * fit(cam, 46), -4.2).applyQuaternion(cam.quaternion));
  }
  if (t > A('oksijene') - .1 && t < A('Tıpkı')) {
    const u = backOut(Math.min(1, (t - A('oksijene') + .1) / .45));
    dyn.o2.visible = true; dyn.o2.scale.setScalar(Math.max(.05, u) * .55 * fit(cam, 46));
    dyn.o2.position.copy(cam.position).add(V(0, .75 * fit(cam, 46), -4.2).applyQuaternion(cam.quaternion));
  }
  const under = cam.position.y < -.5;
  return { captions: t > dyn.hookEnd, focus: under ? 5.5 : 4.5, coc: under ? 2 : 3, range: 3, sat: 1.32, lift: [.07, .065, .1], bloom: .55, vignette: .16, contrast: 1.08, tint: [1.02, 1.0, .98], blur: cp.moving > .15 ? 6 : 0 };
}

export function overlay(g, t, ctx) {
  kapakYazisi(g, t, ctx.W, ctx.H, { dev: 'venedik', alt: 'suyun üstünde nasıl duruyor?', y: .55, until: dyn.hookEnd - .3, fade: .3 });
  if (t <= dyn.hookEnd) drawCaption(g, dyn.groups, t, ctx.W, ctx.H, { y: .465 });      // kanca altyazısı kapak yazısının üstünde
}
