// THE SCORE: "What If You Quit Your Phone for 30 Days?" (Short 2)
// Timing comes from the voice (timing.js, made by canal/tools/vo-prep.js); sections land on beats.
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
  const clock = makeClock({ bpm: 96, offset: 0.4 });
  const { T, BEAT } = clock;
  const BAR = BEAT * 4;

  // sections: 0 hook, 1 DAY 1, 2 WEEK 1, 3 WEEK 2, 4 WEEK 3, 5 DAY 30, 6 end card
  const L = EP.layout({ clock, timing: TIMING, extra: { 1: 0.9, 5: 0.3, 6: 0.3 } });
  const { sec, DURATION, VO_LINES, subtitles, secAt, sayAt } = L;
  const s = sec.map((x) => x.t0);
  const STAMPS = [null, ['DAY 1', 'PHANTOM BUZZES'], ['WEEK 1', 'PEAK BOREDOM'], ['WEEK 2', 'YOUR BRAIN WAKES UP'], ['WEEK 3', 'BETTER SLEEP'], ['DAY 30', 'PHONE ON']];
  const title = sayAt('But why') - 0.25; // the title card slams in with the question
  const bar = (t) => (t - clock.T(0)) / BAR;
  const barOf = (t) => Math.round(bar(t));

  // ---------- harmony: F major lo-fi ----------
  const prog = ['Fmaj7', 'Am7', 'Dm7', 'C7'];
  const NB = Math.ceil(bar(DURATION)) + 1;
  const rows = []; for (let b = 0; b < NB; b++) rows.push([b, 0, 4, prog[b % 4]]);
  const { chords, chordAt } = makeChords(clock, {
    Fmaj7: { notes: ['E3', 'F3', 'A3', 'C4'], bass: 'F1' },
    Am7: { notes: ['E3', 'G3', 'A3', 'C4'], bass: 'A1' },
    Dm7: { notes: ['F3', 'A3', 'C4', 'D4'], bass: 'D2' },
    C7: { notes: ['E3', 'G3', 'Bb3', 'C4'], bass: 'C2' },
  }, rows);
  const HOOK = [
    [['C5', 0, 2], ['A4', 2, 1], ['C5', 3, 1], ['F5', 4, 3], ['E5', 7, 1]],
    [['E5', 0, 2], ['C5', 2, 2], ['A4', 4, 3], ['G4', 7, 1]],
    [['A4', 0, 2], ['C5', 2, 1], ['D5', 3, 1], ['F5', 4, 3], ['D5', 7, 1]],
    [['E5', 0, 3], ['D5', 3, 1], ['C5', 4, 4]],
  ];
  const range = (a, b) => { const r = []; for (let i = a; i < b; i++) r.push(i); return r; };
  const hookAt = (b, tr = 0) => placeBar(clock, HOOK[b % 4], b, tr);
  // the melody comes back once the brain wakes up (week 2) and on the end card
  const lead = [...range(barOf(s[3]), barOf(s[4])), ...range(barOf(s[6]), Math.floor(bar(DURATION)) - 1)].flatMap((b) => hookAt(b));
  const musicbox = range(barOf(s[4]), barOf(s[5])).flatMap((b) => hookAt(b, 12));

  // ---------- sync gimmicks ----------
  const rng = U.mulberry32(11);
  // hook: the phone feed scrolls: a flick on every 8th note
  const flicks = []; clock.eachStep(0, Math.floor(bar(title)), 8, (t) => { if (t > 0.3 && t < title - 0.6) flicks.push(t); });
  const snatch = sayAt('and you lose') - 0.1; // the phone flies away
  // day 1: phantom buzzes on beats 2 and 4 of every other bar
  const buzzes = []; clock.eachStep(barOf(s[1]), barOf(s[2]), 4, (t, b, st) => { if (t > s[1] + 1.2 && t < s[2] - 0.6 && st % 2 === 1 && b % 2 === 0) buzzes.push(t); });
  // week 1: the clock ticks on every beat, very loud in the empty room
  const ticks = []; clock.eachStep(barOf(s[2]), barOf(s[3]) + 1, 4, (t) => { if (t >= s[2] && t < s[3]) ticks.push(t); });
  // week 2: lightbulb ideas pop on beats 2 and 4
  const bulbs = []; clock.eachStep(barOf(s[3]), barOf(s[4]), 4, (t, b, st) => { if (t > s[3] + 1.2 && t < s[4] - 0.4 && st % 2 === 1) bulbs.push({ t, x: (rng() - 0.5) * 2, y: rng(), midi: [m('F5'), m('A5'), m('C6'), m('E6'), m('G5')][Math.floor(rng() * 5)] }); });
  // day 30: the notification flood: pings accelerate, the counter rolls to 347
  const flood = { t0: s[5] + 1.4, t1: Math.min(s[5] + 4.2, sec[5].end - 1.6), to: 347 };
  const pings = []; for (let k = 0; k < 28; k++) pings.push({ t: flood.t0 + (flood.t1 - flood.t0) * Math.pow(k / 28, 0.7), x: rng(), y: rng(), midi: m('A5') + [0, 4, 7, 12][k % 4] });
  const matter = sayAt('almost none') - 0.1; // they fade to grey

  const markers = { title: { t: title, sync: 'av' } };
  for (let i = 1; i < sec.length; i++) markers['s' + i] = { t: s[i], sync: 'av' };

  const SCORE = {
    FPS, FORMAT, W, H, SAFE, WIDE, DURATION, clock, T, BEAT, BAR, m, chords, chordAt, markers,
    sec, s, secAt, sayAt, STAMPS, title, VO_LINES, subtitles, lead, musicbox, flicks, snatch, buzzes, ticks, bulbs, flood, pings, matter, barOf,
  };
  if (node) module.exports = SCORE; else globalThis.SCORE = SCORE;
})();
