// Sivrisinekler neden hep aynı kişiyi ısırır? (19:00 Short, 4 Aralık 2026). Yeni görünüm + viral iskelet v1.
// Dünya: yaz gecesi balkon (ampul dizisi, uzun sofra, arkada apartman duvarı, ay ve şehir ışıkları), dev karikatür sivrisinek.
// KESİT seti (x = 200): yan yana iki cilt bloğu (teyzen / sen), yağ bezleri, gözeneklerden yükselen koku tanecikleri.
import * as THREE from 'three';
import { stoneTex, woodTex, tileTex, carpetTex, painted, flat, rng, shade } from '/engine/src/paint.js';
import { Toon, PLUM, blinkAt, flap } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { kapakFontlari, kapakYazisi } from '/lib/kapak.js';
import { Parcaciklar } from '/engine/src/parcacik.js';

export const NAME = '2026-12-04-sivrisinek';
export const FPS = 30;
export let DUR = 37;
export const CUES = [];

const S = smoother;
const ramp = (t, a, b) => S((t - a) / (b - a));
const lerp = (a, b, u) => a + (b - a) * u;
const clamp01 = x => Math.min(1, Math.max(0, x));
const V = (...a) => new THREE.Vector3(...a);
const backOut = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2;
const pop = (t, t0, d = .35) => backOut(clamp01((t - t0) / d));
const bez = (a, c, b, u) => a.clone().multiplyScalar((1 - u) * (1 - u)).addScaledVector(c, 2 * u * (1 - u)).addScaledVector(b, u * u);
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
}, { pw: 512 });
const box = (g, w, h, d, mat, x, y, z) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); g.add(m); return m; };
const basic = (color, o = {}) => new THREE.MeshBasicMaterial({ color, ...o });
const hdr = (r, g, b) => new THREE.MeshBasicMaterial({ color: new THREE.Color().setRGB(r, g, b) });
function link(m, a, b) { const d = b.clone().sub(a), len = d.length(); m.visible = len > .005; if (!m.visible) return; m.scale.y = len; m.position.copy(a).addScaledVector(d, .5); m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); }
const rod = (g, a, b, r, mat) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 1, 8), mat); link(m, V(...a), V(...b)); g.add(m); return m; };

// ---------------------------------------------------------------- ölçüler
const BZ = -1.7, CZ = -.95, TX = -.85, SX0 = .55, XE = 1.9, AX = -2.35;        // duvar, karakter sırası, teyze, sen (baş/son), amca
const KX = 200, BW = 1.3, BH = 1.35, BY = 1.0, KL = KX - .75, KR = KX + .75;   // kesit seti: blok ölçüleri, sol/sağ blok merkezi
const PORES = [-.36, 0, .36];

// ---------------------------------------------------------------- sivrisinek
function mosquito(scene) {
  const g = new THREE.Group(), body = flat('#5a4a6e'), dark = flat('#3a2f4a'), leg = flat('#2a1a2c');
  const th = new THREE.Mesh(new THREE.SphereGeometry(.05, 14, 10), body); th.scale.set(1.25, 1, 1); g.add(th);
  for (let k = 0; k < 4; k++) { const s = new THREE.Mesh(new THREE.SphereGeometry(.043 - k * .006, 12, 8), k % 2 ? flat('#e9e2f2') : dark); s.scale.set(1.2, 1, 1); s.position.set(-.07 - k * .05, -.012 - k * .012, 0); g.add(s); }
  const hd = new THREE.Mesh(new THREE.SphereGeometry(.036, 12, 10), dark); hd.position.set(.078, .012, 0); g.add(hd);
  for (const s of [-1, 1]) { const e = new THREE.Mesh(new THREE.SphereGeometry(.017, 8, 8), hdr(1.9, .35, .3)); e.position.set(.098, .024, s * .021); g.add(e); }
  rod(g, [.1, .0, 0], [.27, -.055, 0], .0065, leg);
  for (const s of [-1, 1]) for (let k = 0; k < 3; k++) { const x = .03 - k * .04; rod(g, [x, -.02, s * .03], [x + .03 - k * .03, .03, s * .13], .005, leg); rod(g, [x + .03 - k * .03, .03, s * .13], [x + .05 - k * .05, -.13, s * .17], .005, leg); }
  g.userData.wings = [-1, 1].map(s => {
    const p = new THREE.Group(); p.position.set(-.01, .045, s * .012); g.add(p);
    const wg = new THREE.Mesh(new THREE.CircleGeometry(.1, 16), new THREE.MeshBasicMaterial({ color: '#f4f7ff', transparent: true, opacity: .62, side: THREE.DoubleSide, depthWrite: false }));
    wg.scale.set(.5, 1.75, 1); wg.rotation.x = -Math.PI / 2; wg.position.set(-.05, 0, s * .16); wg.userData.noShadow = true; p.add(wg); p.userData.s = s; return p;
  });
  g.traverse(o => { if (o.isMesh) o.userData.noShadow = true; });
  scene.add(g); g.visible = false; return g;
}
function setM(m, t, pos, dir, { sc = .8, fl = 1 } = {}) {
  m.visible = true; m.position.copy(pos); m.scale.setScalar(sc);
  const d = dir.clone().normalize(); if (d.lengthSq() < .5) d.set(1, 0, 0);
  m.quaternion.setFromUnitVectors(V(1, 0, 0), d);
  for (const p of m.userData.wings) p.rotation.x = p.userData.s * (fl ? .25 + Math.sin(t * 88 + p.userData.s) * .55 : -.9);
}
// a noktasından b'ye kavisli, hafif zikzaklı uçuş
function fly(m, t, a, c, b, u, o = {}) {
  const uu = clamp01(u), p = bez(a, c, b, uu), q = bez(a, c, b, Math.min(1, uu + .03));
  const wob = (1 - uu) * (o.wob ?? 1);
  p.y += Math.sin(t * 21) * .035 * wob; p.x += Math.sin(t * 13 + 1) * .03 * wob;
  setM(m, t, p, uu > .97 ? b.clone().sub(c) : q.sub(bez(a, c, b, uu)), o);
  return p;
}

