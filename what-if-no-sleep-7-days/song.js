// THE SONG: renders every sound from score.js into out/music.wav.
//   node song.js   (STEMS=1 writes stems, LUFS=-14 masters to YouTube loudness)
const path = require('path');
const { SR, Bus, reverb, pingpong } = require('./engine/audio/dsp');
const I = require('./engine/audio/instruments');
const MIX = require('./engine/audio/mix');
const Genre = require('./engine/audio/genres');
const sc = require('./score');
const { T, BEAT, DURATION, m, ev, clock, dayBar } = sc;

const N = Math.ceil(DURATION * SR);
const bus = () => new Bus(N);
const drums = bus(), bass = bus(), pad = bus(), keys = bus(), lead = bus(), fx = bus(), hits = bus();
const verb = bus(), dly = bus();
const kicks = [];

// ---------- backing: lo-fi on days 1-3, 5-6; day 4 loses its drums (eerie); day 7 is a heavy pulse ----------
const G = (from, to, o = {}) => Genre.play('lofi', { clock, from, to, chordAt: sc.chordAt, buses: { drums, bass, pad, keys }, kicks, ...o });
G(dayBar(1), dayBar(4));
G(dayBar(4), dayBar(5), { drums: false, gain: 0.7 });
G(dayBar(5), dayBar(7));
G(dayBar(7), 25, { drums: false, gain: 0.8 });

// dark pads: under the hook, day 4, day 7 and the record card
const padSpans = [[0, ev.title], [ev.day[4], ev.day[5]], [ev.day[7], ev.collapse - BEAT / 2]];
for (const c of sc.chords) for (const [a, b] of padSpans) {
  const t0 = Math.max(a, c.t0), t1 = Math.min(b, c.t1);
  if (t1 - t0 < 0.1) continue;
  for (const n of c.notes) { const { L, R } = I.padNote(n - 12, t1 - t0, { cutoff: 700, attack: 0.4, release: 0.6, detune: 0.25 }); pad.addStereo(L, R, t0, 0.07); }
}
// soft warm pad under the lullaby ending
for (const c of sc.chords) if (c.t0 >= ev.collapse) for (const n of c.notes) { const { L, R } = I.padNote(n, c.t1 - c.t0, { cutoff: 1400, attack: 0.6, release: 1.6 }); pad.addStereo(L, R, c.t0, 0.06); }

// day 7: a heavy kick on every beat (the pulse of a brain on empty), with a riser into the record card
clock.eachStep(dayBar(7), 25, 4, (t) => { drums.addMono(I.kick({ punch: 1.2, tail: 0.5 }), t, 0.5); kicks.push(t); });
fx.addMono(I.noiseSweep(BAR2(), 300, 6000, { q: 0.8, shape: (x) => x * x, pink: true }), T(23), 0.25);
function BAR2() { return T(25) - T(23) - 0.1; }

// ---------- melody ----------
for (const n of sc.musicbox) { const x = I.musicBox(n.midi); keys.addMono(x, n.t, 0.2); verb.addMono(x, n.t, 0.25); dly.addMono(x, n.t, 0.08); }
const EP = Genre.lead('lofi');
for (const n of sc.lead) { const x = EP(n.midi, n.dur * 0.95); lead.addMono(x, n.t, 0.2); verb.addMono(x, n.t, 0.08); }

// ---------- sync gimmicks ----------
for (const t of sc.ticks) fx.addMono(I.woodTick(1.6), t, 0.16, -0.35); // the wall clock, on every beat
for (const t of sc.hearts) { fx.addMono(I.heartbeat(), t, 0.55); }
for (const t of sc.snaps) { fx.addMono(I.tvClick(), t, 0.3); fx.addMono(I.pop(1400, Math.round(t * 10)), t, 0.15); }
for (const d of sc.drops) { const x = I.marimba(d.midi, { thock: 0 }); keys.addMono(x, d.t, 0.22, d.x / 300); verb.addMono(x, d.t, 0.15); }
for (const s of sc.shadows) { fx.addMono(I.noiseSweep(0.5, 2500, 200, { q: 2, pink: true }), s.t, 0.18, (s.x - 0.5) * 1.4); }
for (const q of sc.questions) fx.addMono(I.pop(q.midi * 22, Math.round(q.t * 13)), q.t, 0.3, q.x / 600);

