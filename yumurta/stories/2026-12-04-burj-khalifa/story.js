// Burj Khalifa'nın tepesi neden boş? (12:00 Short, 4 Aralık 2026). Yeni görünüm + viral iskelet v1.
// Dünya: Dubai'de gün ışığında, kademe kademe incelen kule. Kulenin ön yarısı yok: KESİT düzlemi z = 0, katlar bebek evi gibi
// açık (odalar, eşyalar, ortada asansör kuyusu ve ışıklı kabin). Kule oranları gerçeğe göre: son kat 42 m, üstünde 17,5 m'lik
// içi boş çelik iğne (yüksekliğin yüzde 29'u). İkinci küçük set (x = 300): duvarda boy cetveli, parmak ucunda yükselme benzetmesi.
import * as THREE from 'three';
import { woodTex, painted, flat, rng, shade } from '/engine/src/paint.js';
import { Toon, PLUM, blinkAt, flap } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { kapakFontlari, kapakYazisi } from '/lib/kapak.js';
import { Parcaciklar } from '/engine/src/parcacik.js';

export const NAME = '2026-12-04-burj-khalifa';
export const FPS = 30;
export let DUR = 51;
export const CUES = [];

const S = smoother;
const ramp = (t, a, b) => S((t - a) / (b - a));
const lerp = (a, b, u) => a + (b - a) * u;
const clamp01 = x => Math.min(1, Math.max(0, x));
const V = (...a) => new THREE.Vector3(...a);
const backOut = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2;
const pop = (t, t0, d = .35) => backOut(clamp01((t - t0) / d));
let W, PF, T = {}, cast = {}, dyn = {};

function wordTimes(words) {
  const norm = s => s.toLocaleLowerCase('tr-TR').replace(/[^\p{L}\p{N}]/gu, '');
  return (w, n = 1) => { let k = 0; for (const x of words) if (norm(x.word) === norm(w) && ++k === n) return x.start; throw new Error('word not found: ' + w); };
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
function card(scene, w, h, draw, { pw = 512 } = {}) {
  const t = canvasTex(pw, Math.round(pw * h / w), draw);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, depthTest: false }));
  m.layers.set(1); m.renderOrder = 30; m.visible = false; scene.add(m); return m;
}
function roundCard(c, w, h, bg = '#fffaf0') {
  c.fillStyle = bg; c.strokeStyle = PLUM; c.lineWidth = Math.min(w, h) * .05;
  c.beginPath(); c.roundRect(w * .03, h * .05, w * .94, h * .9, Math.min(w, h) * .22); c.fill(); c.stroke();
}
const label = (scene, text, w, h, bg) => card(scene, w, h, (c, cw, ch) => {
  roundCard(c, cw, ch, bg); c.fillStyle = PLUM; c.font = `800 ${ch * .5}px Kapak, sans-serif`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(text, cw / 2, ch * .54, cw * .84);
}, { pw: 640 });
const box = (g, w, h, d, mat, x, y, z) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); g.add(m); return m; };
const basic = (color, o = {}) => new THREE.MeshBasicMaterial({ color, ...o });
const hdr = (r, g, b) => new THREE.MeshBasicMaterial({ color: new THREE.Color().setRGB(r, g, b) });
function link(m, a, b) { const d = b.clone().sub(a), len = d.length(); m.visible = len > .02; if (!m.visible) return; m.scale.y = len; m.position.copy(a).addScaledVector(d, .5); m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); }
const rod = (g, a, b, r, mat) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 1, 8), mat); link(m, V(...a), V(...b)); g.add(m); return m; };

// ---------------------------------------------------------------- ölçüler
const N = 14, FH = 3, TOPY = N * FH, NH = 17.5, D = 3, SH = 1.15, CH = 2.7;
const HL = [6.4, 6.4, 6.4, 5.6, 5.6, 5.6, 4.6, 4.6, 4.6, 3.8, 3.8, 3.0, 3.0, 2.3];
const HR = [6.4, 6.4, 5.8, 5.8, 5.8, 4.9, 4.9, 4.9, 4.0, 4.0, 3.2, 3.2, 2.5, 2.3];
const FA = 9, FB = 12, YA = FA * FH, YB = FB * FH, YT = (N - 1) * FH;       // durak katları: seyir terası, üst kat, son kat
const NR0 = .75, NR1 = .1, nr = y => lerp(NR0, NR1, clamp01((y - TOPY) / NH));   // iğnenin yarıçapı
const CX = 300;                                                              // boy cetveli seti

// ---------------------------------------------------------------- dokular
const skyTex = () => canvasTex(1024, 512, (c, w, h) => {
  const gr = c.createLinearGradient(0, 0, 0, h);
  gr.addColorStop(0, '#2f7fe0'); gr.addColorStop(.28, '#6aaef0'); gr.addColorStop(.46, '#bfe0f6'); gr.addColorStop(.52, '#f4ead0'); gr.addColorStop(1, '#e2c998'); c.fillStyle = gr; c.fillRect(0, 0, w, h);
  const R = rng(9);
  for (let i = 0; i < 12; i++) {
    const x = R() * w, y = h * (.3 + R() * .14), s = 20 + R() * 26;
    c.fillStyle = 'rgba(255,255,255,.85)';
    for (let k = 0; k < 5; k++) { c.beginPath(); c.ellipse(x + (k - 2) * s * .55, y + (k % 2) * s * .14, s * (.5 + R() * .25), s * .24, 0, 0, 6.29); c.fill(); }
  }
});
const glassTex = rep => canvasTex(256, 128, (c, w, h) => {
  const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#a9d6f0'); gr.addColorStop(1, '#6fa8d0'); c.fillStyle = gr; c.fillRect(0, 0, w, h);
  c.fillStyle = 'rgba(240,250,255,.55)'; c.fillRect(0, 0, w, 10); c.fillStyle = 'rgba(30,60,100,.35)'; c.fillRect(0, h - 8, w, 8);
  c.strokeStyle = 'rgba(30,60,100,.4)'; c.lineWidth = 3; for (let x = 0; x < w; x += 32) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, h); c.stroke(); }
}, rep);
const winTex = () => canvasTex(128, 256, (c, w, h) => {
  c.fillStyle = '#ffffff'; c.fillRect(0, 0, w, h);
  for (let y = 8; y < h; y += 20) for (let x = 8; x < w; x += 20) { c.fillStyle = (x * 3 + y * 7) % 5 ? '#6f9cc4' : '#f6e2a0'; c.fillRect(x, y, 12, 13); }
}, [1, 1]);
const steelTex = () => canvasTex(256, 1024, (c, w, h) => {
  c.fillStyle = '#e3e9f2'; c.fillRect(0, 0, w, h);
  for (let y = 0; y < h; y += 58) { c.fillStyle = '#a3afc4'; c.fillRect(0, y, w, 5); c.fillStyle = '#f4f7fb'; c.fillRect(0, y + 5, w, 3); c.fillStyle = '#8f9bb3'; for (let x = 10; x < w; x += 26) { c.beginPath(); c.arc(x, y + 16, 3.2, 0, 6.29); c.fill(); } }
});
// oda arka duvarı: duvar kâğıdı, alt kuşak, gökyüzü görünen pencereler, bazı odalarda minik sakinler
function roomWall(w, col, seed, people) {
  const P = 72;
  return canvasTex(Math.max(32, Math.round(w * P)), Math.round(CH * P), (c, cw, ch) => {
    const R = rng(seed);
    c.fillStyle = col; c.fillRect(0, 0, cw, ch);
    c.strokeStyle = shade(col, .93); c.lineWidth = 3; for (let x = 8; x < cw; x += 22) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, ch); c.stroke(); }
    c.fillStyle = shade(col, .8); c.fillRect(0, ch * .72, cw, ch * .28); c.fillStyle = '#fbf6ea'; c.fillRect(0, ch * .7, cw, 5);
    const n = Math.max(1, Math.round(w / 2.3)), ww = Math.min(1.15, w * .5) * P, wh = 1.2 * P;
    for (let k = 0; k < n; k++) {
      const x = cw * (k + .5) / n - ww / 2, y = ch * .16;
      c.fillStyle = '#fbf6ea'; c.fillRect(x - 6, y - 6, ww + 12, wh + 12);
      const gr = c.createLinearGradient(0, y, 0, y + wh); gr.addColorStop(0, '#7fbdf0'); gr.addColorStop(1, '#d6ecfa'); c.fillStyle = gr; c.fillRect(x, y, ww, wh);
      c.fillStyle = 'rgba(255,255,255,.8)'; c.beginPath(); c.ellipse(x + ww * (.3 + R() * .4), y + wh * (.3 + R() * .3), ww * .22, wh * .09, 0, 0, 6.29); c.fill();
      c.strokeStyle = '#fbf6ea'; c.lineWidth = 5; c.beginPath(); c.moveTo(x + ww / 2, y); c.lineTo(x + ww / 2, y + wh); c.stroke();
    }
    if (people && w > 1.8) {
      const x = cw * (.25 + R() * .5), by = ch * .98, bc = ['#e2553f', '#27b0a8', '#f2c230', '#8a5fc0', '#3fbf7a'][Math.floor(R() * 5)];
      c.lineWidth = 4; c.strokeStyle = PLUM; c.fillStyle = bc; c.beginPath(); c.roundRect(x - 15, by - 78, 30, 62, 13); c.fill(); c.stroke();
      c.fillStyle = '#ffffff'; c.beginPath(); c.ellipse(x, by - 98, 24, 21, 0, 0, 6.29); c.fill(); c.stroke();
      c.fillStyle = PLUM; c.beginPath(); c.arc(x - 8, by - 98, 3, 0, 6.29); c.arc(x + 8, by - 98, 3, 0, 6.29); c.fill();
    }
  });
}

