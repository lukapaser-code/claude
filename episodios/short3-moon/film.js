// THE FILM: "What If the Moon Disappeared Tonight?" (Short 3, 9:16). Every frame is a pure function of t.
(function () {
  const U = globalThis.U, G = globalThis.G, S = globalThis.SCORE, Studio = globalThis.Studio, Subs = globalThis.Subs, K = globalThis.KIT;
  const { clamp, lerp, ease, pulse } = U;
  const { SW, SH, SAFE, cam, INK, YEL, RED, kid, lastBefore, mix } = K;
  const s = S.s;
  const HZ = 560, SAND = 790; // horizon and the top of the beach (world)
  const KX = 760, KY = 960, KS = 1.2;

  function moon(ctx, x, y, r, a = 1) {
    ctx.save(); ctx.globalAlpha *= a;
    const g = ctx.createRadialGradient(x, y, r * 0.8, x, y, r * 2.6); g.addColorStop(0, 'rgba(255,248,215,0.35)'); g.addColorStop(1, 'rgba(255,248,215,0)');
    ctx.fillStyle = g; ctx.fillRect(x - r * 3, y - r * 3, r * 6, r * 6);
    G.ellipse(ctx, x, y, r, r, { fill: '#F6F0D8', seed: 31 });
    for (const [cx, cy, cr] of [[-0.3, -0.2, 0.18], [0.25, 0.1, 0.24], [-0.1, 0.4, 0.12]]) G.ellipse(ctx, x + cx * r, y + cy * r, cr * r, cr * r, { fill: '#DCD3B4', seed: 32 + cr * 10, stroke: null });
    ctx.restore();
  }
  function crab(ctx, x, y, k, t, i, sad) {
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k);
    const w = Math.sin(t * 6 + i) * 6;
    for (const sd of [-1, 1]) for (let l = 0; l < 3; l++) G.line(ctx, [[sd * 20, 0], [sd * (40 + l * 6), 10 + l * 4], [sd * (46 + l * 6), 26]], { lw: 5, color: '#C0392B', seed: 40 + l + sd });
    G.ellipse(ctx, 0, 0, 42, 28, { fill: '#E5533D', seed: 44 + i });
    for (const sd of [-1, 1]) { G.line(ctx, [[sd * 30, -14], [sd * 50, -40 + w]], { lw: 6, color: '#C0392B', seed: 46 + sd }); G.ellipse(ctx, sd * 54, -48 + w, 14, 12, { fill: '#E5533D', seed: 48 + sd }); }
    for (const sd of [-1, 1]) { G.line(ctx, [[sd * 10, -24], [sd * 12, -40]], { lw: 4, color: INK, seed: 50 + sd }); ctx.fillStyle = '#FFF'; ctx.beginPath(); ctx.arc(sd * 12, -44, 8, 0, 7); ctx.fill(); ctx.fillStyle = INK; ctx.beginPath(); ctx.arc(sd * 12, -42 + (sad ? 3 : 0), 4, 0, 7); ctx.fill(); }
    if (sad) G.line(ctx, [[-10, 10], [0, 4], [10, 10]], { lw: 3, color: INK, seed: 52 });
    ctx.restore();
  }
  // the beach at night; tide: 0..1 how far the water reaches up the sand
  function beach(ctx, t, o = {}) {
    const moonA = o.moon ?? 1;
    const top = mix('#0E1230', '#1E2A5C', moonA * 0.8), bot = mix('#070814', '#3B4A85', moonA * 0.7);
    const g = ctx.createLinearGradient(0, -600, 0, HZ); g.addColorStop(0, top); g.addColorStop(1, bot);
    ctx.fillStyle = g; ctx.fillRect(-900, -900, 1920 + 1800, HZ + 900);
    K.stars(ctx, 70, -300, -500, 2500, 1000, t, 11);
    if (o.twinkle) o.twinkle(ctx);
    if (moonA > 0.01) moon(ctx, o.mx ?? 1200, o.my ?? 120, o.mr ?? 90, moonA);
    // sea
    ctx.fillStyle = mix('#05070F', '#1D3566', moonA * 0.8); ctx.fillRect(-900, HZ, 1920 + 1800, SAND - HZ + 400);
    if (moonA > 0.05) { ctx.save(); ctx.globalAlpha = moonA * 0.6; for (let k = 0; k < 9; k++) { const y = HZ + 20 + k * 24, w = 30 + k * 18 + Math.sin(t * 2 + k) * 10; G.line(ctx, [[(o.mx ?? 1200) - w, y], [(o.mx ?? 1200) + w, y]], { lw: 5, color: '#F6F0D8', seed: 60 + k }); } ctx.restore(); }
    // sand, with the water's edge moving with the tide
    const tide = o.tide ?? 0.3;
    const edge = SAND + 40 + tide * 160;
    ctx.fillStyle = mix('#3A3326', '#C9B184', moonA * 0.6 + 0.15); ctx.fillRect(-900, SAND, 1920 + 1800, 1400);
    ctx.fillStyle = mix('#07101F', '#2B5A8C', moonA * 0.7 + 0.1);
    ctx.beginPath(); ctx.moveTo(-900, SAND - 2);
    for (let x = -900; x <= 2820; x += 40) ctx.lineTo(x, edge + Math.sin(x * 0.01 + t * 1.6) * 14);
    ctx.lineTo(2820, SAND - 2); ctx.fill();
    G.line(ctx, (() => { const p = []; for (let x = -900; x <= 2820; x += 40) p.push([x, edge + Math.sin(x * 0.01 + t * 1.6) * 14]); return p; })(), { lw: 6, color: 'rgba(255,255,255,0.55)', seed: 70 });
  }

  // ---------- 0: the hook ----------
  function hookScene(ctx, t) {
    const pa = t - S.poof;
    const mr = pa < 0 ? 90 + 8 * Math.sin(t * 3) : 90 * Math.max(0, 1 - pa / 0.12);
    ctx.save(); cam(ctx, 900, 560, 1.45);
    beach(ctx, t, { moon: pa < 0 ? 1 : Math.max(0, 1 - pa / 0.5), mx: 1000, my: 210, mr: Math.max(mr, 0.1), tide: 0.4 + 0.2 * Math.sin(t * 1.5) });
    if (pa >= 0 && pa < 0.6) G.rays(ctx, 1000, 210, { n: 14, r0: 40 + pa * 300, r1: 80 + pa * 600, color: `rgba(255,248,215,${0.8 * (1 - pa / 0.6)})`, lw: 10, spin: 0 });
    kid(ctx, { x: KX, y: KY, s: KS, lookY: -1, look: 0.9, pupil: pa > 0 ? 0.55 : 0.9, lid: 0, mouth: pa > 0 ? 'o' : 'smile', handR: pa > 0 ? [90, -420] : [100, -165], handL: pa > 0 ? [-90, -420] : [-100, -165], seed: 1 });
    ctx.restore();
    const a = clamp((t - 0.15) / 0.25);
    if (a > 0) {
      const k = lerp(1.5, 1, ease.outCubic(a));
      ctx.save(); ctx.translate(SAFE.x + SAFE.w / 2, SAFE.y + 140); ctx.scale(k, k);
      G.text(ctx, pa < 0 ? 'TONIGHT…' : 'THE MOON', 0, 0, { size: 110, fam: 'Bungee', align: 'center', color: '#FFFFFF', stroke: INK, strokeW: 12, alpha: a });
      if (pa >= 0) G.text(ctx, 'IS GONE.', 0, 120, { size: 120, fam: 'Bungee', align: 'center', color: YEL, stroke: INK, strokeW: 12 });
      ctx.restore();
    }
  }
  function titleScene(ctx, t) {
    ctx.fillStyle = '#0B0E24'; ctx.fillRect(0, 0, SW, SH);
    K.stars(ctx, 80, 0, 0, SW, SH, t, 21);
    G.ellipse(ctx, SW / 2, 1240, 150, 150, { fill: null, color: 'rgba(246,240,216,0.5)', lw: 6, seed: 80 }); // where the Moon used to be
    G.text(ctx, '?', SW / 2, 1290, { size: 160, fam: 'Bungee', align: 'center', color: 'rgba(246,240,216,0.6)' });
    const T0 = S.title, b = S.BEAT;
    K.titleLines(ctx, t, [
      { t: T0, text: 'WHAT IF', size: 100, color: YEL },
      { t: T0 + b, text: 'THE MOON', size: 140 },
      { t: T0 + b, text: 'DISAPPEARED', size: 112 },
      { t: T0 + 2 * b, text: 'TONIGHT?', size: 140, color: '#7FD1FF' },
    ], SAFE.x + SAFE.w / 2, 330);
  }

  // ---------- 1: the nights ----------
  function nightScene(ctx, t) {
    ctx.save(); cam(ctx, 860, 560, 1.45);
    beach(ctx, t, { moon: 0, tide: 0.35 + 0.1 * Math.sin(t * 1.2), twinkle: (c) => {
      for (const tw of S.twinkles) { const d = t - tw.t; if (d < 0 || d > 0.6) continue; G.star(c, 300 + tw.x * 1100, -150 + tw.y * 500, 10 + 14 * (1 - d / 0.6), { fill: '#FFF8D0', rot: tw.t }); }
    } });
    // animal eyes blink in the dark: a fox, an owl… they can't see to hunt
    for (const e of S.eyes) { const d = t - e.t; if (d < 0 || d > 1.6) continue; const a = Math.min(1, d / 0.1) * (1 - clamp((d - 1.3) / 0.3)); const x = 380 + e.x * 900, y = 880 + e.y * 140; for (const sd of [-1, 1]) G.ellipse(ctx, x + sd * 16, y, 8, d % 0.8 < 0.08 ? 1 : 8, { fill: `rgba(255,230,90,${a})`, stroke: null, seed: 90 + sd }); }
    kid(ctx, { x: KX + 180, y: KY, s: KS, lookY: -0.8, look: -0.3, pupil: 1.1, mouth: 'frown', seed: 1, handL: [-60, -300] });
    ctx.restore();
    ctx.fillStyle = 'rgba(0,0,10,0.25)'; ctx.fillRect(0, 0, SW, SH);
    K.stamp(ctx, t, s[1], ...S.STAMPS[1]);
  }

  // ---------- 2: the tides ----------
  function tideScene(ctx, t) {
    const shr = ease.inOutQuad(clamp((t - S.shrink) / 1.5));
    const amp = lerp(1, 1 / 3, shr);
    const w = lastBefore(S.waves, t);
    const ph = w !== null ? clamp((t - w) / (S.BEAT * 2)) : 0;
    const tide = 0.05 + amp * 0.9 * Math.sin(Math.PI * ph);
    ctx.save(); cam(ctx, 860, 700, 1.45);
    beach(ctx, t, { moon: 0, tide });
    // the crabs live where the tide used to reach; once it shrinks they're left high and dry
    for (let i = 0; i < 3; i++) crab(ctx, 560 + i * 230, SAND + 50 + (i % 2) * 25, 1.1, t, i, shr > 0.5);
    kid(ctx, { x: KX + 240, y: KY + 40, s: KS * 0.9, lookY: 0.7, look: -0.8, mouth: shr > 0.5 ? 'frown' : 'none', seed: 1 });
    ctx.restore();
    ctx.fillStyle = 'rgba(0,0,10,0.15)'; ctx.fillRect(0, 0, SW, SH);
    K.stamp(ctx, t, s[2], ...S.STAMPS[2], { color: '#7FD1FF' });
    // tide meter
    const x0 = SAFE.x + 40, y0 = SAFE.y + 330;
    G.rrect(ctx, x0, y0, 540, 160, 24, { fill: 'rgba(246,240,226,0.94)', seed: 120 });
    G.text(ctx, 'TIDE SIZE', x0 + 30, y0 + 62, { size: 48, fam: 'Bungee', color: INK });
    G.rrect(ctx, x0 + 30, y0 + 88, 480, 46, 16, { fill: '#D9D2C2', seed: 121 });
    G.rrect(ctx, x0 + 30, y0 + 88, 480 * amp, 46, 16, { fill: '#2E86DE', seed: 122 });
  }

  // ---------- 3: the seasons, Earth wobbles ----------
  function seasonScene(ctx, t) {
    ctx.fillStyle = '#0B0E24'; ctx.fillRect(0, 0, SW, SH);
    K.stars(ctx, 70, 0, 0, SW, SH, t, 31);
    const cx = SW / 2, cy = 1120, r = 200;
    // the Sun on the left
    G.ellipse(ctx, -60, cy, 200, 200, { fill: '#FFC531', seed: 130 });
    G.rays(ctx, -60, cy, { n: 14, r0: 220, r1: 300, color: 'rgba(255,197,49,0.6)', lw: 12, spin: t * 0.3 });
    // the axis tilt swings wider on every swing (a long-term wobble, sped up)
    const w = lastBefore(S.swings, t), n = S.swings.filter((x) => x <= t).length;
    const amp = 0.25 + 0.12 * n;
    const tilt = amp * Math.sin((t - s[3]) * Math.PI / (S.BAR / 2) * 0.5);
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(tilt);
    G.ellipse(ctx, 0, 0, r, r, { fill: '#2E86DE', seed: 140 });
    G.shape(ctx, [[-120, -80], [-40, -150], [40, -100], [20, -20], [-80, 10]], { fill: '#3CB371', seed: 141 });
    G.shape(ctx, [[60, 40], [150, 10], [170, 100], [90, 160], [40, 110]], { fill: '#3CB371', seed: 142 });
    // ice caps grow and shrink with the swing
    const ice = 0.5 + 0.5 * Math.sin(tilt * 4);
    G.ellipse(ctx, 0, -r + 30, 90 * ice + 30, 34, { fill: '#F4FBFF', seed: 143 });
    G.ellipse(ctx, 0, r - 30, 90 * (1 - ice) + 30, 34, { fill: '#F4FBFF', seed: 144 });
    G.line(ctx, [[0, -r - 90], [0, r + 90]], { lw: 8, color: '#FFFFFF', seed: 145 });
    ctx.restore();
    // the kid holds on, on top of the world
    kid(ctx, { x: cx + Math.sin(tilt) * r, y: cy - Math.cos(tilt) * r + 6, s: 0.5, rot: tilt, lid: 0, pupil: 0.6, mouth: 'o', handL: [-120, -330], handR: [120, -330], seed: 4 });
    // too hot / too cold icons swap with the swing
    const hot = tilt > 0;
    G.text(ctx, hot ? 'TOO HOT!' : 'TOO COLD!', cx, SAFE.y + 380, { size: 70, fam: 'Bungee', align: 'center', color: hot ? '#FF7A45' : '#9BE3FF', stroke: INK, strokeW: 8 });
    K.stamp(ctx, t, s[3], ...S.STAMPS[3], { color: YEL });
  }

  // ---------- 4: the end ----------
  function endScene(ctx, t) {
    ctx.save(); cam(ctx, 1000, 300, 1.0);
    const back = ease.outBack(clamp((t - s[4] - 0.2) / 0.6), 1.5);
    beach(ctx, t, { moon: back, mx: 1000, my: 380, mr: 90 * Math.max(0.01, back), tide: 0.4 + 0.25 * Math.sin(t * 1.5) });
    kid(ctx, { x: KX, y: KY, s: KS, lookY: -1, look: 0.9, mouth: 'smile', handR: [110, -330], seed: 1 });
    ctx.restore();
    ctx.fillStyle = 'rgba(0,0,20,0.3)'; ctx.fillRect(0, 0, SW, SH);
    K.endCard(ctx, t, s[4] + 0.1, 'WHAT WOULD YOU', 'MISS MOST?', 'Nights, tides or seasons? Comment!');
  }

  Studio.film({
    draw(ctx, t) {
      const i = S.secAt(t);
      if (i === 0) { if (t < S.title) hookScene(ctx, t); else titleScene(ctx, t); }
      else if (i === 1) nightScene(ctx, t);
      else if (i === 2) tideScene(ctx, t);
      else if (i === 3) seasonScene(ctx, t);
      else endScene(ctx, t);
      K.flash(ctx, t, [S.poof, S.title, ...s.slice(1)]);
      Subs.draw(ctx, t, S.subtitles, { style: 'box', size: 50, maxW: 840 });
    },
    post: { paper: 0.35, vignette: 0.3, grain: 0.05 },
  });
})();