for (const t of sc.counterTicks) fx.addMono(I.woodTick(2.2), t, 0.12, 0.2);

// ---------- the hits: title, every DAY stamp, the collapse ----------
const stamp = (t, big) => {
  hits.addMono(I.kick({ punch: 1.4, tail: 0.3 }), t, big ? 0.95 : 0.8);
  hits.addMono(I.thud(70, 0.12), t, 0.8);
  if (big) { hits.addMono(I.subBoom(1.6), t, 0.55); hits.addMono(I.crash(18), t, 0.28, 0.2); }
  verb.addMono(I.thud(70, 0.12), t, 0.25);
};
stamp(ev.title, true);
for (let d = 1; d <= 7; d++) stamp(ev.day[d], d === 4 || d === 7);
// the collapse: an 8th of silence, then a soft body-hits-bed thud and the lullaby starts
hits.addMono(I.thud(55, 0.2), ev.collapse, 1.0);
hits.addMono(I.kick({ punch: 1.0, tail: 0.6 }), ev.collapse, 0.7);
// zzz at the end, on beats 1 and 3
clock.eachStep(27, 30, 4, (t, b, s) => { if (s % 2 === 0 && t > ev.collapse + 0.3) fx.addMono(I.pop(900 + s * 120, s + b), t, 0.12); });

// ---------- the voiceover: each line sliced out of assets/voice.mp3 and placed on its scene ----------
const fs = require('fs');
const { spawnSync } = require('child_process');
const voice = bus();
const voDir = path.join(__dirname, 'out', 'vo');
fs.mkdirSync(voDir, { recursive: true });
sc.VO_LINES.forEach((l, i) => {
  const f = path.join(voDir, `line${String(i + 1).padStart(2, '0')}.wav`);
  const s0 = Math.max(0, l.src[0] - sc.VO_PAD[0]), s1 = l.src[1] + sc.VO_PAD[1];
  const r = spawnSync('ffmpeg', ['-v', 'error', '-y', '-ss', String(s0), '-to', String(s1), '-i', path.join(__dirname, 'assets', 'voice.mp3'),
    '-af', `afade=t=in:d=0.03,afade=t=out:st=${(s1 - s0 - 0.08).toFixed(3)}:d=0.08`, '-ar', '48000', f]);
  if (r.status !== 0) throw new Error('could not slice the voice: ' + r.stderr);
  const b = MIX.loadAudio(f, { at: l.at - (l.src[0] - s0), length: DURATION });
  b.mixInto(voice, 1);
});
MIX.duck([drums, bass, pad, keys, lead, fx], voice, { depth: 0.65, attack: 0.03, release: 0.35, threshold: 0.03 });

// ---------- mix ----------
MIX.sidechain([pad, bass], kicks.filter((t) => t >= ev.day[7] && t < ev.record));
const stems = {
  drums, bass, pad, keys, lead, fx, hits, voice,
  verb: reverb(verb, { room: 0.86, damp: 0.35 }),
  dly: pingpong(dly, BEAT * 0.75, 0.35, 3000),
};
const GAIN = { voice: 2.4, drums: 0.9, bass: 0.9, pad: 1.6, keys: 1.0, lead: 1.0, fx: 0.9, hits: 0.9, verb: 1, dly: 1 };
const out = path.join(__dirname, 'out');
const mix = MIX.mixdown(stems, GAIN, { stemDir: process.env.STEMS ? out : null });
MIX.highpass(mix, 24);
MIX.gate(mix, ev.collapse - BEAT / 2, ev.collapse); // held breath before the collapse
MIX.fadeOut(mix, DURATION - 1.8, DURATION);
const M = MIX.master(mix, parseFloat(process.env.DRIVE || '0.8'), undefined, { lufs: process.env.LUFS ? parseFloat(process.env.LUFS) : -14 });
MIX.writeWav(path.join(out, 'music.wav'), mix);
console.log(`wrote out/music.wav (${DURATION.toFixed(2)}s${M.lufs !== undefined ? `, ${M.lufs.toFixed(1)} LUFS` : ''})`);
