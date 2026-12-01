// Yemekten sonra neden uykumuz gelir? (19:00 Short, 1 Aralık 2026). Yeni görünüm + viral iskelet v1.
// Dünya: anneannenin yemek odası (adaçayı yeşili duvar kâğıdı, pencere, duvar saati, sofranın üstünde sarkıt lamba, koltuk).
// Üçlü tırmanma: birinci tabak (esneme), ikinci tabak (göz kapakları), üçüncü tabak + tatlı (kafa masaya). Kırılma: anneanne de uyumuş.
// Kesit: bedenin içi 2B panel (overlay): "kan mideye kaçtı" masalı çarpı yer; bağırsaktan beyne sinyal; beyindeki saat uyanıklığı kısar.
// Döngü: son plan ilk planın kadrajı, sen yine esniyorsun (tabak boş).
import * as THREE from 'three';
import { woodTex, carpetTex, tileTex, painted, flat, rng } from '/engine/src/paint.js';
import { Toon, PLUM, flap, blinkAt } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { glow } from '/engine/src/fx.js';
import { kapakFontlari, kapakYazisi } from '/lib/kapak.js';
import { groupWords, drawCaption } from '/engine/src/captions.js';
import { Parcaciklar } from '/engine/src/parcacik.js';

export const NAME = '2026-12-01-yemek-uykusu';
export const FPS = 30;
export let DUR = 47;
export const CUES = [];

const S = smoother;
const clamp01 = x => Math.max(0, Math.min(1, x));
const ramp = (t, a, b) => S((t - a) / (b - a));
const lin = (t, a, b) => clamp01((t - a) / (b - a));
const lerp = (a, b, k) => a + (b - a) * k;
const V = (...a) => new THREE.Vector3(...a);
const HDR = (r, g, b) => new THREE.Color().setRGB(r, g, b);
const backOut = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2;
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
const box = (g, w, h, d, mat, x, y, z) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); g.add(m); return m; };
const cyl = (g, r0, r1, h, mat, x, y, z, seg = 20) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r0, r1, h, seg), mat); m.position.set(x, y, z); g.add(m); return m; };

