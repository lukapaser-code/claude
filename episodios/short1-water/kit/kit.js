// KIT: the channel's shared drawing library (browser). The kid, his room, stamps, end card, camera.
// Copied into each episode by canal/tools/new-episode.sh: edit canal/kit/kit.js, then run sync-kit.sh.
(function () {
  const U = globalThis.U, G = globalThis.G;
  const { clamp, lerp, ease, pulse } = U;
  const W = 1920, H = 1080; // the world stage
  const SW = G.W, SH = G.H, SAFE = G.SAFE; // the screen
  const cam = (ctx, cx, cy, k) => { ctx.translate(SW / 2, SH / 2); ctx.scale(k, k); ctx.translate(-cx, -cy); };
  const FLOOR = 800;
  const KX = 760, KY = 905, KS = 1.28;
  const RED = '#D8343A', RED_D = '#A8232A', INK = '#16131A', YEL = '#FFDE59';
  const mix = (a, b, k) => {
    const p = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
    const A = p(a), B = p(b);
    return '#' + A.map((v, i) => Math.round(lerp(v, B[i], clamp(k))).toString(16).padStart(2, '0')).join('');
  };
  const lastBefore = (list, t, get = (x) => x) => { let r = null; for (const x of list) if (get(x) <= t) r = x; return r; };
  // ============ THE KID (original recurring character) ============
  // origin at the feet; local units at s = 1: head centre at y = -430, r = 110
  function kid(ctx, o) {
    const s = o.s || 1;
    const sh = o.shake || 0, t = G.t || 0;
    ctx.save();
    ctx.translate(o.x + U.noise1(t * 23, 3) * sh, o.y);
    if (o.shadow !== false) { ctx.fillStyle = 'rgba(0,0,0,0.22)'; ctx.beginPath(); ctx.ellipse(0, 0, 120 * s, 18 * s, 0, 0, Math.PI * 2); ctx.fill(); }
    ctx.scale(s, s);
    ctx.rotate(o.rot || 0);
    const seed = o.seed || 1;
    // legs + shoes
    G.limb(ctx, [[-32, -130], [-34, -70], [-38, -10]], { color: INK, lw: 20, seed: seed + 1 });
    G.limb(ctx, [[32, -130], [34, -70], [38, -10]], { color: INK, lw: 20, seed: seed + 2 });
    G.ellipse(ctx, -46, -8, 30, 13, { fill: '#EDE6DA', seed: seed + 3 });
    G.ellipse(ctx, 46, -8, 30, 13, { fill: '#EDE6DA', seed: seed + 4 });
    // arms (behind the body): shoulder -> elbow -> hand
    const hand = (side, tgt) => {
      const sx = side * 72, sy = -300;
      const hx = tgt[0] + U.noise1(t * 31, side + 7) * (o.handShake || 0), hy = tgt[1] + U.noise1(t * 29, side + 9) * (o.handShake || 0);
      const mx = (sx + hx) / 2 + side * 26, my = (sy + hy) / 2 + 10;
      G.limb(ctx, [[sx, sy], [mx, my], [hx, hy]], { color: RED, lw: 34, seed: seed + 10 + side });
      G.ellipse(ctx, hx, hy, 17, 17, { fill: INK, seed: seed + 12 + side });
      return [hx, hy];
    };
    const hl = hand(-1, o.handL || [-100, -165]);
    const hr = hand(1, o.handR || [100, -165]);
    // hoodie body
    G.rrect(ctx, -88, -335, 176, 222, 46, { fill: RED, seed: seed + 20, hatch: { color: 'rgba(0,0,0,0.13)', gap: 10 } });
    G.line(ctx, [[-50, -175], [-40, -150], [40, -150], [50, -175]], { color: RED_D, lw: 5, seed: seed + 21 }); // pocket
    G.line(ctx, [[-20, -318], [-23, -262]], { color: '#F3EBDD', lw: 5, seed: seed + 22 });
    G.line(ctx, [[20, -318], [23, -262]], { color: '#F3EBDD', lw: 5, seed: seed + 23 });
    // the hood, bunched behind the neck
    G.ellipse(ctx, 0, -334, 104, 34, { fill: RED_D, seed: seed + 24 });
    // head
    ctx.save();
    ctx.translate(0, -430 + (o.headDrop || 0));
    ctx.rotate(o.headRot || 0);
    G.ellipse(ctx, 0, 0, 112, 108, { fill: INK, seed: seed + 30, stroke: '#000' });
    face(ctx, o, seed);
    ctx.restore();
    if (o.mug) mug(ctx, hr[0], hr[1], t, seed);
    ctx.restore();
  }

  function face(ctx, o, seed) {
    const lid = clamp(o.lid || 0), look = o.look || 0, lookY = o.lookY || 0, ps = o.pupil || 1;
    const t = G.t || 0;
    if (o.sleep) { // closed eyes: two soft arcs
      for (const sx of [-40, 40]) G.line(ctx, [[sx - 22, -6], [sx - 8, 4], [sx + 8, 4], [sx + 22, -6]], { color: '#F3EBDD', lw: 6, seed: seed + 40 + sx });
      return;
    }
    for (const side of [-1, 1]) {
      const ex = side * 40, ey = -10, rx = 30, ry = 39;
      // bags under the eyes
      if (o.bags > 0.02) G.line(ctx, [[ex - 26, ey + ry + 6], [ex - 8, ey + ry + 15], [ex + 10, ey + ry + 15], [ex + 26, ey + ry + 6]], { color: '#8C6FB8', lw: 7, alpha: clamp(o.bags), seed: seed + 45 + side });
      G.ellipse(ctx, ex, ey, rx, ry, { fill: '#FBF7EE', seed: seed + 50 + side, stroke: '#000', lw: 3 });
      // red veins in the whites
      if (o.veins > 0.02) {
        ctx.save(); ctx.globalAlpha *= clamp(o.veins);
        for (let k = 0; k < 4; k++) {
          const a = (k / 4) * Math.PI * 2 + side, x0 = ex + Math.cos(a) * rx * 0.95, y0 = ey + Math.sin(a) * ry * 0.95;
          G.line(ctx, [[x0, y0], [lerp(x0, ex, 0.35) + 4, lerp(y0, ey, 0.35) - 3], [lerp(x0, ex, 0.55), lerp(y0, ey, 0.55)]], { color: '#D2393F', lw: 2.2, seed: seed + 60 + k + side * 9, amp: 1.5 });
        }
        ctx.restore();
      }
      const jit = (o.jitter || 0) * U.noise1(t * 17, side + 3);
      const px = ex + clamp(look + jit, -1, 1) * 11, py = ey + clamp(lookY, -1, 1) * 14 + lid * 8;
      ctx.fillStyle = INK; ctx.beginPath(); ctx.arc(px, py, 14 * ps, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#FFF'; ctx.beginPath(); ctx.arc(px + 4 * ps, py - 5 * ps, 4 * ps, 0, Math.PI * 2); ctx.fill();
      // heavy eyelid
      if (lid > 0.01) {
        ctx.save();
        ctx.beginPath(); ctx.ellipse(ex, ey, rx + 3, ry + 3, 0, 0, Math.PI * 2); ctx.clip();
        ctx.fillStyle = INK; ctx.fillRect(ex - rx - 5, ey - ry - 5, 2 * rx + 10, (2 * ry + 10) * lid);
        ctx.restore();
        G.line(ctx, [[ex - rx + 2, ey - ry + (2 * ry) * lid], [ex + rx - 2, ey - ry + (2 * ry) * lid]], { color: '#4A4250', lw: 3, seed: seed + 70 + side });
      }
    }
    const MC = '#EDE4D6';
    if (o.mouth === 'yawn') G.ellipse(ctx, 0, 62, 20 * (o.yawn || 1), 26 * (o.yawn || 1), { fill: '#5B1D22', stroke: MC, lw: 4, seed: seed + 80 });
    else if (o.mouth === 'frown') G.line(ctx, [[-22, 70], [-8, 60], [8, 60], [22, 70]], { color: MC, lw: 5, seed: seed + 81 });
    else if (o.mouth === 'wavy') G.line(ctx, [[-24, 64], [-12, 58], [0, 66], [12, 58], [24, 64]], { color: MC, lw: 5, seed: seed + 82 });
    else if (o.mouth === 'o') G.ellipse(ctx, 0, 64, 10, 13, { fill: '#5B1D22', stroke: MC, lw: 4, seed: seed + 83 });
    else if (o.mouth === 'smile') G.line(ctx, [[-20, 56], [-8, 66], [8, 66], [20, 56]], { color: MC, lw: 5, seed: seed + 84 });
  }

  function mug(ctx, x, y, t, seed) {
    G.rrect(ctx, x - 26, y - 58, 52, 60, 8, { fill: '#F4EEE2', seed: seed + 90 });
    G.line(ctx, [[x + 26, y - 46], [x + 42, y - 40], [x + 42, y - 18], [x + 26, y - 12]], { lw: 6, seed: seed + 91 });
    for (let k = 0; k < 2; k++) {
      const ph = (t * 0.8 + k * 0.5) % 1;
      G.line(ctx, [[x - 8 + k * 14, y - 66 - ph * 40], [x - 2 + k * 14, y - 86 - ph * 40], [x - 10 + k * 14, y - 106 - ph * 40]], { color: 'rgba(255,255,255,0.7)', lw: 4, seed: seed + 92 + k, alpha: 1 - ph });
    }
  }

  function sky(u) { // u: 0 morning .. 1 night (one day per section)
    const stops = [[0, '#8CC8F0'], [0.45, '#A9D6F2'], [0.62, '#F29E5C'], [0.78, '#5B4A8A'], [1, '#1B2147']];
    for (let i = 1; i < stops.length; i++) if (u <= stops[i][0]) return mix(stops[i - 1][1], stops[i][1], (u - stops[i - 1][0]) / (stops[i][0] - stops[i - 1][0]));
    return stops[stops.length - 1][1];
  }

  // room(ctx, t, { u: 0 morning..1 night, f: 0 cosy..1 grim, breathe, night, ticks: [beat times], noBed, noClock })
  function room(ctx, t, opt = {}) {
    const u = opt.u ?? 0.2, f = opt.f || 0;
    const breathe = opt.breathe || 0;
    // wall
    const wall = mix(mix('#EAD7B5', '#A898B2', f), '#3A3450', opt.night ? 0.75 : 0);
    ctx.fillStyle = wall; ctx.fillRect(-900, -900, W + 1800, FLOOR + 900);
    // wallpaper stripes (they breathe on day 4+)
    for (let i = 0; i < 16; i++) {
      const x0 = 60 + i * 124, pts = [];
      for (let y = -900; y <= FLOOR; y += 40) pts.push([x0 + Math.sin(y * 0.012 + t * 2.4 + i) * breathe * 16, y]);
      G.line(ctx, pts, { color: 'rgba(80,50,60,0.10)', lw: 10, seed: 200 + i, amp: 1 });
    }
    // window with the sky of the day passing
    const wx = 1290, wy = 140, ww = 430, wh = 370;
    G.rrect(ctx, wx - 18, wy - 18, ww + 36, wh + 36, 10, { fill: '#F4EDE0', seed: 300 });
    ctx.fillStyle = sky(u); ctx.fillRect(wx, wy, ww, wh);
    ctx.save(); ctx.beginPath(); ctx.rect(wx, wy, ww, wh); ctx.clip();
    if (u < 0.7) { const sy = lerp(wy + 70, wy + wh + 60, ease.inQuad(clamp(u / 0.7))); G.ellipse(ctx, wx + ww * 0.7, sy, 42, 42, { fill: '#FFD45C', seed: 301, stroke: null }); }
    if (u > 0.72) {
      const a = clamp((u - 0.72) / 0.15);
      G.ellipse(ctx, wx + ww * 0.3, wy + 90, 34, 34, { fill: '#F6F0D8', seed: 302, stroke: null, alpha: a });
      for (let k = 0; k < 9; k++) G.star(ctx, wx + 30 + U.hash(k, 1) * (ww - 60), wy + 30 + U.hash(k, 2) * (wh - 80), 6 + U.hash(k, 3) * 5, { fill: '#FFF3C4', rot: k });
    }
    // city roofs
    G.poly(ctx, [[wx, wy + wh], [wx, wy + 300], [wx + 80, wy + 300], [wx + 80, wy + 250], [wx + 170, wy + 250], [wx + 170, wy + 290], [wx + 260, wy + 290], [wx + 260, wy + 230], [wx + 340, wy + 230], [wx + 340, wy + 280], [wx + ww, wy + 280], [wx + ww, wy + wh]], { fill: mix('#3D5A6E', '#141A30', u), seed: 303, stroke: null });
    ctx.restore();
    G.line(ctx, [[wx + ww / 2, wy], [wx + ww / 2, wy + wh]], { lw: 10, color: '#F4EDE0', seed: 304 });
    G.line(ctx, [[wx, wy + wh / 2], [wx + ww, wy + wh / 2]], { lw: 10, color: '#F4EDE0', seed: 305 });
    G.rrect(ctx, wx - 18, wy - 18, ww + 36, wh + 36, 10, { fill: null, seed: 300, lw: 5 });
    // poster
    G.rrect(ctx, 210, 400, 190, 250, 6, { fill: '#F2B84B', seed: 310, hatch: { color: 'rgba(0,0,0,0.1)', gap: 12 } });
    G.star(ctx, 305, 500, 52, { fill: '#E0703E', rot: 0.2 });
    G.text(ctx, 'DREAM', 305, 610, { size: 40, fam: 'Bungee', align: 'center', color: '#2A2320' });
    // floor
    ctx.fillStyle = mix('#B98A5C', '#6E5A62', f); ctx.fillRect(-900, FLOOR, W + 1800, 1400);
    for (let i = 0; i < 6; i++) G.line(ctx, [[0, FLOOR + 18 + i * 52], [W, FLOOR + 18 + i * 52]], { color: 'rgba(60,30,20,0.18)', lw: 4, seed: 320 + i });
    G.line(ctx, [[0, FLOOR], [W, FLOOR]], { lw: 6, seed: 330 });
    // bed
    G.rrect(ctx, 1240, 690, 600, 150, 18, { fill: '#5B8FB9', seed: 340, hatch: { color: 'rgba(0,0,0,0.12)', gap: 11 } });
    G.rrect(ctx, 1800, 560, 50, 330, 12, { fill: '#8A5A3C', seed: 341 });
    G.ellipse(ctx, 1700, 680, 100, 40, { fill: '#F6F0E2', seed: 342 });
    G.rrect(ctx, 1250, 830, 30, 70, 6, { fill: '#8A5A3C', seed: 343 });
    if (!opt.noClock) clockFace(ctx, 1000, 300, 82, t, u, opt.ticks || []);
  }

  function clockFace(ctx, cx, cy, r, t, u, ticksList) {
    G.ellipse(ctx, cx, cy, r, r, { fill: '#FBF6EA', seed: 400, lw: 6 });
    for (let k = 0; k < 12; k++) { const a = (k / 12) * Math.PI * 2; G.line(ctx, [[cx + Math.cos(a) * r * 0.78, cy + Math.sin(a) * r * 0.78], [cx + Math.cos(a) * r * 0.9, cy + Math.sin(a) * r * 0.9]], { lw: 4, seed: 401 + k }); }
    const ticks = ticksList.filter((x) => x <= t).length;
    const last = lastBefore(ticksList, t);
    const kick = last ? U.springKick(t, last, 9, 14) * 0.06 : 0;
    const sa = ((ticks % 12) / 12) * Math.PI * 2 - Math.PI / 2 + kick;
    const ha = (u * 2) * Math.PI * 2 - Math.PI / 2;
    G.line(ctx, [[cx, cy], [cx + Math.cos(ha) * r * 0.45, cy + Math.sin(ha) * r * 0.45]], { lw: 9, seed: 420 });
    G.line(ctx, [[cx, cy], [cx + Math.cos(ha * 12) * r * 0.66, cy + Math.sin(ha * 12) * r * 0.66]], { lw: 6, seed: 421 });
    G.line(ctx, [[cx, cy], [cx + Math.cos(sa) * r * 0.8, cy + Math.sin(sa) * r * 0.8]], { lw: 3, color: '#D8343A', seed: 422 });
    ctx.fillStyle = INK; ctx.beginPath(); ctx.arc(cx, cy, 7, 0, Math.PI * 2); ctx.fill();
  }

  // ============ PROPS AND FX ============
  function shadowPerson(ctx, x, y, s, a, t, i) {
    ctx.save(); ctx.globalAlpha *= a;
    ctx.translate(x, y); ctx.scale(s, s);
    const sway = Math.sin(t * 1.3 + i) * 8;
    ctx.fillStyle = 'rgba(20,14,30,0.85)';
    ctx.beginPath();
    ctx.moveTo(-70, 0); ctx.quadraticCurveTo(-90 + sway, -260, -55 + sway, -430); ctx.quadraticCurveTo(0 + sway, -470, 55 + sway, -430);
    ctx.quadraticCurveTo(90 + sway, -260, 70, 0); ctx.closePath(); ctx.fill();
    ctx.beginPath(); ctx.arc(sway, -520, 62, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  }

  function cloud(ctx, x, y, seed) {
    G.shape(ctx, (() => { const p = []; for (let k = 0; k <= 40; k++) { const a = (k / 40) * Math.PI * 2; const r = 1 + 0.16 * Math.sin(a * 5); p.push([x + Math.cos(a) * 130 * r, y + Math.sin(a) * 55 * r]); } return p; })(), { fill: '#7D8494', seed, hatch: { color: 'rgba(0,0,0,0.15)', gap: 9 } });
  }

  function germ(ctx, x, y, r, t, i) {
    const pts = []; for (let k = 0; k <= 24; k++) { const a = (k / 24) * Math.PI * 2; const rr = r * (1 + 0.15 * Math.sin(a * 6 + t * 4 + i)); pts.push([x + Math.cos(a) * rr, y + Math.sin(a) * rr]); }
    G.shape(ctx, pts, { fill: i % 2 ? '#7CC36A' : '#A4D65E', seed: 600 + i });
    for (const sx of [-0.3, 0.3]) { ctx.fillStyle = '#FFF'; ctx.beginPath(); ctx.arc(x + sx * r, y - r * 0.15, r * 0.22, 0, 7); ctx.fill(); ctx.fillStyle = INK; ctx.beginPath(); ctx.arc(x + sx * r + 2, y - r * 0.12, r * 0.1, 0, 7); ctx.fill(); }
    G.line(ctx, [[x - r * 0.3, y + r * 0.35], [x, y + r * 0.22], [x + r * 0.3, y + r * 0.35]], { lw: 3, seed: 640 + i });
  }


  // ============ SHARED OVERLAYS ============
  // the section stamp ("DAY 4", "WEEK 2"): slams in on its hit, with an optional sub-line
  function stamp(ctx, t, t0, text, sub, o = {}) {
    const a = t - t0;
    if (a < 0) return;
    const k = a < 0.14 ? lerp(1.9, 1, ease.outCubic(a / 0.14)) : 1 + 0.05 * U.springKick(t, t0 + 0.14, 5, 8);
    const size = o.size || (SW < SH ? 150 : 130);
    const x = o.x ?? SAFE.x + 40, y = o.y ?? SAFE.y + (SW < SH ? 170 : 130);
    ctx.save();
    ctx.translate(x, y); ctx.scale(k, k); ctx.rotate(-0.04);
    G.text(ctx, text, 0, 0, { size, fam: 'Bungee', color: o.color || '#FFFFFF', stroke: INK, strokeW: size * 0.1 });
    ctx.restore();
    const a2 = clamp((a - 0.3) / 0.3);
    if (sub && a2 > 0) G.text(ctx, sub, x + 8, y + size * 0.5, { size: size / 3, fam: 'Inter', weight: 800, color: o.subColor || '#FFFFFF', stroke: INK, strokeW: 10, alpha: a2, boil: 0 });
  }
  // a quick white flash on the hits
  function flash(ctx, t, hits, k = 0.45) {
    const h = lastBefore(hits, t);
    if (h !== null) { const fl = k * Math.exp(-(t - h) * 22); if (fl > 0.01) { ctx.fillStyle = `rgba(255,252,240,${fl})`; ctx.fillRect(0, 0, SW, SH); } }
  }
  // big stacked title lines that slam in one by one: [{ t, text, size, color }]
  function titleLines(ctx, t, lines, x, y0, gap = 1.15) {
    let y = y0;
    for (const l of lines) {
      y += l.size * gap;
      const a = t - l.t; if (a < 0) continue;
      const k = a < 0.14 ? lerp(1.7, 1, ease.outCubic(a / 0.14)) : 1;
      ctx.save(); ctx.translate(x, y); ctx.scale(k, k);
      G.text(ctx, l.text, 0, 0, { size: l.size, fam: 'Bungee', align: 'center', color: l.color || '#FFFFFF', stroke: INK, strokeW: l.size * 0.12 });
      ctx.restore();
    }
  }
  // the end card: question + call to action
  function endCard(ctx, t, t0, q1, q2, cta) {
    const cx = SAFE.x + SAFE.w / 2, top = SAFE.y + (SW < SH ? 150 : 90);
    const l1 = clamp((t - t0) / 0.3), l2 = clamp((t - t0 - 0.9) / 0.3), l3 = clamp((t - t0 - 1.8) / 0.3);
    const big = SW < SH ? 1 : 0.85;
    if (l1 > 0) { const k = lerp(1.4, 1, ease.outCubic(l1)); ctx.save(); ctx.translate(cx, top); ctx.scale(k * big, k * big); G.text(ctx, q1, 0, 0, { size: 78, fam: 'Bungee', align: 'center', color: '#FFFFFF', stroke: INK, strokeW: 10, alpha: l1 }); G.text(ctx, q2, 0, 120, { size: 104, fam: 'Bungee', align: 'center', color: YEL, stroke: INK, strokeW: 13, alpha: l1 }); ctx.restore(); }
    if (l2 > 0) G.text(ctx, cta, cx, top + 210 * big + 40, { size: 52, fam: 'Inter', weight: 800, align: 'center', color: '#FFFFFF', stroke: INK, strokeW: 8, alpha: l2, boil: 0 });
    if (l3 > 0) {
      const k = ease.outBack(l3, 2.5);
      ctx.save(); ctx.translate(cx, top + 350 * big + 40); ctx.scale(k * big, k * big);
      ctx.fillStyle = '#E62117'; ctx.beginPath(); ctx.roundRect(-250, -52, 500, 104, 52); ctx.fill();
      G.text(ctx, 'SUBSCRIBE', 0, 20, { size: 56, fam: 'Inter', weight: 800, align: 'center', color: '#FFFFFF', boil: 0 });
      ctx.restore();
    }
  }
  // speech/thought bubble
  function bubble(ctx, x, y, w, h, o = {}) {
    G.rrect(ctx, x - w / 2, y - h / 2, w, h, Math.min(w, h) / 2.2, { fill: o.fill || '#FFFFFF', seed: o.seed || 950 });
    if (o.thought) for (let k = 0; k < 3; k++) G.ellipse(ctx, x + (o.tx || -w * 0.25) * (1 - k * 0.3) - k * 8, y + h / 2 + 22 + k * 30, 16 - k * 4, 16 - k * 4, { fill: o.fill || '#FFFFFF', seed: (o.seed || 950) + k + 1 });
  }
  // a night sky full of stars
  function stars(ctx, n, x, y, w, h, t, seed = 5) {
    for (let k = 0; k < n; k++) G.star(ctx, x + U.hash(k, seed) * w, y + U.hash(k, seed + 1) * h, 3 + U.hash(k, seed + 2) * 6, { fill: '#FFF3C4', rot: t * 0.3 + k });
  }
  const HEAD = (s = KS, x = KX, y = KY) => [x, y - 430 * s];

  globalThis.KIT = { W, H, SW, SH, SAFE, cam, FLOOR, KX, KY, KS, RED, RED_D, INK, YEL, mix, lastBefore, kid, face, mug, sky, room, clockFace, shadowPerson, cloud, germ, stamp, flash, titleLines, endCard, bubble, stars, HEAD };
})();
