// THE SONG: Short 1 (water). Shared recipe in kit/songkit.js; this file adds the episode's gimmicks.
const SK = require('./kit/songkit');
const sc = require('./score');
const { s, BEAT, barOf } = sc;
const endBar = Math.ceil((sc.DURATION - sc.clock.T(0)) / sc.BAR);
const S = SK.start(__dirname, sc, {
  genre: 'lofi',
  plan: [
    { from: barOf(s[1]), to: barOf(s[3]), gain: 0.85 },
    { from: barOf(s[3]), to: barOf(s[4]), drums: false, gain: 0.6 },  // day 2: the heart is the drum
    { from: barOf(s[4]), to: barOf(s[5]), drums: false, gain: 0.4 },  // day 3: falling apart
    { from: barOf(s[5]), to: endBar },
  ],
  pads: [[0, s[1], { gain: 0.05, oct: -12, cutoff: 700 }], [s[4], s[5], { gain: 0.07, oct: -12, cutoff: 600, detune: 0.5 }]],
});
const { I, fx, keys, lead, verb, dly } = S;
const EP = S.Genre.lead('lofi');
for (const n of sc.lead) { const x = EP(n.midi, n.dur * 0.95); lead.addMono(x, n.t, 0.18); verb.addMono(x, n.t, 0.08); }
sc.sips.forEach((t, i) => { const x = I.marimba(sc.m('B5') - i * 2, { thock: 0.2 }); keys.addMono(x, t, 0.2); verb.addMono(x, t, 0.15); });
for (const d of sc.sweat) { const x = I.pluck(d.midi, { decay: 0.12 }); keys.addMono(x, d.t, 0.18, d.x * 0.4); dly.addMono(x, d.t, 0.08); }
for (const t of sc.throbs) { fx.addMono(I.thud(60, 0.18), t, 0.6); fx.addMono(I.subBoom(0.5, 55, 35), t, 0.25); }
for (const t of sc.hearts) fx.addMono(I.heartbeat(), t, 0.55);
fx.addMono(I.noiseSweep(sc.s[5] - sc.s[4] - 0.2, 4000, 200, { q: 2, pink: true }), sc.s[4] + 0.2, 0.15); // day 3: the world spins down
for (const g of sc.glugs) { const x = I.marimba(g.midi, { thock: 0 }); keys.addMono(x, g.t, 0.24); fx.addMono(I.pop(500 + g.midi * 8, Math.round(g.t * 10)), g.t, 0.1); }
SK.hit(S, sc.title, true);
for (let i = 1; i <= 4; i++) SK.hit(S, s[i], i >= 3);
SK.hit(S, s[5], false);
SK.finish(S, { gates: [[s[5] - BEAT / 2, s[5]]] });