// ---------------------------------------------------------------- YEMEK ODASI
const WALL = -2.6, TY = .78, SEN = [0, -1.55], NINE = [1.0, -1.25], CHAIR = [-1.95, -1.6], LAMP = V(0, 2.72, -1.0), CLK = V(1.4, 2.42, WALL + .03);
function buildOda(scene) {
  const g = new THREE.Group(); scene.add(g);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(16, 10), painted(woodTex({ base: '#c9a06c', rep: [7, 4] }))); fl.rotation.x = -Math.PI / 2; fl.position.set(0, 0, 1.5); g.add(fl);
  const rug = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 2.3), painted(carpetTex({ base: '#b8423a', band: '#f0c455', rows: 2 }))); rug.rotation.x = -Math.PI / 2; rug.position.set(0, .006, -.9); g.add(rug);
  const ceil = new THREE.Mesh(new THREE.PlaneGeometry(16, 10), flat('#eef1f8')); ceil.rotation.x = Math.PI / 2; ceil.position.set(0, 3.3, 1.5); g.add(ceil);
  // duvar: adaçayı yeşili kâğıt, minik çiçek; altta krem lambri
  const paper = canvasTex(256, 256, (c, w, h) => {
    c.fillStyle = '#cfe6d6'; c.fillRect(0, 0, w, h);
    for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) {
      const px = x * 64 + (y % 2 ? 32 : 0) + 16, py = y * 64 + 32;
      c.fillStyle = '#b4d4c0'; for (let k = 0; k < 5; k++) { const a = k / 5 * 6.283; c.beginPath(); c.arc(px + Math.cos(a) * 7, py + Math.sin(a) * 7, 5, 0, 6.29); c.fill(); }
      c.fillStyle = '#f2d98a'; c.beginPath(); c.arc(px, py, 3.5, 0, 6.29); c.fill();
    }
  }, [14, 4]);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(16, 3.4), painted(paper)); wall.position.set(0, 1.7, WALL); g.add(wall);
  box(g, 16, .95, .04, painted(woodTex({ base: '#f1e9d8', plank: 40, vertical: true, rep: [30, 1] })), 0, .475, WALL + .03);
  box(g, 16, .07, .08, flat('#fbf6ea'), 0, .98, WALL + .05);
  // pencere (solda, koltuğun üstünde): öğle güneşi
  const WIN = V(-1.75, 2.0, WALL + .01), ww = 1.15, wh = .95;
  const sky = new THREE.Mesh(new THREE.PlaneGeometry(ww, wh), new THREE.MeshBasicMaterial({ map: canvasTex(256, 212, (c, w, h) => {
    const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#5fa8f0'); gr.addColorStop(.7, '#a8d4ff'); gr.addColorStop(1, '#e2f2ff'); c.fillStyle = gr; c.fillRect(0, 0, w, h);
    const g2 = c.createRadialGradient(w * .66, h * .3, 0, w * .66, h * .3, h * .5); g2.addColorStop(0, 'rgba(255,255,230,.95)'); g2.addColorStop(1, 'rgba(255,255,230,0)'); c.fillStyle = g2; c.fillRect(0, 0, w, h);
    c.fillStyle = '#fffbe0'; c.beginPath(); c.arc(w * .66, h * .3, h * .14, 0, 6.29); c.fill();
    c.fillStyle = 'rgba(255,255,255,.85)'; for (const [x, y, r] of [[.2, .62, 20], [.31, .66, 26], [.42, .62, 18]]) { c.beginPath(); c.arc(w * x, h * y, r, 0, 6.29); c.fill(); }
    c.fillStyle = '#7fc48a'; c.beginPath(); c.ellipse(w * .5, h * 1.08, w * .7, h * .22, 0, 0, 6.29); c.fill();
  }), color: HDR(1.25, 1.22, 1.15) })); sky.position.copy(WIN); g.add(sky);
  const fr = flat('#fbf6ea');
  for (const [bw, bh, x, y] of [[ww + .16, .08, 0, wh / 2 + .03], [ww + .22, .1, 0, -wh / 2 - .04], [.08, wh + .1, -ww / 2 - .03, 0], [.08, wh + .1, ww / 2 + .03, 0], [.04, wh, 0, 0], [ww, .04, 0, 0]]) box(g, bw, bh, .09, fr, WIN.x + x, WIN.y + y, WIN.z + .045);
  for (const s of [-1, 1]) box(g, .26, wh + .34, .06, flat('#e8846a'), WIN.x + s * (ww / 2 + .2), WIN.y - .04, WIN.z + .1);       // perdeler
  box(g, ww + .8, .06, .08, flat('#8a5a3a'), WIN.x, WIN.y + wh / 2 + .2, WIN.z + .1);
  glow(scene, [WIN.x, WIN.y, WIN.z + .15], '#ffe6b0', 1.7, .08);
  // duvar saati
  const face = new THREE.Mesh(new THREE.CircleGeometry(.25, 40), new THREE.MeshBasicMaterial({ map: canvasTex(256, 256, (c, w) => {
    c.fillStyle = '#fffaf0'; c.beginPath(); c.arc(w / 2, w / 2, w / 2, 0, 6.29); c.fill();
    c.strokeStyle = PLUM; c.lineWidth = 16; c.beginPath(); c.arc(w / 2, w / 2, w / 2 - 9, 0, 6.29); c.stroke();
    c.fillStyle = PLUM; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = `800 ${w * .15}px Kapak, sans-serif`;
    for (const [n, a] of [['12', -90], ['3', 0], ['6', 90], ['9', 180]]) c.fillText(n, w / 2 + Math.cos(a * Math.PI / 180) * w * .33, w / 2 + Math.sin(a * Math.PI / 180) * w * .33 + 2);
    for (let k = 0; k < 12; k++) if (k % 3) { const a = k / 12 * 6.283; c.beginPath(); c.arc(w / 2 + Math.cos(a) * w * .36, w / 2 + Math.sin(a) * w * .36, 5, 0, 6.29); c.fill(); }
  }) })); face.position.copy(CLK); g.add(face);
  const rimc = new THREE.Mesh(new THREE.TorusGeometry(.255, .022, 8, 40), flat('#c8323a')); rimc.position.copy(CLK); g.add(rimc);
  const hand = (len, wd, col) => { const p = new THREE.Group(); p.position.set(CLK.x, CLK.y, CLK.z + .012); const m = new THREE.Mesh(new THREE.PlaneGeometry(wd, len), new THREE.MeshBasicMaterial({ color: col })); m.position.y = len / 2 - .02; p.add(m); p.traverse(o => o.layers.set(1)); scene.add(p); return p; };
  dyn.hh = hand(.12, .028, PLUM); dyn.mh = hand(.19, .02, '#c8323a'); dyn.clockG = [face, rimc];
  // sarkıt lamba (sofranın üstünde): ışık kaynağı
  cyl(g, .012, .012, 3.3 - LAMP.y - .12, flat('#3a304f'), LAMP.x, (3.3 + LAMP.y + .12) / 2, LAMP.z, 6);
  const shade = new THREE.Mesh(new THREE.CylinderGeometry(.12, .34, .26, 24, 1, true), new THREE.MeshLambertMaterial({ color: '#e8603f', side: THREE.DoubleSide })); shade.position.copy(LAMP); g.add(shade);
  dyn.bulb = new THREE.Mesh(new THREE.SphereGeometry(.085, 16, 12), new THREE.MeshBasicMaterial({ color: HDR(3.2, 2.3, 1.0) })); dyn.bulb.position.set(LAMP.x, LAMP.y - .1, LAMP.z); dyn.bulb.userData.noShadow = true; g.add(dyn.bulb);
  dyn.lampL = new THREE.PointLight('#ffcf8a', 1.5, 5, 1.6); dyn.lampL.position.set(LAMP.x, LAMP.y - .2, LAMP.z); scene.add(dyn.lampL);
  dyn.lampGlow = glow(scene, [LAMP.x, LAMP.y - .12, LAMP.z + .05], '#ffcf8a', .7, .22);
  // sofra: kareli örtülü masa, sandalye
  const cloth = painted(tileTex({ a: '#e2463f', b: '#fbf6ea', ink: '#c8323a', rep: [8, 4] }));
  box(g, 2.1, .06, 1.0, cloth, 0, TY - .03, -1.0);
  box(g, 2.1, .34, .02, cloth, 0, TY - .22, -.5); for (const s of [-1, 1]) box(g, .02, .34, 1.0, cloth, s * 1.05, TY - .22, -1.0);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) box(g, .08, TY - .06, .08, flat('#8a5a3a'), sx * .92, (TY - .06) / 2, -1.0 + sz * .4);
  box(g, .5, .5, .06, painted(woodTex({ base: '#a8743e' })), SEN[0], .72, SEN[1] - .24);
  // koltuk (solda, pencerenin altında)
  const AC = flat('#7a6fc0'), AD = flat('#6259a8');
  box(g, 1.0, .42, .9, AC, CHAIR[0], .21, CHAIR[1] + .1); box(g, 1.0, 1.15, .22, AD, CHAIR[0], .575, CHAIR[1] - .36);
  for (const s of [-1, 1]) box(g, .2, .68, .9, AD, CHAIR[0] + s * .6, .34, CHAIR[1] + .1);
  box(g, .5, .34, .1, flat('#f0c455'), CHAIR[0] + .2, .78, CHAIR[1] - .22);                     // minder
  // tencere, tabaklar, yemekler
  const POT = [.62, -1.22];
  cyl(g, .19, .17, .22, flat('#8f9ab4'), POT[0], TY + .11, POT[1]); cyl(g, .2, .2, .03, flat('#a9b4cc'), POT[0], TY + .235, POT[1]);
  for (const s of [-1, 1]) box(g, .08, .03, .05, flat('#34304a'), POT[0] + s * .22, TY + .17, POT[1]);
  cyl(g, .03, .03, .04, flat('#34304a'), POT[0], TY + .27, POT[1], 10);
  const PL = flat('#ffffff'), plate = (x, z, r = .2) => { const p = new THREE.Group(); cyl(p, r, r * .7, .025, PL, 0, .0125, 0, 28); const rm = new THREE.Mesh(new THREE.TorusGeometry(r, .012, 6, 28), flat('#7fb8e8')); rm.rotation.x = Math.PI / 2; rm.position.y = .026; p.add(rm); p.position.set(x, TY, z); g.add(p); return p; };
  const MP = [0, -.8]; plate(MP[0], MP[1], .22);
  dyn.food = [0, 1, 2].map(k => {
    const f = new THREE.Group(); f.position.set(MP[0], TY + .03, MP[1]); g.add(f);
    if (k === 0) { const m = new THREE.Mesh(new THREE.SphereGeometry(.16, 20, 12, 0, 6.283, 0, Math.PI / 2), flat('#fff3cf')); m.scale.y = .75; f.add(m); for (const [x, z] of [[.05, .06], [-.07, .02], [.0, -.07]]) { const n = new THREE.Mesh(new THREE.SphereGeometry(.022, 8, 6), flat('#e8a23a')); n.position.set(x, .105, z); f.add(n); } }
    if (k === 1) { for (const [x, z] of [[-.07, .03], [.06, .05], [0, -.06], [.09, -.05]]) { const m = new THREE.Mesh(new THREE.SphereGeometry(.058, 14, 10), flat('#a8623c')); m.scale.y = .7; m.position.set(x, .04, z); f.add(m); } const s = new THREE.Mesh(new THREE.SphereGeometry(.07, 12, 8, 0, 6.283, 0, Math.PI / 2), flat('#6fbf5a')); s.position.set(-.1, 0, -.07); f.add(s); }
    if (k === 2) { for (const [x, z, r] of [[-.08, .04, .3], [.02, .06, -.2], [.09, -.02, .5], [-.03, -.06, 0], [.06, -.09, .9]]) { const m = new THREE.Mesh(new THREE.CylinderGeometry(.03, .03, .13, 10), flat('#5f9a4a')); m.rotation.z = Math.PI / 2; m.rotation.y = r; m.position.set(x, .035, z); f.add(m); } }
    return f;
  });
  const DP = [.4, -.68]; dyn.dessert = new THREE.Group(); dyn.dessert.position.set(DP[0], TY, DP[1]); g.add(dyn.dessert);
  cyl(dyn.dessert, .13, .09, .022, PL, 0, .011, 0, 24); dyn.baklava = [[-.04, .03, .4], [.05, .02, -.3], [0, -.05, .1]].map(([x, z, r]) => { const m = new THREE.Mesh(new THREE.BoxGeometry(.075, .045, .075), flat('#f0b440')); m.rotation.y = r; m.position.set(x, .046, z); dyn.dessert.add(m); return m; });
  dyn.empties = [0, 1, 2].map(k => { const p = plate(.2, -1.12, .17); p.position.y = TY + k * .034; return p; });
  // ışık: pencereden gelen öğle güneşi (ana) + gök dolgusu + lamba
  const L = new THREE.Group();
  dyn.hemi = new THREE.HemisphereLight('#d0e0ff', '#9a8a7a', 1.45); L.add(dyn.hemi);
  const KEYP = V(-3.4, 3.0, 1.3); dyn.keyP = KEYP;
  const key = new THREE.SpotLight('#ffe4b4', 13, 16, 1.0, .6, 1.3); key.position.copy(KEYP); key.target.position.set(.2, .9, -1.3);
  key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -.0015; key.shadow.radius = 4; L.add(key); L.add(key.target); dyn.key = key;
  dyn.fill = new THREE.DirectionalLight('#c4d2ff', .65); dyn.fill.position.set(2, 3, 6); dyn.fill.target.position.set(0, 1, -1); L.add(dyn.fill); L.add(dyn.fill.target);
  scene.add(L);
  shadows(g);
  ceil.castShadow = false;
}