// ---------------------------------------------------------------- eşyalar
function furnish(g, x0, x1, y, R) {
  const w = x1 - x0, cx = (x0 + x1) / 2, z = -1.9;
  const cols = ['#e2553f', '#27b0a8', '#f2c230', '#8a5fc0', '#3f7fd0', '#f08a24'], col = cols[Math.floor(R() * cols.length)];
  box(g, Math.min(1.2, w * .5), .05, .3, hdr(2.3, 1.9, 1.2), cx, y + CH - .06, -1.5).userData.noShadow = true;      // tavan lambası (ışık kaynağı)
  if (w < 1.3) return;
  const kind = Math.floor(R() * 4), px = x0 + .55 + R() * Math.max(0, w - 1.9);
  if (kind === 0) { box(g, 1.3, .32, .7, flat(col), px + .35, y + .3, z); box(g, 1.3, .5, .18, flat(col), px + .35, y + .6, z - .3); box(g, .16, .2, .7, flat(shade(col, .85)), px - .25, y + .5, z); box(g, .16, .2, .7, flat(shade(col, .85)), px + .95, y + .5, z); }
  else if (kind === 1) { box(g, 1.2, .08, .65, flat('#d9a45e'), px + .3, y + .78, z); for (const s of [-1, 1]) box(g, .08, .76, .5, flat('#b9824a'), px + .3 + s * .52, y + .38, z); box(g, .5, .34, .05, flat('#39415f'), px + .3, y + 1.02, z - .1); box(g, .4, .45, .4, flat(col), px + .3, y + .24, z + .75); }
  else if (kind === 2) { box(g, 1.6, .3, .95, flat('#f3ede2'), px + .4, y + .42, z); box(g, 1.6, .16, .95, flat(col), px + .55, y + .62, z); box(g, .12, .8, .95, flat('#b9824a'), px - .4, y + .4, z); box(g, .5, .14, .6, flat('#ffffff'), px - .1, y + .66, z); }
  else { box(g, .9, .06, .9, flat('#f3ede2'), px + .3, y + .74, z); box(g, .1, .72, .1, flat('#8a8fa0'), px + .3, y + .36, z); for (const s of [-1, 1]) box(g, .36, .4, .36, flat(col), px + .3 + s * .75, y + .2, z); }
  if (w > 2.6) { const qx = R() < .5 ? x0 + .4 : x1 - .4; const p = new THREE.Mesh(new THREE.CylinderGeometry(.16, .12, .34, 10), flat('#c96f4a')); p.position.set(qx, y + .17, z - .5); g.add(p);
    const l = new THREE.Mesh(new THREE.SphereGeometry(.34, 10, 8), flat('#3fa66a')); l.position.set(qx, y + .7, z - .5); l.scale.y = 1.35; g.add(l); }
}

