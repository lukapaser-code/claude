// THE SONG: the long video. Shared recipe in kit/songkit.js; this file adds the chapters' gimmicks.
const SK = require('./kit/songkit');
const sc = require('./score');
const { s, BEAT, barOf } = sc;
const endBar = Math.ceil((sc.DURATION - sc.clock.T(0)) / sc.BAR);
// backing: soft lofi most of the way; drums drop out for the scary days, the recovery and the animals
const S = SK.start(__dirname, sc, {
  genre: 'lofi',
  plan: [
    { from: barOf(s[1]), to: barOf(s[4]), drums: false, gain: 0.5 },
    { from: barOf(s[4]), to: barOf(s[17]), gain: 0.6 },
    { from: barOf(s[17]), to: barOf(s[23]), drums: false, gain: 0.45 },
    { from: barOf(s[23]), to: barOf(s[27]), gain: 0.55 },
    { from: barOf(s[27]), to: barOf(s[30]), drums: false, gain: 0.5 },
    { from: barOf(s[30]), to: barOf(s[35]), gain: 0.55 },
    { from: barOf(s[35]), to: barOf(s[38]), drums: false, gain: 0.5 },
    { from: barOf(s[38]), to: endBar, gain: 0.6 },
  ],
  pads: [[0, s[1], { gain: 0.07, oct: -12, cutoff: 700, detune: 0.25 }], [s[17], s[23], { gain: 0.06, oct: -12, cutoff: 700, detune: 0.25 }]],
});
const { I, fx, keys, lead, verb, dly } = S;
const EP = S.Genre.lead('lofi');
for (const n of sc.lead) { const x = EP(n.midi, n.dur * 0.95); lead.addMono(x, n.t, 0.14); verb.addMono(x, n.t, 0.07); }
for (const n of sc.musicbox) { const x = I.musicBox(n.midi); keys.addMono(x, n.t, 0.14); verb.addMono(x, n.t, 0.2); dly.addMono(x, n.t, 0.06); }
for (const t of sc.ticks) fx.addMono(I.woodTick(1.6), t, 0.1, -0.35);
for (const t of sc.sandbags) fx.addMono(I.thud(80, 0.1), t, 0.35);
for (const t of sc.sweeps) fx.addMono(I.shaker(0.6, Math.round(t * 10)), t, 0.18);
for (const t of sc.snaps) { fx.addMono(I.tvClick(), t, 0.3); fx.addMono(I.pop(1400, Math.round(t * 10)), t, 0.15); }
for (const t of sc.hearts) fx.addMono(I.heartbeat(), t, 0.45);
for (const sh of sc.shadows) fx.addMono(I.noiseSweep(0.5, 2500, 200, { q: 2, pink: true }), sh.t, 0.15, (sh.x - 0.5) * 1.4);
for (const g of sc.germs) fx.addMono(I.pop(500 + g.y * 400, Math.round(g.t * 10)), g.t, 0.15, (g.x - 0.5));
for (const t of sc.counterTicks) fx.addMono(I.woodTick(2.2), t, 0.1, 0.2);
fx.addMono(I.noiseSweep(2, 200, 4000, { q: 0.8, shape: (x) => x * x, pink: true }), sc.sunrise - 1.5, 0.15);
fx.addMono(I.bwomp(), sc.crash, 0.3);
for (const t of sc.dolphinSwap) keys.addMono(I.marimba(sc.m('D5'), { thock: 0 }), t, 0.15);
for (const t of sc.hits) SK.hit(S, t, false);
SK.hit(S, sc.sceneSpan('title')[0], true);
SK.finish(S);
