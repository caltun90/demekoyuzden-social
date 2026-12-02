// Kapadokya'da insanlar neden yerin altına şehir kurdu? (12:00 Short, 2 Aralık 2026). Yeni görünüm + viral iskelet v1.
// Dünya: kesit düzlemi z = 0. Üstte Kapadokya (taş ev, peri bacaları, balonlar); altta tüfe oyulmuş 8 katlı yeraltı şehri
// (kiler, gizli oda, ahır, mutfak, küp deposu, kuyu, salon), katlar arası merdivenler, teker taş kapı.
// Yan setler: yanardağ ve kül katmanları (x = 130), kalıp sabun ve kaşık (x = 170).
// Üçlü tırmanma: gizli oda ("Kilerim büyüdü!"), ahır ("Ahırım da oldu!"), sekizinci kat (ev sahibi susar: kırılma).
// Döngü: son plan ilk planın kadrajı (bütün kesit).
import * as THREE from 'three';
import { stoneTex, woodTex, tileTex, painted, flat, rng } from '/engine/src/paint.js';
import { Toon, Arm3D, PLUM, flap, blinkAt } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { glow } from '/engine/src/fx.js';
import { kapakFontlari, kapakYazisi } from '/lib/kapak.js';
import { Parcaciklar } from '/engine/src/parcacik.js';

export const NAME = '2026-12-02-kapadokya';
export const FPS = 30;
export let DUR = 51;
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

// ---------------------------------------------------------------- dokular
const tuffTex = () => canvasTex(512, 512, (c, w, h) => {
  c.fillStyle = '#f2e9da'; c.fillRect(0, 0, w, h); const R = rng(8);
  for (let y = 0; y < h; y += 64) {                       // yatay kül katmanları
    c.fillStyle = (y / 64) % 2 ? 'rgba(224,198,186,.5)' : 'rgba(255,251,242,.55)';
    c.beginPath(); c.moveTo(0, y); for (let x = 0; x <= w; x += 32) c.lineTo(x, y + Math.sin(x / w * Math.PI * 4 + y) * 7); for (let x = w; x >= 0; x -= 32) c.lineTo(x, y + 34 + Math.sin(x / w * Math.PI * 2 + y) * 6); c.closePath(); c.fill();
  }
  for (let i = 0; i < 420; i++) { c.fillStyle = R() < .5 ? 'rgba(168,140,128,.28)' : 'rgba(255,252,244,.55)'; c.beginPath(); c.ellipse(R() * w, R() * h, 2 + R() * 9, 1.5 + R() * 4, 0, 0, 6.29); c.fill(); }
  for (let i = 0; i < 70; i++) { c.fillStyle = 'rgba(130,96,76,.5)'; c.beginPath(); c.arc(R() * w, R() * h, 1.5 + R() * 2.5, 0, 6.29); c.fill(); }
}, [1, 1]);
const skyTex = () => canvasTex(64, 512, (c, w, h) => {
  const gr = c.createLinearGradient(0, 0, 0, h);
  gr.addColorStop(0, '#2f78dc'); gr.addColorStop(.5, '#6fb4f0'); gr.addColorStop(.82, '#c4e2f6'); gr.addColorStop(1, '#ffe8c4'); c.fillStyle = gr; c.fillRect(0, 0, w, h);
});
const balloonTex = (a, b) => canvasTex(256, 128, (c, w, h) => { for (let k = 0; k < 8; k++) { c.fillStyle = k % 2 ? a : b; c.fillRect(k * w / 8, 0, w / 8 + 1, h); } c.fillStyle = 'rgba(255,255,255,.9)'; c.fillRect(0, h * .46, w, h * .08); });

// ---------------------------------------------------------------- yeraltı şehri (kesit)
const RD = 3, XL = -17, XR = 17, TOPK = k => -.6 - k * 2.9, BOT = k => TOPK(k) - 2.3;
const ROOMS = [[0, -3.4, 5.2], [1, -7, -3.5], [1, -1.5, 6], [2, -3, 2.6], [2, 4.4, 7.6], [3, -7.5, -3], [3, -1, 5], [4, -4, 1.8], [4, 3.6, 7.4],
  [5, -7, -2.6], [5, -.8, 4.6], [6, -4.5, .8], [6, 2.6, 7.2], [7, -3, 4]];
