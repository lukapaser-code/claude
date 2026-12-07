// BRAND PLATES: still images for the YouTube channel. Each plate is a time:
//   16:9  t=0.5 banner (rendered 2560x1440), t=1.5 long-video thumbnail (1280x720)
//   1:1   t=0.5 profile picture (800x800),    t=1.5 watermark (150x150, round)
(function () {
  const U = globalThis.U, G = globalThis.G, Studio = globalThis.Studio, K = globalThis.KIT;
  const { SW, SH, INK, YEL, RED, kid, room } = K;
  const NAME = 'WHAT IF KID';
  const TAG = 'Animated what-ifs · day by day · hour by hour';

  function bigFace(ctx, cx, cy, r, o = {}) {
    // the hood behind the head, then the head with the kid's face, scaled from his 112-unit head
    ctx.save(); ctx.translate(cx, cy); const k = r / 112; ctx.scale(k, k);
    G.rrect(ctx, -165, 95, 330, 260, 80, { fill: RED, seed: 11, hatch: { color: 'rgba(0,0,0,0.13)', gap: 10 } });
    G.ellipse(ctx, 0, 100, 120, 36, { fill: K.RED_D, seed: 12 });
    G.line(ctx, [[-28, 118], [-32, 190]], { color: '#F3EBDD', lw: 7, seed: 13 }); G.line(ctx, [[28, 118], [32, 190]], { color: '#F3EBDD', lw: 7, seed: 14 });
    G.ellipse(ctx, 0, 0, 112, 108, { fill: INK, seed: 15, stroke: '#000' });
    K.face(ctx, { look: o.look ?? 0.25, lookY: o.lookY ?? -0.25, pupil: 1.05, mouth: o.mouth || 'smile', lid: 0 }, 3);
    ctx.restore();
  }
  function qmark(ctx, x, y, size, rot, color = YEL) { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); G.text(ctx, '?', 0, 0, { size, fam: 'Bungee', align: 'center', color, stroke: INK, strokeW: size * 0.12 }); ctx.restore(); }

  function profile(ctx) {
    ctx.fillStyle = YEL; ctx.fillRect(0, 0, SW, SH);
    G.rays(ctx, SW / 2, SH / 2, { n: 16, r0: 100, r1: 900, color: 'rgba(255,255,255,0.35)', lw: 80, spin: 0.1 });
    bigFace(ctx, SW / 2, SH * 0.47, 300);
    qmark(ctx, SW * 0.8, SH * 0.25, 230, 0.25, '#FFFFFF');
  }
  function watermark(ctx) {
    ctx.fillStyle = RED; ctx.fillRect(0, 0, SW, SH);
    G.ellipse(ctx, SW / 2, SH * 0.5, 330, 320, { fill: INK, seed: 21, stroke: '#000' });
    ctx.save(); ctx.translate(SW / 2, SH * 0.5); ctx.scale(330 / 112, 330 / 112); K.face(ctx, { look: 0, lookY: 0, pupil: 1.1, mouth: 'smile' }, 4); ctx.restore();
  }
  function banner(ctx, t) {
    // the full width (seen on TVs): the channel's worlds side by side
    const g = ctx.createLinearGradient(0, 0, SW, 0); g.addColorStop(0, '#1B2147'); g.addColorStop(0.5, '#3B2D63'); g.addColorStop(1, '#1B2147');
    ctx.fillStyle = g; ctx.fillRect(0, 0, SW, SH);
    K.stars(ctx, 90, 0, 0, SW, SH, 0, 7);
    // left: the moon over the sea; right: a black hole
    G.ellipse(ctx, 170, 330, 80, 80, { fill: '#F6F0D8', seed: 31 });
    const hx = 1760, hy = 330;
    const glow = ctx.createRadialGradient(hx, hy, 60, hx, hy, 200); glow.addColorStop(0, 'rgba(255,150,60,0.6)'); glow.addColorStop(1, 'rgba(255,90,30,0)'); ctx.fillStyle = glow; ctx.fillRect(hx - 220, hy - 220, 440, 440);
    G.ellipse(ctx, hx, hy, 170, 36, { fill: null, color: '#FFC46B', lw: 12, seed: 32 });
    G.ellipse(ctx, hx, hy, 80, 80, { fill: '#000', seed: 33, stroke: '#FFB15C', lw: 5 });
    // floating props around the edges
    G.rrect(ctx, 1700, 720, 70, 130, 12, { fill: '#22222C', seed: 34 }); G.rrect(ctx, 1708, 730, 54, 110, 6, { fill: '#7FD1FF', seed: 35 });
    G.rrect(ctx, 150, 560, 90, 100, 12, { fill: '#F4EEE2', seed: 36 }); G.ellipse(ctx, 195, 564, 38, 9, { fill: '#6B4226', seed: 37 });
    qmark(ctx, 330, 230, 110, -0.25); qmark(ctx, 1570, 880, 90, 0.2, '#FFFFFF');
    // the safe area every device shows: 1160 x 317 at the centre (1546 x 423 on the 2560 canvas)
    const sx = (SW - 1160) / 2, sy = (SH - 317) / 2;
    kid(ctx, { x: sx + 170, y: sy + 330, s: 0.62, mouth: 'smile', look: 0.7, lookY: -0.2, handR: [120, -330], handL: [-110, -170], shadow: false, seed: 5 });
    G.text(ctx, NAME, sx + 340, sy + 175, { size: 150, fam: 'Bungee', color: YEL, stroke: INK, strokeW: 16 });
    G.text(ctx, TAG, sx + 346, sy + 255, { size: 40, fam: 'Inter', weight: 800, color: '#FFFFFF', boil: 0 });
    G.text(ctx, 'NEW VIDEOS EVERY WEEK', sx + 346, sy + 305, { size: 30, fam: 'Inter', weight: 800, color: '#FF8A8E', boil: 0 });
  }
  function thumbnail(ctx, t) {
    // long video: "What If You Didn't Sleep for 7 Days? (Hour by Hour)". 3 words max, never the title.
    room(ctx, 3, { u: 1, f: 0.7, night: true, breathe: 0.6 });
    ctx.fillStyle = 'rgba(10,6,24,0.45)'; ctx.fillRect(0, 0, SW, SH);
    K.shadowPerson(ctx, 330, 900, 1.3, 0.75, 0, 1); K.shadowPerson(ctx, 1080, 900, 1.15, 0.6, 0, 2);
    ctx.save(); ctx.translate(-160, 30);
    kid(ctx, { x: 760, y: 1250, s: 2.1, lid: 0, pupil: 0.45, bags: 1, veins: 1, mouth: 'o', look: 0.9, seed: 6 });
    ctx.restore();
    const g = ctx.createRadialGradient(SW / 2, SH / 2, SH * 0.3, SW / 2, SH / 2, SH * 0.9); g.addColorStop(0, 'rgba(160,0,20,0)'); g.addColorStop(1, 'rgba(160,0,20,0.3)'); ctx.fillStyle = g; ctx.fillRect(0, 0, SW, SH);
    ctx.save(); ctx.translate(1430, 380); ctx.rotate(-0.05);
    G.text(ctx, '168', 0, 0, { size: 300, fam: 'Bungee', align: 'center', color: YEL, stroke: INK, strokeW: 30 });
    G.text(ctx, 'HOURS', 0, 190, { size: 170, fam: 'Bungee', align: 'center', color: '#FFFFFF', stroke: INK, strokeW: 20 });
    ctx.restore();
  }

  Studio.film({
    draw(ctx, t) {
      const sq = SW === SH;
      if (sq) (t < 1 ? profile : watermark)(ctx, t);
      else (t < 1 ? banner : thumbnail)(ctx, t);
    },
    post: { paper: 0.2, vignette: 0, grain: 0.02 },
  });
})();
