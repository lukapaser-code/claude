// THE FILM: "What if you didn't sleep for 7 days?" Every frame is a pure function of t.
(function () {
  const U = globalThis.U, G = globalThis.G, S = globalThis.SCORE, Studio = globalThis.Studio, Subs = globalThis.Subs, Data = globalThis.Data;
  const { BEAT, BAR, ev, clock, T, dayBar } = S;
  const { clamp, lerp, ease, pulse } = U;
  // vertical (9:16) cut: the world is still drawn on the 1920x1080 stage, a camera frames it for the tall screen
  const W = 1920, H = 1080; // the world
  const SW = G.W, SH = G.H, SAFE = G.SAFE; // the screen
  const cam = (ctx, cx, cy, k) => { ctx.translate(SW / 2, SH / 2); ctx.scale(k, k); ctx.translate(-cx, -cy); };
  const CLK = [1000, 300];
  const FLOOR = 800;
  const KX = 760, KY = 905, KS = 1.28; // the kid's spot in the room
  const RED = '#D8343A', RED_D = '#A8232A', INK = '#16131A';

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

  // ============ THE ROOM ============
  function sky(u) { // u: 0 morning .. 1 night (one day per section)
    const stops = [[0, '#8CC8F0'], [0.45, '#A9D6F2'], [0.62, '#F29E5C'], [0.78, '#5B4A8A'], [1, '#1B2147']];
    for (let i = 1; i < stops.length; i++) if (u <= stops[i][0]) return mix(stops[i - 1][1], stops[i][1], (u - stops[i - 1][0]) / (stops[i][0] - stops[i - 1][0]));
    return stops[stops.length - 1][1];
  }

  function room(ctx, t, f, opt = {}) {
    const d = S.dayAt(t);
    const u = opt.night ? 1 : d ? clamp((t - ev.day[d]) / (3 * BAR)) : 1;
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
    // wall clock: the hour hand races (a whole day per section), the second hand jumps on every beat
    clockFace(ctx, CLK[0], CLK[1], 82, t, u);
  }

  function clockFace(ctx, cx, cy, r, t, u) {
    G.ellipse(ctx, cx, cy, r, r, { fill: '#FBF6EA', seed: 400, lw: 6 });
    for (let k = 0; k < 12; k++) { const a = (k / 12) * Math.PI * 2; G.line(ctx, [[cx + Math.cos(a) * r * 0.78, cy + Math.sin(a) * r * 0.78], [cx + Math.cos(a) * r * 0.9, cy + Math.sin(a) * r * 0.9]], { lw: 4, seed: 401 + k }); }
    const ticks = S.ticks.filter((x) => x <= t).length;
    const last = lastBefore(S.ticks, t);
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

  // ============ SCENES ============
  const HEAD = (s = KS) => [KX, KY - 430 * s]; // head centre in the room

  function dayStamp(ctx, t, d) {
    const a = t - ev.day[d];
    if (a < 0) return;
    const k = a < 0.14 ? lerp(1.9, 1, ease.outCubic(a / 0.14)) : 1 + 0.05 * U.springKick(t, ev.day[d] + 0.14, 5, 8);
    ctx.save();
    ctx.translate(SAFE.x + 40, SAFE.y + 170); ctx.scale(k, k); ctx.rotate(-0.04);
    G.text(ctx, 'DAY ' + d, 0, 0, { size: 150, fam: 'Bungee', color: d >= 4 ? '#FFDE59' : '#FFFFFF', stroke: INK, strokeW: 16 });
    ctx.restore();
    const a2 = clamp((a - 0.3) / 0.3);
    if (a2 > 0) G.text(ctx, d * 24 + ' HOURS AWAKE', SAFE.x + 48, SAFE.y + 245, { size: 50, fam: 'Inter', weight: 800, color: '#FFFFFF', stroke: INK, strokeW: 10, alpha: a2, boil: 0 });
  }

  function dayScene(ctx, t) {
    const d = S.dayAt(t);
    const t0 = ev.day[d], a = t - t0;
    const f = (d - 1) / 6;
    const o = { x: KX, y: KY, s: KS, seed: 1, bags: 0.15 + f * 0.85, veins: clamp((d - 3) / 4), lid: 0.18 + f * 0.25, look: 0.15, mouth: 'none' };
    // day 7: the world tilts and doubles
    const tilt = d === 7 ? Math.sin(t * 0.9) * 0.035 + 0.01 * U.noise1(t * 3, 4) : d === 6 ? Math.sin(t * 0.7) * 0.012 : 0;
    ctx.save();
    ctx.translate(SW / 2, SH / 2); ctx.rotate(tilt); ctx.scale(1 + Math.abs(tilt) * 1.5, 1 + Math.abs(tilt) * 1.5); ctx.translate(-SW / 2, -SH / 2);
    cam(ctx, 800, 481, 1.5);
    room(ctx, t, f, { breathe: d >= 4 ? (d - 3) / 2 : 0 });

    if (d === 1) {
      o.mug = true; o.handR = [118, -250 + 30 * Math.max(0, Math.sin((a / BEAT) * Math.PI / 2))];
      const yawnT = T(dayBar(1) + 1, 2), y = clamp(1 - Math.abs(t - yawnT - 0.6) / 0.8);
      if (y > 0) { o.mouth = 'yawn'; o.yawn = 0.4 + y; o.lid = 0.18 + y * 0.6; o.handL = [lerp(-100, -40, y), lerp(-165, -360, y)]; }
    }
    if (d === 2) {
      // microsleeps: eyes sink, head nods... SNAP
      o.lid = 0.35; o.mouth = 'none';
      for (const sn of S.snaps) {
        const k = (t - (sn - 1.1)) / 1.1;
        if (k > 0 && k < 1) { o.lid = lerp(0.35, 0.97, ease.inQuad(k)); o.headDrop = 26 * ease.inQuad(k); o.headRot = 0.12 * ease.inQuad(k); }
        if (t >= sn && t < sn + 0.35) { o.lid = 0; o.pupil = 0.65; o.mouth = 'o'; o.headDrop = -14 * (1 - (t - sn) / 0.35); }
      }
    }
    if (d === 3) {
      o.mouth = 'frown'; o.lookY = -0.6; o.look = 0;
    }
    if (d === 4) {
      o.lid = 0; o.pupil = 0.6; o.mouth = 'o'; o.jitter = 0.3;
      const last = lastBefore(S.shadows, t, (x) => x.t);
      if (last) o.look = last.x < 0.4 ? -1 : 1;
      for (let i = 0; i < S.shadows.length; i++) {
        const sp = S.shadows[i], k = clamp((t - sp.t) / 0.5);
        if (k <= 0) continue;
        const hb = lastBefore(S.hearts, t);
        const throb = hb ? 1 + 0.04 * pulse(t, hb, 9) : 1;
        shadowPerson(ctx, 440 + sp.x * 720, FLOOR + 40, sp.s * throb, 0.5 * ease.outCubic(k), t, i);
      }
    }
    if (d === 5) {
      o.mouth = 'wavy'; o.lookY = -0.8; o.look = Math.sin(t * 2) * 0.8; o.headRot = Math.sin(t * 1.5) * 0.06;
    }
    if (d === 6) {
      o.mouth = 'wavy'; o.handShake = 9; o.shake = 3; o.handL = [-70, -250]; o.handR = [70, -250]; o.lookY = 0.6;
      for (let i = 0; i < 9; i++) {
        const gx = 480 + U.hash(i, 21) * 640 + Math.sin(t * 0.9 + i) * 40, gy = -60 + U.hash(i, 22) * 700 + Math.cos(t * 1.1 + i * 2) * 30;
        const k = clamp((t - t0 - 0.6 - i * 0.25) / 0.4);
        if (k > 0 && Math.abs(gx - KX) > 150 && Math.hypot(gx - CLK[0], gy - CLK[1]) > 140) germ(ctx, gx, gy, 32 * ease.outBack(k, 2), t, i);
      }
    }
    if (d === 7) {
      o.lid = 0.45; o.pupil = 0.55; o.jitter = 0.8; o.shake = 5; o.mouth = 'wavy'; o.headRot = Math.sin(t * 1.7) * 0.08;
      // double vision
      ctx.save(); ctx.globalAlpha = 0.28; kid(ctx, { ...o, x: o.x + 28 + 14 * Math.sin(t * 2.2), shadow: false }); ctx.restore();
    }
    kid(ctx, o);
    // day 3: a little rain cloud that rains a note on every drop
    if (d === 3) {
      const [hx, hy] = HEAD();
      const cy = hy - 200 + Math.sin(t * 2) * 8; const cxo = 150;
      const k = ease.outBack(clamp((t - t0 - 0.2) / 0.4), 2);
      for (const dr of S.drops) {
        const da = t - dr.t; if (da < 0 || da > 0.55) continue;
        const yy = lerp(cy + 40, hy - 120, da / 0.5);
        ctx.fillStyle = '#6FB4F0'; ctx.beginPath(); ctx.ellipse(hx + cxo + dr.x * 0.6, yy, 7, 12, 0, 0, 7); ctx.fill();
      }
      if (k > 0) { ctx.save(); ctx.translate(hx + cxo, cy); ctx.scale(k * 0.72, k * 0.72); cloud(ctx, 0, 0, 500); ctx.restore(); }
    }
    // day 5: question marks pop around the head
    if (d === 5) {
      const [hx, hy] = HEAD();
      for (const q of S.questions) {
        const qa = t - q.t; if (qa < 0) continue;
        const k = ease.outBack(clamp(qa / 0.22), 3) * (1 - clamp((qa - 2.2) / 0.4));
        if (k <= 0) continue;
        ctx.save(); ctx.translate(hx + (q.x < 0 ? -200 : 200) + q.x * 0.12, hy + 60 + q.y * 0.35 - qa * 12); ctx.rotate(q.rot); ctx.scale(k, k);
        G.text(ctx, '?', 0, 0, { size: 96, fam: 'Bungee', align: 'center', color: '#FFDE59', stroke: INK, strokeW: 12 });
        ctx.restore();
      }
    }
    ctx.restore();
    // darkness grows with the days; day 4 is the darkest room; day 7 pulses red on every heartbeat
    const dark = d === 4 ? 0.42 : f * 0.28;
    if (dark > 0) { ctx.fillStyle = `rgba(16,10,30,${dark})`; ctx.fillRect(0, 0, SW, SH); }
    if (d === 7 || d === 4) {
      const hb = lastBefore(S.hearts, t);
      const p = hb ? pulse(t, hb, 6) : 0;
      const g = ctx.createRadialGradient(SW / 2, SH / 2, SH * 0.25, SW / 2, SH / 2, SH * 0.62);
      g.addColorStop(0, 'rgba(160,0,20,0)'); g.addColorStop(1, `rgba(160,0,20,${(d === 7 ? 0.35 : 0.18) + 0.3 * p})`);
      ctx.fillStyle = g; ctx.fillRect(0, 0, SW, SH);
    }
    dayStamp(ctx, t, d);
  }

  function hookScene(ctx, t) {
    // night, close on the kid's eyes, the shadows creep in on the heartbeats
    const z = lerp(1.9, 2.25, ease.inOutQuad(clamp(t / ev.title)));
    const [hx, hy] = HEAD();
    ctx.save();
    ctx.translate(SW / 2, SH * 0.42); ctx.scale(z * 1.1, z * 1.1); ctx.translate(-hx, -hy);
    room(ctx, t, 0.6, { night: true, breathe: 0.8 });
    const shadowsIn = [{ x: KX - 210, k: 0 }, { x: KX + 215, k: 1 }];
    shadowsIn.forEach((sp, i) => {
      const hb = S.hearts.filter((h) => h <= t).length;
      const a = clamp((hb - 1 - i) / 2) * 0.6;
      if (a > 0) shadowPerson(ctx, sp.x, FLOOR + 40, 1.05, a, t, i + 5);
    });
    kid(ctx, { x: KX, y: KY, s: KS, lid: 0, pupil: 0.55, jitter: 0.5, look: Math.sin(t * 1.6), bags: 0.8, veins: 0.6, mouth: 'o' });
    ctx.restore();
    ctx.fillStyle = 'rgba(10,6,24,0.45)'; ctx.fillRect(0, 0, SW, SH);
    const hb = lastBefore(S.hearts, t);
    const p = hb ? pulse(t, hb, 6) : 0;
    const g = ctx.createRadialGradient(SW / 2, SH * 0.42, SH * 0.2, SW / 2, SH * 0.42, SH * 0.6);
    g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(90,0,20,${0.45 + 0.3 * p})`);
    ctx.fillStyle = g; ctx.fillRect(0, 0, SW, SH);
  }

  function titleScene(ctx, t) {
    const g = ctx.createLinearGradient(0, 0, 0, SH); g.addColorStop(0, '#1B2147'); g.addColorStop(1, '#3B2D63');
    ctx.fillStyle = g; ctx.fillRect(0, 0, SW, SH);
    for (let k = 0; k < 50; k++) G.star(ctx, U.hash(k, 5) * SW, U.hash(k, 6) * SH * 0.85, 4 + U.hash(k, 7) * 6, { fill: '#FFF3C4', rot: t + k });
    G.ellipse(ctx, 820, 330, 60, 60, { fill: '#F6F0D8', seed: 700 });
    const cx = SAFE.x + SAFE.w / 2;
    const lines = [
      { t: ev.title, text: 'WHAT IF', size: 96, y: 560, color: '#FFDE59' },
      { t: T(2, 2), text: 'YOU DIDN\'T', size: 130, y: 720, color: '#FFFFFF' },
      { t: T(2, 2), text: 'SLEEP', size: 150, y: 880, color: '#FFFFFF' },
      { t: T(3, 0), text: 'FOR 7 DAYS?', size: 116, y: 1040, color: '#FF5A5F' },
    ];
    for (const l of lines) {
      const a = t - l.t; if (a < 0) continue;
      const k = a < 0.14 ? lerp(1.7, 1, ease.outCubic(a / 0.14)) : 1;
      ctx.save(); ctx.translate(cx, l.y); ctx.scale(k, k);
      G.text(ctx, l.text, 0, 0, { size: l.size, fam: 'Bungee', align: 'center', color: l.color, stroke: INK, strokeW: l.size * 0.12 });
      ctx.restore();
    }
    kid(ctx, { x: 700, y: 1560, s: 0.62, lid: 0.5, bags: 0.3, mug: true, handR: [118, -250], look: -0.6, lookY: -0.8, mouth: 'none', seed: 3 });
  }

  function recordScene(ctx, t) {
    const a = t - ev.record;
    ctx.fillStyle = '#20264E'; ctx.fillRect(0, 0, SW, SH);
    const cx = SAFE.x + SAFE.w / 2, cy = 640;
    G.rays(ctx, cx, cy, { n: 18, r0: 120, r1: 1400, color: 'rgba(255,222,89,0.10)', lw: 60, spin: t * 0.15 });
    const k = ease.outBack(clamp(a / 0.35), 1.6) * 0.8;
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k); ctx.rotate(-0.02);
    G.tornPaper(ctx, -520, -300, 1040, 560, { fill: '#F6F0E2', seed: 801 });
    G.text(ctx, 'WORLD RECORD', 0, -180, { size: 74, fam: 'Bungee', align: 'center', color: '#D8343A' });
    Data.counter(ctx, { x: 0, y: 40, from: 0, to: S.counter.to, t, t0: S.counter.t0, t1: S.counter.t1, e: (x) => Math.pow(x, 1 / 0.6), size: 190, color: INK, fam: 'Bungee', weight: 400, suffix: '' });
    G.text(ctx, 'HOURS AWAKE  (≈ 11 DAYS)', 0, 120, { size: 50, fam: 'Inter', weight: 800, align: 'center', color: '#3A3340', boil: 0 });
    G.text(ctx, 'Randy Gardner, 1964', 0, 196, { size: 54, fam: 'Caveat', align: 'center', color: '#5A4E60' });
    ctx.restore();
    kid(ctx, { x: cx, y: 1290, s: 0.72, lid: 0.72, bags: 1, veins: 0.8, headRot: Math.sin(t * 1.2) * 0.12, rot: Math.sin(t * 1.2) * 0.04, mouth: 'wavy', seed: 4 });
  }

  function sleepScene(ctx, t) {
    ctx.fillStyle = '#1B2147'; ctx.fillRect(0, 0, SW, SH);
    ctx.save();
    cam(ctx, 860, 520, 1.2);
    G.rrect(ctx, 1160, 90, 620, 470, 12, { fill: '#2B3466', seed: 900 });
    for (let k = 0; k < 14; k++) G.star(ctx, 1190 + U.hash(k, 8) * 560, 120 + U.hash(k, 9) * 380, 6 + U.hash(k, 10) * 6, { fill: '#FFF3C4', rot: t * 0.5 + k });
    G.ellipse(ctx, 1300, 200, 56, 56, { fill: '#F6F0D8', seed: 901 });
    ctx.fillStyle = '#2A2348'; ctx.fillRect(-900, 760, W + 1800, 1400);
    const bounce = 14 * U.springKick(t, ev.collapse, 3, 6);
    const by = 640 + bounce;
    G.rrect(ctx, 380, by + 40, 1160, 220, 26, { fill: '#7A5038', seed: 910 });
    G.rrect(ctx, 330, by - 160, 70, 440, 16, { fill: '#7A5038', seed: 911 });
    G.ellipse(ctx, 610, by - 20, 170, 66, { fill: '#F6F0E2', seed: 912, hatch: { color: 'rgba(0,0,0,0.07)', gap: 10 } });
    const br = 1 + 0.025 * Math.sin(t * 2.2);
    ctx.save(); ctx.translate(620, by - 70); ctx.rotate(-0.25); ctx.scale(0.95, 0.95);
    G.ellipse(ctx, 0, 0, 112, 108, { fill: INK, seed: 913, stroke: '#000' });
    face(ctx, { sleep: true }, 5);
    ctx.restore();
    G.rrect(ctx, 700, by - 40 - 20 * br, 760, 150 + 20 * br, 60, { fill: '#5B8FB9', seed: 914, hatch: { color: 'rgba(0,0,0,0.12)', gap: 11 } });
    G.rrect(ctx, 690, by - 46 - 20 * br, 120, 70, 30, { fill: RED, seed: 915 });
    const zs = []; clock.eachStep(27, 30, 4, (tt, b, s) => { if (s % 2 === 0 && tt > ev.collapse + 0.3) zs.push(tt); });
    zs.forEach((z, i) => {
      const za = t - z; if (za < 0 || za > 2.6 || t > T(28, 2) - 0.3) return;
      G.text(ctx, 'Z', 720 + za * 60 + (i % 2) * 20, 520 - za * 90, { size: 44 + za * 22, fam: 'Bungee', color: '#BFD8FF', alpha: 1 - za / 2.6 });
    });
    ctx.restore();
    const cx = SAFE.x + SAFE.w / 2;
    const l1 = clamp((t - T(27, 2)) / 0.3), l2 = clamp((t - T(28, 0)) / 0.3), l3 = clamp((t - T(28, 2)) / 0.3);
    if (l1 > 0) { const k = lerp(1.4, 1, ease.outCubic(l1)); ctx.save(); ctx.translate(cx, SAFE.y + 150); ctx.scale(k, k); G.text(ctx, 'HOW LONG COULD', 0, 0, { size: 78, fam: 'Bungee', align: 'center', color: '#FFFFFF', stroke: INK, strokeW: 10, alpha: l1 }); G.text(ctx, 'YOU LAST?', 0, 120, { size: 112, fam: 'Bungee', align: 'center', color: '#FFDE59', stroke: INK, strokeW: 13, alpha: l1 }); ctx.restore(); }
    if (l2 > 0) G.text(ctx, 'Tell me in the comments!', cx, SAFE.y + 360, { size: 52, fam: 'Inter', weight: 800, align: 'center', color: '#FFFFFF', alpha: l2, boil: 0 });
    if (l3 > 0) {
      const k = ease.outBack(l3, 2.5);
      ctx.save(); ctx.translate(cx, SAFE.y + 500); ctx.scale(k, k);
      ctx.fillStyle = '#E62117'; ctx.beginPath(); ctx.roundRect(-250, -52, 500, 104, 52); ctx.fill();
      G.text(ctx, 'SUBSCRIBE', 0, 20, { size: 56, fam: 'Inter', weight: 800, align: 'center', color: '#FFFFFF', boil: 0 });
      ctx.restore();
      G.text(ctx, 'for more WHAT IF?', cx, SAFE.y + 610, { size: 46, fam: 'Inter', weight: 800, align: 'center', color: '#FFDE59', alpha: l3, boil: 0 });
    }
  }

  Studio.film({
    draw(ctx, t) {
      if (t < ev.title) hookScene(ctx, t);
      else if (t < ev.day[1]) titleScene(ctx, t);
      else if (t < ev.record) dayScene(ctx, t);
      else if (t < ev.collapse) recordScene(ctx, t);
      else sleepScene(ctx, t);
      // a quick white flash on every hit (title, each DAY, the collapse)
      const hits = [ev.title, ...ev.day.slice(1), ev.collapse];
      const h = lastBefore(hits, t);
      if (h !== null) { const fl = 0.45 * Math.exp(-(t - h) * 22); if (fl > 0.01) { ctx.fillStyle = `rgba(255,252,240,${fl})`; ctx.fillRect(0, 0, SW, SH); } }
      Subs.draw(ctx, t, S.subtitles, { style: 'box', size: 50, maxW: 840 });
    },
    post: { paper: 0.35, vignette: 0.3, grain: 0.05 },
  });
})();