const SHAFT = [[0, 4.2, 5.0], [1, 1.4, 2.2], [2, -.6, .2], [3, .6, 1.4], [4, -.4, .4], [5, 0, .7], [6, -2.4, -1.6]];   // k ile k+1 arası merdiven boşluğu
const WELL = [8.6, 9.3];
const WALLX = .725, F0 = BOT(0), F1 = BOT(1), F7 = BOT(7);
const VX = 130, SX = 170;
function buildRock(g) {
  const tex = tuffTex(), mat = painted(tex);
  const rbox = (x0, x1, y0, y1) => {
    const w = x1 - x0, h = y1 - y0, geo = new THREE.BoxGeometry(w, h, RD), uv = geo.attributes.uv;
    for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * w / 5 + x0 / 5, uv.getY(i) * h / 5 + y0 / 5);
    const m = new THREE.Mesh(geo, mat); m.position.set((x0 + x1) / 2, (y0 + y1) / 2, -RD / 2); g.add(m); return m;
  };
  const strip = (y0, y1, gaps, tunnelH = 0) => {
    const gs = [...gaps].sort((a, b) => a[0] - b[0]); let x = XL, prevRoom = false;
    for (const [a, b, room] of [...gs, [XR, XR, false]]) { if (a > x + .01) rbox(x, a, tunnelH && prevRoom && room ? y0 + tunnelH : y0, y1); x = b; prevRoom = !!room; }
  };
  strip(TOPK(0), 0, [WELL]);
  for (let k = 0; k < 8; k++) {
    strip(BOT(k), TOPK(k), [...ROOMS.filter(r => r[0] === k).map(r => [r[1], r[2], true]), ...(k <= 6 ? [WELL] : [])], 1.45);
    if (k < 7) strip(TOPK(k + 1), BOT(k), [...SHAFT.filter(s => s[0] === k).map(s => [s[1], s[2]]), ...(k <= 5 ? [WELL] : [])]);
  }
  rbox(XL, XR, -44, BOT(7));
  // arka duvar (odaların dibi): daha koyu tüf
  const back = new THREE.Mesh(new THREE.PlaneGeometry(XR - XL, 44), new THREE.MeshLambertMaterial({ map: tex, color: '#a99cae' }));
  { const uv = back.geometry.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 6.8, uv.getY(i) * 8.8); }
  back.position.set(0, -22, -RD + .005); g.add(back);
  // oyma hissi: odaların üst köşeleri yuvarlak
  const R = .5, fs = new THREE.Shape(); fs.moveTo(0, 0); fs.lineTo(R, 0); fs.absarc(R, -R, R, Math.PI / 2, Math.PI, false); fs.closePath();
  const fg = new THREE.ExtrudeGeometry(fs, { depth: RD - .02, bevelEnabled: false, curveSegments: 8 });
  for (const [k, x0, x1] of ROOMS) {
    const a = new THREE.Mesh(fg, mat); a.position.set(x0, TOPK(k), -RD + .01); g.add(a);
    const b = new THREE.Mesh(fg, mat); b.rotation.y = Math.PI; b.position.set(x1, TOPK(k), -.01); g.add(b);
  }
  // kuyunun dibinde su
  const wt = box(g, WELL[1] - WELL[0], 1.1, RD - .1, new THREE.MeshLambertMaterial({ color: '#3f9ad0' }), (WELL[0] + WELL[1]) / 2, BOT(6) + .55, -RD / 2); wt.userData.noShadow = true;
  // kat levhaları (kesit yüzünde)
  for (let k = 0; k < 8; k++) {
    const p = new THREE.Mesh(new THREE.PlaneGeometry(.95, .35), new THREE.MeshBasicMaterial({ map: canvasTex(345, 126, (c, w, h) => {
      c.fillStyle = k === 7 ? '#ffd23a' : '#fff6e2'; c.strokeStyle = PLUM; c.lineWidth = 10; c.beginPath(); c.roundRect(6, 6, w - 12, h - 12, 30); c.fill(); c.stroke();
      c.fillStyle = PLUM; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = `800 ${h * .56}px Kapak, sans-serif`; c.fillText(`${k + 1}. kat`, w / 2, h * .54);
    }), transparent: true })); p.position.set(2.9, TOPK(k) + .3, .02); p.layers.set(1); g.add(p); (dyn.plates ||= []).push(p);
  }
}
const ladder = (g, x0, x1, k) => {            // k+1. katın zemininden k. katın zeminine (biraz taşar)
  const y0 = BOT(k + 1), y1 = BOT(k) + .55, wm = flat('#a8703c'), cx = (x0 + x1) / 2;
  for (const s of [-1, 1]) box(g, .07, y1 - y0, .07, wm, cx + s * .26, (y0 + y1) / 2, -1.5);
  for (let y = y0 + .3; y < y1 - .1; y += .36) box(g, .5, .05, .05, wm, cx, y, -1.5);
};
function lampNiche(g, scene, x, y, light = 0) {
  const n = new THREE.Mesh(new THREE.CircleGeometry(.2, 16), flat('#5a4038')); n.scale.y = 1.3; n.position.set(x, y, -RD + .02); g.add(n);
  const fl = new THREE.Mesh(new THREE.SphereGeometry(.06, 10, 8), new THREE.MeshBasicMaterial({ color: '#ffd27a' })); fl.scale.y = 1.6; fl.position.set(x, y - .08, -RD + .12); fl.layers.set(1); g.add(fl);
  glow(scene, [x, y - .05, -RD + .2], '#ffb060', 1.1, .5);
  if (light) { const p = new THREE.PointLight('#ffb468', light * .5, 6, 1.6); p.position.set(x, y, -RD + .7); scene.add(p); }
}
let kupGeo;
const kup = (g, x, y, z, s = 1, col = '#c8744a') => {
  kupGeo ||= new THREE.LatheGeometry([[0, 0], [.13, 0], [.3, .25], [.36, .55], [.28, .85], [.14, 1.0], [.18, 1.08]].map(p => new THREE.Vector2(...p)), 14);
  const m = new THREE.Mesh(kupGeo, flat(col)); m.scale.setScalar(s); m.position.set(x, y, z); g.add(m); return m;
};
function buildCity(scene) {
  const g = new THREE.Group(); scene.add(g);
  buildRock(g);
  for (const [k, x0, x1] of SHAFT) ladder(g, x0, x1, k);
  const stone = flat('#d8c6a4'), wood = flat('#a8703c'), dark = flat('#3a2a2c');
  // 1. kat: kiler (solda) ve duvarın arkasındaki gizli oda
  for (const y of [F0 + 1.0, F0 + 1.6]) box(g, 1.7, .06, .34, wood, -1.3, y, -RD + .2);
  { const JC = ['#d8483f', '#f0b83a', '#6aa84a', '#c8744a', '#8a5ab8', '#e88a3a']; let i = 0;
    for (const y of [F0 + 1.03, F0 + 1.63]) for (let x = -2.0; x <= -.6; x += .34) { const j = cyl(g, .11, .12, .26, flat(JC[i % 6]), x, y + .13, -RD + .2, 12); cyl(g, .09, .09, .04, flat('#f4ecd8'), x, y + .28, -RD + .2, 12); i++; } }
  ball(g, .3, flat('#e2cfa6'), -3.0, F0 + .26, -2.5, .9); ball(g, .26, flat('#d8c296'), -2.5, F0 + .22, -2.65, .9); lampNiche(g, scene, .1, F0 + 1.75, 5);
  lampNiche(g, scene, 4.65, F0 + 1.7, 4);
  // gizli odanın arka duvarında geçit ve teker taş kapı
  const dsh = new THREE.Shape(); dsh.moveTo(-.5, 0); dsh.lineTo(-.5, 1.2); dsh.absarc(0, 1.2, .5, Math.PI, 0, true); dsh.lineTo(.5, 0); dsh.closePath();
  const door = new THREE.Mesh(new THREE.ShapeGeometry(dsh, 12), flat('#2c1c24')); door.position.set(1.7, F0, -RD + .03); g.add(door);
  dyn.disc = new THREE.Group(); dyn.disc.position.set(2.95, F0 + .95, -RD + .42); scene.add(dyn.disc);
  { const d = new THREE.Mesh(new THREE.CylinderGeometry(.95, .95, .3, 30), flat('#d2bf9c')); d.rotation.x = Math.PI / 2; dyn.disc.add(d);
    const hole = new THREE.Mesh(new THREE.CylinderGeometry(.15, .15, .32, 14), flat('#4a3830')); hole.rotation.x = Math.PI / 2; dyn.disc.add(hole);
    for (let k = 0; k < 5; k++) { const a = k * 1.2566 + .4, p = new THREE.Mesh(new THREE.CylinderGeometry(.07, .07, .31, 10), flat('#a8926e')); p.rotation.x = Math.PI / 2; p.position.set(Math.cos(a) * .62, Math.sin(a) * .62, 0); dyn.disc.add(p); } }
  // 2. kat: ahır
  for (const x of [-.3, 1.0, 2.3]) { box(g, 1.1, .5, .5, stone, x, F1 + .25, -RD + .3); box(g, .9, .04, .34, dark, x, F1 + .51, -RD + .3).userData.noShadow = true; ball(g, .3, flat('#e8c860'), x, F1 + .5, -RD + .3, .5); }
  ball(g, .75, flat('#ecd070'), -.6, F1, -1.4, .7); ball(g, .5, flat('#e2c45c'), .25, F1, -1.0, .6);
  for (const x of [.35, 1.65]) { const r = new THREE.Mesh(new THREE.TorusGeometry(.09, .02, 6, 14), flat('#6a5a52')); r.position.set(x, F1 + 1.0, -RD + .04); g.add(r); }
  lampNiche(g, scene, 3.5, F1 + 1.7, 5);
  lampNiche(g, scene, -5.2, F1 + 1.6); kup(g, -6.2, F1, -1.6, .9); kup(g, -5.5, F1, -2.1, .75, '#b8643e');
  // 3. kat: mutfak (ocak, kazanlar)
  { const f = BOT(2); const ov = ball(g, .8, flat('#dcc8a2'), -1.4, f, -2.1, .95); const mo = new THREE.Mesh(new THREE.CircleGeometry(.32, 16), new THREE.MeshBasicMaterial({ color: '#ff9a3a' })); mo.position.set(-1.4, f + .35, -1.29); mo.layers.set(1); g.add(mo);
    glow(scene, [-1.4, f + .4, -1.2], '#ff8a30', 1.3, .6); const p = new THREE.PointLight('#ff9a48', 2.5, 6, 1.6); p.position.set(-1.4, f + .8, -1.0); scene.add(p);
    const soot = new THREE.Mesh(new THREE.CircleGeometry(.7, 16), new THREE.MeshBasicMaterial({ color: '#4a3a40', transparent: true, opacity: .45 })); soot.scale.y = 1.4; soot.position.set(-1.4, f + 1.6, -RD + .03); g.add(soot);
    for (const [x, r] of [[.6, .26], [1.25, .2]]) { cyl(g, r, r * .8, r * 1.3, flat('#4a4658'), x, f + r * .65, -1.9, 14); cyl(g, r * 1.05, r * 1.05, .04, flat('#6a667a'), x, f + r * 1.32, -1.9, 14); }
    box(g, 1.3, .06, .34, wood, .9, f + 1.35, -RD + .2); for (const x of [.5, .9, 1.3]) cyl(g, .1, .08, .16, flat('#c8744a'), x, f + 1.46, -RD + .2, 10);
    lampNiche(g, scene, 5.9, f + 1.6); kup(g, 5.2, f, -1.8, .9); kup(g, 6.6, f, -1.4, .8, '#b8643e'); }
  // 4. kat: küp deposu
  { const f = BOT(3); for (let x = 2.1; x <= 4.6; x += .62) kup(g, x, f, -2.3, 1.05, x % 1.24 < .62 ? '#c8744a' : '#b8643e'); for (let x = 2.4; x <= 4.4; x += .66) kup(g, x, f, -1.5, .8);
    lampNiche(g, scene, 0, f + 1.7, 4); lampNiche(g, scene, -5.4, f + 1.6); ball(g, .6, flat('#ecd070'), -6.4, f, -1.6, .7); }
  // 5. kat: kuyu odası
  { const f = BOT(4); cyl(g, .62, .66, .6, stone, -1.9, f + .3, -1.7, 20); cyl(g, .46, .46, .02, new THREE.MeshLambertMaterial({ color: '#2f86c4' }), -1.9, f + .61, -1.7, 20).userData.noShadow = true;
    for (const s of [-1, 1]) box(g, .08, 1.5, .08, wood, -1.9 + s * .62, f + .75, -1.7); box(g, 1.4, .08, .08, wood, -1.9, f + 1.5, -1.7);
    cyl(g, .012, .012, .7, dark, -1.9, f + 1.15, -1.7, 6); cyl(g, .13, .1, .2, wood, -1.9, f + .82, -1.7, 12);
    lampNiche(g, scene, -3.2, f + 1.65, 4); lampNiche(g, scene, 5.6, f + 1.6); box(g, 1.6, .5, .6, stone, 5.4, f + .25, -2.4); }
  // 6. kat: sofra
  { const f = BOT(5); box(g, 2.0, .12, .8, stone, 2.9, f + .62, -1.9); for (const x of [2.2, 3.6]) box(g, .3, .6, .6, stone, x, f + .3, -1.9);
    for (const x of [2.4, 2.9, 3.4]) cyl(g, .1, .07, .12, flat('#c8744a'), x, f + .74, -1.9, 10); lampNiche(g, scene, 1.6, f + 1.7); lampNiche(g, scene, -4.6, f + 1.6); kup(g, -6.0, f, -1.8); kup(g, -5.2, f, -2.2, .8, '#b8643e'); }
  // 7. kat
  { const f = BOT(6); for (let x = -4.0; x <= -2.9; x += .6) kup(g, x, f, -2.2, .95); lampNiche(g, scene, -1.2, f + 1.7); lampNiche(g, scene, 5.0, f + 1.6); ball(g, .55, flat('#ecd070'), 6.2, f, -1.7, .7); }
  // 8. kat: büyük salon
  { box(g, 2.2, .45, .5, stone, 2.6, F7 + .22, -RD + .3); box(g, 1.2, .45, .5, stone, -.4, F7 + .22, -RD + .3); lampNiche(g, scene, 1.6, F7 + 1.75, 5); lampNiche(g, scene, -1.0, F7 + 1.7); kup(g, 3.5, F7, -1.2, .9); }
  shadows(g);
  // kilerle gizli odayı ayıran duvar: vurunca yıkılan taşlar
  dyn.blocks = []; const Rb = rng(31), bm = painted(stoneTex({ base: '#e2d0aa', seam: '#a08a66', bw: 128, bh: 128 }));
  for (let j = 0; j < 6; j++) for (let i = 0; i < 2; i++) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(.25, .383, 1.48), bm); m.castShadow = m.receiveShadow = true; scene.add(m);
    dyn.blocks.push({ m, p0: V(WALLX, F0 + (j + .5) * .383, -.76 - i * 1.49), p1: V(.95 + Rb() * .5, F0 + .125 + (j > 3 ? .25 : 0), -.5 - i * 1.3 - Rb() * .5), rz: (Rb() < .5 ? -1 : 1) * Math.PI / 2, d: (5 - j) * .035 + Rb() * .05, keep: j % 2 === 0 });
  }
  // oyulan niş (12. satır) ve içindeki kandil
  const ns = new THREE.Shape(); ns.moveTo(-.38, 0); ns.lineTo(-.38, .5); ns.absarc(0, .5, .38, Math.PI, 0, true); ns.lineTo(.38, 0); ns.closePath();
  dyn.niche = new THREE.Mesh(new THREE.ShapeGeometry(ns, 12), flat('#2c1c24')); dyn.niche.position.set(-2.6, F0 + .95, -RD + .03); scene.add(dyn.niche);
  dyn.nFlame = new THREE.Mesh(new THREE.SphereGeometry(.07, 10, 8), new THREE.MeshBasicMaterial({ color: '#ffd27a' })); dyn.nFlame.scale.y = 1.6; dyn.nFlame.position.set(-2.6, F0 + 1.15, -RD + .12); dyn.nFlame.layers.set(1); scene.add(dyn.nFlame);
  dyn.nGlow = glow(scene, [-2.6, F0 + 1.2, -RD + .2], '#ffb060', 1.2, .6);
  // şehrin eski sakinleri (9. satır): odalarda beliren minik yumurta kafalar
  dyn.minis = []; const Rm = rng(5), MC = ['#d8483f', '#3f8fe0', '#3fbf7a', '#f0b83a', '#8a5ab8', '#27b0a8', '#e88a3a'];
  for (const [k, x0, x1] of ROOMS) for (let x = x0 + .6; x < x1 - .5; x += .85 + Rm() * .5) {
    const q = new THREE.Group(), s = .8 + Rm() * .35; cyl(q, .17, .22, .6, flat(MC[Math.floor(Rm() * 7)]), 0, .3, 0, 10); const hd = ball(q, .27, flat('#ffffff'), 0, .82, 0, .92); hd.scale.x = 1.08;
    q.position.set(x, BOT(k), -.9 - Rm() * 1.3); q.scale.setScalar(s); q.visible = false; scene.add(q); dyn.minis.push({ q, s, d: Rm() });
  }
}

