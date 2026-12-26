/* Палитра «Вечер». Все цвета игры лежат только здесь: интерфейс берёт их как CSS-переменные --имя, сцена и картинка как THEME. */
const THEME = (() => {
  const a = (hex, k) => hex + Math.round(k * 255).toString(16).padStart(2, '0');   // цвет с прозрачностью
  const night = '#171a38', text = '#f4efff', main = '#ffd27a', bad = '#ff6b5e', white = '#ffffff', black = '#000000';
  const sky = '#2b3160', horizon = '#e58a5b', wall = '#4a3f73', edge = '#6a5687', door = '#1b7f8c', ground = '#ffd27a';
  const result = ['#8a86a8', '#5b9dff', '#c77dff', '#ffc83d'];                      // мимо, попадание, хедшот, эйс

  const answer = [result[0], '#ffc83d', '#4ade80'];                                 // «Дым» и «Трансферы»: мимо, близко, верно. С редкостью не связаны

  const css = {
    bg: night, text, main, 'main-lit': '#ffe0a3', on: night, bad, field: white, 'field-text': night, hint: '#5f5c7c',
    miss: result[0], hit: result[1], head: result[2], ace: result[3], near: answer[1], right: answer[2], door, wall, edge,
    plate: a(night, .9), raise: a(text, .09), 'raise-2': a(text, .17), line: a(text, .2), rim: a(text, .55),
    shade: a(black, .65), mvp: a(result[3], .16), 'bad-glow': a(bad, .9), 'ace-glow': a(result[3], .95), 'ace-soft': a(result[3], .55), 'right-glow': a(answer[2], .95), 'right-soft': a(answer[2], .55), outline: a(night, .85),
    map: '#20264c', 'map-lit': '#2a3160', 'map-line': '#3a4277',   // тактическая карта в «Трансферах»
    // нарисованные двери, если 3D недоступно
    'f-wall': wall, 'f-top': '#3a3365', 'f-trim': '#3a3160', 'f-edge': edge, 'f-sky': horizon, 'f-sun': '#ffe3ab', 'f-far': '#7a4a72', 'f-glass': main, 'f-ground': ground, 'f-line': '#c98f5c',
    'f-wood': '#8a5a56', 'f-woodline': '#33264a', 'f-chest': '#4f4a7c', 'f-door': door, 'f-panel': '#2a97a3', 'f-gap': '#0f4a56', 'f-knob': main
  };

  const scene = {
    white, black, grey: '#808080',
    // небо, туман, свет
    sky, horizon, fog: '#a8657a', hemiSky: '#6c66a4', hemiGround: '#ffeedd', sun: '#ffe2b0', lamp: '#ffc56b', lampCore: '#fff0c4', lampCase: '#2a2444', lampGlow: a('#ffcf7a', .8), lampGlowEnd: a('#ffcf7a', 0),
    flashLight: '#ffd08a', rim: '#ffb066', fighterTint: '#8f88a6', handsTint: '#c9c0dc',
    // стены: сама текстура серая, цвет задают детали
    plaster: '#f0f0f0', plasterBlots: ['#ffffff', '#dadada', '#f8f8f8', '#d2d2d2'], plasterSpecks: ['#b4b4b4', '#ffffff'], plasterHole: '#b4a8c8', bricks: ['#e8c8d0', '#d8bccb', '#f0d2d4'], crack: '#9c96b2',
    wall, edge, cornice: '#5f4e80', buttress: '#54477a', merlon: '#54477a', houseL: '#443a6c', ledgeL: edge, houseR: '#4d4176', ledgeR: edge, tower: '#5b4778', towerTop: edge, far: '#5a4576', farTop: '#74587f', backWall: '#c27a6c', backPost: '#a86a6c', steps: '#5a4b7e', landing: '#54477a',
    // земля
    sand: ground, sandBlots: ['#ffdc93', '#f0bd68', '#fbcb73'], sandSpecks: ['#cf9650', '#ffe7b4', '#b57e48'], sandSeam: '#d9a058',
    // дерево и двери
    wood: '#a06c5c', planks: ['#a87262', '#986656', '#b07a66', '#9e6a5a'], woodGap: '#3a2440', woodDark: '#573450', woodLit: '#cf9670', crate: ['#f6e6e0', '#d8b8b0', '#e0c0b4', '#d6b4a8'],
    door, doorBoards: ['#1f8a97', '#18747f'], doorGap: '#0f4a56', doorBlots: ['#156570', '#2a9aa6'], doorChip: '#6b5a72', doorWorn: '#5fb6bd', iron: '#123c4c', ironEdge: '#14505c', stud: '#ffcf6b',
    // мелочи двора
    dome: '#2a8f99', spire: '#ffcf6b', frame: '#33264a', glass: '#f2a65e', sill: '#7a6494', shutter: door, slat: '#13606b', cloth1: '#d9c6cf', cloth2: '#a8485c', hem1: '#c4b0c0', hem2: '#8f3b50', pole: '#3a2a48', pots: ['#a85a4e', '#b86a56', '#964e4a', '#ae6450'], potRim: '#cf8a68',
    flags: ['#d65a58', '#eadcf0', door, '#f0b04e'], trunk: ['#5a3f58', '#4c3650'], leaves: ['#3a5a62', '#46706c'], bags: ['#b48c78', '#a57e70', '#c09a80'], barrel: '#2f6a72', barrelRing: '#234f5c', barrelTop: '#3f838a',
    // выстрелы, дым, следы
    muzzle: [a('#ff962a', .75), a('#ffd66e', .95), '#fffbe6'], puff: [a(white, .85), a(white, .4), a(white, 0)], dust: '#e0ab7c', smoke: '#e8dcec', grit: '#7a5a78', chips: '#cdb8dc', cloud: '#cdb4c0', spark: '#ffd873', tracer: '#ffe9a8', hole: '#241c3e', brass: '#e8b84a', brassRim: '#b98a2a',
    haze: ['#cbb7d6', '#e2c0b4', '#b3a1cc', '#d9c8dc'],
    gold: '#d08c14', goldLit: '#ffe08a', goldGlow: '#3a2000', metalLit: '#7c7490', gunLit: '#a89cc0', steelLit: '#4c465e',
    // бойцы: пять вымышленных комплектов без эмблем
    looks: [
      { camo: ['#737a4d', '#4d5735', '#94855c', '#343a2a'], gear: '#6f6a49', gear2: '#57543a', helm: white, helmCamo: 1, mask: '#3c4034', skin: '#c58d68', eye: '#4d6b4a', boot: '#6b5238', glove: '#4a4536', tag: '#b98d3a', kind: 'goggles', pack: 0 },
      { camo: ['#4a5766', '#3a4552', '#57667a', '#2b333d'], gear: '#30353b', gear2: '#23272c', helm: '#2f343a', mask: '#23272b', skin: '#d6a583', eye: '#5b7f96', boot: '#2a2b2d', glove: '#26292c', tag: '#4d8ea6', kind: 'shield', pack: 1 },
      { camo: ['#c4a678', '#a8875b', '#87694a', '#d8c297'], gear: '#7d7350', gear2: '#645b3f', helm: white, helmCamo: 1, mask: '#a99065', skin: '#a8714e', eye: '#5a3d28', boot: '#8a6b47', glove: '#6a5238', tag: '#9c4a36', kind: 'scarf', pack: 1 },
      { camo: ['#6d5848', '#5c493b', '#7c6656', '#4a3a2f'], gear: '#b09b70', gear2: '#927f5a', helm: '#bcab85', mask: '#2d2b29', skin: '#bf8a69', eye: '#4a3a2a', boot: '#4a3828', glove: '#33302c', tag: '#6f8c4a', kind: 'goggles', pack: 1 },
      { camo: ['#90958f', '#6d736f', '#b0b3ab', '#4c5250'], gear: '#54544a', gear2: '#414239', helm: '#6a7069', mask: '#4a4d4a', skin: '#cf9d7c', eye: '#566a70', boot: '#38352f', glove: '#35352f', tag: '#80669a', kind: 'mask', pack: 0 }
    ],
    foldDark: '#120f08', foldLit: '#fff6dc', web: '#d2d2d2', webDark: '#8f8f8f', webLit: '#ececec', rubber: '#dedede', scratch: '#777777', bumpDark: '#606060', bumpDeep: '#404040', bumpLit: '#b0b0b0',
    noseLit: a(white, .12), none: a(white, 0), seam: a(black, .35), slit: a(black, .45), browShade: a('#3c140a', .3), eyeShade: a('#461e0f', .55), eyeShadeEnd: a('#461e0f', 0), eyeWhite: '#e6ddd0', pupil: '#0c0a08', glint: a(white, .8), lid: '#3b2217', brow: '#33211a', bridge: a('#ffe1c3', .5), bridgeEnd: a('#ffe1c3', 0), clothLit: '#1c1a16',
    dark: '#2a2a28', wire: '#1b1b1b', boom: '#141414', magazine: '#33342f', radio: '#26282a', can: '#4c5140', canTop: '#8b8b80', scarf: ['#8a5442', '#744536', '#976250'], gasMask: '#3a3d3c', filter: '#2c2e2e', filterCap: '#8d8f88', valve: '#1f2121', maskStrap: '#2a2c2c', mount: '#3d4042', goggle: '#24262a', lens: '#ffb45e', visor: '#17191c', visorGlass: '#30485a', visorRim: '#1d2023',
    clothTint: ['#e8e8e8', '#cfcfcf', '#dcdcdc'], holster: '#2b2c2a', pistol: '#1c1d1e', sole: '#26221d', palm: '#25231f',
    gunBody: '#3a3d40', gunDark: '#222427', gunWood: '#7d5232', gunLens: '#7a3b2a', gunBolt: '#8a7a50',
    // винтовка и руки от первого лица
    rifle: '#353a3d', rifleLit: '#4a5054', rifleDark: '#1d2022', stock: '#b9925a', stockLine: '#8d6c3d', rifleTag: '#c8a24a', gloveMe: '#5b4630', gloveDark: '#3c2e20', sleeve: '#8a7f55', cuff: '#6f6643'
  };
  const T = { result, answer, css, scene, night, text, main, wall, edge, door, horizon, ground, marks: ['⬛', '🟦', '🟪', '🟨'], signs: ['⬛', '🟨', '🟩'], blank: '⬜' };
  if (typeof document !== 'undefined') {
    for (const k in css) document.documentElement.style.setProperty('--' + k, css[k]);
    const m = document.querySelector('meta[name=theme-color]'); if (m) m.content = night;
  }
  return T;
})();
if (typeof module !== 'undefined') module.exports = THEME;
