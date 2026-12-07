// THE SCORE: "Can Screaming for 8 Years Heat Your Coffee?" (Short 5). Timing from the voice (timing.js).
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
  const clock = makeClock({ bpm: 100, offset: 0.4 });
  const { T, BEAT } = clock;
  const BAR = BEAT * 4;

  // sections: 0 hook (the "fact"), 1 THE ENERGY, 2 THE MATH, 3 THE CATCH, 4 YOUR VOICE, 5 end
  const L = EP.layout({ clock, timing: TIMING, extra: { 1: 0.9, 5: 0.4 } });
  const { sec, DURATION, VO_LINES, subtitles, secAt, sayAt } = L;
  const s = sec.map((x) => x.t0);
  const STAMPS = [null, ['THE ENERGY', 'MOSTLY BODY HEAT'], ['THE MATH', 'JOULES VS. WATTS'], ['THE CATCH', 'THE CUP COOLS FASTER'], ['YOUR VOICE', 'IT GIVES OUT FIRST']];
  const title = sayAt('But your voice') - 0.25;
  const bar = (t) => (t - clock.T(0)) / BAR;
  const barOf = (t) => Math.round(bar(t));
  const range = (a, b) => { const r = []; for (let i = a; i < b; i++) r.push(i); return r; };

  // ---------- harmony: G major, playful ----------
  const prog = ['Gmaj7', 'Em7', 'Cmaj7', 'D7'];
  const NB = Math.ceil(bar(DURATION)) + 1;
  const rows = []; for (let b = 0; b < NB; b++) rows.push([b, 0, 4, prog[b % 4]]);
  const { chords, chordAt } = makeChords(clock, {
    Gmaj7: { notes: ['F#3', 'G3', 'B3', 'D4'], bass: 'G1' },
    Em7: { notes: ['D3', 'G3', 'B3', 'E4'], bass: 'E2' },
    Cmaj7: { notes: ['E3', 'G3', 'B3', 'C4'], bass: 'C2' },
    D7: { notes: ['F#3', 'A3', 'C4', 'D4'], bass: 'D2' },
  }, rows);
  const HOOK = [
    [['D5', 0, 1], ['B4', 1, 1], ['G4', 2, 2], ['B4', 4, 1], ['D5', 5, 1], ['G5', 6, 2]],
    [['E5', 0, 2], ['D5', 2, 2], ['B4', 4, 4]],
    [['C5', 0, 1], ['E5', 1, 1], ['G5', 2, 2], ['E5', 4, 2], ['C5', 6, 2]],
    [['D5', 0, 3], ['C5', 3, 1], ['A4', 4, 4]],
  ];
  const hookAt = (b, tr = 0) => placeBar(clock, HOOK[b % 4], b, tr);
  const lead = [...range(barOf(s[1]), barOf(s[3])), ...range(barOf(s[5]), Math.floor(bar(DURATION)) - 1)].flatMap((b) => hookAt(b));

  // ---------- sync gimmicks ----------
  // the screams: the kid yells on beat 1 of each bar in sections 0-1 (waves ripple out on the 8ths after)
  const screams = [];
  clock.eachStep(0, barOf(s[2]), 4, (t, b, st) => { if (st === 0 && ((t > 1.2 && t < title - 0.5) || (t > s[1] + 0.6 && t < s[2] - 0.6))) screams.push(t); });
  // the math: the scale tips on the downbeat when the scream's tiny weight lands
  const tip = sayAt('A scream sends') + 0.2;
  // the catch: the thermometer climbs a hair on every beat, then drops
  const warm = []; clock.eachStep(barOf(s[3]), barOf(s[4]), 4, (t) => { if (t > s[3] + 0.5 && t < sayAt('The cup cools')) warm.push(t); });
  const cools = sayAt('The cup cools');
  const cold = sayAt('it stays cold');
  // your voice: the scream cracks into croaks on 8ths
  const croaks = []; clock.eachStep(barOf(s[4]), barOf(s[5]), 8, (t, b, st) => { if (t > s[4] + 0.6 && t < s[5] - 0.5 && st % 3 === 0) croaks.push(t); });
  const ding = sayAt('one minute'); // the microwave
  const never = sayAt('Screaming: never');

  const markers = { title: { t: title, sync: 'av' } };
  for (let i = 1; i < sec.length; i++) markers['s' + i] = { t: s[i], sync: 'av' };

  const SCORE = {
    FPS, FORMAT, W, H, SAFE, WIDE, DURATION, clock, T, BEAT, BAR, m, chords, chordAt, markers,
    sec, s, secAt, sayAt, STAMPS, title, VO_LINES, subtitles, lead, screams, tip, warm, cools, cold, croaks, ding, never, barOf,
  };
  if (node) module.exports = SCORE; else globalThis.SCORE = SCORE;
})();