// ---------------------------------------------------------------- yeryüzü
function buildSurface(scene) {
  const g = new THREE.Group(); scene.add(g);
  const sky = new THREE.Mesh(new THREE.PlaneGeometry(1100, 240), new THREE.MeshBasicMaterial({ map: skyTex(), depthWrite: false, fog: false })); sky.position.set(70, 85, -250); g.add(sky);
  const gt = tuffTex(); gt.repeat.set(140, 60);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(700, 300), new THREE.MeshLambertMaterial({ map: gt, color: '#f4ead8' })); ground.rotation.x = -Math.PI / 2; ground.position.set(90, 0, -150); g.add(ground);
  // taş ev (kilerin üstünde)
  const hs = painted(stoneTex({ base: '#eedfc2', seam: '#b09a74', bw: 96, bh: 48, rep: [2, 1.5] }));
  box(g, 4.4, 3, 4.4, hs, -1.0, 1.5, -2.25); box(g, 4.8, .22, 4.8, flat('#dcc8a4'), -1.0, 3.11, -2.25); box(g, .5, .7, .5, hs, .4, 3.55, -3.2);
  const dr = new THREE.Mesh(new THREE.PlaneGeometry(.95, 1.8), flat('#8a4f2a')); dr.position.set(-2.0, .9, -.04); g.add(dr);
  const kn = new THREE.Mesh(new THREE.CircleGeometry(.06, 10), flat('#f0c040')); kn.position.set(-1.7, .9, -.03); g.add(kn);
  const wn = new THREE.Mesh(new THREE.PlaneGeometry(.9, .9), flat('#6fa8d8')); wn.position.set(.0, 1.85, -.04); g.add(wn);
  for (const [w, h, x, y] of [[1.06, .08, 0, 2.34], [1.06, .08, 0, 1.36], [.08, .9, -.49, 1.85], [.08, .9, .49, 1.85], [.06, .9, 0, 1.85]]) box(g, w, h, .06, flat('#8a4f2a'), x, y, -.03);
  // kuyu ağzı
  for (const s of [-1, 1]) box(g, .16, .6, RD, flat('#d8c6a4'), (WELL[0] + WELL[1]) / 2 + s * .5, .3, -RD / 2);
  // peri bacaları
  const R = rng(12), CC = ['#eedfc4', '#e8d0b0', '#f2e6cc', '#e6c8aa'];
  const chimney = (x, z, r, h, k) => {
    cyl(g, r * .34, r, h, flat(CC[k % 4]), x, h / 2, z, 12);
    const cap = new THREE.Mesh(new THREE.ConeGeometry(r * .62, r * 1.1, 12), flat(k % 3 ? '#9a8474' : '#8a7868')); cap.position.set(x, h + r * .42, z); g.add(cap);
    if (r > 1.5) { const d = new THREE.Mesh(new THREE.CircleGeometry(.3, 12), flat('#4a3830')); d.scale.y = 1.5; d.position.set(x, 1.2, z + r * .86); d.rotation.x = -.2; g.add(d); }
  };
  [[-7.5, -7, 1.7, 6], [5.5, -9, 1.9, 7], [9.5, -6, 1.3, 4.5], [-12, -12, 2.0, 8], [13, -14, 2.2, 8.5], [-4.5, -16, 1.8, 7], [3, -20, 2.4, 9.5], [-17, -22, 2.4, 9], [19, -24, 2.2, 8], [8, -30, 2.6, 11],
    [-9, -32, 2.6, 10], [-24, -34, 2.8, 11], [25, -38, 2.8, 12], [0, -44, 3, 12], [15, -50, 3, 13], [-16, -52, 3.2, 13], [-32, -30, 2.4, 9], [32, -28, 2.4, 9]].forEach(([x, z, r, h], k) => chimney(x, z, r, h, k));
  for (let i = 0; i < 16; i++) { const r = 16 + R() * 22, d = new THREE.Mesh(new THREE.SphereGeometry(r, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), flat(['#f0dcc0', '#ecd0b4', '#f4e4cc', '#e8c8b0'][i % 4])); d.scale.set(1, .22 + R() * .2, .6); d.position.set(-140 + i * 22 + R() * 10, -.2, -75 - R() * 70); d.userData.noShadow = true; g.add(d); }
  // balonlar
  dyn.balloons = [[-14, 12, -80, 3, '#e2463f', '#fff2d8'], [9, 15, -92, 3.2, '#f0b83a', '#2b6fc8'], [18, 10, -72, 2.6, '#3fbf7a', '#fff2d8'], [-6, 51, -85, 3.2, '#8a5ab8', '#f0b83a'], [14, 55, -95, 3, '#e2463f', '#2b6fc8'], [-21, 17, -100, 3, '#27b0a8', '#fff2d8'], [2, 11, -112, 2.8, '#e88a3a', '#fff2d8']].map(([x, y, z, r, a, b]) => {
    const q = new THREE.Group(); const m = new THREE.Mesh(new THREE.SphereGeometry(r, 24, 16), new THREE.MeshLambertMaterial({ map: balloonTex(a, b) })); m.scale.set(1, 1.18, 1); m.userData.noShadow = true; q.add(m);
    const nk = cyl(q, r * .32, r * .18, r * .5, flat(a), 0, -r * 1.25, 0, 12); nk.userData.noShadow = true; const bs = box(q, r * .3, r * .26, r * .3, flat('#a8703c'), 0, -r * 1.75, 0); bs.userData.noShadow = true;
    q.position.set(x, y, z); g.add(q); return { q, y, ph: x };
  });
  // ---- yanardağ seti (x = VX)
  const vol = cyl(g, 1.7, 8.5, 7, flat('#9a8272'), VX, 3.5, -16, 28); vol.userData.noShadow = true;
  const lava = new THREE.Mesh(new THREE.CircleGeometry(1.5, 20), new THREE.MeshBasicMaterial({ color: '#ff7a2a' })); lava.rotation.x = -Math.PI / 2; lava.position.set(VX, 7.02, -16); g.add(lava);
  for (const [dx, w] of [[-.5, .5], [.7, .4]]) { const l = box(g, w, 3.2, .1, new THREE.MeshBasicMaterial({ color: '#ff8a3a' }), VX + dx, 5.5, -14.2 + Math.abs(dx)); l.rotation.x = -.5; l.userData.noShadow = true; }
  dyn.ash = [0, 1, 2, 3].map(k => { const m = new THREE.Mesh(new THREE.BoxGeometry(3.4, 1, 2.0), new THREE.MeshLambertMaterial({ color: '#8f8a96' })); m.castShadow = m.receiveShadow = true; g.add(m); return m; });
  const hd = new THREE.Shape(); hd.moveTo(-.22, 0); hd.lineTo(-.22, .3); hd.absarc(0, .3, .22, Math.PI, 0, true); hd.lineTo(.22, 0); hd.closePath();
  dyn.ashDoor = new THREE.Mesh(new THREE.ShapeGeometry(hd, 10), flat('#4a3830')); g.add(dyn.ashDoor);
  dyn.ashWin = new THREE.Mesh(new THREE.CircleGeometry(.13, 12), flat('#4a3830')); g.add(dyn.ashWin);
  { const ub = box(g, 110, 30, RD, new THREE.MeshLambertMaterial({ map: gt, color: '#f4ead8' }), 150, -15, -RD / 2); ub.userData.noShadow = true; }
  // ---- sabun seti (x = SX)
  const bt = tileTex({ a: '#bfe0ea', b: '#e9f4f6', ink: '#8ab0c0', rep: [12, 7] });
  const bw = new THREE.Mesh(new THREE.PlaneGeometry(16, 9), painted(bt)); bw.position.set(SX, 4, -1.6); g.add(bw);
  box(g, 9, .18, 3.4, painted(woodTex({ base: '#c89058', plank: 96, rep: [3, 1] })), SX, .81, .2);
  const ss = new THREE.Shape(); ss.roundRect ? null : null;
  const rr = (s, x, y, w, h, r) => { s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r); s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h); s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r); s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y); };
  rr(ss, -.72, 0, 1.44, .66, .14);
  const soap = new THREE.Mesh(new THREE.ExtrudeGeometry(ss, { depth: .6, bevelEnabled: true, bevelThickness: .05, bevelSize: .05, bevelSegments: 3, curveSegments: 10 }), flat('#bfe8cc')); soap.position.set(SX, .95, .1); g.add(soap);
  const hs2 = new THREE.Shape(); hs2.moveTo(-.13, 0); hs2.lineTo(-.13, .2); hs2.absarc(0, .2, .13, Math.PI, 0, true); hs2.lineTo(.13, 0); hs2.closePath();
  dyn.scoops = [[-.44, .12], [0, .12], [.44, .12], [-.22, .0], [.22, .0]].map(([dx, dy], k) => { const m = new THREE.Mesh(new THREE.ShapeGeometry(hs2, 10), flat('#5f9a78')); m.position.set(SX + dx, 1.06 + dy + (k > 2 ? -.04 : .12), .76); m.scale.setScalar(k > 2 ? .7 : 1); g.add(m); return m; });
  dyn.spoon = new THREE.Group(); { const b = new THREE.Mesh(new THREE.SphereGeometry(.13, 16, 10), flat('#dfe4ee')); b.scale.set(1, .35, .8); dyn.spoon.add(b); const h = new THREE.Mesh(new THREE.CylinderGeometry(.022, .03, .7, 8), flat('#dfe4ee')); h.rotation.z = -1.1; h.position.set(.36, .2, 0); dyn.spoon.add(h); } scene.add(dyn.spoon);
  dyn.curls = [0, 1, 2].map(k => { const m = new THREE.Mesh(new THREE.TorusGeometry(.06, .02, 6, 12, 4.4), flat('#d8f4e2')); scene.add(m); return m; });
  // ---- ışık: gün ışığı kamerayı izler (gölge alanı), gökyüzü dolgusu
  const L = new THREE.Group();
  L.add(new THREE.HemisphereLight('#d4e2ff', '#b4a8b4', 1.75));
  const sun = new THREE.DirectionalLight('#fff3e2', 2.9); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -19, right: 19, top: 22, bottom: -22, near: 1, far: 90 }); sun.shadow.bias = -.0008; sun.shadow.radius = 3; L.add(sun); L.add(sun.target);
  dyn.sun = sun; dyn.sunDir = V(10, -16, -18).normalize();
  scene.add(L);
  shadows(g); ground.castShadow = false; bw.castShadow = false;
  // güneş ve kar (14. satır)
  dyn.sunDisc = new THREE.Mesh(new THREE.CircleGeometry(.8, 28), new THREE.MeshBasicMaterial({ color: '#ffd23a' })); dyn.sunDisc.layers.set(1); dyn.sunDisc.position.set(-4.6, 4.9, -6); scene.add(dyn.sunDisc);
  dyn.sunGlow = glow(scene, [-4.6, 4.9, -5.9], '#ffe08a', 4.2, .8);
  const Rs = rng(44); dyn.snow = Array.from({ length: 46 }, () => { const m = new THREE.Mesh(new THREE.CircleGeometry(.045 + Rs() * .03, 8), new THREE.MeshBasicMaterial({ color: '#ffffff' })); m.layers.set(1); scene.add(m); return { m, x: -6.5 + Rs() * 13.5, z: -3 + Rs() * 2.6, ph: Rs(), v: .9 + Rs() * .7 }; });
  dyn.snowCap = [box(scene, 4.84, .14, 4.84, new THREE.MeshLambertMaterial({ color: '#ffffff' }), -1.0, 3.29, -2.25)];
  { const sg = new THREE.Mesh(new THREE.PlaneGeometry(40, 30), new THREE.MeshLambertMaterial({ color: '#ffffff', transparent: true, opacity: 0 })); sg.rotation.x = -Math.PI / 2; sg.position.set(0, .02, -15); scene.add(sg); dyn.snowCap.push(sg); }
}
function thermo(scene, w, h) {
  const c = document.createElement('canvas'); c.width = 160; c.height = 480; const g = c.getContext('2d');
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false })); m.layers.set(1); m.renderOrder = 20; scene.add(m);
  let last = '';
  m.userData.set = (f, col) => {
    const key = Math.round(f * 60) + col; if (key === last) return; last = key;
    g.clearRect(0, 0, 160, 480); g.fillStyle = '#fffaf0'; g.strokeStyle = PLUM; g.lineWidth = 10;
    g.beginPath(); g.roundRect(50, 14, 60, 370, 30); g.fill(); g.stroke(); g.beginPath(); g.arc(80, 404, 64, 0, 6.29); g.fill(); g.stroke();
    g.fillStyle = col; g.beginPath(); g.arc(80, 404, 46, 0, 6.29); g.fill();
    const top = 352 - f * 300; g.beginPath(); g.roundRect(65, top, 30, 404 - top, 15); g.fill();
    g.strokeStyle = PLUM; g.lineWidth = 5; for (let k = 0; k < 6; k++) { g.beginPath(); g.moveTo(116, 56 + k * 56); g.lineTo(138, 56 + k * 56); g.stroke(); }
    tex.needsUpdate = true;
  };
  return m;
}