// ---------------------------------------------------------------- dünya
function buildWorld(scene) {
  const g = new THREE.Group(); scene.add(g);
  const sky = new THREE.Mesh(new THREE.SphereGeometry(280, 32, 16), new THREE.MeshBasicMaterial({ map: skyTex(), side: THREE.BackSide, fog: false, depthWrite: false })); g.add(sky);
  const ground = new THREE.Mesh(new THREE.CircleGeometry(320, 48), flat('#e2c998')); ground.rotation.x = -Math.PI / 2; ground.position.y = -.02; g.add(ground);
  const plaza = new THREE.Mesh(new THREE.CircleGeometry(19, 40), flat('#efe6d6')); plaza.rotation.x = -Math.PI / 2; plaza.position.set(0, 0, 2); g.add(plaza);
  const lake = new THREE.Mesh(new THREE.CircleGeometry(10, 36), basic('#4aa3c8')); lake.rotation.x = -Math.PI / 2; lake.position.set(19, .03, 16); lake.scale.set(1.5, 1, 1); g.add(lake);
  // şehir: kuleden çok alçak binalar
  const R = rng(11), wt = winTex(), PAL = ['#cfe2f2', '#f1e3c6', '#bcd3e6', '#e8d2b0', '#d9e6ee', '#c4d8ea', '#f3ead8'];
  for (let i = 0; i < 74; i++) {
    const a = R() * Math.PI * 2, r = 30 + R() * 130, x = Math.cos(a) * r, z = -Math.abs(Math.sin(a)) * r * 1.1 + 6;
    if (Math.abs(x) < 15 && z > -22) continue;
    const w = 4 + R() * 6, h = 3 + R() * R() * 22, d = 4 + R() * 6;
    const t = wt.clone(); t.needsUpdate = true; t.repeat.set(Math.max(1, Math.round(w / 3)), Math.max(1, Math.round(h / 5)));
    box(g, w, h, d, new THREE.MeshLambertMaterial({ map: t, color: PAL[i % PAL.length] }), x, h / 2, z);
  }
  // palmiyeler
  for (const [x, z] of [[-11, 6], [-15, -3], [12, 4], [9, 12], [-7, 13], [22, 2], [-22, 8], [30, 20]]) {
    rod(g, [x, 0, z], [x + .5, 4.2, z], .16, flat('#8a6a4a'));
    for (let k = 0; k < 6; k++) { const a = k * Math.PI / 3; const l = new THREE.Mesh(new THREE.SphereGeometry(.5, 8, 6), flat('#3fa66a')); l.scale.set(2.3, .3, .7); l.position.set(x + .5 + Math.cos(a) * 1.0, 4.2 - .15, z + Math.sin(a) * 1.0); l.rotation.y = -a; g.add(l); }
  }
  // bulutlar (kulenin üst katları hizasında)
  dyn.clouds = [];
  for (const [x, y, z, s] of [[-13, 31, -12, 1.5], [15, 35, -18, 1.9], [-22, 38.5, -30, 2.4], [11, 28.5, -6, 1.1], [26, 43, -34, 2.6], [-9, 44, -22, 1.6], [-30, 27, -20, 2.0], [3.7, 37.3, -4.6, .62]]) {
    const cg = new THREE.Group(); cg.position.set(x, y, z); cg.userData.x = x; g.add(cg); dyn.clouds.push(cg);
    for (const [dx, dy, r] of [[0, 0, 1.5], [1.6, -.2, 1.1], [-1.5, -.25, 1.0], [.7, .5, .9]]) { const m = new THREE.Mesh(new THREE.SphereGeometry(r * s, 12, 8), basic('#ffffff', { fog: false })); m.position.set(dx * s, dy * s, 0); m.scale.set(1.25, .62, .8); cg.add(m); }
  }

  // ---------------- kule (kesit z = 0)
  const TW = new THREE.Group(); g.add(TW);
  const slab = flat('#dfe3ea'), gl = new THREE.MeshLambertMaterial({ color: '#9fd0ea', transparent: true, opacity: .5 });
  const WCOL = ['#f1dcc0', '#cfe4e0', '#e9cfd2', '#d7dcf0', '#f0e2b8', '#cde3d0', '#e6d4ea'];
  const RR = rng(23), gt = glassTex([10, 1]);
  for (let k = 0; k < N; k++) {
    const y = k * FH, hl = HL[k], hr = HR[k];
    for (const [x0, x1] of [[-hl, -SH], [SH, hr]]) {
      const w = x1 - x0, cx = (x0 + x1) / 2, right = x0 > 0, terrace = k === FA && right;
      box(TW, w, .3, D, slab, cx, y - .15, -D / 2);
      if (!terrace) {
        const wm = new THREE.Mesh(new THREE.PlaneGeometry(w, CH), new THREE.MeshBasicMaterial({ map: roomWall(w, WCOL[(k * 2 + (right ? 1 : 0)) % WCOL.length], 40 + k * 2 + (right ? 1 : 0), k < FA), color: '#eeeaf4' }));
        wm.position.set(cx, y + CH / 2, -D + .01); TW.add(wm);
        const sw = box(TW, .1, CH, D, gl, right ? hr - .05 : -hl + .05, y + CH / 2, -D / 2); sw.userData.noShadow = true;
        furnish(TW, x0 + .1, x1 - .1, y, RR);
      } else {
        // seyir terası: korkuluk, dürbün, açık hava
        for (const [bx, bz, bw, bd] of [[cx, -D + .06, w, .06], [hr - .04, -D / 2, .06, D]]) { box(TW, bw, .06, bd, flat('#c9ccd4'), bx, y + 1.05, bz); const p = box(TW, bw, .95, bd * .5, gl, bx, y + .52, bz); p.userData.noShadow = true; }
        rod(TW, [2.9, y, -1.8], [2.9, y + 1.15, -1.8], .05, flat('#39415f'));
        const sc = new THREE.Mesh(new THREE.CylinderGeometry(.11, .15, .62, 12), flat('#e2553f')); sc.position.set(2.98, y + 1.28, -1.86); sc.rotation.set(Math.PI / 2.4, 0, -.5); TW.add(sc);
        box(TW, .9, .08, .4, flat('#d9a45e'), 1.95, y + .45, -2.4); for (const s of [-1, 1]) box(TW, .08, .43, .36, flat('#b9824a'), 1.95 + s * .38, y + .22, -2.4);
      }
    }
    // arka yarı: cam yarım silindir
    const r = (hl + hr) / 2, hc = new THREE.Mesh(new THREE.CylinderGeometry(r, r, FH, 28, 1, true, Math.PI / 2, Math.PI), painted(gt)); hc.position.set((hr - hl) / 2, y + FH / 2 - .15, -D); TW.add(hc);
    if (k === N - 1 || HL[k + 1] + HR[k + 1] < hl + hr) { const cap = new THREE.Mesh(new THREE.CircleGeometry(r, 28, 0, Math.PI), flat('#dfe3ea')); cap.rotation.x = -Math.PI / 2; cap.position.set((hr - hl) / 2, y + FH - .15, -D); TW.add(cap); }
  }
  // çatı döşemesi (iğnenin dibi açık) ve asansör kuyusu
  for (const s of [-1, 1]) { box(TW, 2.3 - SH, .3, D, slab, s * (2.3 + SH) / 2, TOPY - .15, -D / 2); box(TW, SH - NR0, .3, D, slab, s * (SH + NR0) / 2, TOPY - .15, -D / 2 - .0); }
  const shaft = new THREE.Mesh(new THREE.PlaneGeometry(SH * 2, TOPY), basic('#39415f')); shaft.position.set(0, TOPY / 2, -D + .03); TW.add(shaft);
  for (const s of [-1, 1]) { box(TW, .08, TOPY, .08, flat('#8a93ad'), s * .95, TOPY / 2, -D + .12); box(TW, .08, TOPY - .3, D - 1.9, flat('#c9ccd4'), s * SH, TOPY / 2 - .15, -D + (D - 1.9) / 2); }
  // iğne: içi görünen yarım koni, kesit kenarları, merdiven, antenler, uçak ışığı
  const cone = new THREE.Mesh(new THREE.CylinderGeometry(NR1, NR0, NH, 24, 1, true, Math.PI / 2, Math.PI), new THREE.MeshLambertMaterial({ map: steelTex(), side: THREE.DoubleSide }));
  cone.position.set(0, TOPY + NH / 2, 0); cone.userData.noShadow = true; TW.add(cone);
  for (const s of [-1, 1]) rod(TW, [s * NR0, TOPY, 0], [s * NR1, TOPY + NH, 0], .045, flat('#e6ecf4'));
  const lt = TOPY + 13.6, zl = y => -(nr(y) - .1);
  for (const s of [-1, 1]) rod(TW, [s * .15, TOPY + .15, zl(TOPY + .15)], [s * .15, lt, zl(lt)], .022, flat('#f2c230'));
  for (let y = TOPY + .45; y < lt; y += .42) box(TW, .32, .035, .035, flat('#f2c230'), 0, y, zl(y));
  dyn.ant = [];
  [[.5, 1], [.62, -1], [.74, 1], [.84, -1]].forEach(([u, s]) => {
    const y = TOPY + NH * u, a = new THREE.Group(); a.position.set(s * nr(y), y, -.05); TW.add(a); dyn.ant.push(a);
    rod(a, [0, 0, 0], [s * .95, .05, 0], .03, flat('#e6ecf4')); rod(a, [s * .95, -.3, 0], [s * .95, .5, 0], .03, flat('#e6ecf4'));
    const dsh = new THREE.Mesh(new THREE.CylinderGeometry(.24, .24, .07, 14), flat('#f3ede2')); dsh.rotation.z = Math.PI / 2; dsh.position.set(s * .6, .22, 0); a.add(dsh);
  });
  dyn.tip = new THREE.Mesh(new THREE.SphereGeometry(.17, 12, 10), hdr(3, .5, .4)); dyn.tip.position.set(0, TOPY + NH + .1, 0); TW.add(dyn.tip);

  // ---------------- asansör kabini (y değeri kare kare ayarlanır)
  const cab = new THREE.Group(); TW.add(cab); dyn.cab = cab;
  const wd = flat('#b9824a'), CW2 = 1.05;
  box(cab, CW2 * 2 + .2, .12, 1.9, flat('#7a5a3a'), 0, -.06, -.95);
  for (const s of [-1, 1]) { box(cab, .1, CH, 1.75, wd, s * (CW2 + .05), CH / 2, -.95); box(cab, CW2 - .5 + .1, .1, 1.75, wd, s * (CW2 + .6) / 2, CH - .05, -.95); }
  box(cab, 1.0, .1, .3, wd, 0, CH - .05, -1.67); box(cab, 1.0, .1, .16, wd, 0, CH - .05, -.16);
  const bp = new THREE.Mesh(new THREE.PlaneGeometry(CW2 * 2, CH - .1), new THREE.MeshBasicMaterial({ color: '#f0ece8', map: canvasTex(512, 640, (c, w, h) => {
    c.fillStyle = '#e6b877'; c.fillRect(0, 0, w, h);
    for (let k = 0; k < 4; k++) { c.fillStyle = k % 2 ? '#dba968' : '#ecc388'; c.fillRect(k * w / 4, 0, w / 4, h); c.strokeStyle = '#a8763c'; c.lineWidth = 4; c.strokeRect(k * w / 4 + 12, h * .2, w / 4 - 24, h * .42); c.strokeRect(k * w / 4 + 12, h * .68, w / 4 - 24, h * .26); }
    c.fillStyle = '#f2d06a'; c.fillRect(0, h * .635, w, 16); c.fillStyle = '#c49a3a'; c.fillRect(0, h * .635 + 16, w, 4);
    c.fillStyle = '#8a5a2a'; c.fillRect(0, 0, w, h * .16);
  }) }));
  bp.position.set(0, CH / 2 - .05, -1.82); cab.add(bp);
  box(cab, 1.7, .05, .16, hdr(2.6, 2.2, 1.5), 0, CH - .13, -1.72).userData.noShadow = true;
  const pl = new THREE.PointLight('#ffd9a0', 2.2, 6, 1); pl.position.set(0, 2.1, -.8); cab.add(pl);
  box(cab, .05, .5, .28, flat('#39415f'), -CW2 + .03, 1.25, -.55); for (let k = 0; k < 4; k++) box(cab, .03, .06, .06, hdr(2.4, 1.9, .8), -CW2 + .06, 1.08 + k * .11, -.55);
  // kat göstergesi
  dyn.dispC = document.createElement('canvas'); dyn.dispC.width = 256; dyn.dispC.height = 96; dyn.dispT = new THREE.CanvasTexture(dyn.dispC); dyn.dispT.colorSpace = THREE.SRGBColorSpace;
  const dm = new THREE.Mesh(new THREE.PlaneGeometry(.82, .31), new THREE.MeshBasicMaterial({ map: dyn.dispT })); dm.position.set(0, 2.27, -1.8); cab.add(dm);
  // tavan kapağı (menteşe solda, yukarı açılır)
  dyn.hatch = new THREE.Group(); dyn.hatch.position.set(-.5, CH - .05, -.95); cab.add(dyn.hatch);
  box(dyn.hatch, 1.0, .08, 1.2, flat('#d9a45e'), .5, 0, 0); box(dyn.hatch, .16, .05, .3, flat('#c9ccd4'), .78, -.06, 0);
  dyn.cables = [-1, 1].map(s => { const m = new THREE.Mesh(new THREE.CylinderGeometry(.02, .02, 1, 6), flat('#5a6078')); m.userData.noShadow = true; m.userData.x = s * .85; TW.add(m); return m; });

  // ---------------- ölçü nesneleri (uzak planlar)
  dyn.brk = new THREE.Group(); TW.add(dyn.brk);
  const coral = basic('#ff6b5a');
  box(dyn.brk, .3, NH, .3, coral, 3.4, TOPY + NH / 2, .3); box(dyn.brk, 1.5, .3, .3, coral, 2.8, TOPY, .3); box(dyn.brk, 1.5, .3, .3, coral, 2.8, TOPY + NH, .3);
  dyn.thirds = [0, 1, 2].map(k => { const h = (TOPY + NH) / 3; const m = box(TW, 1.3, h - .7, .3, basic(k === 2 ? '#ff6b5a' : '#8a93ad'), -10.5, h * (k + .5), .3); return m; });
  dyn.tapeT = canvasTex(64, 128, (c, w, h) => { c.fillStyle = '#f7cf3a'; c.fillRect(0, 0, w, h); c.fillStyle = PLUM; for (let k = 0; k < 4; k++) c.fillRect(0, k * h / 4, k % 2 ? w * .35 : w * .6, 6); }, [1, 1]);
  const tg = new THREE.BoxGeometry(1.5, 1, .3); tg.translate(0, .5, 0);
  dyn.tape = new THREE.Mesh(tg, new THREE.MeshBasicMaterial({ map: dyn.tapeT })); dyn.tape.position.set(9.2, 0, .3); TW.add(dyn.tape);
  dyn.tapeHead = box(TW, 2.3, .5, .5, basic('#e2553f'), 9.2, 0, .3);

  // ---------------- ışık
  const L = new THREE.Group();
  L.add(new THREE.HemisphereLight('#cfe0ff', '#b9a890', 1.7));
  const sun = new THREE.DirectionalLight('#fff0d0', 2.9); sun.position.set(34, 82, 62); sun.target.position.set(0, 27, 0); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096);
  Object.assign(sun.shadow.camera, { left: -34, right: 34, top: 40, bottom: -40, near: 10, far: 230 }); sun.shadow.bias = -.0012; sun.shadow.normalBias = .05; sun.shadow.radius = 3; L.add(sun); L.add(sun.target);
  dyn.sunDir = V(-34, -55, -62).normalize();
  scene.add(L);
  shadows(g);

  // ---------------- boy cetveli seti (x = CX)
  const C = new THREE.Group(); C.position.set(CX, 0, 0); scene.add(C);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(12, 9), painted(woodTex({ base: '#c08a50', plank: 48, rep: [4, 3] }))); fl.rotation.x = -Math.PI / 2; fl.position.set(0, 0, 2.4); fl.receiveShadow = true; C.add(fl);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(12, 4.8), new THREE.MeshBasicMaterial({ color: '#eeeaf4', map: canvasTex(1536, 614, (c, w, h) => {
    const X = x => (x + 6) / 12 * w, Y = y => h - y / 4.8 * h;
    c.fillStyle = '#bfe0d8'; c.fillRect(0, 0, w, h);
    c.strokeStyle = '#afd4cb'; c.lineWidth = 6; for (let x = 10; x < w; x += 46) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, h); c.stroke(); }
    c.fillStyle = '#8fbfb4'; c.fillRect(0, Y(.9), w, h - Y(.9)); c.fillStyle = '#fbf6ea'; c.fillRect(0, Y(.9) - 8, w, 8);
    // boy cetveli
    c.fillStyle = '#fffaf0'; c.strokeStyle = PLUM; c.lineWidth = 5; c.beginPath(); c.roundRect(X(-1.02), Y(2.05), X(-.5) - X(-1.02), Y(.9) - Y(2.05), 10); c.fill(); c.stroke();
    c.fillStyle = PLUM; c.font = '800 26px Kapak, sans-serif'; c.textBaseline = 'middle'; c.textAlign = 'left';
    for (let cm = 100; cm <= 200; cm += 5) { const y = Y(cm / 100), big = cm % 10 === 0; c.fillRect(X(-1.02), y - 2, big ? 34 : 20, 4); if (cm % 20 === 0 && cm < 200) c.fillText(String(cm), X(-1.02) + 40, y); }
    // pencere (ışık kaynağı) ve tablo
    c.fillStyle = '#fbf6ea'; c.fillRect(X(1.9) - 10, Y(3.3) - 10, X(3.7) - X(1.9) + 20, Y(1.5) - Y(3.3) + 20);
    const gr = c.createLinearGradient(0, Y(3.3), 0, Y(1.5)); gr.addColorStop(0, '#8fd0ff'); gr.addColorStop(1, '#fff3c0'); c.fillStyle = gr; c.fillRect(X(1.9), Y(3.3), X(3.7) - X(1.9), Y(1.5) - Y(3.3));
    c.strokeStyle = '#fbf6ea'; c.lineWidth = 8; c.beginPath(); c.moveTo(X(2.8), Y(3.3)); c.lineTo(X(2.8), Y(1.5)); c.moveTo(X(1.9), Y(2.4)); c.lineTo(X(3.7), Y(2.4)); c.stroke();
    c.fillStyle = '#6a4a30'; c.fillRect(X(-3.3), Y(2.9), 150, 110); c.fillStyle = '#f2c230'; c.fillRect(X(-3.3) + 10, Y(2.9) + 10, 130, 90); c.fillStyle = '#e2553f'; c.beginPath(); c.arc(X(-3.3) + 75, Y(2.9) + 55, 26, 0, 6.29); c.fill();
  }) }));
  wall.position.set(0, 2.4, -1.5); C.add(wall);
  box(C, 1.8, .1, .14, hdr(2.6, 2.3, 1.6), 2.8, 3.42, -1.42);
  const cl = new THREE.PointLight('#ffe2b0', 5, 12, 1); cl.position.set(2.6, 2.6, .6); C.add(cl);
  dyn.ruler = box(C, .95, .06, .3, flat('#f2c230'), -.55, 1.6, -1.3);
  box(C, .7, .5, .5, flat('#e2553f'), -3.4, .25, -1.1); box(C, .5, .4, .4, flat('#27b0a8'), -3.3, .7, -1.1);
}

