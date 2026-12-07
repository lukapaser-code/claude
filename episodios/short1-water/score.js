// THE SCORE: "What If You Stopped Drinking Water?" (Short 1). Timing from the voice (timing.js).
(function () {
  const node = typeof require !== 'undefined';
  const U = node ? require('./engine/util') : globalThis.U;
  const MU = node ? require('./engine/music') : globalThis.MUSIC;
  const TIMING = node ? require('./timing') : globalThis.TIMING;
  const EP = node ? require('./kit/episode') : globalThis.EPISODE;
  const { m, makeClock, placeBar, makeChords } = MU;

  const FPS = 30;
  const FORMAT = U.pickFormat('9:16');
  const [W, H] = U.formatSize(FORMAT);
  const SAFE = U.safeArea(W, H);
  const WIDE = W / H > 1.2;
  const clock = makeClock({ bpm: 92, offset: 0.4 });
  const { T, BEAT } = clock;
  const BAR = BEAT * 4;

  // sections: 0 hook, 1 HOUR 6, 2 DAY 1, 3 DAY 2, 4 DAY 3, 5 end (drink water)
  const L = EP.layout({ clock, timing: TIMING, extra: { 1: 0.9, 5: 0.4 } });
  const { sec, DURATION, VO_LINES, subtitles, secAt, sayAt } = L;
  const s = sec.map((x) => x.t0);
  const STAMPS = [null, ['HOUR 6', '-1% BODY WATER'], ['DAY 1', '-2% BODY WATER'], ['DAY 2', 'EMERGENCY MODE'], ['DAY 3', 'DANGER ZONE']];
  const title = sayAt('But the scary') - 0.25;
  const bar = (t) => (t - clock.T(0)) / BAR;
  const barOf = (t) => Math.round(bar(t));
  const range = (a, b) => { const r = []; for (let i = a; i < b; i++) r.push(i); return r; };

  // ---------- harmony: E minor, dry and hot ----------
  const prog = ['Em7', 'Cmaj7', 'Am7', 'B7'];
  const NB = Math.ceil(bar(DURATION)) + 1;
  const rows = []; for (let b = 0; b < NB; b++) rows.push([b, 0, 4, prog[b % 4]]);
  const { chords, chordAt } = makeChords(clock, {
    Em7: { notes: ['D3', 'G3', 'B3', 'E4'], bass: 'E2' },
    Cmaj7: { notes: ['E3', 'G3', 'B3', 'C4'], bass: 'C2' },
    Am7: { notes: ['E3', 'G3', 'A3', 'C4'], bass: 'A1' },
    B7: { notes: ['D#3', 'F#3', 'A3', 'B3'], bass: 'B1' },
  }, rows);
  const HOOK = [
    [['B4', 0, 2], ['G4', 2, 1], ['B4', 3, 1], ['E5', 4, 3], ['D5', 7, 1]],
    [['E5', 0, 2], ['G5', 2, 2], ['E5', 4, 3], ['B4', 7, 1]],
    [['C5', 0, 2], ['E5', 2, 1], ['A5', 3, 1], ['G5', 4, 3], ['E5', 7, 1]],
    [['D#5', 0, 3], ['F#5', 3, 1], ['B4', 4, 4]],
  ];
  const hookAt = (b, tr = 0) => placeBar(clock, HOOK[b % 4], b, tr);
  const lead = [...range(barOf(s[1]), barOf(s[3])), ...range(barOf(s[5]), Math.floor(bar(DURATION)) - 1)].flatMap((b) => hookAt(b));

  // ---------- sync gimmicks ----------
  const rng = U.mulberry32(5);
  // hook: the glass empties itself, one sip-gulp per beat (falling notes)
  const sips = []; clock.eachStep(0, Math.floor(bar(title)), 4, (t, b, st) => { if (t > 1 && t < title - 0.4) sips.push(t); });
  // hour 6: sweat drops fall on 8ths
  const sweat = []; clock.eachStep(barOf(s[1]), barOf(s[2]), 8, (t) => { if (t > s[1] + 0.8 && t < s[2] - 0.4 && rng() < 0.5) sweat.push({ t, x: rng() < 0.5 ? -1 : 1, midi: [m('E6'), m('B5'), m('G5'), m('D6')][Math.floor(rng() * 4)] }); });
  // day 1: headache throbs on beats 1 and 3
  const throbs = []; clock.eachStep(barOf(s[2]), barOf(s[3]), 4, (t, b, st) => { if (t > s[2] + 0.6 && t < s[3] - 0.3 && st % 2 === 0) throbs.push(t); });
  // day 2: the heart races: quarter notes, then 8ths
  const hearts = [];
  clock.eachStep(barOf(s[3]), barOf(s[4]), 8, (t, b, st) => { const fast = t > sayAt('Your blood gets'); if (t > s[3] + 0.3 && t < s[4] - 0.3 && (fast || st % 2 === 0)) hearts.push(t); });
  // day 3: the world spins; the end: the glass fills, a glug per 8th
  const glugs = []; clock.eachStep(barOf(s[5]), barOf(s[5]) + 2, 8, (t) => { if (t > s[5] + 0.3) glugs.push({ t, midi: m('E5') + [0, 2, 4, 7, 9, 12, 14, 16][glugs.length % 8] }); });

  const markers = { title: { t: title, sync: 'av' } };
  for (let i = 1; i < sec.length; i++) markers['s' + i] = { t: s[i], sync: 'av' };

  const SCORE = {
    FPS, FORMAT, W, H, SAFE, WIDE, DURATION, clock, T, BEAT, BAR, m, chords, chordAt, markers,
    sec, s, secAt, sayAt, STAMPS, title, VO_LINES, subtitles, lead, sips, sweat, throbs, hearts, glugs, barOf,
  };
  if (node) module.exports = SCORE; else globalThis.SCORE = SCORE;
})();