// ---------------------------------------------------------------- dünya
function buildBalcony(scene) {
  const g = new THREE.Group(); scene.add(g); dyn.balc = g;
  const sky = new THREE.Mesh(new THREE.SphereGeometry(150, 32, 16), new THREE.MeshBasicMaterial({ side: THREE.BackSide, fog: false, depthWrite: false, map: canvasTex(1024, 512, (c, w, h) => {
    const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#10143c'); gr.addColorStop(.38, '#262a6a'); gr.addColorStop(.5, '#4a4690'); gr.addColorStop(.56, '#2a2a5a'); gr.addColorStop(1, '#1a1a3a'); c.fillStyle = gr; c.fillRect(0, 0, w, h);
    const R = rng(4); for (let i = 0; i < 260; i++) { c.fillStyle = `rgba(255,250,230,${.4 + R() * .6})`; const s = R() < .1 ? 2.6 : 1.4; c.fillRect(R() * w, R() * h * .46, s, s); }
  }) })); g.add(sky);
  const moon = new THREE.Mesh(new THREE.SphereGeometry(2.6, 24, 16), hdr(1.7, 1.65, 1.35)); moon.position.set(-9, 13.5, -46); g.add(moon);
  // uzakta şehir
  const city = new THREE.Mesh(new THREE.PlaneGeometry(130, 16), new THREE.MeshBasicMaterial({ transparent: true, fog: false, map: canvasTex(2048, 256, (c, w, h) => {
    const R = rng(8); let x = 0;
    while (x < w) { const bw = 40 + R() * 70, bh = 60 + R() * 170; c.fillStyle = ['#1d2050', '#232660', '#191c46'][Math.floor(R() * 3)]; c.fillRect(x, h - bh, bw, bh);
      for (let yy = h - bh + 10; yy < h - 8; yy += 16) for (let xx = x + 7; xx < x + bw - 8; xx += 13) if (R() < .32) { c.fillStyle = R() < .7 ? '#ffd98a' : '#9fd0ff'; c.fillRect(xx, yy, 6, 8); }
      x += bw + R() * 8; }
  }) })); city.position.set(0, 3.2, -42); g.add(city);
  // balkon döşemesi, apartman duvarı
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(12, 4.4), painted(stoneTex({ base: '#9aa3c0', seam: '#6a7090', bw: 64, bh: 64, seed: 3, rep: [10, 4] }))); fl.rotation.x = -Math.PI / 2; fl.position.set(0, 0, .4); g.add(fl);
  box(g, 12, .3, 4.4, flat('#7a80a0'), 0, -.16, .4);
  const WW = 9.4, WH = 3.3;
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(WW, WH), painted(stoneTex({ base: '#b9c4e0', seam: '#8a94b8', bw: 96, bh: 48, seed: 5, rep: [7, 2.5] }))); wall.position.set(0, WH / 2, BZ); g.add(wall);
  box(g, WW + .3, .22, .5, flat('#dfe3f2'), 0, WH + .1, BZ + .1);
  const dado = new THREE.Mesh(new THREE.PlaneGeometry(WW, .95), painted(tileTex({ a: '#3f7fd0', b: '#f2ead8', ink: '#1f2a44', rep: [20, 2] }))); dado.position.set(0, .5, BZ + .05); g.add(dado);
  box(g, WW, .07, .08, flat('#f3ede2'), 0, 1.0, BZ + .06);
  // kilim, terlikler, minder
  const rug = new THREE.Mesh(new THREE.PlaneGeometry(5.2, 1.5), painted(carpetTex({ base: '#b8323a', band: '#f2c230', rep: [2, 1] }))); rug.rotation.x = -Math.PI / 2; rug.position.set(.2, .012, 1.35); g.add(rug);
  for (const [x, r] of [[1.5, .3], [1.72, -.2]]) { const sl = box(g, .12, .05, .28, flat('#3f7fd0'), x, .04, .75); sl.rotation.y = r; }
  const cu = new THREE.Mesh(new THREE.CylinderGeometry(.34, .36, .16, 18), flat('#27b0a8')); cu.position.set(-1.6, .09, 1.0); g.add(cu);
  // ışıklı pencere ve balkon kapısı
  const glassT = canvasTex(256, 256, (c, w, h) => { const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#ffe9a8'); gr.addColorStop(1, '#ffb85a'); c.fillStyle = gr; c.fillRect(0, 0, w, h); c.fillStyle = 'rgba(255,255,255,.5)'; for (let x = 0; x < w; x += 26) c.fillRect(x, 0, 12, h); });
  const lit = () => new THREE.MeshBasicMaterial({ map: glassT, color: new THREE.Color().setRGB(1.9, 1.6, 1.15) });
  const win = (x, y, w, h) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), lit()); m.position.set(x, y, BZ + .04); g.add(m);
    for (const [bx, by, bw, bh] of [[0, h / 2, w + .16, .1], [0, -h / 2, w + .24, .12], [-w / 2, 0, .1, h], [w / 2, 0, .1, h], [0, 0, .06, h]]) box(g, bw, bh, .1, flat('#f3ede2'), x + bx, y + by, BZ + .07); };
  win(-.55, 2.42, 1.25, 1.1); win(-3.6, 1.15, 1.05, 2.3);
  // ampul dizisi (görünen ışık kaynağı)
  const pA = V(-5.2, 3.25, .25), pB = V(5.2, 3.25, .25), sag = u => 3.25 - Math.sin(u * Math.PI) * .42;
  for (let k = 0; k < 24; k++) rod(g, [lerp(pA.x, pB.x, k / 24), sag(k / 24), .25], [lerp(pA.x, pB.x, (k + 1) / 24), sag((k + 1) / 24), .25], .012, flat('#2a2a4a')).userData.noShadow = true;
  for (let k = 1; k < 16; k++) { const u = k / 16, col = [[2.8, 2.0, .9], [2.8, 1.2, .8], [2.4, 2.3, 1.2]][k % 3]; const b = new THREE.Mesh(new THREE.SphereGeometry(.075, 12, 10), hdr(...col)); b.position.set(lerp(pA.x, pB.x, u), sag(u) - .11, .25); b.userData.noShadow = true; g.add(b); }
  for (const x of [-5.2, 5.2]) rod(g, [x, 0, .25], [x, 3.3, .25], .05, flat('#5a6078'));
  // sofra
  const tw = painted(woodTex({ base: '#c08a50', plank: 48, rep: [4, 1] }));
  box(g, 6.2, .08, .85, tw, -.2, .76, -.15); for (const x of [-3.1, -.2, 2.7]) for (const z of [-.5, .2]) box(g, .09, .74, .09, flat('#8a5a32'), x, .37, z);
  const cloth = new THREE.Mesh(new THREE.PlaneGeometry(6.2, .5), painted(canvasTex(512, 64, (c, w, h) => { c.fillStyle = '#f7f1e6'; c.fillRect(0, 0, w, h); c.fillStyle = '#e2553f'; for (let x = 0; x < w; x += 32) for (let y = 0; y < h; y += 32) { c.fillRect(x, y, 16, 16); c.fillRect(x + 16, y + 16, 16, 16); } }, [7, 1]))); cloth.position.set(-.2, .56, .28); g.add(cloth);
  for (const x of [-2.6, -1.3, .1, 1.3, 2.45]) { const c = new THREE.Mesh(new THREE.CylinderGeometry(.04, .03, .11, 10), hdr(1.5, .55, .2)); c.position.set(x, .86, -.05); g.add(c); const s = new THREE.Mesh(new THREE.CylinderGeometry(.07, .07, .012, 12), flat('#f3ede2')); s.position.set(x, .805, -.05); g.add(s); }
  const mel = new THREE.Mesh(new THREE.CylinderGeometry(.3, .3, .07, 20, 1, false, 0, Math.PI), flat('#e2553f')); mel.rotation.set(Math.PI / 2, 0, 0); mel.position.set(-.2, .83, -.2); g.add(mel);
  const rind = new THREE.Mesh(new THREE.TorusGeometry(.3, .028, 8, 20, Math.PI), flat('#3fa66a')); rind.rotation.z = Math.PI; rind.position.set(-.2, .83, -.2); g.add(rind);
  const pot = new THREE.Mesh(new THREE.SphereGeometry(.14, 14, 10), flat('#dfe3f2')); pot.position.set(.95, .93, -.25); g.add(pot); rod(g, [1.07, .95, -.25], [1.2, 1.02, -.25], .02, flat('#dfe3f2'));
  for (const x of [-4.55, 4.6]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(.24, .18, .42, 12), flat('#c96f4a')); p.position.set(x, .21, -1.2); g.add(p); const l = new THREE.Mesh(new THREE.SphereGeometry(.42, 12, 10), flat('#3fa66a')); l.position.set(x, .78, -1.2); g.add(l);
    for (let k = 0; k < 6; k++) { const f = new THREE.Mesh(new THREE.SphereGeometry(.09, 8, 6), flat('#e2553f')); f.position.set(x + Math.cos(k * 1.1) * .34, .86 + Math.sin(k * 2.3) * .22, -1.2 + .3); g.add(f); } }
  // ışık
  const L = new THREE.Group(); g.add(L);
  L.add(new THREE.HemisphereLight('#7f8cf0', '#34345a', 1.35));
  dyn.keyPos = V(1.2, 4.4, 4.6);
  const key = new THREE.SpotLight('#ffd9a0', 2.5, 0, .95, .7, 0); key.position.copy(dyn.keyPos); key.target.position.set(1, 1, -1); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -.0012; key.shadow.radius = 4; L.add(key); L.add(key.target);
  for (const x of [-3, .4, 3.6]) { const p = new THREE.PointLight('#ffc070', 3.2, 9, 1); p.position.set(x, 2.75, .3); L.add(p); }
  shadows(g);
}