export const LOOK = {
  sen: { hair: '#3a2a24', cloth: '#27b0a8', collar: true, pocket: true, height: 1.6, headW: 276, headH: 258 },
  gor: { hat: 'kulah', hatColor: '#c8323a', mustache: '#2a1c18', cloth: '#c8323a', buttons: '#f6d67a', collar: true, height: 1.78, headW: 294, headH: 266 },
};

// ---------------------------------------------------------------- kamera
const COVER = { pos: [.3, 40.9, 9.4], look: [0, 41.0, -.9], fov: 40 };
const NFAR = { pos: [1.5, 46.5, 38.5], look: [0, 47.2, 0], fov: 40 };
const CAB = y => ({ pos: [.25, y + 1.5, 6.6], look: [0, y + 1.32, -.9], fov: 40 });
const GOR = (y, dx = 0) => ({ pos: [-.1 + dx, y + 1.55, 3.3], look: [-.45, y + 1.45, -.9], fov: 38 });
const SQ = { pos: [.5, 43.6, 6.4], look: [0, 43.45, -.3], fov: 40 };
let R1, R2, R3;
function cameraPath() {
  const keys = [
    { t: 0, ...COVER, creep: .2, drift: .02, foc: 10 },
    { t: .7, dur: .7, move: 'glide', pos: [.3, 42.1, 9.4], look: [0, 42.7, -.9], fov: 40, creep: .2, drift: .02, foc: 10 },
    { t: T.tepesi + .3, dur: .27, move: 'whip', ...NFAR, creep: .35, drift: .04, wide: 1 },                                         // iğnenin tamamı: bomboş
    { t: T.l2 + .15, dur: .3, move: 'whip', pos: [26, 5, 92], look: [0, 27, 0], fov: 44, creep: .25, drift: .08, wide: 1 },        // Dubai, kulenin tamamı
    { t: T.asans + .12, dur: .3, move: 'whip', ...CAB(0), creep: .2, drift: .02, foc: 7.5 },
    { t: R1.t0 + R1.dur, dur: R1.dur, move: 'glide', pos: [1.6, YA + 1.55, 10.2], look: [1.2, YA + 1.4, -1], fov: 40, creep: .15, drift: .02, foc: 11 },   // kabinle birlikte yükselir: seyir terası
    { t: T.l4 + .1, dur: .28, move: 'whip', ...GOR(YA), creep: .3, drift: .02, foc: 4.2 },
    { t: R2.t0 + R2.dur, dur: R2.dur, move: 'glide', pos: [1.9, YB + 1.55, 10.2], look: [1.5, YB + 1.4, -1], fov: 40, creep: .15, drift: .02, foc: 11 },
    { t: T.daha2 - .02, dur: .26, move: 'whip', ...CAB(YB), creep: .3, drift: .02, foc: 7.5 },
    { t: T.l6 + .1, dur: .28, move: 'whip', ...GOR(YB, .15), creep: .35, drift: .02, foc: 4.2 },
    { t: R3.t0 + R3.dur, dur: R3.dur, move: 'glide', ...CAB(YT), creep: .2, drift: .02, foc: 7.5 },
    { t: T.daha3 + .02, dur: .24, move: 'whip', pos: [.75, YT + 1.55, 3.5], look: [.45, YT + 1.42, -.9], fov: 38, creep: .4, drift: .02, foc: 4.4 },
    { t: T.l8 + .1, dur: .28, move: 'whip', ...GOR(YT), creep: .15, drift: .01, foc: 4.2 },
    { t: T.tavandaki + .25, dur: .6, move: 'glide', pos: [.3, YT + 1.5, 7.2], look: [0, YT + 2.1, -.9], fov: 44, creep: .2, drift: .02, foc: 8 },   // tavandaki kapak
    { t: T.merdiven + .3, dur: T.merdiven + .3 - T.l9, move: 'glide', pos: [.8, 52.2, 13], look: [0, 53.2, -.2], fov: 42, creep: .1, drift: .02, foc: 13, deep: 1 },   // iğnenin içinde yukarı
    { t: T.l10 + .12, dur: .3, move: 'whip', pos: [3.2, 54.9, 11.5], look: [0, 55.3, 0], fov: 52, creep: .2, drift: .04, foc: 12, deep: 1 },
    { t: T.l11 + .12, dur: .3, move: 'whip', pos: [9, 6, 46], look: [0, 9, 0], fov: 46, creep: 0, drift: 0, wide: 1 },
    { t: T.inceliyor + .5, dur: T.inceliyor + .5 - (T.l11 + .12), move: 'glide', pos: [5, 36, 40], look: [0, 38.5, 0], fov: 46, creep: .1, drift: .02, wide: 1 },
    { t: T.tepesi2 + .12, dur: .28, move: 'whip', ...SQ, creep: .3, drift: .02, foc: 6.5 },
    { t: T.l12 + .12, dur: .3, move: 'whip', pos: [0, 29, 104], look: [0, 29, 0], fov: 36, creep: .12, drift: .05, wide: 1 },
    { t: T.l13 + .1, dur: .28, move: 'whip', pos: [-.4, 43.55, 6.0], look: [0, 43.45, -.3], fov: 40, creep: .3, drift: .02, foc: 6.2 },
    { t: T.cunku2 + .1, dur: .3, move: 'whip', pos: [16, 27, 98], look: [6, 30, 0], fov: 37, creep: .12, drift: .05, wide: 1 },
    { t: T.l14 + .15, dur: .34, move: 'whip', pos: [CX + .4, 1.5, 5.4], look: [CX + .15, 1.35, -1.2], fov: 40, creep: .3, drift: .02, foc: 6.6 },
    { t: T.l15 + .15, dur: .34, move: 'whip', pos: [2, 46.5, 40], look: [0, 47.5, 0], fov: 40, creep: .15, drift: .04, wide: 1 },
    { t: T.l16 + .15, dur: .3, move: 'whip', ...COVER, creep: .2, drift: .02, foc: 10 },                                              // döngü: ilk planın kadrajı
  ];
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(R1.t0 + R1.dur, .35); cp.kick(R2.t0 + R2.dur, .35); cp.kick(R3.t0 + R3.dur - .02, .9); cp.kick(T.sayiliyor + .3, .4);
  dyn.keys = keys;
  return cp;
}
const cabY = t => {
  if (t < T.l2 - .12) return YT;
  if (t < R2.t0) return lerp(0, YA, S((t - R1.t0) / R1.dur));
  if (t < R3.t0) return lerp(YA, YB, S((t - R2.t0) / R2.dur));
  return lerp(YB, YT, S((t - R3.t0) / R3.dur));
};

