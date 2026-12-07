// THE SONG: Short 3 (moon). Shared recipe in kit/songkit.js; this file adds the episode's gimmicks.
const SK = require('./kit/songkit');
const sc = require('./score');
const { s, BEAT, barOf } = sc;
const endBar = Math.ceil((sc.DURATION - sc.clock.T(0)) / sc.BAR);
const S = SK.start(__dirname, sc, {
  genre: 'lofi',
  plan: [
    { from: barOf(s[1]), to: barOf(s[2]), drums: false, gain: 0.55 }, // the dark nights: hushed
    { from: barOf(s[2]), to: barOf(s[3]), gain: 0.85 },
    { from: barOf(s[3]), to: barOf(s[4]), gain: 0.8 },
    { from: barOf(s[4]), to: endBar },
  ],
  pads: [[0, s[1], { gain: 0.06, cutoff: 1200 }], [s[1], s[2], { gain: 0.05, oct: -12, cutoff: 700 }]],
});
const { I, fx, keys, lead, verb, dly } = S;
const EP = S.Genre.lead('lofi');
for (const n of sc.lead) { const x = EP(n.midi, n.dur * 0.95); lead.addMono(x, n.t, 0.18); verb.addMono(x, n.t, 0.08); }
for (const n of sc.musicbox) { const x = I.musicBox(n.midi); keys.addMono(x, n.t, 0.2); verb.addMono(x, n.t, 0.25); dly.addMono(x, n.t, 0.08); }
// the Moon vanishes: a reverse swell, then a pop and silence
fx.addMono(I.noiseSweep(1.2, 200, 6000, { q: 0.8, shape: (x) => x * x, pink: true }), sc.poof - 1.2, 0.3);
fx.addMono(I.pop(600, 3), sc.poof, 0.5); fx.addMono(I.subBoom(1.4), sc.poof, 0.4);
for (const tw of sc.twinkles) { const x = I.bell(440 * Math.pow(2, (tw.midi - 69) / 12), 0.25); keys.addMono(x, tw.t, 0.06, (tw.x - 0.5)); verb.addMono(x, tw.t, 0.1); }
for (const e of sc.eyes) fx.addMono(I.woodTick(0.8), e.t, 0.18, e.x - 0.5);
sc.waves.forEach((t) => { const big = t < sc.shrink; fx.addMono(I.noiseSweep(BEAT * 1.8, 300, big ? 2500 : 1200, { q: 0.7, pink: true }), t, big ? 0.22 : 0.09); });
for (const t of sc.swings) { fx.addMono(I.noiseSweep(BEAT * 2, 2000, 400, { q: 1.5, pink: true }), t, 0.1); fx.addMono(I.timpani(sc.m('A2')), t, 0.25); }
SK.hit(S, sc.title, true);
for (let i = 1; i <= 3; i++) SK.hit(S, s[i], i === 3);
SK.hit(S, s[4], false);
SK.finish(S);