export const LOOK = {
  sen: { hair: '#3a2a24', cloth: '#e2553f', collar: true, height: 1.62, headW: 276, headH: 258 },
  nine: { hair: '#f2f0f8', cloth: '#8a5fc0', apron: true, collar: true, height: 1.52, headW: 294, headH: 264 },
};

const COVER = { pos: [.5, 1.35, 3.1], look: [.5, 1.22, -1.4], fov: 50 };
function cameraPath() {
  const keys = [
    { t: 0, ...COVER, creep: .05, drift: 0 },
    { t: 1.0, dur: 1.0, pos: [.5, 1.35, 2.5], look: [.5, 1.2, -1.4], fov: 50, creep: .2, drift: .01 },                     // hızlı itme
    { t: T.l2 + .1, dur: .3, move: 'whip', pos: [-.7, 2.0, 3.7], look: [.05, 1.05, -1.4], fov: 56, creep: .2, drift: .03 },
    { t: T.ilk, dur: .3, move: 'whip', pos: [.5, 1.35, 3.05], look: [.5, 1.18, -1.4], fov: 50, creep: .06, drift: .004 },
    { t: T.ikinci, dur: .45, pos: [.5, 1.32, 2.95], look: [.5, 1.16, -1.4], fov: 50, creep: .06, drift: .004 },
    { t: T.ucuncu, dur: .3, move: 'whip', pos: [-.15, 1.3, 2.05], look: [-.28, 1.02, -1.4], fov: 48, creep: .18, drift: .01 },
    { t: T.busefer, dur: .3, move: 'whip', pos: [.1, 1.4, 3.2], look: [.15, 1.15, -1.4], fov: 52, creep: .12, drift: .005 },
    { t: T.oda - .02, dur: .3, move: 'whip', pos: [-1.5, 1.25, 1.55], look: [-1.95, 1.02, -1.6], fov: 46, creep: .12, drift: .01 },
    { t: T.k1 - .05, move: 'cut', pos: [.35, 1.75, 1.5], look: [0, 2.42, -1.0], fov: 46, creep: .2, drift: .01 },          // panelin arkasında sert geçiş
    { t: T.yani, dur: .3, move: 'whip', pos: [.1, 1.3, 2.8], look: [-.1, 1.08, -1.4], fov: 50, creep: .2, drift: .01 },
    { t: T.saat - .06, dur: .3, move: 'whip', pos: [.95, 1.85, .5], look: [CLK.x, CLK.y, WALL], fov: 38, creep: .3, drift: .005 },
    { t: T.fin, dur: .35, move: 'whip', ...COVER, creep: .15, drift: 0 },                                                     // döngü: ilk planın kadrajı
  ];
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(T.dus + .02, .6);
  return cp;
}