export const LOOK = {
  sen: { hair: '#3a2a24', cloth: '#27b0a8', collar: true, pocket: true, height: 1.6, headW: 276, headH: 258 },
  ev: { hat: 'kulah', hatColor: '#7a5a48', mustache: '#3a2a24', cloth: '#b8563a', buttons: '#f6d67a', collar: true, height: 1.72, headW: 292, headH: 266 },
};

const WIDE = { pos: [0, -1, 51.5], look: [0, -1, 0], fov: 50 };
function cameraPath() {
  const keys = [
    { t: 0, ...WIDE, creep: .05, drift: 0 },
    { t: 1.75, dur: 1.45, pos: [.4, -3.6, 25], look: [.4, -3.8, 0], fov: 50, creep: .25, drift: .02 },                       // hızlı itme: ilk katlar
    { t: T.l2 + .1, dur: .3, move: 'whip', pos: [-1.2, 1.9, 10.5], look: [-1.0, 2.35, -3], fov: 50, creep: .3, drift: .04 },  // yeryüzü
    { t: T.kiler + .15, dur: .5, pos: [-.4, F0 + 1.45, 5.6], look: [-.35, F0 + 1.2, -1.3], fov: 46, creep: .25, drift: .02 },
    { t: T.arkada + .25, dur: .5, pos: [1.95, F0 + 1.45, 6.4], look: [2.05, F0 + 1.2, -1.3], fov: 48, creep: .25, drift: .02 },
    { t: T.l4 + .05, dur: .28, move: 'whip', pos: [2.05, F0 + 1.4, 3.6], look: [2.1, F0 + 1.3, -1.3], fov: 44, creep: .3, drift: .02 },
    { t: T.l5 + .3, dur: .5, pos: [3.9, F0 + 1.5, 5.8], look: [4.2, F0 + .7, -1.5], fov: 46, creep: .2, drift: .01 },
    { t: T.alt + .2, dur: .6, pos: [2.4, F1 + 1.45, 7.6], look: [2.3, F1 + 1.2, -1.3], fov: 50, creep: .25, drift: .03 },
    { t: T.l6 + .05, dur: .28, move: 'whip', pos: [2.85, F1 + 1.4, 3.8], look: [2.9, F1 + 1.3, -1.3], fov: 44, creep: .3, drift: .02 },
    { t: T.l7 + .3, dur: .4, pos: [.8, F1 + 1.3, 9.5], look: [.8, F1 + 1.0, -1.3], fov: 50, creep: 0, drift: 0 },
    { t: T.mutfak + .2, dur: T.mutfak - T.l7 - .15, pos: [.8, BOT(2) + 1.3, 9.5], look: [.8, BOT(2) + 1.0, -1.3], fov: 50, creep: 0, drift: 0 },
    { t: T.kuyu + .25, dur: T.kuyu - T.mutfak, pos: [.8, BOT(4) + 1.3, 9.5], look: [.8, BOT(4) + 1.0, -1.3], fov: 50, creep: 0, drift: 0 },
    { t: T.sekiz + .45, dur: T.sekiz - T.kuyu + .15, pos: [.6, F7 + 1.5, 8.5], look: [.6, F7 + 1.2, -1.3], fov: 50, creep: .2, drift: .02 },
    { t: T.l8 + .1, dur: .3, move: 'whip', pos: [.95, F7 + 1.4, 3.9], look: [1.0, F7 + 1.3, -1.3], fov: 44, creep: .35, drift: 0 },
    { t: T.cunku + .15, dur: .4, move: 'whip', pos: [0, -11.5, 40], look: [0, -11.5, 0], fov: 50, creep: .12, drift: .02 },
    { t: T.peki + .2, dur: .5, pos: [2.7, 1.5, 8.2], look: [2.6, 2.3, -4], fov: 50, creep: .2, drift: .02 },
    { t: T.asagi + .15, dur: .5, pos: [2.4, -5.4, 12.5], look: [2.2, -6.8, 0], fov: 50, creep: .2, drift: .02 },
    { t: T.isin + .1, dur: .3, move: 'whip', pos: [-2.55, F0 + 1.4, 4.4], look: [-2.7, F0 + 1.2, -1.3], fov: 44, creep: .3, drift: .01 },
    { t: T.burasi2 + .05, dur: .4, move: 'whip', pos: [VX, 1.6, 9.5], look: [VX, 1.2, -6], fov: 50, creep: .15, drift: .01 },
    { t: T.kolay + .05, dur: .4, move: 'whip', pos: [-1.9, F0 + 1.4, 3.9], look: [-1.95, F0 + 1.2, -2], fov: 44, creep: .3, drift: .01 },
    { t: T.ama + .3, dur: .5, pos: [-.3, -2.2, 16], look: [-.3, -2.9, 0], fov: 50, creep: .15, drift: .01 },
    { t: T.tipki + .05, dur: .4, move: 'whip', pos: [SX, 1.6, 4.6], look: [SX, 1.25, 0], fov: 40, creep: .2, drift: .01 },
    { t: T.ustelik + .05, dur: .4, move: 'whip', pos: [.2, -.6, 14.5], look: [.2, -.9, -1], fov: 50, creep: .12, drift: .01 },
    { t: T.tehlike + .05, dur: .3, move: 'whip', pos: [2.3, F0 + 1.45, 6.2], look: [2.35, F0 + 1.2, -1.5], fov: 48, creep: .2, drift: .01 },
    { t: T.yani + .1, dur: .3, move: 'whip', pos: [-1.3, F0 + 1.45, 6.0], look: [-1.3, F0 + 1.2, -1.3], fov: 46, creep: .25, drift: .01 },
    { t: T.o + .25, dur: .45, move: 'whip', ...WIDE, creep: .2, drift: 0 },                                                    // döngü: ilk planın kadrajı
  ];
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(T.hit, .35); cp.kick(T.cok + .05, .7); cp.kick(T.yanar + .2, .5); cp.kick(T.shut, .5);
  for (const h of T.hops) cp.kick(h, .3);
  return cp;
}

