/* Звуки «Эйса дня». Все синтезируются на месте через Web Audio, файлов нет.
   kit(ctx, out) -> play(имя, номер, задержка): годится и для живого звука, и для проверки в OfflineAudioContext. */
const AceSound = (() => {
'use strict';
function kit(ctx, out) {
  const buf = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate), d = buf.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  const env = (t, peak, len, a) => { const g = ctx.createGain(); g.gain.setValueAtTime(1e-4, t); g.gain.linearRampToValueAtTime(peak, t + a); g.gain.exponentialRampToValueAtTime(1e-4, t + a + len); g.connect(out); return g; };
  const noise = (t, type, f0, f1, peak, len, q = .7, a = .001) => { const s = ctx.createBufferSource(), f = ctx.createBiquadFilter(); s.buffer = buf; s.loop = true; f.type = type; f.Q.value = q; f.frequency.setValueAtTime(f0, t); f.frequency.exponentialRampToValueAtTime(f1, t + len); s.connect(f).connect(env(t, peak, len, a)); s.start(t, Math.random() * .5); s.stop(t + a + len + .02); };
  const tone = (t, type, f0, f1, peak, len, a = .002) => { const o = ctx.createOscillator(); o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + len); o.connect(env(t, peak, len, a)); o.start(t); o.stop(t + a + len + .02); };
  const metal = (t, parts, peak, len, k = 1) => parts.forEach((f, i) => tone(t, 'sine', f * k, f * k * .995, peak / (1 + i * .7), len / (1 + i * .5)));
  const S = {
    shot(t) { const k = .95 + Math.random() * .1; noise(t, 'lowpass', 6000 * k, 420, .8, .17); noise(t, 'highpass', 2600, 2200, .3, .045); tone(t, 'sine', 165 * k, 44, .8, .14); noise(t + .02, 'bandpass', 900, 380, .16, .5); noise(t + .1, 'bandpass', 1300, 600, .07, .3); },
    'enemy-shot'(t) { noise(t, 'lowpass', 3600, 260, 1, .26); tone(t, 'sine', 120, 34, 1, .3); noise(t + .03, 'bandpass', 520, 240, .24, .8); tone(t + .1, 'sine', 70, 40, .5, .4); },
    head(t) { noise(t, 'highpass', 3000, 3000, .2, .03); metal(t, [2150, 3240, 4470, 5870], .34, .95); },
    'ace-shot'(t, i) { metal(t, [1760, 2650, 3660], .24, .5, 2 ** ((i || 0) * 2 / 12)); },
    hit(t) { noise(t, 'lowpass', 900, 200, .9, .13); tone(t, 'triangle', 210, 90, .4, .12); },
    wall(t) { noise(t, 'bandpass', 1500, 500, 1.3, .14, 1); for (let i = 0; i < 4; i++) noise(t + .08 + i * .05 + Math.random() * .03, 'bandpass', 2600, 1800, .25, .04, 2); },
    shell(t) { metal(t, [4100, 6150, 7900], .13, .11, .92 + Math.random() * .16); },
    clank(t, i) { metal(t, [830, 1390, 2240, 3310], .22 / (1 + (i || 0) * .6), .2, .94 + Math.random() * .12); },
    fall(t) { noise(t, 'lowpass', 420, 90, .55, .2); tone(t, 'sine', 85, 45, .4, .18); },
    smoke(t) { noise(t, 'bandpass', 420, 1500, .5, .55, .6, .16); },
    ace(t) { [262, 330, 392, 523].forEach((f, i) => { for (const u of [1, 1.006]) tone(t + i * .075, 'triangle', f * u, f * u, .16, 1.1 - i * .1, .012); }); metal(t + .3, [1047, 1568], .1, .9); },
    beep(t, last) { tone(t, 'square', last ? 1320 : 990, last ? 1320 : 990, .32, last ? .26 : .09, .004); }
  };
  return (name, k, wait = 0) => { S[name]?.(ctx.currentTime + .004 + wait, k); };
}
function create(key) {
  let ctx = null, go = null, mute = false; try { mute = localStorage.getItem(key) === '1'; } catch {}
  /* браузер разрешает звук только после касания или клавиши */
  const wake = () => { if (mute) return; try { if (!ctx) { ctx = new (window.AudioContext || window.webkitAudioContext)(); const c = ctx.createDynamicsCompressor(), g = ctx.createGain(); g.gain.value = .5; g.connect(c).connect(ctx.destination); go = kit(ctx, g); } if (ctx.state !== 'running') ctx.resume(); } catch { ctx = null; } };
  for (const e of ['pointerdown', 'click', 'keydown']) addEventListener(e, wake, { capture: true, passive: true });
  return { play(n, k, w) { if (!mute && go && ctx.state === 'running' && !document.hidden) go(n, k, w); }, get mute() { return mute; }, get ready() { return !!ctx && ctx.state === 'running'; },
    toggle() { mute = !mute; try { localStorage.setItem(key, mute ? '1' : '0'); } catch {} if (mute) ctx?.suspend(); else wake(); return mute; } };
}
return { create, kit };
})();
