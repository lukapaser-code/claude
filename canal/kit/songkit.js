// SONGKIT (node): the shared soundtrack recipe of the channel.
//   const SK = require('./kit/songkit'); const s = SK.start(dir, score); ... add gimmicks to s.fx ...; SK.finish(s, opts)
// start(): buses + a genre backing over every section (opts.plan: [{ from, to, drums, gain }] in bars)
// finish(): hits on every stamp, the voice sliced line by line from assets/voice.mp3, ducking, mastering to -14 LUFS.
const path = require('path'), fs = require('fs');
const { spawnSync } = require('child_process');

function start(dir, sc, opt = {}) {
  const { SR, Bus, reverb, pingpong } = require(path.join(dir, 'engine/audio/dsp'));
  const I = require(path.join(dir, 'engine/audio/instruments'));
  const MIX = require(path.join(dir, 'engine/audio/mix'));
  const Genre = require(path.join(dir, 'engine/audio/genres'));
  const N = Math.ceil(sc.DURATION * SR);
  const bus = () => new Bus(N);
  const s = { dir, sc, SR, I, MIX, Genre, reverb, pingpong, kicks: [], bus };
  for (const k of ['drums', 'bass', 'pad', 'keys', 'lead', 'fx', 'hits', 'verb', 'dly', 'voice']) s[k] = bus();
  const genre = opt.genre || 'lofi';
  for (const p of opt.plan || []) {
    Genre.play(genre, { clock: sc.clock, from: p.from, to: p.to, chordAt: sc.chordAt, buses: { drums: s.drums, bass: s.bass, pad: s.pad, keys: s.keys }, kicks: s.kicks, drums: p.drums !== false, gain: p.gain ?? 1 });
  }
  // soft pads under the given spans (seconds)
  for (const [a, b, o = {}] of opt.pads || []) for (const c of sc.chords) {
    const t0 = Math.max(a, c.t0), t1 = Math.min(b, c.t1);
    if (t1 - t0 < 0.1) continue;
    for (const n of c.notes) { const { L, R } = I.padNote(n + (o.oct || 0), t1 - t0, { cutoff: o.cutoff || 900, attack: 0.4, release: 0.8, detune: o.detune || 0.15 }); s.pad.addStereo(L, R, t0, o.gain || 0.06); }
  }
  return s;
}

function hit(s, t, big) {
  const { I } = s;
  s.hits.addMono(I.kick({ punch: 1.4, tail: 0.3 }), t, big ? 0.95 : 0.8);
  s.hits.addMono(I.thud(70, 0.12), t, 0.8);
  if (big) { s.hits.addMono(I.subBoom(1.6), t, 0.55); s.hits.addMono(I.crash(18), t, 0.28, 0.2); }
  s.verb.addMono(I.thud(70, 0.12), t, 0.25);
}

function finish(s, opt = {}) {
  const { sc, MIX, dir } = s;
  const voiceFile = path.join(dir, 'assets', 'voice.mp3');
  if (fs.existsSync(voiceFile)) {
    const voDir = path.join(dir, 'out', 'vo');
    fs.mkdirSync(voDir, { recursive: true });
    const PAD = [0.06, 0.2];
    sc.VO_LINES.forEach((l, i) => {
      const f = path.join(voDir, `line${String(i + 1).padStart(2, '0')}.wav`);
      const s0 = Math.max(0, l.src[0] - PAD[0]), s1 = l.src[1] + PAD[1];
      const r = spawnSync('ffmpeg', ['-v', 'error', '-y', '-ss', String(s0), '-to', String(s1), '-i', voiceFile,
        '-af', `afade=t=in:d=0.03,afade=t=out:st=${(s1 - s0 - 0.08).toFixed(3)}:d=0.08`, '-ar', '48000', f]);
      if (r.status !== 0) throw new Error('could not slice the voice: ' + r.stderr);
      MIX.loadAudio(f, { at: l.at - (l.src[0] - s0), length: sc.DURATION }).mixInto(s.voice, 1);
    });
    MIX.duck([s.drums, s.bass, s.pad, s.keys, s.lead, s.fx], s.voice, { depth: 0.65, attack: 0.03, release: 0.35, threshold: 0.03 });
  } else console.log('(no assets/voice.mp3 yet: music only)');
  // gates silence the music only (never the voice): a held breath before a hit
  for (const [a, b] of opt.gates || []) for (const k of ['drums', 'bass', 'pad', 'keys', 'lead', 'fx', 'verb', 'dly']) MIX.gate(s[k], a, b);
  const stems = {
    drums: s.drums, bass: s.bass, pad: s.pad, keys: s.keys, lead: s.lead, fx: s.fx, hits: s.hits, voice: s.voice,
    verb: s.reverb(s.verb, { room: 0.86, damp: 0.35 }),
    dly: s.pingpong(s.dly, sc.BEAT * 0.75, 0.35, 3000),
  };
  const GAIN = { voice: 2.4, drums: 0.9, bass: 0.9, pad: 1.6, keys: 1.0, lead: 1.0, fx: 0.9, hits: 0.9, verb: 1, dly: 1, ...(opt.gain || {}) };
  const out = path.join(dir, 'out');
  fs.mkdirSync(out, { recursive: true });
  const mix = MIX.mixdown(stems, GAIN, { stemDir: process.env.STEMS ? out : null });
  MIX.highpass(mix, 24);
  MIX.fadeOut(mix, sc.DURATION - 1.8, sc.DURATION);
  const M = MIX.master(mix, 0.8, undefined, { lufs: -14 });
  MIX.writeWav(path.join(out, 'music.wav'), mix);
  console.log(`wrote out/music.wav (${sc.DURATION.toFixed(2)}s${M.lufs !== undefined ? `, ${M.lufs.toFixed(1)} LUFS` : ''})`);
}

module.exports = { start, hit, finish };