export async function setup(ctx) {
  W = wordTimes(ctx.words);
  const last = ctx.words[ctx.words.length - 1];
  DUR = Math.ceil((last.end + .45) * FPS) / FPS;
  T = { l2: W("Kapadokya'da"), kiler: W('kilerindesin'), onar: W('onarıyor'), cekic: W('Çekici'), vur: W('vuruyor'), cok: W('çöküyor'), arkada: W('arkada'), oda: W('oda'),
    l4: W('Ev', 2), sevin: W('seviniyor'), kilerim: W('Kilerim'), buyudu: W('büyüdü'), l5: W('Odanın'), merdiven: W('merdiven'), alt: W('alt'), ahir: W('ahır'),
    l6: W('Ev', 3), cos: W('coşuyor'), ahirim: W('Ahırım'), oldu: W('oldu'), l7: W('İniyorsun'), mutfak: W('mutfaklar'), kuyu: W('kuyular'), sekiz: W('sekizinci'),
    l8: W('Ev', 4), ses: W('ses'), agzi: W('ağzı'), cunku: W('Çünkü'), tahmin: W('tahminen'), yirmi: W('yirmi'), sehri: W('şehri'),
    peki: W('Peki'), yukari: W('yukarıya'), asagi: W('aşağıya'), isin: W('İşin'), kayada: W('kayada'), burasi2: W('burası', 2), sikis: W('sıkışmış'), yanar: W('yanardağ'), kulu: W('külü'),
    kolay: W('Kolayca'), oyul: W('oyuluyor'), ama: W('ama'), cokm: W('çökmüyor'), tipki: W('Tıpkı'), sabun: W('sabunu'), kasik: W('kaşıkla'), oymak: W('oymak'), gibi: W('gibi'),
    ustelik: W('Üstelik'), yazin: W('yazın'), kisin: W('kışın'), sicak: W('sıcaklık'), degis: W('değişmiyor'), tehlike: W('Tehlike'), teker: W('teker'), kapilar: W('kapılar'), kapan: W('kapanıyordu'),
    yani: W('Yani'), tasim: W('taşımıyorsun'), oyuy: W('oyuyorsun'), o: W('O'), sehir2: W('şehir', 2), end: last.end };
  T.hookEnd = T.l2 - .08; T.hit = T.vur + .22; T.shut = T.kapan + .55;
  T.hops = [0, 1, 2, 3].map(k => T.cokm + .05 + k * .32).filter(h => h < T.tipki - .15);
  const { scene } = ctx;
  scene.background = new THREE.Color('#c4e2f6');
  scene.fog = new THREE.Fog('#f2e6d2', 110, 380);
  await kapakFontlari();
  dyn.cards = [];
  buildSurface(scene); buildCity(scene);
  // çekiç ve külünk
  dyn.hammer = new THREE.Group(); cyl(dyn.hammer, .028, .028, .5, flat('#a8703c'), 0, .2, 0, 8); box(dyn.hammer, .24, .14, .14, flat('#6a667a'), 0, .47, 0); scene.add(dyn.hammer);
  dyn.pick = new THREE.Group(); cyl(dyn.pick, .026, .026, .5, flat('#a8703c'), 0, .2, 0, 8); box(dyn.pick, .36, .06, .06, flat('#6a667a'), 0, .46, 0); scene.add(dyn.pick);
  for (const o of [dyn.hammer, dyn.pick, dyn.disc]) shadows(o);
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  dyn.armE = new Arm3D(scene, cast.ev); dyn.armS = new Arm3D(scene, cast.sen);
  dyn.c20 = card(scene, 6, 2.5, (c, w, h) => {
    roundCard(c, w, h); c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillStyle = '#c8323a'; c.font = `800 ${h * .4}px Kapak, sans-serif`; c.fillText('≈ 20.000', w / 2, h * .4);
    c.fillStyle = PLUM; c.font = `600 ${h * .2}px Kapak, sans-serif`; c.fillText('kişilik yeraltı şehri', w / 2, h * .74);
  }, { pw: 960 });
  const arrow = up => card(scene, 1.6, 1.6, (c, w, h) => {
    c.translate(w / 2, h / 2); if (!up) c.rotate(Math.PI); c.fillStyle = up ? '#8894ac' : '#ff6b5a'; c.strokeStyle = PLUM; c.lineWidth = w * .05; c.lineJoin = 'round';
    c.beginPath(); c.moveTo(0, -h * .42); c.lineTo(w * .36, -h * .02); c.lineTo(w * .14, -h * .02); c.lineTo(w * .14, h * .4); c.lineTo(-w * .14, h * .4); c.lineTo(-w * .14, -h * .02); c.lineTo(-w * .36, -h * .02); c.closePath(); c.fill(); c.stroke();
  });
  dyn.up = arrow(true); dyn.down = arrow(false);
  dyn.thOut = thermo(scene, .85, 2.55); dyn.thOut.position.set(2.15, 1.75, -.5);
  dyn.thIn = thermo(scene, .75, 2.25); dyn.thIn.position.set(-2.5, F0 + 1.2, -.5);
  PF = new Parcaciklar(scene);
  PF.ekle('toz', { t: T.cok + .05, pos: [.9, F0 + .3, -1.2], olcek: 1.5 });
  PF.ekle('duman', { t: T.burasi2 - .1, pos: [VX, 7.3, -16], olcek: 3.4, sure: 2.6 });
  PF.ekle('kivilcim', { t: T.oyuy + .12, pos: [-2.6, F0 + 1.45, -2.6] });
  dyn.cam = cameraPath();
  const cue = (t, type, extra = {}) => CUES.push({ t: +t.toFixed(3), type, ...extra });
  cue(.05, 'rise', { dur: 1.2 }); cue(T.l2, 'whoosh'); cue(T.kiler - .2, 'rise', { dur: .4 }); cue(T.onar, 'lock'); cue(T.onar + .35, 'lock');
  cue(T.cekic, 'rise', { dur: .7 }); cue(T.hit, 'boom'); cue(T.cok + .05, 'boom'); cue(T.cok + .1, 'scrape', { dur: .7 }); cue(T.oda, 'shimmer');
  cue(T.l4 - .1, 'whoosh'); cue(T.kilerim, 'laugh', { dur: 1.2 }); cue(T.l5 + .05, 'rise', { dur: .5 }); cue(T.merdiven, 'lock'); cue(T.alt - .2, 'rise', { dur: .6 }); cue(T.ahir, 'shimmer');
  cue(T.l6 - .1, 'whoosh'); cue(T.ahirim, 'laugh', { dur: 1.4 }); cue(T.l7, 'rise', { dur: .8 }); cue(T.mutfak + .2, 'lock'); cue(T.kuyu + .25, 'lock'); cue(T.sekiz + .45, 'boom');
  cue(T.l8 - .1, 'whoosh'); cue(T.agzi, 'cut'); cue(T.cunku - .1, 'whoosh'); cue(T.tahmin, 'rise', { dur: 1.0 }); cue(T.yirmi, 'shimmer');
  cue(T.peki, 'rise', { dur: .5 }); cue(T.yukari, 'lock'); cue(T.asagi, 'rise', { dur: .5 }); cue(T.isin - .1, 'whoosh'); cue(T.kayada, 'lock'); cue(T.kayada + .25, 'lock');
  cue(T.burasi2 - .15, 'whoosh'); cue(T.burasi2 + .1, 'wind', { dur: 1.2 }); cue(T.yanar + .2, 'boom'); cue(T.kolay - .15, 'whoosh'); cue(T.oyul, 'scrape', { dur: .7 });
  for (const h of T.hops) cue(h, 'boom');
  cue(T.tipki - .15, 'whoosh'); cue(T.kasik, 'scrape', { dur: .5 }); cue(T.oymak, 'scrape', { dur: .4 }); cue(T.ustelik - .15, 'whoosh'); cue(T.yazin, 'shimmer'); cue(T.kisin, 'wind', { dur: .9 }); cue(T.degis, 'lock');
  cue(T.tehlike - .1, 'whoosh'); cue(T.teker, 'scrape', { dur: T.shut - T.teker }); cue(T.shut, 'boom'); cue(T.yani - .1, 'whoosh'); cue(T.oyuy + .1, 'shimmer'); cue(T.o + .05, 'whoosh'); cue(T.sehir2, 'boom');
}