export async function setup(ctx) {
  W = wordTimes(ctx.words);
  DUR = Math.ceil((ctx.words[ctx.words.length - 1].end + .42) * FPS) / FPS;
  Object.assign(T, {
    tepesi: W('tepesi'), bombos: W('bomboş'), l2: W("Dubai'de"), asans: W('asansöründesin'), yaninda: W('yanında'),
    l3: W('Yüz'), seyir: W('seyir'), daha1: W('Daha'), l4: W('Görevli'), buyurun: W('Buyurun'),
    l5: W('Yüz', 2), sehir: W('şehir'), daha2: W('Daha', 2), l6: W('Görevli', 2), siz: W('Siz'),
    l7: W('Son'), yine: W('yine'), daha3: W('Daha', 3), l8: W('Görevli', 3), sessizce: W('sessizce'), tavandaki: W('tavandaki'), kapagi: W('kapağı'), aciyor: W('açıyor'),
    l9: W('Yukarıda'), daracik: W('daracık'), merdiven: W('merdiven'), l10: W('Burada'), ev: W('ev'), ofis: W('ofis'), anten: W('anten'),
    l11: W('Çünkü'), yukseldikce: W('yükseldikçe'), inceliyor: W('inceliyor'), tepesi2: W('tepesi', 2), oda: W('oda'), sigmayan: W('sığmayan'),
    l12: W('iğne', 2) - .16, iki: W('iki'), uzun: W('uzun'), neredeyse: W('neredeyse'), ucte: W('üçte'),
    l13: W('Peki'), cunku2: W('Çünkü', 2), binanin: W('binanın'), olc: W('ölçülürken'), igne3: W('iğne', 3), sayiliyor: W('sayılıyor'),
    l14: W('Tıpkı'), parmak: W('parmak'), yukselmen: W('yükselmen'), l15: W('Uzmanlar'), gosteris: W('gösteriş'), l16: W('yüzden') - .08, tepesi3: W('tepesi', 3),
  });
  T.hookEnd = T.l2 - .08;
  R1 = { t0: T.l3 - .05, dur: 1.2 }; R2 = { t0: T.l5 - .05, dur: 1.3 }; R3 = { t0: T.l7 - .05, dur: 1.0 };
  const { scene } = ctx;
  scene.background = new THREE.Color('#bfe0f6');
  scene.fog = new THREE.Fog('#e6e6da', 150, 520);
  await kapakFontlari();
  buildWorld(scene);
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  // kartlar
  dyn.arrow = card(scene, 1.6, .6, (c, w, h) => {
    c.strokeStyle = PLUM; c.fillStyle = '#3fbf7a'; c.lineWidth = h * .09; c.lineJoin = 'round'; c.beginPath();
    c.moveTo(w * .04, h / 2); c.lineTo(w * .2, h * .14); c.lineTo(w * .2, h * .36); c.lineTo(w * .8, h * .36); c.lineTo(w * .8, h * .14); c.lineTo(w * .96, h / 2); c.lineTo(w * .8, h * .86); c.lineTo(w * .8, h * .64); c.lineTo(w * .2, h * .64); c.lineTo(w * .2, h * .86); c.closePath(); c.fill(); c.stroke();
  });
  const icon = kind => card(scene, 2, 2, (c, w, h) => {
    roundCard(c, w, h); c.lineWidth = w * .028; c.strokeStyle = PLUM; c.lineJoin = 'round';
    if (kind === 'ev') { c.fillStyle = '#f2c230'; c.fillRect(w * .28, h * .46, w * .44, h * .3); c.strokeRect(w * .28, h * .46, w * .44, h * .3); c.fillStyle = '#e2553f'; c.beginPath(); c.moveTo(w * .2, h * .48); c.lineTo(w * .5, h * .22); c.lineTo(w * .8, h * .48); c.closePath(); c.fill(); c.stroke(); c.fillStyle = '#8a5a2a'; c.fillRect(w * .44, h * .58, w * .12, h * .18); c.strokeRect(w * .44, h * .58, w * .12, h * .18); }
    else if (kind === 'ofis') { c.fillStyle = '#d9a45e'; c.fillRect(w * .2, h * .56, w * .6, h * .06); c.strokeRect(w * .2, h * .56, w * .6, h * .06); c.beginPath(); c.moveTo(w * .26, h * .62); c.lineTo(w * .26, h * .8); c.moveTo(w * .74, h * .62); c.lineTo(w * .74, h * .8); c.stroke(); c.fillStyle = '#39415f'; c.fillRect(w * .36, h * .28, w * .3, h * .22); c.strokeRect(w * .36, h * .28, w * .3, h * .22); c.beginPath(); c.moveTo(w * .51, h * .5); c.lineTo(w * .51, h * .56); c.stroke(); }
    else { c.fillStyle = '#f3ede2'; c.fillRect(w * .2, h * .5, w * .6, h * .16); c.strokeRect(w * .2, h * .5, w * .6, h * .16); c.fillStyle = '#8a5fc0'; c.fillRect(w * .4, h * .46, w * .4, h * .12); c.strokeRect(w * .4, h * .46, w * .4, h * .12); c.fillStyle = '#b9824a'; c.fillRect(w * .16, h * .34, w * .06, h * .44); c.strokeRect(w * .16, h * .34, w * .06, h * .44); c.fillStyle = '#ffffff'; c.beginPath(); c.roundRect(w * .25, h * .43, w * .14, h * .08, 8); c.fill(); c.stroke(); c.beginPath(); c.moveTo(w * .78, h * .66); c.lineTo(w * .78, h * .78); c.stroke(); }
    c.strokeStyle = '#e2362e'; c.lineWidth = w * .07; c.lineCap = 'round'; c.beginPath(); c.moveTo(w * .2, h * .2); c.lineTo(w * .8, h * .8); c.moveTo(w * .8, h * .2); c.lineTo(w * .2, h * .8); c.stroke();
  });
  dyn.cEv = icon('ev'); dyn.cOfis = icon('ofis'); dyn.cOda = icon('oda');
  dyn.c240 = label(scene, '240 m +', 9.5, 3.6); dyn.c585 = label(scene, '585 m', 8.4, 3.4); dyn.c828 = label(scene, '828 m', 8.4, 3.4, '#ffe9a8');
  dyn.cGost = card(scene, 5.4, 3.3, (c, cw, ch) => { roundCard(c, cw, ch, '#ffe9a8'); c.fillStyle = PLUM; c.font = `800 ${ch * .27}px Kapak, sans-serif`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('gösteriş', cw / 2, ch * .35, cw * .84); c.fillText('yüksekliği', cw / 2, ch * .67, cw * .84); }, { pw: 640 });
  dyn.cards = [dyn.arrow, dyn.cEv, dyn.cOfis, dyn.cOda, dyn.c240, dyn.c585, dyn.c828, dyn.cGost];
  PF = new Parcaciklar(scene);
  PF.ekle('toz', { t: T.aciyor + .05, pos: [0, YT + CH + .1, -.9], olcek: .8 });
  PF.ekle('parilti', { t: T.gosteris, pos: [0, TOPY + NH - 1, .4], olcek: 5, sure: 1.3 });
  dyn.cam = cameraPath();
  const cue = (t, type, extra = {}) => CUES.push({ t: +t.toFixed(3), type, ...extra });
  for (const k of ['tepesi', 'l2', 'asans', 'l4', 'daha2', 'l6', 'daha3', 'l8', 'l10', 'l11', 'tepesi2', 'l12', 'l13', 'cunku2', 'l14', 'l15', 'l16']) cue(T[k] - .05, 'whoosh');
  for (const r of [R1, R2, R3]) { cue(r.t0, 'rise', { dur: r.dur }); cue(r.t0 + r.dur, 'lock'); }
  cue(R3.t0 + R3.dur, 'boom'); cue(T.l6 + .5, 'laugh', { dur: 1.3 }); cue(T.kapagi, 'scrape', { dur: .5 }); cue(T.l9, 'wind', { dur: 3 });
  cue(T.binanin, 'rise', { dur: 1.2 }); cue(T.sayiliyor + .3, 'shimmer'); cue(T.gosteris, 'shimmer'); cue(T.parmak, 'scrape', { dur: .4 });
}

