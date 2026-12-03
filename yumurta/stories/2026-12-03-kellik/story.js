// Kellik neden tepeden ve alından başlar? (19:00 Short, 3 Aralık 2026). Yeni görünüm + viral iskelet v1.
// (A) bayram günü dayının salonu: hardal duvar kâğıdı, duvarda hepsi aynı at nalı saçlı dedeler, sen ve dayın.
// (B) x = BX: üstte kafanın tepeden haritası (alın + tepe kırmızı bölge, yanlar + ense yeşil bölge), altta saç derisi kesiti:
//     solda "tepe" kökleri (hormonla küçülür), sağda "ense" kökleri (aldırmaz), ensedeki kökün tepeye taşınması.
// (C) x = PX: pencere önünde aynı güneşin altında solan çiçek ve umursamayan kaktüs.
import * as THREE from 'three';
import { woodTex, painted, flat, rng } from '/engine/src/paint.js';
import { Toon, PLUM, blinkAt, flap } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { glow } from '/engine/src/fx.js';
import { kapakFontlari, kapakYazisi } from '/lib/kapak.js';
import { Parcaciklar } from '/engine/src/parcacik.js';

export const NAME = '2026-12-03-kellik';
export const FPS = 30;
export let DUR = 47;
export const CUES = [];

const S = smoother;
const ramp = (t, a, b) => S((t - a) / (b - a));
const lin = (t, a, b) => Math.min(1, Math.max(0, (t - a) / (b - a)));
const lerp = (a, b, u) => a + (b - a) * u;
const V = (...a) => new THREE.Vector3(...a);
const backOut = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2;
let W, PF, T = {}, cast = {}, dyn = {};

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
// kart: kameraya bağlı (cam = true) ya da dünyada duran, karakter katmanında çizilen düz resim
function card(scene, w, h, draw, { pw = 512, cam = true } = {}) {
  const t = canvasTex(pw, Math.round(pw * h / w), draw);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, depthTest: !cam }));
  m.layers.set(1); m.renderOrder = cam ? 30 : 8; m.visible = !cam; scene.add(m); if (cam) dyn.cards.push(m); return m;
}
const box = (g, w, h, d, mat, x, y, z) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); g.add(m); return m; };
const cyl = (g, r1, r2, h, mat, x, y, z, seg = 16) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, h, seg), mat); m.position.set(x, y, z); g.add(m); return m; };
const ball = (g, r, mat, x, y, z) => { const m = new THREE.Mesh(new THREE.SphereGeometry(r, 18, 14), mat); m.position.set(x, y, z); g.add(m); return m; };

// ---------------------------------------------------------------- sabitler
const BX = 60, PX = 120, WALLZ = -2.4, SENX = -.4, DAYX = .46;
const BROWN = '#4a2f22', GRAY = '#b4b8c6', RED = '#ff6b5a', GREEN = '#3fbf7a';
const FX = [-2.2, -1.1, 1.1, 2.1], SLOT = 0, FS = .72, MAPY = 8;       // kökler: ilk ikisi tepe, son ikisi ense; SLOT: taşınan kökün yeri

// ---------------------------------------------------------------- peruk: 0 gür, 1 alın iki yandan açık, 2 tepe de açık, 3 yalnız yanlar
function wigTex(stage, col, hw = 276, hh = 258) {
  return canvasTex(512, 384, (c, w, h) => {
    const cx = 256, cy = 350, a = hw / 2 / .6445, b = hh / 2 / .6445, R = rng(9);
    const head = () => { c.beginPath(); c.ellipse(cx, cy, a * 1.05, b * 1.06, 0, 0, 6.29); };
    const yT = [0, 196, 150][stage], yC = [0, 252, 214][stage];
    const curve = () => {
      if (stage === 0) c.quadraticCurveTo(cx, cy - 175, 0, cy - 30);
      else { c.quadraticCurveTo(cx + 205, yT + 70, cx + 112, yT); c.quadraticCurveTo(cx + 60, yT - 8, cx, yC); c.quadraticCurveTo(cx - 60, yT - 8, cx - 112, yT); c.quadraticCurveTo(cx - 205, yT + 70, 0, cy - 30); }
    };
    // yan saçlar (her aşamada kalır)
    c.save(); head(); c.clip(); c.fillStyle = col; c.strokeStyle = PLUM; c.lineWidth = 9;
    for (const s of [-1, 1]) { c.beginPath(); c.ellipse(cx + s * a * 1.02, cy - 8, a * .3, b * .62, s * .1, 0, 6.29); c.fill(); c.stroke(); }
    c.restore();
    if (stage < 3) {
      c.save(); c.beginPath(); c.moveTo(0, 0); c.lineTo(w, 0); c.lineTo(w, cy - 30); curve(); c.closePath(); c.clip();
      head(); c.fillStyle = col; c.fill(); c.strokeStyle = PLUM; c.lineWidth = 11; c.stroke(); c.restore();
      c.save(); head(); c.clip(); c.strokeStyle = PLUM; c.lineWidth = 9; c.beginPath(); c.moveTo(w, cy - 30); curve(); c.stroke(); c.restore();
    }
    const N = 23; c.lineCap = 'round';
    for (let i = 0; i < N; i++) {
      const ang = -1.2 + i * (2.4 / (N - 1)), j = (R() - .5) * .5, A = Math.abs(ang);
      let len = 40 + R() * 28;
      if (stage === 1 && A > .32 && A < .7) len *= .35;
      if (stage === 2) { if (A > .26 && A < .78) continue; if (A <= .26) len *= .45; }
      if (stage === 3 && A < .8) continue;
      const rx = cx + Math.sin(ang) * a * 1.0, ry = cy - Math.cos(ang) * b * 1.02;
      const tx = rx + Math.sin(ang + j) * len, ty = ry - Math.cos(ang + j) * len;
      c.strokeStyle = PLUM; c.lineWidth = 21; c.beginPath(); c.moveTo(rx, ry); c.lineTo(tx, ty); c.stroke();
      c.strokeStyle = col; c.lineWidth = 12; c.beginPath(); c.moveTo(rx, ry); c.lineTo(tx, ty); c.stroke();
    }
  });
}
function wigMesh(scene, texs) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: texs[0], transparent: true, depthWrite: false })); m.layers.set(1); m.renderOrder = 12; m.visible = false; scene.add(m); m.userData.texs = texs; return m; }
function putWig(m, toon, stage, hw = 276, bob = 0, pulse = 1) {
  const k = toon.px * hw / 276 * toon.mesh.scale.x;
  m.visible = true; m.material.map = m.userData.texs[stage];
  m.position.copy(toon.toWorld(0, 200 + bob - 101.8 * hw / 276, .03)); m.quaternion.copy(toon.mesh.quaternion); m.scale.set(330 * k * pulse, 247.5 * k * pulse, 1);
}
// dede portresi: yumurta kafa, at nalı saç, bıyık
function portraitTex(seed, bg, cloth) {
  return canvasTex(288, 344, (c, w, h) => {
    c.fillStyle = bg; c.fillRect(0, 0, w, h); const cx = w / 2, cy = h * .47;
    c.fillStyle = cloth; c.strokeStyle = PLUM; c.lineWidth = 7; c.beginPath(); c.roundRect(cx - 64, cy + 70, 128, 140, 40); c.fill(); c.stroke();
    c.fillStyle = GRAY; for (const s of [-1, 1]) { c.beginPath(); c.ellipse(cx + s * 86, cy + 4, 24, 46, s * .1, 0, 6.29); c.fill(); c.stroke(); }
    c.fillStyle = '#ffffff'; c.beginPath(); c.ellipse(cx, cy, 88, 82, 0, 0, 6.29); c.fill(); c.stroke();
    c.fillStyle = PLUM; for (const s of [-1, 1]) { c.beginPath(); c.ellipse(cx + s * 26, cy - 6, 8, 12, 0, 0, 6.29); c.fill(); }
    c.fillStyle = seed % 2 ? GRAY : '#6a5a50'; c.lineWidth = 6; c.beginPath();
    if (seed === 1) { c.moveTo(cx - 54, cy + 30); c.quadraticCurveTo(cx, cy + 8, cx + 54, cy + 30); c.quadraticCurveTo(cx + 30, cy + 56, cx, cy + 36); c.quadraticCurveTo(cx - 30, cy + 56, cx - 54, cy + 30); }
    else if (seed === 2) { c.moveTo(cx - 40, cy + 28); c.quadraticCurveTo(cx, cy + 12, cx + 40, cy + 28); c.quadraticCurveTo(cx, cy + 48, cx - 40, cy + 28); }
    else { c.moveTo(cx - 46, cy + 24); c.lineTo(cx + 46, cy + 24); c.lineTo(cx + 52, cy + 78); c.quadraticCurveTo(cx, cy + 104, cx - 52, cy + 78); c.closePath(); }
    c.fill(); c.stroke();
  });
}