const TS = [1, .99, .965], TU = [1, .965, .92], LIT = { lit: -1, shade: '#d8d6f2', rim: { color: '#ffdca0', a: .32 } }, LITU = { lit: -1, shade: '#d6cde6', rim: { color: '#ffc27a', a: .42 } };
const fit = (cam, ref) => Math.tan(cam.fov * Math.PI / 360) / Math.tan(ref * Math.PI / 360);
export function frame(t, ctx) {
  const { cam, env } = ctx;
  const cp = dyn.cam.apply(cam, t);
  PF.guncelle(t);
  const bl = (seed, ...swaps) => blinkAt(t, seed, swaps, FPS);
  for (const c of Object.values(cast)) c.hide();
  for (const m of dyn.cards) { m.visible = false; m.quaternion.copy(cam.quaternion); }
  dyn.armE.hide(); dyn.armS.hide(); dyn.hammer.visible = dyn.pick.visible = false;
  const cx = cam.position.x, cy = cam.position.y;
  dyn.sun.position.set(cx - 10, cy + 16, 18); dyn.sun.target.position.set(cx, cy, -1.5); dyn.sun.target.updateMatrixWorld();
  for (const b of dyn.balloons) b.q.position.y = b.y + Math.sin(t * .5 + b.ph) * .5 + t * .06;
  for (const p of dyn.plates) p.visible = cam.position.z > 8.2;
  const fin = t >= T.o + .02, sen = cast.sen, ev = cast.ev;
  const put = (c, x, y, z, tint) => { c.show(); c.place(x, y, z, cam, tint); c.castFrom(dyn.sunDir, true); };

  // ---------------- duvar, niş, teker kapı
  const wc = fin ? -1 : t - T.cok;
  for (const b of dyn.blocks) {
    const u = clamp01((wc - b.d) / .55), e = bounceOut(u), jit = wc < 0 && t > T.hit && !fin ? Math.sin(t * 60 + b.d * 40) * .012 : 0;
    b.m.visible = u < 1 || b.keep; b.m.position.set(lerp(b.p0.x, b.p1.x, u) + jit, lerp(b.p0.y, b.p1.y, e), lerp(b.p0.z, b.p1.z, u)); b.m.rotation.z = b.rz * S(u);
  }
  const nk = fin ? 0 : ramp(t, T.oyul - .35, T.oyul + .4); dyn.nFlame.visible = dyn.nGlow.visible = !fin && t > T.yani - .05; dyn.niche.visible = nk > .02; dyn.niche.scale.setScalar(Math.max(.05, nk));
  const dk = fin ? 0 : ramp(t, T.teker, T.shut), dx = lerp(2.95, 1.7, dk);
  dyn.disc.position.x = dx; dyn.disc.rotation.z = (2.95 - dx) / .95;
  // minik sakinler
  const mOn = t > T.cunku - .05 && t < T.peki + .3;
  for (const m of dyn.minis) { const u = backOut(lin(t, T.cunku + .25 + m.d * (T.sehri - T.cunku - .5), T.cunku + .5 + m.d * (T.sehri - T.cunku - .5))); m.q.visible = mOn && u > 0; m.q.scale.setScalar(m.s * Math.max(.05, u)); m.q.position.y += 0; }

  // ---------------- karakterler
  let focus = V(cx, cy - .2, -1.3);
  const cellarA = t < T.l5 - .05, ladderS = !cellarA && t < T.alt - .05, ahirS = t >= T.alt - .05 && t < T.l7 + .35, k7S = t >= T.sekiz - .1 && t < T.peki + .1,
    whyS = t >= T.peki + .1 && t < T.isin - .05, knockS = t >= T.isin - .05 && t < T.burasi2 - .15, volS = t >= T.burasi2 - .15 && t < T.kolay - .15,
    carveS = t >= T.kolay - .15 && t < T.tipki - .15, soapS = t >= T.tipki - .15 && t < T.ustelik - .15, thS = t >= T.ustelik - .15 && t < T.tehlike - .1,
    doorS = t >= T.tehlike - .1 && t < T.yani - .05, yaniS = t >= T.yani - .05 && !fin;
  if (cellarA || fin) {
    const pre = fin || t < T.cok;
    // sen
    const sx = fin ? -1.25 : lerp(-1.25, -.6, ramp(t, T.arkada, T.arkada + .5));
    put(sen, sx, F0, -1.3, TU);
    sen.draw({ expr: pre ? (t > T.hit && !fin ? 'worried' : 'neutral') : 'surprised', look: .6, lookY: 0, blink: bl(3, T.hit, T.cok, T.arkada), armL: [16, 8], armR: [16, 8], ...LITU });
    // ev sahibi
    const exx = fin ? -.1 : lerp(-.1, 2.1, ramp(t, T.arkada - .1, T.oda + .1));
    const joy = !fin && t > T.sevin, say = !fin && t > T.kilerim - .05 && t < T.buyudu + .55, big = !fin && t > T.kilerim - .05;
    const hopj = big ? Math.abs(Math.sin((t - T.kilerim) * 9)) : 0;
    put(ev, exx, F0, -1.3, TU);
    if (pre) {
      const tap = Math.abs(Math.sin(t * 5.2)), wind = !fin && t > T.cekic - .05, s = wind ? (t < T.vur + .05 ? 0 : lin(t, T.vur + .05, T.hit) ** 2) : tap * .8;
      const hand = V(exx + .22, F0 + 1.5, -1.25).lerp(V(exx + .5, F0 + 1.12, -1.25), s);
      dyn.hammer.visible = true; dyn.hammer.position.copy(hand); dyn.hammer.rotation.z = lerp(.5, -1.35, s); dyn.armE.set(1, hand, { tint: TU });
      ev.draw({ expr: 'focused', look: .7, brow: wind ? -.4 : 0, noArmR: true, armL: [16, 8], blink: bl(5, T.cekic), lean: wind ? lerp(-4, 5, s) : 0, ...LITU });
    } else ev.draw({ expr: big ? 'laugh' : joy ? 'grin' : 'surprised', look: joy ? .25 : .75, mouth: say ? Math.max(.35, flap(env, t)) : big ? .5 : 0, laughMarks: big ? .9 : 0,
      armL: joy ? [140, 24] : [16, 8], armR: joy ? [140, 24] : [40, 30], bob: -hopj * 9, blink: bl(5, T.cok, T.sevin, T.kilerim), ...LITU });
  } else if (ladderS) {
    put(ev, lerp(2.1, 3.45, ramp(t, T.l5 - .05, T.merdiven)), F0, -1.3, TU); put(sen, lerp(-.6, 2.3, ramp(t, T.l5, T.merdiven + .2)), F0, -1.1, TU);
    const pt = t > T.merdiven - .1;
    ev.draw({ expr: pt ? 'grin' : 'surprised', look: .85, lookY: .35, armR: pt ? [62, 6] : [16, 8], armL: [16, 8], bob: -Math.abs(Math.sin(t * 11)) * 4, blink: bl(5, T.merdiven), ...LITU });
    sen.draw({ expr: 'surprised', look: .8, lookY: .3, blink: bl(3, T.merdiven), ...LITU });
  } else if (ahirS) {
    const big = t > T.cos - .05, say = t > T.ahirim - .05 && t < T.oldu + .55, hop = big ? Math.abs(Math.sin((t - T.cos) * 8.5)) : 0;
    put(ev, lerp(3.9, 2.9, ramp(t, T.alt, T.ahir)), F1 + hop * .24, -1.3, TU); put(sen, lerp(3.5, 1.2, ramp(t, T.alt + .1, T.ahir + .1)), F1, -1.15, TU);
    ev.draw({ expr: big ? 'laugh' : 'surprised', look: big ? -.15 : -.7, mouth: say ? Math.max(.45, flap(env, t)) : big ? .6 : .2, laughMarks: big ? 1 : 0, armL: big ? [152, 18] : [16, 8], armR: big ? [152, 18] : [16, 8],
      tilt: big ? Math.sin(t * 9) * 5 : 0, blink: bl(5, T.cos, T.ahirim), ...LITU });
    sen.draw({ expr: big ? 'worried' : 'surprised', look: big ? .7 : -.6, sweat: big && t > T.ahirim ? .8 : 0, blink: bl(3, T.cos), ...LITU });
  } else if (k7S) {
    const close = t > T.l8 - .05 && t < T.cunku - .05;
    put(ev, 1.0, F7, -1.3, TU); put(sen, close ? -.8 : -.25, F7, -1.2, TU);
    ev.draw({ expr: 'surprised', look: -.1, lookY: -.1, mouth: t > T.agzi - .1 ? 1 : t > T.l8 ? .7 : .4, sweat: t > T.ses ? .9 : 0, armL: [16, 8], armR: [16, 8], blink: t > T.l8 ? 0 : bl(5), ...LITU });
    sen.draw({ expr: 'surprised', look: .6, blink: bl(3, T.l8), ...LITU });
  } else if (whyS) {
    const dn = t > T.asagi - .1;
    put(sen, 3.0, 0, -1.2, TS);
    sen.draw({ expr: 'focused', look: -.15, lookY: dn ? .8 : t > T.yukari - .15 ? -.8 : 0, armR: [150, -118], armL: [16, 8], blink: bl(3, T.yukari, T.asagi), ...LIT });
    focus = V(2.4, cy, -1.2);
  } else if (knockS) {
    const kn = Math.max(0, Math.sin((t - T.kayada) * 24)) * (t > T.kayada && t < T.kayada + .55 ? 1 : 0);
    put(sen, -2.45, F0, -1.3, TU);
    sen.draw({ expr: t > T.kayada + .5 ? 'smile' : 'focused', look: -.8, armL: [84 - kn * 16, 14], armR: [16, 8], lean: -3, blink: bl(3, T.kayada + .5), ...LITU });
  } else if (carveS) {
    const jump = t > T.ama + .1, sw = Math.sin(t * 15);
    put(sen, -1.55, F0, -1.9, TU);
    if (!jump) {
      const hand = V(-2.1 - Math.max(0, sw) * .08, F0 + 1.3 + sw * .1, -2.3);
      dyn.pick.visible = true; dyn.pick.position.copy(hand); dyn.pick.rotation.z = 1.0 + sw * .35; dyn.armS.set(-1, hand, { tint: TU });
      sen.draw({ expr: t > T.oyul + .3 ? 'smile' : 'focused', look: -.8, noArmL: true, armR: [16, 8], lean: -4, blink: bl(3, T.oyul), ...LITU });
    } else sen.draw({ expr: 'worried', look: .3, lookY: -.7, armL: [16, 8], armR: [16, 8], blink: bl(3, T.cokm), ...LITU });
    // ev sahibi yukarıda zıplar: tavan çökmüyor
    let hy = 0; for (const h of T.hops) { const u = (t - (h - .32)) / .32; if (u > 0 && u < 1) hy = Math.sin(u * Math.PI) * .55; }
    if (t > T.ama - .1) { put(ev, 2.7, hy, -1.3, TS); ev.draw({ expr: 'grin', look: -.3, lookY: .4, armL: [150, 20], armR: [150, 20], blink: bl(5), ...LIT }); }
  } else if (thS) {
    const win = t > T.kisin - .12, sh = win ? Math.sin(t * 46) * .018 : 0;
    put(ev, 3.3 + sh, 0, -1.2, win ? [.9, .95, 1.05] : [1.05, .97, .9]); put(sen, -1.35, F0, -1.3, TU);
    ev.draw(win ? { expr: 'worried', look: -.3, brow: .3, mouth: .25 + Math.abs(Math.sin(t * 30)) * .2, armL: [38, 132], armR: [38, 132], blink: bl(5, T.kisin), ...LIT }
      : { expr: 'worried', look: -.3, sweat: t > T.yazin - .1 ? 1 : 0, mouth: t > T.yazin ? .5 : 0, armR: [128 + Math.sin(t * 15) * 16, -104], armL: [16, 8], blink: bl(5, T.yazin), ...LIT });
    sen.draw({ expr: t > T.degis - .1 ? 'smug' : 'smile', look: .2, lid: .25, armL: [16, 8], armR: t > T.degis ? [140, 30] : [16, 8], blink: bl(3, T.yazin, T.kisin, T.degis), ...LITU });
  } else if (doorS) {
    const done = t > T.shut, push = t > T.teker - .1 && !done;
    put(ev, dx + 1.12, F0, -1.7, TU);
    ev.draw(done ? { expr: 'proud', look: -.2, armL: [34, 110], armR: [34, 110], blink: bl(5, T.shut), ...LITU }
      : { expr: 'focused', look: -.85, lean: push ? -9 : -3, armL: [86, 6], armR: [74, 10], brow: -.4, sweat: push ? .7 : 0, bob: push ? -Math.abs(Math.sin(t * 12)) * 4 : 0, blink: bl(5, T.teker), ...LITU });
  } else if (yaniS) {
    const up = ramp(t, T.oyuy - .1, T.oyuy + .15), hand = V(-1.5 + .4, F0 + lerp(1.0, 1.8, up), -1.35);
    put(sen, -1.5, F0, -1.4, TU); put(ev, -.15, F0, -1.3, TU);
    dyn.pick.visible = true; dyn.pick.position.copy(hand); dyn.pick.rotation.z = lerp(-.5, .1, up); dyn.armS.set(1, hand, { tint: TU });
    sen.draw({ expr: up > .5 ? 'grin' : 'proud', look: .25, noArmR: true, armL: [16, 8], bob: -up * 4, blink: bl(3, T.tasim, T.oyuy), ...LITU });
    const no = t > T.tasim - .05 && t < T.tasim + .7;
    ev.draw({ expr: up > .5 ? 'laugh' : 'grin', look: no ? Math.sin((t - T.tasim) * 14) * .6 : -.5, laughMarks: up > .5 ? .8 : 0, mouth: up > .5 ? .5 : 0, armL: up > .5 ? [140, 24] : [16, 8], armR: up > .5 ? [140, 24] : [16, 8], blink: bl(5, T.tasim, T.oyuy), ...LITU });
  }

  // ---------------- kartlar
  if (t > T.yirmi - .1 && t < T.peki + .05) {
    const u = backOut(lin(t, T.yirmi - .1, T.yirmi + .3)), f = fit(cam, 50);
    dyn.c20.visible = true; dyn.c20.scale.setScalar(Math.max(.05, u) * .62 * f); dyn.c20.position.copy(cam.position).add(V(0, -.62 * f, -11).applyQuaternion(cam.quaternion));
  }
  if (whyS) {
    const dn = t > T.asagi - .1, m = dn ? dyn.down : dyn.up, t0 = dn ? T.asagi - .1 : T.yukari - .1, u = backOut(lin(t, t0, t0 + .3)), f = fit(cam, 50);
    if (t > T.yukari - .1) { m.visible = true; m.scale.setScalar(Math.max(.05, u) * .95 * f); m.position.copy(cam.position).add(V(-1.4 * f, (dn ? -.2 : 1.6) * f + (dn ? -1 : 1) * Math.abs(Math.sin(t * 6)) * .15, -11).applyQuaternion(cam.quaternion)); }
  }

  // ---------------- yanardağ seti
  {
    const c = ramp(t, T.sikis + .25, T.yanar + .25), col = new THREE.Color('#8f8a96').lerp(new THREE.Color('#ecd9b6'), c);
    let y = 0;
    dyn.ash.forEach((m, k) => {
      const d = bounceOut(lin(t, T.burasi2 - .05 + k * .12, T.burasi2 + .3 + k * .12)), h = lerp(.62, .28, c) * (1 - k * .04);
      m.visible = volS && d > 0; m.scale.y = h; m.position.set(VX, y + h / 2 + (1 - d) * 7, -1.2); m.material.color.copy(col).multiplyScalar(1 - k % 2 * .08); y += h;
    });
    const pop = backOut(lin(t, T.yanar + .3, T.yanar + .55));
    dyn.ashDoor.visible = dyn.ashWin.visible = volS && pop > 0; dyn.ashDoor.scale.setScalar(Math.max(.05, pop)); dyn.ashWin.scale.setScalar(Math.max(.05, pop));
    dyn.ashDoor.position.set(VX - .5, 0, -.19); dyn.ashWin.position.set(VX + .55, .68, -.19);
    if (volS) focus = V(VX, 1, -1.2);
  }
  // ---------------- sabun seti
  {
    const TS2 = [T.sabun + .1, T.kasik, T.kasik + .3, T.oymak, T.oymak + .28];
    dyn.scoops.forEach((m, k) => { const u = backOut(lin(t, TS2[k], TS2[k] + .22)); m.visible = u > 0; const s0 = k > 2 ? .7 : 1; m.scale.setScalar(Math.max(.05, u) * s0); });
    let k = 0; while (k < 4 && t > TS2[k + 1] - .08) k++;
    const tgt = dyn.scoops[k].position, ph = clamp01((t - (TS2[k] - .12)) / .3), dip = Math.sin(ph * Math.PI);
    dyn.spoon.visible = soapS; dyn.spoon.position.set(tgt.x + .05 + (1 - ph) * .3, tgt.y + .2 + (1 - dip) * .22, .98 - dip * .12); dyn.spoon.rotation.set(.9, 0, -.2 + dip * .5);
    dyn.curls.forEach((m, i) => { const t0 = TS2[i * 2] + .12, u = (t - t0) / .7; m.visible = soapS && u > 0 && u < 1.6; m.position.set(dyn.scoops[i * 2].position.x + u * .12, Math.max(.93, dyn.scoops[i * 2].position.y + .1 + u * .5 - u * u * 1.6), .9 + u * .25); m.rotation.set(u * 5, u * 3, i); });
    if (soapS) focus = V(SX, 1.25, .6);
  }
  // ---------------- sıcaklık (14. satır)
  {
    const win = ramp(t, T.kisin - .15, T.kisin + .3), hot = ramp(t, T.yazin - .15, T.yazin + .25) * (1 - win), th = thS && t > T.ustelik + .1;
    dyn.thOut.visible = dyn.thIn.visible = th;
    const f = .5 + hot * .44 - win * .4; dyn.thOut.userData.set(f, f > .62 ? '#e2463f' : f < .38 ? '#3f8fe0' : '#f0a03a'); dyn.thIn.userData.set(.5, '#3fbf7a');
    const pulse = th && t > T.sicak ? 1 + Math.max(0, Math.sin((t - T.sicak) * 10)) * .08 * (1 - lin(t, T.sicak, T.degis + .5)) : 1;
    dyn.thIn.scale.setScalar(backOut(lin(t, T.ustelik + .1, T.ustelik + .4)) * pulse || .05); dyn.thOut.scale.setScalar(backOut(lin(t, T.ustelik + .2, T.ustelik + .5)) || .05);
    dyn.sunDisc.visible = dyn.sunGlow.visible = thS && win < .95; const ss = (1 + hot * .5 + Math.sin(t * 8) * .04 * hot) * (1 - win); dyn.sunDisc.scale.setScalar(Math.max(.01, ss)); dyn.sunGlow.scale.setScalar(4.2 * Math.max(.01, ss));
    const sn = thS ? win : 0;
    dyn.snowCap[0].visible = sn > .02; dyn.snowCap[0].scale.y = Math.max(.05, sn); dyn.snowCap[1].visible = sn > .02; dyn.snowCap[1].material.opacity = sn * .85;
    for (const s of dyn.snow) { const yy = 7 - ((t * s.v + s.ph * 7) % 7); s.m.visible = sn > .1 && yy > .05; s.m.position.set(s.x + Math.sin(t * 2 + s.ph * 9) * .15, yy, s.z); s.m.quaternion.copy(cam.quaternion); }
  }
  const wide = cam.position.z > 20;
  return { captions: true, focus: cam.position.distanceTo(focus), coc: wide ? .6 : soapS ? 1.4 : 2.4, range: wide ? 14 : 4, sat: 1.1, lift: [.07, .065, .1], bloom: .38, vignette: .16, contrast: 1.08, tint: [1.02, 1.0, .98], blur: cp.moving > .15 ? 6 : 0 };
}

export function overlay(g, t, ctx) {
  kapakYazisi(g, t, ctx.W, ctx.H, { dev: 'kapadokya', alt: 'yerin altında ne var?', until: 1.05, fade: .25 });
}
