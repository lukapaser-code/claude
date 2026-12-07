// THE SONG: Short 2 (phone). Shared recipe in kit/songkit.js; this file adds the episode's gimmicks.
const SK = require('./kit/songkit');
const sc = require('./score');
const { s, sec, BEAT, barOf } = sc;
const S = SK.start(__dirname, sc, {
  genre: 'lofi',
  plan: [
    { from: barOf(s[1]), to: barOf(s[2]), gain: 0.8 },            // day 1: restless
    { from: barOf(s[2]), to: barOf(s[3]), drums: false, gain: 0.45 }, // week 1: empty, only the clock
    { from: barOf(s[3]), to: barOf(s[4]) },                       // week 2: the groove comes back
    { from: barOf(s[5]), to: barOf(s[6]), gain: 0.7 },
    { from: barOf(s[6]), to: Math.ceil((sc.DURATION - sc.clock.T(0)) / sc.BAR) },
  ],
  pads: [[0, s[1], { gain: 0.05, oct: -12, cutoff: 700 }], [s[4], s[5], { gain: 0.06, cutoff: 1400 }]],
});
const { I, fx, keys, lead, verb, dly, SR } = S;

// melody
const EP = S.Genre.lead('lofi');
for (const n of sc.lead) { const x = EP(n.midi, n.dur * 0.95); lead.addMono(x, n.t, 0.18); verb.addMono(x, n.t, 0.08); }
for (const n of sc.musicbox) { const x = I.musicBox(n.midi); keys.addMono(x, n.t, 0.2); verb.addMono(x, n.t, 0.25); dly.addMono(x, n.t, 0.08); }

// the phone's vibration motor: a buzzy 150 Hz rattle, two pulses
function buzz() {
  const len = 0.5, x = new Float32Array(Math.ceil(len * SR));
  for (let i = 0; i < x.length; i++) {
    const t = i / SR, on = (t < 0.18 || (t > 0.26 && t < 0.44)) ? 1 : 0;
    const env = on * Math.min(1, (t % 0.26) * 60);
    x[i] = env * (Math.sign(Math.sin(2 * Math.PI * 150 * t)) * 0.5 + Math.sin(2 * Math.PI * 300 * t) * 0.3) * (0.8 + 0.2 * Math.sin(2 * Math.PI * 23 * t));
  }
  return x;
}
for (const t of sc.flicks) fx.addMono(I.paperFwip(1.8, Math.round(t * 10)), t, 0.07, 0.2);
fx.addMono(I.noiseSweep(0.45, 800, 5000, { q: 1, pink: true }), sc.snatch, 0.25); // whoosh: the phone is gone
fx.addMono(I.boing(), sc.snatch + 0.35, 0.12);
for (const t of sc.buzzes) fx.addMono(buzz(), t, 0.22, 0.25);
for (const t of sc.ticks) fx.addMono(I.woodTick(1.5), t, 0.3, -0.3);
for (const b of sc.bulbs) { fx.addMono(I.pop(1600, Math.round(b.t * 10)), b.t, 0.2, b.x * 0.4); const x = I.marimba(b.midi, { thock: 0 }); keys.addMono(x, b.t, 0.22, b.x * 0.4); verb.addMono(x, b.t, 0.12); }
for (const p of sc.pings) fx.addMono(I.ting(p.midi), p.t, 0.12, (p.x - 0.5) * 1.2);
fx.addMono(I.bwomp(), sc.matter, 0.25);

// hits: title + every stamp; the end card
SK.hit(S, sc.title, true);
for (let i = 1; i <= 5; i++) SK.hit(S, s[i], i === 3 || i === 5);
SK.hit(S, s[6], false);
SK.finish(S, { gates: [[s[2] - BEAT / 2, s[2]]] }); // a held breath before the boredom