// cilt bloğunun ön yüzü (kesit): üst deri, alt deri, yağ tabakası, kıl kökü ve yağ bezleri
function skinTex(big) {
  return canvasTex(520, 540, (c, w, h) => {
    c.fillStyle = '#f7c7ae'; c.fillRect(0, 0, w, h);
    c.fillStyle = '#f9df9a'; c.fillRect(0, h * .76, w, h * .24);
    for (let x = 30; x < w; x += 74) { c.fillStyle = '#fbe9b4'; c.strokeStyle = '#d9b860'; c.lineWidth = 4; c.beginPath(); c.ellipse(x, h * .88, 34, 26, 0, 0, 6.29); c.fill(); c.stroke(); }
    c.strokeStyle = '#e59a8a'; c.lineWidth = 5; c.beginPath(); for (let x = 0; x <= w; x += 20) c.lineTo(x, h * .76 + Math.sin(x * .05) * 8); c.stroke();
    c.fillStyle = '#eba888'; c.beginPath(); c.moveTo(0, 0); c.lineTo(w, 0); c.lineTo(w, h * .13); for (let x = w; x >= 0; x -= 20) c.lineTo(x, h * .13 + Math.sin(x * .09) * 9); c.closePath(); c.fill();
    c.strokeStyle = '#c9805e'; c.lineWidth = 4; c.beginPath(); for (let x = 0; x <= w; x += 20) c.lineTo(x, h * .13 + Math.sin(x * .09) * 9); c.stroke();
    for (const px of PORES) {
      const x = w / 2 + px / BW * w;
      c.strokeStyle = '#8a4a3a'; c.lineWidth = 12; c.lineCap = 'round'; c.beginPath(); c.moveTo(x, 0); c.lineTo(x + 8, h * .6); c.stroke();           // kıl kanalı
      c.fillStyle = '#6a3a2e'; c.beginPath(); c.ellipse(x + 9, h * .62, 17, 24, 0, 0, 6.29); c.fill();
      const r = big ? 1 : .5;                                                                                                              // yağ bezi
      c.fillStyle = '#ffd84a'; c.strokeStyle = '#b98a1a'; c.lineWidth = 5;
      for (const [dx, dy, rr] of [[40, .33, 30], [64, .4, 26], [44, .46, 24], [-34, .37, 27], [-52, .44, 22]]) { c.beginPath(); c.ellipse(x + dx * r, h * (.2 + (dy - .2) * (big ? 1 : .8)), rr * r, rr * r * .9, 0, 0, 6.29); c.fill(); c.stroke(); }
      c.fillStyle = 'rgba(255,255,255,.7)'; for (const [dx, dy] of [[34, .31], [-40, .35]]) { c.beginPath(); c.ellipse(x + dx * r, h * (.2 + (dy - .2) * (big ? 1 : .8)), 8 * r, 5 * r, -.5, 0, 6.29); c.fill(); }
    }
  });
}
function buildKesit(scene) {
  const g = new THREE.Group(); scene.add(g); dyn.kes = g;
  const bd = new THREE.Mesh(new THREE.PlaneGeometry(22, 12), new THREE.MeshBasicMaterial({ color: '#f0eef8', map: canvasTex(1024, 560, (c, w, h) => {
    const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#3a3a86'); gr.addColorStop(1, '#23234e'); c.fillStyle = gr; c.fillRect(0, 0, w, h);
    c.strokeStyle = 'rgba(160,170,255,.22)'; c.lineWidth = 3; for (let y = 0, r = 0; y < h + 40; y += 42, r++) for (let x = (r % 2) * 36; x < w + 40; x += 72) { c.beginPath(); for (let k = 0; k < 6; k++) c.lineTo(x + Math.cos(k * Math.PI / 3) * 22, y + Math.sin(k * Math.PI / 3) * 22); c.closePath(); c.stroke(); }
  }) })); bd.position.set(KX, 3, -1.6); g.add(bd);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(22, 8), flat('#2c2c5c')); fl.rotation.x = -Math.PI / 2; fl.position.set(KX, 0, 2); g.add(fl);
  for (const [cx, big] of [[KL, 0], [KR, 1]]) {
    box(g, BW + .16, BY, 1.1, flat('#4a4f8a'), cx, BY / 2, -.56); box(g, BW + .3, .1, 1.24, flat('#dfe3f2'), cx, BY - .05, -.56);
    box(g, BW, BH, 1.0, [flat('#f0b596'), flat('#f0b596'), flat('#f3bd9f'), flat('#f0b596'), new THREE.MeshBasicMaterial({ map: skinTex(big), color: '#f4f0f4' }), flat('#f0b596')], cx, BY + BH / 2, -.5);
    for (const px of PORES) rod(g, [cx + px, BY + BH, -.02], [cx + px - .08, BY + BH + .34, -.02], .014, flat('#6a3a2e'));
  }
  // lamba (görünen ışık kaynağı)
  rod(g, [KX, 6, -.5], [KX, 4.55, -.5], .015, flat('#2a2a4a'));
  const shd = new THREE.Mesh(new THREE.ConeGeometry(.42, .34, 20, 1, true), flat('#e2553f', { side: THREE.DoubleSide })); shd.position.set(KX, 4.45, -.5); g.add(shd);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(.11, 12, 10), hdr(3, 2.5, 1.5)); bulb.position.set(KX, 4.28, -.5); bulb.userData.noShadow = true; g.add(bulb);
  const sp = new THREE.SpotLight('#ffe2b0', 3.0, 0, .9, .7, 0); sp.position.set(KX, 4.6, 3.2); sp.target.position.set(KX, 1.6, -.4); sp.castShadow = true; sp.shadow.mapSize.set(1024, 1024); sp.shadow.bias = -.0012; g.add(sp); g.add(sp.target);
  g.add(new THREE.HemisphereLight('#8a94f0', '#34345a', 1.1));
  shadows(g);
  // koku tanecikleri (yağ asitleri): solda birkaç tane, sağda bolca; aynı havuz balkonda koku izi için de kullanılır
  dyn.dots = [];
  const dm = [hdr(2.3, 2.0, .5), hdr(1.9, 2.2, .7)];
  for (let i = 0; i < 46; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(.05, 10, 8), dm[i % 2]); m.layers.set(1); m.visible = false; scene.add(m); dyn.dots.push(m); }
}