// ---------------------------------------------------------------- (A) salon
function buildSalon(scene) {
  const g = new THREE.Group(); scene.add(g);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(14, 9), painted(woodTex({ base: '#c08a52', plank: 48, rep: [5, 3] }))); floor.rotation.x = -Math.PI / 2; floor.position.set(0, 0, 1); g.add(floor);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(14, 5), painted(canvasTex(1024, 512, (c, w, h) => {
    c.fillStyle = '#f2c95c'; c.fillRect(0, 0, w, h);
    c.fillStyle = 'rgba(232,170,60,.55)'; for (let y = 20; y < h * .74; y += 56) for (let x = (y / 56 % 2) * 28 + 14; x < w; x += 56) { c.beginPath(); c.moveTo(x, y - 12); c.lineTo(x + 9, y); c.lineTo(x, y + 12); c.lineTo(x - 9, y); c.closePath(); c.fill(); }
    c.fillStyle = '#fbf4e4'; c.fillRect(0, h * .74, w, h * .26); c.fillStyle = 'rgba(190,170,140,.5)'; for (let x = 0; x < w; x += 72) c.fillRect(x, h * .78, 4, h * .22);
    c.fillStyle = '#b8563a'; c.fillRect(0, h * .722, w, h * .024);
  }))); wall.position.set(0, 2.5, WALLZ); g.add(wall);
  // dede portreleri (hepsi aynı saç)
  [[-1.45, 2.45, 1, '#e6d5b4', '#6a7a9a'], [0, 2.62, 2, '#d9c8a8', '#7a5a48'], [1.45, 2.45, 3, '#e9dcc0', '#4f7a66']].forEach(([x, y, sd, bg, cl]) => {
    box(g, .9, 1.06, .05, flat('#8a5a32'), x, y, WALLZ + .03);
    const ph = new THREE.Mesh(new THREE.PlaneGeometry(.76, .92), new THREE.MeshBasicMaterial({ map: portraitTex(sd, bg, cl) })); ph.position.set(x, y, WALLZ + .06); g.add(ph);
  });
  // büfe, şekerlik, kolonya
  box(g, 1.7, .85, .5, painted(woodTex({ base: '#9a6a3c', plank: 96, rep: [2, 1] })), 2.55, .425, WALLZ + .3); box(g, 1.8, .06, .56, flat('#fbf4e4'), 2.55, .88, WALLZ + .3);
  cyl(g, .2, .12, .12, flat('#dfe8f4'), 2.3, .97, WALLZ + .3, 18); [['#ff6b5a', -.07, .04], ['#3fbf7a', .06, .05], ['#f2c230', 0, -.05], ['#8a5fc0', .02, .02]].forEach(([c, dx, dz], k) => ball(g, .055, flat(c), 2.3 + dx, 1.05 + (k === 3 ? .06 : 0), WALLZ + .3 + dz));
  cyl(g, .07, .07, .26, flat('#f0e08a'), 2.85, 1.04, WALLZ + .3, 12); cyl(g, .035, .035, .06, flat('#d9a23a'), 2.85, 1.2, WALLZ + .3, 10);
  // lambader (ışık kaynağı)
  cyl(g, .16, .2, .04, flat('#5a4636'), -2.55, .02, WALLZ + .5); cyl(g, .025, .025, 1.75, flat('#5a4636'), -2.55, .9, WALLZ + .5, 8);
  const shade = new THREE.Mesh(new THREE.ConeGeometry(.34, .42, 20, 1, true), new THREE.MeshLambertMaterial({ color: '#ff8a5c', side: THREE.DoubleSide, emissive: '#7a3018' })); shade.position.set(-2.55, 1.9, WALLZ + .5); g.add(shade);
  glow(scene, [-2.55, 1.85, WALLZ + .6], '#ffe2a8', 2.6, .6);
  const pl = new THREE.PointLight('#ffe2b0', 5, 9, 1.5); pl.position.set(-1.6, 2.4, .6); scene.add(pl);
  shadows(g); floor.castShadow = false;
}

