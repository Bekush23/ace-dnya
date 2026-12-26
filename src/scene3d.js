/* 3D-сцена «Эйса дня». Всё собрано в коде: без чужих моделей, текстур и звуков. Нужен vendor/three.min.js.
   AceScene.create(canvas, {hud, reduced, on, manual, say}) -> объект сцены или null, если WebGL недоступен.
   Сцена ничего не знает о правилах: ей говорят, сколько осталось времени и чем кончился раунд. say(ключ) даёт тексты: you, bots, tier3. */
const AceScene = (() => {
'use strict';
const T = window.THREE, PI = Math.PI, C = THEME.scene;                       // все цвета в src/theme.js
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t;
const smooth = t => { t = clamp(t); return t * t * (3 - 2 * t); }, out = t => 1 - (1 - clamp(t)) ** 3, inn = t => clamp(t) ** 2;
const rnd = (a, b) => a + Math.random() * (b - a);

/* ---------- текстуры, нарисованные на canvas ---------- */
function noiseTex(size, base, paint) {
  const c = document.createElement('canvas'); c.width = c.height = size; const g = c.getContext('2d');
  let s = 7; const r = () => (s = s * 16807 % 2147483647) / 2147483647;
  g.fillStyle = base; g.fillRect(0, 0, size, size); paint(g, r, size);
  const t = new T.CanvasTexture(c); t.wrapS = t.wrapT = T.RepeatWrapping; t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t;
}
const blot = (g, r, n, n2, col, a) => { for (let i = 0; i < n; i++) { g.globalAlpha = a * r(); g.fillStyle = col[Math.floor(r() * col.length)]; const w = n2 * (.3 + r()); g.beginPath(); g.ellipse(r() * 512, r() * 512, w, w * (.3 + r() * .7), r() * 3, 0, 7); g.fill(); } g.globalAlpha = 1; };
function textures() {
  const plaster = noiseTex(512, C.plaster, (g, r) => {
    blot(g, r, 160, 60, C.plasterBlots, .28); blot(g, r, 900, 2.5, C.plasterSpecks, .5);
    for (let k = 0; k < 1; k++) {                                       // места, где отвалилась штукатурка
      const x = 60 + r() * 330, y = 60 + r() * 330;
      g.save(); g.beginPath(); for (let a = 0; a < 12; a++) { const d = 34 + r() * 34; g.lineTo(x + Math.cos(a / 12 * 6.283) * d * 1.5, y + Math.sin(a / 12 * 6.283) * d); } g.closePath(); g.fillStyle = C.plasterHole; g.fill(); g.clip();
      for (let j = -5; j < 6; j++) for (let i = -5; i < 6; i++) { g.fillStyle = C.bricks[Math.floor(r() * 3)]; g.fillRect(x + i * 26 + (j & 1) * 13, y + j * 13, 24, 11); } g.restore();
    }
    g.strokeStyle = C.crack; g.globalAlpha = .5; for (let k = 0; k < 5; k++) { let x = r() * 512, y = r() * 512; g.lineWidth = 1 + r(); g.beginPath(); g.moveTo(x, y); for (let i = 0; i < 9; i++) g.lineTo(x += (r() - .5) * 34, y += r() * 22); g.stroke(); }
  });
  const sand = noiseTex(512, C.sand, (g, r) => {
    blot(g, r, 140, 70, C.sandBlots, .3); blot(g, r, 2600, 1.6, C.sandSpecks, .6);
    g.strokeStyle = C.sandSeam; for (let y = 0; y < 512; y += 128) for (let x = 0; x < 512; x += 128) { g.globalAlpha = .25 + r() * .25; g.lineWidth = 2 + r() * 2; g.strokeRect(x + (y / 128 & 1) * 64, y, 128, 128); }
  });
  const wood = noiseTex(512, C.wood, (g, r) => {
    for (let k = 0; k < 4; k++) { g.fillStyle = C.planks[k]; g.fillRect(0, k * 128, 512, 128); g.fillStyle = C.woodGap; g.fillRect(0, k * 128, 512, 5); }
    for (let i = 0; i < 260; i++) { g.globalAlpha = .1 + r() * .22; g.strokeStyle = r() > .5 ? C.woodDark : C.woodLit; g.lineWidth = 1 + r() * 2; const y = r() * 512, x = r() * 400; g.beginPath(); g.moveTo(x, y); g.bezierCurveTo(x + 60, y + r() * 6 - 3, x + 120, y + r() * 6 - 3, x + 90 + r() * 150, y); g.stroke(); }
  });
  const paint = noiseTex(512, C.door, (g, r) => {
    for (let k = 0; k < 8; k++) { g.fillStyle = C.doorBoards[k & 1]; g.fillRect(k * 64, 0, 64, 512); g.fillStyle = C.doorGap; g.fillRect(k * 64, 0, 4, 512); }
    blot(g, r, 60, 26, C.doorBlots, .3); for (let i = 0; i < 70; i++) { g.globalAlpha = .55; g.fillStyle = r() > .4 ? C.doorChip : C.doorWorn; g.fillRect(r() * 512, r() * 512, 2 + r() * 5, 5 + r() * 26); }
  });
  return { plaster, sand, wood, paint };
}
function glowTex(stops) { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), d = g.createRadialGradient(32, 32, 0, 32, 32, 32); stops.forEach(([o, k]) => d.addColorStop(o, k)); g.fillStyle = d; g.fillRect(0, 0, 64, 64); return new T.CanvasTexture(c); }
function flashTex() { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); g.translate(64, 64);
  const star = (n, a, b, col) => { g.fillStyle = col; g.beginPath(); for (let i = 0; i < n * 2; i++) { const d = i & 1 ? b : a * (.7 + .3 * Math.sin(i * 5)); g.lineTo(Math.cos(i / n * PI) * d, Math.sin(i / n * PI) * d); } g.fill(); };
  star(7, 62, 16, C.muzzle[0]); star(6, 46, 14, C.muzzle[1]); star(5, 26, 13, C.muzzle[2]); return new T.CanvasTexture(c); }

/* ---------- геометрия ---------- */
const box = (w, h, d, r = 0) => r ? new T.RoundedBoxGeometry(w, h, d, 1, Math.min(r, w / 2.1, h / 2.1, d / 2.1)) : new T.BoxGeometry(w, h, d);
const cyl = (a, b, h, n = 8) => new T.CylinderGeometry(a, b, h, n);
const at = (g, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) => { g.applyMatrix4(new T.Matrix4().compose(V(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(rx, ry, rz)), V(1, 1, 1))); return g; };
/* сливает детали в одну сетку: [[геометрия, цвет], ...]; цвет хранится в вершинах, поэтому материал один */
function weld(parts, uvScale) {
  const list = parts.map(([g, col]) => {
    g = g.index ? g.toNonIndexed() : g; const n = g.attributes.position.count, c = new T.Color(col), a = new Float32Array(n * 3);
    const h = g.attributes.shade; for (let i = 0; i < n; i++) { const k = h ? h.getX(i) : 1; a[i * 3] = c.r * k; a[i * 3 + 1] = c.g * k; a[i * 3 + 2] = c.b * k; }
    g.setAttribute('color', new T.BufferAttribute(a, 3));
    if (uvScale) { g.computeVertexNormals(); const p = g.attributes.position, m = g.attributes.normal, u = new Float32Array(n * 2);
      for (let i = 0; i < n; i++) { const x = Math.abs(m.getX(i)), y = Math.abs(m.getY(i)), z = Math.abs(m.getZ(i)); u[i * 2] = (x > y && x > z ? p.getZ(i) : p.getX(i)) * uvScale; u[i * 2 + 1] = (y > x && y > z ? p.getZ(i) : p.getY(i)) * uvScale; }
      g.setAttribute('uv', new T.BufferAttribute(u, 2)); }
    for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv', 'color'].includes(k)) g.deleteAttribute(k);
    return g; });
  return T.mergeGeometries(list);
}

