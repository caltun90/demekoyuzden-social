// Saçlar neden beyazlar? (19:00 Short, 2 Aralık 2026). Yeni görünüm + viral iskelet v1.
// Dünya: (A) berber dükkânı (koltuk, pencere, takvim, berber direği, dede fotoğrafı), x = 0
//        (B) kesit: saç derisinin içi (kıl kökleri, boya hücreleri, yedek hücre cebi), x = 60
//        (C) mürekkebi biten yazıcı, x = 120
// Üçlü tırmanma: tek tel ("Koparırım, biter!"), on tel ("Boyarım, biter!"), şakaklar bembeyaz (berber susar, kendi bıyığına bakar: kırılma).
// Döngü: son plan ilk planın kadrajı (kesit).
import * as THREE from 'three';
import { woodTex, painted, flat, rng } from '/engine/src/paint.js';
import { Toon, Arm3D, PLUM, flap, blinkAt } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { glow } from '/engine/src/fx.js';
import { kapakFontlari, kapakYazisi } from '/lib/kapak.js';
import { Parcaciklar } from '/engine/src/parcacik.js';

export const NAME = '2026-12-02-beyaz-sac';
export const FPS = 30;
export let DUR = 32;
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
    if (/Box|Cylinder|Extrude|Lathe|Sphere|Cone/.test(o.geometry.type) && !o.userData.noShadow) o.castShadow = true;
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
const ball = (g, r, mat, x, y, z, sy = 1) => { const m = new THREE.Mesh(new THREE.SphereGeometry(r, 20, 14), mat); m.scale.y = sy; m.position.set(x, y, z); g.add(m); return m; };

// ---------------------------------------------------------------- sabitler
const BX = 60, PX = 120, WALLZ = -2.6, CHZ = -.8, SENY = .215, BROWN = '#5a3a28', WHITE = '#f6f6fa';
const FOL = [-3.8, -1.9, 0, 1.9, 3.8], HTOP = 1.35, HROOT = -1.3, BY = -1.6;

// ---------------------------------------------------------------- peruk (sen'in saçı; aşamaya göre beyaz teller)
function wigTex(stage) {
  return canvasTex(512, 384, (c, w, h) => {
    const cx = 256, cy = 350, a = 214, b = 200, base = stage === 4 ? '#1e1620' : BROWN, R = rng(9);
    c.save(); c.beginPath(); c.moveTo(0, 0); c.lineTo(w, 0); c.lineTo(w, cy - 30); c.quadraticCurveTo(cx, cy - 175, 0, cy - 30); c.closePath(); c.clip();
    c.beginPath(); c.ellipse(cx, cy, a * 1.05, b * 1.06, 0, 0, 6.29); c.fillStyle = base; c.fill();
    if (stage === 3) { c.save(); c.beginPath(); c.ellipse(cx, cy, a * 1.05, b * 1.06, 0, 0, 6.29); c.clip(); c.fillStyle = WHITE; c.fillRect(0, 0, cx - 105, h); c.fillRect(cx + 105, 0, w, h); c.restore(); }
    if (stage === 4) { c.strokeStyle = 'rgba(255,255,255,.35)'; c.lineWidth = 14; c.lineCap = 'round'; c.beginPath(); c.arc(cx, cy, a * .82, -2.2, -1.5); c.stroke(); }
    c.beginPath(); c.ellipse(cx, cy, a * 1.05, b * 1.06, 0, 0, 6.29); c.strokeStyle = PLUM; c.lineWidth = 11; c.stroke();
    c.restore();
    c.strokeStyle = PLUM; c.lineWidth = 9; c.beginPath(); c.moveTo(w, cy - 30); c.quadraticCurveTo(cx, cy - 175, 0, cy - 30); c.stroke();
    const N = 23, W10 = [1, 3, 6, 8, 10, 12, 14, 17, 19, 21]; c.lineCap = 'round';
    for (let i = 0; i < N; i++) {
      const ang = -1.2 + i * (2.4 / (N - 1)), j = (R() - .5) * .5, one = stage === 1 && i === 11;
      const white = one || (stage === 2 && W10.includes(i)) || (stage === 3 && (Math.abs(ang) > .5 || i === 10 || i === 13));
      const len = one ? 118 : 44 + R() * 30, rx = cx + Math.sin(ang) * a * 1.0, ry = cy - Math.cos(ang) * b * 1.02;
      const tx = rx + Math.sin(ang + j) * len, ty = ry - Math.cos(ang + j) * len, mx = (rx + tx) / 2 + (one ? 26 : 0), my = (ry + ty) / 2;
      c.strokeStyle = PLUM; c.lineWidth = white ? 24 : 21; c.beginPath(); c.moveTo(rx, ry); c.quadraticCurveTo(mx, my, tx, ty); c.stroke();
      c.strokeStyle = white ? '#ffffff' : base; c.lineWidth = 12; c.beginPath(); c.moveTo(rx, ry); c.quadraticCurveTo(mx, my, tx, ty); c.stroke();
    }
  });
}

