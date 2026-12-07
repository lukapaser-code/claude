// THE FILM: "What If You Didn't Sleep for 7 Days? (Hour by Hour)" — long video, 16:9. Pure function of t.
(function () {
  const U = globalThis.U, G = globalThis.G, S = globalThis.SCORE, Studio = globalThis.Studio, Subs = globalThis.Subs, Data = globalThis.Data, K = globalThis.KIT;
  const { clamp, lerp, ease, pulse } = U;
  const { SW, SH, SAFE, FLOOR, KX, KY, KS, INK, YEL, RED, kid, room, lastBefore, mix } = K;
  const s = S.s, sec = S.sec;
  const cur = (t) => sec[S.secAt(t)];
  const prog = (t, x) => clamp((t - x.t0) / (x.t1 - x.t0));
  const pop = (t, t0, d = 0.3) => ease.outBack(clamp((t - t0) / d), 2.2);
  const label = (ctx, text, x, y, o = {}) => G.text(ctx, text, x, y, { size: o.size || 56, fam: o.fam || 'Bungee', align: o.align || 'center', color: o.color || '#FFFFFF', stroke: o.stroke === false ? null : INK, strokeW: o.strokeW || (o.size || 56) * 0.12, alpha: o.alpha ?? 1, ...(o.fam === 'Inter' ? { weight: 800, boil: 0 } : {}) });
  const kidFor = (f, extra = {}) => ({ x: KX, y: KY, s: KS, seed: 1, bags: 0.1 + f * 0.9, veins: clamp((f - 0.4) / 0.6), lid: 0.12 + f * 0.3, look: 0.15, mouth: f > 0.45 ? 'wavy' : 'none', ...extra });
  const uOf = (t) => { const x = cur(t), st = x.stampOn; return st ? clamp((t - st.t) / 40) : 0.3; };

  function brainShape(ctx, x, y, r, fill, seed) {
    const p = []; for (let k = 0; k <= 48; k++) { const a = (k / 48) * Math.PI * 2; const rr = r * (1 + 0.06 * Math.sin(a * 9)); p.push([x + Math.cos(a) * rr * 1.25, y + Math.sin(a) * rr * 0.9]); }
    G.shape(ctx, p, { fill, seed });
    G.line(ctx, [[x, y - r * 0.85], [x + 10, y - r * 0.3], [x - 8, y + r * 0.2], [x + 6, y + r * 0.8]], { lw: 7, color: 'rgba(0,0,0,0.25)', seed: seed + 1 });
    for (let k = 0; k < 6; k++) { const a = k * 1.05 + 0.3, rx = x + Math.cos(a) * r * 0.65, ry = y + Math.sin(a) * r * 0.45; G.line(ctx, [[rx - 40, ry], [rx - 10, ry - 22], [rx + 20, ry + 6], [rx + 44, ry - 14]], { lw: 6, color: 'rgba(0,0,0,0.2)', seed: seed + 2 + k }); }
  }
  function sandbag(ctx, x, y, k, seed) { ctx.save(); ctx.translate(x, y); ctx.scale(k, k); G.rrect(ctx, -60, -32, 120, 64, 26, { fill: '#C9A86A', seed, hatch: { color: 'rgba(0,0,0,0.12)', gap: 9 } }); G.text(ctx, 'Z', 0, 14, { size: 40, fam: 'Bungee', align: 'center', color: '#6B4E22' }); ctx.restore(); }
  function stampFor(ctx, t) { const st = cur(t).stampOn; if (st) K.stamp(ctx, t, st.t, st.text, st.sub, { size: st.text.length > 10 ? 96 : 130, color: YEL }); }
  function darkSky(ctx) { const g = ctx.createLinearGradient(0, 0, 0, SH); g.addColorStop(0, '#1B2147'); g.addColorStop(1, '#3B2D63'); ctx.fillStyle = g; ctx.fillRect(0, 0, SW, SH); }

  // ---------- intro ----------
  function hookScene(ctx, t) {
    const z = lerp(1.25, 1.55, ease.inOutQuad(clamp(t / s[1])));
    const [hx, hy] = K.HEAD();
    ctx.save(); ctx.translate(SW / 2, SH * 0.45); ctx.scale(z, z); ctx.translate(-hx, -hy);
    room(ctx, t, { u: 1, f: 0.6, night: true, breathe: 0.8 });
    [{ x: KX - 330 }, { x: KX + 330 }].forEach((sp, i) => { const a = clamp((t - 2 - i * 1.5) / 2) * 0.6; if (a > 0) K.shadowPerson(ctx, sp.x, FLOOR + 40, 1.1, a, t, i + 5); });
    kid(ctx, { x: KX, y: KY, s: KS, lid: 0, pupil: 0.55, jitter: 0.5, look: Math.sin(t * 1.6), bags: 0.8, veins: 0.6, mouth: 'o' });
    ctx.restore();
    ctx.fillStyle = 'rgba(10,6,24,0.45)'; ctx.fillRect(0, 0, SW, SH);
  }
  function brainScene(ctx, t) {
    darkSky(ctx);
    const x = cur(t), clean = x.scene === 'clean';
    const bx = 1180, by = 560;
    brainShape(ctx, bx, by, 260, '#F2A7B8', 50);
    const n = S.sandbags.length, landed = S.sandbags.filter((b) => b <= t).length;
    const swept = clean ? clamp((t - x.t0 - 0.6) / (x.t1 - x.t0 - 2)) : 0;
    S.sandbags.forEach((b, i) => {
      const d = t - b; if (d < 0) return;
      const row = Math.floor(i / 4), col = i % 4;
      const tx = bx - 200 + col * 130 + (row % 2) * 60, ty = by - 260 - row * 62;
      const y = d < 0.3 ? lerp(-100, ty, ease.inQuad(d / 0.3)) : ty;
      if (i / n < swept) return; // the night crew carries them away
      sandbag(ctx, tx, y, 1, 60 + i);
    });
    if (clean) { // tiny brooms sweep on every 8th
      const sw = lastBefore(S.sweeps, t);
      for (let k = 0; k < 5; k++) { const ang = Math.sin((t - (sw || 0)) * 12 + k) * 0.4, px = bx - 260 + k * 130, py = by + 150; ctx.save(); ctx.translate(px, py); ctx.rotate(ang); G.line(ctx, [[0, -90], [0, 0]], { lw: 8, color: '#8A5A3C', seed: 80 + k }); G.poly(ctx, [[-26, 0], [26, 0], [34, 40], [-34, 40]], { fill: '#E8C14A', seed: 85 + k }); ctx.restore(); }
      const mem = clamp((t - S.sayAt('sorts your memories')) / 0.4);
      if (mem > 0) { G.rrect(ctx, 1520, 330, 220, 120, 16, { fill: '#7DD88A', seed: 90, alpha: mem }); label(ctx, 'KEEP', 1630, 410, { size: 48, alpha: mem }); G.rrect(ctx, 1520, 500, 220, 120, 16, { fill: '#E5484D', seed: 91, alpha: mem }); label(ctx, 'TOSS', 1630, 580, { size: 48, alpha: mem }); }
    } else {
      const cof = clamp((t - S.sayAt('Coffee works')) / 0.4);
      if (cof > 0) { ctx.save(); ctx.globalAlpha = cof; G.rrect(ctx, 1480, 700, 120, 130, 16, { fill: '#F4EEE2', seed: 95 }); G.ellipse(ctx, 1540, 704, 50, 12, { fill: '#6B4226', seed: 96 }); ctx.restore(); label(ctx, 'HIDES IT', 1540, 900, { size: 44, alpha: cof }); }
    }
    kid(ctx, { x: 420, y: 1000, s: 0.95, lid: clamp(0.15 + landed * 0.06 - swept * 0.6, 0.05, 0.8), bags: 0.3, look: 0.8, lookY: -0.6, mouth: clean ? 'smile' : 'none', seed: 2 });
    stampFor(ctx, t);
  }
  function titleScene(ctx, t) {
    darkSky(ctx);
    K.stars(ctx, 60, 0, 0, SW, SH * 0.8, t);
    const t0 = cur(t).t0, b = S.BEAT;
    K.titleLines(ctx, t, [
      { t: t0, text: 'WHAT IF YOU DIDN\'T SLEEP', size: 92, color: '#FFFFFF' },
      { t: t0 + b, text: 'FOR 7 DAYS?', size: 160, color: YEL },
      { t: t0 + 2 * b, text: 'HOUR BY HOUR', size: 70, color: '#FF5A5F' },
    ], SW / 2 + 160, 150);
    kid(ctx, { x: 330, y: 1000, s: 0.85, lid: 0.5, bags: 0.4, mug: true, handR: [118, -250], look: 0.6, lookY: -0.6, seed: 3 });
  }

  // ---------- the bedroom chapters ----------
  function roomScene(ctx, t) {
    const x = cur(t), f = x.f, a = t - x.t0;
    const tilt = x.scene === 'day7' ? Math.sin(t * 0.9) * 0.03 : 0;
    ctx.save(); ctx.translate(SW / 2, SH / 2); ctx.rotate(tilt); ctx.scale(1 + Math.abs(tilt) * 1.5, 1 + Math.abs(tilt) * 1.5); ctx.translate(-SW / 2, -SH / 2);
    room(ctx, t, { u: uOf(t), f, breathe: f > 0.6 ? (f - 0.5) * 2 : 0, ticks: S.ticks });
    const o = kidFor(f);
    if (x.scene === 'room' && f < 0.25) { o.mug = true; o.handR = [118, -250]; }
    if (x.scene === 'test') { o.mouth = 'wavy'; o.lookY = 0.5; o.look = 0.8; }
    if (x.scene === 'book') {
      o.handL = [-60, -260]; o.handR = [60, -260]; o.lookY = 0.7;
      for (const sn of S.snaps) { const k = (t - (sn - 1.1)) / 1.1; if (k > 0 && k < 1) { o.lid = lerp(0.35, 0.97, ease.inQuad(k)); o.headDrop = 26 * ease.inQuad(k); } if (t >= sn && t < sn + 0.35) { o.lid = 0; o.pupil = 0.65; o.mouth = 'o'; } }
    }
    if (x.scene === 'junk') { o.handR = [40, -330]; o.mouth = 'o'; }
    if (x.scene === 'shadows') {
      o.lid = 0; o.pupil = 0.6; o.mouth = 'o'; o.jitter = 0.3;
      const last = lastBefore(S.shadows, t, (q) => q.t); if (last) o.look = last.x < 0.4 ? -1 : 1;
      S.shadows.forEach((sp, i) => { const k = clamp((t - sp.t) / 0.5); if (k > 0) K.shadowPerson(ctx, 120 + sp.x * 1680, FLOOR + 40, sp.s, 0.5 * ease.outCubic(k), t, i); });
    }
    if (x.scene === 'germs') {
      o.handShake = 9; o.shake = 3; o.handL = [-70, -250]; o.handR = [70, -250]; o.lookY = 0.6;
      S.germs.forEach((g, i) => { const k = clamp((t - g.t) / 0.4); const gx = 150 + g.x * 1600, gy = 150 + g.y * 550; if (k > 0 && Math.abs(gx - KX) > 200 && Math.hypot(gx - 1000, gy - 300) > 140) K.germ(ctx, gx + Math.sin(t + i) * 30, gy, 34 * ease.outBack(k, 2), t, i); });
    }
    if (x.scene === 'day7') { o.lid = 0.45; o.pupil = 0.55; o.jitter = 0.8; o.shake = 5; o.headRot = Math.sin(t * 1.7) * 0.08; ctx.save(); ctx.globalAlpha = 0.28; kid(ctx, { ...o, x: o.x + 28 + 14 * Math.sin(t * 2.2), shadow: false }); ctx.restore(); }
    kid(ctx, o);
    // props in the kid's hands / around him
    const [hx, hy] = K.HEAD();
    if (x.scene === 'book') G.rrect(ctx, KX - 90, KY - 360, 180, 130, 8, { fill: '#5B8FB9', seed: 140 });
    if (x.scene === 'junk') ['🍩', '🍔', '🍫', '🍟'].forEach((e, i) => { const k = pop(t, x.t0 + 1 + i * S.BEAT); if (k > 0) G.text(ctx, e, hx + [-320, 300, -260, 340][i], hy + [-120, -60, 120, 140][i] + Math.sin(t * 2 + i) * 10, { size: 110 * k, align: 'center', fam: 'Inter' }); });
    if (x.scene === 'test') { const k = pop(t, x.t0 + 1.2); if (k > 0) { ctx.save(); ctx.translate(1420, 620); ctx.scale(k, k); ctx.rotate(0.05); G.rrect(ctx, -200, -240, 400, 480, 10, { fill: '#FFFFFF', seed: 150 }); label(ctx, 'TEST', 0, -170, { size: 54, color: INK, stroke: false }); ctx.filter = 'blur(3px)'; for (let i = 0; i < 6; i++) G.line(ctx, [[-150, -90 + i * 50], [120 - (i % 3) * 40, -90 + i * 50]], { lw: 10, color: '#8A8794', seed: 151 + i }); ctx.filter = 'none'; label(ctx, 'D-', 120, 190, { size: 90, color: RED, stroke: false }); ctx.restore(); } }
    if (x.scene === 'room' && /milk/.test(x.text)) { const k = pop(t, S.sayAt('milk in the cupboard')); if (k > 0) { ctx.save(); ctx.translate(1450, 560); ctx.scale(k, k); G.rrect(ctx, -170, -200, 340, 400, 12, { fill: '#8A5A3C', seed: 160 }); G.rrect(ctx, -60, -110, 120, 200, 14, { fill: '#FFFFFF', seed: 161 }); label(ctx, 'MILK', 0, 10, { size: 40, color: '#4FA3FF', stroke: false }); ctx.restore(); } }
    ctx.restore();
    const dark = x.scene === 'shadows' ? 0.42 : f * 0.28;
    if (dark > 0) { ctx.fillStyle = `rgba(16,10,30,${dark})`; ctx.fillRect(0, 0, SW, SH); }
    if (x.scene === 'shadows' || x.scene === 'day7') { const hb = lastBefore(S.hearts, t), p = hb !== null ? pulse(t, hb, 6) : 0; const g = ctx.createRadialGradient(SW / 2, SH / 2, SH * 0.3, SW / 2, SH / 2, SH * 0.85); g.addColorStop(0, 'rgba(160,0,20,0)'); g.addColorStop(1, `rgba(160,0,20,${0.22 + 0.3 * p})`); ctx.fillStyle = g; ctx.fillRect(0, 0, SW, SH); }
    stampFor(ctx, t);
  }
  // the car: drowsy driving
  function carScene(ctx, t) {
    ctx.fillStyle = '#20264E'; ctx.fillRect(0, 0, SW, SH);
    ctx.fillStyle = '#3A3A44'; ctx.fillRect(0, 620, SW, 460);
    for (let k = 0; k < 8; k++) { const x = ((k * 300 - t * 600) % 2400 + 2400) % 2400 - 240; G.rrect(ctx, x, 830, 160, 20, 6, { fill: '#F2D15C', seed: 170 + k, stroke: null }); }
    const bob = Math.sin(t * 8) * 4;
    G.rrect(ctx, 560, 520 + bob, 800, 240, 60, { fill: RED, seed: 180 });
    G.rrect(ctx, 720, 400 + bob, 460, 170, 50, { fill: '#BFE6FF', seed: 181 });
    kid(ctx, { x: 950, y: 760 + bob, s: 0.75, lid: 0.85, headDrop: 18, headRot: 0.15, bags: 0.7, mouth: 'none', shadow: false, seed: 4 });
    G.rrect(ctx, 560, 600 + bob, 800, 160, 50, { fill: RED, seed: 182 });
    for (const wx of [700, 1220]) G.ellipse(ctx, wx, 770 + bob, 70, 70, { fill: INK, seed: 190 + wx });
    label(ctx, 'DROWSY DRIVING', SW / 2, 230, { size: 80, color: YEL });
    label(ctx, 'THOUSANDS OF CRASHES A YEAR', SW / 2, 320, { size: 44, fam: 'Inter' });
    stampFor(ctx, t);
  }
  // emotion vs control
  function brainsScene(ctx, t) {
    darkSky(ctx);
    const p = prog(t, cur(t));
    const big = 1 + 0.5 * p, small = 1 - 0.45 * p;
    const shake = Math.sin(t * 20) * 6 * p;
    brainShape(ctx, 640 + shake, 520, 180 * big, '#E5484D', 200); label(ctx, 'EMOTION', 640, 820, { size: 60, color: '#FF7A7F' });
    brainShape(ctx, 1300, 560, 180 * small, '#4FA3FF', 210); label(ctx, 'CONTROL', 1300, 820, { size: 60, color: '#9BD0FF' });
    for (const [x, sz] of [[640 + shake, big], [1300, small]]) for (const sd of [-1, 1]) { ctx.fillStyle = '#FFF'; ctx.beginPath(); ctx.arc(x + sd * 50 * sz, 500, 26 * sz, 0, 7); ctx.fill(); ctx.fillStyle = INK; ctx.beginPath(); ctx.arc(x + sd * 50 * sz, 506, 12 * sz, 0, 7); ctx.fill(); }
    stampFor(ctx, t);
  }
  // the second wind and the crash
  function sunriseScene(ctx, t) {
    const x = cur(t), crash = x.scene === 'crash';
    const u = crash ? lerp(0.5, 0.75, prog(t, x)) : lerp(0.95, 0.15, clamp((t - S.sunrise + 1.5) / 3));
    room(ctx, t, { u: t < S.sunrise - 1.5 && !crash ? 0.95 : u, f: 0.2, ticks: S.ticks });
    const fake = crash ? Math.max(0, 1 - clamp((t - S.crash) / 0.4)) : clamp((t - S.sunrise) / 1.2);
    const o = kidFor(0.25, { lid: lerp(0.4, 0, fake), mouth: fake > 0.5 ? 'smile' : 'none', pupil: 1 });
    if (crash && t > S.crash) { o.lid = 0.85; o.headDrop = 30; o.mouth = 'wavy'; o.y = KY + 10; }
    kid(ctx, o);
    if (crash && t > S.crash) for (let i = 0; i < 6; i++) { const d = t - S.crash - i * 0.08; if (d < 0) continue; const [hx, hy] = K.HEAD(); sandbag(ctx, hx - 150 + (i % 3) * 150, Math.min(hy - 160 - Math.floor(i / 3) * 60, -100 + d * 2500), 1, 300 + i); }
    // the fake energy bar
    const x0 = SAFE.x + 40, y0 = SAFE.y + 230;
    G.rrect(ctx, x0, y0, 500, 120, 20, { fill: 'rgba(246,240,226,0.94)', seed: 310 });
    label(ctx, 'ENERGY', x0 + 30, y0 + 52, { size: 36, align: 'left', color: INK, stroke: false });
    G.rrect(ctx, x0 + 30, y0 + 66, 440 * Math.max(0.05, fake), 34, 12, { fill: fake > 0.5 ? '#3CCB7F' : '#E5484D', seed: 311 });
    if (crash && t > S.crash) label(ctx, 'IT\'S A TRAP', 1400, 300, { size: 90, color: RED });
    stampFor(ctx, t);
  }
  // the record
  function recordScene(ctx, t) {
    const x = cur(t), i = S.secAt(t), first = sec.findIndex((q) => q.scene === 'record');
    ctx.fillStyle = '#20264E'; ctx.fillRect(0, 0, SW, SH);
    G.rays(ctx, SW / 2, SH / 2, { n: 18, r0: 120, r1: 1400, color: 'rgba(255,222,89,0.08)', lw: 60, spin: t * 0.15 });
    const k = pop(t, x.t0, 0.35);
    ctx.save(); ctx.translate(SW / 2 + 120, 520); ctx.scale(k, k); ctx.rotate(-0.02);
    G.tornPaper(ctx, -560, -330, 1120, 620, { fill: '#F6F0E2', seed: 801 });
    if (i - first <= 1) {
      label(ctx, 'THE DAILY NEWS · 1963', 0, -230, { size: 46, color: '#5A4E60', stroke: false });
      label(ctx, 'STUDENT STAYS', 0, -110, { size: 100, color: INK, stroke: false });
      label(ctx, 'AWAKE 11 DAYS', 0, 10, { size: 100, color: RED, stroke: false });
      G.text(ctx, 'Randy Gardner, 17, San Diego', 0, 120, { size: 60, fam: 'Caveat', align: 'center', color: '#5A4E60' });
    } else if (i - first === 2) {
      Data.counter(ctx, { x: 0, y: 30, from: 0, to: 264, t, t0: S.counter.t0, t1: S.counter.t1, e: (v) => Math.pow(v, 1 / 0.6), size: 220, color: INK, fam: 'Bungee', weight: 400, suffix: '' });
      label(ctx, 'HOURS AWAKE  (≈ 11 DAYS)', 0, 130, { size: 52, fam: 'Inter', color: '#3A3340', stroke: false });
    } else {
      label(ctx, 'DO NOT', 0, -60, { size: 150, color: RED, stroke: false });
      label(ctx, 'TRY THIS', 0, 100, { size: 150, color: RED, stroke: false });
    }
    ctx.restore();
    kid(ctx, { x: 230, y: 1010, s: 0.7, lid: 0.72, bags: 1, veins: 0.8, headRot: Math.sin(t * 1.2) * 0.12, mouth: 'wavy', seed: 4 });
    stampFor(ctx, t);
  }
  // the long sleep, the sleep debt
  function sleepScene(ctx, t) {
    const x = cur(t);
    ctx.fillStyle = '#1B2147'; ctx.fillRect(0, 0, SW, SH);
    G.rrect(ctx, 1160, 90, 620, 470, 12, { fill: '#2B3466', seed: 900 });
    K.stars(ctx, 14, 1190, 120, 560, 380, t, 8);
    G.ellipse(ctx, 1300, 200, 56, 56, { fill: '#F6F0D8', seed: 901 });
    ctx.fillStyle = '#2A2348'; ctx.fillRect(0, 760, SW, 320);
    const by = 640;
    G.rrect(ctx, 380, by + 40, 1160, 220, 26, { fill: '#7A5038', seed: 910 });
    G.rrect(ctx, 330, by - 160, 70, 440, 16, { fill: '#7A5038', seed: 911 });
    G.ellipse(ctx, 610, by - 20, 170, 66, { fill: '#F6F0E2', seed: 912 });
    const br = 1 + 0.025 * Math.sin(t * 2.2);
    ctx.save(); ctx.translate(620, by - 70); ctx.rotate(-0.25); ctx.scale(0.95, 0.95); G.ellipse(ctx, 0, 0, 112, 108, { fill: INK, seed: 913, stroke: '#000' }); K.face(ctx, { sleep: true }, 5); ctx.restore();
    G.rrect(ctx, 700, by - 40 - 20 * br, 760, 150 + 20 * br, 60, { fill: '#5B8FB9', seed: 914 });
    G.rrect(ctx, 690, by - 46 - 20 * br, 120, 70, 30, { fill: RED, seed: 915 });
    for (let i = 0; i < 4; i++) { const za = (t + i * 0.7) % 2.8; G.text(ctx, 'Z', 720 + za * 60 + (i % 2) * 20, 520 - za * 90, { size: 44 + za * 22, fam: 'Bungee', color: '#BFD8FF', alpha: 1 - za / 2.8 }); }
    if (x.scene === 'sleep') { const k = pop(t, S.sayAt('fourteen hours')); if (k > 0) { ctx.save(); ctx.translate(1470, 330); ctx.scale(k, k); G.rrect(ctx, -220, -90, 440, 180, 24, { fill: '#F6F0E2', seed: 920 }); label(ctx, '14 HOURS', 0, 30, { size: 80, color: '#2E8B57', stroke: false }); ctx.restore(); } }
    else { ['WEAKER MEMORY', 'WEAKER IMMUNE SYSTEM', 'HEALTH RISKS'].forEach((w, i) => { const k = pop(t, x.t0 + 2 + i * 2 * S.BEAT); if (k > 0) { ctx.save(); ctx.translate(1450, 220 + i * 150); ctx.scale(k, k); G.rrect(ctx, -300, -55, 600, 110, 20, { fill: '#E5484D', seed: 930 + i }); label(ctx, w, 0, 18, { size: 46, stroke: false }); ctx.restore(); } }); }
    stampFor(ctx, t);
  }
  // six hours a night: the chart
  function sixScene(ctx, t) {
    const [a, b] = S.sceneSpan('six'), p = clamp((t - a - 1) / (S.sayAt('they had no idea') - a - 1));
    ctx.fillStyle = '#F6F0E2'; ctx.fillRect(0, 0, SW, SH);
    const x0 = 360, y0 = 820, w = 1200, h = 460;
    G.line(ctx, [[x0, y0 - h - 20], [x0, y0], [x0 + w + 20, y0]], { lw: 8, color: INK, seed: 400 });
    label(ctx, '6 HOURS OF SLEEP A NIGHT, FOR 2 WEEKS', x0 + w / 2, y0 + 80, { size: 40, fam: 'Inter', color: INK, stroke: false });
    const line = (fn, color, seed) => { const pts = []; for (let k = 0; k <= 40 * p; k++) { const u = k / 40; pts.push([x0 + u * w, y0 - h * fn(u)]); } if (pts.length > 1) G.line(ctx, pts, { lw: 12, color, seed }); return pts[pts.length - 1]; };
    const e1 = line((u) => 0.9 - 0.65 * u, '#E5484D', 410);
    const e2 = line((u) => 0.85 - 0.12 * u, '#4FA3FF', 411);
    if (e1 && p > 0.15) label(ctx, 'ATTENTION', Math.min(e1[0] + 20, x0 + w - 260), e1[1] + 60, { size: 40, align: 'left', color: '#E5484D', stroke: false });
    if (e2) label(ctx, 'HOW SLEEPY THEY FELT', e2[0] > x0 + 520 ? e2[0] - 20 : x0 + 20, e2[1] - 30, { size: 40, align: e2[0] > x0 + 520 ? 'right' : 'left', color: '#4FA3FF', stroke: false });
    const lim = clamp((t - S.sayAt('stayed up one or two nights')) / 0.4);
    if (lim > 0) { G.line(ctx, [[x0, y0 - h * 0.25], [x0 + w, y0 - h * 0.25]], { lw: 5, color: 'rgba(60,50,70,0.6)', seed: 420, alpha: lim }); label(ctx, '= 1-2 NIGHTS NO SLEEP', x0 + 10, y0 - h * 0.25 - 20, { size: 32, fam: 'Inter', align: 'left', color: '#3A3340', stroke: false, alpha: lim }); }
    kid(ctx, { x: 180, y: 1020, s: 0.6, lid: 0.35, bags: 0.4, mouth: 'smile', look: 0.8, seed: 5 });
    stampFor(ctx, t);
  }
  function napScene(ctx, t) {
    room(ctx, t, { u: 0.4, f: 0, ticks: [], noClock: true });
    const x = cur(t), p = prog(t, x);
    ctx.save(); ctx.translate(1450, 700); ctx.rotate(-0.2); G.ellipse(ctx, 0, 0, 100, 96, { fill: INK, seed: 431 }); K.face(ctx, { sleep: p < 0.55 }, 6); ctx.restore();
    const cx = 960, cy = 400, r = 170;
    G.ellipse(ctx, cx, cy, r, r, { fill: '#FFFFFF', seed: 440, lw: 8 });
    ctx.fillStyle = 'rgba(60,203,127,0.6)'; ctx.beginPath(); ctx.moveTo(cx, cy); ctx.arc(cx, cy, r - 10, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * (20 / 60)); ctx.fill();
    ctx.fillStyle = 'rgba(229,72,77,0.35)'; ctx.beginPath(); ctx.moveTo(cx, cy); ctx.arc(cx, cy, r - 10, -Math.PI / 2 + Math.PI * 2 * (20 / 60), -Math.PI / 2 + Math.PI * 2 * (40 / 60)); ctx.fill();
    const ang = -Math.PI / 2 + Math.PI * 2 * (p * 40 / 60);
    G.line(ctx, [[cx, cy], [cx + Math.cos(ang) * r * 0.8, cy + Math.sin(ang) * r * 0.8]], { lw: 8, color: INK, seed: 441 });
    label(ctx, '10–20 MIN', cx, cy + r + 80, { size: 64, color: '#2E8B57' });
    stampFor(ctx, t);
  }
  // animals that cheat
  function sea(ctx, t) { const g = ctx.createLinearGradient(0, 0, 0, SH); g.addColorStop(0, '#5DB8F0'); g.addColorStop(1, '#1D4F8C'); ctx.fillStyle = g; ctx.fillRect(0, 0, SW, SH); for (let k = 0; k < 6; k++) G.line(ctx, (() => { const p = []; for (let x = 0; x <= SW; x += 60) p.push([x, 200 + k * 140 + Math.sin(x * 0.01 + t + k) * 10]); return p; })(), { lw: 4, color: 'rgba(255,255,255,0.18)', seed: 500 + k }); }
  function dolphinScene(ctx, t) {
    sea(ctx, t);
    const x = 900, y = 560 + Math.sin(t * 1.2) * 20;
    G.shape(ctx, [[x - 420, y + 20], [x - 200, y - 110], [x + 150, y - 120], [x + 380, y - 20], [x + 440, y + 20], [x + 360, y + 60], [x + 100, y + 110], [x - 300, y + 90]], { fill: '#8FA3B8', seed: 510 });
    G.poly(ctx, [[x - 60, y - 115], [x + 20, y - 230], [x + 60, y - 110]], { fill: '#8FA3B8', seed: 511 });
    G.poly(ctx, [[x - 420, y + 20], [x - 540, y - 70], [x - 510, y + 40], [x - 560, y + 130]], { fill: '#8FA3B8', seed: 512 });
    const n = S.dolphinSwap.filter((q) => q <= t).length, leftAsleep = n % 2 === 0;
    // the two halves of its brain take turns
    const bx = 1500, by = 330;
    G.ellipse(ctx, bx - 95, by, 95, 120, { fill: leftAsleep ? '#5B5F8A' : '#F2A7B8', seed: 520 });
    G.ellipse(ctx, bx + 95, by, 95, 120, { fill: leftAsleep ? '#F2A7B8' : '#5B5F8A', seed: 521 });
    G.text(ctx, 'Zz', bx + (leftAsleep ? -95 : 95), by + 20, { size: 60, fam: 'Bungee', align: 'center', color: '#BFD8FF' });
    // its eyes: one open, one shut
    G.ellipse(ctx, x + 250, y - 30, 16, leftAsleep ? 3 : 16, { fill: INK, seed: 530 });
    stampFor(ctx, t);
  }
  function birdScene(ctx, t) {
    const g = ctx.createLinearGradient(0, 0, 0, SH); g.addColorStop(0, '#F2994A'); g.addColorStop(1, '#5DB8F0'); ctx.fillStyle = g; ctx.fillRect(0, 0, SW, SH);
    ctx.fillStyle = '#1D4F8C'; ctx.fillRect(0, 860, SW, 220);
    const x = 960, y = 440 + Math.sin(t * 1.5) * 30, flap = Math.sin(t * 2.5) * 0.25;
    for (const sd of [-1, 1]) { ctx.save(); ctx.translate(x, y); ctx.scale(sd, 1); ctx.rotate(flap); G.shape(ctx, [[0, 0], [200, -90], [480, -40], [260, 10]], { fill: '#26262E', seed: 540 + sd }); ctx.restore(); }
    G.ellipse(ctx, x, y, 90, 50, { fill: '#26262E', seed: 545 });
    G.ellipse(ctx, x + 110, y - 30, 50, 40, { fill: '#26262E', seed: 546 });
    G.ellipse(ctx, x + 50, y + 20, 40, 30, { fill: '#E5484D', seed: 547 }); // the red throat pouch
    G.poly(ctx, [[x + 150, y - 30], [x + 260, y - 10], [x + 150, y - 15]], { fill: '#B8B2A8', seed: 548 });
    G.ellipse(ctx, x + 120, y - 40, 10, 10, { fill: '#FFFFFF', seed: 549 }); G.ellipse(ctx, x + 122, y - 40, 5, 5, { fill: INK, seed: 550 });
    const k = pop(t, S.sayAt('forty minutes'));
    if (k > 0) { ctx.save(); ctx.translate(1450, 220); ctx.scale(k, k); G.rrect(ctx, -280, -80, 560, 160, 24, { fill: '#F6F0E2', seed: 560 }); label(ctx, '~40 MIN / DAY', 0, 24, { size: 64, color: INK, stroke: false }); ctx.restore(); }
    stampFor(ctx, t);
  }
  function humanScene(ctx, t) {
    darkSky(ctx);
    brainShape(ctx, 1250, 520, 240, '#5B5F8A', 570);
    label(ctx, 'ALL OFFLINE', 1250, 870, { size: 70, color: '#BFD8FF' });
    for (let i = 0; i < 4; i++) { const za = (t + i * 0.7) % 2.8; G.text(ctx, 'Z', 1250 + za * 50 + (i % 2) * 30, 300 - za * 70, { size: 50 + za * 20, fam: 'Bungee', color: '#BFD8FF', alpha: 1 - za / 2.8 }); }
    kid(ctx, { x: 420, y: 1000, s: 0.95, sleep: true, seed: 6 });
    stampFor(ctx, t);
  }
  function takeawayScene(ctx, t) {
    darkSky(ctx);
    K.stars(ctx, 60, 0, 0, SW, SH * 0.7, t, 17);
    G.ellipse(ctx, 1600, 200, 70, 70, { fill: '#F6F0D8', seed: 600 });
    const k1 = pop(t, S.sayAt('seven to nine')), k2 = pop(t, S.sayAt('Teens need'));
    if (k1 > 0) { ctx.save(); ctx.translate(1180, 500); ctx.scale(k1, k1); label(ctx, '7–9 HOURS', 0, 0, { size: 150, color: YEL }); label(ctx, 'ADULTS', 0, 90, { size: 56, fam: 'Inter' }); ctx.restore(); }
    if (k2 > 0) { ctx.save(); ctx.translate(1180, 760); ctx.scale(k2, k2); label(ctx, 'TEENS: EVEN MORE', 0, 0, { size: 70, color: '#7FD1FF' }); ctx.restore(); }
    const down = clamp((t - S.sayAt('put the phone down')) / 0.8);
    kid(ctx, { x: 420, y: 1000, s: 0.95, lid: 0.3, mouth: 'smile', handR: [lerp(40, 140, down), lerp(-300, -120, down)], seed: 7 });
    const [px, py] = [420 + lerp(40, 140, down) * 0.95, 1000 + lerp(-300, -120, down) * 0.95];
    G.rrect(ctx, px - 22, py - 40, 44, 80, 8, { fill: down > 0.9 ? '#22222C' : '#7FD1FF', seed: 610 });
    stampFor(ctx, t);
  }
  function endScene(ctx, t) {
    ctx.fillStyle = '#1B2147'; ctx.fillRect(0, 0, SW, SH);
    K.stars(ctx, 60, 0, 0, SW, SH, t, 27);
    kid(ctx, { x: 1500, y: 1000, s: 0.9, lid: 0.55, bags: 0.6, mouth: 'smile', mug: true, handR: [118, -250], look: -0.6, seed: 8 });
    K.endCard(ctx, t, cur(t).t0 + 0.1, 'HOW LONG HAVE', 'YOU STAYED AWAKE?', 'Tell me in the comments!');
  }

  const SCENES = { hook: hookScene, brain: brainScene, clean: brainScene, title: titleScene, room: roomScene, test: roomScene, book: roomScene, junk: roomScene, shadows: roomScene, germs: roomScene, day7: roomScene, car: carScene, brains: brainsScene, sunrise: sunriseScene, crash: sunriseScene, record: recordScene, sleep: sleepScene, debt: sleepScene, six: sixScene, nap: napScene, dolphin: dolphinScene, bird: birdScene, human: humanScene, takeaway: takeawayScene, end: endScene };
  Studio.film({
    draw(ctx, t) {
      SCENES[cur(t).scene](ctx, t);
      K.flash(ctx, t, S.hits, 0.35);
      Subs.draw(ctx, t, S.subtitles, { style: 'box', size: 44, maxW: 1400 });
    },
    post: { paper: 0.35, vignette: 0.3, grain: 0.05 },
  });
})();