/* ---------- двор ---------- */
const ARCH = { w: 1.55, spring: 2.15, top: 3.45, z: -5 };
function archCurve(s, w, spring, top) { s.moveTo(-w, 0); s.lineTo(-w, spring); s.quadraticCurveTo(-w * .96, top - .28, 0, top); s.quadraticCurveTo(w * .96, top - .28, w, spring); s.lineTo(w, 0); s.closePath(); }
function buildYard(scene, tex) {
  const L = o => new T.MeshLambertMaterial(o), put = (parts, mat, k, cast = true) => { const m = new T.Mesh(weld(parts, k), mat); m.castShadow = cast; m.receiveShadow = true; scene.add(m); return m; };
  const mPl = L({ map: tex.plaster, vertexColors: true }), mSand = L({ map: tex.sand, vertexColors: true }), mWood = L({ map: tex.wood, vertexColors: true }), mFlat = L({ vertexColors: true });
  put([[at(new T.PlaneGeometry(44, 44), 0, 0, -4, -PI / 2), C.white]], mSand, .22, false);
  // стена с аркой
  const wall = new T.Shape(); wall.moveTo(-9, 0); wall.lineTo(-9, 4.6); wall.lineTo(9, 4.6); wall.lineTo(9, 0); wall.closePath();
  const hole = new T.Path(); archCurve(hole, ARCH.w, ARCH.spring, ARCH.top); wall.holes.push(hole);
  const ring = new T.Shape(); archCurve(ring, ARCH.w + .34, ARCH.spring + .02, ARCH.top + .36); const h2 = new T.Path(); archCurve(h2, ARCH.w, ARCH.spring, ARCH.top); ring.holes.push(h2);
  const ex = (s, d) => new T.ExtrudeGeometry(s, { depth: d, bevelEnabled: false, curveSegments: 10 });
  const pl = [[at(ex(wall, .7), 0, 0, ARCH.z - .7), C.wall], [at(ex(ring, .86), 0, 0, ARCH.z - .76), C.edge]];
  // карниз, контрфорсы, боковые дома, башня с куполом
  pl.push([at(box(18.4, .22, 1), 0, 4.68, ARCH.z - .35), C.cornice], [at(box(.62, 3.5, .5, .06), -3.3, 1.75, ARCH.z + .12), C.buttress], [at(box(.62, 3.5, .5, .06), 3.3, 1.75, ARCH.z + .12), C.buttress]);
  for (let i = -8; i <= 8; i += 1.6) pl.push([at(box(.62, .5, .5, .05), i, 5, ARCH.z - .35), C.merlon]);
  pl.push([at(box(3, 6.4, 16), -7.1, 3.2, 1), C.houseL], [at(box(3.2, .24, 16.2), -7.1, 6.45, 1), C.ledgeL], [at(box(3, 5.1, 16), 7.3, 2.55, 1), C.houseR], [at(box(3.2, .24, 16.2), 7.3, 5.15, 1), C.ledgeR]);
  const bk = []; bk.push([at(cyl(1.25, 1.45, 8.6, 10), 5.2, 4.3, -10.5), C.tower], [at(cyl(1.5, 1.5, .3, 10), 5.2, 8.6, -10.5), C.towerTop], [at(box(4.6, 6.6, 3), -5.2, 3.3, -10), C.far], [at(box(4.9, .25, 3.3), -5.2, 6.7, -10), C.farTop]);
  bk.push([at(box(9, 3.3, 1), 0, 1.65, -13), C.backWall], [at(box(.5, 2.4, .4), -1.2, 1.2, -12.4), C.backPost]);
  // приступок слева и лестница справа
  for (let i = 0; i < 6; i++) pl.push([at(box(1.5, .24, .42), 5.1, .12 + i * .24, -1.4 - i * .42), C.steps]);
  pl.push([at(box(1.5, 1.45, 1.1), 5.1, .72, -4.4), C.landing]);
  put(pl, mPl, .17); put(bk, mPl, .17, false);
  const fl = [];                                                       // мелочи одним цветом
  fl.push([at(new T.SphereGeometry(1.35, 12, 7, 0, PI * 2, 0, PI / 2), 5.2, 8.7, -10.5), C.dome], [at(cyl(.03, .05, .8, 5), 5.2, 10.3, -10.5), C.spire]);
  const win = (x, y, z, ry) => { const p = (g, a, b, c, col) => { at(g, a, b, c); at(g, x, y, z, 0, ry); fl.push([g, col]); };
    p(box(1.05, 1.35, .1), 0, 0, 0, C.frame); p(box(.86, 1.16, .12), 0, 0, .02, C.glass); p(box(1.25, .12, .26), 0, -.74, .08, C.sill); p(box(.5, 1.24, .06), -.74, 0, .12, C.shutter); p(box(.5, 1.24, .06), .74, 0, .12, C.shutter);
    for (let i = -4; i < 5; i++) { p(box(.42, .04, .08), -.74, i * .13, .14, C.slat); p(box(.42, .04, .08), .74, i * .13, .14, C.slat); } };
  win(-5.55, 3.6, -2.2, PI / 2); win(-5.55, 3.6, 1.6, PI / 2); win(5.78, 3.2, 0, -PI / 2); win(-5.2, 4.6, -8.45, 0);
  // навес слева
  for (let i = 0; i < 8; i++) fl.push([at(box(1.7, .05, .36), -4.85, 2.62, -3.9 + i * .36, 0, 0, -.28), i & 1 ? C.cloth1 : C.cloth2], [at(box(.05, .22, .36), -4.04, 2.28, -3.9 + i * .36), i & 1 ? C.hem1 : C.hem2]);
  fl.push([at(cyl(.04, .04, 2.3, 6), -4.1, 1.15, -3.95), C.pole], [at(cyl(.04, .04, 2.3, 6), -4.1, 1.15, -1.4), C.pole]);
  // кувшины под навесом
  for (const [x, z, s, c] of [[-4.9, -3.4, 1, C.pots[0]], [-4.55, -2.8, .75, C.pots[1]], [-5, -2.3, .9, C.pots[2]], [3.95, -4.35, .8, C.pots[3]]]) fl.push([at(new T.SphereGeometry(.3 * s, 9, 7), x, .32 * s, z), c], [at(cyl(.13 * s, .17 * s, .2 * s, 9), x, .66 * s, z), c], [at(cyl(.18 * s, .15 * s, .06 * s, 9), x, .78 * s, z), C.potRim]);
  // флажки между домами
  const flags = C.flags;
  for (const [z0, z1, y0] of [[-3.6, -1.2, 5], [-1, -4.4, 4.75]]) for (let i = 0; i <= 22; i++) { const t = i / 22, x = lerp(-5.5, 5.7, t), y = y0 - Math.sin(t * PI) * .75; fl.push([at(box(.54, .015, .015), x, y, lerp(z0, z1, t), 0, .2, Math.cos(t * PI) * -.2), C.pole]);
    if (i % 2) { const g = new T.ConeGeometry(.13, .3, 3); g.scale(1, 1, .12); fl.push([at(g, x, y - .16, lerp(z0, z1, t), PI, .15), flags[(i >> 1) % 4]]); } }
  // пальма за стеной
  const pm = []; for (let i = 0; i < 7; i++) pm.push([at(cyl(.13, .17, .85, 7), 2.1 + Math.sin(i * .3) * .3, .4 + i * .78, -8.6), C.trunk[i & 1]]);
  for (let i = 0; i < 9; i++) { const a = i / 9 * PI * 2; for (let k = 0; k < 4; k++) pm.push([at(box(.62, .05, .34 - k * .06), 2.5 + Math.cos(a) * (.35 + k * .5), 5.65 - k * k * .13 + .1, -8.6 + Math.sin(a) * (.35 + k * .5), 0, -a, -.1 - k * .24), C.leaves[k & 1]]); }
  // мешки с песком на правом укрытии
  const bag = (x, y, z, r) => { const g = new T.CapsuleGeometry(.135, .3, 2, 7); g.scale(1, .8, 1.15); fl.push([at(g, x, y, z, 0, r, PI / 2), C.bags[Math.floor(Math.abs(x * 31 + y * 17)) % 3]]); };
  for (let j = 0; j < 5; j++) for (let i = 0; i < 3 - (j & 1); i++) bag(1.32 + i * .5 + (j & 1) * .25, .11 + j * .2, -.62 + (j & 1) * .03, 0);
  for (let j = 0; j < 4; j++) bag(2.72, .11 + j * .2, -.95 + (j & 1) * .1, PI / 2);
  // бочка
  fl.push([at(cyl(.31, .31, .92, 12), -2.75, .46, -.9), C.barrel], ...[.08, .46, .84].map(y => [at(cyl(.33, .33, .05, 12), -2.75, y, -.9), C.barrelRing]), [at(cyl(.27, .27, .02, 12), -2.75, .925, -.9), C.barrelTop]);
  // следы пуль на арке: просто тёмные сколы
  put(fl, mFlat); put(pm, mFlat, 0, false);
  // лампа над аркой
  put([[at(box(.07, .07, .5), 0, 4.3, ARCH.z + .22), C.lampCase], [at(cyl(.05, .19, .14, 8), 0, 4.2, ARCH.z + .46), C.lampCase]], mFlat, 0, false);
  const bulb = new T.Mesh(new T.SphereGeometry(.1, 10, 8), new T.MeshBasicMaterial({ color: C.lampCore, fog: false })); bulb.position.set(0, 4.1, ARCH.z + .46); scene.add(bulb);
  const halo = new T.Sprite(new T.SpriteMaterial({ map: glowTex([[0, C.lampGlow], [1, C.lampGlowEnd]]), blending: T.AdditiveBlending, transparent: true, depthWrite: false, opacity: .55 })); halo.position.set(0, 4.08, ARCH.z + .6); halo.scale.setScalar(1.5); scene.add(halo);
  const warm = new T.PointLight(C.lamp, 9, 7, 1.6); warm.position.set(0, 3.95, ARCH.z + 1.15); scene.add(warm);
  // ящики
  const cr = [], crate = (x, y, z, s, r) => { const a = [], b = (w, h, d, i, j, k, c, rz = 0) => a.push([at(box(w, h, d), i, j, k, 0, 0, rz), c]);
    b(s * .94, s * .94, s * .94, 0, 0, 0, C.crate[0]); const e = s / 2 - .04;
    for (const i of [-1, 1]) for (const j of [-1, 1]) { b(.1, s, .1, i * e, 0, j * e, C.crate[1]); b(s, .1, .1, 0, i * e, j * e, C.crate[2]); b(.1, .1, s, i * e, j * e, 0, C.crate[2]); }
    b(s * 1.22, .09, .05, 0, 0, s / 2 - .015, C.crate[3], .78); a.forEach(([g, c]) => cr.push([at(g, x, y, z, 0, r), c])); };
  crate(-1.72, .56, -.55, 1.12, .12); crate(-1.95, 1.42, -.62, .6, -.3); crate(3.55, .45, -3.1, .9, .4); crate(-3.75, .4, .3, .8, .5); crate(4.1, .4, -1.9, .8, -.2);
  put(cr, mWood, .8);
  // небо
  const sky = document.createElement('canvas'); sky.width = 4; sky.height = 256; const g = sky.getContext('2d'), d = g.createLinearGradient(0, 0, 0, 256); d.addColorStop(0, C.sky); d.addColorStop(.38, C.sky); d.addColorStop(.49, C.horizon); d.addColorStop(1, C.horizon); g.fillStyle = d; g.fillRect(0, 0, 4, 256);
  const st = new T.CanvasTexture(sky); st.colorSpace = T.SRGBColorSpace; const dome = new T.Mesh(new T.SphereGeometry(60, 16, 12), new T.MeshBasicMaterial({ map: st, side: T.BackSide, fog: false, toneMapped: false })); scene.add(dome);
  // двери: две створки на петлях
  const mDoor = L({ map: tex.paint, vertexColors: true, side: T.DoubleSide }), mIron = mFlat;
  const leaf = side => { const s = new T.Shape(), w = ARCH.w, k = -side; s.moveTo(0, .02); s.lineTo(0, ARCH.spring); s.quadraticCurveTo(k * w * .04, ARCH.top - .28, k * w, ARCH.top - .02); s.lineTo(k * w, .02); s.closePath();
    const grp = new T.Group(), a = new T.Mesh(weld([[ex(s, .1), C.white]], .55), mDoor), ir = [];
    for (const y of [.5, 1.35, 2.15]) { ir.push([at(box(w - .12, .1, .03), k * w / 2, y, .115), C.iron]); for (let i = 0; i < 5; i++) ir.push([at(new T.SphereGeometry(.03, 6, 4), k * (.2 + i * .3), y, .14), C.stud]); }
    ir.push([at(new T.TorusGeometry(.085, .018, 5, 12), k * (w - .2), 1.12, .15), C.stud], [at(box(.05, ARCH.top - .5, .12), k * (w - .03), (ARCH.top - .5) / 2, .06), C.ironEdge]);
    const b = new T.Mesh(weld(ir), mIron); a.castShadow = b.castShadow = a.receiveShadow = b.receiveShadow = true; grp.add(a, b); grp.position.set(side * w, 0, ARCH.z - .42); scene.add(grp); return grp; };
  return { left: leaf(-1), right: leaf(1), materials: [mPl, mSand, mWood, mFlat] };
}

