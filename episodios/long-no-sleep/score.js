// THE SCORE: "What If You Didn't Sleep for 7 Days? (Hour by Hour)" — the long video (16:9, ~8 min).
// One section per voice paragraph (timing.js); PLAN says which scene each paragraph uses and which ones open with a stamp.
(function () {
  const node = typeof require !== 'undefined';
  const U = node ? require('./engine/util') : globalThis.U;
  const MU = node ? require('./engine/music') : globalThis.MUSIC;
  const TIMING = node ? require('./timing') : globalThis.TIMING;
  const EP = node ? require('./kit/episode') : globalThis.EPISODE;
  const { m, makeClock, placeBar, makeChords } = MU;

  const FPS = 30;
  const FORMAT = U.pickFormat('16:9');
  const [W, H] = U.formatSize(FORMAT);
  const SAFE = U.safeArea(W, H);
  const WIDE = W / H > 1.2;
  const clock = makeClock({ bpm: 90, offset: 0.5 });
  const { T, BEAT } = clock;
  const BAR = BEAT * 4;

  // paragraph -> [scene, stamp, sub-line, fatigue 0..1, chapter title for YouTube]
  const PLAN = [
    ['hook'], ['brain', 'SLEEP PRESSURE', 'ADENOSINE', 0, 'Why you even sleep'], ['clean'], ['title'],
    ['room', 'HOUR 16', 'A NORMAL DAY', 0.05, 'Hour 16 to 24'], ['test', 'HOUR 19', 'LIKE A FEW DRINKS', 0.12], ['room', 'HOUR 24', 'ONE FULL DAY', 0.2],
    ['sunrise', 'THE SECOND WIND', 'A TRAP', 0.2, 'The second wind'], ['sunrise'], ['crash'],
    ['room', 'DAY 2', '48 HOURS', 0.35, 'Day 2: microsleeps'], ['book'], ['car'], ['junk'],
    ['room', 'DAY 3', '72 HOURS', 0.5, 'Day 3: the mood crash'], ['brains'], ['room'],
    ['room', 'DAY 4', '96 HOURS', 0.65, 'Day 4: the hallucinations'], ['shadows'], ['shadows'],
    ['room', 'DAY 5', 'MEMORY BREAKS', 0.75, 'Days 5 and 6: the body'], ['germs', 'DAY 6', 'BODY BREAKS DOWN', 0.85], ['day7', 'DAY 7', 'RUNNING ON EMPTY', 1],
    ['record', 'THE RECORD', '1963', 0, 'Day 7 and the real record'], ['record'], ['record'], ['record'],
    ['sleep', 'RECOVERY', 'FINALLY ASLEEP', 0, 'When you finally sleep'], ['sleep'], ['debt'],
    ['six', '6 HOURS A NIGHT?', 'THE BIG MISTAKE', 0, 'Can you get used to less sleep?'], ['six'], ['six'], ['six'], ['nap'],
    ['dolphin', 'ANIMALS THAT CHEAT', 'HALF-BRAIN SLEEP', 0, 'Animals that cheat'], ['bird'], ['human'],
    ['takeaway', 'THE TAKEAWAY', 'SLEEP IS NOT OPTIONAL', 0, 'The takeaway'], ['takeaway'], ['takeaway'], ['end'],
  ];
  const extra = {}; PLAN.forEach((p, i) => { if (i && p[1]) extra[i] = 0.7; });
  const L = EP.layout({ clock, timing: TIMING, extra, tail: 3 });
  const { sec, DURATION, VO_LINES, subtitles, secAt, sayAt } = L;
  if (sec.length !== PLAN.length) throw new Error(`script has ${sec.length} paragraphs, plan has ${PLAN.length}`);
  const s = sec.map((x) => x.t0);
  sec.forEach((x, i) => { const p = PLAN[i]; x.scene = p[0]; x.stamp = p[1] || null; x.sub = p[2] || ''; x.chapter = p[4] || null; });
  // fatigue carries forward until the next paragraph that sets it
  let f = 0; sec.forEach((x, i) => { if (PLAN[i][3] !== undefined) f = PLAN[i][3]; x.f = f; });
  // the stamp a paragraph shows: its own, or the last one in its chapter
  let st = null; sec.forEach((x) => { if (x.stamp) st = { t: x.t0, text: x.stamp, sub: x.sub }; if (x.chapter) st = x.stamp ? st : null; x.stampOn = st; });
  const hits = sec.filter((x) => x.stamp).map((x) => x.t0);
  const sceneSpan = (name) => { const xs = sec.filter((x) => x.scene === name); return [xs[0].t0, xs[xs.length - 1].t1]; };
  const bar = (t) => (t - clock.T(0)) / BAR;
  const barOf = (t) => Math.round(bar(t));
  const range = (a, b) => { const r = []; for (let i = a; i < b; i++) r.push(i); return r; };

  // ---------- harmony: the pilot's D minor loop ----------
  const prog = ['Dm7', 'Bbmaj7', 'Gm7', 'A7'];
  const NB = Math.ceil(bar(DURATION)) + 1;
  const rows = []; for (let b = 0; b < NB; b++) rows.push([b, 0, 4, prog[b % 4]]);
  const { chords, chordAt } = makeChords(clock, {
    Dm7: { notes: ['F3', 'A3', 'C4', 'D4'], bass: 'D2' },
    Bbmaj7: { notes: ['F3', 'A3', 'Bb3', 'D4'], bass: 'Bb1' },
    Gm7: { notes: ['F3', 'Bb3', 'D4', 'G4'], bass: 'G1' },
    A7: { notes: ['E3', 'G3', 'C#4', 'E4'], bass: 'A1' },
  }, rows);
  const HOOK = [
    [['A4', 0, 2], ['F4', 2, 1], ['A4', 3, 1], ['D5', 4, 3], ['C5', 7, 1]],
    [['D5', 0, 2], ['F5', 2, 2], ['E5', 4, 2], ['D5', 6, 2]],
    [['Bb4', 0, 2], ['D5', 2, 1], ['F5', 3, 1], ['E5', 4, 3], ['D5', 7, 1]],
    [['C#5', 0, 3], ['E5', 3, 1], ['A4', 4, 4]],
  ];
  const hookAt = (b, tr = 0) => placeBar(clock, HOOK[b % 4], b, tr);
  // the melody plays under the lighter chapters only (it would fight a long voiceover)
  const melodySpans = [sceneSpan('title'), [s[7], s[10]], [s[27], s[30]], [s[35], s[38]], [s[41], DURATION - 2]];
  const lead = melodySpans.flatMap(([a, b]) => range(Math.ceil(bar(a)), Math.floor(bar(b)))).flatMap((b) => hookAt(b));
  const darkSpans = [[0, s[1]], [s[17], s[23]]];
  const musicbox = [...darkSpans, [s[27], s[29]]].flatMap(([a, b]) => range(Math.ceil(bar(a)), Math.floor(bar(b)))).flatMap((b) => hookAt(b, 12));

  // ---------- sync gimmicks ----------
  const rng = U.mulberry32(9);
  const eachIn = (a, b, div, fn) => clock.eachStep(Math.floor(bar(a)), Math.ceil(bar(b)), div, (t, bb, k) => { if (t >= a && t < b) fn(t, bb, k); });
  const ticks = []; eachIn(s[4], s[23], 4, (t) => ticks.push(t)); // the wall clock in the room, every beat
  const sandbags = []; eachIn(s[1] + 1, s[2] - 0.3, 4, (t, b, k) => { if (k % 2 === 0) sandbags.push(t); }); // adenosine piles up
  const sweeps = []; eachIn(s[2] + 0.6, s[3] - 0.3, 8, (t) => sweeps.push(t)); // the cleaning crew
  const snaps = []; eachIn(s[11] + 1.5, s[12] - 0.5, 4, (t, b, k) => { if (k === 0 && b % 2 === 0) snaps.push(t); }); // microsleep snaps
  const hearts = []; eachIn(s[17], s[20], 4, (t, b, k) => { if (k % 2 === 0) hearts.push(t); }); eachIn(s[22], s[23], 4, (t) => hearts.push(t));
  const shadows = []; eachIn(s[18] + 0.6, s[20] - 1, 4, (t, b, k) => { if (k === 1 && shadows.length < 6) shadows.push({ t, x: [0.12, 0.88, 0.25, 0.75, 0.05, 0.95][shadows.length], s: 0.85 + rng() * 0.3 }); });
  const germs = []; eachIn(s[21] + 0.8, s[22] - 1, 8, (t) => { if (germs.length < 10 && rng() < 0.5) germs.push({ t, x: rng(), y: rng() }); });
  const counter = { t0: sayAt('two hundred and sixty-four') - 0.3, t1: sayAt('two hundred and sixty-four') + 2.2, to: 264 };
  const counterTicks = []; for (let h = 8; h <= 264; h += 8) counterTicks.push(counter.t0 + (counter.t1 - counter.t0) * Math.pow(h / 264, 0.6));
  const sunrise = sayAt('when the sun comes up');
  const crash = sayAt('it all lands on you') - 0.1;
  const dolphinSwap = []; eachIn(s[35] + 1, s[36] - 0.5, 4, (t, b, k) => { if (k === 0 && b % 2 === 0) dolphinSwap.push(t); });

  const markers = {};
  sec.forEach((x, i) => { if (x.stamp) markers['s' + i] = { t: x.t0, sync: 'av' }; });
  // YouTube chapters (first must be 0:00)
  const chapters = [{ t: 0, title: 'Intro' }, ...sec.filter((x) => x.chapter).map((x) => ({ t: x.t0, title: x.chapter }))];

  const SCORE = {
    FPS, FORMAT, W, H, SAFE, WIDE, DURATION, clock, T, BEAT, BAR, m, chords, chordAt, markers, chapters,
    sec, s, secAt, sayAt, hits, VO_LINES, subtitles, lead, musicbox, darkSpans, ticks, sandbags, sweeps, snaps, hearts, shadows, germs, counter, counterTicks, sunrise, crash, dolphinSwap, barOf, sceneSpan,
  };
  if (node) module.exports = SCORE; else globalThis.SCORE = SCORE;
})();