export const LOOK = {
  sen: { hair: '#3a2a24', cloth: '#27b0a8', collar: true, pocket: true, height: 1.6, headW: 276, headH: 258 },
  senB: { hat: 'kulah', hatColor: '#e2553f', body: 'robe', bodyW: 226, cloth: '#e2553f', pattern: 'hstripes', stripe: '#f6d67a', height: 1.6, headW: 276, headH: 258 },
  teyze: { hair: '#b8452e', cloth: '#8a5fc0', apron: true, collar: true, bodyW: 232, height: 1.55, headW: 296, headH: 266 },
  amca: { mustache: '#8a8d98', hair: '#8a8d98', cloth: '#3565b8', collar: true, buttons: '#f6d67a', height: 1.72, headW: 288, headH: 262 },
};

// ---------------------------------------------------------------- kamera
const COVER = { pos: [XE + .15, 1.54, 2.3], look: [XE, 1.5, CZ], fov: 40 };
const WIDE2 = { pos: [.55, 1.55, 5.6], look: [.55, 1.38, -1], fov: 52 };
const WIDE = { pos: [-.9, 1.75, 6.4], look: [-.9, 1.62, -1], fov: 52 };
const TWO = { pos: [-.15, 1.4, 4.6], look: [-.15, 1.22, -1], fov: 44 };
const TEY = { pos: [-.6, 1.38, 2.5], look: [TX, 1.29, CZ], fov: 40 };
const SENM = (x, f = 44) => ({ pos: [x + .1, 1.4, 4.3], look: [x, 1.24, -1], fov: f });
const KES = { pos: [KX, 1.95, 7.0], look: [KX, 1.83, 0], fov: 40.8 };
let RUN;
function cameraPath() {
  const keys = [
    { t: 0, ...COVER, creep: .5, drift: .02, foc: 3.2 },
    { t: T.kanindan + .28, dur: .26, move: 'whip', ...WIDE2, creep: .3, drift: .03, wide: 1 },
    { t: T.l2 + .15, dur: .3, move: 'whip', ...WIDE, creep: .25, drift: .04, wide: 1 },
    { t: T.sivri2 + .1, dur: .28, move: 'whip', ...TWO, creep: .25, drift: .02, foc: 5.6 },
    { t: T.l3 + .1, dur: .26, move: 'whip', ...TEY, creep: .3, drift: .02, foc: 3.5 },
    { t: RUN.t0, dur: .26, move: 'whip', ...SENM(SX0), creep: .1, drift: 0, foc: 5.3 },
    { t: RUN.t0 + RUN.dur, dur: RUN.dur, move: 'glide', ...SENM(XE), creep: .25, drift: .02, foc: 5.3 },                       // koşan seni izler
    { t: T.l5 + .1, dur: .26, move: 'whip', pos: [-1.15, 1.38, 2.4], look: [TX, 1.29, CZ], fov: 40, creep: .35, drift: .02, foc: 3.4 },
    { t: T.l6 + .1, dur: .26, move: 'whip', ...SENM(XE, 42), creep: .3, drift: .02, foc: 5.3 },
    { t: T.burnuna + .08, dur: .26, move: 'whip', ...COVER, creep: .4, drift: .02, foc: 3.2 },
    { t: T.l7 + .1, dur: .26, move: 'whip', ...TEY, creep: .3, drift: .02, foc: 3.5 },
    { t: T.l8 + .1, dur: .28, move: 'whip', ...WIDE2, creep: .22, drift: .03, wide: 1 },
    { t: T.l9 + .14, dur: .34, move: 'whip', ...KES, creep: .12, drift: .01, wide: 1 },
    { t: T.l10 + .1, dur: .28, move: 'whip', pos: [KR - .12, 2.35, 4.4], look: [KR - .12, 2.45, 0], fov: 40, creep: .22, drift: .01, wide: 1 },
    { t: T.sivri4 + .12, dur: .34, move: 'whip', ...SENM(XE, 40), creep: .3, drift: .02, foc: 5.3 },
    { t: T.l12 + .1, dur: .28, move: 'whip', pos: [.6, 1.55, 5.4], look: [.6, 1.4, -1], fov: 52, creep: .25, drift: .03, wide: 1 },
    { t: T.l13 + .12, dur: .28, move: 'whip', ...COVER, creep: .4, drift: .02, foc: 3.2 },                                      // döngü: ilk planın kadrajı
  ];
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(T.isiriyor + .1, .7); cp.kick(T.buluyor + .22, .7); cp.kick(T.konuyor + .05, .5);
  dyn.keys = keys;
  return cp;
}