export async function setup(ctx) {
  W = wordTimes(ctx.words); dyn.groups = groupWords(ctx.words);
  const last = ctx.words[ctx.words.length - 1];
  DUR = Math.ceil((last.end + .45) * FPS) / FPS;
  T = { ogleden: W('öğleden'), uykun: W('uykun'), l2: W('Pazar'), ilk: W('İlk'), bit1: W('bitiyor'), esn: W('esniyorsun'), q1: W('bir', 2), daha: W('daha'),
    ikinci: W('İkinci'), bit2: W('bitiyor', 2), goz: W('göz'), agir: W('ağırlaşıyor'), q2: W('Tatlısız'), yok: W('yok'),
    ucuncu: W('Üçüncü'), tatli: W('tatlı'), kafan: W('kafan'), dus: W('düşüyor'), busefer: W('Bu'), ses: W('ses'), oda: W('o'), uyu: W('uyuyakalmış'),
    suclu: W('Suçlu'), kan: W('kan'), masal: W('masalı'), degil: W('değil'), beynine: W('beynine'), azal: W('azalmıyor'),
    tek: W('Tek'), guclu: W('güçlü'), aday: W('aday'), bir: W('bir', 4), bagir: W('bağırsakların'), doydum: W('doydum'), sinyal: W('sinyali'), yolluyor: W('yolluyor'),
    iki: W('iki', 2), saatin: W('saatin'), kisiyor: W('kısıyor'), hic: W('Hiç'), dikkat: W('dikkat'), dus2: W('düşüyor', 2),
    tipki: W('Tıpkı'), kisilmis: W('kısılmış'), tik: W('tık'), kismak: W('kısmak'), yani: W('Yani'), saat: W('saat'), oyuz: W('yüzden'), esney: W('esneyeceksin'), end: last.end };
  T.hookEnd = T.l2 - .08; T.k0 = T.suclu - .14; T.k1 = T.tipki - .12; T.fin = T.oyuz - .2;
  const { scene } = ctx;
  scene.background = new THREE.Color('#cfe6d6');
  await kapakFontlari();
  dyn.cards = [];
  buildOda(scene);
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  const zzz = () => card(scene, .5, .5, (c, w, h) => {
    c.fillStyle = '#ffffff'; c.strokeStyle = PLUM; c.lineJoin = 'round'; c.textAlign = 'center'; c.textBaseline = 'middle';
    for (const [x, y, s] of [[.26, .76, .22], [.5, .5, .3], [.74, .22, .4]]) { c.font = `800 ${h * s}px Kapak, sans-serif`; c.lineWidth = h * s * .22; c.strokeText('z', w * x, h * y); c.fillText('z', w * x, h * y); }
  });
  dyn.z1 = zzz(); dyn.z2 = zzz();
  dyn.knob = card(scene, .62, .62, (c, w, h) => { dyn.knobC = c; dyn.knobS = w; }, { pw: 400 });
  PF = new Parcaciklar(scene);
  dyn.cam = cameraPath();
  const cue = (t, type, extra = {}) => CUES.push({ t: +t.toFixed(3), type, ...extra });
  cue(T.l2 + .02, 'whoosh'); cue(T.ilk - .1, 'whoosh'); cue(T.ucuncu - .1, 'whoosh');
  cue(.05, 'rise', { dur: .9 }); cue(T.ogleden, 'lock'); cue(T.esn, 'rise', { dur: .6 }); cue(T.daha + .1, 'lock'); cue(T.agir, 'rise', { dur: .6 }); cue(T.yok + .15, 'lock');
  cue(T.dus + .02, 'boom'); cue(T.busefer - .2, 'rise', { dur: .3 }); cue(T.oda - .25, 'rise', { dur: .3 }); cue(T.uyu + .1, 'shimmer');
  cue(T.k0, 'rise', { dur: .3 }); cue(T.degil, 'cut'); cue(T.azal + .1, 'lock'); cue(T.guclu, 'lock'); cue(T.aday, 'lock');
  cue(T.bagir, 'rise', { dur: .8 }); cue(T.doydum, 'lock'); cue(T.yolluyor + .1, 'shimmer'); cue(T.saatin, 'lock'); cue(T.kisiyor, 'rise', { dur: .6 });
  cue(T.hic, 'cut'); cue(T.dus2, 'rise', { dur: .5 }); cue(T.k1, 'rise', { dur: .3 }); cue(T.kisilmis, 'lock'); cue(T.tik, 'lock'); cue(T.yani - .2, 'rise', { dur: .3 }); cue(T.saat, 'boom'); cue(T.fin - .1, 'rise', { dur: .35 }); cue(T.esney, 'shimmer');
}

