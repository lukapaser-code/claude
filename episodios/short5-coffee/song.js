// THE SONG: Short 5 (coffee). Shared recipe in kit/songkit.js; this file adds the episode's gimmicks.
const SK = require('./kit/songkit');
const sc = require('./score');
const { s, BEAT, barOf } = sc;
const endBar = Math.ceil((sc.DURATION - sc.clock.T(0)) / sc.BAR);
const S = SK.start(__dirname, sc, {
  genre: 'lofi',
  plan: [
    { from: barOf(s[1]), to: barOf(s[3]), gain: 0.85 },
    { from: barOf(s[3]), to: barOf(s[4]), gain: 0.7 },
    { from: barOf(s[4]), to: barOf(s[5]), drums: false, gain: 0.5 },
    { from: barOf(s[5]), to: endBar },
  ],
  pads: [[0, s[1], { gain: 0.05, cutoff: 1200 }]],
});
const { I, fx, keys, lead, verb } = S;
const EP = S.Genre.lead('lofi');
for (const n of sc.lead) { const x = EP(n.midi, n.dur * 0.95); lead.addMono(x, n.t, 0.18); verb.addMono(x, n.t, 0.08); }
// a cartoon scream: a buzzy brass stab that falls (no real voice)
for (const t of sc.screams) { fx.addMono(I.brassNote(sc.m('A4'), 0.5, { stab: true }), t, 0.14); fx.addMono(I.noiseSweep(0.5, 3000, 1500, { q: 3, pink: true }), t, 0.06); }
fx.addMono(I.thwack(), sc.tip, 0.3);
sc.warm.forEach((t, i) => keys.addMono(I.marimba(sc.m('G5') + i, { thock: 0 }), t, 0.12));
fx.addMono(I.whistle(0.9), sc.cools, 0.12);
fx.addMono(I.bwomp(), sc.cold, 0.25);
for (const t of sc.croaks) fx.addMono(I.pop(220 + (t * 37 % 80), Math.round(t * 10)), t, 0.2);
fx.addMono(I.bell(2093, 0.8), sc.ding, 0.25); fx.addMono(I.bell(2637, 0.8), sc.ding + 0.12, 0.2);
fx.addMono(I.bwomp(), sc.never, 0.2);
SK.hit(S, sc.title, true);
for (let i = 1; i <= 4; i++) SK.hit(S, s[i], i === 3);
SK.hit(S, s[5], false);
SK.finish(S);