/* ---------- боец ---------- */
/* Лица закрыты: видны только глаза в прорези. Форма, нашивки и снаряжение выдуманы. */
const LOOKS = C.looks;
/* тёплый контур: чем круче поверхность уходит от взгляда, тем ярче край. Без него тёмный боец терялся бы на стене */
function rimLight(m, k) { m.onBeforeCompile = h => { h.uniforms.rimC = { value: new T.Color(C.rim).multiplyScalar(k) }; h.fragmentShader = 'uniform vec3 rimC;\n' + h.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n{ float e = 1. - clamp(dot(normalize(vViewPosition), normal), 0., 1.); totalEmissiveRadiance += rimC * smoothstep(.36, .92, e) * (.65 + .35 * normal.y); }'); }; return m; }
const LEG = [.45, .44], ARM = [.29, .265];
/* атлас: ткань формы, нейлон снаряжения, балаклава с глазами, гладкая резина и кожа */
const CELL = { cloth: [0, .5, .85], web: [.5, .5, .42], head: [0, 0, 0], plain: [.5, 0, .4] };
function lookTextures(c, share) {
  const N = 1024, H = 512, mk = () => { const e = document.createElement('canvas'); e.width = e.height = N; return [e, e.getContext('2d')]; };
  let s = 11; const r = () => (s = s * 16807 % 2147483647) / 2147483647;
  if (!share.grain) { const e = document.createElement('canvas'); e.width = e.height = 128; const g = e.getContext('2d'), im = g.createImageData(128, 128); for (let i = 0; i < 16384; i++) { const v = r() * 255, w = ((i & 1) ^ (i >> 7 & 1)) * 60; im.data[i * 4] = im.data[i * 4 + 1] = im.data[i * 4 + 2] = clamp((v + w) / 315) * 255; im.data[i * 4 + 3] = 34; } g.putImageData(im, 0, 0); share.grain = e;
    share.folds = Array.from({ length: 46 }, () => { const x = r() * H, y = r() * H, a = (r() - .5) * 1.5, l = 40 + r() * 120; return [x, y, x + Math.cos(a) * l * .5, y + Math.sin(a) * l * .5 + (r() - .5) * 40, x + Math.cos(a) * l, y + Math.sin(a) * l, .5 + r()]; }); }
  const cellClip = (g, x, y, f) => { g.save(); g.beginPath(); g.rect(x, y, H, H); g.clip(); g.translate(x, y); f(); g.restore(); };
  const folds = (g, dark, light, k) => { g.lineCap = 'round'; for (const [x, y, cx, cy, x2, y2, w] of share.folds) for (const [d, col] of [[0, dark], [-7, light]]) for (const lw of [15, 9, 4]) { g.globalAlpha = k; g.strokeStyle = col; g.lineWidth = lw * w; g.beginPath(); g.moveTo(x, y + d * w); g.quadraticCurveTo(cx, cy + d * w, x2, y2 + d * w); g.stroke(); } g.globalAlpha = 1; };
  const webbing = (g, line, lo, hi) => { for (let y = 0; y < H; y += 62) { g.fillStyle = hi; g.fillRect(0, y + 8, H, 30); g.fillStyle = lo; g.fillRect(0, y + 38, H, 4); g.fillRect(0, y + 5, H, 3); g.fillStyle = line; for (let x = 14; x < H; x += 46) g.fillRect(x, y + 9, 4, 28); } };
  const [e, g] = mk();
  cellClip(g, 0, 0, () => { g.fillStyle = c.camo[0]; g.fillRect(0, 0, H, H);
    for (const [k, n, sz] of [[2, 24, 40], [1, 30, 36], [3, 22, 20]]) for (let i = 0; i < n; i++) { g.fillStyle = c.camo[k]; let x = r() * H, y = r() * H; g.beginPath(); for (let j = 0; j < 6; j++) { const w = sz * (.35 + r() * .7); g.moveTo(x + w, y); g.ellipse(x, y, w, w * (.35 + r() * .3), r() * .8 - .4, 0, 7); x += (r() - .5) * sz * 1.7; y += (r() - .5) * sz * .9; } g.fill(); }
    folds(g, C.foldDark, C.foldLit, .075); });
  cellClip(g, H, 0, () => { g.fillStyle = C.web; g.fillRect(0, 0, H, H); webbing(g, C.webDark, C.grey, C.webLit); });
  cellClip(g, H, H, () => { g.fillStyle = C.rubber; g.fillRect(0, 0, H, H); for (let i = 0; i < 90; i++) { g.globalAlpha = .25 * r(); g.strokeStyle = r() > .5 ? C.white : C.scratch; g.lineWidth = 1 + r() * 2; const x = r() * H, y = r() * H; g.beginPath(); g.moveTo(x, y); g.lineTo(x + r() * 60 - 30, y + r() * 26 - 13); g.stroke(); } g.globalAlpha = 1; });
  cellClip(g, 0, H, () => { g.fillStyle = c.mask; g.fillRect(0, 0, H, H);
    g.globalAlpha = .16; g.fillStyle = C.black; for (let y = 0; y < H; y += 7) g.fillRect(0, y, H, 2); g.globalAlpha = 1;
    const grad = (x, y, q, a, b) => { const d = g.createRadialGradient(x, y, 0, x, y, q); d.addColorStop(0, a); d.addColorStop(1, b); return d; };
    g.fillStyle = grad(256, 330, 90, C.noseLit, C.none); g.fillRect(0, 0, H, H);          // нос и подбородок под тканью
    g.strokeStyle = C.seam; g.lineWidth = 5; for (const [y, w] of [[306, 46], [346, 34], [392, 52]]) { g.beginPath(); g.moveTo(256 - w, y); g.quadraticCurveTo(256, y + 16, 256 + w, y); g.stroke(); }
    const hole = k => { g.beginPath(); g.ellipse(256, 172, 74 + k, 38 + k, 0, 0, 7); }; hole(8); g.fillStyle = C.slit; g.fill(); hole(0); g.fillStyle = c.skin; g.fill(); g.save(); hole(0); g.clip();
    g.fillStyle = C.browShade; g.fillRect(150, 128, 220, 20); for (const q of [-1, 1]) { const x = 256 + q * 36;
      g.fillStyle = grad(x, 172, 34, C.eyeShade, C.eyeShadeEnd); g.fillRect(x - 40, 132, 80, 80);
      g.fillStyle = C.eyeWhite; g.beginPath(); g.ellipse(x, 175, 13, 6.5, 0, 0, 7); g.fill(); g.fillStyle = c.eye; g.beginPath(); g.ellipse(x, 174, 5.6, 6.8, 0, 0, 7); g.fill(); g.fillStyle = C.pupil; g.beginPath(); g.ellipse(x, 174, 2.8, 4, 0, 0, 7); g.fill(); g.fillStyle = C.glint; g.fillRect(x + 1, 170, 2, 2.4);
      g.strokeStyle = C.lid; g.lineWidth = 6; g.beginPath(); g.moveTo(x - 15, 172); g.quadraticCurveTo(x, 164, x + 15, 172); g.stroke(); g.globalAlpha = .4; g.lineWidth = 3; g.beginPath(); g.moveTo(x - 13, 183); g.quadraticCurveTo(x, 191, x + 14, 182); g.stroke(); g.globalAlpha = 1; g.lineWidth = 13; g.strokeStyle = C.brow; g.beginPath(); g.moveTo(x - q * 18, 157); g.quadraticCurveTo(x + q * 6, 147, x + q * 25, 149); g.stroke(); }
    g.fillStyle = grad(256, 190, 16, C.bridge, C.bridgeEnd); g.fillRect(236, 160, 40, 50); g.restore(); });
  g.fillStyle = g.createPattern(share.grain, 'repeat'); g.fillRect(0, 0, N, N);
  const map = new T.CanvasTexture(e); map.colorSpace = T.SRGBColorSpace; map.anisotropy = 4;
  if (!share.bump) { const [b, q] = mk(); q.fillStyle = C.grey; q.fillRect(0, 0, N, N); cellClip(q, 0, 0, () => folds(q, C.black, C.white, .16)); cellClip(q, H, 0, () => webbing(q, C.bumpDark, C.bumpDeep, C.bumpLit)); q.fillStyle = q.createPattern(share.grain, 'repeat'); q.fillRect(0, 0, N, N); share.bump = new T.CanvasTexture(b); }
  return rimLight(new T.MeshPhongMaterial({ color: C.fighterTint, map, bumpMap: share.bump, bumpScale: 2.2, vertexColors: true, shininess: 14, specular: C.clothLit }), 1.5);
}
/* гладкие формы: [y, полуширина, полуглубина, сдвиг x, сдвиг z, тень] - сечения снизу вверх */
function grid(pos, raw, shade, rows, cols, idx) { const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('raw', new T.Float32BufferAttribute(raw, 2)); g.setAttribute('shade', new T.Float32BufferAttribute(shade, 1)); g.setIndex(idx); g.computeVertexNormals(); return g; }
function loft(rings, { n = 14, sq = 2, fold = 0 } = {}) {
  rings = rings[0][0] > rings[rings.length - 1][0] ? rings.slice().reverse() : rings; const pos = [], raw = [], shade = [], idx = [], w = n + 1, mean = rings.reduce((a, q) => a + q[1] + q[2], 0) / rings.length * PI;
  rings.forEach(([y, rx, rz, cx = 0, cz = 0, sh = 1], i) => { for (let j = 0; j <= n; j++) { const a = PI / 2 + (j / n - .5) * PI * 2, c = Math.cos(a), s = Math.sin(a), k = 1 + fold * Math.sin(y * 95 + 2 * Math.sin(a * 2 + i)) , p = v => Math.sign(v) * Math.abs(v) ** (2 / sq); pos.push(cx + p(c) * rx * k, y, cz + p(s) * rz * k); raw.push(j / n * mean, y); shade.push(sh); } });
  for (let i = 0; i < rings.length - 1; i++) for (let j = 0; j < n; j++) { const a = i * w + j; idx.push(a, a + w, a + 1, a + 1, a + w, a + w + 1); }
  const g = grid(pos, raw, shade, rings.length, w, idx), m = g.attributes.normal; for (let i = 0; i < rings.length; i++) { const a = i * w, b = a + n, v = V(m.getX(a) + m.getX(b), m.getY(a) + m.getY(b), m.getZ(a) + m.getZ(b)).normalize(); m.setXYZ(a, v.x, v.y, v.z); m.setXYZ(b, v.x, v.y, v.z); } return g;
}
/* купол шлема с толщиной и вырезом по краю */
function shell(rx, ry, rz, edge, n = 22, m = 7) { const pos = [], raw = [], shade = [], idx = [], w = n + 1; let rows = 0;
  const row = (t, k, sh) => { for (let j = 0; j <= n; j++) { const a = PI / 2 + (j / n - .5) * PI * 2, th = Math.acos(clamp(edge(a) / ry, -1, 1)) * t; pos.push(Math.cos(a) * Math.sin(th) * rx * k, Math.cos(th) * ry * (t === 1 ? 1 : k), Math.sin(a) * Math.sin(th) * rz * k); raw.push(j / n * .7, th * .12); shade.push(sh); } rows++; };
  for (let i = 0; i <= m; i++) row(i / m, 1 + (i === m ? .025 : 0), i === m ? .75 : 1); row(1, .9, .4); for (let i = 3; i >= 0; i--) row(i / 4, .9, .3);
  for (let i = 0; i < rows - 1; i++) for (let j = 0; j < n; j++) { const a = i * w + j; idx.push(a, a + 1, a + w, a + 1, a + w + 1, a + w); } return grid(pos, raw, shade, rows, w, idx); }
/* дуга-лента: ремни, очки, шарф. Углы от центра спереди */
function band(rx, rz, h, t, a0 = -PI, a1 = PI, n = 14, sag = 0) { const pos = [], raw = [], shade = [], idx = [];
  for (let i = 0; i <= n; i++) { const f = lerp(a0, a1, i / n), a = PI / 2 - f, y = sag * Math.cos(f); for (const [k, v] of [[t, .5], [0, .5], [0, -.5], [t, -.5]]) { pos.push(Math.cos(a) * (rx + k), y + v * h, Math.sin(a) * (rz + k)); raw.push(i / n * (a1 - a0) * rx, v * h); shade.push(1); } }
  for (let i = 0; i < n; i++) for (let j = 0; j < 4; j++) { const a = i * 4 + j, b = i * 4 + (j + 1) % 4; idx.push(a, a + 4, b, b, a + 4, b + 4); } const e = n * 4; idx.push(0, 1, 2, 0, 2, 3, e, e + 2, e + 1, e, e + 3, e + 2); return grid(pos, raw, shade, n + 1, 4, idx); }
function toCell(g, cell) { const [cu, cv, s] = CELL[cell], n = g.attributes.position.count, p = g.attributes.position, m = g.attributes.normal, q = g.attributes.raw, u = new Float32Array(n * 2), lo = [9, 9], hi = [-9, -9];
  for (let i = 0; i < n; i++) { let a, b; if (q) { a = q.getX(i); b = q.getY(i); } else { const x = Math.abs(m.getX(i)), y = Math.abs(m.getY(i)), z = Math.abs(m.getZ(i)); a = x > y && x > z ? p.getZ(i) : p.getX(i); b = y > x && y > z ? p.getZ(i) : p.getY(i); } u[i * 2] = a; u[i * 2 + 1] = b; lo[0] = Math.min(lo[0], a); hi[0] = Math.max(hi[0], a); lo[1] = Math.min(lo[1], b); hi[1] = Math.max(hi[1], b); }
  for (const k of [0, 1]) { const span = Math.max(1e-4, hi[k] - lo[k]), z = s ? Math.max(s, span) : span, off = s ? ((Math.abs(p.getX(0) * 37.7 + p.getY(1) * 91.3 + k * .37) * 7) % 1) * (1 - span / z) : 0; for (let i = 0; i < n; i++) u[i * 2 + k] = [cu, cv][k] + .5 * (.012 + .976 * ((u[i * 2 + k] - lo[k]) / z + off)); }
  g.setAttribute('uv', new T.BufferAttribute(u, 2)); if (!g.attributes.shade) g.setAttribute('shade', new T.BufferAttribute(new Float32Array(n).fill(1), 1)); return g; }
const pill = (r, l, x, y, z, rx = 0, ry = 0, rz = 0) => at(new T.CapsuleGeometry(r, l, 2, 6), x, y, z, rx, ry, rz);
function enemyGun() { const k = C.gunBody, d = C.gunDark, w = C.gunWood, p = [];                // выдуманный карабин
  const b = (w1, h, l, r, c, x, y, z, rx = 0) => p.push([at(box(w1, h, l, r), x, y, z, rx), c]), t = (r1, r2, l, c, y, z, n = 10) => p.push([at(cyl(r1, r2, l, n), 0, y, z, PI / 2), c]);
  b(.04, .05, .25, .01, k, 0, .018, .02); b(.036, .042, .2, .008, d, 0, -.018, 0); b(.024, .012, .36, .003, d, 0, .049, .09); for (let i = 0; i < 9; i++) b(.028, .006, .012, .001, k, 0, .057, -.05 + i * .036);
  b(.05, .052, .2, .016, w, 0, .012, .235); for (let i = 0; i < 4; i++) b(.053, .012, .026, .004, d, 0, .02, .17 + i * .042); t(.0095, .0095, .2, d, .016, .41); t(.016, .014, .06, k, .016, .52); t(.011, .011, .05, d, .036, .36); b(.008, .04, .012, .002, d, 0, .05, .45);
  for (let i = 0; i < 5; i++) b(.024, .046, .058 - i * .002, .006, i & 1 ? k : d, 0, -.052 - i * .036, .075 + i * i * .0045, -.12 * i); b(.034, .1, .042, .012, w, 0, -.082, -.082, .32); b(.008, .006, .07, .002, d, 0, -.056, -.025); b(.006, .022, .008, .002, d, 0, -.045, -.02);
  t(.013, .013, .15, d, .016, -.17); b(.03, .042, .13, .012, w, 0, .008, -.27); b(.032, .11, .03, .01, d, 0, -.018, -.345); b(.02, .02, .13, .006, d, 0, -.045, -.27, -.25);
  b(.034, .012, .07, .003, d, 0, .062, .02); t(.02, .02, .075, k, .085, .02, 12); p.push([at(cyl(.0165, .0165, .002, 12), 0, .085, .0585, PI / 2), C.gunLens]); b(.006, .008, .04, .002, C.gunBolt, .021, .02, .02); return weld(p); }
/* кисти в перчатках: на рукояти, на цевье и раскрытая */
function hands(put, c, which) { const G = c.glove, D = C.palm;
  if (which === 'grip') { put(box(.034, .075, .05, .014), 'plain', G, -.022, -.078, -.098, .3); put(box(.03, .05, .06, .014), 'plain', G, -.012, -.07, -.128); for (let i = 0; i < 3; i++) put(pill(.0098, .034, 0, 0, 0, 0, 0, PI / 2), 'plain', G, .004, -.066 - i * .021, -.05 - i * .007); put(pill(.009, .05, 0, 0, 0, PI / 2), 'plain', G, -.022, -.03, -.035); put(pill(.0105, .035, 0, 0, 0, PI / 2 - .3), 'plain', G, .023, -.035, -.085); }
  if (which === 'fore') { put(box(.052, .026, .085, .012), 'plain', G, .006, -.034, .155); put(box(.034, .03, .06, .012), 'plain', G, .024, -.05, .11, .5); for (let i = 0; i < 4; i++) put(pill(.0098, .034), 'plain', G, -.03, -.002, .126 + i * .021, 0, 0, -.12); put(pill(.011, .045, 0, 0, 0, PI / 2 - .3), 'plain', G, .034, .006, .15); put(box(.012, .02, .06, .004), 'plain', D, -.036, -.016, .157); }
  if (which === 'open') { put(box(.03, .085, .078, .013), 'plain', G, 0, -.045, 0); for (let i = 0; i < 4; i++) { put(pill(.0092, .034), 'plain', G, .004, -.105, -.029 + i * .0195, 0, 0, .15); put(pill(.0085, .026), 'plain', G, .015, -.142 + Math.abs(i - 1.5) * .004, -.029 + i * .0195, 0, 0, .5); } put(pill(.0105, .045), 'plain', G, .008, -.055, .05, .55); put(box(.012, .02, .07, .004), 'plain', D, -.014, -.078, 0); } }
function solve(a, b, l1, l2, pole) { const d = b.clone().sub(a), D = clamp(d.length(), .05, (l1 + l2) * .999); d.normalize(); const x = (l1 * l1 - l2 * l2 + D * D) / (2 * D), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)), p = pole.clone().addScaledVector(d, -pole.dot(d)).normalize(); return { mid: a.clone().addScaledVector(d, x).addScaledVector(p, h), end: a.clone().addScaledVector(d, D), p }; }
const _m = T && new T.Matrix4(), quat = (x, y, z) => new T.Quaternion().setFromEuler(new T.Euler(x, y, z));
function seg(o, a, b, fwd) { const y = a.clone().sub(b).normalize(), z = fwd.clone().addScaledVector(y, -fwd.dot(y)).normalize(), x = y.clone().cross(z); o.position.copy(a); o.quaternion.setFromRotationMatrix(_m.makeBasis(x, y, z)); }
class Fighter {
  constructor(c, share) {
    this.look = c; const mat = lookTextures(c, share), W = C.white, D = C.dark;
    const M = (fn, m = mat) => { const parts = []; fn((g, cell, col, ...tr) => { toCell(g, cell); if (tr.length) at(g, ...tr); parts.push([g, col]); }); const o = new T.Mesh(weld(parts), m); o.castShadow = o.receiveShadow = true; return o; };
    const hard = fn => { const parts = []; fn((g, col, ...tr) => { if (tr.length) at(g, ...tr); parts.push([g, col]); }); const list = parts.map(([g, col]) => { g.computeVertexNormals(); if (!g.attributes.uv) g.setAttribute('uv', new T.BufferAttribute(new Float32Array(g.attributes.position.count * 2), 2)); return [g, col]; }); const o = new T.Mesh(weld(list), share.steel); o.castShadow = o.receiveShadow = true; return o; };
    this.root = new T.Group(); this.root.scale.setScalar(1.1); this.tip = new T.Group(); this.root.add(this.tip); this.torso = new T.Group(); this.tip.add(this.torso);
    // таз, ремень, подсумки
    this.pelvis = M(put => { put(loft([[-.15, .03, .03, 0, 0, .5], [-.13, .1, .085, 0, -.005, .55], [-.07, .158, .115, 0, -.008, .75], [0, .165, .122, 0, -.008], [.07, .152, .112, 0, 0, .9], [.13, .148, .106, 0, 0, .8]], { n: 18, fold: .012 }), 'cloth', W);
      put(band(.152, .112, .045, .012, -PI, PI, 20), 'web', c.gear2, 0, .065, 0); put(box(.05, .04, .016, .006), 'plain', D, 0, .065, .126);
      put(box(.05, .1, .075, .014), 'web', c.gear, .172, .03, .045, 0, .25); put(box(.06, .12, .1, .02), 'web', c.gear, .165, .015, -.06, 0, -.35); put(box(.13, .11, .06, .022), 'web', c.gear, 0, .02, -.14); put(box(.045, .085, .06, .012), 'web', c.gear2, -.168, .035, .05, 0, -.25); }); this.tip.add(this.pelvis);
    // торс: рубашка, плитник, магазины, рация, лямки
    this.torso.add(M(put => {
      put(loft([[-.02, .146, .104, 0, 0, .7], [.08, .15, .108], [.2, .162, .116], [.32, .176, .122, 0, .002], [.41, .182, .116], [.47, .165, .1, 0, -.004], [.515, .115, .082, 0, -.008], [.545, .07, .07, 0, -.004, .7], [.56, .05, .055, 0, 0, .5]], { n: 20, fold: .01 }), 'cloth', W);
      put(loft([[.07, .15, .112, 0, 0, .55], [.075, .168, .13, 0, 0, .8], [.18, .176, .136], [.27, .184, .138], [.28, .17, .12, 0, 0, .6]], { n: 20, sq: 2.5 }), 'web', c.gear);            // камербанд
      put(loft([[.06, .1, .01, 0, .13, .6], [.066, .122, .026, 0, .132, .85], [.2, .128, .032, 0, .138], [.35, .126, .032, 0, .134], [.43, .098, .028, 0, .118], [.447, .085, .008, 0, .112, .7]], { n: 18, sq: 4.5 }), 'web', c.gear);
      put(loft([[.05, .1, .01, 0, -.12, .6], [.056, .125, .026, 0, -.124, .85], [.25, .132, .032, 0, -.128], [.42, .118, .03, 0, -.115], [.465, .09, .01, 0, -.1, .7]], { n: 18, sq: 4.5 }), 'web', c.gear);
      for (const s of [-1, 1]) { const pts = [[.39, .142], [.455, .118], [.505, .07], [.522, .01], [.505, -.05], [.455, -.1]]; for (let i = 0; i < 5; i++) { const [y, z] = pts[i], [y2, z2] = pts[i + 1], l = Math.hypot(y2 - y, z2 - z); put(box(.054, .02, l + .016, .008), 'web', c.gear2, s * .093, (y + y2) / 2, (z + z2) / 2, Math.atan2(y - y2, z2 - z), 0, s * -.12); } }
      for (let i = -1; i < 2; i++) { const x = i * .079; put(box(.074, .125, .04, .01), 'web', c.gear, x, .145, .183, .02); put(box(.056, .07, .024, .007), 'plain', C.magazine, x, .21, .183); put(box(.066, .028, .046, .006), 'web', c.gear2, x, .185, .184); put(box(.012, .05, .006, .002), 'plain', D, x, .205, .206); }
      put(box(.13, .066, .026, .008), 'web', c.gear, -.035, .315, .176); put(box(.074, .034, .006, .002), 'plain', c.tag, -.035, .372, .167, -.12); put(box(.05, .022, .006, .002), 'plain', c.gear2, .058, .374, .166, -.12);
      put(box(.05, .1, .036, .01), 'web', c.gear2, .125, .335, .152, 0, .4); put(box(.042, .07, .03, .008), 'plain', C.radio, .126, .4, .148, 0, .4); put(cyl(.0045, .003, .2, 6), 'plain', C.wire, .14, .52, .14, -.08, 0, -.06); put(pill(.006, .16, 0, 0, 0, 0, 0, .5), 'plain', C.wire, .09, .45, .14);
      put(cyl(.023, .023, .075, 10), 'plain', C.can, .165, .16, .115); put(cyl(.012, .016, .03, 8), 'plain', C.canTop, .165, .21, .115); put(box(.05, .085, .06, .012), 'web', c.gear, -.168, .15, .09, 0, -.5); put(loft([[.5, .125, .092, 0, -.006, .8], [.54, .088, .084, 0, -.004], [.575, .076, .078, 0, -.002], [.585, .066, .068, 0, -.002, .5]], { n: 18, fold: .015 }), 'cloth', W);
      if (c.pack) { put(loft([[.02, .1, .04, 0, -.2, .6], [.035, .128, .066, 0, -.205, .85], [.2, .135, .078, 0, -.21], [.38, .125, .066, 0, -.2], [.45, .1, .04, 0, -.185], [.465, .06, .01, 0, -.18, .8]], { n: 16, sq: 3.6 }), 'web', c.gear); put(box(.2, .14, .05, .02), 'web', c.gear2, 0, .12, -.285); put(box(.17, .08, .045, .018), 'web', c.gear2, 0, .3, -.275); for (const s of [-1, 1]) put(box(.018, .34, .012, .003), 'plain', c.gear2, s * .085, .24, -.29); put(cyl(.05, .05, .25, 10), 'cloth', W, 0, -.005, -.21, 0, 0, PI / 2); }
      else { put(box(.17, .27, .05, .02), 'web', c.gear2, 0, .25, -.17); put(box(.08, .05, .03, .01), 'web', c.gear, 0, .42, -.15); }
    }));
    // голова
    this.head = new T.Group(); this.torso.add(this.head);
    this.head.add(M(put => {
      put(loft([[-.03, .062, .066, 0, -.012, .5], [.03, .058, .064, 0, -.008, .55], [.048, .06, .078, 0, .01, .7], [.066, .064, .09, 0, .016, .9], [.095, .069, .096, 0, .013], [.125, .073, .099, 0, .009], [.145, .0745, .1, 0, .006], [.165, .076, .099, 0, .003], [.19, .077, .101, 0, .001], [.22, .071, .094, 0, -.003], [.25, .045, .06, 0, -.005], [.26, .004, .004, 0, -.005]], { n: 26 }), 'head', W);
      put(loft([[.104, .01, .006, 0, .1], [.116, .018, .015, 0, .101], [.13, .015, .013, 0, .1], [.152, .009, .006, 0, .097]], { n: 12 }), 'plain', c.mask);
      if (c.kind === 'scarf') { const cols = C.scarf; for (const [y, rx, rz, h, tilt, k] of [[-.005, .088, .092, .05, .08, 0], [.03, .083, .094, .05, -.1, 1], [.062, .078, .1, .046, .12, 2], [.095, .076, .1, .042, -.05, 0]]) put(band(rx, rz, h, .012, -PI, PI, 18), 'plain', cols[k], 0, y, .008, tilt * .8, 0, tilt); put(loft([[-.1, .01, .004, .035, .125], [-.075, .045, .012, .02, .13], [-.02, .078, .022, .006, .112], [.03, .06, .02, 0, .09]], { n: 14, fold: .06 }), 'plain', cols[1]); }
      else put(loft([[-.05, .092, .088, 0, -.004, .6], [-.025, .08, .08, 0, -.004, .8], [.005, .066, .07, 0, -.008, .7]], { n: 16, fold: .03 }), 'plain', c.mask);
      if (c.kind === 'mask') { put(loft([[.05, .02, .02, 0, .1, .7], [.06, .044, .038, 0, .095], [.095, .05, .05, 0, .092], [.13, .036, .04, 0, .094], [.15, .014, .02, 0, .1]], { n: 14 }), 'plain', C.gasMask); for (const s of [-1, 1]) { put(cyl(.032, .034, .026, 14), 'plain', C.filter, s * .055, .075, .125, PI / 2 - .3, 0, s * -.75); put(cyl(.026, .026, .03, 14), 'plain', C.filterCap, s * .058, .073, .129, PI / 2 - .3, 0, s * -.75); } put(cyl(.018, .02, .02, 12), 'plain', C.valve, 0, .08, .145, PI / 2 + .2); put(band(.077, .1, .014, .004, -PI, PI, 16), 'plain', C.maskStrap, 0, .115, .004); }
      for (const s of [-1, 1]) put(box(.004, .13, .014, .001), 'plain', c.gear2, s * .073, .13, .035, -.25);          // подбородочный ремень
    }));
    // шлем
    this.helmet = new T.Group(); this.head.add(this.helmet); const col = c.helmCamo ? W : c.helm;
    this.helmet.add(M(put => { put(shell(.108, .112, .134, a => { const f = Math.sin(a); return f > 0 ? lerp(-.022, .004, f ** .7) : lerp(-.022, -.062, (-f) ** .8); }), c.helmCamo ? 'cloth' : 'plain', col, 0, -.012, -.004);
      for (const s of [-1, 1]) { put(box(.012, .024, .12, .004), 'plain', D, s * .106, .012, -.012); put(loft([[-.075, .012, .022, s * .092, 0, .8], [-.068, .02, .034, s * .094], [-.035, .022, .038, s * .095], [-.004, .018, .03, s * .094], [.004, .008, .015, s * .092]], { n: 12, sq: 2.6 }), 'plain', c.gear2); put(box(.006, .035, .04, .002), 'plain', D, s * .118, -.036, 0); }
      put(box(.05, .045, .018, .005), 'plain', D, 0, .042, .125, -.32); put(box(.03, .022, .02, .004), 'plain', C.mount, 0, .045, .137, -.32); put(box(.09, .035, .03, .01), 'web', c.gear2, 0, .0, -.137, .12); put(box(.055, .04, .004, .001), 'plain', c.gear2, 0, .1, -.035, -1.35); put(box(.004, .03, .05, .001), 'plain', c.tag, -.1, .05, -.01, 0, 0, .45);
      put(pill(.004, .09, 0, 0, 0, PI / 2, .35), 'plain', C.wire, .083, -.075, .06); put(pill(.008, .012, 0, 0, 0, 0, 0, PI / 2), 'plain', C.boom, .055, -.09, .104);
      if (c.kind === 'goggles') put(band(.112, .137, .024, .004, .75, 2 * PI - .75, 18), 'web', c.gear2, 0, .03, -.004, .08);
      if (c.kind === 'scarf') for (let i = 0; i < 12; i++) { const a = i * 2.4, th = .5 + (i % 4) * .24; put(box(.034, .003, .013, .001), 'plain', c.camo[i % 4], Math.sin(th) * Math.cos(a) * .109, Math.cos(th) * .113 - .01, Math.sin(th) * Math.sin(a) * .135, th * Math.sin(a), 0, -th * Math.cos(a)); } }));
    if (c.kind === 'goggles') this.helmet.add(hard(put => { put(band(.084, .098, .062, .02, -.95, .95, 14), C.goggle, 0, .052, .034, -.3); put(band(.098, .112, .042, .008, -.82, .82, 14), C.lens, 0, .052, .034, -.3); }));
    if (c.kind === 'shield') this.helmet.add(hard(put => { put(band(.08, .098, .058, .012, -1.15, 1.15, 16), C.visor, 0, -.036, .004); put(band(.0885, .1065, .042, .006, -1.0, 1.0, 16), C.visorGlass, 0, -.036, .004); put(band(.104, .122, .012, .008, -1.5, 1.5, 16), C.visorRim, 0, .0, 0); }));
    // ноги
    const thigh = s => M(put => { put(loft([[.075, .03, .035, 0, 0, .6], [.05, .078, .082, 0, 0, .75], [-.02, .096, .102, s * .004, 0, .85], [-.14, .09, .096, s * .004, .006], [-.27, .076, .08, 0, .004], [-.37, .066, .069, 0, .002, .9], [-.44, .062, .064, 0, 0, .8], [-.49, .035, .035, 0, 0, .6]], { n: 14, fold: .022 }), 'cloth', W); put(box(.03, .15, .11, .012), 'cloth', C.clothTint[0], s * .088, -.24, 0, 0, 0, s * .06); put(box(.036, .045, .114, .01), 'cloth', C.clothTint[1], s * .089, -.175, 0, 0, 0, s * .06);
      if (s < 0) { put(box(.036, .17, .07, .012), 'plain', C.holster, -.112, -.12, .012); put(box(.03, .05, .06, .01), 'plain', C.pistol, -.114, -.02, .016, .25); put(band(.093, .098, .028, .005, -PI, PI, 14), 'web', c.gear2, 0, -.15, .004); } });
    const shin = () => M(put => { put(loft([[.05, .03, .035, 0, 0, .7], [.02, .06, .063, 0, 0, .85], [-.05, .063, .066, 0, -.004], [-.13, .066, .072, 0, -.01], [-.2, .063, .068, 0, -.006], [-.265, .068, .07, 0, 0, .95], [-.295, .058, .06, 0, 0, .6]], { n: 14, fold: .03 }), 'cloth', W);
      put(loft([[-.26, .05, .054, 0, -.002, .6], [-.33, .05, .056, 0, 0], [-.4, .043, .054, 0, .002], [-.45, .038, .05, 0, .004, .8]], { n: 14 }), 'plain', c.boot); for (let i = 0; i < 5; i++) put(box(.05, .006, .01, .002), 'plain', D, 0, -.315 - i * .025, .056, 0, 0, i & 1 ? .12 : -.12);
      put(loft([[-.075, .03, .012, 0, .058, .7], [-.055, .05, .024, 0, .06], [0, .057, .034, 0, .056], [.05, .05, .026, 0, .05], [.07, .028, .01, 0, .045, .8]], { n: 14, sq: 2.8 }), 'plain', c.gear2); for (const y of [-.05, .035]) put(band(.063, .066, .02, .005, .7, 2 * PI - .7, 12), 'web', c.gear2, 0, y, 0); });
    const foot = () => M(put => { const r = [[-.082, .02, .018, 0, .022], [-.072, .034, .038, 0, .014], [-.03, .039, .052, 0, 0], [.03, .041, .044, 0, .013], [.085, .046, .031, 0, .027], [.135, .045, .024, 0, .034], [.168, .032, .016, 0, .04], [.18, .008, .006, 0, .042]]; put(loft(r, { n: 14 }), 'plain', c.boot, 0, 0, 0, PI / 2);
      put(loft([[-.088, .024, .01, 0, .052, .8], [-.075, .037, .012, 0, .052], [0, .04, .012, 0, .053], [.09, .05, .012, 0, .053], [.15, .046, .012, 0, .052], [.182, .024, .01, 0, .05]], { n: 12, sq: 3.5 }), 'plain', C.sole, 0, 0, 0, PI / 2); for (let i = 0; i < 4; i++) put(box(.045, .005, .009, .002), 'plain', D, 0, .032 - i * .012, .035 + i * .018, .5); });
    // руки
    const upper = s => M(put => { put(loft([[.07, .02, .025, 0, 0, .8], [.055, .05, .055], [.01, .068, .072], [-.06, .064, .068, 0, .004], [-.15, .056, .062, 0, .006], [-.24, .05, .054, 0, 0, .9], [-.3, .047, .048, 0, 0, .75], [-.33, .02, .02, 0, 0, .6]], { n: 14, fold: .026 }), 'cloth', W); put(box(.008, .065, .055, .003), 'plain', c.tag, s * .064, -.075, .004); put(box(.02, .08, .065, .008), 'cloth', C.clothTint[2], s * .055, -.08, .004); });
    const fore = () => { const o = M(put => { put(loft([[.04, .02, .022, 0, 0, .7], [.015, .046, .048, 0, 0, .85], [-.05, .05, .053], [-.13, .046, .048], [-.2, .039, .042, 0, 0, .95], [-.235, .038, .041, 0, 0, .7]], { n: 12, fold: .03 }), 'cloth', W); put(loft([[-.205, .035, .037, 0, 0, .8], [-.225, .035, .038], [-.262, .029, .034], [-.28, .02, .024, 0, 0, .8]], { n: 12 }), 'plain', c.glove); put(loft([[-.045, .026, .01, 0, -.044, .8], [-.02, .04, .024, 0, -.038], [.02, .042, .026, 0, -.034], [.045, .024, .012, 0, -.026, .8]], { n: 10, sq: 2.6 }), 'plain', c.gear2); }); o.open = M(put => hands(put, c, 'open')); o.open.position.y = -ARM[1]; o.add(o.open); return o; };
    this.legs = [-1, 1].map(s => { const l = { s, a: thigh(s), b: shin(), f: foot() }; this.tip.add(l.a, l.b, l.f); return l; });
    this.arms = [-1, 1].map(s => { const l = { s, a: upper(s), b: fore() }; this.torso.add(l.a, l.b); return l; });
    this.gun = new T.Group(); const gm = new T.Mesh(share.gun || (share.gun = enemyGun()), share.steel); gm.castShadow = gm.receiveShadow = true; this.grips = [M(p => hands(p, c, 'grip')), M(p => hands(p, c, 'fore'))]; this.gun.add(gm, ...this.grips); this.torso.add(this.gun);
    this.reset();
  }
  reset() { this.p = { x: 0, z: 0, yaw: 0, crouch: 0, lean: 0, run: 0, phase: 0, aim: 1, flinch: 0, clutch: 0, fall: 0, fling: 0, side: 0, duck: 0 }; this.home(this.helmet, this.head, V(0, .2, 0)); this.home(this.gun, this.torso, V()); this.gunOff = false; this.root.visible = false; }
  home(o, parent, pos) { parent.add(o); o.position.copy(pos); o.rotation.set(0, 0, 0); o.scale.set(1, 1, 1); o.visible = true; }
  pose(t) {
    const p = this.p, me = this.root.id, br = Math.sin(t * 2.1 + me) * .012, bob = Math.abs(Math.sin(p.phase)) * .05 * p.run, shift = Math.sin(t * .8 + me) * .012 * (1 - p.run) * (1 - p.fall);
    const a = p.aim * (1 - p.clutch), blade = .5 * a * (1 - p.fling);                                   // стойка вполоборота, приклад у плеча
    this.root.position.set(p.x, 0, p.z); this.root.rotation.y = p.yaw;
    this.tip.rotation.set(-p.fall * 1.5, 0, p.fall * p.side * .35); this.tip.position.y = p.fall * .15;
    const hipY = .952 - p.crouch * .4 - p.duck * .14 + bob - .012 * a - p.fling * .13 * (1 - p.fall), hip = V(p.lean * .1 + shift, hipY, -p.crouch * .06);
    this.pelvis.position.copy(hip); this.pelvis.rotation.set(p.crouch * .2, p.run * Math.sin(p.phase) * .2 - blade * .55, -p.lean * .1);
    this.torso.position.set(hip.x, hip.y + .07, hip.z);
    this.torso.rotation.set(.13 * (1 - p.fling) + br + p.run * .26 + p.crouch * .3 + p.duck * .3 - p.flinch * .5 + p.clutch * .32, -blade + p.flinch * .5 * (p.side || 1) - p.run * Math.sin(p.phase) * .18, -p.lean * .3 + p.clutch * .26);
    const inv = this.torso.quaternion.clone().invert(), firm = a * (1 - p.flinch * .8);
    this.head.position.set(-.012 * a, .528 - .01 * a, .014 + .014 * a);
    this.head.quaternion.copy(quat(-.05, 0, 0)).slerp(inv.clone().multiply(quat(.05 + p.clutch * .3, 0, .13 * a)), .92 * (1 - p.fling)).multiply(quat(-p.flinch * .35 + p.duck * .2, p.fling * p.side * .4, -p.flinch * .2));
    // ноги
    for (const l of this.legs) { const ph = p.phase + (l.s > 0 ? PI : 0), st = 1 - p.run, spread = .125 + p.crouch * .06, lie = p.fall;
      const f = V(l.s * spread * lerp(1, .65, p.run), .07 + Math.max(0, Math.cos(ph)) * .24 * p.run, st * (l.s > 0 ? .16 : -.17) + Math.sin(ph) * .42 * p.run);
      if (p.fling) { f.z += p.fling * (l.s > 0 ? .1 : .16); f.x += l.s * p.fling * .07; f.y += p.fling * (l.s > 0 ? .05 : .12) * lie; f.z = lerp(f.z, l.s > 0 ? -.03 : .0, smooth(lie * 1.4 - .4)); }
      const h = V(hip.x + l.s * .09, hip.y - .06, hip.z), k = solve(h, f, LEG[0], LEG[1], V(l.s * (.1 + p.crouch * .3 + lie * .7), 0, 1)); seg(l.a, h, k.mid, k.p); seg(l.b, k.mid, k.end, k.p); l.f.position.copy(k.end).y -= .01; l.f.rotation.set(p.run * Math.max(0, -Math.sin(ph)) * .8 + lie * .5, l.s * (.18 + lie * .6) - (l.s < 0 ? blade * .5 : 0), 0); }
    // карабин: приклад упирается в правое плечо, ствол смотрит прямо
    if (!this.gunOff) { this.gun.quaternion.copy(quat(.55 + p.clutch * .4, .75, .2)).slerp(inv.multiply(quat(br * .5, 0, 0)), firm); const dir = V(0, 0, 1).applyQuaternion(this.gun.quaternion); this.gun.position.set(-.02, .23 - p.clutch * .07, .27).lerp(V(-.155, .492, .05).addScaledVector(dir, .35), a); }
    this.gun.updateMatrix(); const free = this.gunOff || p.clutch > .25; this.grips[0].visible = !this.gunOff; this.grips[1].visible = !free;
    for (const l of this.arms) { const sh = V(l.s * .2, .462, -.004), held = !this.gunOff && (l.s < 0 || !free); let h;
      if (this.gunOff) h = V(l.s * lerp(.36, lerp(.58, .5, p.fall), p.fling), lerp(.2, lerp(.6, .3, p.fall), p.fling), lerp(.25, lerp(.12, -.06, p.fall), p.fling)); else h = (l.s < 0 ? V(-.012, -.08, -.155) : V(.028, -.062, .085)).applyMatrix4(this.gun.matrix);
      if (l.s > 0 && p.clutch) h.lerp(V(.13, .13, .235), p.clutch);
      const k = solve(sh, h, ARM[0], ARM[1], V(l.s * .75, -1, -.3)); seg(l.a, sh, k.mid, V(l.s * .2, 0, 1)); seg(l.b, k.mid, k.end, l.s > 0 && p.clutch ? V(1, 0, .2) : k.p.clone().negate()); l.b.open.visible = !held; }
  }
  world(part) { this.root.updateWorldMatrix(true, true); return part === 'head' ? this.head.localToWorld(V(0, .17, .05)) : this.torso.localToWorld(V(.04, .28, .15)); }
}