export async function setup(ctx) {
  W = wordTimes(ctx.words);
  DUR = Math.ceil((ctx.words[ctx.words.length - 1].end + .42) * FPS) / FPS;
  Object.assign(T, {
    kanindan: W('kanından'), l2: W('Yaz'), sivri2: W('sivrisinek', 2), seni2: W('seni', 2), isiriyor: W('ısırıyor'),
    l3: W('Teyzen'), kanin: W('Kanın'), l4: W('Masanın'), yine: W('yine'), buluyor: W('buluyor'),
    l5: W('Teyzen', 2), bal: W('Bal'), l6: W('Battaniyeye'), burnun: W('burnun'), gelip: W('gelip'), burnuna: W('burnuna'), konuyor: W('konuyor'),
    l7: W('Teyzen', 3), gulmuyor: W('gülmüyor'), ona: W('ona'), sinek: W('sinek'), l8: W('Çünkü'), kanina: W('kanına'), kokundan: W('kokundan'), buluyor2: W('buluyor', 2),
    l9: W('Araştırmalara'), en: W('en'), cildinde: W('cildinde'), yag: W('yağ'), cok2: W('çok', 2), fazla: W('fazla'),
    l10: W('Üstelik'), koku: W('koku'), yillarca: W('yıllarca'), l11: W('Tıpkı'), sivri4: W('sivrisinek', 4), sasirmiyor: W('şaşırmıyor'),
    l12: W('Yani'), tatli2: W('tatlı', 2), kokun: W('kokun'), davetiye: W('davetiye'), l13: W('yüzden') - .1,
  });
  T.hookEnd = T.l2 - .08;
  RUN = { t0: T.l4 + .1, dur: T.yine - .05 - (T.l4 + .1) };
  const { scene } = ctx;
  scene.background = new THREE.Color('#1a1a40');
  scene.fog = new THREE.Fog('#23234e', 60, 220);
  await kapakFontlari();
  buildBalcony(scene); buildKesit(scene);
  dyn.M = [mosquito(scene), mosquito(scene), mosquito(scene)];
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  // kartlar
  dyn.bump = [0, 1, 2].map(() => card(scene, .085, .085, (c, w, h) => { const gr = c.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2); gr.addColorStop(0, 'rgba(255,120,120,1)'); gr.addColorStop(.6, 'rgba(255,130,130,.9)'); gr.addColorStop(1, 'rgba(255,130,130,0)'); c.fillStyle = gr; c.fillRect(0, 0, w, h); }, { pw: 96 }));
  dyn.cKan = card(scene, 1.6, 1.6, (c, w, h) => {
    roundCard(c, w, h); c.fillStyle = '#e2362e'; c.strokeStyle = PLUM; c.lineWidth = w * .03; c.lineJoin = 'round';
    c.beginPath(); c.moveTo(w * .5, h * .2); c.bezierCurveTo(w * .78, h * .5, w * .74, h * .78, w * .5, h * .78); c.bezierCurveTo(w * .26, h * .78, w * .22, h * .5, w * .5, h * .2); c.fill(); c.stroke();
    c.fillStyle = 'rgba(255,255,255,.7)'; c.beginPath(); c.ellipse(w * .42, h * .58, w * .04, h * .08, .4, 0, 6.29); c.fill();
    c.strokeStyle = '#ffffff'; c.lineWidth = w * .12; c.lineCap = 'round'; c.beginPath(); c.moveTo(w * .22, h * .22); c.lineTo(w * .78, h * .8); c.moveTo(w * .78, h * .22); c.lineTo(w * .22, h * .8); c.stroke();
    c.strokeStyle = PLUM; c.lineWidth = w * .07; c.beginPath(); c.moveTo(w * .22, h * .22); c.lineTo(w * .78, h * .8); c.moveTo(w * .78, h * .22); c.lineTo(w * .22, h * .8); c.stroke();
  });
  dyn.cZarf = card(scene, 1.9, 1.5, (c, w, h) => {
    c.fillStyle = '#fffaf0'; c.strokeStyle = PLUM; c.lineWidth = w * .028; c.lineJoin = 'round';
    c.beginPath(); c.roundRect(w * .08, h * .18, w * .84, h * .66, w * .04); c.fill(); c.stroke();
    c.beginPath(); c.moveTo(w * .08, h * .2); c.lineTo(w * .5, h * .58); c.lineTo(w * .92, h * .2); c.stroke();
    c.fillStyle = '#ff6b5a'; c.beginPath(); c.moveTo(w * .5, h * .7); c.bezierCurveTo(w * .3, h * .56, w * .38, h * .42, w * .5, h * .52); c.bezierCurveTo(w * .62, h * .42, w * .7, h * .56, w * .5, h * .7); c.fill(); c.stroke();
    c.strokeStyle = '#ffe15a'; c.lineWidth = w * .02; c.lineCap = 'round'; for (const [x, y] of [[.06, .1], [.94, .1], [.5, .06]]) { c.beginPath(); c.moveTo(w * x, h * y - 14); c.lineTo(w * x, h * y + 14); c.moveTo(w * x - 14, h * y); c.lineTo(w * x + 14, h * y); c.stroke(); }
  });
  dyn.cFirin = card(scene, 2.5, 3.0, (c, w, h) => {
    roundCard(c, w, h); c.save(); c.beginPath(); c.roundRect(w * .055, h * .045, w * .89, h * .91, w * .09); c.clip();
    c.fillStyle = '#2c2a66'; c.fillRect(0, 0, w, h); c.fillStyle = '#fff6c8'; for (const [x, y] of [[.2, .1], [.78, .08], [.6, .16], [.38, .06], [.9, .2]]) c.fillRect(w * x, h * y, 5, 5);
    c.fillStyle = '#4a4a80'; c.fillRect(0, h * .78, w, h * .22);
    c.lineWidth = w * .012; c.strokeStyle = PLUM; c.lineJoin = 'round';
    c.fillStyle = '#f3e3c6'; c.fillRect(w * .06, h * .26, w * .5, h * .52); c.strokeRect(w * .06, h * .26, w * .5, h * .52);                 // fırın
    for (let k = 0; k < 6; k++) { c.fillStyle = k % 2 ? '#fffaf0' : '#ff6b5a'; c.beginPath(); c.moveTo(w * (.04 + k * .09), h * .36); c.lineTo(w * (.13 + k * .09), h * .36); c.lineTo(w * (.115 + k * .085), h * .28); c.lineTo(w * (.055 + k * .085), h * .28); c.closePath(); c.fill(); c.stroke(); }
    const gr = c.createLinearGradient(0, h * .42, 0, h * .66); gr.addColorStop(0, '#fff0a8'); gr.addColorStop(1, '#ffc060'); c.fillStyle = gr; c.fillRect(w * .11, h * .42, w * .28, h * .24); c.strokeRect(w * .11, h * .42, w * .28, h * .24);
    c.fillStyle = '#c9843e'; for (const [x, y] of [[.18, .6], [.3, .6], [.24, .53]]) { c.beginPath(); c.ellipse(w * x, h * y, w * .055, h * .028, 0, 0, 6.29); c.fill(); c.stroke(); }
    c.fillStyle = '#8a5a2a'; c.fillRect(w * .43, h * .5, w * .1, h * .28); c.strokeRect(w * .43, h * .5, w * .1, h * .28);
    c.strokeStyle = '#ffe9a8'; c.lineWidth = w * .022; c.lineCap = 'round';                                                              // koku
    for (let k = 0; k < 3; k++) { c.beginPath(); for (let u = 0; u <= 1.001; u += .05) c.lineTo(w * (.4 + u * .4), h * (.47 + k * .05 + u * .1) + Math.sin(u * 12 + k) * h * .016); c.stroke(); }
    for (const [x, col, s] of [[.84, '#27b0a8', 1], [.66, '#8a5fc0', .86]]) {                                                               // kokuyu izleyenler
      c.strokeStyle = PLUM; c.lineWidth = w * .014; c.fillStyle = col; c.beginPath(); c.roundRect(w * (x - .055 * s), h * (.78 - .16 * s), w * .11 * s, h * .15 * s, w * .04); c.fill(); c.stroke();
      c.fillStyle = '#ffffff'; c.beginPath(); c.ellipse(w * x, h * (.78 - .22 * s), w * .085 * s, h * .062 * s, 0, 0, 6.29); c.fill(); c.stroke();
      c.lineWidth = w * .012; c.beginPath(); c.arc(w * (x - .05 * s), h * (.78 - .225 * s), w * .014, Math.PI * .1, Math.PI * .9); c.stroke(); c.beginPath(); c.arc(w * (x - .005 * s), h * (.78 - .225 * s), w * .014, Math.PI * .1, Math.PI * .9); c.stroke();
    }
    c.restore();
  }, { pw: 720 });
  dyn.cYag = label(scene, 'yağ asitleri', 1.9, .5, '#ffe9a8'); dyn.cTey = label(scene, 'teyzen', .95, .36); dyn.cSen = label(scene, 'sen', .7, .36);
  dyn.cYil = ['1. yıl', '2. yıl', '3. yıl'].map(s => label(scene, s, .62, .26));
  dyn.cards = [...dyn.bump, dyn.cKan, dyn.cZarf, dyn.cFirin, dyn.cYag, dyn.cTey, dyn.cSen, ...dyn.cYil];
  PF = new Parcaciklar(scene);
  PF.ekle('toz', { t: T.l6 + .2, pos: [XE, .95, CZ + .2], olcek: .9 });
  PF.ekle('kivilcim', { t: T.kokundan + .05, pos: [.55, 2.25, -.2] });
  dyn.cam = cameraPath();
  const cue = (t, type, extra = {}) => CUES.push({ t: +t.toFixed(3), type, ...extra });
  for (const k of ['kanindan', 'l2', 'sivri2', 'l3', 'l4', 'l5', 'l6', 'burnuna', 'l7', 'l8', 'l9', 'l10', 'sivri4', 'l12', 'l13']) cue(T[k] - .05, 'whoosh');
  cue(T.isiriyor + .1, 'boom'); cue(T.buluyor + .22, 'boom'); cue(T.konuyor + .05, 'lock'); cue(T.l5 + .45, 'laugh', { dur: 1.3 });
  cue(T.sivri2, 'stir', { dur: .9 }); cue(T.yine, 'stir', { dur: .8 }); cue(T.gelip, 'stir', { dur: .8 }); cue(T.sinek, 'stir', { dur: .7 });
  cue(T.kokundan, 'shimmer'); cue(T.cok2, 'rise', { dur: .6 }); cue(T.davetiye, 'shimmer'); cue(T.l6 + .2, 'scrape', { dur: .4 });
}

