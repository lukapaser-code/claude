// THE SCORE: "What If You Fell Into a Black Hole?" (Short 4). Timing from the voice (timing.js).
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
  const clock = makeClock({ bpm: 88, offset: 0.4 });
  const { T, BEAT } = clock;
  const BAR = BEAT * 4;

  // sections: 0 hook, 1 SMALL HOLE (spaghetti), 2 GIANT HOLE, 3 FRIENDS' VIEW, 4 YOUR VIEW, 5 end card
  const L = EP.layout({ clock, timing: TIMING, extra: { 1: 0.9, 5: 0.4 } });
  const { sec, DURATION, VO_LINES, subtitles, secAt, sayAt } = L;
  const s = sec.map((x) => x.t0);
  const STAMPS = [null, ['SMALL HOLE', 'SPAGHETTIFICATION'], ['GIANT HOLE', 'YOU FEEL NOTHING'], ['THEIR VIEW', 'YOU FREEZE'], ['YOUR VIEW', 'NO WAY BACK']];
  const title = sayAt('Why?') - 0.2;
  const bar = (t) => (t - clock.T(0)) / BAR;
  const barOf = (t) => Math.round(bar(t));
  const range = (a, b) => { const r = []; for (let i = a; i < b; i++) r.push(i); return r; };

  // ---------- harmony: C minor, deep space ----------
  const prog = ['Cm9', 'Abmaj7', 'Fm9', 'G7'];
  const NB = Math.ceil(bar(DURATION)) + 1;
  const rows = []; for (let b = 0; b < NB; b++) rows.push([b, 0, 4, prog[b % 4]]);
  const { chords, chordAt } = makeChords(clock, {
    Cm9: { notes: ['Eb3', 'G3', 'Bb3', 'D4'], bass: 'C2' },
    Abmaj7: { notes: ['Eb3', 'G3', 'Ab3', 'C4'], bass: 'Ab1' },
    Fm9: { notes: ['Ab3', 'C4', 'Eb4', 'G4'], bass: 'F1' },
    G7: { notes: ['F3', 'B3', 'D4', 'G4'], bass: 'G1' },
  }, rows);
  const HOOK = [
    [['G4', 0, 2], ['C5', 2, 2], ['Eb5', 4, 3], ['D5', 7, 1]],
    [['C5', 0, 3], ['G4', 3, 1], ['Ab4', 4, 4]],
    [['Ab4', 0, 2], ['C5', 2, 1], ['Eb5', 3, 1], ['G5', 4, 3], ['F5', 7, 1]],
    [['D5', 0, 3], ['B4', 3, 1], ['G4', 4, 4]],
  ];
  const hookAt = (b, tr = 0) => placeBar(clock, HOOK[b % 4], b, tr);
  const lead = [...range(barOf(s[2]), barOf(s[3])), ...range(barOf(s[5]), Math.floor(bar(DURATION)) - 1)].flatMap((b) => hookAt(b));

  // ---------- sync gimmicks ----------
  // the stretch: the kid gets longer on every 8th note, with a rising boing
  const stretch = []; clock.eachStep(barOf(s[1]), barOf(s[2]), 8, (t) => { const t0 = sayAt('stretches you'); if (t > t0 - 0.2 && t < s[2] - 0.4) stretch.push(t); });
  // their view: the friends' clock ticks slower and slower (each tick gap x1.35)
  const slowTicks = []; { let t = s[3] + 0.5, g = BEAT / 2; while (t < s[4] - 0.3) { slowTicks.push(t); t += g; g *= 1.3; } }
  const frozen = sayAt('frozen at the edge');
  // your view: the crossing
  const cross = sayAt('You cross the edge') + 0.2;

  const markers = { title: { t: title, sync: 'av' } };
  for (let i = 1; i < sec.length; i++) markers['s' + i] = { t: s[i], sync: 'av' };

  const SCORE = {
    FPS, FORMAT, W, H, SAFE, WIDE, DURATION, clock, T, BEAT, BAR, m, chords, chordAt, markers,
    sec, s, secAt, sayAt, STAMPS, title, VO_LINES, subtitles, lead, stretch, slowTicks, frozen, cross, barOf,
  };
  if (node) module.exports = SCORE; else globalThis.SCORE = SCORE;
})();