const FACE = [1, .985, .96], GRADE = [1.02, 1.0, .98], TINT = FACE.map((v, i) => v / GRADE[i]);
const LITS = { lit: -1, shade: '#d9dbf6', rim: { color: '#ffd9a0', a: .36 } };
export function frame(t, ctx) {
  const { cam, env } = ctx;
  const cp = dyn.cam.apply(cam, t);
  PF.guncelle(t);
  const A = x => x - 2 / FPS;
  const bl = (seed, ...swaps) => blinkAt(t, seed, swaps, FPS);
  for (const c of Object.values(cast)) c.hide();
  for (const m of dyn.cards) { m.visible = false; m.quaternion.copy(cam.quaternion); }
  const hook = t < T.hookEnd, fin = t >= T.fin, loop = hook || fin, inK = t >= T.k0 + .2 && t < T.k1;
  // ---- saat: kancada ve sonda 15:00; arada öğleden ilerler
  let hr = 15;
  if (!loop) hr = t < T.ilk ? 13 : t < T.ikinci ? lerp(13, 13.7, lin(t, T.ilk, T.ikinci)) : t < T.ucuncu ? lerp(13.7, 14.4, lin(t, T.ikinci, T.ucuncu)) : lerp(14.4, 15, lin(t, T.ucuncu, T.dus));
  const pulse = (t0) => t > t0 ? Math.exp(-(t - t0) * 6) * Math.sin((t - t0) * 20) * .16 : 0;
  const cs = 1 + pulse(T.ogleden) + pulse(T.saat + .05);
  dyn.hh.rotation.z = -(hr % 12) / 12 * Math.PI * 2; dyn.mh.rotation.z = -(hr % 1) * Math.PI * 2;
  for (const m of [...dyn.clockG, dyn.hh, dyn.mh]) m.scale.setScalar(cs);
  // ---- lamba: benzetmede iki kademe kısılır
  const dim = loop ? 0 : ramp(t, T.kisilmis - .1, T.kisilmis + .25) * .45 + ramp(t, T.tik, T.tik + .2) * .33 - ramp(t, T.yani - .1, T.yani + .15) * .78;
  const lv = 1 - dim;
  dyn.bulb.material.color.setRGB(3.2 * lv, 2.3 * lv, 1.0 * lv); dyn.lampL.intensity = 1.5 * lv; dyn.lampGlow.material.opacity = .22 * lv;
  const analog = t >= T.k1 && t < T.yani;
  dyn.hemi.intensity = analog ? 1.45 * (.5 + .5 * lv) : 1.45; dyn.key.intensity = analog ? 13 * (.35 + .65 * lv) : 13;
  if (analog) {
    const a = -1.9 + dim * 2.6, c = dyn.knobC, w = dyn.knobS, key = Math.round(a * 60);
    if (dyn.knobKey !== key) {
      dyn.knobKey = key; c.clearRect(0, 0, w, w);
      c.fillStyle = '#fffaf0'; c.strokeStyle = PLUM; c.lineWidth = w * .035; c.beginPath(); c.roundRect(w * .06, w * .06, w * .88, w * .88, w * .16); c.fill(); c.stroke();
      c.lineCap = 'round'; for (let k = 0; k < 7; k++) { const b = -Math.PI * 1.25 + k / 6 * Math.PI * 1.5; c.lineWidth = w * .028; c.strokeStyle = k < 2 ? '#c8c2d4' : k < 4 ? '#f0c455' : '#f08a3a'; c.beginPath(); c.moveTo(w / 2 + Math.cos(b) * w * .33, w / 2 + Math.sin(b) * w * .33); c.lineTo(w / 2 + Math.cos(b) * w * .39, w / 2 + Math.sin(b) * w * .39); c.stroke(); }
      c.fillStyle = '#e8603f'; c.strokeStyle = PLUM; c.lineWidth = w * .03; c.beginPath(); c.arc(w / 2, w / 2, w * .24, 0, 6.29); c.fill(); c.stroke();
      const b = -Math.PI * 1.25 + (1 - dim / .78 * .78) * Math.PI * 1.5 * (1 - dim) / 1; c.strokeStyle = '#fffaf0'; c.lineWidth = w * .05; c.beginPath(); c.moveTo(w / 2, w / 2); c.lineTo(w / 2 + Math.cos(b) * w * .19, w / 2 + Math.sin(b) * w * .19); c.stroke();
      dyn.knob.material.map.needsUpdate = true;
    }
    const u = backOut(lin(t, T.k1 + .05, T.k1 + .4));
    dyn.knob.visible = true; dyn.knob.scale.setScalar(Math.max(.05, u) * .86); dyn.knob.position.copy(cam.position).add(V(0, -.14, -3.4).applyQuaternion(cam.quaternion));
  }
  // ---- yemekler
  const eat = (a, b) => 1 - ramp(t, a, b);
  const f = [loop || t < T.l2 + .35 ? 0 : backOut(lin(t, T.l2 + .35, T.l2 + .7)) * eat(T.ilk + .1, T.bit1 + .4),
    loop || t < T.daha ? 0 : backOut(lin(t, T.daha + .02, T.daha + .35)) * eat(T.ikinci + .1, T.bit2 + .4),
    loop || t < T.yok + .2 ? 0 : backOut(lin(t, T.yok + .2, T.yok + .5)) * eat(T.ucuncu + .05, T.ucuncu + .75)];
  dyn.food.forEach((m, k) => { m.visible = f[k] > .02; m.scale.setScalar(Math.max(.02, f[k])); });
  const ds = loop || t < T.q2 + .15 ? 0 : backOut(lin(t, T.q2 + .15, T.q2 + .5));
  dyn.dessert.visible = ds > .02; dyn.dessert.scale.setScalar(Math.max(.02, ds));
  dyn.baklava.forEach((m, k) => { m.visible = t < T.tatli - .05 + k * .14; });
  const bang = t > T.dus && t < T.dus + .5 ? Math.abs(Math.sin((t - T.dus) * 20)) * .05 * (1 - (t - T.dus) / .5) : 0;
  const nE = loop ? 0 : t > T.ucuncu + .75 ? 3 : t > T.bit2 + .4 ? 2 : t > T.bit1 + .4 ? 1 : 0;
  dyn.empties.forEach((m, k) => { m.visible = k < nE; m.position.y = TY + k * .034 + bang * (k + 1); m.rotation.z = bang * (k % 2 ? 1 : -1) * 2; });

  // ---- sen
  const H = cast.sen, N = cast.nine;
  const asleep = !loop && t >= A(T.dus) - .22;
  const fall = loop ? 0 : S(lin(t, A(T.dus) - .22, A(T.dus))) + (t > T.dus && t < T.dus + .3 ? -Math.sin((t - T.dus) / .3 * Math.PI) * .12 : 0);
  H.show(); H.place(SEN[0], -.28 - fall * .04, SEN[1], cam, TINT); H.castFrom(dyn.keyP);
  const yawnA = [[loop ? (fin ? T.esney - .25 : -1) : -9, loop ? (fin ? 99 : T.uykun + .1) : -8], [T.esn - .08, T.q1 - .12]];
  const yawn = yawnA.some(([a, b]) => t >= a && t < b);
  const munch = (a, b) => t > a && t < b ? Math.sin((t - a) * 15) : null;
  const m1 = munch(T.ilk + .1, T.bit1 + .4), m2 = munch(T.ikinci + .1, T.bit2 + .4), m3 = munch(T.ucuncu + .05, T.tatli + .5), mm = m1 ?? m2 ?? m3;
  const heavy = !loop && t > A(T.goz) ? lin(t, A(T.goz), T.agir + .3) : 0;
  let hx;
  if (asleep) hx = { expr: 'neutral', blink: 1, mouth: .18 + .12 * Math.sin(t * 2.2), look: -.2, lean: -26 * fall };
  else if (yawn) hx = { expr: 'neutral', blink: 1, mouth: 1, look: .1, lookY: .25, armL: [148, -118], brow: .5 };
  else if (hook || fin) hx = { expr: 'worried', look: .2, lid: .55, blink: bl(3) };
  else if (t < T.ilk) hx = { expr: 'grin', look: .35, lookY: -.3, blink: bl(3, A(T.l2)) };
  else hx = { expr: heavy > .5 ? 'smug' : t > A(T.q1) && t < T.ikinci ? 'worried' : 'focused', lid: heavy ? .35 + heavy * .45 : undefined, look: mm !== null ? 0 : .5, lookY: mm !== null ? -.35 : 0,
    lean: heavy ? Math.sin(t * 2.4) * 4 * heavy : 0, blink: bl(3, A(T.ilk), A(T.q1), A(T.ikinci), A(T.goz), A(T.ucuncu)), mouth: mm !== null ? Math.max(0, mm) * .5 : 0, armR: mm !== null ? [95 + mm * 22, 118] : undefined };
  H.draw({ armL: [16, 8], armR: [16, 8], ...hx, ...LITS });
  // ---- anneanne: sofrada ya da koltukta uyur
  const napping = !loop && t >= T.ucuncu - .05;
  const say1 = t > A(T.q1) && t < T.daha + .5, say2 = t > A(T.q2) && t < T.yok + .45;
  if (napping) {
    N.show(); N.place(CHAIR[0], -.2, CHAIR[1] + .12, cam, TINT); N.castFrom(dyn.keyP);
    N.draw({ expr: 'neutral', blink: 1, mouth: .16 + .14 * Math.sin(t * 2), look: .25, lean: 7, armL: [16, 8], armR: [24, 12], propR: 'spoon', ...LITS });
  } else {
    N.show(); N.place(NINE[0], 0, NINE[1], cam, TINT); N.castFrom(dyn.keyP);
    let nx = { expr: 'smile', look: -.6, armL: [16, 8], armR: [62, 96] };
    if (say1) { const j = Math.abs(Math.sin(t * 12)); nx = { expr: 'grin', look: -.65, mouth: flap(env, t), armL: [16, 8], armR: [118 + j * 12, 30], bob: -j * 6 }; }
    else if (say2) { const j = Math.abs(Math.sin(t * 15)); nx = { expr: 'focused', look: -.7, mouth: flap(env, t), brow: -.35, armL: [128 + Math.sin(t * 18) * 18, 36], armR: [118, 30], bob: -j * 10, lean: -5 }; }
    else if (!loop && t > T.daha + .5 && t < T.q2) nx = { expr: 'proud', look: -.6, armL: [16, 8], armR: [62, 96] };
    else if (loop) nx = { expr: 'smile', look: -.55, armL: [16, 8], armR: [70, 100], bob: hook ? -Math.max(0, pulse(T.ogleden)) * 20 : 0 };
    N.draw({ propR: 'spoon', blink: bl(5, A(T.q1), A(T.q2), A(T.daha) + .5), ...nx, ...LITS });
  }
  // z z z
  const zc = (m, x, y, z, s) => { m.visible = true; m.scale.setScalar(s * (1 + Math.sin(t * 2.2) * .06)); m.position.set(x, y + Math.sin(t * 2.2) * .03, z); };
  if (asleep && t > T.dus + .3 && !inK && !analog) zc(dyn.z1, SEN[0] - .5, 1.52, SEN[1] + .2, .8);
  if (napping && t > T.oda && !inK && !analog && cam.position.x < -.6) zc(dyn.z2, CHAIR[0] + .42, 1.72, CHAIR[1] + .3, .9);
  let focus = V(.4, 1.2, -1.4);
  if (cam.position.x < -1) focus = V(CHAIR[0], 1.1, CHAIR[1]);
  if (analog) focus = LAMP.clone();
  if (t >= T.saat - .06 && !fin) focus = CLK.clone();
  const dist = cam.position.distanceTo(focus);
  return { captions: !(t >= T.k0 && t < T.k1 + .16), focus: dist, coc: 2.4, range: 3, sat: 1.22, lift: [.075, .07, .11], bloom: .6, vignette: .16, contrast: 1.07, tint: GRADE, blur: cp.moving > .15 ? 6 : 0 };
}

