// THE SCORE: "What if you didn't sleep for 7 days?" (pilot episode)
// Single source of truth for music AND picture. Every visual beat is an event here.
(function () {
  const node = typeof require !== 'undefined';
  const U = node ? require('./engine/util') : globalThis.U;
  const MU = node ? require('./engine/music') : globalThis.MUSIC;
  const { m, makeClock, placeBar, makeChords } = MU;

  const FPS = 30;
  const FORMAT = U.pickFormat('9:16');
  const [W, H] = U.formatSize(FORMAT);
  const SAFE = U.safeArea(W, H);
  const WIDE = W / H > 1.2;
  const clock = makeClock({ bpm: 90, offset: 0.5 }); // 1 beat = 0.667s, 1 bar = 2.667s
  const { T, BEAT } = clock;
  const BAR = BEAT * 4;

  // ---------- structure (in bars) ----------
  const DAY0 = 4, DAYLEN = 3; // day d starts at bar DAY0 + (d-1)*DAYLEN
  const dayBar = (d) => DAY0 + (d - 1) * DAYLEN;
  const ev = {
    title: T(2),
    day: [null, ...[1, 2, 3, 4, 5, 6, 7].map((d) => T(dayBar(d)))],
    record: T(25),
    collapse: T(27),
    end: T(30),
  };
  const DURATION = ev.end + 2.2;

  const S = {
    hook: [0, ev.title],
    title: [ev.title, ev.day[1]],
    day1: [ev.day[1], ev.day[2]], day2: [ev.day[2], ev.day[3]], day3: [ev.day[3], ev.day[4]],
    day4: [ev.day[4], ev.day[5]], day5: [ev.day[5], ev.day[6]], day6: [ev.day[6], ev.day[7]],
    day7: [ev.day[7], ev.record],
    record: [ev.record, ev.collapse],
    sleep: [ev.collapse, DURATION],
  };
  const dayAt = (t) => { for (let d = 7; d >= 1; d--) if (t >= ev.day[d]) return t < ev.record ? d : 0; return 0; };

  // ---------- harmony: D minor lo-fi loop ----------
  const prog = ['Dm7', 'Bbmaj7', 'Gm7', 'A7'];
  const rows = [];
  for (let b = 0; b < 30; b++) rows.push([b, 0, 4, prog[b % 4]]);
  const { chords, chordAt } = makeChords(clock, {
    Dm7: { notes: ['F3', 'A3', 'C4', 'D4'], bass: 'D2' },
    Bbmaj7: { notes: ['F3', 'A3', 'Bb3', 'D4'], bass: 'Bb1' },
    Gm7: { notes: ['F3', 'Bb3', 'D4', 'G4'], bass: 'G1' },
    A7: { notes: ['E3', 'G3', 'C#4', 'E4'], bass: 'A1' },
  }, rows);

  // ---------- the hook (8th-note grid) ----------
  const HOOK = [
    [['A4', 0, 2], ['F4', 2, 1], ['A4', 3, 1], ['D5', 4, 3], ['C5', 7, 1]],
    [['D5', 0, 2], ['F5', 2, 2], ['E5', 4, 2], ['D5', 6, 2]],
    [['Bb4', 0, 2], ['D5', 2, 1], ['F5', 3, 1], ['E5', 4, 3], ['D5', 7, 1]],
    [['C#5', 0, 3], ['E5', 3, 1], ['A4', 4, 4]],
  ];
  const hookAt = (bar, tr = 0) => placeBar(clock, HOOK[bar % 4], bar, tr);
  const range = (a, b) => { const r = []; for (let i = a; i < b; i++) r.push(i); return r; };
  // music box: the eerie intro (hook bars 0-1) and the lullaby ending (27-29)
  const musicbox = [...range(0, 4), ...range(25, 27), ...range(27, 30)].flatMap((b) => hookAt(b, 12));
  // e-piano lead: days 1-3 and 5-6 (it goes missing on the scary day 4 and the broken day 7)
  const lead = [...range(5, 7), ...range(8, 10), ...range(11, 13), ...range(17, 19), ...range(20, 22)].flatMap((b) => hookAt(b));

  // ---------- sync gimmicks ----------
  // 1) the wall clock: its second hand ticks on every beat, and you hear each tick
  const ticks = [];
  clock.eachStep(DAY0, 25, 4, (t) => ticks.push(t));
  // 2) heartbeat: the hook (scary) and days 4 + 7 (every beat on day 7)
  const hearts = [];
  clock.eachStep(0, 2, 4, (t, b, s) => { if (s % 2 === 0) hearts.push(t); });
  clock.eachStep(dayBar(4), dayBar(5), 4, (t, b, s) => { if (s % 2 === 0) hearts.push(t); });
  clock.eachStep(dayBar(7), 25, 4, (t) => hearts.push(t));
  // 3) day 2 microsleeps: the eyes sink, then SNAP open on a click
  const snaps = [T(dayBar(2) + 1, 0), T(dayBar(2) + 1, 2), T(dayBar(2) + 2, 0), T(dayBar(2) + 2, 2.5)];
  // 4) day 3: the little rain cloud: every drop is a note (8ths, falling, seeded)
  const rng = U.mulberry32(7);
  const drops = [];
  clock.eachStep(dayBar(3), dayBar(4), 8, (t, b, s) => {
    if (b === dayBar(3) && s < 3) return;
    if (b === dayBar(4) - 1 && s > 5) return; // keep the moment before DAY 4 clear
    if (rng() < 0.75) drops.push({ t, x: (rng() - 0.5) * 120, midi: [m('A5'), m('F5'), m('D5'), m('C5'), m('A4')][Math.floor(rng() * 5)] });
  });
  // 5) day 4: shadow people appear on the heartbeats
  const shadows = [
    { t: T(dayBar(4), 2), x: 0.17, s: 1.0 }, { t: T(dayBar(4) + 1, 0), x: 0.88, s: 1.1 },
    { t: T(dayBar(4) + 1, 2), x: 0.30, s: 0.85 }, { t: T(dayBar(4) + 2, 0), x: 0.72, s: 0.95 },
  ];
  // 6) day 5: question marks pop on beats 2 and 4
  const questions = [];
  clock.eachStep(dayBar(5), dayBar(6), 4, (t, b, s) => { if (s % 2 === 1) questions.push({ t, x: (rng() - 0.5) * 520, y: -rng() * 160, rot: (rng() - 0.5) * 0.6, midi: m('C6') + Math.floor(rng() * 8) }); });

  // 7) the record card: an hours counter rolls 0 -> 264 with a tick for every 8 hours
  const counter = { t0: T(25, 0.5), t1: T(25, 3), to: 264 };
  const counterTicks = []; for (let h = 8; h <= 264; h += 8) counterTicks.push(counter.t0 + (counter.t1 - counter.t0) * Math.pow(h / 264, 0.6));

  // ---------- named moments ----------
  const markers = { title: { t: ev.title, sync: 'av' } };
  for (let d = 1; d <= 7; d++) markers['day' + d] = { t: ev.day[d], sync: 'av' };
  markers.record = ev.record;
  markers.collapse = { t: ev.collapse, sync: 'av' };

  // ---------- the voiceover (assets/voice.mp3, ElevenLabs) ----------
  // src = [start, end] of each line inside the voice file (found from its pauses);
  // at = where the line starts in the film. Subtitles follow the voice exactly.
  const VO_LINES = [
    { src: [0.00, 3.30], at: 0.80, text: 'By day four… you start seeing things that aren\'t there.' },
    { src: [4.14, 6.87], at: 6.00, text: 'What if you didn\'t sleep… for seven days?' },
    { src: [7.80, 13.44], at: ev.day[1] + 0.15, text: 'Day one. You feel slow and clumsy. Your reactions are as bad as someone who\'s had a few drinks.' },
    { src: [14.17, 20.17], at: ev.day[2] + 0.15, text: 'Day two. Microsleeps begin. Your brain switches off for a few seconds… and you don\'t even notice.' },
    { src: [20.82, 26.84], at: ev.day[3] + 0.15, text: 'Day three. Your mood crashes. Tiny things make you angry… or make you cry.' },
    { src: [27.54, 32.56], at: ev.day[4] + 0.15, text: 'Day four. The walls seem to breathe… and the shadows start to look like people.' },
    { src: [33.22, 38.56], at: ev.day[5] + 0.15, text: 'Day five. Your memory breaks. What did you do an hour ago? No idea.' },
    { src: [39.20, 45.30], at: ev.day[6] + 0.15, text: 'Day six. Your hands shake, your words slur, and your body struggles to fight off germs.' },
    { src: [45.84, 50.59], at: ev.day[7] + 0.15, text: 'Day seven. Confusion. Paranoia. Your brain is running on empty.' },
    { src: [51.12, 55.63], at: ev.record + 0.25, text: 'The record? About eleven days. And doctors say: never try it.' },
    { src: [56.12, 61.57], at: ev.collapse + 0.9, text: 'So… how long could YOU last? Tell me in the comments. And subscribe for more What If.' },
  ];
  const VO_PAD = [0.06, 0.2]; // a breath before, a tail after each slice
  VO_LINES.forEach((l) => { l.dur = l.src[1] - l.src[0]; l.end = l.at + l.dur; });
  const subtitles = VO_LINES.map((l, i) => {
    const next = VO_LINES[i + 1];
    const hold = Math.min(l.end + 0.9, next ? next.at - 0.2 : DURATION - 1);
    return { t: l.at, end: hold, text: l.text };
  });
  const DAYTXT = ['', 'Feeling slow', 'Microsleeps', 'Mood crash', 'Hallucinations', 'Memory fails', 'Body breaks down', 'Running on empty'];

  const SCORE = {
    FPS, FORMAT, W, H, SAFE, WIDE, DURATION, clock, T, BEAT, BAR, S, m, chords, chordAt, HOOK, ev, markers,
    dayBar, dayAt, DAY0, DAYLEN, musicbox, lead, ticks, hearts, snaps, drops, shadows, questions, subtitles, DAYTXT, counter, counterTicks, VO_LINES, VO_PAD,
  };
  if (node) module.exports = SCORE; else globalThis.SCORE = SCORE;
})();