const TINT = [1, .99, .97];
const fit = (cam, ref) => Math.tan(cam.fov * Math.PI / 360) / Math.tan(ref * Math.PI / 360);
function display(txt) {
  if (dyn.dispTxt === txt) return; dyn.dispTxt = txt;
  const c = dyn.dispC.getContext('2d'); c.fillStyle = '#1b2233'; c.fillRect(0, 0, 256, 96); c.strokeStyle = '#f2d06a'; c.lineWidth = 6; c.strokeRect(3, 3, 250, 90);
  c.fillStyle = '#ffb347'; c.font = '800 64px Kapak, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(txt, 128, 52); dyn.dispT.needsUpdate = true;
}

export function frame(t, ctx) {
  const { cam } = ctx;
  const cp = dyn.cam.apply(cam, t);
  PF.guncelle(t);
  const bl = (seed, ...swaps) => blinkAt(t, seed, swaps, FPS);
  for (const c of Object.values(cast)) c.hide();
  for (const m of dyn.cards) { m.visible = false; m.quaternion.copy(cam.quaternion); }
  const draw = (k, x, y, z, p, sc = 1) => { const c = cast[k]; c.show(); c.place(x, y, z, cam, TINT, sc); c.castFrom(dyn.sunDir, true); c.draw({ lit: 1, shade: '#dfe3f4', rim: { color: '#ffe2b0', a: .25 }, ...p }); };
  const camAt = (m, x, y, sc, ref = 40) => { const k = fit(cam, ref); m.visible = true; m.scale.setScalar(Math.max(.02, sc) * k); m.position.copy(cam.position).add(V(x * k, y * k, -8).applyQuaternion(cam.quaternion)); };

  // ---- kabin, kapak, gösterge, halatlar
  const hook = t < T.l2 - .12, yc = cabY(t);
  dyn.cab.position.y = yc;
  const open = hook ? 1 : ramp(t, T.kapagi - .05, T.aciyor + .25);
  dyn.hatch.rotation.z = open * 1.62;
  for (const m of dyn.cables) link(m, V(m.userData.x, yc + CH, -1.2), V(m.userData.x, TOPY - .3, -1.2));
  let dsp = '1';
  if (hook || t >= R3.t0 + R3.dur) dsp = 'son'; else if (t >= R3.t0) dsp = '▲';
  else if (t >= R2.t0) dsp = String(Math.round(lerp(124, 148, S((t - R2.t0) / R2.dur)))); else if (t >= R1.t0) dsp = String(Math.round(lerp(1, 124, S((t - R1.t0) / R1.dur))));
  display(dsp);
  for (const c of dyn.clouds) c.position.x = c.userData.x + t * .12;
  dyn.tip.material.color.setRGB(...(Math.sin(t * 7) > -.2 ? [3.2, .5, .4] : [.7, .15, .15]));
  dyn.ant.forEach((a, i) => { a.rotation.z = t > T.anten - .05 && t < T.l11 ? Math.sin((t - T.anten) * 22 + i) * .1 * Math.max(0, 1 - (t - T.anten) / .9) : 0; });
  dyn.brk.visible = false; for (const m of dyn.thirds) m.visible = false; dyn.tape.visible = dyn.tapeHead.visible = false;
  const SX = .45, GX = -.45, CZ = -.9;
  const riding = (t > R1.t0 && t < R1.t0 + R1.dur) || (t > R2.t0 && t < R2.t0 + R2.dur) || (t > R3.t0 && t < R3.t0 + R3.dur);
  const jit = riding ? Math.sin(t * 40) * 1.5 : 0;

  if (hook || t >= T.l16) {
    // KAPAK, kanca ve döngü: son katta kabin, tavan kapağı açık, ikisi de yukarıdaki boşluğa bakıyor
    const end = t >= T.l16;
    draw('sen', SX, yc, CZ, { expr: end ? 'smile' : 'surprised', look: -.25, lookY: -.85, blink: end ? bl(2) : 0, armR: [146, 14], armL: [24, 12] });
    draw('gor', GX, yc, CZ, { expr: 'smug', look: .3, lookY: -.7, blink: end ? bl(5) : 0, armR: [20, 10], armL: [148, 12], lid: .1 });
  } else if (t < T.l3 - .05) {
    // 2. satır: zemin katta kabindesin, yanında görevli
    const intro = t > T.yaninda - .08;
    draw('sen', SX, yc, CZ, { expr: 'smile', look: intro ? -.6 : 0, blink: bl(2, T.yaninda), armR: [20, 10], armL: [20, 10] });
    draw('gor', GX, yc, CZ, { expr: intro ? 'grin' : 'smile', look: intro ? .5 : 0, blink: bl(5, T.yaninda), armR: [20, 10], armL: intro ? [150, 60] : [20, 10], bob: intro ? -Math.abs(Math.sin((t - T.yaninda) * 9)) * 5 * Math.max(0, 1 - (t - T.yaninda)) : 0 });
  } else if (t < T.l4 + .05) {
    // 3. satır: 124. kat, seyir terası; "Daha yukarı!"
    const say = t > T.daha1 - .06 && t < T.l4 - .25, arrived = t > R1.t0 + R1.dur;
    draw('sen', SX, yc, CZ, { expr: say ? 'grin' : arrived ? 'smile' : 'surprised', mouth: say ? flap(ctx.env, t, FPS) : undefined, look: say ? -.4 : .5, lookY: say ? -.5 : 0, blink: bl(2, T.daha1), armR: say ? [146, 14] : [20, 10], armL: [20, 10], bob: jit });
    draw('gor', GX, yc, CZ, { expr: 'smile', look: .45, blink: bl(5, T.daha1), armR: [20, 10], armL: riding ? [84, 6] : [20, 10], bob: jit });
  } else if (t < R2.t0 + .35) {
    // 4. satır: görevli gülümsüyor, "Buyurun efendim!", düğmeye basıyor
    const talk = t > T.buyurun - .05 && t < T.l5 - .2, press = t > T.l5 - .25;
    draw('gor', GX, yc, CZ, { expr: talk ? 'grin' : 'smile', mouth: talk ? flap(ctx.env, t, FPS) : undefined, look: press ? -.5 : .5, blink: bl(5, T.buyurun, T.l5 - .25), armR: talk ? [110, 50] : [20, 10], armL: press ? [84, 6] : [20, 10], bob: jit });
    draw('sen', SX, yc, CZ, { expr: 'smile', look: -.4, blink: bl(2), armR: [20, 10], armL: [20, 10], bob: jit });
  } else if (t < T.l6 + .05) {
    // 5. satır: 148. kat, şehir ayaklarının altında; "Daha yukarı!" (daha büyük)
    const say = t > T.daha2 - .06, arrived = t > R2.t0 + R2.dur;
    draw('sen', SX, yc, CZ, { expr: say ? 'grin' : arrived ? 'surprised' : 'smile', mouth: say ? flap(ctx.env, t, FPS) : undefined, look: say ? -.4 : .6, lookY: say ? -.6 : arrived ? .5 : 0, blink: bl(2, T.daha2, R2.t0 + R2.dur), armR: say ? [148, 10] : [20, 10], armL: say ? [148, 10] : [20, 10], bob: say ? -Math.abs(Math.sin(t * 13)) * 9 : jit });
    draw('gor', GX, yc, CZ, { expr: say ? 'surprised' : 'smile', look: .5, blink: bl(5, T.daha2), armR: [20, 10], armL: [20, 10], bob: jit });
  } else if (t < R3.t0 + .3) {
    // 6. satır: kahkaha, "Siz bilirsiniz!"
    const talk = t > T.siz - .05 && t < T.l7 - .2, h = Math.abs(Math.sin(t * 13)), press = t > T.l7 - .22;
    draw('gor', GX, yc, CZ, { expr: 'laugh', mouth: talk ? .4 + .6 * flap(ctx.env, t, FPS) : .5 + .5 * h, laughMarks: .9, look: press ? -.4 : .45, blink: 0, armR: [150, 20], armL: press ? [84, 6] : [100, 120], bob: -h * 11 + jit, tilt: Math.sin(t * 6.5) * 4 });
    draw('sen', SX, yc, CZ, { expr: 'grin', look: -.4, blink: bl(2), armR: [20, 10], armL: [20, 10], bob: jit });
  } else if (t < T.l8 + .05) {
    // 7. satır: son kat (kabin tavana dayanır); "Daha yukarı!" (zıplayarak)
    const say = t > T.daha3 - .06, top = t > R3.t0 + R3.dur, hop = say ? Math.abs(Math.sin((t - T.daha3) * 10)) * .16 : 0;
    draw('sen', SX, yc + hop, CZ, { expr: say ? 'grin' : top ? 'smile' : 'surprised', mouth: say ? flap(ctx.env, t, FPS) : undefined, look: say ? -.3 : -.5, lookY: say ? -.8 : 0, blink: bl(2, T.daha3, R3.t0 + R3.dur), armR: say ? [150, 8] : [20, 10], armL: say ? [150, 8] : [20, 10], bob: jit });
    draw('gor', GX, yc, CZ, { expr: say ? 'worried' : 'smile', look: .5, blink: bl(5, T.daha3), armR: [20, 10], armL: [20, 10], sweat: say ? 1 : 0, bob: jit });
  } else if (t < T.l9 + .6) {
    // 8. satır: bu sefer gülmüyor; sessizce tavandaki kapağı açıyor
    const up = ramp(t, T.tavandaki - .1, T.kapagi + .1);
    draw('gor', GX, yc, CZ, { expr: 'focused', look: lerp(.5, .2, up), lookY: -.7 * up, blink: bl(5, T.l8 + .25, T.sessizce), armR: [20, 10], armL: [lerp(20, 148, up), lerp(10, 12, up)] });
    draw('sen', SX, yc, CZ, { expr: open > .4 ? 'surprised' : 'smile', look: -.3, lookY: -.85 * ramp(t, T.kapagi, T.aciyor), blink: bl(2, T.kapagi + .2), armR: [20, 10], armL: [20, 10] });
  } else if (t < T.tepesi2 - .1) {
    // 9-11. satır: iğnenin içi, antenler, kulenin incelmesi (karakter yok; kabin aşağıda)
    draw('sen', SX, yc, CZ, { expr: 'surprised', look: -.3, lookY: -.85, blink: bl(2), armR: [20, 10], armL: [20, 10] });
    draw('gor', GX, yc, CZ, { expr: 'smug', look: .2, lookY: -.6, blink: bl(5), armR: [20, 10], armL: [148, 12] });
  } else if (t < T.l12 - .05 || (t >= T.l13 - .05 && t < T.cunku2 - .05)) {
    // "içine oda sığmayan": iğnenin dibine sıkışmışsın; "Peki neden var?": aynı yerde omuz silkiyorsun
    const q = t >= T.l13 - .05, wig = Math.sin(t * 17) * 2.5;
    draw('sen', 0, TOPY + .02, -.36, q ? { expr: 'surprised', look: .1, lookY: -.3, blink: bl(2, T.l13), armR: [96, 70], armL: [96, 70], brow: 1 }
      : { expr: 'worried', look: 0, lookY: -.2, blink: bl(2), armR: [150, 8], armL: [150, 8], sweat: 1, tilt: wig });
    draw('gor', GX, yc, CZ, { expr: 'smug', look: .2, lookY: -.7, blink: bl(5), armR: [20, 10], armL: [20, 10] });
  } else if (t >= T.l14 - .1 && t < T.l15 + .0) {
    // 14. satır: boy ölçülürken parmak ucunda yükselmek
    const up = pop(t, T.parmak - .05, .4), sc = 1 + .1 * up, sus = t > T.yukselmen;
    draw('sen', CX - .55, 0, -1.05, { expr: up > .5 ? 'smug' : 'smile', look: .35, blink: bl(2, T.parmak), armR: [14, 4], armL: [14, 4], lid: up > .5 ? .1 : 0 }, sc);
    dyn.ruler.position.y = 1.6 * sc + .06;
    draw('gor', CX + .62, 0, -.95, { expr: sus ? 'angry' : 'focused', look: -.6, lookY: sus ? .7 : -.1, blink: bl(5, T.parmak, T.yukselmen), armL: [20, 10], armR: [128, 30], brow: sus ? 1 : 0 });
  } else {
    draw('sen', SX, yc, CZ, { expr: 'smile', look: -.3, lookY: -.8, blink: bl(2), armR: [20, 10], armL: [20, 10] });
    draw('gor', GX, yc, CZ, { expr: 'smug', look: .2, lookY: -.6, blink: bl(5), armR: [20, 10], armL: [20, 10] });
  }

  // ---- kartlar ve ölçü nesneleri
  if (t > T.daracik - .05 && t < T.l10) { const y = cam.position.y + .6, u = pop(t, T.daracik - .05, .3); dyn.arrow.visible = true; dyn.arrow.position.set(0, y, .1); dyn.arrow.scale.set(Math.max(.05, u) * nr(y) * 2 / 1.6, 1.1, 1); }
  if (t > T.l10 && t < T.l11) {
    if (t > T.ev - .06) camAt(dyn.cEv, -1.12, 1.15, pop(t, T.ev - .06) * .82, 52);
    if (t > T.ofis - .06) camAt(dyn.cOfis, -1.12, -.75, pop(t, T.ofis - .06) * .82, 52);
  }
  if (t > T.yukseldikce - .1 && t < T.tepesi2 - .1) {
    const y = lerp(4.5, 40.5, ramp(t, T.yukseldikce - .1, T.inceliyor + .45)), k = Math.min(N - 1, Math.floor(y / FH)), w = HL[k] + HR[k];
    dyn.arrow.visible = true; dyn.arrow.position.set((HR[k] - HL[k]) / 2, k * FH + 1.5, .4); dyn.arrow.scale.set(w / 1.6, 3.2, 1);
  }
  if (t > T.oda - .06 && t < T.l12 - .05) camAt(dyn.cOda, .98, 1.0, pop(t, T.oda - .06) * .68);
  if (t >= T.l12 && t < T.l13 - .05) {
    dyn.brk.visible = t > T.l12 + .2;
    if (t > T.iki - .06) { const u = pop(t, T.iki - .06); dyn.c240.visible = true; dyn.c240.position.set(11.6, TOPY + NH * .55, .5); dyn.c240.scale.setScalar(Math.max(.02, u) * 1.45); }
    dyn.thirds.forEach((m, k) => { m.visible = t > T.neredeyse + k * .1; m.scale.x = k === 2 && t > T.ucte ? 1 + .5 * Math.max(0, 1 - (t - T.ucte) / .4) : 1; });
  }
  if (t >= T.cunku2 - .05 && t < T.l14 - .1) {
    const h1 = ramp(t, T.binanin - .05, T.olc + .45) * TOPY, h2 = ramp(t, T.igne3 - .05, T.sayiliyor + .3) * NH, h = Math.max(.01, h1 + h2);
    dyn.tape.visible = dyn.tapeHead.visible = true; dyn.tape.scale.y = h; dyn.tapeT.repeat.y = h / 4; dyn.tapeHead.position.y = h;
    if (h1 >= TOPY - .2 && t < T.sayiliyor + .3) { dyn.c585.visible = true; dyn.c585.position.set(16.6, TOPY, .5); dyn.c585.scale.setScalar(Math.max(.02, pop(t, T.olc + .4)) * 1.4); }
    if (t > T.sayiliyor + .3) { dyn.c828.visible = true; dyn.c828.position.set(16.6, TOPY + NH - 5.5, .5); dyn.c828.scale.setScalar(Math.max(.02, pop(t, T.sayiliyor + .3)) * 1.4); }
  }
  if (t >= T.l15 && t < T.l16) {
    dyn.brk.visible = true;
    if (t > T.gosteris - .06) { dyn.cGost.visible = true; dyn.cGost.position.set(3.9, TOPY + NH * .5, .5); dyn.cGost.scale.setScalar(Math.max(.02, pop(t, T.gosteris - .06))); dyn.cGost.position.x = -3.9; }
  }

  // ---- görünüm
  let key = dyn.keys[0]; for (const k of dyn.keys) if (k.t - (k.dur || 0) / 2 <= t) key = k;
  const f = key.wide ? { focus: 60, coc: .25, range: 70 } : key.deep ? { focus: key.foc, coc: .7, range: 14 } : { focus: key.foc || 7, coc: 1.9, range: 5 };
  return { captions: true, ...f, sat: 1.2, lift: [.07, .065, .1], bloom: .5, vignette: .16, contrast: 1.08, tint: [1.02, 1.0, .98], blur: cp.moving > .15 ? 6 : 0 };
}

export function overlay(g, t, ctx) {
  kapakYazisi(g, t, ctx.W, ctx.H, { dev: 'burj khalifa', alt: 'tepesinde ne var?', until: T.tepesi + .08, fade: .25 });
}
