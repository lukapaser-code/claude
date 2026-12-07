// THE SCORE: "What If the Moon Disappeared Tonight?" (Short 3). Timing from the voice (timing.js).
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
  const clock = makeClock({ bpm: 84, offset: 0.4 });
  const { T, BEAT } = clock;
  const BAR = BEAT * 4;

  // sections: 0 hook (the Moon vanishes), 1 NIGHTS, 2 TIDES, 3 SEASONS, 4 end card
  const L = EP.layout({ clock, timing: TIMING, extra: { 1: 0.9, 4: 0.4 } });
  const { sec, DURATION, VO_LINES, subtitles, secAt, sayAt } = L;
  const s = sec.map((x) => x.t0);
  const STAMPS = [null, ['NIGHTS', 'ALWAYS PITCH BLACK'], ['TIDES', 'ABOUT 1/3 AS BIG'], ['SEASONS', 'EARTH STARTS TO WOBBLE']];
  const bar = (t) => (t - clock.T(0)) / BAR;
  const barOf = (t) => Math.round(bar(t));
  const range = (a, b) => { const r = []; for (let i = a; i < b; i++) r.push(i); return r; };
  // the Moon vanishes on the downbeat right after "vanishes tonight"
  const poof = clock.T(Math.ceil(bar(sayAt('vanishes tonight') + 0.6)));
  const title = sayAt('Why?') - 0.2;

  // ---------- harmony: A minor, spacey ----------
  const prog = ['Am9', 'Fmaj7', 'Cmaj7', 'G6'];
  const NB = Math.ceil(bar(DURATION)) + 1;
  const rows = []; for (let b = 0; b < NB; b++) rows.push([b, 0, 4, prog[b % 4]]);
  const { chords, chordAt } = makeChords(clock, {
    Am9: { notes: ['C3', 'G3', 'B3', 'E4'], bass: 'A1' },
    Fmaj7: { notes: ['C3', 'E3', 'A3', 'F4'], bass: 'F1' },
    Cmaj7: { notes: ['E3', 'G3', 'B3', 'C4'], bass: 'C2' },
    G6: { notes: ['D3', 'G3', 'B3', 'E4'], bass: 'G1' },
  }, rows);
  const HOOK = [
    [['E5', 0, 3], ['A5', 3, 1], ['G5', 4, 2], ['E5', 6, 2]],
    [['C5', 0, 2], ['E5', 2, 2], ['A4', 4, 4]],
    [['G4', 0, 2], ['C5', 2, 1], ['E5', 3, 1], ['G5', 4, 3], ['E5', 7, 1]],
    [['D5', 0, 3], ['B4', 3, 1], ['G4', 4, 4]],
  ];
  const hookAt = (b, tr = 0) => placeBar(clock, HOOK[b % 4], b, tr);
  const musicbox = range(0, barOf(poof)).flatMap((b) => hookAt(b, 12));
  const lead = [...range(barOf(s[2]), barOf(s[3])), ...range(barOf(s[4]), Math.floor(bar(DURATION)) - 1)].flatMap((b) => hookAt(b));

  // ---------- sync gimmicks ----------
  const rng = U.mulberry32(3);
  // nights: fireflies / stars twinkle on 8ths, animal eyes blink in the dark on beat 3
  const twinkles = []; clock.eachStep(barOf(s[1]), barOf(s[2]), 8, (t) => { if (t > s[1] + 0.5 && t < s[2] - 0.3 && rng() < 0.55) twinkles.push({ t, x: rng(), y: rng(), midi: [m('A5'), m('C6'), m('E6'), m('G6'), m('B5')][Math.floor(rng() * 5)] }); });
  const eyes = []; clock.eachStep(barOf(s[1]), barOf(s[2]), 4, (t, b, st) => { if (t > sayAt('Bad for') - 0.2 && t < s[2] - 0.3 && st === 2) eyes.push({ t, x: rng(), y: rng() }); });
  // tides: one tide cycle per bar (a wave in, a wave out); after "shrink" they're a third as big
  const shrink = sayAt('tides shrink');
  const waves = []; clock.eachStep(barOf(s[2]), barOf(s[3]), 4, (t, b, st) => { if (t >= s[2] && st % 2 === 0) waves.push(t); });
  // seasons: the Earth's tilt swings; a summer and a winter on every other bar
  const swings = []; clock.eachStep(barOf(s[3]), barOf(s[4]), 4, (t, b, st) => { if (t >= s[3] + 0.4 && st === 0) swings.push(t); });

  const markers = { poof: { t: poof, sync: 'av' }, title: { t: title, sync: 'av' } };
  for (let i = 1; i < sec.length; i++) markers['s' + i] = { t: s[i], sync: 'av' };

  const SCORE = {
    FPS, FORMAT, W, H, SAFE, WIDE, DURATION, clock, T, BEAT, BAR, m, chords, chordAt, markers,
    sec, s, secAt, sayAt, STAMPS, title, poof, VO_LINES, subtitles, lead, musicbox, twinkles, eyes, shrink, waves, swings, barOf,
  };
  if (node) module.exports = SCORE; else globalThis.SCORE = SCORE;
})();
