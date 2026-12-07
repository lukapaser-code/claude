// THE SONG: Short 4 (black hole). Shared recipe in kit/songkit.js; this file adds the episode's gimmicks.
const SK = require('./kit/songkit');
const sc = require('./score');
const { s, BEAT, barOf } = sc;
const endBar = Math.ceil((sc.DURATION - sc.clock.T(0)) / sc.BAR);
const S = SK.start(__dirname, sc, {
  genre: 'lofi',
  plan: [
    { from: barOf(s[1]), to: barOf(s[2]), gain: 0.8 },
    { from: barOf(s[2]), to: barOf(s[3]), drums: false, gain: 0.7 }, // the calm crossing
    { from: barOf(s[3]), to: barOf(s[4]), gain: 0.6 },
    { from: barOf(s[5]), to: endBar },
  ],
  pads: [[0, s[1], { gain: 0.07, oct: -12, cutoff: 600, detune: 0.4 }], [s[2], s[3], { gain: 0.06, cutoff: 1400 }], [s[4], s[5], { gain: 0.08, oct: -12, cutoff: 500, detune: 0.6 }]],
});
const { I, fx, keys, lead, verb } = S;
const EP = S.Genre.lead('lofi');
for (const n of sc.lead) { const x = EP(n.midi, n.dur * 0.95); lead.addMono(x, n.t, 0.18); verb.addMono(x, n.t, 0.08); }
fx.addMono(I.subBoom(3, 50, 25), 0.2, 0.35); // the hole hums
sc.stretch.forEach((t, i) => { const x = I.pluck(sc.m('C4') + i, { decay: 0.2, cutoff: 2000 }); keys.addMono(x, t, 0.2); });
sc.slowTicks.forEach((t, i) => fx.addMono(I.woodTick(Math.max(0.4, 1.6 - i * 0.12)), t, 0.3));
fx.addMono(I.noiseSweep(1.5, 3000, 80, { q: 2, pink: true }), sc.cross - 0.6, 0.3);
fx.addMono(I.subBoom(2.5, 60, 20), sc.cross, 0.5);
SK.hit(S, sc.title, true);
for (let i = 1; i <= 4; i++) SK.hit(S, s[i], i === 1 || i === 4);
SK.hit(S, s[5], false);
SK.finish(S);