// ---------------------------------------------------------------- (B) kafa haritası ve kesit
function faceTex(kind) {
  return canvasTex(200, 150, (c, w, h) => {
    c.strokeStyle = PLUM; c.fillStyle = PLUM; c.lineCap = 'round'; c.lineWidth = 9;
    if (kind === 'cool') {
      c.beginPath(); c.roundRect(w * .12, h * .2, w * .34, h * .28, 12); c.roundRect(w * .54, h * .2, w * .34, h * .28, 12); c.fill(); c.beginPath(); c.moveTo(w * .46, h * .3); c.lineTo(w * .54, h * .3); c.stroke();
      c.fillStyle = 'rgba(255,255,255,.7)'; c.fillRect(w * .17, h * .25, w * .1, h * .06); c.fillRect(w * .59, h * .25, w * .1, h * .06);
      c.beginPath(); c.moveTo(w * .36, h * .72); c.quadraticCurveTo(w * .54, h * .86, w * .7, h * .66); c.stroke();
    } else {
      for (const s of [-1, 1]) { c.fillStyle = '#ffffff'; c.beginPath(); c.arc(w / 2 + s * w * .17, h * .36, w * .12, 0, 6.29); c.fill(); c.stroke(); c.fillStyle = PLUM; c.beginPath(); c.arc(w / 2 + s * w * .17, h * .4, w * .05, 0, 6.29); c.fill(); }
      c.beginPath(); c.moveTo(w * .34, h * .78); c.quadraticCurveTo(w * .42, h * .68, w * .5, h * .78); c.quadraticCurveTo(w * .58, h * .88, w * .66, h * .78); c.stroke();
      if (kind === 'sad') { c.lineWidth = 7; for (const s of [-1, 1]) { c.beginPath(); c.moveTo(w / 2 + s * w * .08, h * .12); c.lineTo(w / 2 + s * w * .28, h * .2); c.stroke(); } }
    }
  });
}
function buildScalp(scene) {
  const g = new THREE.Group(); g.position.x = BX; scene.add(g);
  const bd = new THREE.Mesh(new THREE.PlaneGeometry(70, 40), new THREE.MeshBasicMaterial({ map: canvasTex(64, 256, (c, w, h) => { const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#f6b44a'); gr.addColorStop(.55, '#fbd98a'); gr.addColorStop(1, '#fdf0c8'); c.fillStyle = gr; c.fillRect(0, 0, w, h); }), fog: false })); bd.position.set(0, 6, -9); g.add(bd);
  // deri
  const st = canvasTex(512, 512, (c, w, h) => {
    c.fillStyle = '#fde4d6'; c.fillRect(0, 0, w, h); c.fillStyle = '#f2b6a4'; c.fillRect(0, 0, w, h * .045); c.fillStyle = '#f8ccba'; c.fillRect(0, h * .045, w, h * .02);
    const R = rng(4); for (let i = 0; i < 160; i++) { c.fillStyle = R() < .5 ? 'rgba(244,190,172,.3)' : 'rgba(255,246,240,.6)'; c.beginPath(); c.ellipse(R() * w, h * .08 + R() * h * .42, 4 + R() * 14, 3 + R() * 7, 0, 0, 6.29); c.fill(); }
    c.fillStyle = '#fbe9b8'; c.fillRect(0, h * .52, w, h * .48); for (let i = 0; i < 110; i++) { c.fillStyle = R() < .5 ? '#f8dc9c' : '#fdf0cc'; c.strokeStyle = 'rgba(214,170,96,.5)'; c.lineWidth = 3; c.beginPath(); c.arc(R() * w, h * .54 + R() * h * .46, 14 + R() * 16, 0, 6.29); c.fill(); c.stroke(); }
    // damar: hormonun geldiği yol
    c.strokeStyle = '#e8707a'; c.lineWidth = 16; c.lineCap = 'round'; c.beginPath(); c.moveTo(0, h * .44); for (let x = 0; x <= w; x += 32) c.lineTo(x, h * .44 + Math.sin(x * .03) * 8); c.stroke();
    c.strokeStyle = '#f6a0a4'; c.lineWidth = 6; c.beginPath(); c.moveTo(0, h * .435); for (let x = 0; x <= w; x += 32) c.lineTo(x, h * .435 + Math.sin(x * .03) * 8); c.stroke();
  });
  const skin = new THREE.Mesh(new THREE.BoxGeometry(22, 7, 4), [flat('#f8ccba'), flat('#f8ccba'), flat('#f6c2ae'), flat('#fbe9b8'), painted(st), flat('#f8ccba')]); skin.position.set(0, -3.5, -2); skin.receiveShadow = true; g.add(skin);
  // kökler
  const sh = new THREE.Shape(); sh.moveTo(-.3, 0); sh.lineTo(-.3, -1.6 + .632); sh.absarc(0, -1.6, .7, 2.014, 1.128, false); sh.lineTo(.3, 0); sh.closePath();
  const sg = new THREE.ShapeGeometry(sh, 24), inner = new THREE.CircleGeometry(.57, 32);
  const hg = new THREE.CylinderGeometry(.17, .17, 1, 14); hg.translate(0, .5, 0);
  const faces = { ok: faceTex('ok'), sad: faceTex('sad'), cool: faceTex('cool') }; dyn.faces = faces;
  dyn.fol = FX.map((x, i) => {
    const f = new THREE.Group(); f.position.set(x, 0, 0); g.add(f); f.userData.x = x;
    const s = new THREE.Mesh(sg, flat('#ee9d92')); s.position.z = .012; f.add(s);
    const inn = new THREE.Mesh(inner, flat('#fbe6da')); inn.position.set(0, -1.6, .02); f.add(inn);
    f.userData.hair = new THREE.Mesh(hg, flat('#6a4630')); f.userData.hair.position.set(0, -1.45, 0); f.add(f.userData.hair);
    f.userData.face = new THREE.Mesh(new THREE.PlaneGeometry(.86, .64), new THREE.MeshBasicMaterial({ map: i < 2 ? faces.ok : faces.cool, transparent: true, depthWrite: false })); f.userData.face.position.set(0, -1.62, .2); f.userData.face.layers.set(1); f.add(f.userData.face);
    return f;
  });
  // bölge tabelaları
  const sign = (txt, col, x) => { const m = card(scene, 1.5, .62, (c, w, h) => { c.fillStyle = col; c.strokeStyle = PLUM; c.lineWidth = w * .03; c.beginPath(); c.roundRect(w * .03, h * .08, w * .94, h * .84, h * .3); c.fill(); c.stroke(); c.fillStyle = '#ffffff'; c.font = `800 ${h * .56}px Kapak, sans-serif`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(txt, w / 2, h * .53); }, { pw: 420, cam: false }); m.position.set(BX + x, 2.3, .3); return m; };
  dyn.signs = [sign('tepe', RED, -1.65), sign('ense', GREEN, 1.6)];
  // kafa haritası: tepeden bakış (burun yukarıda), iki bölge ayrı katman
  const MS = 4.6, mk = draw => { const m = card(scene, MS, MS, draw, { pw: 720, cam: false }); m.position.set(BX, MAPY, -1.0); return m; };
  const headPath = (c, w) => { c.beginPath(); c.ellipse(w / 2, w * .52, w * .33, w * .4, 0, 0, 6.29); };
  const topPath = (c, w) => { c.beginPath(); c.ellipse(w / 2, w * .43, w * .215, w * .275, 0, 0, 6.29); };
  dyn.map = mk((c, w) => {
    c.strokeStyle = PLUM; c.lineWidth = w * .016; c.fillStyle = '#ffffff';
    for (const s of [-1, 1]) { c.beginPath(); c.ellipse(w / 2 + s * w * .335, w * .54, w * .035, w * .075, 0, 0, 6.29); c.fill(); c.stroke(); }
    c.beginPath(); c.ellipse(w / 2, w * .125, w * .05, w * .045, 0, 0, 6.29); c.fill(); c.stroke();
    headPath(c, w); c.fill(); c.stroke();
    // at nalı saç (yanlar + ense), tepe çıplak
    c.save(); headPath(c, w); c.clip(); c.fillStyle = BROWN; c.fillRect(0, 0, w, w); c.globalCompositeOperation = 'destination-out'; topPath(c, w); c.fill(); c.fillRect(w * .285, 0, w * .43, w * .43); c.restore();
    c.save(); headPath(c, w); c.clip(); c.globalCompositeOperation = 'destination-over'; c.fillStyle = '#ffffff'; c.fillRect(0, 0, w, w); c.restore();
    headPath(c, w); c.stroke();
    c.fillStyle = 'rgba(255,255,255,.9)'; c.beginPath(); c.ellipse(w * .44, w * .36, w * .05, w * .028, -.5, 0, 6.29); c.fill();
  });
  dyn.zTop = mk((c, w) => { c.fillStyle = 'rgba(255,107,90,.82)'; c.strokeStyle = '#c8322a'; c.lineWidth = w * .014; c.setLineDash([w * .03, w * .02]);
    c.save(); headPath(c, w); c.clip(); topPath(c, w); c.fill(); c.fillRect(w * .285, 0, w * .43, w * .43); c.restore(); topPath(c, w); c.stroke(); });
  dyn.zSide = mk((c, w) => { c.fillStyle = 'rgba(63,200,122,.96)';
    c.save(); headPath(c, w); c.clip(); c.fillRect(0, 0, w, w); c.globalCompositeOperation = 'destination-out'; topPath(c, w); c.fill(); c.fillRect(w * .285, 0, w * .43, w * .43); c.restore();
    c.strokeStyle = '#1f8a52'; c.lineWidth = w * .014; headPath(c, w); c.stroke(); });
  dyn.zTop.position.z += .02; dyn.zSide.position.z += .02;
  // hormon damlacıkları (DHT)
  const dt = canvasTex(160, 160, (c, w, h) => {
    c.fillStyle = '#8a5fc0'; c.strokeStyle = PLUM; c.lineWidth = 9; c.beginPath(); for (let q = 0; q <= 24; q++) { const a = q / 24 * 6.283, rr = w * .4 * (1 + .1 * Math.sin(a * 6)); q ? c.lineTo(w / 2 + Math.cos(a) * rr, h / 2 + Math.sin(a) * rr) : c.moveTo(w / 2 + rr, h / 2); } c.closePath(); c.fill(); c.stroke();
    c.fillStyle = '#ffffff'; for (const s of [-1, 1]) { c.beginPath(); c.arc(w / 2 + s * 20, h * .38, 11, 0, 6.29); c.fill(); } c.fillStyle = PLUM; for (const s of [-1, 1]) { c.beginPath(); c.arc(w / 2 + s * 20, h * .4, 5, 0, 6.29); c.fill(); }
    c.strokeStyle = PLUM; c.lineWidth = 6; c.lineCap = 'round'; for (const s of [-1, 1]) { c.beginPath(); c.moveTo(w / 2 + s * 8, h * .24); c.lineTo(w / 2 + s * 34, h * .17); c.stroke(); }
    c.fillStyle = '#ffffff'; c.font = `800 ${h * .2}px Kapak, sans-serif`; c.textAlign = 'center'; c.fillText('DHT', w / 2, h * .74);
  });
  dyn.dht = Array.from({ length: 6 }, () => { const m = new THREE.Mesh(new THREE.PlaneGeometry(.62, .62), new THREE.MeshBasicMaterial({ map: dt, transparent: true, depthWrite: false })); m.layers.set(1); m.renderOrder = 10; scene.add(m); return m; });
  shadows(g); skin.castShadow = false;
}

// ---------------------------------------------------------------- (C) pencere önü: çiçek ve kaktüs
function buildPots(scene) {
  const g = new THREE.Group(); g.position.x = PX; scene.add(g);
  const bw = new THREE.Mesh(new THREE.PlaneGeometry(30, 16), new THREE.MeshBasicMaterial({ map: canvasTex(64, 256, (c, w, h) => { const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#4f9ae6'); gr.addColorStop(1, '#cfe9fa'); c.fillStyle = gr; c.fillRect(0, 0, w, h); }), fog: false })); bw.position.set(0, 4, -4); g.add(bw);
  box(g, 9, .16, 1.5, painted(woodTex({ base: '#d9a86a', plank: 96, rep: [3, 1] })), 0, .7, 0); box(g, 9, .7, .1, flat('#fbf4e4'), 0, .35, .7);
  for (const s of [-1, 1]) box(g, .16, 5, .16, flat('#fbf4e4'), s * 1.9, 3.2, -.6); box(g, 4, .16, .16, flat('#fbf4e4'), 0, 4.1, -.6);
  dyn.sunG = glow(scene, [PX + .0, 3.35, -2.5], '#fff0a0', 2.2, .95); glow(scene, [PX, 3.35, -2.6], '#ffd23a', 4.6, .5);
  const sunD = new THREE.Mesh(new THREE.CircleGeometry(.55, 32), new THREE.MeshBasicMaterial({ color: '#ffd84a', fog: false })); sunD.position.set(0, 3.35, -3.2); g.add(sunD);
  const pot = x => { cyl(g, .3, .22, .42, flat('#c8643a'), x, .99, 0, 20); cyl(g, .33, .33, .08, flat('#d9744a'), x, 1.22, 0, 20); cyl(g, .27, .27, .02, flat('#4a3024'), x, 1.265, 0, 20); };
  pot(-.72); pot(.72);
  // çiçek: sap eklemli, solunca başı düşer
  const f0 = new THREE.Group(); f0.position.set(-.72, 1.27, 0); g.add(f0);
  const sgm = flat('#3f9a4a'), s1 = cyl(f0, .035, .04, .55, sgm, 0, .275, 0, 8);
  const f1 = new THREE.Group(); f1.position.y = .55; f0.add(f1); cyl(f1, .03, .035, .5, sgm, 0, .25, 0, 8);
  const hd = new THREE.Group(); hd.position.y = .5; f1.add(hd);
  dyn.petals = []; for (let k = 0; k < 8; k++) { const p = ball(hd, .13, flat('#ff6b9a'), Math.cos(k * Math.PI / 4) * .2, Math.sin(k * Math.PI / 4) * .2, 0); p.scale.z = .35; dyn.petals.push(p); }
  const ctr = ball(hd, .14, flat('#ffd23a'), 0, 0, .04); ctr.scale.z = .5;
  const leaf = ball(f0, .14, sgm, .16, .3, 0); leaf.scale.set(1, .35, .5); leaf.rotation.z = .5;
  dyn.flower = { f0, f1, hd, leaf };
  // kaktüs
  const cg = flat('#4fae5a'); cyl(g, .2, .2, .7, cg, .72, 1.62, 0, 18); ball(g, .2, cg, .72, 1.97, 0);
  cyl(g, .08, .08, .3, cg, .98, 1.72, 0, 12).rotation.z = Math.PI / 2; cyl(g, .08, .08, .32, cg, 1.12, 1.86, 0, 12); ball(g, .08, cg, 1.12, 2.02, 0);
  cyl(g, .07, .07, .26, cg, .48, 1.55, 0, 12).rotation.z = Math.PI / 2; cyl(g, .07, .07, .26, cg, .37, 1.66, 0, 12); ball(g, .07, cg, .37, 1.79, 0);
  dyn.cface = new THREE.Mesh(new THREE.PlaneGeometry(.36, .27), new THREE.MeshBasicMaterial({ map: dyn.faces.cool, transparent: true, depthWrite: false })); dyn.cface.position.set(PX + .72, 1.78, .22); dyn.cface.layers.set(1); scene.add(dyn.cface);
  dyn.fface = new THREE.Mesh(new THREE.PlaneGeometry(.2, .15), new THREE.MeshBasicMaterial({ map: dyn.faces.ok, transparent: true, depthWrite: false })); dyn.fface.layers.set(1); dyn.fface.renderOrder = 11; scene.add(dyn.fface);
  shadows(g);
}

export const LOOK = {
  sen: { cloth: '#27b0a8', collar: true, pocket: true, height: 1.6, headW: 276, headH: 258 },
  dayi: { hat: 'kulah', hatColor: '#3d6a55', hair: GRAY, mustache: '#8a8d98', cloth: '#7a3f5c', buttons: '#f6d67a', collar: true, height: 1.72, headW: 292, headH: 266 },
  dayi2: { mustache: '#8a8d98', cloth: '#7a3f5c', buttons: '#f6d67a', collar: true, height: 1.72, headW: 292, headH: 266 },
};

// ---------------------------------------------------------------- kamera
const TWO = { pos: [.04, 1.5, 3.45], look: [.04, 1.66, 0], fov: 44 };
const SENC = { pos: [SENX - .1, 1.36, 2.15], look: [SENX - .12, 1.28, 0], fov: 40 };
const DAYC = { pos: [DAYX + .05, 1.46, 2.2], look: [DAYX, 1.4, 0], fov: 40 };
const KES = { pos: [BX, -.7, 10.6], look: [BX, -.9, 0], fov: 46 };
const MAP = { pos: [BX, MAPY, 8.4], look: [BX, MAPY, 0], fov: 46 };
function cameraPath() {
  const keys = [
    { t: 0, ...TWO, creep: .35, drift: .02 },
    { t: T.neden + .12, dur: .26, move: 'whip', ...MAP, creep: .3, drift: 0 },                                                  // harita: ense yeşil
    { t: T.l2 + .12, dur: .3, move: 'whip', pos: [.05, 1.45, 4.3], look: [.05, 1.5, 0], fov: 44, creep: .25, drift: .02 },
    { t: T.l3 + .1, dur: .3, move: 'whip', ...SENC, creep: .3, drift: .01 },
    { t: T.alnin2 + .02, dur: .26, move: 'whip', ...DAYC, creep: .3, drift: .01 },
    { t: T.l4 + .1, dur: .28, move: 'whip', pos: [SENX - .1, 1.38, 2.0], look: [SENX - .12, 1.3, 0], fov: 40, creep: .3, drift: .01 },
    { t: T.uydu + .02, dur: .26, move: 'whip', pos: [DAYX + .1, 1.46, 2.0], look: [DAYX + .08, 1.4, 0], fov: 40, creep: .35, drift: .01 },
    { t: T.l5 + .1, dur: .28, move: 'whip', pos: [SENX - .1, 1.4, 1.9], look: [SENX - .12, 1.32, 0], fov: 40, creep: .3, drift: .01 },
    { t: T.l6 + .08, dur: .28, move: 'whip', pos: [DAYX + .05, 1.48, 2.0], look: [DAYX, 1.42, 0], fov: 40, creep: .3, drift: 0 },
    { t: T.onunki + .2, dur: .4, ...TWO, creep: .3, drift: .02 },
    { t: T.l7 + .12, dur: .3, move: 'whip', pos: [BX - .8, 1.3, 8.2], look: [BX - .8, 1.0, 0], fov: 46, creep: .1, drift: 0 },     // saç teli (üstte)
    { t: T.kokunde + .2, dur: T.kokunde - T.degil + .1, pos: [BX - 1.65, -1.0, 5.4], look: [BX - 1.65, -1.2, 0], fov: 44, creep: .25, drift: .005 },  // kök (altta)
    { t: T.l8 + .12, dur: .3, move: 'whip', ...MAP, creep: .22, drift: 0 },
    { t: T.dht + .1, dur: .3, move: 'whip', pos: [BX - 1.65, -.7, 6.6], look: [BX - 1.65, -1.0, 0], fov: 44, creep: .2, drift: .005 },
    { t: T.l9 + .3, dur: .5, pos: [BX - 1.65, -.4, 6.0], look: [BX - 1.65, -.6, 0], fov: 44, creep: .12, drift: .005 },
    { t: T.l10 + .12, dur: .3, move: 'whip', ...MAP, creep: .22, drift: 0 },
    { t: T.kokler2 + .02, dur: .28, move: 'whip', pos: [BX + 1.6, -.5, 7.2], look: [BX + 1.6, -.8, 0], fov: 44, creep: .2, drift: .005 },
    { t: T.l11 + .12, dur: .32, move: 'whip', pos: [PX, 2.0, 5.2], look: [PX, 1.75, 0], fov: 40, creep: .2, drift: .01 },
    { t: T.l12 + .12, dur: .32, move: 'whip', ...KES, creep: .1, drift: .005 },
    { t: T.orada + .2, dur: .5, pos: [BX - .1, -.3, 7.2], look: [BX - .1, -.6, 0], fov: 44, creep: .2, drift: .005 },
    { t: T.l13 + .12, dur: .3, move: 'whip', pos: [-1.3, 2.45, 2.4], look: [-1.3, 2.45, WALLZ], fov: 40, creep: 0, drift: 0 },    // dedeler
    { t: T.genlerin - .15, dur: T.genlerin - T.l13 - .45, pos: [1.3, 2.45, 2.4], look: [1.3, 2.45, WALLZ], fov: 40, creep: 0, drift: 0 },
    { t: T.l14 + .12, dur: .3, move: 'whip', pos: [BX - .55, -.3, 8.4], look: [BX - .55, -.7, 0], fov: 44, creep: .15, drift: .005 },
    { t: T.l15 + .2, dur: .4, move: 'whip', ...TWO, creep: .35, drift: .02 },                                                    // döngü: ilk planın kadrajı
  ];
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(T.bombos + .05, .35); cp.kick(T.ayni, .5); cp.kick(T.land, .4);
  return cp;
}

export async function setup(ctx) {
  W = wordTimes(ctx.words);
  const last = ctx.words[ctx.words.length - 1];
  DUR = Math.ceil((last.end + .6) * FPS) / FPS;
  T = { neden: W('neden'), l2: W('Her'), l3: W('Yirmi'), alnin: W('alnın'), alnin2: W('Alnın', 2), l4: W('Otuz'), tepende: W('tepende'), uydu: W('Uydu'),
    l5: W('Kırk'), tepe: W('tepe'), bombos: W('bomboş'), yalnizca: W('yalnızca'), l6: W('Dayın', 2), susuyor: W('susuyor'), sapka: W('şapkasını'), cikar: W('çıkarıyor'), onunki: W('onunki'), ayni: W('aynı'),
    l7: W('Çünkü'), telinde: W('telinde'), degil: W('değil'), kokunde: W('kökünde'), l8: W('Erkek'), tepedeki: W('tepedeki'), alindaki: W('alındaki'), dht: W('DHT'), hassas: W('hassas'),
    l9: W('Bu'), her2: W('her'), biraz: W('biraz'), kucult: W('küçültüyor'), tel: W('tel'), incel: W('inceliyor'), kisal: W('kısalıyor'), gorunmez: W('görünmez'),
    l10: W('Ensedeki', 2), yanlardaki: W('yanlardaki'), kokler2: W('kökler', 2), aldir: W('aldırmıyor'), l11: W('Tıpkı'), gunes: W('güneşin'), cicek: W('çiçeğin'), solmasi: W('solması'), kaktus: W('kaktüsün'),
    l12: W('Kanıtı'), ensedeki3: W('ensedeki', 3), kok: W('kök'), tasin: W('taşınınca'), orada: W('orada'), dokulmuyor: W('dökülmüyor'), l13: W('Hangi'), genlerin: W('genlerin'),
    l14: W('Yani'), bazi: W('bazı'), l15: W('O'), end: last.end };
  T.hookEnd = T.l2 - .08; T.land = T.tasin + .55;
  const { scene } = ctx;
  scene.background = new THREE.Color('#fbd98a');
  await kapakFontlari();
  dyn.cards = [];
  buildSalon(scene); buildScalp(scene); buildPots(scene);
  const L = new THREE.Group(); L.add(new THREE.HemisphereLight('#fff4e0', '#c8b8b0', 1.85));
  const sun = new THREE.DirectionalLight('#fff0dc', 2.5); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -9, right: 9, top: 9, bottom: -9, near: 1, far: 60 }); sun.shadow.bias = -.0008; sun.shadow.radius = 3; L.add(sun); L.add(sun.target); scene.add(L);
  dyn.sun = sun; dyn.sunDir = V(9, -13, -14).normalize();
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  dyn.wigS = wigMesh(scene, [0, 1, 2, 3].map(s => wigTex(s, BROWN)));
  dyn.wigD = wigMesh(scene, [wigTex(3, GRAY, 292, 266)]);
  // yaş rozetleri
  dyn.age = ['25', '35', '45'].map(n => card(scene, .9, .9, (c, w, h) => {
    c.fillStyle = '#fffaf0'; c.strokeStyle = PLUM; c.lineWidth = w * .05; c.beginPath(); c.arc(w / 2, h / 2, w * .44, 0, 6.29); c.fill(); c.stroke();
    c.fillStyle = RED; c.font = `800 ${h * .44}px Kapak, sans-serif`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(n, w / 2, h * .46);
    c.fillStyle = PLUM; c.font = `600 ${h * .15}px Kapak, sans-serif`; c.fillText('yaş', w / 2, h * .76);
  }, { pw: 300 }));
  // çanak anten (dayının esprisi)
  dyn.dish = card(scene, .9, .8, (c, w, h) => {
    c.strokeStyle = PLUM; c.lineWidth = w * .05; c.lineCap = 'round'; c.lineJoin = 'round';
    c.beginPath(); c.moveTo(w * .5, h * .62); c.lineTo(w * .5, h * .92); c.moveTo(w * .3, h * .92); c.lineTo(w * .7, h * .92); c.stroke();
    c.fillStyle = '#dfe8f4'; c.save(); c.translate(w * .46, h * .4); c.rotate(-.5); c.beginPath(); c.ellipse(0, 0, w * .36, h * .2, 0, 0, Math.PI); c.closePath(); c.fill(); c.stroke();
    c.beginPath(); c.moveTo(0, 0); c.lineTo(0, -h * .28); c.stroke(); c.fillStyle = RED; c.beginPath(); c.arc(0, -h * .3, w * .05, 0, 6.29); c.fill(); c.stroke(); c.restore();
  }, { pw: 300 });
  // dayının elindeki şapka
  dyn.cap = card(scene, .46, .3, (c, w, h) => { c.fillStyle = '#3d6a55'; c.strokeStyle = PLUM; c.lineWidth = w * .045; c.beginPath(); c.moveTo(w * .1, h * .86); c.quadraticCurveTo(w * .08, h * .1, w * .5, h * .1); c.quadraticCurveTo(w * .92, h * .1, w * .9, h * .86); c.closePath(); c.fill(); c.stroke(); c.fillStyle = '#2f5544'; c.fillRect(w * .1, h * .66, w * .8, h * .2); c.strokeRect(w * .1, h * .66, w * .8, h * .2); }, { pw: 260, cam: false });
  dyn.cap.visible = false; dyn.cap.renderOrder = 13;
  dyn.dna = card(scene, .5, .9, (c, w, h) => {
    c.lineCap = 'round'; const P = (k, s) => [w / 2 + s * Math.sin(k / 12 * Math.PI * 3) * w * .32, h * .06 + k / 12 * h * .88];
    c.strokeStyle = PLUM; c.lineWidth = w * .05; for (let k = 0; k <= 12; k++) { const a = P(k, 1), b = P(k, -1); c.beginPath(); c.moveTo(...a); c.lineTo(...b); c.stroke(); }
    for (const [s, col] of [[1, RED], [-1, '#2b6fc8']]) { c.strokeStyle = PLUM; c.lineWidth = w * .17; c.beginPath(); for (let k = 0; k <= 48; k++) { const p = P(k / 4, s); k ? c.lineTo(...p) : c.moveTo(...p); } c.stroke(); c.strokeStyle = col; c.lineWidth = w * .1; c.stroke(); }
  }, { pw: 300 });
  PF = new Parcaciklar(scene);
  PF.ekle('parilti', { t: T.bombos, pos: [SENX, 1.78, .25], sure: .9, olcek: .5 });
  PF.ekle('kivilcim', { t: T.land + .02, pos: [BX + SLOT, .3, .4] });
  dyn.cam = cameraPath();
  const cue = (t, type, extra = {}) => CUES.push({ t: +t.toFixed(3), type, ...extra });
  for (const k of ['neden', 'l2', 'l3', 'alnin2', 'l4', 'uydu', 'l5', 'l6', 'l7', 'l8', 'dht', 'l10', 'kokler2', 'l11', 'l12', 'l13', 'l14', 'l15']) cue(T[k] - .06, 'whoosh');
  cue(T.alnin, 'lock'); cue(T.alnin2 + .2, 'laugh', { dur: .8 }); cue(T.tepende, 'lock'); cue(T.uydu + .1, 'laugh', { dur: 1.1 }); cue(T.bombos, 'shimmer'); cue(T.cikar, 'cut'); cue(T.ayni, 'boom');
  cue(T.kokunde - .3, 'rise', { dur: .6 }); cue(T.her2, 'scrape', { dur: .3 }); cue(T.biraz, 'scrape', { dur: .3 }); cue(T.kucult, 'scrape', { dur: .4 }); cue(T.gorunmez, 'wind', { dur: .7 });
  cue(T.aldir, 'lock'); cue(T.solmasi, 'wind', { dur: .6 }); cue(T.kaktus + .2, 'lock'); cue(T.kok, 'rise', { dur: .7 }); cue(T.land, 'boom'); cue(T.land + .05, 'shimmer'); cue(T.genlerin, 'shimmer'); cue(T.bazi + .3, 'scrape', { dur: .4 });
}

const TA = [1, .985, .96], LITA = { lit: -1, shade: '#e4dcf0', rim: { color: '#ffe2b0', a: .3 } };
const fit = (cam, ref) => Math.tan(cam.fov * Math.PI / 360) / Math.tan(ref * Math.PI / 360);
export function frame(t, ctx) {
  const { cam, env } = ctx;
  const cp = dyn.cam.apply(cam, t);
  PF.guncelle(t);
  const bl = (seed, ...swaps) => blinkAt(t, seed, swaps, FPS);
  for (const c of Object.values(cast)) c.hide();
  for (const m of dyn.cards) { m.visible = false; m.quaternion.copy(cam.quaternion); }
  dyn.wigS.visible = dyn.wigD.visible = dyn.cap.visible = false;
  const cx = cam.position.x, cy = cam.position.y, fin = t >= T.l15 + .02, cover = t < T.hookEnd;
  dyn.sun.position.set(cx - 9, cy + 13, 14); dyn.sun.target.position.set(cx, cy, -1); dyn.sun.target.updateMatrixWorld();
  const inSalon = cx < 30, inB = cx > 30 && cx < 90;
  let focus = V(cx, cy, 0);
  const attach = (m, x, y, d, s, ref = 40) => { const f = fit(cam, ref); m.visible = true; m.scale.setScalar(Math.max(.05, s) * f); m.position.copy(cam.position).add(V(x * f, y * f, -d).applyQuaternion(cam.quaternion)); };

  // ---------------- (A) salon
  if (inSalon) {
    const both = cover || fin || (t > T.onunki - .25 && t < T.l7) || (t > T.l13 && t < T.l14);
    const stage = both ? 3 : t < T.alnin ? 0 : t < T.tepende ? 1 : t < T.tepe + .1 ? 2 : 3;
    const sen = cast.sen; sen.show(); sen.place(SENX, 0, 0, cam, TA); sen.castFrom(dyn.sunDir, true);
    let sx;
    if (cover) sx = { expr: 'surprised', look: .5, lookY: -.2 };
    else if (fin) sx = { expr: 'grin', look: .3 };
    else if (t < T.l3) sx = { expr: 'smile', look: .4 };
    else if (t < T.l4) sx = { expr: t > T.alnin ? 'worried' : 'smile', look: t > T.alnin ? 0 : .3, lookY: t > T.alnin ? -.5 : 0 };
    else if (t < T.l5) sx = { expr: t > T.tepende ? 'worried' : 'neutral', look: 0, lookY: t > T.tepende ? -.6 : 0, sweat: t > T.tepende ? .8 : 0 };
    else if (t < T.l6) sx = { expr: t > T.tepe ? 'surprised' : 'worried', look: 0, lookY: t > T.tepe ? -.5 : 0 };
    else if (t < T.l7) sx = { expr: 'surprised', look: .6 };
    else sx = { expr: 'smile', look: .3, lookY: -.3 };
    sen.draw({ ...sx, armL: [10, 4], armR: both && !cover && t > T.ayni && t < T.l7 ? [150, -30] : [10, 4], blink: bl(3, T.alnin, T.tepende, T.tepe, T.ayni), ...LITA });
    const pulse = 1 + [T.alnin, T.tepende, T.tepe + .1].reduce((a, x) => Math.max(a, t >= x && t < x + .3 ? Math.sin((t - x) / .3 * Math.PI) * .09 : 0), 0);
    putWig(dyn.wigS, sen, stage, 276, 0, pulse);
    // dayı: şapkalı (güler), şapkasını çıkarınca aynı saç
    const bald = both || t > T.cikar - .05;
    const D = bald ? cast.dayi2 : cast.dayi; D.show(); D.place(DAYX, 0, -.05, cam, TA); D.castFrom(dyn.sunDir, true);
    let dx;
    if (cover) dx = { expr: 'surprised', look: -.5, lookY: -.2, armL: [14, 6], armR: [14, 6] };
    else if (fin) dx = { expr: 'proud', look: -.3, armL: [14, 6], armR: [14, 6] };
    else if (t < T.l3) dx = { expr: 'smug', look: -.7, lookY: -.25, armL: [14, 6], armR: [60, 60], brow: .3 };
    else if (t < T.l4) { const say = t > T.alnin2 - .05; dx = { expr: say ? 'grin' : 'smug', look: -.6, mouth: say ? Math.max(.25, flap(env, t)) : 0, bob: say ? -Math.abs(Math.sin(t * 12)) * 4 : 0, armL: [14, 6], armR: say ? [120, 40] : [14, 6] }; }
    else if (t < T.l5) { const say = t > T.uydu - .05, h = Math.abs(Math.sin(t * 13)); dx = { expr: say ? 'laugh' : 'smug', look: -.6, mouth: say ? .4 + .6 * flap(env, t) : 0, laughMarks: say ? .9 : 0, bob: say ? -h * 11 : 0, tilt: say ? Math.sin(t * 7) * 5 : 0, armL: say ? [100, 120] : [14, 6], armR: say ? [150, 20] : [14, 6] }; }
    else if (t < T.l6) dx = { expr: 'smug', look: -.6, armL: [14, 6], armR: [14, 6] };
    else if (t < T.l7) {
      const up = ramp(t, T.sapka - .1, T.cikar), off = ramp(t, T.cikar, T.cikar + .3);
      dx = { expr: t > T.ayni - .1 ? 'surprised' : 'worried', look: t > T.onunki ? -.5 : -.2, lookY: t > T.onunki ? 0 : .2, mouth: 0, sweat: t > T.susuyor ? .9 : 0, armL: [14, 6], armR: [lerp(14, 150, up) - off * 85, lerp(6, -110, up) + off * 120] };
    } else dx = { expr: 'proud', look: -.4, armL: [14, 6], armR: [14, 6] };
    D.draw({ ...dx, blink: bl(5, T.alnin2, T.uydu, T.l6, T.cikar, T.ayni), ...LITA });
    if (bald) putWig(dyn.wigD, D, 0, 292, 0, 1 + (t >= T.cikar && t < T.cikar + .3 ? Math.sin((t - T.cikar) / .3 * Math.PI) * .09 : 0));
    if (t > T.cikar - .02 && t < T.l7) { const h = D.hand(1); if (h) { dyn.cap.visible = true; dyn.cap.position.copy(h).add(V(.02, .08, .05)); dyn.cap.quaternion.copy(cam.quaternion); dyn.cap.rotateZ(-.4); } }
    // rozetler ve kartlar
    [[T.l3, T.alnin2], [T.l4, T.uydu], [T.l5, T.l6]].forEach(([a, b], i) => { if (t > a + .1 && t < b) attach(dyn.age[i], -.28, .62, 2.4, .5 * backOut(lin(t, a + .1, a + .4))); });
    if (t > T.uydu + .15 && t < T.l5) { attach(dyn.dish, -.3, .6, 2.4, .5 * backOut(lin(t, T.uydu + .15, T.uydu + .45))); dyn.dish.rotateZ(Math.sin(t * 9) * .08); }
    if (t > T.genlerin - .1 && t < T.l14) { attach(dyn.dna, .3, .22, 3, .85 * backOut(lin(t, T.genlerin - .1, T.genlerin + .25))); dyn.dna.rotateZ(Math.sin(t * 3) * .08); }
    focus = V(0, 1.5, 0);
  }

  // ---------------- (B) harita ve kesit
  {
    const pulse = Math.sin(t * 7) * .5 + .5;
    let zt = 0, zs = 0;
    if (t < T.l2) zs = .55 + .45 * pulse;
    else if (t < T.l9) zt = ramp(t, T.tepedeki - .1, T.tepedeki + .25) * (.55 + .45 * pulse);
    else if (t < T.l11) { zt = .35; zs = ramp(t, T.l10, T.l10 + .25) * (.55 + .45 * pulse); }
    dyn.zTop.material.opacity = zt; dyn.zSide.material.opacity = zs; dyn.zTop.visible = zt > .01; dyn.zSide.visible = zs > .01;
    // küçülme: 3 adımda kök, sonra tel incelir, kısalır, görünmez olur
    const mini = t < T.l9 ? 0 : (ramp(t, T.her2, T.her2 + .25) + ramp(t, T.biraz, T.biraz + .2) + ramp(t, T.kucult, T.kucult + .35)) / 3;
    const thin = t < T.l9 ? 0 : ramp(t, T.incel - .05, T.incel + .4), short = t < T.l9 ? 0 : ramp(t, T.kisal - .05, T.kisal + .45), gone = t < T.l9 ? 0 : ramp(t, T.gorunmez - .1, T.gorunmez + .5);
    const tr = ramp(t, T.kok - .05, T.land), moved = t > T.l12 ? tr : 0;
    dyn.fol.forEach((f, i) => {
      const H = f.userData.hair, left = i < 2;
      const sc = FS * (left ? lerp(1, .5, mini) : 1); f.scale.setScalar(sc);
      const hl = left ? lerp(3.6, 1.9, short) * (1 - .35 * gone) : 3.6, hr = left ? lerp(1, .32, thin) * (1 - .4 * gone) : 1;
      H.scale.set(hr, hl, hr); H.rotation.z = left ? gone * .5 * (i ? 1 : -1) : 0;
      f.userData.face.material.map = left ? (mini > .3 ? dyn.faces.sad : dyn.faces.ok) : dyn.faces.cool;
      let x = f.userData.x, y = 0;
      if (i === 3 && moved > 0) { x = lerp(f.userData.x, SLOT, moved); y = Math.sin(moved * Math.PI) * 3.3; f.rotation.z = Math.sin(moved * Math.PI) * -.25; if (t > T.land && t < T.land + .25) y = -Math.sin((t - T.land) / .25 * Math.PI) * .08; } else f.rotation.z = 0;
      f.position.set(x, y, i === 3 && moved > 0 && moved < 1 ? .5 : 0);
    });
    // hormon damlacıkları
    const on = inB && t > T.dht - .15;
    dyn.dht.forEach((d, q) => {
      d.visible = on; if (!on) return;
      const tgt = q % 2, side = q < 4 ? 0 : 1, ph = t * 3.2 + q * 1.7, k = q < 4 ? q : q - 4;
      let hx, hy;
      if (side === 0) { const f = dyn.fol[tgt], bite = Math.max(0, Math.sin(ph)); hx = f.position.x + (k < 2 ? -1 : 1) * (.62 - bite * .22) * (.6 + .4 * f.scale.x / FS); hy = -1.6 * f.scale.x + (k % 3 - 1) * .32 + Math.cos(ph * .7) * .08; }
      else { const tx = t > T.land - .1 ? SLOT : dyn.fol[2 + tgt].position.x, bounce = Math.abs(Math.sin(ph * 1.3)); hx = tx + (tgt ? 1 : -1) * (.62 + bounce * .32); hy = -1.15 + Math.cos(ph) * .2 + bounce * .15; }
      const arrive = side === 0 ? ramp(t, T.dht - .15 + q * .08, T.dht + .45 + q * .08) : ramp(t, T.l10 + q * .05, T.kokler2 + .2);
      d.position.set(BX + lerp(hx - 4 - q, hx, arrive), lerp(-3.0, hy, arrive), .35); d.rotation.z = Math.sin(ph) * .2;
      d.scale.setScalar(side === 1 && t < T.l10 ? .001 : 1);
    });
    if (inB) focus = V(cx, cy, 0);
  }

  // ---------------- (C) çiçek ve kaktüs
  {
    const wilt = ramp(t, T.cicek, T.solmasi + .45), F = dyn.flower;
    F.f0.rotation.z = -wilt * .25; F.f1.rotation.z = -wilt * 1.15; F.hd.rotation.z = -wilt * .9; F.leaf.rotation.z = .5 - wilt * 1.1;
    for (const p of dyn.petals) p.material.color.set('#ff6b9a').lerp(new THREE.Color('#b08a8a'), wilt);
    const hp = F.hd.getWorldPosition(V()); dyn.fface.position.set(hp.x, hp.y, hp.z + .12); dyn.fface.material.map = wilt > .4 ? dyn.faces.sad : dyn.faces.ok; dyn.fface.rotation.z = -wilt * 2.2;
    const hop = t > T.kaktus + .2 && t < T.kaktus + .5 ? Math.sin((t - T.kaktus - .2) / .3 * Math.PI) * .05 : 0; dyn.cface.position.y = 1.78 + hop;
    dyn.sunG.material.opacity = .8 + .15 * Math.sin(t * 5);
    if (cx > 90) focus = V(PX, 1.7, 0);
  }
  const close = cam.position.z < 4;
  return { captions: true, focus: cam.position.distanceTo(focus), coc: close ? 1.6 : 2.0, range: close ? 3 : 6, sat: 1.14, lift: [.07, .065, .1], bloom: .42, vignette: .16, contrast: 1.08, tint: [1.01, 1.0, .99], blur: cp.moving > .15 ? 6 : 0 };
}

export function overlay(g, t, ctx) {
  kapakYazisi(g, t, ctx.W, ctx.H, { dev: 'kellik', alt: 'neden hep tepeden başlar?', until: T.hookEnd - .5, fade: .25 });
}