/* ---------- винтовка и руки от первого лица ---------- */
function viewModel(mat, metal) {
  const g = new T.Group(), M = (p, m) => { const o = new T.Mesh(weld(p), m); o.frustumCulled = false; g.add(o); return o; }, A = C.rifle, B = C.rifleLit, K = C.rifleDark, S = C.stock;
  const body = [[at(box(.05, .062, .27, .01), 0, 0, 0), A], [at(box(.044, .03, .25, .008), 0, .042, -.005), B], [at(box(.056, .056, .25, .012), 0, .012, -.25), S], [at(box(.022, .012, .48), 0, .062, -.13), K], [at(cyl(.011, .011, .2, 8), 0, .014, -.46, PI / 2), K], [at(cyl(.018, .018, .075, 8), 0, .014, -.565, PI / 2), A], [at(box(.012, .05, .02, .003), 0, .075, -.36), K]];
  for (let i = 0; i < 7; i++) { body.push([at(box(.026, .01, .012), 0, .07, -.02 - i * .05), A]); if (i < 4) body.push([at(box(.06, .012, .034, .003), 0, .012, -.165 - i * .053), C.stockLine]); }
  body.push([at(box(.03, .15, .062, .008), 0, -.1, -.075, .2), K], [at(box(.032, .05, .064, .008), 0, -.185, -.055, .34), B], [at(box(.034, .1, .046, .01), 0, -.075, .075, -.32), K], [at(box(.012, .012, .07), 0, -.045, .02), K], [at(box(.03, .036, .14, .008), 0, .004, .2), K], [at(box(.04, .1, .05, .012), 0, -.016, .28), S]);
  // коллиматор
  body.push([at(box(.036, .014, .06, .004), 0, .076, -.02), K]); for (const s of [-1, 1]) body.push([at(box(.006, .044, .034, .002), s * .021, .104, -.03), K]); body.push([at(box(.048, .007, .034, .002), 0, .128, -.03), K], [at(box(.05, .014, .02), .002, .03, .05), C.rifleTag]);
  const gun = M(body, metal);
  const G = C.gloveMe, D = C.gloveDark, SL = C.sleeve, hands = [];
  const arm = (a, b, r1, r2, col) => { const p = V(...a), q = V(...b), g = cyl(r1, r2, p.distanceTo(q), 9); g.applyMatrix4(new T.Matrix4().compose(p.clone().lerp(q, .5), new T.Quaternion().setFromUnitVectors(V(0, 1, 0), p.clone().sub(q).normalize()), V(1, 1, 1))); hands.push([g, col]); };
  const finger = (x, y, z, rx, ry, rz, l = .05) => hands.push([at(new T.CapsuleGeometry(.0115, l, 2, 6), x, y, z, rx, ry, rz), G]);
  // левая рука держит цевьё
  hands.push([at(box(.05, .036, .1, .014), -.012, -.034, -.25, 0, .1, -.15), G], [at(box(.052, .012, .05, .005), -.014, -.052, -.25, 0, .1, -.15), D]);
  for (let i = 0; i < 4; i++) finger(.034, -.008, -.215 - i * .025, 0, 0, .25, .034); finger(-.038, .012, -.235, .5, 0, .1, .04);
  arm([-.022, -.045, -.235], [-.05, -.093, -.18], .027, .031, D); arm([-.045, -.085, -.19], [-.2, -.36, .12], .032, .05, SL); arm([-.043, -.081, -.194], [-.053, -.099, -.174], .037, .038, C.cuff);
  // правая рука на рукояти
  hands.push([at(box(.05, .08, .05, .016), .004, -.07, .088, -.3), G], [at(box(.03, .05, .012, .004), .02, -.05, .115, -.3), D]); for (let i = 0; i < 3; i++) finger(-.008, -.062 - i * .022, .046 + i * .007, 0, 0, PI / 2, .03); finger(.026, -.04, .02, PI / 2, 0, 0, .04); finger(-.026, -.03, .06, 1.2, 0, 0, .03);
  arm([.006, -.085, .1], [.03, -.125, .15], .027, .031, D); arm([.027, -.12, .143], [.17, -.36, .46], .033, .052, SL); arm([.026, -.118, .14], [.036, -.135, .162], .038, .039, C.cuff);
  M(hands, mat); return { group: g, gun, muzzle: V(0, .014, -.62), port: V(.03, .03, .02) };
}

