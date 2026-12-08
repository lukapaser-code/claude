// EPISODE LAYOUT (node + browser): turns timing.js (from vo-prep) into the film's timeline.
// Every paragraph of the voice gets its own section; sections start on a beat so the
// stamp hits land in time with the music, and the voice line starts just after the hit.
(function () {
  function layout({ clock, timing, start = 0.8, gap = 0.3, lead = 0.25, tail = 2.6, extra = {} }) {
    const BEAT = clock.BEAT;
    const snap = (t) => clock.T(0) + Math.ceil((t - clock.T(0)) / BEAT - 1e-6) * BEAT;
    const sec = [];
    let cursor = start;
    timing.lines.forEach((l, i) => {
      // section i starts on the first beat after the previous line (plus extra breathing room for that section)
      const want = i === 0 ? 0 : cursor + gap + (extra[i] || 0);
      const t0 = i === 0 ? 0 : snap(want - lead);
      const at = i === 0 ? start : t0 + lead;
      sec.push({ i, t0, at, dur: l.dur, end: at + l.dur, text: l.text, src: l.src, sents: l.sents });
      cursor = at + l.dur;
    });
    sec.forEach((s, i) => { s.t1 = i < sec.length - 1 ? sec[i + 1].t0 : s.end + tail; });
    const DURATION = sec[sec.length - 1].t1;
    const VO_LINES = sec.map((s) => ({ src: s.src, at: s.at, text: s.text, dur: s.dur, end: s.end }));
    // subtitles: one sentence at a time, held until the next one starts
    const subs = [];
    sec.forEach((s) => s.sents.forEach((x) => subs.push({ t: s.at + x.t, end: s.at + x.end, text: x.text })));
    subs.forEach((x, i) => { const n = subs[i + 1]; x.end = Math.min(x.end + 0.6, n ? n.t - 0.05 : DURATION - 0.8); });
    const secAt = (t) => { let r = 0; for (const s of sec) if (t >= s.t0) r = s.i; return r; };
    // the time a given word/phrase is spoken (approx. by word position inside its sentence)
    const sayAt = (phrase) => {
      const q = phrase.toLowerCase();
      for (const s of sec) for (const x of s.sents) {
        const k = x.text.toLowerCase().indexOf(q);
        if (k >= 0) return s.at + x.t + (x.end - x.t) * (k / Math.max(1, x.text.length));
      }
      throw new Error('phrase not in the script: ' + phrase);
    };
    return { sec, DURATION, VO_LINES, subtitles: subs, secAt, sayAt };
  }
  const EPISODE = { layout };
  if (typeof module !== 'undefined') module.exports = EPISODE; else globalThis.EPISODE = EPISODE;
})();
