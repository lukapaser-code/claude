// THE FILM: "What If You Stopped Drinking Water?" (Short 1, 9:16). Every frame is a pure function of t.
(function () {
  const U = globalThis.U, G = globalThis.G, S = globalThis.SCORE, Studio = globalThis.Studio, Subs = globalThis.Subs, K = globalThis.KIT;
  const { clamp, lerp, ease, pulse } = U;
  const { SW, SH, SAFE, cam, FLOOR, KX, KY, KS, INK, YEL, RED, kid, room, lastBefore, mix } = K;
  const s = S.s;
  const handW = (h, x = KX, y = KY, k = KS) => [x + h[0] * k, y + h[1] * k];
  const WATER = '#4FB3F0';

  function glass(ctx, x, y, k, level, seed = 60) {
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k);
    const top = -120, w0 = 46, w1 = 36; // a tapered glass, origin at its base
    if (level > 0.01) {
      const ly = lerp(0, top + 10, level), wl = lerp(w1, w0, level);
      G.poly(ctx, [[-w1 + 4, -4], [w1 - 4, -4], [wl - 4, ly], [-wl + 4, ly]], { fill: WATER, seed, stroke: null });
      G.line(ctx, [[-wl + 6, ly], [wl - 6, ly]], { color: '#BFE6FF', lw: 4, seed: seed + 1 });
    }
    G.poly(ctx, [[-w1, 0], [w1, 0], [w0, top], [-w0, top]], { fill: 'rgba(220,240,255,0.25)', seed: seed + 2, lw: 4 });
    ctx.restore();
  }
  function heart(ctx, x, y, r, fill) {
    ctx.save(); ctx.translate(x, y); ctx.scale(r / 50, r / 50);
    const p = []; for (let k = 0; k <= 40; k++) { const a = (k / 40) * Math.PI * 2; p.push([16 * Math.pow(Math.sin(a), 3) * 3.2, -(13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a)) * 3.2]); }
    G.shape(ctx, p, { fill: fill || '#E5484D', seed: 70 });
    ctx.restore();
  }
  // the body-water tube on the right edge of the screen
  function gauge(ctx, t) {
    const lv = [1, 0.9, 0.8, 0.6, 0.4, 0.4][S.secAt(t)];
    const prev = [1, 1, 0.9, 0.8, 0.6, 0.4][S.secAt(t)];
    const k = ease.outCubic(clamp((t - s[S.secAt(t)]) / 0.6));
    const level = S.secAt(t) === 5 ? lerp(0.4, 1, ease.inOutQuad(clamp((t - s[5] - 0.3) / (S.glugs.length * S.BEAT / 2)))) : lerp(prev, lv, k);
    const x = SAFE.x + 45, y0 = SAFE.y + 340, h = 470, w = 64;
    G.rrect(ctx, x - w / 2, y0, w, h, 30, { fill: 'rgba(255,255,255,0.75)', seed: 50, lw: 5 });
    const top = y0 + h - (h - 12) * level;
    ctx.save(); ctx.beginPath(); ctx.roundRect(x - w / 2 + 6, y0 + 6, w - 12, h - 12, 24); ctx.clip();
    ctx.fillStyle = level < 0.65 ? mix(WATER, '#E0A33A', clamp((0.65 - level) * 3)) : WATER;
    ctx.beginPath(); ctx.moveTo(x - w, y0 + h);
    for (let xx = -w; xx <= w; xx += 8) ctx.lineTo(x + xx, top + Math.sin(xx * 0.2 + t * 6) * 4);
    ctx.lineTo(x + w, y0 + h); ctx.fill();
    ctx.restore();
    G.text(ctx, 'H₂O', x, y0 + h + 52, { size: 40, fam: 'Bungee', align: 'center', color: '#FFFFFF', stroke: INK, strokeW: 8 });
  }

  // ---------- 0: the hook, the glass empties itself ----------
  function hookScene(ctx, t) {
    const z = lerp(1.8, 2.05, ease.inOutQuad(clamp(t / S.title)));
    const [hx, hy] = K.HEAD();
    ctx.save();
    ctx.translate(SW / 2, SH * 0.5); ctx.scale(z, z); ctx.translate(-hx - 40, -hy - 120);
    room(ctx, t, { u: 0.35, f: 0.2, breathe: 0.6, ticks: [] });
    kid(ctx, { x: KX, y: KY, s: KS, handR: [110, -250], lookY: 0.4, look: 0.8, pupil: 0.7, mouth: 'o', seed: 1 });
    const level = 1 - S.sips.filter((x) => x <= t).length / S.sips.length;
    glass(ctx, ...handW([118, -240]), KS * 0.9, level);
    ctx.restore();
    const g = ctx.createRadialGradient(SW / 2, SH * 0.5, SH * 0.2, SW / 2, SH * 0.5, SH * 0.65);
    g.addColorStop(0, 'rgba(255,140,30,0)'); g.addColorStop(1, 'rgba(200,80,10,0.45)'); ctx.fillStyle = g; ctx.fillRect(0, 0, SW, SH);
    const a = clamp((t - 0.15) / 0.25);
    if (a > 0) {
      const k = lerp(1.5, 1, ease.outCubic(a));
      ctx.save(); ctx.translate(SAFE.x + SAFE.w / 2, SAFE.y + 140); ctx.scale(k, k);
      G.text(ctx, 'NO WATER.', 0, 0, { size: 110, fam: 'Bungee', align: 'center', color: '#FFFFFF', stroke: INK, strokeW: 12, alpha: a });
      G.text(ctx, '3 DAYS LEFT.', 0, 120, { size: 100, fam: 'Bungee', align: 'center', color: YEL, stroke: INK, strokeW: 12, alpha: a });
      ctx.restore();
    }
  }

  function titleScene(ctx, t) {
    const g = ctx.createLinearGradient(0, 0, 0, SH); g.addColorStop(0, '#F2994A'); g.addColorStop(1, '#C0392B');
    ctx.fillStyle = g; ctx.fillRect(0, 0, SW, SH);
    G.rays(ctx, SW / 2, 260, { n: 16, r0: 120, r1: 1500, color: 'rgba(255,240,180,0.12)', lw: 70, spin: t * 0.2 });
    G.ellipse(ctx, SW / 2, 260, 110, 110, { fill: '#FFE08A', seed: 701 });
    const T0 = S.title, b = S.BEAT;
    K.titleLines(ctx, t, [
      { t: T0, text: 'WHAT IF YOU', size: 92, color: YEL },
      { t: T0 + b, text: 'STOPPED', size: 140 },
      { t: T0 + b, text: 'DRINKING', size: 140 },
      { t: T0 + 2 * b, text: 'WATER?', size: 170, color: '#7FD1FF' },
    ], SAFE.x + SAFE.w / 2, 420);
    kid(ctx, { x: 560, y: 1330, s: 0.55, handR: [110, -250], lid: 0.3, mouth: 'wavy', look: 0.7, lookY: 0.4, seed: 3 });
    glass(ctx, 560 + 118 * 0.55, 1330 - 240 * 0.55, 0.5, 0);
  }

  // ---------- 1-4: hotter and drier ----------
  function bodyScene(ctx, t, i) {
    const a = t - s[i], f = (i - 1) / 3;
    const tilt = i === 4 ? Math.sin(t * 1.1) * 0.05 : 0;
    ctx.save();
    ctx.translate(SW / 2, SH / 2); ctx.rotate(tilt); ctx.scale(1 + Math.abs(tilt) * 1.5, 1 + Math.abs(tilt) * 1.5); ctx.translate(-SW / 2, -SH / 2);
    cam(ctx, 800, 481, 1.5);
    room(ctx, t, { u: 0.3 + f * 0.1, f: f * 0.5, breathe: 0.4 + f, ticks: [] });
    const o = { x: KX, y: KY, s: KS, seed: 1, bags: f * 0.8, lid: 0.1 + f * 0.35, mouth: 'wavy', look: 0.2 };
    if (i === 1) { o.mouth = 'o'; o.handL = [-40, -330]; o.lookY = -0.3; }
    if (i === 2) { // headache: hands on the head, the head throbs
      o.handL = [-90, -470]; o.handR = [90, -470]; o.mouth = 'frown'; o.lid = 0.45;
    }
    if (i === 3) { o.mouth = 'frown'; o.lookY = 0.7; o.handR = [60, -280]; }
    if (i === 4) { o.lid = 0.5; o.pupil = 0.55; o.jitter = 0.8; o.shake = 4; o.headRot = Math.sin(t * 1.7) * 0.1; ctx.save(); ctx.globalAlpha = 0.28; kid(ctx, { ...o, x: o.x + 30 + 14 * Math.sin(t * 2.2), shadow: false }); ctx.restore(); }
    kid(ctx, o);
    const [hx, hy] = K.HEAD();
    if (i === 1) for (const d of S.sweat) { // sweat drops slide off his head
      const da = t - d.t; if (da < 0 || da > 0.7) continue;
      const x = hx + d.x * 105, y = hy - 10 + da * da * 900;
      ctx.fillStyle = '#9AD7FF'; ctx.beginPath(); ctx.ellipse(x, y, 11, 16, 0, 0, 7); ctx.fill();
    }
    if (i === 2) { // the throb: red zigzag rings
      const th = lastBefore(S.throbs, t);
      if (th !== null) { const p = clamp((t - th) / 0.45); for (const side of [-1, 1]) G.line(ctx, [[hx + side * 120, hy - 130], [hx + side * (140 + p * 40), hy - 150 - p * 30], [hx + side * 130, hy - 175 - p * 40], [hx + side * (160 + p * 40), hy - 195 - p * 50]], { lw: 10, color: RED, alpha: 1 - p, seed: 80 + side }); }
    }
    if (i === 3) { // the heart in his chest beats with the music, faster and faster
      const hb = lastBefore(S.hearts, t), p = hb !== null ? pulse(t, hb, 10) : 0;
      heart(ctx, KX + 30, KY - 250 * KS, 44 * (1 + 0.35 * p));
      // the kidneys' warning light
      const blink = Math.floor(a * 3) % 2 === 0;
      G.rrect(ctx, 905, 520, 190, 70, 14, { fill: blink ? '#FF5A5F' : '#7A2E35', seed: 90 });
      G.text(ctx, 'KIDNEYS', 1000, 568, { size: 30, fam: 'Bungee', align: 'center', color: '#FFFFFF' });
    }
    ctx.restore();
    const heat = 0.05 + f * 0.12;
    ctx.fillStyle = `rgba(230,110,20,${heat})`; ctx.fillRect(0, 0, SW, SH);
    if (i === 4) { const g = ctx.createRadialGradient(SW / 2, SH / 2, SH * 0.25, SW / 2, SH / 2, SH * 0.62); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(60,10,0,0.55)'); ctx.fillStyle = g; ctx.fillRect(0, 0, SW, SH); }
    K.stamp(ctx, t, s[i], ...S.STAMPS[i], { color: i >= 3 ? YEL : '#FFFFFF' });
    gauge(ctx, t);
  }

  // ---------- 5: drink some water ----------
  function endScene(ctx, t) {
    const a = t - s[5];
    const g = ctx.createLinearGradient(0, 0, 0, SH); g.addColorStop(0, '#5DB8F0'); g.addColorStop(1, '#2C6FB0');
    ctx.fillStyle = g; ctx.fillRect(0, 0, SW, SH);
    for (let k = 0; k < 14; k++) { const y = (SH + 200) - ((t * 120 + U.hash(k, 4) * SH) % (SH + 200)); G.ellipse(ctx, U.hash(k, 3) * SW, y, 10 + U.hash(k, 5) * 18, 10 + U.hash(k, 5) * 18, { fill: 'rgba(255,255,255,0.25)', seed: 100 + k, stroke: null }); }
    const full = clamp((t - s[5] - 0.3) / (S.glugs.length * S.BEAT / 2));
    const drink = clamp((a - 3.2) / 0.5);
    const o = { x: SW / 2 - 40, y: SAFE.y + 1090, s: 0.8, mouth: drink > 0 ? 'o' : 'smile', lid: 0, look: 0.6, lookY: drink > 0 ? -0.3 : 0.4, handR: drink > 0 ? [lerp(110, 30, drink), lerp(-250, -360, drink)] : [110, -250], seed: 6 };
    kid(ctx, o);
    glass(ctx, ...handW(o.handR, o.x, o.y, o.s).map((v, j) => v + [8, 10][j] * o.s), o.s * 0.9, full * (1 - clamp((a - 3.8) / 1.5) * 0.7));
    K.endCard(ctx, t, s[5] + 0.1, 'DRINK SOME WATER.', 'RIGHT NOW!', 'Your longest without it? Comment!');
  }

  Studio.film({
    draw(ctx, t) {
      const i = S.secAt(t);
      if (i === 0) { if (t < S.title) hookScene(ctx, t); else titleScene(ctx, t); }
      else if (i <= 4) bodyScene(ctx, t, i);
      else endScene(ctx, t);
      K.flash(ctx, t, [S.title, ...s.slice(1)]);
      Subs.draw(ctx, t, S.subtitles, { style: 'box', size: 50, maxW: 840 });
    },
    post: { paper: 0.35, vignette: 0.3, grain: 0.05 },
  });
})();