/* ---------- сама сцена ---------- */
function create(canvas, opt = {}) {
  if (!T) return null;
  let R; try { R = new T.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' }); } catch { return null; }
  const on = opt.on || (() => {}), reduced = !!opt.reduced, hud = opt.hud || document.createElement('div'), say = opt.say || (k => k === 'bots' ? ['bot 1', 'bot 2', 'bot 3', 'bot 4', 'bot 5'] : k);
  R.shadowMap.enabled = true; R.shadowMap.type = T.PCFShadowMap;
  const scene = new T.Scene(); scene.fog = new T.Fog(C.fog, 13, 50);
  const cam = new T.PerspectiveCamera(50, 1, .05, 90), EYE = V(0, 1.6, 4.7); cam.rotation.order = 'YXZ'; scene.add(cam);
  const hemi = new T.HemisphereLight(C.hemiSky, C.hemiGround, 5.2), sun = new T.DirectionalLight(C.sun, 5); sun.position.set(2.6, 8, -19); sun.target.position.set(0, 0, -2); sun.castShadow = true;  // низкое солнце за аркой: свет ложится полосой к игроку
  Object.assign(sun.shadow.camera, { left: -8, right: 8, top: 8, bottom: -7, near: 1, far: 40 }); sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -.0006; sun.shadow.normalBias = .025; scene.add(hemi, sun, sun.target);
  const yard = buildYard(scene, textures());
  const cloth = new T.MeshLambertMaterial({ color: C.handsTint, vertexColors: true, flatShading: true }), metal = new T.MeshPhongMaterial({ vertexColors: true, flatShading: true, shininess: 55, specular: C.metalLit });
  const vMetal = new T.MeshPhongMaterial({ vertexColors: true, flatShading: true, shininess: 70, specular: C.gunLit }), gold = new T.MeshPhongMaterial({ color: C.gold, flatShading: true, shininess: 40, specular: C.goldLit, emissive: C.goldGlow });
  const share = { steel: rimLight(new T.MeshPhongMaterial({ vertexColors: true, shininess: 30, specular: C.steelLit }), 1.1) }, squad = LOOKS.map(l => { const f = new Fighter(l, share); scene.add(f.root); return f; });
  const vm = viewModel(cloth, vMetal); cam.add(vm.group);
  const flash = new T.Sprite(new T.SpriteMaterial({ map: flashTex(), blending: T.AdditiveBlending, transparent: true, depthWrite: false })); flash.visible = false; vm.group.add(flash); flash.position.copy(vm.muzzle);
  const flash2 = new T.Sprite(flash.material.clone()); flash2.visible = false; scene.add(flash2);
  const lamp = new T.PointLight(C.flashLight, 0, 26, 1.1), lamp2 = new T.PointLight(C.flashLight, 0, 26, 1.1); cam.add(lamp); lamp.position.set(.1, .1, -1.1); scene.add(lamp2);

  /* частицы: дым и пыль (спрайты), искры (маленькие вытянутые кубики) */
  const dustMap = glowTex([[0, C.puff[0]], [.5, C.puff[1]], [1, C.none]]), pool = [];
  for (let i = 0; i < 56; i++) { const s = new T.Sprite(new T.SpriteMaterial({ map: dustMap, transparent: true, depthWrite: false, opacity: 0 })); s.visible = false; scene.add(s); pool.push({ o: s, life: 0 }); }
  const sparkM = new T.MeshBasicMaterial({ color: C.spark, toneMapped: false }), sparks = [], sg = box(.012, .012, .09); for (let i = 0; i < 40; i++) { const o = new T.Mesh(sg, sparkM); o.visible = false; scene.add(o); sparks.push({ o, life: 0, v: V() }); }
  let di = 0, si = 0;
  const puff = (pos, n, { col = C.dust, size = .25, grow = 1, up = .5, spread = .6, life = .8, a = .6, dir } = {}) => { for (let i = 0; i < n; i++) { const q = pool[di++ % pool.length]; q.o.visible = true; q.o.position.copy(pos).add(V(rnd(-.05, .05), rnd(-.05, .05), rnd(-.05, .05))); q.v = V(rnd(-spread, spread), rnd(0, up), rnd(-spread, spread)); if (dir) q.v.addScaledVector(dir, rnd(.3, 1)); q.o.material.color.set(col); q.size = size * rnd(.7, 1.3); q.grow = grow; q.life = q.max = life * rnd(.7, 1.2); q.a = a; } };
  const spark = (pos, n, dir, sp = 3.2) => { for (let i = 0; i < n; i++) { const q = sparks[si++ % sparks.length]; q.o.visible = true; q.o.position.copy(pos); q.v.set(rnd(-1, 1), rnd(-.3, 1.2), rnd(-1, 1)).addScaledVector(dir, 1.2).multiplyScalar(sp * rnd(.4, 1)); q.life = q.max = rnd(.18, .45); } };
  /* простая физика: гильзы, шлемы, упавшее оружие */
  const bodies = [], shellGeo = weld([[cyl(.0042, .0042, .017, 6), C.brass], [at(cyl(.0048, .0048, .003, 6), 0, -.009), C.brassRim]]), shells = Array.from({ length: 10 }, () => { const m = new T.Mesh(shellGeo, metal); m.visible = false; scene.add(m); return m; }); let sh = 0;
  const throwBody = (o, v, w, r, bounce, life, onHit) => { const i = bodies.findIndex(b => b.o === o); if (i >= 0) bodies.splice(i, 1); bodies.push({ o, v, w, r, bounce, life, onHit, n: 0 }); };
  const holes = Array.from({ length: 6 }, () => { const m = new T.Mesh(new T.CircleGeometry(.075, 9), new T.MeshBasicMaterial({ color: C.hole, transparent: true, opacity: .85 })); m.visible = false; scene.add(m); return m; }); let hi = 0;
  const tracers = Array.from({ length: 5 }, () => { const m = new T.Mesh(box(.012, .012, 1), new T.MeshBasicMaterial({ color: C.tracer, transparent: true, opacity: 0, blending: T.AdditiveBlending, depthWrite: false, toneMapped: false })); m.visible = false; scene.add(m); return { m, life: 0 }; }); let ti = 0;
  const tracer = (a, b) => { const q = tracers[ti++ % 5]; q.m.visible = true; q.m.position.copy(a).lerp(b, .5); q.m.scale.z = a.distanceTo(b); q.m.lookAt(b); q.life = 1; };

  /* накладки поверх сцены */
  const el = (cls, txt) => { const e = document.createElement('div'); e.className = cls; if (txt != null) e.textContent = txt; hud.appendChild(e); return e; };
  const tag = el('s-name'), feed = el('s-feed'), big = el('s-big'), vign = el('s-vign'), cross = el('s-cross'); for (let i = 0; i < 4; i++) cross.appendChild(document.createElement('i'));
  const SKULL = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3c-5 0-8 3.4-8 7.6V15h3l1 3h8l1-3h3v-4.400C20 6.400 17 3 12 3z"/><path class="c" d="M12 6v8M8 10h8" /></svg>';
  function kill(name, bot, head, kind = 'head') { const r = document.createElement('div'); r.className = 's-kill ' + kind; const a = document.createElement('b'), v = document.createElement('span'), g = document.createElement('i'); a.textContent = name; v.textContent = bot; g.className = 's-gun' + (head ? ' hs' : ''); if (head) g.innerHTML = SKULL; r.append(a, g, v); feed.appendChild(r); while (feed.children.length > 5) feed.firstChild.remove(); setTimeout(() => r.classList.add('old'), 3600); setTimeout(() => r.remove(), 4200); }
  const labels = []; const label = (pos, txt, cls = '') => { const e = el('s-dmg ' + cls, txt); labels.push({ e, pos: pos.clone(), t: 0 }); };
  const banner = (txt, cls = '') => { big.className = 's-big ' + cls; big.textContent = txt; void big.offsetWidth; big.classList.add('on'); };

  /* состояние */
  let W = 1, H = 1, view = { x: 0, y: 0, w: 1, h: 1 }, aspect = 1, clock = 0, slow = 1, dead = false, dbl = false, low = 0;
  const S = { door: 0, doorTo: 0, burst: 0, yaw: 0, pitch: 0, tyaw: 0, tpitch: -.02, hold: false, kick: 0, kickV: 0, shake: 0, roll: 0, drop: 0, flash: 0, flash2: 0, draw: 1, tilt: 0, dolly: 0 };
  let haze = null;                                                       // дым режима «Кто в дыму?»: {q: густота 1..0, to, shade, o: спрайты}
  let tweens = [], cues = [], act = null, round = null, enemy = squad[0], botN = 0;
  const tween = (dur, fn, ease = smooth, delay = 0) => tweens.push({ dur, fn, ease, t: -delay }), cue = (t, fn) => cues.push({ t, fn });
  const nextBot = () => { const b = say('bots'); return b[botN++ % b.length]; };
  const face = f => Math.atan2(EYE.x - f.p.x, EYE.z - f.p.z);
  const look = (pt, k = 1) => { const d = pt.clone().sub(EYE); S.tyaw = Math.atan2(-d.x, -d.z) * k; S.tpitch = Math.atan2(d.y, Math.hypot(d.x, d.z)) * k; };
  const eyeRest = () => { S.hold = false; S.tpitch = -.02; S.tyaw = 0; };

  function shoot(target, hitWall) {
    S.kickV += 5.2; S.flash = 1; flash.material.rotation = rnd(0, 6.3); on('shot');
    cam.updateMatrixWorld(true); const m = vm.group.localToWorld(vm.muzzle.clone()), port = vm.group.localToWorld(vm.port.clone()); tracer(m, target); puff(m, 2, { col: C.smoke, size: .05, grow: 2.2, spread: .15, up: .25, life: .5, a: .35 });
    const s = shells[sh++ % 10], q = cam.quaternion; s.visible = true; s.position.copy(port); throwBody(s, V(rnd(1.1, 1.7), rnd(1.3, 1.9), rnd(-.2, .35)).applyQuaternion(q), V(rnd(-20, 20), rnd(-20, 20), rnd(-20, 20)), .01, .42, 2.5, n => n < 2 && on('shell'));
    if (hitWall) { const dir = V(0, .1, 1); target = target.clone(); target.z += .25; puff(target, 9, { col: C.grit, size: .62, grow: 1.7, spread: .9, up: .9, life: .9, a: .9, dir }); puff(target, 10, { col: C.chips, size: .5, grow: 1.9, spread: .8, up: 1, life: .95, a: .95, dir }); spark(target, 22, dir, 4.5); const h = holes[hi++ % 6]; h.visible = true; h.position.copy(target).z -= .238; h.scale.set(rnd(.8, 1.3), rnd(.8, 1.3), 1); on('wall'); }
  }
  const impact = (f, part, n = 5) => { const w = f.world(part), d = EYE.clone().sub(w).normalize(); puff(w, n, { size: .12, grow: 1.7, spread: .5, up: .5, life: .55, a: .7, col: C.cloud, dir: d.clone().multiplyScalar(-1) }); return { w, d }; };

  /* укрытия: слева ящики, справа мешки. Боец прячется за ними и выглядывает к центру */
  const COVER = [{ x: -1.7, z: -1.6, out: .78 }, { x: 1.85, z: -1.55, out: -.72 }];
  const CYCLE = 5.4;
  function behave(t) {                                                   // поза бойца в раунде зависит только от времени
    const p = enemy.p, k = Math.floor(t / CYCLE), u = t - k * CYCLE, a = COVER[k & 1], b = COVER[1 - (k & 1)], yawTo = Math.atan2(b.x - a.x, b.z - a.z); p.flinch = p.clutch = p.fall = p.fling = 0;
    const up = smooth(u / .45) * (1 - smooth((u - 3.1) / .35)), sway = Math.sin(t * 1.7) * .06; let x = a.x + a.out * up, z = a.z, yaw = 0; p.crouch = 1 - up; p.lean = -Math.sign(a.out) * .5 * up * (1 - smooth((u - 1.2) / .5)) + sway * up; p.run = 0; p.aim = 1;
    enemy.root.position.set(x, 0, z); p.x = x; p.z = z; yaw = face(enemy);
    if (u > 3.6) { const r = (u - 3.6) / (CYCLE - 3.75), q = clamp(r), e = smooth(q) * .35 + q * .65; p.x = lerp(a.x, b.x, e); p.z = lerp(a.z, b.z, e) - Math.sin(q * PI) * .25; p.run = clamp(Math.min(q, 1 - q) * 7); p.phase = e * 11; p.crouch = lerp(.35, 1, Math.max(1 - q * 6, (q - .85) / .15, 0)); p.aim = .1; const w = clamp(Math.min(q, 1 - q) * 6); yaw = lerp(face(enemy), yawTo, w); }
    p.yaw = yaw; p.duck = Math.max(0, p.duck - .04);
  }

  const clearActs = () => { tweens = []; cues = []; slow = 1; labels.splice(0).forEach(l => l.e.remove()); };
  /* дым вокруг бойца в арке. Спрайты создаются при первом входе в режим */
  const clouds = [];
  function makeClouds() { if (clouds.length) return; const m = glowTex([[0, C.puff[0]], [.45, C.puff[1]], [1, C.none]]); let s = 11; const r = (a, b) => a + (b - a) * ((s = s * 16807 % 2147483647) / 2147483647);
    for (let i = 0; i < 60; i++) { const front = i % 3 > 0, o = new T.Sprite(new T.SpriteMaterial({ map: m, color: C.haze[i % C.haze.length], transparent: true, depthWrite: false, opacity: 0 })); o.visible = false; scene.add(o);
      clouds.push({ o, x: r(-1.9, 1.9), y: r(-.1, 2.9), z: front ? HZ + r(.45, 1.5) : HZ - r(.3, .9), size: r(1.5, 2.9), w: r(.15, .4), ph: r(0, 6.3), a: front ? r(.34, .5) : r(.6, .85), front }); } }
  const HZ = -3.7;
  const dim = k => enemy.root.traverse(o => { const m = o.material; if (!m) return; m.userData.base ||= m.color.clone(); m.color.copy(m.userData.base).multiplyScalar(1 - k); });
  function clearHaze() { if (!haze) return; dim(0); haze = null; clouds.forEach(c => c.o.visible = false); tag.className = 's-name'; tag.textContent = ''; }
  /* q: густота дыма от 1 до 0. Первый вызов ставит бойца в арку, следующие плавно меняют густоту */
  function smoke(q, o = {}) {
    if (!haze) { if (act) skip(); restore(); round = null; makeClouds(); enemy = squad[(o.look ?? 0) % squad.length]; enemy.reset(); enemy.root.visible = true; Object.assign(enemy.p, { x: 0, z: HZ, aim: .35, crouch: 0, lean: 0 }); enemy.p.yaw = face(enemy); S.doorTo = 1; S.draw = 0; haze = { q, to: q, shade: 1, on: true }; dim(.93); clouds.forEach(c => c.o.visible = true); cross.style.opacity = 0; return; }
    haze.to = q; if (reduced) haze.q = q; else { puff(V(rnd(-.8, .8), rnd(.6, 1.8), HZ + 1), 10, { col: C.haze[0], size: .8, grow: 1.6, spread: 1.6, up: .7, life: 1.1, a: .35 }); on('smoke'); }
  }
  const showName = o => { tag.textContent = o.name; tag.className = 's-name on' + (o.win ? ' win' : ''); };
  const lift = o => { if (!haze) return; haze.q = haze.to = 0; haze.shade = 0; dim(0); showName(o); };

  function restore() { clearHaze(); clearActs(); feed.textContent = ''; S.roll = S.drop = 0; S.burst = 0; vign.className = 's-vign'; big.className = 's-big'; cross.style.opacity = ''; eyeRest(); squad.forEach(f => { f.reset(); f.pose(clock); }); }
  function startRound(o = {}) { if (act) skip(); restore(); enemy = squad[(o.look ?? Math.floor(Math.random() * 3)) % squad.length]; enemy.reset(); enemy.root.visible = true; round = { t: 0 }; S.door = 0; S.doorTo = 1; S.draw = 1; if (!reduced) tween(.45, t => S.draw = 1 - t, out); else S.draw = 0; on('doors'); behave(0); }
  /* сколько осталось: 1 - начало, 0 - конец. По этой доле закрываются двери */
  function setTime(frac, sec) { S.doorTo = clamp(.06 + .94 * frac); low = sec != null && sec <= 5 && sec > 0 ? 1 : 0; }

  const ends = {
    hit(o) { const f = enemy, side = f.p.x > 0 ? 1 : -1; expose(f); S.hold = true; tween(.2, () => look(f.world('body')), out);
      cue(.24, () => { const { w, d } = impact(f, 'body', 7); shoot(w); f.p.side = side; spark(w, 5, d, 2); label(f.world('head').add(V(0, .3, 0)), '-27', dbl ? 'x2' : ''); on('hit'); tween(.1, t => f.p.flinch = t, out); tween(.42, t => f.p.flinch = 1 - t, smooth, .12); tween(.25, t => f.p.clutch = t, smooth, .2); });
      const to = COVER[f.p.x > 0 ? 1 : 0], far = V(to.x + (f.p.x > 0 ? 1.7 : -1.6), 0, -2.6), x0 = { v: null };
      tween(.95, (t, r) => { if (!x0.v) x0.v = { x: f.p.x, z: f.p.z, yaw: f.p.yaw }; const a = x0.v; f.p.x = lerp(a.x, far.x, t); f.p.z = lerp(a.z, far.z, t); f.p.run = clamp(Math.min(r * 6, (1 - r) * 5)); f.p.phase = t * 13; f.p.aim = 1 - clamp(r * 4); f.p.crouch = Math.max(.15 * f.p.run, smooth((r - .72) / .28)); f.p.yaw = lerp(a.yaw, Math.atan2(far.x - a.x, far.z - a.z), clamp(r * 5)); }, t => t * t * (1.6 - .6 * t), .62);
      cue(.95, eyeRest); return 1.75; },
    head(o) { const f = enemy; expose(f); S.hold = true; tween(.2, () => look(f.world('head')), out);
      cue(.26, () => { const { w, d } = impact(f, 'head', 4); shoot(w); if (!reduced) { slow = .24; cue2(.62, () => slow = 1); } dropOne(f, w, d, 1); on('head'); kill(o.name || say('you'), nextBot(), true); });
      return reduced ? 1.5 : 1.42; },
    ace(o) { const spots = [[-2.35, -2.5], [-.95, -1.15], [.05, -2.7], [.95, -1.05], [2.3, -2.5]], order = squad.filter(f => f !== enemy); order.splice(2, 0, enemy); S.burst = 1; on('doors');
      order.forEach((f, i) => { const s = spots[i], from = f === enemy && f.root.visible ? { x: f.p.x, z: f.p.z } : { x: (i - 2) * .3, z: -5.6 - Math.abs(i - 2) * .35 }; if (f !== enemy) f.reset(); f.root.visible = true; Object.assign(f.p, { x: from.x, z: from.z, crouch: .1, clutch: 0, flinch: 0 });
        tween(.62 + i * .04, (t, r) => { f.p.x = lerp(from.x, s[0], t); f.p.z = lerp(from.z, s[1], t); f.p.run = clamp((1 - r) * 5); f.p.phase = t * 9 + i; f.p.aim = smooth((r - .55) / .4); f.p.lean = 0; f.p.yaw = lerp(Math.atan2(s[0] - from.x, s[1] - from.z), face(f), smooth((r - .5) / .4)); }, t => t * (1.7 - .7 * t));
        const at_ = .74 + i * .265; tween(.15, () => { S.hold = true; look(f.world('head')); }, out, at_ - .16);
        cue(at_, () => { look(f.world('head')); const { w, d } = impact(f, 'head', 4); shoot(w); dropOne(f, w, d, i & 1 ? 1 : -1); on('ace-shot', i); kill(o.name || say('you'), nextBot(), true, 'ace'); }); });
      cue(1.98, () => { eyeRest(); banner(say('tier3').toUpperCase(), dbl ? 'gold' : ''); on('ace'); for (let i = 0; i < 12; i++) spark(V(rnd(-2, 2), rnd(1, 2.6), -2.5), 3, V(0, 1, 0), 3); }); return 2.95; },
    timeout() { const f = enemy; expose(f, .2); S.hold = false; look(f.world('head'), aspect < 1 ? 1 : .55);
      cue(.3, () => { f.root.updateWorldMatrix(true, true); const m = f.gun.localToWorld(V(0, .02, .58)); flash2.position.copy(m); lamp2.position.copy(m).z += .3; flash2.visible = true; S.flash2 = 1; tracer(m, V(.25, 1.45, 4.4)); puff(m, 3, { size: .08, grow: 2, spread: .2, col: C.smoke, a: .5 }); f.p.flinch = .22; tween(.2, t => f.p.flinch = .22 * (1 - t)); on('enemy-shot'); vign.className = 's-vign hurt'; if (!reduced) S.shake = 1; });
      cue(.42, () => { cross.style.opacity = 0; if (!reduced) tween(.75, t => { S.roll = t * 1.12; S.drop = t * 1.22; S.draw = t * .9; }, inn); }); return 1.75; },
    /* дым рассеивается, над бойцом ник. Угадан: ещё выстрел в стену рядом и золотая вспышка */
    unveil(o) { if (!haze) smoke(.3); haze.to = 0; on('smoke'); tween(.8, t => { haze.shade = 1 - t; dim(.93 * (1 - t)); }, smooth, .15); tween(.7, t => { enemy.p.aim = .35 * (1 - t); }, smooth, .3); act.fin = o; cue(.8, () => showName(o));
      if (!o.win) return 1.5; const wall = V(1.95, 2.75, ARCH.z + .02); cue(.95, () => { S.hold = true; look(wall, .5); }); cue(1.12, () => { shoot(wall, true); on('ace'); for (let i = 0; i < 10; i++) spark(V(rnd(-1.4, 1.4), rnd(1, 2.8), HZ), 3, V(0, 1, 0), 3); }); cue(1.45, eyeRest); return 2.2; },
    miss() { const sd = enemy.p.x > 0 ? 1 : -1, wall = V(sd * rnd(2.1, 2.7), rnd(2.35, 2.7), ARCH.z + .02); S.hold = true; tween(.09, () => look(wall), out); cue(.1, () => { shoot(wall, true); enemy.p.duck = 1; }); cue(.42, eyeRest); return .5; }
  };
  const cue2 = (real, fn) => cues.push({ t: real, fn, real: true });
  function expose(f, d = .18) { const c = COVER[f.p.x > 0 ? 1 : 0], p = f.p, more = act && act.kind === 'head' ? 1.35 : 1.1, a = { ...p }, near = Math.abs(p.x - c.x) < .75, tx = near ? c.x + c.out * more : p.x; tween(d, t => { p.x = lerp(a.x, tx, t); p.crouch = lerp(a.crouch, 0, t); p.run = lerp(a.run, 0, t); p.aim = lerp(a.aim, 1, t); p.lean = lerp(a.lean, 0, t); p.duck = 0; p.yaw = lerp(a.yaw, face(f), t); }, out); }
  function dropOne(f, w, d, side) {                                       // шлем со звоном в сторону, оружие из рук, сам на спину
    f.p.side = side; scene.attach(f.helmet); spark(w, 12, V(0, .8, .3), 3.4); throwBody(f.helmet, V(side * rnd(1.1, 1.7), rnd(3.1, 3.7), rnd(-.9, .1)), V(rnd(-7, -4), rnd(-6, 6), side * rnd(6, 10)), .1, .5, 9, n => n < 3 && on('clank', n));
    tween(.1, t => f.p.flinch = t, out); tween(.2, t => f.p.fling = t, out, .03); cue(slowCue(.1), () => { scene.attach(f.gun); f.gunOff = true; throwBody(f.gun, V(-side * .9, .7, 1.1), V(1, 2, side * 2), .05, .2, 9); });
    const y0 = f.p.yaw, turn = (f.p.x > 0 ? 1 : -1) * (act && act.kind === 'head' ? 1.0 : .5);          // валится к центру двора, чтобы его было видно
    tween(.55, t => { f.p.yaw = y0 + turn * t; f.p.fall = t; f.p.crouch = Math.sin(t * PI) * .32; f.p.flinch = 1 - t * .8; }, t => t < .8 ? (t / .8) ** 2.1 : 1 - Math.sin((t - .8) / .2 * PI) * .045, .1);
    cue(slowCue(.1 + .44), () => { const back = V(0, 0, -1.1).applyAxisAngle(V(0, 1, 0), f.p.yaw); puff(V(f.p.x, .1, f.p.z).add(back), 9, { size: .28, grow: 1.7, spread: .9, up: .35, life: 1, a: .55 }); on('fall'); });
  }
  const slowCue = t => (act ? act.t : 0) + t;

  function play(kind, o = {}) {
    if (act) { if (act.kind === 'miss') finish(); else return act.promise; }
    if (!enemy.root.visible && kind !== 'miss') startRound();
    dbl = !!(o.double ?? dbl); applyGold(); let done; const promise = new Promise(r => done = r); clearActs(); act = { kind, t: 0, real: 0, done, promise }; act.len = ends[kind](o); act.promise = promise; return promise;
  }
  function finish() { if (!act) return; const a = act; act = null; if (a.kind === 'miss') { clearActs(); eyeRest(); } a.done(a.kind); }
  function skip() { if (!act) return; const k = act.kind; if (k !== 'miss') { tweens.forEach(w => w.fn(1, 1)); clearActs(); round = null; if (act.fin) { lift(act.fin); eyeRest(); } } finish(); }
  const applyGold = () => { vm.gun.material = dbl ? gold : vMetal; };
  const setDouble = v => { dbl = !!v; applyGold(); };

  /* view: какая часть canvas свободна от плашки с заданием (в пикселях CSS). Прицел и бойцы держатся в её центре */
  function resize(w = canvas.clientWidth, h = canvas.clientHeight, free) { W = Math.max(1, w); H = Math.max(1, h); view = free || { x: 0, y: 0, w: W, h: H }; aspect = view.w / view.h; R.setPixelRatio(Math.min(devicePixelRatio || 1, quality.dpr)); R.setSize(W, H, false);
    const halfW = 1.75 / 6.4, tan = clamp(Math.max(Math.tan(20.5 * PI / 180), halfW / aspect), 0, .66), full = tan * H / view.h; cam.fov = Math.atan(tan) * 360 / PI; cam.aspect = view.w / view.h; cam.setViewOffset(view.w, view.h, -view.x, -view.y, W, H);
    const half = tan * .5 * Math.min(aspect, 1.9); vm.base = V(Math.min(.19, half * .62), -.5 * tan * .5 - .05, -.5); vm.scale = clamp(aspect * .8, .56, .84); hud.style.setProperty('--cx', view.x + view.w / 2 + 'px'); hud.style.setProperty('--cy', view.y + view.h / 2 + 'px'); }

  /* качество: если кадры долгие, снижаем разрешение, потом тени */
  const DPR = [2, 1.5, 1.15, 1], quality = { dpr: 2, level: 0, acc: 0, n: 0, before: 0, limit: 21 }; let paused = false;
  function setLevel(l) { const q = quality; q.level = l; q.dpr = DPR[l]; const size = l > 1 ? 1024 : 2048; if (sun.shadow.mapSize.x !== size) { sun.shadow.mapSize.set(size, size); sun.shadow.map?.dispose(); sun.shadow.map = null; } sun.castShadow = l < 3; resize(W, H, view); q.acc = 0; q.n = -10; }
  /* Кадры долгие: пробуем качество ниже. Не помогло - значит, частоту держит система (энергосбережение, экран 30 Гц): возвращаем как было */
  function watch(ms) { const q = quality; if (ms > 200) return; if (++q.n <= 0) return; q.acc += ms; if (q.n < 50) return; const avg = q.acc / q.n; q.acc = q.n = 0; api.fps = 1000 / avg;
    if (q.before) { const was = q.before; q.before = 0; if (avg > was * .92) { q.limit = was * 1.25; return setLevel(q.level - 1); } }
    if (avg > q.limit && q.level < 3) { q.before = avg; setLevel(q.level + 1); } }

  function step(real) {
    real = Math.min(real, .05); const dt = real * slow; clock += dt;
    if (act) { act.t += dt; act.real += real; }
    if (round && !act) { round.t += dt; behave(round.t); } else if (round && act && act.kind === 'miss') { round.t += dt; behave(round.t); }
    for (const w of tweens.slice()) { w.t += dt; if (w.t < 0) continue; const r = clamp(w.t / w.dur); w.fn(w.ease(r), r); if (r >= 1) tweens.splice(tweens.indexOf(w), 1); }
    for (const c of cues.slice()) { if (c.real) { c.t -= real; if (c.t > 0) continue; } else if (!act || act.t < c.t) continue; cues.splice(cues.indexOf(c), 1); c.fn(); }
    if (act && act.t >= act.len) { if (act.kind !== 'miss') round = null; finish(); }
    if (haze) { haze.q += (haze.to - haze.q) * (1 - Math.exp(-real * 2.2)); for (const c of clouds) { const t = clock * c.w + c.ph, k = haze.q; c.o.position.set(c.x + Math.sin(t) * .28 + c.x * (1 - k) * .5, c.y + Math.sin(t * .7 + 1) * .16 + (1 - k) * .35, c.z); c.o.scale.setScalar(c.size * (1 + (1 - k) * .35)); c.o.material.rotation = t * .3; c.o.material.opacity = c.a * (c.front ? k : k ** .7); }}
    S.dolly += ((haze ? 2.1 : 0) - S.dolly) * (reduced ? 1 : 1 - Math.exp(-real * 5));
    // двери
    const dTo = S.burst ? 1 : S.doorTo; S.door += (dTo - S.door) * (1 - Math.exp(-dt * (S.burst ? 14 : 5))); const ang = S.door * 1.72; yard.left.rotation.y = ang; yard.right.rotation.y = -ang;
    // камера
    const k = 1 - Math.exp(-real * (S.hold ? 26 : 7)); if (!S.hold && !act && enemy.root.visible) { S.tyaw = Math.atan2(-(enemy.p.x), 7) * .16; S.tpitch = -.02; } S.yaw += (S.tyaw - S.yaw) * k; S.pitch += (S.tpitch - S.pitch) * k;
    S.kickV += (-S.kick * 260 - S.kickV * 22) * Math.min(real, .02); S.kick += S.kickV * Math.min(real, .02); S.shake *= Math.exp(-real * 6); const sk = reduced ? 0 : 1, sway = reduced ? 0 : 1;
    cam.position.set(EYE.x + S.drop * .35, EYE.y - S.drop + Math.sin(clock * 1.5) * .006 * sway, EYE.z - S.dolly); cam.rotation.set(S.pitch + S.kick * .05 * sk + rnd(-1, 1) * S.shake * .02, S.yaw + Math.sin(clock * .9) * .0025 * sway + rnd(-1, 1) * S.shake * .02, -S.roll);
    // винтовка в руках
    const g = vm.group, b = vm.base; g.scale.setScalar(vm.scale); g.position.set(b.x + Math.sin(clock * 1.1) * .003 * sway - (S.yaw - S.tyaw) * .06, b.y + Math.sin(clock * 2.2) * .0025 * sway - S.draw * .28, b.z + S.kick * .16 * (sk || .4)); g.rotation.set(.035 + S.kick * .22 * (sk || .3) - S.draw * .7, .075 + (S.tyaw - S.yaw) * .12, Math.sin(clock * 1.1) * .006 * sway + S.draw * .3);
    S.flash = Math.max(0, S.flash - real * 8); flash.visible = S.flash > 0; flash.scale.setScalar(.2 + S.flash * .1); lamp.intensity = reduced ? 0 : S.flash * (act && act.kind === 'ace' ? 16 : 34); S.flash2 = Math.max(0, S.flash2 - real * 9); flash2.visible = S.flash2 > 0; flash2.scale.setScalar(.35 + S.flash2 * .55); lamp2.intensity = reduced ? 0 : S.flash2 * 26;
    squad.forEach(f => f.root.visible && f.pose(clock));
    // частицы
    for (const q of pool) if (q.life > 0) { q.life -= dt; const u = 1 - q.life / q.max; if (q.life <= 0) { q.o.visible = false; continue; } q.v.multiplyScalar(Math.exp(-dt * 2.4)); q.o.position.addScaledVector(q.v, dt); q.o.scale.setScalar(q.size * (1 + u * q.grow * 1.6)); q.o.material.opacity = q.a * (1 - u) ** 1.4; }
    for (const q of sparks) if (q.life > 0) { q.life -= dt; if (q.life <= 0) { q.o.visible = false; continue; } q.v.y -= 9 * dt; q.o.position.addScaledVector(q.v, dt); q.o.lookAt(q.o.position.clone().add(q.v)); q.o.scale.setScalar(q.life / q.max); }
    for (const q of tracers) if (q.life > 0) { q.life -= real * 14; q.m.material.opacity = Math.max(0, q.life) * .9; q.m.visible = q.life > 0; }
    for (let i = bodies.length - 1; i >= 0; i--) { const q = bodies[i]; q.life -= dt; if (q.life <= 0) { if (shells.includes(q.o)) q.o.visible = false; bodies.splice(i, 1); continue; } if (q.rest) continue; q.v.y -= 9.8 * dt; q.o.position.addScaledVector(q.v, dt); q.o.rotation.x += q.w.x * dt; q.o.rotation.y += q.w.y * dt; q.o.rotation.z += q.w.z * dt;
      if (q.o.position.y < q.r && q.v.y < 0) { q.o.position.y = q.r; q.onHit && q.onHit(q.n); q.n++; if (q.v.y > -.7) q.rest = true; q.v.y *= -q.bounce; q.v.x *= .6; q.v.z *= .6; q.w.multiplyScalar(.5); } }
    // подписи над бойцами
    if (haze) { cam.updateMatrixWorld(); const n = V(enemy.p.x, 2.3, enemy.p.z).project(cam); tag.style.transform = `translate(${(n.x + 1) / 2 * W}px,${(1 - n.y) / 2 * H}px) translate(-50%,-100%)`; }
    for (let i = labels.length - 1; i >= 0; i--) { const l = labels[i]; l.t += real; if (l.t > 1.1) { l.e.remove(); labels.splice(i, 1); continue; } const n = l.pos.clone(); n.y += out(l.t / .7) * .35; n.project(cam); l.e.style.transform = `translate(${(n.x + 1) / 2 * W}px,${(1 - n.y) / 2 * H}px) translate(-50%,-100%)`; l.e.style.opacity = l.t > .75 ? 1 - (l.t - .75) / .35 : 1; }
    cross.classList.toggle('kick', S.kick > .04);
  }
  let last = 0, raf = 0;
  function frame(now) { if (dead) return; raf = requestAnimationFrame(frame); if (paused || document.hidden) { last = now; return; } const ms = now - last; last = now; watch(ms); step(ms / 1000); R.render(scene, cam); }
  const render = () => R.render(scene, cam);
  const api = { startRound, smoke, setTime, setDouble, play, skip, resize, step, render, fps: 0, quality, get busy() { return !!act; }, get info() { return R.info.render; }, debug: { squad, cam, S, scene, vm }, pause: v => paused = v, dispose() { dead = true; cancelAnimationFrame(raf); R.dispose(); } };
  /* прогрев: один раз рисуем всё, что появится позже, чтобы первый выстрел не дёргал картинку */
  resize(); restore(); { const hid = []; scene.traverse(o => { if (!o.visible) { hid.push(o); o.visible = true; } }); vm.gun.material = gold; R.render(scene, cam); vm.gun.material = vMetal; R.render(scene, cam); hid.forEach(o => o.visible = false); }
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); dead = true; on('lost'); });
  if (!opt.manual) raf = requestAnimationFrame(t => { last = t; frame(t); });
  return api;
}
return { create };
})();
if (typeof window !== 'undefined') window.AceScene = AceScene;