// ---------------------------------------------------------------- KESİT (2B panel): bedenin içi
function pathPoint(P, u) {                 // P: [[x,y],...] kırık çizgi; u 0..1
  let L = 0; const seg = []; for (let i = 0; i < P.length - 1; i++) { const d = Math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]); seg.push(d); L += d; }
  let s = clamp01(u) * L; for (let i = 0; i < seg.length; i++) { if (s <= seg[i]) { const k = s / seg[i]; return [lerp(P[i][0], P[i + 1][0], k), lerp(P[i][1], P[i + 1][1], k)]; } s -= seg[i]; }
  return P[P.length - 1];
}
const NERVE = [[540, 1010], [380, 960], [330, 820], [390, 690], [500, 640], [530, 560], [540, 400]];
const BLOOD = [[600, 400], [640, 560], [700, 660], [720, 780], [640, 840]];
function kesit(g, t, Wd, Hd) {
  const u = Wd / 1080, sin = lin(t, T.k0, T.k0 + .2), sout = lin(t, T.k1, T.k1 + .16), sx = (1 - (1 - (1 - sin)) ** 1) * 0;
  const off = ((1 - S(sin)) + S(sout) * -1) * Wd * (sout > 0 ? 1 : 1);
  g.save(); g.translate(sout > 0 ? -S(sout) * Wd : (1 - S(sin)) * Wd, 0); g.scale(u, u);
  const bg = g.createLinearGradient(0, 0, 0, 1920); bg.addColorStop(0, '#e9effc'); bg.addColorStop(1, '#cddbf6'); g.fillStyle = bg; g.fillRect(0, 0, 1080, 1920);
  g.fillStyle = 'rgba(120,140,200,.16)'; for (let y = 60; y < 1920; y += 90) for (let x = 45 + (y / 90 % 2) * 45; x < 1080; x += 90) { g.beginPath(); g.arc(x, y, 5, 0, 6.29); g.fill(); }
  g.lineJoin = 'round'; g.lineCap = 'round';
  const myth = t < T.tek - .15, cand = t >= T.tek - .15, c1 = t >= T.bir - .1 && t < T.iki - .1, c2 = t >= T.iki - .1, noFood = t >= T.hic - .05;
  // gövde (yarı saydam) ve boyun
  g.fillStyle = 'rgba(226,85,63,.3)'; g.strokeStyle = 'rgba(42,26,44,.55)'; g.lineWidth = 9; g.setLineDash([26, 18]);
  g.beginPath(); g.roundRect(300, 640, 480, 620, 120); g.fill(); g.stroke(); g.setLineDash([]);
  // mide ve bağırsak
  const full = noFood ? 1 - ramp(t, T.hic - .05, T.hic + .4) : 1, wig = c1 ? Math.sin(t * 9) * 5 : 0;
  g.strokeStyle = PLUM; g.lineWidth = 62; g.beginPath(); const IP = [[470, 930], [640, 950], [650, 1020], [430, 1030], [430, 1100], [650, 1110], [640, 1180], [500, 1185]]; IP.forEach((p, i) => i ? g.lineTo(p[0], p[1] + (i % 2 ? wig : -wig)) : g.moveTo(p[0], p[1])); g.stroke();
  g.strokeStyle = full > .5 ? '#f6b48a' : '#f3d6c2'; g.lineWidth = 46; g.beginPath(); IP.forEach((p, i) => i ? g.lineTo(p[0], p[1] + (i % 2 ? wig : -wig)) : g.moveTo(p[0], p[1])); g.stroke();
  const stom = () => { g.beginPath(); g.moveTo(450, 720); g.bezierCurveTo(560, 660, 690, 720, 660, 830); g.bezierCurveTo(640, 910, 520, 930, 440, 900); g.bezierCurveTo(400, 880, 420, 820, 470, 810); g.bezierCurveTo(500, 800, 470, 760, 450, 720); g.closePath(); };
  g.fillStyle = '#f7c2b0'; g.strokeStyle = PLUM; g.lineWidth = 12; stom(); g.fill();
  g.save(); stom(); g.clip(); g.fillStyle = '#e8734a'; g.fillRect(380, 930 - 250 * full, 320, 260); const R = rng(3);
  if (full > .1) for (let k = 0; k < 9; k++) { g.fillStyle = ['#fff3cf', '#6fbf5a', '#a8623c', '#f0b440'][k % 4]; g.beginPath(); g.arc(460 + R() * 180, 930 - R() * 220 * full + Math.sin(t * 5 + k) * 4, 13, 0, 6.29); g.fill(); }
  g.restore(); stom(); g.stroke();
  // kafa ve yüz
  const sleepy = cand ? Math.max(c1 ? ramp(t, T.yolluyor - .1, T.yolluyor + .4) : 0, c2 ? (noFood ? .35 + .65 * ramp(t, T.dus2 - .2, T.dus2 + .25) : 1 * (t < T.saatin ? 1 : 1)) : 0) : 0;
  g.fillStyle = PLUM; g.fillRect(500, 590, 80, 70);
  g.fillStyle = '#ffffff'; g.strokeStyle = PLUM; g.lineWidth = 14; g.beginPath(); g.ellipse(540, 410, 225, 205, 0, 0, 6.29); g.fill(); g.stroke();
  for (const s of [-1, 1]) { const ex = 540 + s * 62, ey = 520, op = 1 - sleepy * .85; g.strokeStyle = PLUM; g.lineWidth = 11; g.beginPath(); g.moveTo(ex - 36, ey); g.lineTo(ex + 36, ey); g.stroke(); if (op > .2) { g.fillStyle = PLUM; g.beginPath(); g.ellipse(ex, ey, 26, 24 * op, 0, 0, Math.PI); g.fill(); } }
  g.strokeStyle = PLUM; g.lineWidth = 10; g.beginPath(); if (sleepy > .6) g.ellipse(540, 578, 14, 10 + Math.sin(t * 3) * 3, 0, 0, 6.29); else { g.moveTo(516, 578); g.lineTo(564, 574); } g.stroke();
  // beyin
  const bp = 1 + (myth && t > T.azal ? Math.sin((t - T.azal) * 9) * .04 * Math.exp(-(t - T.azal) * 2) + .02 : 0);
  g.save(); g.translate(540, 350); g.scale(bp, bp);
  g.fillStyle = '#f4a6b8'; g.strokeStyle = PLUM; g.lineWidth = 10; g.beginPath(); for (let k = 0; k <= 40; k++) { const a = k / 40 * 6.283, r = 1 + .07 * Math.sin(a * 7); const x = Math.cos(a) * 150 * r, y = Math.sin(a) * 92 * r; k ? g.lineTo(x, y) : g.moveTo(x, y); } g.closePath(); g.fill(); g.stroke();
  g.strokeStyle = '#d97a94'; g.lineWidth = 7; for (const [x0, y0, x1, y1, x2, y2] of [[-100, -20, -60, -60, -20, -15], [-10, -50, 30, -10, 80, -45], [-70, 30, -20, 5, 30, 40], [50, 20, 90, 0, 110, 30], [0, -80, 0, -40, 0, 0]]) { g.beginPath(); g.moveTo(x0, y0); g.quadraticCurveTo(x1, y1, x2, y2); g.stroke(); }
  g.restore();
  // (7) masal: kan beyinden mideye kaçıyor mu? Çarpı.
  if (myth) {
    const a = lin(t, T.kan - .2, T.kan + .1), gone = ramp(t, T.degil + .25, T.beynine);
    g.globalAlpha = a * (1 - gone);
    g.strokeStyle = 'rgba(226,70,63,.35)'; g.lineWidth = 30; g.beginPath(); BLOOD.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.stroke();
    for (let k = 0; k < 6; k++) { const [x, y] = pathPoint(BLOOD, ((t - T.kan) * .8 + k / 6) % 1); g.fillStyle = '#e2463f'; g.strokeStyle = PLUM; g.lineWidth = 6; g.beginPath(); g.moveTo(x, y - 24); g.bezierCurveTo(x + 22, y, x + 14, y + 20, x, y + 20); g.bezierCurveTo(x - 14, y + 20, x - 22, y, x, y - 24); g.fill(); g.stroke(); }
    g.fillStyle = '#e2463f'; g.font = '800 58px Kapak, sans-serif'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText('kan', 800, 820);
    g.globalAlpha = 1;
    const xs = backOut(lin(t, T.degil - .05, T.degil + .2)) * (1 - gone * 0);
    if (xs > 0) { g.save(); g.translate(700, 660); g.scale(xs, xs); g.strokeStyle = PLUM; g.lineWidth = 46; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(-90, -90 * s); g.lineTo(90, 90 * s); g.stroke(); } g.strokeStyle = '#e2463f'; g.lineWidth = 30; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(-90, -90 * s); g.lineTo(90, 90 * s); g.stroke(); } g.restore(); }
    const ok = backOut(lin(t, T.azal - .05, T.azal + .25));
    if (ok > 0) { g.save(); g.translate(790, 290); g.scale(ok, ok); g.fillStyle = '#3fbf7a'; g.strokeStyle = PLUM; g.lineWidth = 10; g.beginPath(); g.arc(0, 0, 62, 0, 6.29); g.fill(); g.stroke(); g.strokeStyle = '#ffffff'; g.lineWidth = 16; g.beginPath(); g.moveTo(-28, 2); g.lineTo(-8, 24); g.lineTo(30, -22); g.stroke(); g.restore(); }
  }
  // (8) iki aday rozet
  if (cand) for (const [n, x, t0, on] of [['1', 150, T.guclu, c1], ['2', 930, T.aday, c2]]) {
    const s = backOut(lin(t, t0 - .05, t0 + .25)) * (on ? 1.18 : 1); if (s <= 0) continue;
    g.save(); g.translate(x, 250); g.scale(s, s); g.fillStyle = on ? '#ffd23a' : '#fffaf0'; g.strokeStyle = PLUM; g.lineWidth = 12; g.beginPath(); g.arc(0, 0, 78, 0, 6.29); g.fill(); g.stroke();
    g.fillStyle = PLUM; g.font = '800 96px Kapak, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(n, 0, 6); g.restore();
  }
  // (9) bir: bağırsaktan beyne sinyal
  if (c1) {
    const a = lin(t, T.bagir - .15, T.bagir + .15);
    g.globalAlpha = a; g.strokeStyle = '#2b5fa8'; g.lineWidth = 10; g.setLineDash([4, 20]); g.beginPath(); NERVE.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.stroke(); g.setLineDash([]);
    if (t > T.doydum - .1) for (let k = 0; k < 4; k++) { const [x, y] = pathPoint(NERVE, ((t - T.doydum) * .9 + k / 4) % 1); g.fillStyle = '#ffd23a'; g.strokeStyle = PLUM; g.lineWidth = 7; g.beginPath(); g.arc(x, y, 20, 0, 6.29); g.fill(); g.stroke(); }
    g.globalAlpha = 1;
    const b = backOut(lin(t, T.doydum - .12, T.doydum + .2));
    if (b > 0) { g.save(); g.translate(790, 1010); g.scale(b, b); g.fillStyle = '#fffaf0'; g.strokeStyle = PLUM; g.lineWidth = 10; g.beginPath(); g.roundRect(-235, -70, 470, 140, 50); g.fill(); g.stroke(); g.beginPath(); g.moveTo(-190, -30); g.lineTo(-262, 0); g.lineTo(-190, 30); g.fill(); g.stroke(); g.fillStyle = '#fffaf0'; g.fillRect(-194, -34, 16, 68);
      g.fillStyle = PLUM; g.font = '800 50px Kapak, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('doydum, dinlen', 10, 4); g.restore(); }
  }
  // (10-11) iki: beyindeki saat
  if (c2) {
    const s = backOut(lin(t, T.saatin - .2, T.saatin + .15));
    if (s > 0) { g.save(); g.translate(540, 350); g.scale(s, s); g.fillStyle = '#fffaf0'; g.strokeStyle = PLUM; g.lineWidth = 10; g.beginPath(); g.arc(0, 0, 76, 0, 6.29); g.fill(); g.stroke();
      const hrs = lerp(11, 15, ramp(t, T.saatin, T.kisiyor + .1)), ha = (hrs % 12) / 12 * 6.283 - Math.PI / 2, ma = (hrs % 1) * 6.283 - Math.PI / 2;
      g.lineWidth = 11; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(ha) * 38, Math.sin(ha) * 38); g.stroke(); g.strokeStyle = '#c8323a'; g.lineWidth = 8; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(ma) * 58, Math.sin(ma) * 58); g.stroke(); g.restore(); }
    if (noFood) { const e = backOut(lin(t, T.hic, T.hic + .3)); if (e > 0) { g.save(); g.translate(880, 820); g.scale(e, e); g.fillStyle = '#ffffff'; g.strokeStyle = PLUM; g.lineWidth = 10; g.beginPath(); g.arc(0, 0, 92, 0, 6.29); g.fill(); g.stroke(); g.strokeStyle = '#7fb8e8'; g.lineWidth = 8; g.beginPath(); g.arc(0, 0, 62, 0, 6.29); g.stroke(); g.strokeStyle = '#e2463f'; g.lineWidth = 16; g.beginPath(); g.moveTo(-70, 70); g.lineTo(70, -70); g.stroke(); g.restore(); } }
  }
  // uyanıklık göstergesi (solda): bir (sinyal) ve iki (saat) aşağı çeker
  if (cand && t > T.bagir - .2) {
    const a = lin(t, T.bagir - .2, T.bagir + .1);
    let lvl = .92 - .3 * ramp(t, T.yolluyor - .1, T.yolluyor + .4) - .34 * ramp(t, T.kisiyor - .15, T.kisiyor + .35);
    if (noFood) lvl = lerp(lvl, .9, ramp(t, T.hic - .05, T.hic + .35)) - .36 * ramp(t, T.dus2 - .2, T.dus2 + .3);
    g.globalAlpha = a; const x = 150, y0 = 760, y1 = 1180;
    g.strokeStyle = PLUM; g.lineWidth = 46; g.beginPath(); g.moveTo(x, y0); g.lineTo(x, y1); g.stroke(); g.strokeStyle = '#fffaf0'; g.lineWidth = 30; g.beginPath(); g.moveTo(x, y0); g.lineTo(x, y1); g.stroke();
    const ky = lerp(y1, y0, lvl); g.strokeStyle = lvl > .6 ? '#3fbf7a' : lvl > .4 ? '#f0b83a' : '#e2463f'; g.lineWidth = 30; g.beginPath(); g.moveTo(x, y1); g.lineTo(x, ky); g.stroke();
    g.fillStyle = '#ffffff'; g.strokeStyle = PLUM; g.lineWidth = 10; g.beginPath(); g.arc(x, ky, 36, 0, 6.29); g.fill(); g.stroke();
    g.fillStyle = PLUM; g.font = '800 44px Kapak, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('uyanıklık', x + 12, y0 - 70);
    g.globalAlpha = 1;
  }
  if (sleepy > .5) { g.fillStyle = '#ffffff'; g.strokeStyle = PLUM; g.textAlign = 'center'; g.textBaseline = 'middle'; for (const [x, y, s] of [[690, 190, 56], [742, 122, 76], [806, 46, 100]]) { const yy = y + Math.sin(t * 2.4 + x) * 8; g.font = `800 ${s}px Kapak, sans-serif`; g.lineWidth = s * .22; g.strokeText('z', x, yy); g.fillText('z', x, yy); } }
  g.restore();
}

export function overlay(g, t, ctx) {
  if (t >= T.k0 && t < T.k1 + .16) { kesit(g, t, ctx.W, ctx.H); drawCaption(g, dyn.groups, t, ctx.W, ctx.H); }
  const until = T.hookEnd - .25, fade = .25;
  if (t < until + fade) {                                   // kapak yazısının arkasında hafif koyuluk (açık duvarda yazı okunsun)
    const a = t < until ? 1 : 1 - (t - until) / fade, gr = g.createLinearGradient(0, 0, 0, ctx.H * .46);
    gr.addColorStop(0, `rgba(22,16,48,${.6 * a})`); gr.addColorStop(.8, `rgba(22,16,48,${.46 * a})`); gr.addColorStop(1, 'rgba(22,16,48,0)');
    g.fillStyle = gr; g.fillRect(0, 0, ctx.W, ctx.H * .46);
  }
  kapakYazisi(g, t, ctx.W, ctx.H, { ust: 'yemekten sonra', dev: 'uyku', alt: 'neden bastırıyor?', until: T.hookEnd - .25, fade: .25 });
}
