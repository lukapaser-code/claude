// THE FILM: "Can Screaming for 8 Years Heat Your Coffee?" (Short 5, 9:16). Every frame is a pure function of t.
(function () {
  const U = globalThis.U, G = globalThis.G, S = globalThis.SCORE, Studio = globalThis.Studio, Subs = globalThis.Subs, K = globalThis.KIT;
  const { clamp, lerp, ease, pulse } = U;
  const { SW, SH, SAFE, cam, INK, YEL, RED, kid, lastBefore, mix } = K;
  const s = S.s;
  const KX = 640, KY = 905, KS = 1.2, TOP = 640; // the kid, the counter top
  const MX = 1060; // the mug on the counter

  function kitchen(ctx, t, o = {}) {
    ctx.fillStyle = o.cold ? '#CFE3EE' : '#F3E6CF'; ctx.fillRect(-900, -900, 3720, 1700);
    for (let x = -900; x < 2820; x += 90) G.line(ctx, [[x, -900], [x, 800]], { color: 'rgba(120,90,60,0.12)', lw: 4, seed: 10 + x });
    for (let y = -900; y < 800; y += 90) G.line(ctx, [[-900, y], [2820, y]], { color: 'rgba(120,90,60,0.12)', lw: 4, seed: 900 + y });
    ctx.fillStyle = '#A97B54'; ctx.fillRect(-900, 800, 3720, 1400);
    // counter + microwave
    G.rrect(ctx, 830, TOP, 900, 300, 10, { fill: '#6F8FAF', seed: 20, hatch: { color: 'rgba(0,0,0,0.1)', gap: 12 } });
    G.rrect(ctx, 810, TOP - 24, 940, 34, 8, { fill: '#E8E1D4', seed: 21 });
    G.rrect(ctx, 1240, TOP - 250, 340, 226, 18, { fill: '#D9DEE8', seed: 22 });
    G.rrect(ctx, 1262, TOP - 230, 220, 186, 12, { fill: o.micro ? '#FFD45C' : '#2A2F3A', seed: 23 });
    G.rrect(ctx, 1500, TOP - 220, 60, 30, 6, { fill: '#1E2A30', seed: 24 });
    G.text(ctx, o.clock || '12:00', 1530, TOP - 197, { size: 22, fam: 'Bungee', align: 'center', color: '#7CFF9B' });
  }
  function mug(ctx, x, y, k, t, heat, iced) {
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k);
    G.rrect(ctx, -60, -130, 120, 130, 16, { fill: '#F4EEE2', seed: 30 });
    G.line(ctx, [[60, -105], [95, -95], [95, -40], [60, -30]], { lw: 12, seed: 31 });
    G.ellipse(ctx, 0, -126, 52, 12, { fill: '#6B4226', seed: 32 });
    if (iced) { G.rrect(ctx, -30, -150, 46, 40, 6, { fill: 'rgba(210,240,255,0.9)', seed: 33 }); G.rrect(ctx, 0, -142, 40, 36, 6, { fill: 'rgba(210,240,255,0.9)', seed: 34 }); }
    for (let k2 = 0; k2 < 3 && heat > 0.05; k2++) {
      const ph = (t * 0.8 + k2 * 0.33) % 1;
      G.line(ctx, [[-20 + k2 * 20, -150 - ph * 60], [-12 + k2 * 20, -180 - ph * 60], [-22 + k2 * 20, -210 - ph * 60]], { color: 'rgba(255,255,255,0.85)', lw: 6, seed: 35 + k2, alpha: heat * (1 - ph) });
    }
    ctx.restore();
  }
  // sound waves leave his mouth on each scream and fade to almost nothing before they reach the mug
  function waves(ctx, t, fromX, fromY) {
    for (const sc of S.screams) {
      for (let k = 0; k < 4; k++) {
        const d = t - sc - k * S.BEAT / 2; if (d < 0 || d > 1.1) continue;
        const x = lerp(fromX + 150, MX - 60, d / 1.1), a = (1 - d / 1.1);
        G.line(ctx, [[x, fromY - 80 * a - 20], [x + 26 * a + 8, fromY], [x, fromY + 80 * a + 20]], { lw: 3 + 10 * a, color: `rgba(255,90,95,${0.3 + 0.7 * a})`, seed: 40 + k });
      }
    }
  }
  const screaming = (t) => { const sc = lastBefore(S.screams, t); return sc !== null && t - sc < 0.9 ? 1 - (t - sc) / 0.9 : 0; };
  const mouthW = (x, y, k = KS) => [x + 0 * k, y - (430 - 62) * k];

  function hookScene(ctx, t) {
    ctx.save(); cam(ctx, 800, 430, 1.5);
    kitchen(ctx, t);
    const sc = screaming(t);
    kid(ctx, { x: KX, y: KY, s: KS, mouth: sc > 0 ? 'yawn' : 'smile', yawn: 1 + sc, lid: 0, pupil: sc > 0 ? 0.6 : 1, look: 1, handL: sc > 0 ? [-120, -330] : undefined, handR: sc > 0 ? [120, -330] : undefined, shake: sc * 4, seed: 1 });
    mug(ctx, MX, TOP - 8, 1, t, 0.3, false);
    waves(ctx, t, ...mouthW(KX, KY));
    ctx.restore();
    const a = clamp((t - 0.15) / 0.25);
    if (a > 0) { const k = lerp(1.5, 1, ease.outCubic(a)); ctx.save(); ctx.translate(SAFE.x + SAFE.w / 2, SAFE.y + 140); ctx.scale(k, k); G.text(ctx, '8 YEARS OF SCREAMING', 0, 0, { size: 70, fam: 'Bungee', align: 'center', color: '#FFFFFF', stroke: INK, strokeW: 10, alpha: a }); G.text(ctx, '= HOT COFFEE?', 0, 110, { size: 100, fam: 'Bungee', align: 'center', color: YEL, stroke: INK, strokeW: 12, alpha: a }); ctx.restore(); }
  }
  function titleScene(ctx, t) {
    const g = ctx.createLinearGradient(0, 0, 0, SH); g.addColorStop(0, '#6B4226'); g.addColorStop(1, '#2E1B10');
    ctx.fillStyle = g; ctx.fillRect(0, 0, SW, SH);
    G.rays(ctx, SW / 2, 1250, { n: 16, r0: 120, r1: 1500, color: 'rgba(255,220,160,0.08)', lw: 70, spin: t * 0.2 });
    const T0 = S.title, b = S.BEAT;
    K.titleLines(ctx, t, [
      { t: T0, text: 'CAN SCREAMING', size: 92, color: '#FF5A5F' },
      { t: T0 + b, text: 'FOR 8 YEARS', size: 110 },
      { t: T0 + b, text: 'HEAT YOUR', size: 120 },
      { t: T0 + 2 * b, text: 'COFFEE?', size: 170, color: YEL },
    ], SAFE.x + SAFE.w / 2, 280);
    mug(ctx, SW / 2, 1300, 1.4, t, 0.6, false);
  }
  // 1: the energy: the scream is mostly body heat
  function energyScene(ctx, t) {
    ctx.save(); cam(ctx, 800, 430, 1.5);
    kitchen(ctx, t);
    const sc = screaming(t);
    const heat = clamp((t - S.sayAt('Most of your effort')) / 0.8);
    if (heat > 0) { const g = ctx.createRadialGradient(KX, KY - 300, 50, KX, KY - 300, 420); g.addColorStop(0, `rgba(255,120,40,${0.55 * heat})`); g.addColorStop(1, 'rgba(255,120,40,0)'); ctx.fillStyle = g; ctx.fillRect(KX - 450, KY - 750, 900, 900); }
    kid(ctx, { x: KX, y: KY, s: KS, mouth: sc > 0 ? 'yawn' : 'wavy', yawn: 1 + sc, lid: sc > 0 ? 0 : 0.3, pupil: 0.7, look: 1, handL: sc > 0 ? [-120, -330] : undefined, handR: sc > 0 ? [120, -330] : undefined, shake: sc * 4, seed: 1 });
    mug(ctx, MX, TOP - 8, 1, t, 0.3, false);
    waves(ctx, t, ...mouthW(KX, KY));
    ctx.restore();
    K.stamp(ctx, t, s[1], ...S.STAMPS[1], { size: 120 });
    // the split: heat vs sound
    if (heat > 0) {
      const x0 = SAFE.x + 30, y0 = SAFE.y + 290, w = 520;
      G.rrect(ctx, x0, y0, w + 40, 170, 20, { fill: 'rgba(246,240,226,0.94)', seed: 50 });
      G.text(ctx, 'HEAT', x0 + 20, y0 + 60, { size: 36, fam: 'Bungee', color: '#E0703E' });
      G.rrect(ctx, x0 + 150, y0 + 30, (w - 130) * heat, 38, 12, { fill: '#E0703E', seed: 51 });
      G.text(ctx, 'SOUND', x0 + 20, y0 + 130, { size: 36, fam: 'Bungee', color: '#4FA3FF' });
      G.rrect(ctx, x0 + 150, y0 + 100, 8, 38, 4, { fill: '#4FA3FF', seed: 52 });
    }
  }
  // 2: the math: a balance scale
  function mathScene(ctx, t) {
    ctx.fillStyle = '#20264E'; ctx.fillRect(0, 0, SW, SH);
    const cx = SW / 2, cy = 880;
    const ang = -0.32 * ease.outBack(clamp((t - S.tip) / 0.5), 2.5) - 0.0 + (t < S.tip ? 0.05 * Math.sin(t * 3) : 0);
    G.poly(ctx, [[cx - 70, cy + 360], [cx + 70, cy + 360], [cx, cy]], { fill: '#C9A86A', seed: 60 });
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(ang);
    G.line(ctx, [[-300, 0], [300, 0]], { lw: 16, color: '#E8D19A', seed: 61 });
    ctx.restore();
    const end = (sd) => [cx + Math.cos(ang) * 300 * sd, cy + Math.sin(ang) * 300 * sd];
    const pan = (sd, draw) => { const [x, y] = end(sd); G.line(ctx, [[x, y], [x - 90, y + 160]], { lw: 4, seed: 62 + sd }); G.line(ctx, [[x, y], [x + 90, y + 160]], { lw: 4, seed: 64 + sd }); G.ellipse(ctx, x, y + 170, 130, 26, { fill: '#E8D19A', seed: 66 + sd }); draw(x, y + 160); };
    pan(-1, (x, y) => { mug(ctx, x, y, 1.1, t, 1, false); G.text(ctx, 'TENS OF THOUSANDS', x, y + 90, { size: 30, fam: 'Bungee', align: 'center', color: '#FFFFFF' }); G.text(ctx, 'OF JOULES', x, y + 130, { size: 30, fam: 'Bungee', align: 'center', color: '#FFFFFF' }); });
    pan(1, (x, y) => { const a = clamp((t - S.tip + 0.6) / 0.3); if (a > 0) { G.text(ctx, '“AAA!”', x, y - 20, { size: 40, fam: 'Bungee', align: 'center', color: '#FF5A5F', alpha: a }); G.text(ctx, 'A TINY FRACTION', x, y + 90, { size: 30, fam: 'Bungee', align: 'center', color: '#FFFFFF', alpha: a }); G.text(ctx, 'OF A WATT', x, y + 130, { size: 30, fam: 'Bungee', align: 'center', color: '#FFFFFF', alpha: a }); } });
    K.stamp(ctx, t, s[2], ...S.STAMPS[2], { size: 120, color: YEL });
  }
  // 3: the catch: the cup cools faster than you heat it
  function catchScene(ctx, t) {
    const iced = t >= S.cold;
    ctx.save(); cam(ctx, 900, 430, 1.5);
    kitchen(ctx, t, { cold: iced });
    const sc = 0.5 + 0.5 * Math.sin(t * 9);
    kid(ctx, { x: KX + 100, y: KY, s: KS, mouth: 'yawn', yawn: 1 + sc * 0.6, lid: 0.2, look: 1, handL: [-120, -330], handR: [120, -330], seed: 1, shake: 2 });
    mug(ctx, MX + 60, TOP - 8, 1.1, t, 0, iced);
    // the thermometer
    const tx = 1200, ty = 20;
    const up = S.warm.filter((x) => x <= t).length * 0.03;
    const lvl = t < S.cools ? 0.35 + up : lerp(0.35 + S.warm.length * 0.03, 0.12, clamp((t - S.cools) / 1.5));
    G.rrect(ctx, tx - 26, ty, 52, 300, 26, { fill: '#FFFFFF', seed: 70, lw: 5 });
    G.ellipse(ctx, tx, ty + 320, 46, 46, { fill: '#E5484D', seed: 71 });
    G.rrect(ctx, tx - 12, ty + 300 - 280 * lvl, 24, 280 * lvl + 20, 12, { fill: '#E5484D', seed: 72, stroke: null });
    ctx.restore();
    if (iced) { ctx.fillStyle = 'rgba(150,200,255,0.18)'; ctx.fillRect(0, 0, SW, SH); }
    K.stamp(ctx, t, s[3], ...S.STAMPS[3], { size: 120, color: '#7FD1FF' });
    if (iced) { const a = clamp((t - S.cold) / 0.3); G.text(ctx, 'STILL COLD.', SW / 2, SAFE.y + 380, { size: 90, fam: 'Bungee', align: 'center', color: '#BFE6FF', stroke: INK, strokeW: 10, alpha: a }); }
  }
  // 4: your voice gives out
  function voiceScene(ctx, t) {
    ctx.save(); cam(ctx, 760, 430, 1.5);
    kitchen(ctx, t);
    kid(ctx, { x: KX, y: KY, s: KS, mouth: 'wavy', lid: 0.45, bags: 0.6, lookY: 0.5, handL: [-30, -300], handR: [30, -305], seed: 1 });
    const [mx, my] = mouthW(KX, KY);
    for (const c of S.croaks) { const d = t - c; if (d < 0 || d > 1) continue; G.text(ctx, '…', mx + 140 + d * 80, my - d * 60, { size: 60, fam: 'Bungee', color: '#7A6E80', alpha: 1 - d }); }
    // the sore throat
    const g = ctx.createRadialGradient(KX, KY - 330 * KS, 10, KX, KY - 330 * KS, 90); g.addColorStop(0, `rgba(255,40,40,${0.5 + 0.2 * Math.sin(t * 6)})`); g.addColorStop(1, 'rgba(255,40,40,0)');
    ctx.fillStyle = g; ctx.fillRect(KX - 100, KY - 330 * KS - 100, 200, 200);
    ctx.restore();
    K.stamp(ctx, t, s[4], ...S.STAMPS[4], { size: 120, color: '#FF5A5F' });
  }
  function endScene(ctx, t) {
    ctx.fillStyle = '#20264E'; ctx.fillRect(0, 0, SW, SH);
    const x0 = SAFE.x + 60, y0 = SAFE.y + 700, w = SAFE.w - 120;
    G.rrect(ctx, x0, y0, w, 330, 26, { fill: '#F6F0E2', seed: 80 });
    const r1 = clamp((t - S.ding + 0.1) / 0.25), r2 = clamp((t - S.never + 0.1) / 0.25);
    if (r1 > 0) { G.text(ctx, 'MICROWAVE', x0 + 40, y0 + 110, { size: 56, fam: 'Bungee', color: INK, alpha: r1 }); G.text(ctx, '1 MIN', x0 + w - 40, y0 + 110, { size: 56, fam: 'Bungee', align: 'right', color: '#2E8B57', alpha: r1 }); }
    if (r2 > 0) { G.text(ctx, 'SCREAMING', x0 + 40, y0 + 250, { size: 56, fam: 'Bungee', color: INK, alpha: r2 }); G.text(ctx, 'NEVER', x0 + w - 40, y0 + 250, { size: 56, fam: 'Bungee', align: 'right', color: RED, alpha: r2 }); }
    K.endCard(ctx, t, s[5] + 0.1, 'THE WEIRDEST', '"FACT" EVER?', 'Comment it below!');
  }

  Studio.film({
    draw(ctx, t) {
      const i = S.secAt(t);
      if (i === 0) { if (t < S.title) hookScene(ctx, t); else titleScene(ctx, t); }
      else if (i === 1) energyScene(ctx, t);
      else if (i === 2) mathScene(ctx, t);
      else if (i === 3) catchScene(ctx, t);
      else if (i === 4) voiceScene(ctx, t);
      else endScene(ctx, t);
      K.flash(ctx, t, [S.title, ...s.slice(1)]);
      Subs.draw(ctx, t, S.subtitles, { style: 'box', size: 50, maxW: 840 });
    },
    post: { paper: 0.35, vignette: 0.3, grain: 0.05 },
  });
})();
