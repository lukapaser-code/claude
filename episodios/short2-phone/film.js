// THE FILM: "What If You Quit Your Phone for 30 Days?" (Short 2, 9:16). Every frame is a pure function of t.
(function () {
  const U = globalThis.U, G = globalThis.G, S = globalThis.SCORE, Studio = globalThis.Studio, Subs = globalThis.Subs, Data = globalThis.Data, K = globalThis.KIT;
  const { clamp, lerp, ease, pulse } = U;
  const { SW, SH, SAFE, cam, FLOOR, KX, KY, KS, INK, YEL, RED, kid, room, lastBefore } = K;
  const s = S.s;
  const handW = (h, x = KX, y = KY, k = KS) => [x + h[0] * k, y + h[1] * k]; // kid-local hand -> world

  // a phone (centre x, y), screen on or off, with a scrolling feed
  function phone(ctx, x, y, k, rot, on, t, scroll = 0) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(k, k);
    G.rrect(ctx, -46, -84, 92, 168, 16, { fill: '#22222C', seed: 70 });
    if (on > 0) {
      ctx.save(); ctx.globalAlpha *= on;
      ctx.fillStyle = '#7FD1FF'; ctx.fillRect(-38, -72, 76, 144);
      ctx.beginPath(); ctx.rect(-38, -72, 76, 144); ctx.clip();
      for (let i = -1; i < 5; i++) {
        const yy = -72 + ((i * 40 - scroll * 40) % 200 + 200) % 200 - 20;
        ctx.fillStyle = ['#FF6B6B', '#FFD45C', '#B98CFF', '#6EE7A8'][(i + 4 + Math.floor(scroll)) % 4];
        ctx.fillRect(-32, yy, 64, 30);
      }
      ctx.restore();
    }
    ctx.restore();
  }
  // a notification card
  function note(ctx, x, y, k, grey, seed) {
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.rotate((U.hash(seed, 3) - 0.5) * 0.2);
    G.rrect(ctx, -150, -40, 300, 80, 20, { fill: grey ? '#9A97A3' : '#FFFFFF', seed: 80 + seed });
    G.ellipse(ctx, -108, 0, 24, 24, { fill: grey ? '#6E6B78' : ['#FF5A5F', '#4FA3FF', '#FFC531', '#3CCB7F'][seed % 4], seed: 90 + seed });
    G.line(ctx, [[-70, -10], [110, -10]], { lw: 9, color: grey ? '#7E7B88' : '#3A3340', seed: 100 + seed });
    G.line(ctx, [[-70, 14], [60, 14]], { lw: 7, color: grey ? '#8A8794' : '#9A93A3', seed: 110 + seed });
    ctx.restore();
  }
  function bulb(ctx, x, y, k, seed) {
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k);
    G.rays(ctx, 0, -10, { n: 10, r0: 60, r1: 92, color: 'rgba(255,222,89,0.9)', lw: 8, spin: 0 });
    G.ellipse(ctx, 0, -10, 46, 50, { fill: YEL, seed });
    G.rrect(ctx, -22, 34, 44, 30, 6, { fill: '#B8B2A8', seed: seed + 1 });
    ctx.restore();
  }
  function tumbleweed(ctx, x, y, r, rot) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
    for (let k = 0; k < 7; k++) { const a = k * 0.9; G.ellipse(ctx, Math.cos(a) * r * 0.2, Math.sin(a) * r * 0.2, r * (0.7 + 0.1 * (k % 3)), r * (0.5 + 0.1 * (k % 2)), { fill: null, color: '#9C7B4E', lw: 5, seed: 130 + k }); }
    ctx.restore();
  }

  // ---------- 0: hook, night, the glowing phone ----------
  function hookScene(ctx, t) {
    const z = lerp(1.95, 2.2, ease.inOutQuad(clamp(t / S.title)));
    const [hx, hy] = K.HEAD();
    const gone = t >= S.snatch;
    ctx.save();
    ctx.translate(SW / 2, SH * 0.45); ctx.scale(z * 1.05, z * 1.05); ctx.translate(-hx, -hy - 60);
    room(ctx, t, { u: 1, f: 0.6, night: true });
    const hand = gone ? [70, -260] : [40, -300];
    const o = { x: KX, y: KY, s: KS, handR: hand, handL: gone ? [-70, -260] : [-20, -290], lookY: gone ? -0.9 : 0.7, look: gone ? 0.4 : 0.05, pupil: gone ? 0.6 : 0.85, bags: 0.3, mouth: gone ? 'o' : 'none', lid: gone ? 0 : 0.25, seed: 1 };
    kid(ctx, o);
    const scroll = S.flicks.filter((f) => f <= t).length + (lastBefore(S.flicks, t) !== null ? ease.outCubic(clamp((t - lastBefore(S.flicks, t)) / 0.15)) : 0);
    if (!gone) phone(ctx, ...handW([30, -330]), KS * 0.95, 0.1, 1, t, scroll);
    else { // the phone flies up and away, spinning
      const a = t - S.snatch, [px, py] = handW([30, -330]);
      if (a < 1.2) phone(ctx, px + a * 300, py - a * 900 - 200 * a * a, KS * 0.95, 0.1 + a * 9, 1, t, scroll);
    }
    ctx.restore();
    // the screen's blue glow on the face, gone when the phone is
    const glow = gone ? Math.max(0, 1 - (t - S.snatch) * 3) : 1;
    ctx.fillStyle = 'rgba(8,6,24,0.5)'; ctx.fillRect(0, 0, SW, SH);
    if (glow > 0) { const g = ctx.createRadialGradient(SW / 2, SH * 0.45, 40, SW / 2, SH * 0.45, 600); g.addColorStop(0, `rgba(110,200,255,${0.35 * glow})`); g.addColorStop(1, 'rgba(110,200,255,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, SW, SH); }
    const a = clamp((t - 0.15) / 0.25);
    if (a > 0) { // the text hook: readable before the voice lands
      const k = lerp(1.5, 1, ease.outCubic(a));
      ctx.save(); ctx.translate(SAFE.x + SAFE.w / 2, SAFE.y + 140); ctx.scale(k, k);
      G.text(ctx, '30 DAYS.', 0, 0, { size: 110, fam: 'Bungee', align: 'center', color: '#FFFFFF', stroke: INK, strokeW: 12, alpha: a });
      G.text(ctx, 'NO PHONE.', 0, 120, { size: 110, fam: 'Bungee', align: 'center', color: YEL, stroke: INK, strokeW: 12, alpha: a });
      ctx.restore();
    }
  }

  // ---------- title ----------
  function titleScene(ctx, t) {
    const g = ctx.createLinearGradient(0, 0, 0, SH); g.addColorStop(0, '#1B2147'); g.addColorStop(1, '#3B2D63');
    ctx.fillStyle = g; ctx.fillRect(0, 0, SW, SH);
    K.stars(ctx, 50, 0, 0, SW, SH * 0.85, t);
    const T0 = S.title, b = S.BEAT;
    K.titleLines(ctx, t, [
      { t: T0, text: 'WHAT IF YOU', size: 92, color: YEL },
      { t: T0 + b, text: 'QUIT YOUR', size: 120 },
      { t: T0 + b, text: 'PHONE', size: 170, color: '#7FD1FF' },
      { t: T0 + 2 * b, text: 'FOR 30 DAYS?', size: 110, color: '#FF5A5F' },
    ], SAFE.x + SAFE.w / 2, 380);
    kid(ctx, { x: 560, y: 1290, s: 0.6, handR: [90, -250], handL: [-90, -250], lookY: -0.6, look: 0.6, mouth: 'frown', seed: 3 });
    // the empty-hand shrug + a crossed-out phone
    const k = ease.outBack(clamp((t - T0 - 2 * b) / 0.3), 2);
    if (k > 0) { ctx.save(); ctx.translate(800, 1120); ctx.scale(k, k); phone(ctx, 0, 0, 1.3, 0.15, 1, t, 0); G.line(ctx, [[-90, -110], [90, 110]], { lw: 22, color: RED, seed: 140 }); ctx.restore(); }
  }

  // ---------- 1-4: the room ----------
  function roomScene(ctx, t, i) {
    const a = t - s[i];
    const opt = [null, { u: 0.25, f: 0.1 }, { u: 0.45, f: 0.55 }, { u: 0.05, f: 0 }, { u: 1, f: 0.2, night: true }][i];
    ctx.save();
    if (i === 4) { sleepRoom(ctx, t); ctx.restore(); return; }
    cam(ctx, 800, 481, 1.5);
    room(ctx, t, { ...opt, ticks: S.ticks });
    const o = { x: KX, y: KY, s: KS, seed: 1, look: 0.15, mouth: 'none', lid: 0.15 };
    if (i === 1) {
      // he keeps patting the empty pocket; each phantom buzz makes him jump
      const pat = Math.sin(a * 5) > 0;
      o.handR = pat ? [40, -175] : [70, -200]; o.lookY = 0.8; o.look = 0.2; o.mouth = 'frown';
      const bz = lastBefore(S.buzzes, t);
      if (bz !== null && t - bz < 0.7) { const j = 1 - (t - bz) / 0.7; o.y = KY - 40 * Math.sin(Math.PI * Math.min(1, (t - bz) / 0.35)); o.pupil = 0.6; o.mouth = 'o'; o.lid = 0; o.handL = [-60, -190 + 10 * j]; }
    }
    if (i === 2) {
      o.lid = 0.6; o.headDrop = 20; o.headRot = -0.1 + Math.sin(t * 0.8) * 0.03; o.mouth = 'wavy'; o.handL = [-95, -150]; o.handR = [95, -150]; o.look = -0.3; o.lookY = 0.3;
      const yawnT = sayAt('Boredom hits') + 0.4, y = clamp(1 - Math.abs(t - yawnT - 0.6) / 0.8);
      if (y > 0) { o.mouth = 'yawn'; o.yawn = 0.4 + y; o.handL = [lerp(-95, -40, y), lerp(-150, -360, y)]; }
    }
    if (i === 3) { o.lid = 0; o.mouth = 'smile'; o.look = 0.9; o.lookY = -0.5; o.handR = [100, -200]; }
    // week 1: a tumbleweed rolls through the empty afternoon
    if (i === 2) { const p = clamp((a - 1) / (s[3] - s[2] - 1.6)); if (p > 0 && p < 1) tumbleweed(ctx, lerp(1300, 300, p), FLOOR + 60 - Math.abs(Math.sin(p * 18)) * 30, 46, -p * 30); }
    kid(ctx, o);
    // day 1: buzz arcs at the empty pocket
    if (i === 1) for (const bz of S.buzzes) {
      const d = t - bz; if (d < 0 || d > 0.55) continue;
      const [px, py] = handW([0, -160], o.x, o.y);
      for (const side of [-1, 1]) for (let r = 0; r < 2; r++) G.line(ctx, [[px + side * (110 + r * 30), py - 40], [px + side * (130 + r * 30), py], [px + side * (110 + r * 30), py + 40]], { lw: 8, color: YEL, seed: 150 + r + side, alpha: 1 - d / 0.55 });
    }
    // week 2: ideas pop around his head
    if (i === 3) {
      const [hx, hy] = K.HEAD();
      S.bulbs.forEach((b, j) => {
        const d = t - b.t; if (d < 0) return;
        const k = ease.outBack(clamp(d / 0.25), 3) * (1 - clamp((d - 2.4) / 0.3));
        if (k > 0) bulb(ctx, hx + (b.x < 0 ? -1 : 1) * (230 + Math.abs(b.x) * 60), hy - 40 - b.y * 200 - d * 10, k * 0.9, 160 + j * 3);
      });
    }
    ctx.restore();
    if (i === 2) { ctx.fillStyle = 'rgba(70,70,90,0.25)'; ctx.fillRect(0, 0, SW, SH); } // the grey of boredom
    K.stamp(ctx, t, s[i], ...S.STAMPS[i], { color: i === 3 ? YEL : '#FFFFFF' });
  }
  const sayAt = S.sayAt;

  function sleepRoom(ctx, t) {
    ctx.fillStyle = '#1B2147'; ctx.fillRect(0, 0, SW, SH);
    cam(ctx, 860, 520, 1.2);
    G.rrect(ctx, 1160, 90, 620, 470, 12, { fill: '#2B3466', seed: 900 });
    K.stars(ctx, 14, 1190, 120, 560, 380, t, 8);
    G.ellipse(ctx, 1300, 200, 56, 56, { fill: '#F6F0D8', seed: 901 });
    ctx.fillStyle = '#2A2348'; ctx.fillRect(-900, 760, 1920 + 1800, 1400);
    const by = 640;
    G.rrect(ctx, 380, by + 40, 1160, 220, 26, { fill: '#7A5038', seed: 910 });
    G.rrect(ctx, 330, by - 160, 70, 440, 16, { fill: '#7A5038', seed: 911 });
    G.ellipse(ctx, 610, by - 20, 170, 66, { fill: '#F6F0E2', seed: 912, hatch: { color: 'rgba(0,0,0,0.07)', gap: 10 } });
    const br = 1 + 0.025 * Math.sin(t * 2.2);
    ctx.save(); ctx.translate(620, by - 70); ctx.rotate(-0.25); ctx.scale(0.95, 0.95);
    G.ellipse(ctx, 0, 0, 112, 108, { fill: INK, seed: 913, stroke: '#000' });
    K.face(ctx, { sleep: true }, 5);
    ctx.restore();
    G.rrect(ctx, 700, by - 40 - 20 * br, 760, 150 + 20 * br, 60, { fill: '#5B8FB9', seed: 914, hatch: { color: 'rgba(0,0,0,0.12)', gap: 11 } });
    G.rrect(ctx, 690, by - 46 - 20 * br, 120, 70, 30, { fill: RED, seed: 915 });
    // the phone sleeps too: face down in a drawer on the nightstand
    G.rrect(ctx, 120, 560, 190, 200, 10, { fill: '#8A5A3C', seed: 920 });
    G.line(ctx, [[150, 640], [280, 640]], { lw: 5, seed: 921 });
    G.ellipse(ctx, 215, 610, 12, 8, { fill: '#D9B98C', seed: 922 });
    for (const n of S.musicbox) { if (n.midi % 2) continue; const za = t - n.t; if (za < 0 || za > 2.4) continue; G.text(ctx, 'Z', 720 + za * 60 + (n.midi % 3) * 20, 520 - za * 90, { size: 44 + za * 22, fam: 'Bungee', color: '#BFD8FF', alpha: 1 - za / 2.4 }); }
    ctx.setTransform(G.scale, 0, 0, G.scale, 0, 0);
    K.stamp(ctx, t, s[4], ...S.STAMPS[4], { color: '#BFD8FF' });
  }

  // ---------- 5: day 30, the flood ----------
  function floodScene(ctx, t) {
    const F = S.flood, a = t - s[5];
    ctx.save();
    cam(ctx, 800, 400, 1.5);
    room(ctx, t, { u: 0.3, f: 0.1, ticks: [] });
    const on = clamp((a - 0.6) / 0.3);
    const o = { x: KX, y: KY, s: KS, seed: 1, handR: [40, -300], handL: [-20, -290], lookY: 0.7, look: 0.05, pupil: 0.8, mouth: 'none', lid: 0.1 };
    const shock = t > F.t0 && t < S.matter;
    if (shock) { o.mouth = 'o'; o.pupil = 0.55; o.lid = 0; o.y = KY - 12 * pulse(t, lastBefore(S.pings.map((p) => p.t), t) ?? 0, 10); }
    if (t >= S.matter) { o.mouth = 'frown'; o.lid = 0.35; o.lookY = 0.3; }
    kid(ctx, o);
    phone(ctx, ...handW([30, -330]), KS * 0.95, 0.1, on, t, 0);
    // the notifications stack up around him
    const [hx, hy] = K.HEAD();
    const grey = clamp((t - S.matter) / 0.6);
    S.pings.forEach((p, j) => {
      const d = t - p.t; if (d < 0) return;
      const k = ease.outBack(clamp(d / 0.2), 2.5) * 0.85;
      const keep = j === 7 || j === 19; // the two that mattered
      // stacked on both sides of him, below the stamp and the counter
      const side = j % 2 ? 1 : -1, x = hx + side * (230 + p.x * 120), y = 400 + p.y * 300;
      ctx.save(); if (!keep) ctx.globalAlpha *= 1 - grey * 0.5;
      note(ctx, x, y, 0.75 * k * (keep ? 1 + 0.15 * grey : 1), !keep && grey > 0.5, j);
      ctx.restore();
    });
    ctx.restore();
    K.stamp(ctx, t, s[5], ...S.STAMPS[5], { color: YEL });
    // the counter
    if (t > F.t0) {
      const k = ease.outBack(clamp((t - F.t0) / 0.3), 2);
      ctx.save(); ctx.translate(SAFE.x + SAFE.w / 2, SAFE.y + 360); ctx.scale(k * 0.85, k * 0.85);
      G.rrect(ctx, -330, -110, 660, 200, 30, { fill: '#F6F0E2', seed: 170 });
      if (t < S.matter) {
        Data.counter(ctx, { x: 0, y: 10, from: 0, to: F.to, t, t0: F.t0, t1: F.t1, e: (x) => Math.pow(x, 1 / 0.7), size: 120, color: RED, fam: 'Bungee', weight: 400, suffix: '' });
        G.text(ctx, 'NOTIFICATIONS', 0, 70, { size: 44, fam: 'Inter', weight: 800, align: 'center', color: '#3A3340', boil: 0 });
      } else {
        G.text(ctx, 'MATTERED: 2', 0, 30, { size: 86, fam: 'Bungee', align: 'center', color: '#2E8B57' });
      }
      ctx.restore();
    }
  }

  // ---------- 6: the end card, a calendar fills up with crosses ----------
  function endScene(ctx, t) {
    const a = t - s[6];
    ctx.fillStyle = '#20264E'; ctx.fillRect(0, 0, SW, SH);
    G.rays(ctx, SW / 2, SH * 0.62, { n: 18, r0: 120, r1: 1400, color: 'rgba(255,222,89,0.08)', lw: 60, spin: t * 0.15 });
    const cx = SAFE.x + SAFE.w / 2, cy = SAFE.y + 840, cw = 76;
    G.rrect(ctx, cx - 3.5 * cw - 24, cy - 2.5 * cw - 24, 7 * cw + 48, 5 * cw + 56, 24, { fill: '#F6F0E2', seed: 180 });
    for (let d = 0; d < 30; d++) {
      const x = cx + ((d % 7) - 3.5) * cw + 4, y = cy + (Math.floor(d / 7) - 2) * cw + 4;
      G.rrect(ctx, x, y, cw - 8, cw - 8, 10, { fill: '#FFFFFF', seed: 190 + d, lw: 3 });
      const k = clamp((a - 0.2 - d * 0.06) / 0.12);
      if (k > 0) { G.line(ctx, [[x + 16, y + 16], [lerp(x + 16, x + cw - 24, k), lerp(y + 16, y + cw - 24, k)]], { lw: 8, color: RED, seed: 230 + d }); G.line(ctx, [[x + cw - 24, y + 16], [lerp(x + cw - 24, x + 16, k), lerp(y + 16, y + cw - 24, k)]], { lw: 8, color: RED, seed: 260 + d }); }
    }
    K.endCard(ctx, t, s[6] + 0.1, 'COULD YOU DO', '30 DAYS?', 'Comment your number!');
  }

  Studio.film({
    draw(ctx, t) {
      const i = S.secAt(t);
      if (i === 0) { if (t < S.title) hookScene(ctx, t); else titleScene(ctx, t); }
      else if (i <= 4) roomScene(ctx, t, i);
      else if (i === 5) floodScene(ctx, t);
      else endScene(ctx, t);
      K.flash(ctx, t, [S.title, ...s.slice(1)]);
      Subs.draw(ctx, t, S.subtitles, { style: 'box', size: 50, maxW: 840 });
    },
    post: { paper: 0.35, vignette: 0.3, grain: 0.05 },
  });
})();