const TINT = [1, .975, .94];
const fit = (cam, ref) => Math.tan(cam.fov * Math.PI / 360) / Math.tan(ref * Math.PI / 360);

export function frame(t, ctx) {
  const { cam } = ctx;
  const cp = dyn.cam.apply(cam, t);
  PF.guncelle(t);
  const inK = cam.position.x > 100;
  dyn.kes.visible = inK; dyn.balc.visible = !inK;
  const bl = (seed, ...swaps) => blinkAt(t, seed, swaps, FPS);
  for (const c of Object.values(cast)) c.hide();
  for (const m of dyn.cards) { m.visible = false; m.quaternion.copy(cam.quaternion); }
  for (const m of dyn.M) m.visible = false;
  for (const d of dyn.dots) d.visible = false;
  const draw = (k, x, z, p, sc = 1) => { const c = cast[k]; c.show(); c.place(x, 0, z, cam, TINT, sc); c.castFrom(dyn.keyPos); c.draw({ lit: 1, shade: '#cfd0f0', rim: { color: '#ffcf8a', a: .32 }, ...p }); return c; };
  const camAt = (m, x, y, sc, ref = 40, dist = 6) => { const k = fit(cam, ref) * dist / 6; m.visible = true; m.scale.setScalar(Math.max(.02, sc) * k); m.position.copy(cam.position).add(V(x * k, y * k, -dist).applyQuaternion(cam.quaternion)); };
  const face = (c, dx, dy) => c.toWorld(dx, dy).add(V(0, 0, .06));       // yüzdeki bir nokta (tasarım birimi), kartın biraz önünde
  const bumpAt = (i, c, dx, dy, t0) => { const m = dyn.bump[i]; m.visible = true; m.position.copy(face(c, dx, dy)); m.scale.setScalar(.6 + .5 * pop(t, t0, .3) + Math.sin(t * 9) * .05); };
  const [M0, M1, M2] = dyn.M;
  const orbit = (m, c, r, sp, ph, y = 0) => { const p = c.clone().add(V(Math.cos(t * sp + ph) * r, y + Math.sin(t * sp * 1.7 + ph) * .12, Math.sin(t * sp + ph) * r * .45 + .3)); setM(m, t, p, V(-Math.sin(t * sp + ph) * sp, .2 * Math.cos(t * sp * 1.7 + ph), Math.cos(t * sp + ph) * .45 * sp), { sc: .7 }); };
  // burna konmuş sivrisinek: hortumu burunda
  const onNose = (m, c, land = 1, sc = 1.05) => { const n = face(c, 0, 228); n.z += .1; const d = V(-.86, -.38, -.33).normalize(), tw = Math.sin(t * 30) * .004 * land; setM(m, t, n.clone().addScaledVector(d, -.27 * sc).add(V(tw, tw, 0)), d, { sc, fl: 0 }); return n; };
  const amca = (p = {}) => draw('amca', AX, CZ, { expr: 'smile', look: .4, blink: bl(8), armR: [20, 10], armL: [20, 10], ...p });
  const teyzeIdle = (p = {}) => draw('teyze', TX, CZ, { expr: 'smile', look: .5, blink: bl(5), armR: [20, 10], armL: [20, 10], ...p });

  if (t < T.kanindan + .15 || t >= T.l13) {
    // KAPAK, kanca ve döngü: battaniyeye sarılmışsın, burnunda koca bir sivrisinek
    const end = t >= T.l13, c = draw('senB', XE, CZ, { expr: end ? 'angry' : 'surprised', look: 0, gazeX: .0, lookY: .15, blink: end ? bl(2) : 0, noArmL: true, noArmR: true, sweat: end ? 0 : 1, lid: end ? .12 : 0 });
    onNose(M0, c); bumpAt(0, c, -82, 246, -1); bumpAt(1, c, -52, 152, -1);
    teyzeIdle();
  } else if (t < T.l2 - .12) {
    // kancanın ikinci görüntüsü: teyzen rahat, bütün sinekler sende
    const c = draw('senB', XE, CZ, { expr: 'worried', look: -.3, blink: 0, noArmL: true, noArmR: true, sweat: 1 });
    onNose(M0, c); bumpAt(0, c, -82, 246, -1); bumpAt(1, c, -52, 152, -1);
    const hc = V(XE, 1.85, CZ); orbit(M1, hc, .5, 5.5, 0, .1); orbit(M2, hc, .62, -4.4, 2, -.1);
    teyzeIdle({ expr: 'proud', look: .2, armR: [96, 96] });
  } else if (t < T.l3 + .05) {
    // 2. satır: balkon; sivrisinek amcanın ve teyzenin önünden geçip sana konar, şaplak
    const slap = t > T.isiriyor + .06, land = T.seni2 + .18;
    const c = draw('sen', SX0, CZ, { expr: slap ? 'angry' : t > land ? 'worried' : 'smile', look: slap ? .2 : -.4, blink: bl(2, land, T.isiriyor + .06), armR: slap ? [62, 118] : [20, 10], armL: [20, 10], tilt: slap ? -5 * Math.max(0, 1 - (t - T.isiriyor - .06) / .3) : 0 });
    teyzeIdle({ armR: [96, 96], look: .3 }); amca();
    const cheek = face(c, 86, 236);
    if (t < land) fly(M0, t, V(-2.6, 2.1, -.4), V(-.9, 1.5, .1), cheek, (t - T.sivri2 + .25) / (land - T.sivri2 + .25));
    else if (!slap) setM(M0, t, cheek.clone().add(V(.2, .1, .08)), V(-.8, -.5, -.3), { fl: 0 });
    else fly(M0, t, cheek, V(1.6, 2.2, .2), V(2.4, 3.4, -.6), (t - T.isiriyor - .06) / .5);
    if (slap) bumpAt(0, c, 86, 240, T.isiriyor + .1);
  } else if (t < T.l4 + .0) {
    // 3. satır: teyzen gülüyor, "Kanın tatlı senin!"
    const talk = t > T.kanin - .05, gig = Math.abs(Math.sin(t * 14));
    draw('teyze', TX, CZ, { expr: talk ? 'grin' : 'laugh', mouth: talk ? flap(ctx.env, t, FPS) : .3 + .3 * gig, look: .55, blink: bl(5, T.kanin), armR: talk ? [112, 46] : [20, 10], armL: [20, 10], bob: -gig * 5, laughMarks: talk ? 0 : .5 });
  } else if (t < T.l5 + .05) {
    // 4. satır: masanın öbür ucuna kaçıyorsun; sivrisinek peşinden gelip alnına konar
    const u = S((t - RUN.t0) / RUN.dur), x = lerp(SX0, XE, u), running = u > .02 && u < .98, slap = t > T.buluyor + .2, land = T.buluyor + .05;
    const c = draw('sen', x, CZ, { expr: slap ? 'angry' : running ? 'worried' : t > land ? 'surprised' : 'smile', look: running ? .7 : slap ? -.2 : -.5, blink: bl(2, land, T.buluyor + .2), armR: running ? [70 + Math.sin(t * 16) * 30, 60] : slap ? [128, 100] : [20, 10], armL: running ? [70 - Math.sin(t * 16) * 30, 60] : [20, 10], bob: running ? -Math.abs(Math.sin(t * 16)) * 9 : 0, lean: running ? 6 : 0, sweat: running ? 1 : 0 });
    bumpAt(0, c, 86, 240, -1);
    const fore = face(c, -30, 140);
    if (t < land) fly(M0, t, V(x - 2.4, 2.3, -.2), V(x - .9, 1.2, .3), fore, (t - T.yine + .3) / (land - T.yine + .3));
    else if (!slap) setM(M0, t, fore.clone().add(V(-.16, .14, .08)), V(.6, -.6, -.3), { fl: 0 });
    else fly(M0, t, fore, V(x - 1, 2.4, .2), V(x - 1.6, 3.5, -.6), (t - T.buluyor - .2) / .5);
    if (slap) bumpAt(1, c, -30, 150, T.buluyor + .24);
    teyzeIdle({ look: .7 });
  } else if (t < T.l6 + .05) {
    // 5. satır: kahkaha, "Bal gibisin, bal!"
    const talk = t > T.bal - .05, h = Math.abs(Math.sin(t * 13));
    draw('teyze', TX, CZ, { expr: 'laugh', mouth: talk ? .4 + .6 * flap(ctx.env, t, FPS) : .5 + .5 * h, laughMarks: .9, look: .5, blink: 0, armR: [146, 14], armL: [100, 120], bob: -h * 11, tilt: Math.sin(t * 6.5) * 4 });
    amca({ expr: 'laugh', mouth: .5 + .4 * h, bob: -h * 7, laughMarks: .6 });
  } else if (t < T.l7 + .05) {
    // 6. satır: battaniyeye sarınıyorsun; sivrisinek dönerek inip burnuna konar
    const wrapped = t > T.l6 + .2, landed = t > T.konuyor + .02;
    let c;
    if (!wrapped) { c = draw('sen', XE, CZ, { expr: 'angry', look: -.2, blink: bl(2), armR: [20, 10], armL: [20, 10] }); bumpAt(0, c, 86, 240, -1); bumpAt(1, c, -30, 150, -1); }
    else {
      const sq = pop(t, T.l6 + .2, .3);
      c = draw('senB', XE, CZ, { expr: landed ? 'surprised' : t > T.gelip ? 'worried' : 'smug', look: landed ? 0 : -.2, lookY: landed ? .15 : t > T.gelip ? -.5 : 0, blink: bl(2, T.gelip, T.konuyor), noArmL: true, noArmR: true, sweat: landed ? 1 : 0 }, .7 + .3 * sq);
      bumpAt(0, c, -82, 246, -1); bumpAt(1, c, -52, 152, -1);
      if (landed) onNose(M0, c);
      else if (t > T.gelip - .25) { const u = clamp01((t - T.gelip + .25) / (T.konuyor + .02 - T.gelip + .25)), n = face(c, 0, 228), r = (1 - u) * .9, a = u * 9; const p = n.clone().add(V(Math.cos(a) * r + .1 * (1 - u), (1 - u) * 1.1 + .1, Math.sin(a) * r * .3 + .25)); setM(M0, t, p, V(-Math.sin(a), -.5, .1), { sc: .8 }); }
    }
  } else if (t < T.l8 + .05) {
    // 7. satır: teyzen bu sefer gülmüyor; ona tek bir sinek bile konmamış
    const chk = t > T.ona - .1, pass = clamp01((t - T.sinek + .15) / .9);
    draw('teyze', TX, CZ, { expr: chk ? 'worried' : 'surprised', look: chk ? lerp(.6, -.6, pass) : .5, lookY: chk && pass <= 0 ? .6 : 0, blink: bl(5, T.l7 + .2, T.ona), armR: chk ? [64, 70] : [20, 10], armL: chk ? [64, 70] : [20, 10], brow: 1 });
    if (pass > 0 && pass < 1) fly(M1, t, V(TX + 1.5, 1.65, -.4), V(TX, 1.3, .3), V(TX - 1.8, 1.9, -.3), pass, { wob: .6 });
  } else if (t < T.l9 + .0) {
    // 8. satır: sivrisinek kanına bakmıyor; seni kokundan buluyor (koku izi)
    const c = draw('senB', XE, CZ, { expr: t > T.kokundan ? 'surprised' : 'angry', look: -.5, blink: bl(2, T.kokundan), noArmL: true, noArmR: true });
    bumpAt(0, c, -82, 246, -1); bumpAt(1, c, -52, 152, -1);
    teyzeIdle({ expr: 'surprised', look: .7, brow: 1 });
    const hov = V(.55, 2.1, -.2), n = face(c, 0, 228), go = clamp01((t - T.buluyor2 + .1) / .55);
    if (go <= 0) setM(M0, t, hov.clone().add(V(Math.sin(t * 5) * .06, Math.sin(t * 17) * .03, 0)), V(t > T.kokundan ? 1 : -1, -.15, 0), { sc: .95 });
    else { const p = bez(hov, V(1.4, 1.5, .1), n.clone().add(V(-.22, .14, .1)), S(go)); p.y += Math.sin(go * 12) * .08 * (1 - go); setM(M0, t, p, V(1, -.45, 0), { sc: .95 }); }
    if (t > T.kanina - .06 && t < T.kokundan - .05) { const u = pop(t, T.kanina - .06); dyn.cKan.visible = true; dyn.cKan.position.set(-.3, 2.3, .2); dyn.cKan.scale.setScalar(Math.max(.02, u) * .5); }
    const grow = ramp(t, T.kokundan - .35, T.kokundan + .1);
    if (grow > 0) for (let i = 0; i < 16; i++) { const s = (i + .5) / 16; if (s > grow || s > 1 - go * .9) continue; const d = dyn.dots[i]; d.visible = true; d.position.copy(n).lerp(hov, s); d.position.y += Math.sin(s * 9 - t * 6) * .11 + .05; d.position.z += .12; d.scale.setScalar(1.25 + .35 * Math.sin(t * 8 + i)); }
  } else if (t < T.sivri4 - .05) {
    // 9-11. satır: kesit. Çok ısırılanların cildinde yağ asitleri çok daha fazla; koku yıllarca aynı; fırın benzetmesi
    let k = 0;
    for (const [cx, n, sp, hgt] of [[KL, 4, .16, 1.0], [KR, 42, .3, 1.75]]) for (let i = 0; i < n; i++, k++) {
      const pr = PORES[i % 3], ph = ((t * sp + i * .618) % 1 + 1) % 1, d = dyn.dots[k]; d.visible = true;
      d.position.set(cx + pr - .05 + Math.sin(ph * 7 + i) * .13 * ph, BY + BH + .12 + ph * hgt, .12 + (i % 4) * .04); d.scale.setScalar((.5 + .55 * Math.sin(Math.PI * Math.min(1, ph * 1.15))) * (cx === KR ? 1 : .8));
    }
    dyn.cTey.visible = dyn.cSen.visible = t < T.l10; dyn.cTey.position.set(KL, .55, .3); dyn.cSen.position.set(KR, .55, .3); dyn.cTey.scale.setScalar(pop(t, T.l9 + .2) || .02); dyn.cSen.scale.setScalar(pop(t, T.l9 + .32) || .02);
    if (t > T.yag - .06 && t < T.l10) { dyn.cYag.visible = true; dyn.cYag.position.set(KX, 3.82, .3); dyn.cYag.scale.setScalar(Math.max(.02, pop(t, T.yag - .06)) * .92); }
    const hov = V(KX - .1, 3.25, .3), top = V(KR + .05, BY + BH + .2, .25), dive = clamp01((t - T.cok2 + .05) / (T.fazla + .1 - T.cok2 + .05));
    if (dive <= 0) setM(M0, t, hov.clone().add(V(Math.sin(t * 4) * .25, Math.sin(t * 15) * .04, 0)), V(Math.cos(t * 4), -.2, 0), { sc: .95 });
    else if (dive < 1) fly(M0, t, hov, V(KR + .7, 3.2, .3), top, S(dive), { sc: .95, wob: .5 });
    else setM(M0, t, top.clone().add(V(0, Math.abs(Math.sin(t * 7)) * .03, 0)), V(-.5, -.75, 0), { sc: .95, fl: Math.sin(t * 3) > .6 ? 1 : 0 });
    if (t >= T.l10 && t < T.l11) dyn.cYil.forEach((m, i) => { const t0 = [T.koku - .05, T.yillarca - .03, T.yillarca + .32][i]; if (t > t0) { m.visible = true; m.position.set(KR - .52 + i * .22, 3.25 + i * .32, .35); m.scale.setScalar(Math.max(.02, pop(t, t0, .28))); } });
    if (t > T.l11 + .02) { camAt(dyn.cFirin, 0, .3, pop(t, T.l11 + .02, .4) * .78, 40, 2.6); if (t > T.l11 + .1) for (const d of dyn.dots) d.visible = false; M0.visible = false; }
  } else if (t < T.l12 + .05) {
    // "sivrisinek kapını şaşırmıyor": yine burnunda
    const land = T.sasirmiyor + .1, landed = t > land;
    const c = draw('senB', XE, CZ, { expr: landed ? 'angry' : 'worried', look: landed ? 0 : -.4, lookY: landed ? .15 : -.3, blink: bl(2, land), noArmL: true, noArmR: true, lid: landed ? .12 : 0 });
    bumpAt(0, c, -82, 246, -1); bumpAt(1, c, -52, 152, -1);
    if (landed) onNose(M0, c); else fly(M0, t, V(XE - 2.2, 2.4, .2), V(XE - .3, 2.3, .5), face(c, 0, 228).add(V(.15, .17, .2)), (t - T.sivri4 + .2) / (land - T.sivri4 + .2));
  } else {
    // 12. satır: kanın tatlı değil, kokun davetiye
    const inv = t > T.davetiye - .06;
    const c = draw('senB', XE, CZ, { expr: inv ? 'surprised' : 'angry', look: -.4, blink: bl(2, T.davetiye), noArmL: true, noArmR: true });
    onNose(M0, c); bumpAt(0, c, -82, 246, -1); bumpAt(1, c, -52, 152, -1);
    teyzeIdle({ expr: inv ? 'grin' : 'surprised', look: .7, armR: inv ? [146, 14] : [96, 60], brow: inv ? 0 : 1 });
    if (t > T.tatli2 - .25 && !inv) { dyn.cKan.visible = true; dyn.cKan.position.set(.55, 2.4, .2); dyn.cKan.scale.setScalar(Math.max(.02, pop(t, T.tatli2 - .25)) * .6); }
    if (inv) { dyn.cZarf.visible = true; dyn.cZarf.position.set(.55, 2.42 + Math.sin(t * 5) * .04, .2); dyn.cZarf.scale.setScalar(Math.max(.02, pop(t, T.davetiye - .06)) * .62); dyn.cZarf.rotateZ(Math.sin(t * 4) * .08);
      const hc = V(XE, 1.85, CZ); orbit(M1, hc, .5, 5.5, 0, .1); orbit(M2, hc, .62, -4.4, 2, -.1); }
  }

  // ---- görünüm
  let key = dyn.keys[0]; for (const k of dyn.keys) if (k.t - (k.dur || 0) / 2 <= t) key = k;
  const f = key.wide ? { focus: 8, coc: .6, range: 9 } : { focus: key.foc || 5, coc: 2.0, range: 3.5 };
  return { captions: true, ...f, sat: 1.18, lift: [.05, .05, .11], bloom: .75, vignette: .22, contrast: 1.08, tint: [1.0, .99, 1.03], blur: cp.moving > .15 ? 6 : 0 };
}

export function overlay(g, t, ctx) {
  kapakYazisi(g, t, ctx.W, ctx.H, { dev: 'sivrisinek', alt: 'neden hep seni ısırır?', until: T.hookEnd - .3, fade: .3 });
}
