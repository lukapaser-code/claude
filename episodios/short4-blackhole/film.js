// THE FILM: "What If You Fell Into a Black Hole?" (Short 4, 9:16). Every frame is a pure function of t.
(function () {
  const U = globalThis.U, G = globalThis.G, S = globalThis.SCORE, Studio = globalThis.Studio, Subs = globalThis.Subs, K = globalThis.KIT;
  const { clamp, lerp, ease, pulse } = U;
  const { SW, SH, SAFE, INK, YEL, RED, kid, lastBefore, mix } = K;
  const s = S.s;

  function space(ctx, t, seed = 41) {
    const g = ctx.createLinearGradient(0, 0, 0, SH); g.addColorStop(0, '#05040F'); g.addColorStop(1, '#1A1033');
    ctx.fillStyle = g; ctx.fillRect(0, 0, SW, SH);
    K.stars(ctx, 110, 0, 0, SW, SH, t, seed);
  }
  // the black hole: a dark disc with a glowing, spinning ring (centre x, y, radius r)
  function hole(ctx, x, y, r, t) {
    const glow = ctx.createRadialGradient(x, y, r * 0.9, x, y, r * 2.4); glow.addColorStop(0, 'rgba(255,150,60,0.55)'); glow.addColorStop(1, 'rgba(255,90,30,0)');
    ctx.fillStyle = glow; ctx.fillRect(x - r * 2.6, y - r * 2.6, r * 5.2, r * 5.2);
    // back half of the ring
    ctx.save(); ctx.translate(x, y);
    for (let k = 0; k < 3; k++) G.ellipse(ctx, 0, 0, r * (1.9 - k * 0.22), r * (0.42 - k * 0.05), { fill: null, color: ['#FF8A3D', '#FFC46B', '#FFF0C2'][k], lw: 18 - k * 4, seed: 300 + k });
    ctx.restore();
    G.ellipse(ctx, x, y, r, r, { fill: '#000000', seed: 310, stroke: '#FFB15C', lw: 6 });
    // front half of the ring passes over the disc
    ctx.save(); ctx.beginPath(); ctx.rect(x - r * 2.2, y, r * 4.4, r); ctx.clip(); ctx.translate(x, y);
    for (let k = 0; k < 3; k++) G.ellipse(ctx, 0, 0, r * (1.9 - k * 0.22), r * (0.42 - k * 0.05), { fill: null, color: ['#FF8A3D', '#FFC46B', '#FFF0C2'][k], lw: 18 - k * 4, seed: 320 + k });
    ctx.restore();
    // sparks orbiting the ring
    for (let k = 0; k < 10; k++) { const a = t * (1.2 + k * 0.05) + k * 0.63; ctx.fillStyle = 'rgba(255,240,200,0.9)'; ctx.beginPath(); ctx.arc(x + Math.cos(a) * r * 1.8, y + Math.sin(a) * r * 0.38, 5, 0, 7); ctx.fill(); }
  }
  // the kid in a space helmet; sy stretches him tall (spaghetti), tint reddens him
  function astro(ctx, x, y, k, o = {}) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(o.rot || 0); ctx.scale(k * (o.sx || 1), k * (o.sy || 1));
    kid(ctx, { x: 0, y: 390, s: 0.9, shadow: false, handL: o.handL || [-130, -260], handR: o.handR || [130, -260], mouth: o.mouth || 'o', lid: o.lid || 0, pupil: o.pupil || 0.8, look: o.look || 0, lookY: o.lookY || 0, seed: 7 });
    G.ellipse(ctx, 0, 3, 138, 135, { fill: 'rgba(190,225,255,0.18)', seed: 330, color: '#DDEEFF', lw: 6 });
    ctx.restore();
  }
  function ship(ctx, x, y, k, t) {
    ctx.save(); ctx.translate(x, y + Math.sin(t * 1.3) * 8); ctx.scale(k, k);
    G.rrect(ctx, -140, -50, 280, 100, 46, { fill: '#D9DEE8', seed: 340 });
    G.poly(ctx, [[140, -30], [210, 0], [140, 30]], { fill: '#E5484D', seed: 341 });
    for (let i = 0; i < 3; i++) { G.ellipse(ctx, -70 + i * 70, -6, 26, 26, { fill: '#7FD1FF', seed: 342 + i }); G.ellipse(ctx, -70 + i * 70, 0, 14, 14, { fill: INK, seed: 350 + i, stroke: null }); ctx.fillStyle = '#FFF'; ctx.beginPath(); ctx.arc(-74 + i * 70, -8, 5, 0, 7); ctx.arc(-64 + i * 70, -8, 5, 0, 7); ctx.fill(); }
    ctx.restore();
  }

  function hookScene(ctx, t) {
    space(ctx, t);
    hole(ctx, SW / 2, SH * 0.6, 170, t);
    const p = clamp(t / S.title);
    astro(ctx, lerp(SW * 0.72, SW * 0.58, p), lerp(SH * 0.3, SH * 0.48, ease.inQuad(p)), lerp(0.7, 0.4, p), { rot: t * 0.8, mouth: 'o' });
    ship(ctx, SW * 0.22, SH * 0.28, 0.9, t);
    const a = clamp((t - 0.15) / 0.25);
    if (a > 0) { const k = lerp(1.5, 1, ease.outCubic(a)); ctx.save(); ctx.translate(SAFE.x + SAFE.w / 2, SAFE.y + 140); ctx.scale(k, k); G.text(ctx, 'FALLING IN…', 0, 0, { size: 100, fam: 'Bungee', align: 'center', color: '#FFFFFF', stroke: INK, strokeW: 12, alpha: a }); G.text(ctx, 'FOREVER?', 0, 120, { size: 110, fam: 'Bungee', align: 'center', color: YEL, stroke: INK, strokeW: 12, alpha: a }); ctx.restore(); }
  }
  function titleScene(ctx, t) {
    space(ctx, t, 51);
    hole(ctx, SW / 2, 1320, 130, t);
    const T0 = S.title, b = S.BEAT;
    K.titleLines(ctx, t, [
      { t: T0, text: 'WHAT IF YOU', size: 92, color: YEL },
      { t: T0 + b, text: 'FELL INTO', size: 130 },
      { t: T0 + b, text: 'A BLACK', size: 150 },
      { t: T0 + 2 * b, text: 'HOLE?', size: 180, color: '#FF8A3D' },
    ], SAFE.x + SAFE.w / 2, 300);
  }
  // 1: a small hole: the stretch
  function smallScene(ctx, t) {
    space(ctx, t, 61);
    const hy = SH * 0.74;
    hole(ctx, SW / 2, hy, 90, t);
    const n = S.stretch.filter((x) => x <= t).length, last = lastBefore(S.stretch, t);
    const sy = 1 + n * 0.15 + (last !== null ? 0.08 * U.springKick(t, last, 6, 12) : 0), sx = 1 / Math.sqrt(sy);
    // the gravity arrows: feet pulled harder than head
    const kx = SW / 2, ky = SH * 0.42;
    astro(ctx, kx, ky, 0.6, { sx, sy, rot: Math.PI, mouth: n > 4 ? 'wavy' : 'o', pupil: 0.6, handL: [-60, -380], handR: [60, -380] });
    const pull = (y, len, c) => { G.line(ctx, [[kx + 230, y], [kx + 230, y + len]], { lw: 12, color: c, seed: 360 + len }); G.poly(ctx, [[kx + 205, y + len], [kx + 255, y + len], [kx + 230, y + len + 40]], { fill: c, seed: 370 + len }); };
    pull(SH * 0.24, 70, '#7FD1FF'); pull(SH * 0.47, 200, '#FF8A3D');
    G.text(ctx, 'HEAD', kx + 270, SH * 0.24 + 40, { size: 34, fam: 'Bungee', color: '#7FD1FF' });
    G.text(ctx, 'FEET', kx + 270, SH * 0.47 + 100, { size: 34, fam: 'Bungee', color: '#FF8A3D' });
    K.stamp(ctx, t, s[1], ...S.STAMPS[1], { size: 112,  color: YEL });
  }
  // 2: a giant hole: float across calmly
  function giantScene(ctx, t) {
    space(ctx, t, 71);
    const a = t - s[2], d = s[3] - s[2];
    // the edge of a huge hole fills the bottom of the screen
    const R = 1600, cx = SW / 2, cy = SH * 0.62 + R;
    const glow = ctx.createRadialGradient(cx, cy, R * 0.98, cx, cy, R * 1.15); glow.addColorStop(0, 'rgba(255,150,60,0.6)'); glow.addColorStop(1, 'rgba(255,90,30,0)');
    ctx.fillStyle = glow; ctx.fillRect(0, 0, SW, SH);
    G.ellipse(ctx, cx, cy, R, R, { fill: '#000', seed: 380, stroke: '#FFB15C', lw: 8 });
    G.text(ctx, 'EVENT HORIZON', SAFE.x + 20, SH * 0.62 + 90, { size: 40, fam: 'Bungee', align: 'left', color: '#FFB15C' });
    const p = clamp(a / d);
    astro(ctx, SW / 2, lerp(SH * 0.4, SH * 0.58, ease.inOutQuad(p)), 0.7, { rot: Math.sin(t) * 0.2, mouth: 'smile', lid: 0.3, handL: [-120, -200], handR: [120, -200] });
    K.stamp(ctx, t, s[2], ...S.STAMPS[2], { size: 112,  color: '#7FD1FF' });
  }
  // 3: the friends' view: you slow down, turn red and dim, frozen at the edge
  function friendsScene(ctx, t) {
    space(ctx, t, 81);
    hole(ctx, SW / 2, SH * 0.66, 140, t);
    const a = t - s[3], ticks = S.slowTicks.filter((x) => x <= t).length;
    const slow = 1 - Math.exp(-a * 0.35); // position eases toward the edge and never quite reaches it
    const red = clamp(ticks / S.slowTicks.length), dim = clamp((t - S.frozen) / 1.5);
    ctx.save(); ctx.globalAlpha = 1 - 0.45 * dim;
    if (red > 0) ctx.filter = `sepia(${red}) saturate(${1 + 3 * red}) hue-rotate(${-40 * red}deg) brightness(${1 - 0.45 * dim})`;
    astro(ctx, SW / 2 + 240 * (1 - slow), SH * 0.66 - 240 - 120 * (1 - slow), 0.5 - 0.15 * slow, { rot: 0.6, mouth: 'o' });
    ctx.filter = 'none';
    ctx.restore();
    ship(ctx, SW * 0.25, SAFE.y + 420, 0.85, t);
    // their clock, ticking slower and slower
    const cx = SW * 0.74, cy = SAFE.y + 420;
    G.ellipse(ctx, cx, cy, 80, 80, { fill: '#FBF6EA', seed: 390, lw: 6 });
    const last = lastBefore(S.slowTicks, t), ang = ticks / 12 * Math.PI * 2 - Math.PI / 2 + (last !== null ? 0.08 * U.springKick(t, last, 9, 14) : 0);
    G.line(ctx, [[cx, cy], [cx + Math.cos(ang) * 64, cy + Math.sin(ang) * 64]], { lw: 5, color: RED, seed: 391 });
    G.text(ctx, 'THEIR VIEW', cx, cy + 130, { size: 30, fam: 'Bungee', align: 'center', color: '#FFFFFF' });
    K.stamp(ctx, t, s[3], ...S.STAMPS[3], { size: 112,  color: '#FF8A3D' });
  }
  // 4: your view: you cross; the light curls in behind you
  function yourScene(ctx, t) {
    const inside = t >= S.cross;
    if (!inside) { space(ctx, t, 91); hole(ctx, SW / 2, SH * 0.62, 260 + (t - s[4]) * 40, t); }
    else {
      ctx.fillStyle = '#000'; ctx.fillRect(0, 0, SW, SH);
      // light rays try to leave and bend back in
      for (let k = 0; k < 12; k++) {
        const a0 = k / 12 * Math.PI * 2, p = ((t - S.cross) * 0.5 + k * 0.08) % 1, pts = [];
        for (let j = 0; j <= 20; j++) { const u = j / 20 * p; const r = 80 + Math.sin(u * Math.PI) * 420; pts.push([SW / 2 + Math.cos(a0 + u * 2.4) * r, SH * 0.5 + Math.sin(a0 + u * 2.4) * r]); }
        G.line(ctx, pts, { lw: 6, color: `rgba(255,220,150,${0.8 - p * 0.6})`, seed: 400 + k });
      }
    }
    astro(ctx, SW / 2, SH * 0.5, 0.65, { rot: Math.sin(t * 0.6) * 0.3, mouth: inside ? 'o' : 'none', pupil: inside ? 0.6 : 0.9, lookY: inside ? -0.8 : 0.6 });
    K.stamp(ctx, t, s[4], ...S.STAMPS[4], { size: 112,  color: YEL });
    if (inside) { const a = clamp((t - S.sayAt('Not even light')) / 0.3); if (a > 0) G.text(ctx, 'NOT EVEN LIGHT ESCAPES', SW / 2, SAFE.y + 380, { size: 52, fam: 'Bungee', align: 'center', color: '#FFDCA0', alpha: a }); }
  }
  function endScene(ctx, t) {
    space(ctx, t, 101);
    hole(ctx, SW / 2, SH * 0.7, 150, t);
    astro(ctx, SW * 0.68, SH * 0.52, 0.45, { rot: t * 0.6, mouth: 'smile' });
    K.endCard(ctx, t, s[5] + 0.1, 'WOULD YOU', 'TAKE THE TRIP?', 'Comment YES or NO!');
  }

  Studio.film({
    draw(ctx, t) {
      const i = S.secAt(t);
      if (i === 0) { if (t < S.title) hookScene(ctx, t); else titleScene(ctx, t); }
      else if (i === 1) smallScene(ctx, t);
      else if (i === 2) giantScene(ctx, t);
      else if (i === 3) friendsScene(ctx, t);
      else if (i === 4) yourScene(ctx, t);
      else endScene(ctx, t);
      K.flash(ctx, t, [S.title, ...s.slice(1), S.cross]);
      Subs.draw(ctx, t, S.subtitles, { style: 'box', size: 50, maxW: 840 });
    },
    post: { paper: 0.25, vignette: 0.35, grain: 0.05 },
  });
})();