// ---------------------------------------------------------------- (A) berber dükkânı
function buildShop(scene) {
  const g = new THREE.Group(); scene.add(g);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(16, 10), painted(canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#f4efe4'; c.fillRect(0, 0, w, h); c.fillStyle = '#3fb0a8'; c.fillRect(0, 0, w / 2, h / 2); c.fillRect(w / 2, h / 2, w / 2, h / 2); }, [16, 10])));
  floor.rotation.x = -Math.PI / 2; floor.position.set(0, 0, 1); g.add(floor);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(16, 5), painted(canvasTex(1024, 512, (c, w, h) => {
    c.fillStyle = '#f7f0e2'; c.fillRect(0, 0, w, h); c.fillStyle = 'rgba(232,214,188,.6)'; for (let x = 0; x < w; x += 32) c.fillRect(x, 0, 6, h);
    c.fillStyle = '#2f9a98'; c.fillRect(0, h * .76, w, h * .24); c.fillStyle = 'rgba(20,80,84,.45)'; for (let x = 0; x < w; x += 64) c.fillRect(x, h * .78, 5, h * .22);
    c.fillStyle = '#ff6b5a'; c.fillRect(0, h * .735, w, h * .028); c.fillStyle = '#f4efe4'; c.fillRect(0, h * .763, w, h * .012);
  }))); wall.position.set(0, 2.5, WALLZ); g.add(wall);
  // pencere (ışık kaynağı)
  const win = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 1.5), new THREE.MeshBasicMaterial({ map: canvasTex(64, 128, (c, w, h) => { const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#7fc0f4'); gr.addColorStop(1, '#e4f4ff'); c.fillStyle = gr; c.fillRect(0, 0, w, h); }) })); win.position.set(-2.75, 2.15, WALLZ + .02); g.add(win);
  for (const [w, h, x, y] of [[1.46, .08, 0, .79], [1.46, .08, 0, -.79], [.08, 1.66, -.69, 0], [.08, 1.66, .69, 0], [.05, 1.5, 0, 0], [1.3, .05, 0, 0]]) box(g, w, h, .07, flat('#f4efe4'), -2.75 + x, 2.15 + y, WALLZ + .04);
  glow(scene, [-2.75, 2.15, WALLZ + .3], '#dff0ff', 3.2, .45);
  // takvim
  box(g, .5, .62, .03, flat('#ffffff'), .45, 2.5, WALLZ + .03); box(g, .5, .14, .035, flat('#e2463f'), .45, 2.74, WALLZ + .035);
  for (const dx of [-.14, .14]) cyl(g, .02, .02, .08, flat('#8894ac'), .45 + dx, 2.82, WALLZ + .05, 8);
  { const lines = new THREE.Mesh(new THREE.PlaneGeometry(.4, .38), new THREE.MeshBasicMaterial({ map: canvasTex(128, 128, (c, w, h) => { c.fillStyle = '#ffffff'; c.fillRect(0, 0, w, h); c.fillStyle = '#c9cede'; for (let r = 0; r < 4; r++) for (let q = 0; q < 5; q++) c.fillRect(8 + q * 24, 10 + r * 30, 16, 16); c.fillStyle = '#e2463f'; c.fillRect(8 + 2 * 24, 10 + 30, 16, 16); }) })); lines.position.set(.45, 2.42, WALLZ + .05); g.add(lines); }
  dyn.pages = Array.from({ length: 9 }, () => { const m = new THREE.Mesh(new THREE.PlaneGeometry(.42, .46), new THREE.MeshBasicMaterial({ color: '#ffffff', side: THREE.DoubleSide })); m.layers.set(1); m.visible = false; scene.add(m); return m; });
  // berber direği, tezgâh, şişeler
  dyn.poleTex = canvasTex(64, 256, (c, w, h) => { c.fillStyle = '#ffffff'; c.fillRect(0, 0, w, h); for (let y = -h; y < h * 2; y += 128) { c.fillStyle = '#e2463f'; c.beginPath(); c.moveTo(0, y); c.lineTo(w, y - 48); c.lineTo(w, y - 16); c.lineTo(0, y + 32); c.closePath(); c.fill(); c.fillStyle = '#2b6fc8'; c.beginPath(); c.moveTo(0, y + 64); c.lineTo(w, y + 16); c.lineTo(w, y + 48); c.lineTo(0, y + 96); c.closePath(); c.fill(); } }, [1, 1]);
  cyl(g, .1, .1, .7, new THREE.MeshLambertMaterial({ map: dyn.poleTex }), 1.75, 2.15, WALLZ + .2, 18);
  for (const y of [1.76, 2.54]) cyl(g, .13, .13, .09, flat('#8894ac'), 1.75, y, WALLZ + .2, 16); ball(g, .1, flat('#8894ac'), 1.75, 2.64, WALLZ + .2);
  box(g, 2.4, .85, .55, painted(woodTex({ base: '#c89058', plank: 96, rep: [2, 1] })), 2.6, .425, WALLZ + .3); box(g, 2.5, .06, .62, flat('#f4efe4'), 2.6, .88, WALLZ + .32);
  [['#3fb0a8', .1, .3], ['#ff6b5a', .08, .22], ['#f0b83a', .09, .34], ['#8a5ab8', .07, .2], ['#2b6fc8', .09, .28]].forEach(([c, r, h], k) => { cyl(g, r, r, h, flat(c), 1.75 + k * .34, .91 + h / 2, WALLZ + .32, 12); cyl(g, r * .45, r * .45, .08, flat('#f4efe4'), 1.75 + k * .34, .95 + h, WALLZ + .32, 10); });
  // dede fotoğrafı (10. satır)
  box(g, .86, 1.0, .05, flat('#a8703c'), -1.15, 2.02, WALLZ + .03);
  const ph = new THREE.Mesh(new THREE.PlaneGeometry(.72, .86), new THREE.MeshBasicMaterial({ map: canvasTex(288, 344, (c, w, h) => {
    c.fillStyle = '#e9dcc4'; c.fillRect(0, 0, w, h); const cx = w / 2, cy = h * .5;
    c.fillStyle = '#8a9ab8'; c.strokeStyle = PLUM; c.lineWidth = 7; c.beginPath(); c.roundRect(cx - 62, cy + 70, 124, 130, 40); c.fill(); c.stroke();
    c.fillStyle = '#ffffff'; c.beginPath(); c.ellipse(cx, cy, 86, 80, 0, 0, 6.29); c.fill(); c.stroke();
    c.lineCap = 'round'; for (let i = 0; i < 13; i++) { const a = -1.2 + i * .2, rx = cx + Math.sin(a) * 86, ry = cy - Math.cos(a) * 80; c.strokeStyle = PLUM; c.lineWidth = 13; c.beginPath(); c.moveTo(rx, ry); c.lineTo(rx + Math.sin(a) * 26, ry - Math.cos(a) * 26); c.stroke(); c.strokeStyle = '#ffffff'; c.lineWidth = 7; c.beginPath(); c.moveTo(rx, ry); c.lineTo(rx + Math.sin(a) * 26, ry - Math.cos(a) * 26); c.stroke(); }
    c.fillStyle = PLUM; for (const s of [-1, 1]) { c.beginPath(); c.ellipse(cx + s * 26, cy - 8, 8, 12, 0, 0, 6.29); c.fill(); }
    c.fillStyle = '#ffffff'; c.strokeStyle = PLUM; c.lineWidth = 6; c.beginPath(); c.moveTo(cx - 44, cy + 26); c.quadraticCurveTo(cx, cy + 6, cx + 44, cy + 26); c.quadraticCurveTo(cx, cy + 50, cx - 44, cy + 26); c.fill(); c.stroke();
  }) })); ph.position.set(-1.15, 2.02, WALLZ + .06); g.add(ph);
  // berber koltuğu
  const red = flat('#d8483f'), chrome = flat('#c9d0de');
  cyl(g, .34, .4, .08, chrome, 0, .04, CHZ, 20); cyl(g, .07, .07, .4, chrome, 0, .26, CHZ, 12);
  box(g, .72, .12, .62, red, 0, .46, CHZ); box(g, .66, .95, .12, red, 0, 1.0, CHZ - .34); box(g, .34, .2, .1, red, 0, 1.58, CHZ - .34);
  for (const s of [-1, 1]) { box(g, .08, .06, .5, chrome, s * .4, .74, CHZ); box(g, .06, .24, .06, chrome, s * .4, .6, CHZ + .2); }
  box(g, .5, .05, .2, chrome, 0, .2, CHZ + .45);
  // tavan lambası
  const lamp = new THREE.Mesh(new THREE.ConeGeometry(.3, .26, 18, 1, true), new THREE.MeshLambertMaterial({ color: '#ff6b5a', side: THREE.DoubleSide })); lamp.position.set(-.9, 3.5, -1.2); g.add(lamp);
  glow(scene, [-.9, 3.36, -1.2], '#ffe2a8', 1.6, .7); const pl = new THREE.PointLight('#ffe2b0', 4, 8, 1.5); pl.position.set(-.5, 3.1, .2); scene.add(pl);
  shadows(g); floor.castShadow = false;
  // sen'in peruğu
  dyn.wigs = [0, 1, 2, 3, 4].map(wigTex);
  dyn.wig = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: dyn.wigs[0], transparent: true, depthWrite: false })); dyn.wig.layers.set(1); dyn.wig.renderOrder = 12; scene.add(dyn.wig);
  // cımbız ve boya fırçası
  dyn.twz = new THREE.Group(); for (const s of [-1, 1]) { const b = box(dyn.twz, .014, .2, .02, flat('#c9d0de'), s * .018, -.1, 0); b.rotation.z = s * .09; } dyn.twz.layers.set(1); scene.add(dyn.twz);
  dyn.brush = new THREE.Group(); box(dyn.brush, .035, .22, .03, flat('#f0b83a'), 0, .06, 0); box(dyn.brush, .08, .08, .035, flat('#1e1620'), 0, -.09, 0); scene.add(dyn.brush);
}

// ---------------------------------------------------------------- (B) kesit: saç derisinin içi
function cellsTex(tired) {
  return canvasTex(360, 270, (c, w, h) => {
    const blob = (x, y, r, k) => {
      c.fillStyle = tired ? '#b7b2c2' : '#8a5230'; c.strokeStyle = PLUM; c.lineWidth = r * .13; c.beginPath();
      for (let q = 0; q <= 24; q++) { const a = q / 24 * 6.283, rr = r * (1 + .07 * Math.sin(a * 5 + k)); q ? c.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr) : c.moveTo(x + rr, y); }
      c.closePath(); c.fill(); c.stroke(); c.lineCap = 'round';
      if (tired) {
        c.lineWidth = r * .11; for (const s of [-1, 1]) { c.beginPath(); c.arc(x + s * r * .34, y - r * .12, r * .16, .3, 2.84); c.stroke(); }
        c.beginPath(); c.arc(x, y + r * .42, r * .12, 0, 6.29); c.stroke();
        c.fillStyle = '#6a6488'; c.font = `800 ${r * .6}px Kapak, sans-serif`; c.fillText('z', x + r * .7, y - r * .75); c.font = `800 ${r * .4}px Kapak, sans-serif`; c.fillText('z', x + r * 1.1, y - r * 1.15);
      } else {
        for (const s of [-1, 1]) { c.fillStyle = '#ffffff'; c.beginPath(); c.arc(x + s * r * .34, y - r * .15, r * .22, 0, 6.29); c.fill(); c.fillStyle = PLUM; c.beginPath(); c.arc(x + s * r * .34, y - r * .12, r * .11, 0, 6.29); c.fill(); }
        c.strokeStyle = '#ffffff'; c.lineWidth = r * .12; c.beginPath(); c.arc(x, y + r * .18, r * .34, .35, 2.8); c.stroke();
      }
    };
    blob(w * .24, h * .64, h * .2, 1); blob(w * .52, h * .4, h * .23, 2); blob(w * .78, h * .66, h * .19, 3);
  });
}
function buildSkin(scene) {
  const g = new THREE.Group(); g.position.x = BX; scene.add(g);
  const bd = new THREE.Mesh(new THREE.PlaneGeometry(60, 30), new THREE.MeshBasicMaterial({ map: canvasTex(64, 256, (c, w, h) => { const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#7fcfc8'); gr.addColorStop(.6, '#c4ece6'); gr.addColorStop(1, '#e8f8f4'); c.fillStyle = gr; c.fillRect(0, 0, w, h); }), fog: false })); bd.position.set(0, 8, -9); g.add(bd);
  const st = canvasTex(512, 512, (c, w, h) => {
    c.fillStyle = '#fde4d6'; c.fillRect(0, 0, w, h); c.fillStyle = '#f2b6a4'; c.fillRect(0, 0, w, h * .045); c.fillStyle = '#f8ccba'; c.fillRect(0, h * .045, w, h * .02);
    const R = rng(4); for (let i = 0; i < 160; i++) { c.fillStyle = R() < .5 ? 'rgba(244,190,172,.3)' : 'rgba(255,246,240,.6)'; c.beginPath(); c.ellipse(R() * w, h * .08 + R() * h * .5, 4 + R() * 14, 3 + R() * 7, 0, 0, 6.29); c.fill(); }
    c.fillStyle = '#fbe9b8'; c.fillRect(0, h * .6, w, h * .4); for (let i = 0; i < 90; i++) { c.fillStyle = R() < .5 ? '#f8dc9c' : '#fdf0cc'; c.strokeStyle = 'rgba(214,170,96,.5)'; c.lineWidth = 3; c.beginPath(); c.arc(R() * w, h * .62 + R() * h * .38, 14 + R() * 16, 0, 6.29); c.fill(); c.stroke(); }
  });
  const skin = new THREE.Mesh(new THREE.BoxGeometry(22, 7, 4), [flat('#f8ccba'), flat('#f8ccba'), flat('#f6c2ae'), flat('#fbe9b8'), painted(st), flat('#f8ccba')]); skin.position.set(0, -3.5, -2); skin.receiveShadow = true; g.add(skin);
  const sh = new THREE.Shape(); sh.moveTo(-.3, 0); sh.lineTo(-.3, BY + .632); sh.absarc(0, BY, .7, 2.014, 1.128, false); sh.lineTo(.3, 0); sh.closePath();
  const sg = new THREE.ShapeGeometry(sh, 24), pocket = new THREE.CircleGeometry(.22, 20), inner = new THREE.CircleGeometry(.57, 32), pin = new THREE.CircleGeometry(.14, 16);
  dyn.fol = FOL.map((x, i) => {
    const f = { x };
    const s = new THREE.Mesh(sg, flat('#ee9d92')); s.position.set(x, 0, .012); g.add(s);
    const pk = new THREE.Mesh(pocket, flat('#ee9d92')); pk.position.set(x + .42, -.5, .012); g.add(pk); const pi = new THREE.Mesh(pin, flat('#fbe6da')); pi.position.set(x + .44, -.5, .02); g.add(pi);
    const inn = new THREE.Mesh(inner, flat('#fbe6da')); inn.position.set(x, BY, .02); g.add(inn);
    f.brown = cyl(g, .16, .16, 1, flat(BROWN), x, 0, 0, 14); f.white = cyl(g, .16, .16, 1, flat(WHITE), x, 0, 0, 14);
    f.happy = new THREE.Mesh(new THREE.PlaneGeometry(1.12, .84), new THREE.MeshBasicMaterial({ map: dyn.cellH, transparent: true, depthWrite: false })); f.happy.position.set(x, BY - .08, .2); f.happy.layers.set(1); g.add(f.happy);
    f.tired = new THREE.Mesh(new THREE.PlaneGeometry(1.12, .84), new THREE.MeshBasicMaterial({ map: dyn.cellT, transparent: true, depthWrite: false })); f.tired.position.set(x, BY - .08, .21); f.tired.layers.set(1); g.add(f.tired);
    f.drops = [0, 1, 2].map(() => { const d = new THREE.Mesh(new THREE.CircleGeometry(.06, 12), new THREE.MeshBasicMaterial({ color: '#8a5230' })); d.layers.set(1); g.add(d); return d; });
    return f;
  });
  shadows(g); skin.castShadow = false;
}
function setHair(f, b) {              // b: sınır; altı beyaz (boyasız), üstü kahverengi
  b = Math.max(HROOT, Math.min(HTOP, b));
  const hw = b - HROOT, hb = HTOP - b;
  f.white.visible = hw > .02; f.white.scale.y = Math.max(.02, hw); f.white.position.y = HROOT + hw / 2;
  f.brown.visible = hb > .02; f.brown.scale.y = Math.max(.02, hb); f.brown.position.y = b + hb / 2;
}

// ---------------------------------------------------------------- (C) yazıcı
function buildPrinter(scene) {
  const g = new THREE.Group(); g.position.x = PX; scene.add(g);
  const bw = new THREE.Mesh(new THREE.PlaneGeometry(30, 14), painted(canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#fbe9c8'; c.fillRect(0, 0, w, h); c.fillStyle = '#f6d9a8'; for (let y = 16; y < h; y += 64) for (let x = (y / 64 % 2) * 32 + 16; x < w; x += 64) { c.beginPath(); c.arc(x, y, 7, 0, 6.29); c.fill(); } }, [15, 7]))); bw.position.set(0, 5, -1.8); g.add(bw);
  box(g, 12, .16, 4, painted(woodTex({ base: '#c89058', plank: 96, rep: [4, 1] })), 0, .78, .4); box(g, 12, .7, .1, flat('#a8703c'), 0, .43, 2.35);
  box(g, 1.3, .5, .95, flat('#eef1f8'), 0, 1.11, 0); box(g, 1.34, .1, .99, flat('#8894ac'), 0, 1.39, 0); box(g, 1.0, .04, .12, flat('#34304a'), 0, 1.02, .48);
  box(g, 1.0, .04, .62, flat('#c9d0de'), 0, .9, .78); { const tr = box(g, .9, .5, .03, flat('#ffffff'), 0, 1.6, -.4); tr.rotation.x = -.25; }
  // yüz
  dyn.pface = new THREE.Mesh(new THREE.PlaneGeometry(.5, .22), new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false })); dyn.pface.position.set(-.2, 1.2, .485); dyn.pface.layers.set(1); g.add(dyn.pface);
  dyn.pfaces = [false, true].map(sad => canvasTex(250, 110, (c, w, h) => { c.fillStyle = PLUM; for (const s of [-1, 1]) { c.beginPath(); c.ellipse(w / 2 + s * 52, h * .36, 13, sad ? 13 : 17, 0, 0, 6.29); c.fill(); } c.strokeStyle = PLUM; c.lineWidth = 9; c.lineCap = 'round'; c.beginPath(); if (sad) c.arc(w / 2, h * .98, 30, 3.7, 5.72); else c.arc(w / 2, h * .42, 30, .5, 2.64); c.stroke(); }));
  // mürekkep göstergesi
  box(g, .16, .36, .02, flat('#34304a'), .45, 1.12, .48); dyn.ink = box(g, .1, .3, .02, new THREE.MeshBasicMaterial({ color: '#ff5a8a' }), .45, 1.12, .495); dyn.ink.userData.noShadow = true;
  // sayfalar
  const printed = canvasTex(320, 220, (c, w, h) => { c.fillStyle = '#ffffff'; c.fillRect(0, 0, w, h); c.fillStyle = '#7fc0f4'; c.fillRect(14, 14, w - 28, h * .5); c.fillStyle = '#ffd23a'; c.beginPath(); c.arc(w * .76, h * .24, 26, 0, 6.29); c.fill(); c.fillStyle = '#3fbf7a'; c.beginPath(); c.moveTo(14, h * .56); c.lineTo(w * .3, h * .2); c.lineTo(w * .52, h * .56); c.closePath(); c.fill(); c.fillStyle = '#e2463f'; c.fillRect(14, h * .66, w * .6, 14); c.fillStyle = '#34304a'; c.fillRect(14, h * .78, w * .8, 10); c.fillRect(14, h * .88, w * .5, 10); });
  dyn.sheets = [printed, null].map((tx, k) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(.8, .55), new THREE.MeshLambertMaterial(tx ? { map: tx } : { color: '#ffffff' })); m.rotation.x = -1.12; m.receiveShadow = true; g.add(m); return m; });
  shadows(g); bw.castShadow = false;
}

export const LOOK = {
  sen: { body: 'sit', cloth: '#d6ecf6', pattern: 'stripes', height: 1.45, headW: 276, headH: 258 },
  berber: { hair: '#2a1c18', mustache: '#2a1c18', cloth: '#f4f6fa', buttons: '#2b6fc8', collar: true, pocket: true, height: 1.8, headW: 292, headH: 266 },
  berber2: { hair: '#c4c8d6', mustache: '#c9cdda', cloth: '#f4f6fa', buttons: '#2b6fc8', collar: true, pocket: true, height: 1.8, headW: 292, headH: 266 },
};

const WIDEK = { pos: [BX, .3, 13], look: [BX, -.2, 0], fov: 46 };
function cameraPath() {
  const keys = [
    { t: 0, ...WIDEK, creep: .05, drift: 0 },
    { t: 1.4, dur: 1.15, pos: [BX, 0, 9.4], look: [BX, -.5, 0], fov: 46, creep: .25, drift: .01 },                          // hızlı itme: beyaz telin kökü
    { t: T.berber1 + .12, dur: .3, move: 'whip', pos: [.35, 1.5, 4.6], look: [.35, 1.42, CHZ], fov: 46, creep: .3, drift: .02 },
    { t: T.aynada + .2, dur: .45, pos: [.02, 1.62, 1.95], look: [0, 1.62, CHZ], fov: 40, creep: .3, drift: .01 },
    { t: T.berber2 + .08, dur: .28, move: 'whip', pos: [.5, 1.52, 3.6], look: [.5, 1.47, CHZ], fov: 46, creep: .25, drift: .02 },
    { t: T.bir2 + .25, dur: .4, pos: [.48, 1.62, 3.9], look: [.48, 1.62, CHZ], fov: 46, creep: .25, drift: .02 },
    { t: T.sakak + .15, dur: .4, pos: [.02, 1.6, 2.15], look: [0, 1.58, CHZ], fov: 40, creep: .3, drift: .01 },
    { t: T.berber3 + .1, dur: .28, move: 'whip', pos: [.98, 1.62, 2.05], look: [.98, 1.6, -.7], fov: 40, creep: .35, drift: 0 },
    { t: T.cunku + .12, dur: .35, move: 'whip', pos: [BX, 0, 7.2], look: [BX, -.3, 0], fov: 46, creep: .15, drift: .01 },
    { t: T.her + .2, dur: .5, pos: [BX - 1.9, -1.75, 3.9], look: [BX - 1.9, -1.8, 0], fov: 44, creep: .3, drift: .005 },
    { t: T.yasla + .1, dur: .3, move: 'whip', pos: [BX + 2.0, -1.4, 4.7], look: [BX + 2.0, -1.45, 0], fov: 44, creep: .25, drift: .005 },
    { t: T.gelmiyor + .3, dur: .4, pos: [BX + 1.9, -.3, 6.4], look: [BX + 1.9, -.6, 0], fov: 44, creep: .2, drift: .01 },
    { t: T.tipki + .1, dur: .35, move: 'whip', pos: [PX, 2.0, 4.6], look: [PX, 1.12, .4], fov: 40, creep: .25, drift: .01 },
    { t: T.ne + .3, dur: .35, move: 'whip', pos: [-.4, 1.62, 3.4], look: [-.4, 1.66, -1.5], fov: 44, creep: .3, drift: .01 },
    { t: T.yani + .2, dur: .4, move: 'whip', ...WIDEK, creep: .2, drift: 0 },                                                  // döngü: ilk planın kadrajı
  ];
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(T.pluck, .3); cp.kick(T.sakak + .05, .35);
  return cp;
}

export async function setup(ctx) {
  W = wordTimes(ctx.words);
  const last = ctx.words[ctx.words.length - 1];
  DUR = Math.ceil((last.end + .45) * FPS) / FPS;
  T = { berber1: W('Berber'), aynada: W('aynada'), tek: W('tek'), berber2: W('Berber', 2), guluyor: W('gülüyor'), kopar: W('Koparırım'), pluck: W('biter') + .12,
    bir2: W('Bir', 2), on: W('on'), olmus: W('olmuş'), boyar: W('Boyarım'), dyed: W('biter', 2) + .15, bir3: W('Bir', 3), sakak: W('şakakların'), bembeyaz: W('bembeyaz'),
    berber3: W('Berber', 3), susuyor: W('susuyor'), kendi: W('kendi'), cunku: W('Çünkü'), sonradan: W('sonradan'), kokten: W('kökten'), cikiyor: W('çıkıyor'),
    her: W('Her'), boya: W('boya'), yasla: W('Yaşla'), yorul: W('yoruluyor'), yenileri: W('yenileri'), gelmiyor: W('gelmiyor'),
    tipki: W('Tıpkı'), murekkep: W('mürekkebi'), biten: W('biten'), kagit: W('kâğıt'), cikiyor2: W('çıkıyor', 2), bos: W('boş'),
    ne: W('Ne'), genler: W('genlerin'), belir: W('belirliyor'), yani: W('Yani'), dogu: W('doğuyor'), end: last.end };
  T.hookEnd = T.berber1 - .08;
  const { scene } = ctx;
  scene.background = new THREE.Color('#c4ece6');
  await kapakFontlari();
  dyn.cards = []; dyn.cellH = cellsTex(false); dyn.cellT = cellsTex(true);
  buildShop(scene); buildSkin(scene); buildPrinter(scene);
  const L = new THREE.Group(); L.add(new THREE.HemisphereLight('#dfeaff', '#c8b8b0', 1.9));
  const sun = new THREE.DirectionalLight('#fff0dc', 2.7); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -9, right: 9, top: 9, bottom: -9, near: 1, far: 60 }); sun.shadow.bias = -.0008; sun.shadow.radius = 3; L.add(sun); L.add(sun.target); scene.add(L);
  dyn.sun = sun; dyn.sunDir = V(9, -13, -14).normalize();
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  dyn.arm = new Arm3D(scene, cast.berber);
  dyn.xcard = card(scene, .6, .6, (c, w, h) => {
    c.strokeStyle = PLUM; c.lineWidth = w * .09; c.lineCap = 'round'; c.beginPath(); c.moveTo(w * .86, h * .14); c.quadraticCurveTo(w * .7, h * .6, w * .26, h * .8); c.stroke(); c.beginPath(); c.moveTo(w * .2, h * .56); c.lineTo(w * .2, h * .84); c.lineTo(w * .48, h * .9); c.stroke();
    c.strokeStyle = '#e2463f'; c.lineWidth = w * .1; for (const s of [-1, 1]) { c.beginPath(); c.moveTo(w * .56 - s * w * .15, h * .32); c.lineTo(w * .56 + s * w * .15, h * .62); c.stroke(); }
  });
  dyn.dna = card(scene, .5, .9, (c, w, h) => {
    c.lineCap = 'round'; const P = (k, s) => [w / 2 + s * Math.sin(k / 12 * Math.PI * 3) * w * .32, h * .06 + k / 12 * h * .88];
    c.strokeStyle = PLUM; c.lineWidth = w * .05; for (let k = 0; k <= 12; k++) { const a = P(k, 1), b = P(k, -1); c.beginPath(); c.moveTo(...a); c.lineTo(...b); c.stroke(); }
    for (const [s, col] of [[1, '#ff6b5a'], [-1, '#2b6fc8']]) { c.strokeStyle = PLUM; c.lineWidth = w * .17; c.beginPath(); for (let k = 0; k <= 48; k++) { const p = P(k / 4, s); k ? c.lineTo(...p) : c.moveTo(...p); } c.stroke(); c.strokeStyle = col; c.lineWidth = w * .1; c.stroke(); }
  }, { pw: 300 });
  PF = new Parcaciklar(scene);
  PF.ekle('parilti', { t: T.bembeyaz, pos: [0, 1.72, CHZ + .25], sure: .9, olcek: .5 });
  dyn.cam = cameraPath();
  const cue = (t, type, extra = {}) => CUES.push({ t: +t.toFixed(3), type, ...extra });
  cue(.05, 'rise', { dur: 1.1 }); cue(T.berber1 - .1, 'whoosh'); cue(T.aynada, 'rise', { dur: .4 }); cue(T.tek, 'lock'); cue(T.berber2 - .05, 'whoosh'); cue(T.guluyor, 'laugh', { dur: .7 });
  cue(T.pluck, 'cut'); cue(T.bir2, 'scrape', { dur: .5 }); cue(T.on, 'lock'); cue(T.olmus + .1, 'laugh', { dur: .9 }); cue(T.boyar + .3, 'scrape', { dur: .7 }); cue(T.dyed, 'lock');
  cue(T.bir3, 'scrape', { dur: .7 }); cue(T.sakak, 'boom'); cue(T.bembeyaz, 'shimmer'); cue(T.berber3 - .08, 'whoosh'); cue(T.kendi, 'cut');
  cue(T.cunku - .1, 'whoosh'); cue(T.kokten - .1, 'rise', { dur: 1.0 }); cue(T.her + .1, 'rise', { dur: .5 }); cue(T.boya, 'shimmer'); cue(T.yasla - .1, 'whoosh'); cue(T.yorul + .1, 'wind', { dur: .8 });
  cue(T.yenileri + .1, 'cut'); cue(T.tipki - .1, 'whoosh'); cue(T.biten, 'lock'); cue(T.kagit, 'scrape', { dur: .7 }); cue(T.bos, 'boom'); cue(T.ne - .1, 'whoosh'); cue(T.genler, 'shimmer');
  cue(T.yani - .05, 'whoosh'); cue(T.dogu, 'boom');
}

const TA = [1, .985, .96], LITA = { lit: -1, shade: '#d9dcf4', rim: { color: '#dff0ff', a: .3 } };
const fit = (cam, ref) => Math.tan(cam.fov * Math.PI / 360) / Math.tan(ref * Math.PI / 360);
export function frame(t, ctx) {
  const { cam, env } = ctx;
  const cp = dyn.cam.apply(cam, t);
  PF.guncelle(t);
  const bl = (seed, ...swaps) => blinkAt(t, seed, swaps, FPS);
  for (const c of Object.values(cast)) c.hide();
  for (const m of dyn.cards) { m.visible = false; m.quaternion.copy(cam.quaternion); }
  dyn.arm.hide(); dyn.twz.visible = dyn.brush.visible = false;
  const cx = cam.position.x, cy = cam.position.y, fin = t >= T.yani + .02;
  dyn.sun.position.set(cx - 9, cy + 13, 14); dyn.sun.target.position.set(cx, cy, -1); dyn.sun.target.updateMatrixWorld();
  dyn.poleTex.offset.y = t * .45;
  const shopA = t >= T.hookEnd && t < T.cunku - .05, shopB = t >= T.ne + .1 && !fin, inShop = shopA || shopB;
  let focus = V(cx, cy, 0);

  // ---------------- (A) berber dükkânı
  // takvim sayfaları
  dyn.pages.forEach((m, i) => {
    let on = false;
    for (const [t0, n] of [[T.bir2 - .05, 3], [T.bir3 - .05, 9]]) {
      const u = (t - t0 - i * .045) / .6; if (i >= n || u <= 0 || u >= 1) continue; on = true;
      m.position.set(.45 + Math.sin(i * 2.4) * .7 * u, 2.42 + .35 * u - u * u * 1.1 + (i % 3) * .08 * u, WALLZ + .08 + u * .5); m.rotation.set(u * 4 + i, u * 3, i * .7 + u * 2);
    }
    m.visible = on && inShop;
  });
  const stage = t < T.tek ? 0 : t < T.pluck ? 1 : t < T.on ? 0 : t < T.dyed ? 2 : t < T.sakak ? 4 : 3;
  if (inShop) {
    const sen = cast.sen;
    sen.show(); sen.place(0, SENY, CHZ + .06, cam, TA); sen.castFrom(dyn.sunDir, true);
    const ouch = t > T.pluck && t < T.pluck + .7;
    let sx = { expr: 'neutral', look: .05, lookY: 0 };
    if (shopB) sx = t > T.belir - .1 ? { expr: 'neutral', look: 0, lookY: 0, lid: .2 } : { expr: 'surprised', look: -.6, lookY: -.55 };
    else if (t < T.aynada) sx = { expr: 'smile', look: .1 };
    else if (t < T.berber2) sx = { expr: t > T.tek ? 'surprised' : 'focused', look: 0, lookY: t > T.tek ? -.55 : 0 };
    else if (t < T.bir2) sx = { expr: ouch ? 'surprised' : t > T.pluck ? 'worried' : 'worried', look: .45, lookY: -.2, sweat: ouch ? 1 : 0 };
    else if (t < T.bir3) sx = { expr: t > T.dyed ? 'smile' : t > T.on ? 'worried' : 'neutral', look: t > T.on ? .4 : .1, lookY: t > T.on && t < T.dyed ? -.5 : 0, sweat: t > T.on && t < T.boyar ? .8 : 0 };
    else sx = { expr: t > T.sakak ? 'surprised' : 'smile', look: 0, lookY: t > T.sakak ? -.3 : 0 };
    sen.draw({ ...sx, armL: [10, 4], armR: [10, 4], blink: bl(3, T.tek, T.pluck, T.on, T.dyed, T.sakak, T.belir), ...LITA });
    // peruk
    const wm = dyn.wig, k = sen.px;
    wm.visible = true; wm.material.map = dyn.wigs[shopB ? 3 : stage];
    const pulse = 1 + [T.tek, T.pluck, T.on, T.dyed, T.sakak].reduce((a, x) => Math.max(a, t >= x && t < x + .3 ? Math.sin((t - x) / .3 * Math.PI) * .09 : 0), 0);
    wm.position.copy(sen.toWorld(0, 98.2, .03)); wm.quaternion.copy(sen.mesh.quaternion); wm.scale.set(330 * k * pulse, 247.5 * k * pulse, 1);
    const top = sen.toWorld(4, 20, .06);
    // berber
    if (shopA) {
      const old = t >= T.sakak - .02, B = old ? cast.berber2 : cast.berber, bz = -.7;
      B.show(); B.place(.98, 0, bz, cam, TA); B.castFrom(dyn.sunDir, true);
      let bx;
      if (old) {
        const lk = t > T.kendi - .1;
        bx = { expr: 'surprised', look: lk ? 0 : -.5, lookY: lk ? .25 : 0, mouth: 0, sweat: t > T.susuyor ? .9 : 0, armR: lk ? [150, -128] : [16, 8], armL: [16, 8], lean: 0, blink: t > T.berber3 ? 0 : bl(5) };
      } else if (t < T.berber2 - .05) bx = { expr: 'smile', look: -.5, armL: [16, 8], armR: [16, 8], blink: bl(5) };
      else if (t < T.bir2) {
        const lau = t > T.guluyor - .05 && t < T.kopar - .1, say = t > T.kopar - .05 && t < T.pluck + .25, go = ramp(t, T.kopar, T.pluck - .1), yank = t > T.pluck ? Math.min(1, (t - T.pluck) / .12) : 0;
        const rest = V(.98 - .42, 1.42, bz + .1), hand = rest.clone().lerp(top.clone().add(V(.02, .2, 0)), go).add(V(.1 * yank, .22 * yank, 0));
        dyn.twz.visible = true; dyn.twz.position.copy(hand); dyn.arm.set(-1, hand, { tint: TA });
        bx = { expr: lau ? 'laugh' : say ? 'grin' : 'smug', look: -.6, lookY: go > .3 ? -.3 : 0, mouth: say ? Math.max(.3, flap(env, t)) : lau ? .55 : 0, laughMarks: lau ? .7 : 0, bob: lau ? -Math.abs(Math.sin(t * 13)) * 6 : 0, noArmL: true, armR: [16, 8], blink: bl(5, T.guluyor, T.kopar, T.pluck) };
      } else if (t < T.bir3 + .2) {
        const lau = t > T.olmus - .05 && t < T.boyar - .08, say = t > T.boyar - .05 && t < T.dyed + .2, go = ramp(t, T.boyar + .1, T.boyar + .45), sw = Math.sin((t - T.boyar) * 13);
        const rest = V(.98 - .42, 1.4, bz + .1), hand = rest.clone().lerp(top.clone().add(V(sw * .16, .1 + Math.abs(sw) * .03, 0)), go * (t < T.dyed + .15 ? 1 : 1 - ramp(t, T.dyed + .15, T.dyed + .45)));
        if (t > T.on - .1) { dyn.brush.visible = true; dyn.brush.position.copy(hand); dyn.brush.rotation.z = .5 + sw * .25 * go; dyn.arm.set(-1, hand, { tint: TA }); }
        bx = { expr: lau ? 'laugh' : say ? 'grin' : t > T.dyed ? 'proud' : 'smug', look: -.6, lookY: go > .3 ? -.3 : 0, mouth: say ? Math.max(.35, flap(env, t)) : lau ? .7 : 0, laughMarks: lau ? 1 : 0, bob: lau ? -Math.abs(Math.sin(t * 14)) * 11 : 0,
          tilt: lau ? Math.sin(t * 9) * 5 : 0, noArmL: t > T.on - .1, armL: [16, 8], armR: lau ? [150, 22] : [16, 8], blink: bl(5, T.olmus, T.boyar, T.dyed) };
      } else bx = { expr: 'proud', look: -.5, armL: [16, 8], armR: [16, 8], blink: bl(5) };
      B.draw({ ...bx, ...LITA });
    }
    if (shopB && t > T.genler - .1) {
      const u = backOut(lin(t, T.genler - .1, T.genler + .25)), f = fit(cam, 44);
      dyn.dna.visible = true; dyn.dna.scale.setScalar(Math.max(.05, u) * f); dyn.dna.position.copy(cam.position).add(V(-.05 * f, .62 * f, -4).applyQuaternion(cam.quaternion)); dyn.dna.rotateZ(Math.sin(t * 3) * .08);
    }
    focus = V(shopA && t > T.berber3 ? .98 : 0, 1.5, CHZ);
  } else dyn.wig.visible = false;

  // ---------------- (B) kesit
  {
    const F = dyn.fol, cover = t < T.hookEnd || fin;
    setHair(F[0], HROOT); setHair(F[1], HROOT); setHair(F[4], HROOT);
    setHair(F[2], cover ? HTOP : lerp(HROOT + .3, .8, ramp(t, T.kokten - .25, T.cikiyor + .5)));
    const tired3 = cover ? 0 : ramp(t, T.yorul - .1, T.yorul + .45);
    setHair(F[3], cover ? HROOT : lerp(HROOT, -.1, ramp(t, T.gelmiyor - .1, T.tipki)));
    F.forEach((f, i) => {
      const tr = i === 2 ? 1 : i === 3 ? tired3 : 0, bobc = Math.sin(t * 5 + i) * .015;
      f.happy.material.opacity = 1 - tr; f.tired.material.opacity = tr; f.happy.visible = tr < .98; f.tired.visible = tr > .02;
      f.happy.position.y = BY - .08 + bobc * 2; f.tired.position.y = BY - .08 - tr * .04;
      f.drops.forEach((d, q) => { const ph = (t * .55 + q / 3 + i * .17) % 1; d.visible = tr < .5; d.position.set(f.x + Math.sin(ph * 9 + q) * .06, -1.15 + ph * 1.1, .18); d.scale.setScalar((1 - tr * 2) * (.6 + .4 * Math.sin(ph * Math.PI))); });
    });
    if (t > T.yenileri - .05 && t < T.tipki - .05) {
      const u = backOut(lin(t, T.yenileri - .05, T.yenileri + .25));
      dyn.xcard.visible = true; dyn.xcard.scale.setScalar(Math.max(.05, u)); dyn.xcard.position.set(BX + 1.9 + .62, -.95, .3);
    }
  }
  // ---------------- (C) yazıcı
  {
    const lvl = 1 - ramp(t, T.murekkep - .05, T.biten + .15);
    dyn.ink.scale.y = Math.max(.03, lvl); dyn.ink.position.y = 1.12 - .15 * (1 - Math.max(.03, lvl)); dyn.ink.material.color.set(lvl < .1 ? '#8894ac' : '#ff5a8a');
    const sad = t > T.bos - .05; dyn.pface.material.map = dyn.pfaces[sad ? 1 : 0]; dyn.pface.material.needsUpdate = true;
    const s1 = 1, s2 = ramp(t, T.kagit - .1, T.cikiyor2 + .35), hop = t > T.bos && t < T.bos + .3 ? Math.sin((t - T.bos) / .3 * Math.PI) * .05 : 0;
    dyn.sheets[0].position.set(-.03, .94, .5 + s1 * .32); dyn.sheets[0].rotation.z = .06;
    dyn.sheets[1].visible = s2 > .02; dyn.sheets[1].position.set(.02, .955 + hop, .5 + s2 * .36); dyn.sheets[1].rotation.z = -.03;
    if (cx > 90) focus = V(PX, 1.0, .7);
  }
  const close = cam.position.z < 4;
  return { captions: true, focus: cam.position.distanceTo(focus), coc: close ? 1.6 : 2.2, range: close ? 3 : 5, sat: 1.12, lift: [.07, .065, .1], bloom: .4, vignette: .16, contrast: 1.08, tint: [1.01, 1.0, .99], blur: cp.moving > .15 ? 6 : 0 };
}

export function overlay(g, t, ctx) {
  kapakYazisi(g, t, ctx.W, ctx.H, { dev: 'saçlar', alt: 'neden beyazlar?', until: 1.05, fade: .25 });
}
