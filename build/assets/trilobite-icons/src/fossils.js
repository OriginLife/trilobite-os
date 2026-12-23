__parts(); const { picture, front, places, GROUND } = (() => {
  // Paints a color that is computed for each point, as rows of gradients.
  const shade = (c, x, y, w, h, colorAt, samples = 12000) => {
    const step = Math.max(Math.sqrt(w * h / samples), 0.5), cols = Math.ceil(w / step) + 4, rows = Math.ceil(h / step) + 4;
    const left = x - 2 * step, top = y - 2 * step, hex = Array.from({ length: 256 }, (_, n) => (n + 256).toString(16).slice(1));
    const part = v => hex[v > 0 ? v < 1 ? v * 255 + 0.5 | 0 : 255 : 0];
    // A blur ignores the transform, so it needs the scale.
    const m = c.getTransform(), zoom = Math.hypot(m.c, m.d);
    c.layer({ filter: "blur(" + step * 0.45 * zoom + "px)" }, () => {
      for (let j = 0; j < rows; j++) {
        const row = [];
        for (let i = 0; i <= cols; i++) {
          const p = colorAt(left + i * step, top + (j + 0.5) * step);
          row.push("#" + part(p[0]) + part(p[1]) + part(p[2]));
        }
        // A gradient holds 64 stops.
        for (let from = 0; from < cols; from += 63) {
          const n = Math.min(63, cols - from), start = left + from * step, g = c.createLinearGradient(start, 0, start + n * step, 0);
          for (let i = 0; i <= n; i++) g.addColorStop(i / n, row[from + i]);
          c.fillStyle = g;
          c.fillRect(start, top + j * step, n * step + 1, step + 1);
        }
      }
    });
  };
  // For art that has no front or places of its own.
  const front = () => {}, places = () => [];
  const art = (() => {
// A road-cut through Earth's rock, to scale: 0 Ma is the soil line, 539 Ma the base of the Cambrian. One pale hollow holds today's fossil.
// No light: flat browns, one round dark line, three stepped rings, as in the wallpaper.
// Every line in the rock is a date: two dark horizons bound the creature's time, shells lie only between them, a core bar ties them to the words.
// Lettering: Rockwell, a slab as on a museum label; small words in Avenir Next, dark on pale rock, cream on deep rock.
// Details: true band heights; beds bend together and never cross; pleurae lap front over back; whorl teeth never touch;
// ammonite ribs fork outward; the first bird has clawed wings and a feathered bony tail; the next fossils wait in nodules below.
const GROUND = "#D8BD90";
const A = "#9B7149", B = "#8C6440", C = "#BB9062", D = "#4A3120", E = "#DABF92", R = "#6E4F30", PALE = "#EBDBB9", INK = "#3A2515", CREAM = "#FBF2DE";
const PER = [[2.58, R], [23, "#ECDDBF"], [66, "#E8D5B2"], [145, "#E0C9A1"], [201, "#D8BD90"], [252, "#D0B283"], [299, "#C8A877"], [359, "#BF9C6B"], [419, "#B38E5E"], [444, "#A6814F"], [485, "#8F6B42"], [539, "#7E5B38"]];
const TAU = Math.PI * 2, sin = Math.sin, cos = Math.cos;
const num = (v, f) => (Number.isFinite(+v) && v !== null && v !== "" ? +v : f);

// a smooth line through points [x,y,x,y...]
function sm(p, closed, path) {
  const n = p.length / 2, q = path || new Path2D(), g = (i) => { const k = closed ? (i + n) % n : Math.max(0, Math.min(n - 1, i)); return [p[k * 2], p[k * 2 + 1]]; };
  path ? q.lineTo(p[0], p[1]) : q.moveTo(p[0], p[1]);
  for (let i = 0; i < (closed ? n : n - 1); i++) {
  const a = g(i - 1), b = g(i), e = g(i + 1), f = g(i + 2);
  q.bezierCurveTo(b[0] + (e[0] - a[0]) / 6, b[1] + (e[1] - a[1]) / 6, e[0] - (f[0] - b[0]) / 6, e[1] - (f[1] - b[1]) / 6, e[0], e[1]);
  }
  if (closed) q.closePath();
  return q;
}
const svg = (s) => new Path2D(s);
function fs(c, p, fill, w, ink) {
  if (fill) { c.fillStyle = fill; c.fill(p); }
  if (w) { c.strokeStyle = ink || D; c.lineWidth = w; c.stroke(p); }
}
const both = (c, f) => { for (const s of [1, -1]) { c.save(); c.scale(s, 1); f(s); c.restore(); } };
const dot = (c, x, y, r, col) => { c.fillStyle = col; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); };
// a tapered limb along points, width from w0 to w1
function limb(p, w0, w1) {
  const n = p.length / 2, L = [], R = [];
  for (let i = 0; i < n; i++) {
  const a = Math.max(0, i - 1), b = Math.min(n - 1, i + 1), dx = p[b * 2] - p[a * 2], dy = p[b * 2 + 1] - p[a * 2 + 1], l = Math.hypot(dx, dy) || 1, w = (w0 + (w1 - w0) * i / (n - 1)) / 2;
  L.push(p[i * 2] - dy / l * w, p[i * 2 + 1] + dx / l * w); R.unshift(p[i * 2] + dy / l * w, p[i * 2 + 1] - dx / l * w);
  }
  const q = sm(L); sm(R, 0, q); q.closePath();
  return q;
}
// a pointed leaf (feather, spine) from x,y along angle a
function leaf(x, y, a, len, w, q) {
  q = q || new Path2D(); const X = cos(a), Y = sin(a), P = (u, v) => [x + X * u - Y * v, y + Y * u + X * v];
  q.moveTo(x, y); q.bezierCurveTo(...P(len * .3, -w), ...P(len * .85, -w * .9), ...P(len, 0)); q.bezierCurveTo(...P(len * .85, w * .9), ...P(len * .3, w), x, y); q.closePath();
  return q;
}

/* ---------- the twelve fossils: drawn about 0,0; w = weight of the dark line; fine = with inner detail ---------- */
const FOS = {
  trilobite: { bw: 82, bh: 104, rot: .1, f(c, w, fine) {
  fs(c, sm([-5, -45, -11, -52, -20, -54, -27, -50]), 0, w); fs(c, sm([5, -45, 11, -52, 20, -54, 27, -50]), 0, w);
  fs(c, svg("M-20 25C-19 38-9 47 0 50C9 47 19 38 20 25Z"), B, w * 1.2);
  both(c, () => { const q = new Path2D(); for (let i = 0; i < 5; i++) { q.moveTo(5.4 - i * .8, 30 + i * 3.2); q.quadraticCurveTo(11 - i * 1.3, 30.5 + i * 3.3, 16.2 - i * 2.4, 34 + i * 3); } if (fine) fs(c, q, 0, w * .8); });
  fs(c, svg("M-6.4 24C-6 34-3 41 0 44C3 41 6 34 6.4 24Z"), C, w);
  // thorax: 11 segments, each laid over the one behind it
  const N = 11, y0 = -14, st = 3.75;
  for (let i = N - 1; i >= 0; i--) {
  const t = i / (N - 1), y = y0 + i * st, hw = 30 - 11 * t * t - 1.5 * t, ax = 10.4 - 3.9 * t;
  both(c, () => {
  fs(c, svg(`M${ax - 1} ${y}C${hw * .6} ${y - 1} ${hw * .92} ${y + 1} ${hw + 3} ${y + 8.4}C${hw - 4} ${y + 6} ${hw * .6} ${y + 5} ${ax - 1} ${y + 5.4}Z`), i % 2 ? A : B, w * .9);
  if (fine) fs(c, svg(`M${ax + 3} ${y + 2.5}Q${hw * .62} ${y + 1.6} ${hw * .84} ${y + 3.9}`), 0, w * .55, R);
  });
  fs(c, svg(`M${-ax} ${y}Q0 ${y - 2.6} ${ax} ${y}L${ax - .4} ${y + 5}Q0 ${y + 2.4} ${-ax + .4} ${y + 5}Z`), C, w * .9);
  if (fine) fs(c, svg(`M${-ax * .42} ${y + 1}Q0 ${y - .2} ${ax * .42} ${y + 1}`), 0, w * .7, E);
  }
  // cephalon with long genal spines
  fs(c, svg("M0 -46C-23 -46-35 -33-37 -15C-38 -3-39 10-42 22C-35 14-30 2-29 -10Q0 -16 29 -10C30 2 35 14 42 22C39 10 38 -3 37 -15C35 -33 23 -46 0 -46Z"), A, w * 1.25);
  if (fine) fs(c, svg("M-34 -11C-32 -30-20 -42 0 -42C20 -42 32 -30 34 -11"), 0, w * .7, R);
  fs(c, svg("M-10 -13.4C-10 -20-9.4 -24-11.4 -30C-12.6 -37-6 -40 0 -40C6 -40 12.6 -37 11.4 -30C9.4 -24 10 -20 10 -13.4Q0 -15.6 -10 -13.4Z"), C, w);
  fs(c, svg("M-10 -17.4Q0 -19.8 10 -17.4"), 0, w * .9);
  both(c, () => {
  if (fine) fs(c, svg("M10.6 -30.5Q7 -30 5.2 -27.4M9.6 -25.6Q6.6 -25 5 -22.4"), 0, w * .85);
  // the palpebral lobe and the crescent eye with its calcite lenses
  fs(c, svg("M13 -30C17 -34 23 -32 25 -25.5C26 -22 25.4 -19.6 24.4 -18C20.6 -16.6 17 -17.6 15 -20C18 -23 17.6 -27 13 -30Z"), B, w * .9);
  fs(c, svg("M19.5 -31C24 -29 26.4 -23 24.4 -18C22.6 -21 21.4 -26 19.5 -31Z"), D, w * .5);
  if (fine) for (let i = 0; i < 5; i++) dot(c, 21.4 + 2.6 * sin(.35 + i * .42), -28.8 + i * 2.2, .72, PALE);
  });
  if (fine) fs(c, svg("M-4.6 -37Q0 -38.6 4.6 -37"), 0, w * .9, E);
  } },
  ammonite: { bw: 98, bh: 90, rot: 0, f(c, w, fine) {
  const b = Math.log(2.3) / TAU, end = .22, R = (t) => 53 * Math.exp(b * (t - end)), pt = (t, k) => { const r = R(t) * k; return [r * cos(t) - 4, r * sin(t) + 3]; };
  const turns = 3.1, k = 1 / 2.3, q = new Path2D();
  q.moveTo(...pt(end, 1)); for (let t = end; t > end - TAU; t -= .08) q.lineTo(...pt(t, 1));
  const a1 = pt(end, 1), a2 = pt(end, k); q.lineTo(...a2); q.quadraticCurveTo(...pt(end + .16, .78), ...a1); q.closePath();
  fs(c, q, A);
  const rib = new Path2D(), fk = new Path2D(), hi = new Path2D(), per = fine ? 27 : 14;
  for (let i = 0; i < per * turns; i++) {
  const t = end - .04 - i * TAU / per, W = TAU / per, s = (u, v) => pt(t + u * W, v);
  if (R(t) < 4) break;
  const lo = k * 1.02;
  hi.moveTo(...s(-.1, lo)); hi.quadraticCurveTo(...s(-.75, .72), ...s(.1, .985)); hi.lineTo(...s(-.42, .985)); hi.quadraticCurveTo(...s(-1.2, .72), ...s(-.5, lo)); hi.closePath();
  rib.moveTo(...s(0, lo)); rib.quadraticCurveTo(...s(-.7, .72), ...s(.18, .985));
  if (fine && R(t) > 17) { fk.moveTo(...s(-.42, .74)); fk.quadraticCurveTo(...s(-.7, .86), ...s(-.36, .985)); }
  }
  fs(c, hi, C); fs(c, rib, 0, w * .75); if (fine) fs(c, fk, 0, w * .6);
  const sp = new Path2D(); sp.moveTo(...a2); sp.quadraticCurveTo(...pt(end + .16, .78), ...a1); for (let t = end; t > end - TAU * turns; t -= .08) sp.lineTo(...pt(t, 1));
  fs(c, sp, 0, w * 1.2); dot(c, ...pt(end, 0), 2.2, D);
  } },
  helicoprion: { bw: 102, bh: 98, rot: 0, f(c, w, fine) {
  const g = 1.78, b = Math.log(g) / TAU, end = .5, R = (t) => 39 * Math.exp(b * (t - end)), pt = (t, m) => [R(t) * m * cos(t) - 2, R(t) * m * sin(t) + 2], turns = 2.8;
  const n = fine ? 27 : 15, W = TAU / n;
  // the root: one spiral ribbon that carries every tooth
  const T = [], Q = [], q = new Path2D(); for (let t = end; t > end - TAU * turns; t -= .1) { T.push(pt(t, 1)); Q.unshift(pt(t, .8)); }
  q.moveTo(...T[0]); for (const p of T.slice(1).concat(Q)) q.lineTo(...p); q.closePath();
  const dark = new Path2D(), lite = new Path2D(), cut = new Path2D(), root = new Path2D();
  for (let i = Math.floor(n * turns) - 1; i >= 0; i--) {
  const t = end - (i + .5) * W, s = (u, m) => pt(t + u * W, m), p = i % 2 ? dark : lite;
  p.moveTo(...s(-.56, .96)); p.quadraticCurveTo(...s(-.3, 1.17), ...s(.3, 1.36)); p.quadraticCurveTo(...s(.42, 1.14), ...s(.52, .96)); p.quadraticCurveTo(...s(0, .9), ...s(-.56, .96)); p.closePath();
  if (R(t) > 13) { cut.moveTo(...s(-.02, 1.02)); cut.quadraticCurveTo(...s(.12, 1.12), ...s(.2, 1.22)); }
  root.moveTo(...s(.5, .94)); root.quadraticCurveTo(...s(.1, .88), ...s(.3, .81));
  }
  fs(c, q, C, w); fs(c, root, 0, w * .6);
  fs(c, dark, B, w * .85); fs(c, lite, A, w * .85); if (fine) fs(c, cut, 0, w * .6, E);
  } },
  anomalocaris: { bw: 70, bh: 118, oy: 5, rot: .06, f(c, w, fine) {
  both(c, () => { [[.62, 17, 3.4], [.98, 17, 3.4], [1.3, 15, 3]].forEach((v, i) => fs(c, leaf(1.6, 37 + i, v[0], v[1], v[2]), i % 2 ? A : B, w * .9)); });
  // swimming flaps, front over back
  for (let i = 12; i >= 0; i--) {
  const t = i / 12, y = -21 + i * 4.9, L = 27 * Math.pow(sin(Math.PI * (.3 + .6 * t)), .85) + 2, bx = 9.5 - 6 * t;
  both(c, () => {
  fs(c, svg(`M${bx - 3} ${y - 2}C${bx + L * .5} ${y - 4} ${bx + L * .92} ${y - 1} ${bx + L} ${y + 9.4}C${bx + L * .8} ${y + 9} ${bx + L * .5} ${y + 7} ${bx - 3} ${y + 5}Z`), i % 2 ? A : B, w * .9);
  if (fine) fs(c, svg(`M${bx + 4} ${y + .8}Q${bx + L * .55} ${y} ${bx + L * .82} ${y + 4}M${bx + 4} ${y + 3}Q${bx + L * .4} ${y + 2.6} ${bx + L * .6} ${y + 5}`), 0, w * .5, R);
  });
  }
  fs(c, svg("M-9.6 -24C-11 -8-8 18-2.6 41Q0 44 2.6 41C8 18 11 -8 9.6 -24Z"), C, w);
  const seg = new Path2D(); for (let i = 0; i < 13; i++) { const y = -19 + i * 4.6, x = 9.6 - i * .56; seg.moveTo(-x, y); seg.quadraticCurveTo(0, y + 2.4, x, y); } if (fine) fs(c, seg, 0, w * .7);
  // stalked eyes and the two spiny arms
  both(c, () => {
  fs(c, svg("M7 -33L17 -37.4L18.6 -33.6L8 -28Z"), C, w * .9);
  fs(c, sm([15.6, -36, 18.6, -40, 23.6, -38.6, 24.6, -34, 21, -30.6, 16.8, -32], 1), D, w * .6);
  if (fine) for (let i = 0; i < 4; i++) dot(c, 19 + i * 1.3, -37.4 + (i % 2) * 2.2 + i * .5, .62, E);
  c.translate(-1.6, 8.5); c.scale(1.25, 1.25);
  const P = []; for (let i = 0; i <= 12; i++) { const a = 2.5 + i * .27; P.push([12.6 + 9.4 * cos(a) * (1 - i * .035), -45.4 + 11.4 * sin(a) * (1 - i * .03)]); }
  const sp = new Path2D(); for (let i = 3; i < 12; i++) { const p = P[i], a = 2.5 + i * .27 + Math.PI + .35, l = (i % 2 ? 6.4 : 4.4) * (1 - i * .035); leaf(p[0], p[1], a, l, .9, sp); }
  fs(c, sp, D);
  const fl = [4, -34].concat(P.flat()); fs(c, limb(fl, 8, 2), A, w);
  const jo = new Path2D(); for (let i = 0; i < 12; i++) { const a = 2.5 + i * .27, r = 3.5 - i * .21, p = P[i]; jo.moveTo(p[0] + cos(a) * r, p[1] + sin(a) * r); jo.lineTo(p[0] - cos(a) * r, p[1] - sin(a) * r); } fs(c, jo, 0, w * .7);
  });
  fs(c, sm([0, -38.6, 8, -36, 10.6, -29, 8.6, -22.4, 0, -20.4, -8.6, -22.4, -10.6, -29, -8, -36], 1), A, w * 1.1);
  if (fine) fs(c, sm([0, -35, 5.6, -33, 7, -28.6, 5, -24.6, 0, -23.6, -5, -24.6, -7, -28.6, -5.6, -33], 1), C, w * .7);
  } },
  hallucigenia: { bw: 108, bh: 84, rot: 0, f(c, w, fine) {
  const Y = (x) => 6 - 5 * sin((x + 40) / 72 * Math.PI) + (x > 26 ? (x - 26) * -.12 : 0), X = [-33, -23.5, -14, -4.5, 5, 14.5, 24];
  const leg = (x, dx, f) => { const y = Y(x), p = limb([x, y + 1, x + dx * .4, y + 11, x + dx, y + 20, x + dx * .7 + 1, y + 29], 3.4, 1.7); fs(c, p, f, w * .9); fs(c, svg(`M${x + dx * .7} ${y + 29}q1 3.4 4.4 3M${x + dx * .7 + 1} ${y + 28.6}q2.4 1.6 4.6 .4`), 0, w); };
  const spine = (x, a, f) => { const y = Y(x) - 2, l = 42 - Math.abs(x + 4) * .16, tx = x + cos(a) * l, ty = y + sin(a) * l; fs(c, svg(`M${x - 2} ${y + 1}Q${x + (tx - x) * .5 - 1.7} ${y + (ty - y) * .52} ${tx} ${ty}Q${x + (tx - x) * .5 + 1.5} ${y + (ty - y) * .46} ${x + 2} ${y + 1}Z`), f, w * .9); if (fine) fs(c, svg(`M${x + .8} ${y - 5}L${x + (tx - x) * .55 + .3} ${y + (ty - y) * .55}`), 0, w * .55, f === C ? E : R); };
  X.forEach((x, i) => { leg(x + 4, 4 + (i % 2) * 2, B); spine(x + 3.6, -1.34 + i * .03, B); });
  [[37, 5], [41, 4], [45, 3]].forEach(([x, k]) => fs(c, sm([x, Y(x), x + 1.5, Y(x) + 8 + k, x - 1, Y(x) + 14 + k]), 0, w * 1.5));
  const body = []; for (let x = -45; x <= 47; x += 4.6) body.push(x, Y(x) + (x < -38 ? (-38 - x) * .7 : 0)); body.push(50, Y(47) + 1.6);
  const n = body.length / 2; fs(c, limb([].concat(body), 7.4, 5), C, w * 1.1);
  const an = new Path2D(); for (let i = 1; i < 26; i++) { const x = -42 + i * 3.1; an.moveTo(x, Y(x) - 2); an.quadraticCurveTo(x + .9, Y(x), x, Y(x) + 2); } if (fine) fs(c, an, 0, w * .5, R);
  fs(c, sm([44, Y(44) - 3.4, 50, Y(47) - 3.2, 54, Y(47) + .2, 51, Y(47) + 3.8, 45, Y(44) + 3.4], 1), C, w); dot(c, 49.6, Y(47) - .8, 1.2, D);
  fs(c, svg(`M53.4 ${Y(47) + 1}L50.6 ${Y(47) + 1.6}`), 0, w * .8);
  X.forEach((x, i) => { leg(x - 1, -3 + (i % 3) * 1.6, A); spine(x - 1, -1.74 + i * .035, C); const y = Y(x); fs(c, sm([x - 5, y - 1, x - 1, y - 4.8, x + 3, y - 1], 0), A, w * .9); });
  } },
  dunkleosteus: { bw: 108, bh: 92, oy: -4, rot: 0, f(c, w, fine) {
  // the open mouth behind the blades
  fs(c, svg("M4 8L34 5L33 34L-8 30L-10 14Z"), D);
  fs(c, svg("M-20 -33C-34 -33-47 -26-54 -14C-50 -4-49 6-50 16C-46 27-34 36-14 38C-4 38 0 32-1 24L-8 -8Z"), A, w * 1.2);
  fs(c, svg("M-21 -20C-32 -18-42 -12-51 -4M-22 6C-32 8-42 8-49.6 8M-33 -16.6C-35 -6-34 2-34 7.6M-30 7.4C-30 18-24 28-12 37.4"), 0, w);
  fs(c, svg("M-20 8C-17 14-13 18-6 20C-4 27-6 33-12 35C-20 33-26 24-27 8Z"), B, w);
  fs(c, svg("M-19 -34C-6 -42 14 -42 29 -34C39 -29 46 -21 48 -11C49 -5 48 0 45 3C38 5 33 5 28 8C22 13 16 18 8 20C0 22-8 18-12 10C-17 -2-20 -18-19 -34Z"), A, w * 1.25);
  fs(c, svg("M-19 -34C-6 -42 14 -42 29 -34C24 -28 18 -25 10 -24C0 -23-10 -24-18.6 -22Z"), C, w);
  fs(c, svg("M10 -24C8 -30 5 -35 2 -39.8M-15 -7C-4 -8 4 -9 13 -7M14 5C10 8 4 11 -10 13M29 -34C34 -28 36 -24 36 -20M42 -5C38 -3 36 0 35 4.6"), 0, w);
  fs(c, svg("M-14 -6C-5 -8 4 -8.6 12.6 -7C13 -2 14 2 14.4 5C8 9 0 12-9.8 12.6C-12 7-13.4 0-14 -6Z"), B, w);
  // the neck joint: a peg and socket
  fs(c, sm([-22, -24, -17, -25.6, -13.6, -21, -17, -17, -22, -18], 1), C, w);
  // eye with its ring of bone plates
  dot(c, 25, -12, 10.4, D); dot(c, 25, -12, 9.2, E);
  const ring = new Path2D(); for (let i = 0; i < 4; i++) { const a = .4 + i * TAU / 4; ring.moveTo(25 + 4.6 * cos(a), -12 + 4.6 * sin(a)); ring.lineTo(25 + 9.2 * cos(a), -12 + 9.2 * sin(a)); } fs(c, ring, 0, w * .9); dot(c, 25, -12, 4.7, D);
  // upper blades: a fang and a shear, all bone and no teeth
  fs(c, svg("M44.6 2.6C43 9 41.6 13 38.6 19C35.6 14 34.6 11 33 10.4C28 13 21 15 13 17.4C18 12 24 8 30 6C35 4.4 40 4.4 44.6 2.6Z"), C, w * 1.1);
  // lower jaw: long blade, rising to one fang in front
  c.save(); c.translate(-6, 26); c.rotate(.2); c.translate(6, -26);
  fs(c, svg("M-9 22C0 25 9 24.6 17 22.6C23 21 28 21 32 22C32 17 33 13 35.4 9.6C39 14 42 21 42.4 28C42 34 37 38 29 38.6C16 40 2 38-6 32C-9 29-10 25-9 22Z"), C, w * 1.2);
  fs(c, svg("M-8 28C4 32 18 31 41.6 29.6"), 0, w); if (fine) fs(c, svg("M36 15.4C38 19 39 22 39.4 25.4"), 0, w * .8, E); c.restore();
  if (fine) { fs(c, svg("M40.6 7.6Q39.4 11 38.4 13.8"), 0, w * .8, E); const q = new Path2D(); [[-44, -12], [-40, -4], [-45, 1], [-27, -12], [-29, -2], [-42, 14], [-38, 22], [-31, 29], [-39, 15], [-6, 1], [0, 4], [5, -1], [-2, -31], [8, -33], [16, -32], [-10, -30], [40, -12], [38, -17], [-19, 16], [-15, 25]].forEach(([x, y]) => { q.moveTo(x, y); q.lineTo(x + 1.6, y + .3); }); fs(c, q, 0, w * .9, R); }
  dot(c, 42, -13, 1.5, D);
  } },
  meganeura: { bw: 116, bh: 84, rot: 0, f(c, w, fine) {
  both(c, () => { [[3, -20, 11, -27, 9, -36], [4, -17, 15, -23, 19, -32], [4, -9, 13, -4, 14, 5]].forEach((p) => { fs(c, new Path2D(`M${p[0]} ${p[1]}L${p[2]} ${p[3]}L${p[4]} ${p[5]}`), 0, w * 1.7); if (fine) { const q = new Path2D(); for (let i = 1; i < 4; i++) { const u = i / 4, x = p[2] + (p[4] - p[2]) * u, y = p[3] + (p[5] - p[3]) * u; q.moveTo(x - 1.5, y - 1); q.lineTo(x + 1.5, y + .2); } fs(c, q, 0, w * .6); } }); });
  const wing = (top, bot, fill) => {
  const r = sm(top.concat(bot), 1); fs(c, r, fill, w * 1.05);
  // veins: long ribs fanned from the root, joined by short cross-veins
  const at = (p, u) => { const m = p.length / 2 - 1, k = Math.min(m - 1e-6, u * m), i = Math.floor(k), f = k - i; return [p[i * 2] + (p[i * 2 + 2] - p[i * 2]) * f, p[i * 2 + 1] + (p[i * 2 + 3] - p[i * 2 + 1]) * f]; };
  const back = []; for (let i = bot.length / 2 - 1; i >= 0; i--) back.push(bot[i * 2], bot[i * 2 + 1]);
  c.save(); c.clip(r);
  const V = new Path2D(), X = new Path2D(), nv = fine ? 7 : 3, P = (u, v) => { const a = at(top, u), b = at(back, u); return [a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v]; };
  for (let k = 1; k <= nv; k++) { const v = Math.pow(k / (nv + 1), 1.25); V.moveTo(...P(0, v)); for (let u = .1; u <= 1.001; u += .1) V.lineTo(...P(u, v + .05 * sin(u * 3) * v)); }
  if (fine) for (let k = 0; k <= nv; k++) for (let j = 0; j < 17; j++) { const u = .1 + j * .054 + (k % 2) * .026, v0 = k ? Math.pow(k / (nv + 1), 1.25) : 0, v1 = Math.pow((k + 1) / (nv + 1), 1.25), s = .05 * sin(u * 3); X.moveTo(...P(u, v0 + s * v0)); X.lineTo(...P(u + .008, v1 + s * v1)); }
  fs(c, V, 0, w * .6); fs(c, X, 0, w * .32); c.restore();
  fs(c, sm(top), 0, w * 1.9);
  };
  both(c, () => {
  wing([3.4, -9, 14, -11, 32, -10, 48, -4, 55, 3], [53, 9, 42, 11.6, 26, 11, 12, 5, 3.4, -4], C);
  wing([3.4, -17, 16, -23, 34, -28, 50, -29, 57, -25], [56, -19, 45, -13, 28, -9.6, 13, -10, 3.4, -13], E);
  });
  const N = 9; for (let i = N - 1; i >= 0; i--) { const y = -5 + i * 5, a = 3.1 - i * .13 + (i > 6 ? .5 : 0); fs(c, svg(`M${-a} ${y}Q0 ${y - 1} ${a} ${y}L${a - .1} ${y + 5.4}Q0 ${y + 6.6} ${-a + .1} ${y + 5.4}Z`), i % 2 ? B : A, w * .9); }
  fs(c, svg("M-1.6 40L-3.4 46M1.6 40L3.4 46"), 0, w * 1.6);
  fs(c, sm([0, -23.4, 4.6, -21, 6, -14, 4.4, -6, 0, -3.6, -4.4, -6, -6, -14, -4.6, -21], 1), A, w * 1.1);
  if (fine) fs(c, svg("M-5 -17Q0 -14 5 -17M-5.6 -11Q0 -8 5.6 -11M0 -15.4V-9.6"), 0, w * .8);
  fs(c, sm([0, -31, 3, -29.6, 3.4, -25, 0, -22.6, -3.4, -25, -3, -29.6], 1), C, w);
  both(c, () => { fs(c, sm([2, -30.6, 5.6, -30.4, 7, -26.6, 4.6, -23.4, 2.2, -25.4], 1), D, w * .5); if (fine) dot(c, 4.6, -28, .8, E); });
  } },
  archaeopteryx: { bw: 128, bh: 114, oy: -6, rot: 0, f(c, w, fine) {
  // the long bony tail with a vane on both sides
  const tx = (u) => 3 + 13 * u * u - 2 * u, ty = (u) => 15 + 32 * u, tl = [];
  for (let i = 13; i >= 0; i--) { const u = i / 13, L = 13 + 3 * sin(u * 3), a = Math.PI / 2 - .3 * u; for (const s of [-1, 1]) fs(c, leaf(tx(u), ty(u), a + s * (.72 - .42 * u), L * (1 - .12 * u), 2.2), (i + (s > 0)) % 2 ? C : E, w * .75); }
  for (let i = 0; i <= 14; i++) tl.push(tx(i / 13), ty(i / 13)); fs(c, limb(tl, 3.2, 1.2), D);
  if (fine) for (let i = 0; i < 12; i++) dot(c, tx(i / 13 + .03), ty(i / 13 + .03), .72 - i * .025, E);
  // wings: coverts over long flight feathers, fanned from the hand and forearm
  both(c, (s) => {
  const arm = [5, -9, 17, -2, 29, -18, 38, -28], at = (u) => u < .42 ? [17 + 12 * u / .42, -2 - 16 * u / .42] : [29 + 9 * (u - .42) / .58, -18 - 10 * (u - .42) / .58];
  const fan = (n, L, wd, col, a0, a1) => { for (let i = 0; i < n; i++) { const u = i / (n - 1), p = at(u), a = a0 + (a1 - a0) * Math.pow(u, 1.15); const l = L * (.74 + .32 * sin(.4 + u * 2.1)); fs(c, leaf(p[0], p[1], a, l, wd), col[i % 2], w * .75); if (fine && L > 20) { c.strokeStyle = R; c.lineWidth = w * .5; c.beginPath(); c.moveTo(p[0] + cos(a) * l * .45, p[1] + sin(a) * l * .45); c.lineTo(p[0] + cos(a) * l * .9, p[1] + sin(a) * l * .9); c.stroke(); } } };
  fan(15, 30, 3.1, [C, E], 1.75, -.72); fan(11, 14, 2.6, [A, B], 1.7, -.75);
  fs(c, svg("M38 -28L42 -39M37.6 -28L36 -41M36.6 -27L30 -37"), 0, w * 1.4); fs(c, svg("M42 -39q.4 -2.6-1.6 -4M36 -41q-.2 -2.6-2.4 -3.4M30 -37q-1.4 -2-3.6 -1.4"), 0, w);
  fs(c, limb([5, -9, 11, -5, 17, -2], 3.4, 2.8), PALE, w * .9); fs(c, limb([17, -2, 23, -10, 29, -18], 3, 2.2), PALE, w * .9); fs(c, limb([29, -18, 34, -24, 38, -28], 2.6, 1.8), PALE, w * .9);
  dot(c, 17, -2, 1.6, D); dot(c, 29, -18, 1.5, D);
  fs(c, limb([3, 11, 10, 14, 15, 13], 4, 2.6), PALE, w * .9); fs(c, limb([15, 13, 19, 21, 20, 30], 2.8, 1.8), PALE, w * .9); fs(c, limb([20, 30, 23.6, 33, 27, 34.6], 2, 1.5), PALE, w * .8);
  fs(c, svg("M27 34.6L35 33M27 34.6L34.4 37.6M27 34.6L31.4 41M27 34.6L24.6 38.4"), 0, w * 1.2); dot(c, 15, 13, 1.4, D); dot(c, 20, 30, 1.2, D);
  });
  fs(c, sm([0, -16, 6, -12, 7, -2, 5, 9, 3, 17, -2, 16, -5, 9, -7, -2, -6, -12], 1), A, w * 1.1);
  const q = new Path2D(); for (let i = 0; i < 6; i++) { const y = -9 + i * 3.2; q.moveTo(0, y - 1); q.quadraticCurveTo(4.6, y - .4, 5.6 - i * .3, y + 2.8); q.moveTo(0, y - 1); q.quadraticCurveTo(-4.6, y - .4, -5.6 + i * .3, y + 2.8); } if (fine) fs(c, q, 0, w * .95, E);
  fs(c, svg("M0 -13L1 14"), 0, w * 1.7);
  // neck thrown back, small toothed head
  const nk = [0, -14, 4, -21, 5, -29, 0, -36, -6, -39]; fs(c, limb(nk, 4.6, 3), C, w); if (fine) { const v = new Path2D(); [[1.6, -17], [4, -21.4], [5, -26], [4, -31], [.6, -35.4]].forEach(([x, y], i) => { const a = [-.45, -.25, 0, .5, 1][i]; v.moveTo(x - 2 * cos(a), y + 2 * sin(a) * -1); v.lineTo(x + 2 * cos(a), y + 2 * sin(a)); }); fs(c, v, 0, w * .8); }
  fs(c, svg("M-7 -36.4C-11 -35.4-16 -33-20.6 -29.6L-21.4 -30.8C-17 -34.6-12 -37.4-7 -38.6Z"), C, w * .9);
  fs(c, svg("M-3 -36.4C-1.6 -42-6.6 -46.6-11.6 -44.6C-15 -43-19 -39.6-24 -35.4C-18 -36-12 -37-8 -36.4C-6 -35.6-4 -35-3 -36.4Z"), C, w * 1.05);
  dot(c, -8.6, -41, 1.9, D); if (fine) { dot(c, -8.6, -41, .8, PALE); const t = new Path2D(); for (let i = 0; i < 6; i++) { const x = -21 + i * 1.9, y = -35.8 - i * .1; t.moveTo(x - .6, y); t.lineTo(x, y + 1.9); t.lineTo(x + .6, y); } fs(c, t, PALE, w * .4); fs(c, svg("M-15.4 -39.4L-13.6 -40.6"), 0, w); }
  } },
  tullymonster: { bw: 116, bh: 74, rot: 0, f(c, w, fine) {
  // far lobe of the tail, then the near one
  fs(c, svg("M33 5C40 -4 46 -15 55 -20C57 -11 55 2 50 9C55 14 57 21 54 28C46 25 38 18 32 13Z"), B, w * 1.1);
  if (fine) fs(c, svg("M39 5Q46 -4 53 -14M42 8Q49 2 54.6 -5M41 13Q47 18 52.6 24"), 0, w * .6, R);
  // snout: long, jointed once, with a toothed claw
  fs(c, limb([-20, 0, -30, -6, -37, -16, -38, -26, -43, -31, -48, -31], 7, 3.6), C, w * 1.1);
  if (fine) { const q = new Path2D(); [[-28, -4.6, .7], [-32.6, -9, .85], [-36, -14.6, 1.2], [-37.6, -20.6, 1.5]].forEach(([x, y, a]) => { q.moveTo(x - 1.8 * sin(a), y + -1.8 * cos(a) * -1); q.lineTo(x + 1.8 * sin(a), y - 1.8 * cos(a)); }); fs(c, q, 0, w * .6, R); }
  fs(c, svg("M-46.6 -34C-51 -38-56 -37.6-59 -33.4C-55 -33.4-51 -32.6-47.6 -31Z"), A, w); fs(c, svg("M-46.6 -29C-50 -24-55 -23.6-58.6 -26.6C-55 -28-51 -29.6-47.6 -31.4Z"), A, w);
  if (fine) { const t = new Path2D(); for (let i = 0; i < 4; i++) { const x = -56 + i * 2.2; t.moveTo(x - .7, -33.4 + i * .35); t.lineTo(x, -31.4 + i * .2); t.lineTo(x + .7, -33 + i * .35); t.moveTo(x - .7, -27.6 - i * .6); t.lineTo(x, -29.4 - i * .4); t.lineTo(x + .7, -28 - i * .6); } fs(c, t, D); }
  const body = sm([-25, 2, -18, -8, -4, -13.6, 14, -11, 30, -1, 39, 7.6, 30, 15.4, 14, 20.6, -4, 20, -18, 13.6], 1); fs(c, body, A, w * 1.25);
  c.save(); c.clip(body); fs(c, svg("M-30 12C-10 13 14 14 42 8L42 26L-30 26Z"), B);
  const q = new Path2D(), k = fine ? 10 : 5; for (let i = 0; i < k; i++) { const x = -10 + i * 44 / k; q.moveTo(x, -16); q.quadraticCurveTo(x + 6, 4, x, 23); } fs(c, q, 0, w * .85); c.restore();
  fs(c, body, 0, w * 1.25);
  fs(c, limb([-13, -29, -11, -12, -9, 5, -7, 22, -5, 30], 2.6, 2.6), C, w);
  for (const [x, y] of [[-13.4, -31], [-4.6, 32]]) { fs(c, sm([x - 4.8, y, x - 1, y - 4.4, x + 4.4, y - 3, x + 4.8, y + 1.6, x + .6, y + 4.6, x - 3.8, y + 3], 1), D, w * .6); dot(c, x + .2, y, 1.6, E); }
  if (fine) fs(c, svg("M-17 4C-14 2-13 0-12.4 -3"), 0, w * .8, E);
  } },
  seascorpion: { bw: 80, bh: 130, oy: 4, rot: -.06, f(c, w, fine) {
  both(c, () => {
  [[-24, 24, -31, 31, -24], [-20, 27, -23, 34, -14], [-16, 26, -13, 33, -3]].forEach(([y, x1, y1, x2, y2]) => { fs(c, limb([9, y + 3, 17, y - 2, x1, y1], 4, 3), B, w * .9); fs(c, limb([x1, y1, (x1 + x2) / 2 + 1.4, (y1 + y2) / 2 - 1, x2, y2], 3, .8), B, w * .9); dot(c, x1, y1, 1.1, D); });
  fs(c, limb([9, -12, 17, -6, 22, 1], 6.4, 5), A, w); fs(c, limb([22, 1, 25, 7, 27, 11], 5.4, 5), A, w);
  fs(c, sm([25, 9, 31, 9.4, 36, 16, 37, 25, 32, 28, 26.6, 23, 24, 15], 1), C, w * 1.1); if (fine) fs(c, svg("M28 13Q32 18 33.6 25"), 0, w * .7);
  fs(c, limb([5, -33, 9, -39, 15, -43], 5.4, 5), A, w); fs(c, limb([15, -43, 20, -42, 25, -41], 5.4, 6), A, w);
  fs(c, svg("M23 -44C28 -47 30 -52 29 -57C28 -61 24 -64 19 -65C22 -61 22.6 -58 21.4 -54.6C20.6 -51 19.6 -48 20 -44Z"), C, w * 1.1);
  fs(c, svg("M24 -39C31 -40 35 -46 35.4 -53C35.6 -59 33 -64 29 -68C30 -62 29.6 -57 28 -52C27 -48 25 -46 22 -44Z"), A, w * 1.1);
  if (fine) { const t = new Path2D(); [[29.6, -62.6, -2.6, 1], [29.4, -58, -3, 1.4], [28.2, -53, -2.6, .4]].forEach(([x, y, dx, dy]) => { t.moveTo(x, y - 1.2); t.lineTo(x + dx, y + dy); t.lineTo(x - .2, y + 1.4); }); fs(c, t, D); }
  });
  // telson: a flat paddle with a keel, then twelve plates, front over back
  fs(c, svg("M-4 40C-8 45-8 51-4.6 54L0 60L4.6 54C8 51 8 45 4 40Z"), C, w * 1.1); fs(c, svg("M0 42V56"), 0, w * .9);
  for (let i = 11; i >= 0; i--) {
  const y = -15 + i * 4.75, h = i < 7 ? 15.6 + 2 * sin(i / 6 * Math.PI) - i * .35 : 12.4 - (i - 7) * 1.8, h2 = i < 6 ? h : h - 1.2;
  fs(c, svg(`M${-h} ${y}Q0 ${y - 2.6} ${h} ${y}L${h2 + (i > 6 ? 1.4 : .5)} ${y + 5.8}Q0 ${y + 3.4} ${-h2 - (i > 6 ? 1.4 : .5)} ${y + 5.8}Z`), i % 2 ? B : A, w);
  if (fine) { const s = new Path2D(); for (let k = -2; k <= 2; k++) { const x = k * h * .3 + (i % 2 ? h * .1 : -h * .05); s.moveTo(x - .9, y + 1); s.quadraticCurveTo(x, y + 2.4, x + .9, y + 1); } fs(c, s, 0, w * .6, i % 2 ? C : R); }
  }
  // carapace with compound eyes on its shoulders and two small ocelli between
  fs(c, svg("M-15.6 -13C-17 -22-15.6 -31-11 -35C-5 -38 5 -38 11 -35C15.6 -31 17 -22 15.6 -13Q0 -16.6 -15.6 -13Z"), A, w * 1.25);
  if (fine) fs(c, svg("M-12.6 -17C-13.4 -24-12 -30-9 -32.4C-4 -34.6 4 -34.6 9 -32.4C12 -30 13.4 -24 12.6 -17"), 0, w * .6, R);
  both(c, () => { fs(c, sm([9, -33, 13, -31, 14, -26, 11.4, -24, 8.4, -28], 1), D, w * .5); if (fine) { dot(c, 11.2, -30, .7, E); dot(c, 12, -27.4, .7, E); } dot(c, 1.7, -25, .95, D); });
  } },
  sealily: { bw: 92, bh: 122, rot: .04, f(c, w, fine) {
  [[-4, 54, -13, 55, -19, 59], [-2, 55, -6, 58, -8, 61], [1, 55, 6, 58, 9, 61], [2, 54, 11, 54, 17, 58]].forEach((p) => fs(c, limb(p, 2.6, .9), B, w * .8));
  // stem of stacked discs, wide and narrow by turns
  const sx = (u) => 5 * sin(u * 3.6) - 1.5 * u; for (let i = 0; i < 20; i++) { const u = i / 19, y = 54 - i * 2.75, big = i % 4 === 0, h = big ? 4 : 2.9; c.save(); c.translate(sx(1 - u) * (1 - u * .0) - sx(0), y); c.rotate(-.12 * cos((1 - u) * 3.6)); const p = new Path2D(); p.roundRect(-h, -1.5, h * 2, 3, 1.1); fs(c, p, big ? C : i % 2 ? A : B, w * .8); c.restore(); }
  // ten feathery arms, the outer ones behind
  const arms = [[39, -31, 22, 12], [33, -42, 20, 10], [20, -54, 11, 7], [6.6, -60, 3.6, 3]];
  for (const [ex, ey, bx, k] of arms) both(c, () => {
  const p0 = [k * .42 + .4, -9], p1 = [bx + k * .5, -16], p2 = [ex, ey + 14], p3 = [ex - k * .55, ey], q = (t) => { const m = 1 - t; return [0, 1].map((j) => m * m * m * p0[j] + 3 * m * m * t * p1[j] + 3 * m * t * t * p2[j] + t * t * t * p3[j]); };
  const pin = new Path2D(), ax = [], n = fine ? 21 : 9;
  for (let i = 0; i <= n; i++) { const t = i / n, a = q(t), b = q(Math.min(1, t + .02)), z = q(Math.max(0, t - .02)), an = Math.atan2(b[1] - z[1], b[0] - z[0]); ax.push(...a); if (t > .22 && t < .98) for (const s of [-1, 1]) { const L = 7.6 * sin(.5 + t * 2.3), g = an + s * .75; pin.moveTo(...a); pin.quadraticCurveTo(a[0] + cos(g) * L * .6, a[1] + sin(g) * L * .6, a[0] + cos(an + s * .4) * L, a[1] + sin(an + s * .4) * L); } }
  fs(c, pin, 0, w * 1.9, D); if (fine) fs(c, pin, 0, w * .8, k % 4 ? C : E); fs(c, limb(ax, 3.4, 1), k > 11 || k === 7 ? A : C, w * .85);
  if (fine) { const jo = new Path2D(); for (let i = 1; i < 16; i++) { const t = i / 16, a = q(t), b = q(t + .02), an = Math.atan2(b[1] - a[1], b[0] - a[0]) + Math.PI / 2, r = 1.5 * (1 - t * .7); jo.moveTo(a[0] - cos(an) * r, a[1] - sin(an) * r); jo.lineTo(a[0] + cos(an) * r, a[1] + sin(an) * r); } fs(c, jo, 0, w * .5); }
  });
  fs(c, svg("M-4 4C-9 0-11 -6-10.4 -11Q0 -15 10.4 -11C11 -6 9 0 4 4Z"), A, w * 1.2);
  fs(c, svg("M-10.8 -6.4L-5 -3L0 -7.4L5 -3L10.8 -6.4M-5 -3L-3 4M5 -3L3 4M0 -7.4V-12.8"), 0, w * .9); fs(c, svg("M-5 -3L0 -7.4L5 -3L3 3.4H-3Z"), C, w * .9);
  } },
  megalodon: { bw: 92, bh: 104, rot: 0, f(c, w, fine) {
  // crown: edges with fine even serrations, tip down and a little hooked
  const L = [], R = [], e = (t, s) => { const x = (41 - 41 * t) * (1 + .22 * sin(t * Math.PI) * (t < .5 ? .5 - t : .0)) - 5.6 * sin(t * Math.PI) * .9; return [s * Math.max(0, x) + 3 * t * t, -14 + 65 * t]; };
  const n = fine ? 46 : 18, q = new Path2D();
  const run = (s, up) => { for (let i = 0; i <= n; i++) { const t = up ? 1 - i / n : i / n, a = e(t, s), k = (i % 2 ? 1 : 0) * (1 - t * .4) * (fine ? 1.25 : 1.6); (s < 0 ? L : R).push([a[0] + s * k, a[1] + k * .3]); } };
  run(-1, 0); run(1, 1); q.moveTo(...L[0]); for (const p of L.slice(1).concat(R)) q.lineTo(...p); q.closePath();
  fs(c, q, C, w * 1.2);
  // a flat second tone down one face, and growth cracks
  c.save(); c.clip(q);
  fs(c, svg("M3 -10C10 10 9 32 3.4 49C18 40 40 20 48 -13Z"), A);
  if (fine) { fs(c, svg("M-20 -6C-15 8-9 20-5 30M-9 -4C-6 10-3 22-1 34M-28 -10C-25 -3-21 4-17 10M12 0C12 8 11 15 9.4 21M21 -6C19 1 17 6 15 10"), 0, w * .75, B); fs(c, svg("M-33.6 -9C-27 6-17 20-8.6 32"), 0, w * .9, E); }
  c.restore(); fs(c, q, 0, w * 1.2);
  // root: two heavy lobes, and the dark chevron (bourrelet) between root and enamel
  fs(c, svg("M-43 -15C-28 -17-12 -11 0 1C12 -11 28 -17 43 -15L40 -23C26 -25 12 -20 0 -9C-12 -20-26 -25-40 -23Z"), B, w);
  fs(c, svg("M-43 -17C-48 -24-48 -34-42 -42C-36 -49-27 -49-20 -44C-12 -38-7 -36 0 -36C7 -36 12 -38 20 -44C27 -49 36 -49 42 -42C48 -34 48 -24 43 -17C28 -20 12 -15 0 -4C-12 -15-28 -20-43 -17Z"), A, w * 1.25);
  if (fine) { fs(c, svg("M-38 -26C-36 -34-32 -39-27 -42M-31 -25C-29 -31-26 -35-22 -37M-14 -23C-12 -26-10 -28-8 -29.6M38 -26C36 -34 32 -39 27 -42M31 -25C29 -31 26 -35 22 -37M14 -23C12 -26 10 -28 8 -29.6"), 0, w * .75, R); dot(c, 0, -23, 1.5, D); for (const [x, y] of [[-20, -29], [17, -28], [-36, -21], [25, -24], [-5, -31], [7, -21]]) dot(c, x, y, .8, R); }
  } },
};
// draws a fossil to fit a box; `lw` is the weight of its line in points
function fossil(c, kind, x, y, bw, bh, lw, fine) {
  const F = FOS[kind]; if (!F) return;
  const s = Math.min(bw / F.bw, bh / F.bh);
  c.save(); c.translate(x, y); c.scale(s, s); c.rotate(F.rot); c.translate(0, F.oy || 0); c.lineJoin = c.lineCap = "round"; F.f(c, lw / s, fine); c.restore();
}

const lum = (h) => { const f = (i) => { const v = parseInt(h.slice(i, i + 2), 16) / 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }; return .2126 * f(1) + .7152 * f(3) + .0722 * f(5); };
function rock(w, h, y0, y1, amp) {
  const S = { w, h, y0, y1 };
  S.Y = (ma) => y0 + (y1 - y0) * ma / 539;
  S.bend = (x, y) => amp * (sin(x * .021 + y * .017 + .6) + .55 * sin(x * .043 - y * .024 + 2.2));
  S.at = (ma, x) => S.Y(ma) + S.bend(x, S.Y(ma));
  S.line = (y, q, x0 = -14, x1 = w + 14) => { q = q || new Path2D(); for (let x = x0; x <= x1 + .1; x += 7) (x === x0 ? q.moveTo(x, y + S.bend(x, y)) : q.lineTo(x, y + S.bend(x, y))); return q; };
  S.color = (x, y) => { if (y < S.at(0, x)) return "#F1E5CC"; for (const [ma, col] of PER.slice(1)) if (y < S.at(ma, x)) return col; return R; };
  S.ink = (x, y) => (lum(S.color(x, y)) > .23 ? INK : CREAM);
  return S;
}
function strata(c, S, d, lw, skip, end) {
  const { w, h } = S;
  c.fillStyle = "#F1E5CC"; c.fillRect(-14, -2, w + 28, h + 4);
  const below = (y) => { const q = S.line(y); q.lineTo(w + 14, h + 4); q.lineTo(-14, h + 4); q.closePath(); return q; };
  let top = 0;
  for (const [ma, col] of PER) { c.fillStyle = col; c.fill(below(S.Y(top))); top = ma; }
  c.fillStyle = R; c.fill(below(S.Y(539)));
  // one bedding plane in each of the thicker beds
  top = 23; for (const [ma, col] of PER.slice(2)) { const y = (S.Y(top) + S.Y(ma)) / 2; if (S.Y(ma) - S.Y(top) > 9) fs(c, S.line(y), 0, .9, lum(col) > .3 ? "rgba(154,117,74,.32)" : "rgba(74,49,32,.35)"); top = ma; }
  if (h - S.Y(539) > 40) { c.save(); c.globalAlpha = .4; fs(c, S.line(S.Y(539) + (h - S.Y(539)) * .5), 0, 1, D); c.restore(); }
  // its time: two dark horizons, and small shells and pebbles only in the beds between them
  const a = num(d.to, NaN), b = num(d.from, NaN); if (!Number.isFinite(a) || !Number.isFinite(b)) return;
  const ya = S.Y(Math.min(a, b)), yb = S.Y(Math.max(a, b));
  if (yb - ya > 5) {
  c.seed?.(7); const n = Math.round(w * (yb - ya) / 620);
  for (let i = 0; i < n; i++) {
  const y = ya + 4.4 + (yb - ya - 8.8) * ((i * .7549 + .3) % 1), x = ((i * .5698 + .04) % 1) * w, yy = y + S.bend(x, y), k = 1.5 + 1.3 * ((i * .73) % 1), lite = lum(S.color(x, yy)) < .3, col = lite ? "rgba(219,190,145,.6)" : "rgba(122,86,50,.55)";
  if (skip && x > skip[0] && x < skip[2] && yy > skip[1] && yy < skip[3]) continue;
  c.save(); c.translate(x, yy); c.rotate(i * 1.3 % 1 - .5);
  if (i % 3 === 0) { c.strokeStyle = col; c.lineWidth = .8; c.beginPath(); for (let j = -2; j <= 2; j++) { c.moveTo(0, k); c.lineTo(j * k * .62, -k + Math.abs(j) * .35); } c.stroke(); c.beginPath(); c.arc(0, 0, k * 1.35, Math.PI * 1.05, -.05 * Math.PI); c.stroke(); }
  else if (i % 3 === 1) { c.fillStyle = col; for (let j = -2; j <= 2; j++) c.fillRect(j * 2 - .7, -1.4, 1.4, 2.8); }
  else { c.fillStyle = col; c.beginPath(); c.ellipse(0, 0, k * 1.1, k * .75, 0, 0, TAU); c.fill(); }
  c.restore();
  }
  }
  fs(c, S.line(ya, 0, -14, end), 0, lw, D); if (yb - ya > 1) fs(c, S.line(yb, 0, -14, end), 0, lw, D);
}
// the core bar that measures its time, at x
function core(c, S, d, x, r) {
  const a = num(d.to, NaN), b = num(d.from, NaN); if (!Number.isFinite(a) || !Number.isFinite(b)) return;
  const ya = S.at(Math.min(a, b), x), yb = S.at(Math.max(a, b), x), q = new Path2D();
  if (yb - ya < r * 2.4) q.arc(x, (ya + yb) / 2, r * 1.5, 0, TAU); else q.roundRect(x - r, ya, r * 2, yb - ya, r);
  fs(c, q, CREAM, 1.6);
}
// the excavated hollow: three flat steps, never a perfect oval
function hollow(c, x, y, rx, ry, st, seed) {
  [["#C8A877", 0], ["#DABF92", 1], [PALE, 2]].forEach(([col, i]) => {
  const p = []; for (let k = 0; k < 12; k++) { const a = k / 12 * TAU, j = 1 + .022 * sin(a * 2 + seed) + .016 * sin(a * 3 + seed * 2 + i * .5), e = .86, X = cos(a), Y = sin(a); p.push(x + Math.sign(X) * Math.abs(X) ** e * (rx - i * st) * j, y + Math.sign(Y) * Math.abs(Y) ** e * (ry - i * st) * j); }
  fs(c, sm(p, 1), col);
  });
}
const seedOf = (s) => [...String(s || "")].reduce((a, ch) => a + ch.charCodeAt(0), 0) % 7;

const SLAB = "Rockwell", TXT = "Avenir Next";
function word(c, s, x, y, font, col, max, al) { s = s == null ? "" : String(s); if (!s) return; c.font = font; c.fillStyle = col; c.textAlign = al || "left"; c.textBaseline = "alphabetic"; c.fillText(s, x, y, max); }
function big(c, s, x, y, px, max, col, face = SLAB, wt = 700) { s = s == null ? "" : String(s); c.font = `${wt} ${px}px ${face}`; const m = c.measureText(s).width * 1.03; if (m > max) px = px * max / m; word(c, s, x, y, `${wt} ${px}px ${face}`, col, max); return px; }
function wrap(c, s, font, max) { c.font = font; const out = []; let l = ""; for (const t of String(s ?? "").split(/\s+/)) { const n = l ? l + " " + t : t; if (l && c.measureText(n).width > max) { out.push(l); l = t; } else l = n; } if (l) out.push(l); return out; }
// two lines of like length, so that no word is left alone
function pair(c, s, font, max) { let L = wrap(c, s, font, max); if (L.length === 2) for (let m = max; m > max * .5; m -= 8) { const n = wrap(c, s, font, m); if (n.length > 2) break; L = n; } return L; }

// the age as a big numeral and small words, on the beds it belongs to; without room there, just under or over them
function ageLines(c, d, px, small, max, period) {
  const m = String(d.age ?? "").match(/^([^A-Za-z]*\d[^A-Za-z]*?)\s+(.*)$/), f = `600 ${small}px ${TXT}`, L = [];
  if (m) L.push([m[1], `700 ${px}px ${SLAB}`, px]);
  for (const t of wrap(c, m ? m[2] : d.age, f, max)) L.push([t, f, small + 2]);
  if (period) wrap(c, d.period, `700 ${small}px ${TXT}`, max).forEach((t, i) => L.push([t, `700 ${small}px ${TXT}`, small + (i ? 2 : 7)]));
  return L;
}
function large(c, w, h, d) {
  d = d || {};
  const base = h - 107, S = rock(w, h, 72, base, 3.4), k = d.kind, F = FOS[k] || { bw: 90, bh: 100 };
  const L = ageLines(c, d, 20, 12, 78, true), hh = L.reduce((a, l) => a + l[2], 0) + 4;
  const ya = S.at(Math.min(num(d.from, 270), num(d.to, 270)), 60), yb = S.at(Math.max(num(d.from, 270), num(d.to, 270)), 60);
  let y = yb - ya > hh - 4 ? 0 : yb + hh + 8 < base + 4 ? yb + 4 : ya - hh - 6;
  if (y < 64) y = Math.min(base - hh, (ya + yb - hh) / 2);
  strata(c, S, d, 1.5, [26, y - 5, 124, y + hh + 6]);
  // hollow and fossil
  const H = base - 58, rx = h > 400 ? 98 : 104, cx = w - 17 - rx, ry = H / 2 + 6;
  const s = Math.min((rx * 2 - 30) / F.bw, (ry * 2 - 27) / F.bh), hx = Math.min(rx, Math.max(78, F.bw * s / 2 + 22)), hy = Math.min(ry, Math.max(72, F.bh * s / 2 + 18)), cy = 59 + H / 2 + Math.min(9, (ry - hy) * .7);
  hollow(c, cx, cy, hx, hy, 6.4, seedOf(k)); fossil(c, k, cx, cy, F.bw * s, F.bh * s, 1.9, true);
  // the answer
  word(c, d.title, 18, 26, `600 12px ${TXT}`, R, 130);
  word(c, d.tag, w - 18, 26, `600 12px ${TXT}`, R, 170, "right");
  big(c, d.name, 17, 55, 32, w - 36, INK);
  core(c, S, d, 22, 3.4);
  for (const [t, f, st] of L) { y += st; word(c, t, 33, y, f, S.ink(60, y - 5), 84); }
  // the fact, in the basement rock
  const ff = `600 13.5px ${TXT}`; pair(c, d.fact, ff, w - 36).slice(0, 2).forEach((t, i) => word(c, t, 18, h - 82 + i * 16.5, ff, CREAM, w - 36));
  // the next fossils, still in their nodules
  wrap(c, d.nextTitle, `600 11px ${TXT}`, 48).slice(0, 2).forEach((t, i) => word(c, t, 18, h - 35 + i * 13.5, `600 11px ${TXT}`, "#E8D5B2", 50));
  (d.next || []).slice(0, 3).forEach((n, i) => { const x = 68 + i * 86; hollow(c, x + 18, h - 41, 17, 14, 1.5, i + 1); fossil(c, n.kind, x + 18, h - 41, 25, 22.5, .65, false); word(c, n.day, x + 38, h - 37, `600 11px ${TXT}`, "#E8D5B2", 40); word(c, n.name, x, h - 17.5, `600 11px ${TXT}`, CREAM, 86); });
}
const tall = (c, w, h, d) => large(c, w, h, d);
function small(c, w, h, d) {
  d = d || {};
  const S = rock(w, h, 37, h - 37, 2.4), k = d.kind, F = FOS[k] || { bw: 90, bh: 100 };
  strata(c, S, d, 1.4);
  const s = Math.min(102 / F.bw, 86 / F.bh);
  hollow(c, 91, 80, Math.max(51, F.bw * s / 2 + 10), Math.max(42, F.bh * s / 2 + 8), 4, seedOf(k)); fossil(c, k, 91, 80, F.bw * s, F.bh * s, 1.35, true);
  core(c, S, d, 18, 3);
  word(c, d.title, 16, 27, `600 13px ${TXT}`, INK, 130);
  big(c, d.name, 16, h - 16, 20, 130, CREAM);
}
function medium(c, w, h, d) {
  d = d || {};
  const S = rock(w, h, 12, h - 57, 2.4), k = d.kind, F = FOS[k] || { bw: 90, bh: 100 }, x = 182, m = w - 16 - x;
  strata(c, S, d, 1.4, [170, 0, w, h], 172);
  const s = Math.min(130 / F.bw, 119 / F.bh);
  hollow(c, 83, h / 2, Math.max(66, F.bw * s / 2 + 14), Math.max(58, F.bh * s / 2 + 13), 5, seedOf(k)); fossil(c, k, 83, h / 2, F.bw * s, F.bh * s, 1.6, true);
  core(c, S, d, 171, 3);
  word(c, d.title, x, 26, `600 13px ${TXT}`, INK, m);
  big(c, d.name, x, 49, 23.5, m, INK);
  const A3 = ageLines(c, d, 17, 13, m, false); let y = 52; for (const [t, f, st] of A3.slice(0, 3)) { y += st; word(c, t, x, y, f, S.ink(x + 40, y - 5), m); }
  // the fact, in the basement rock
  const ff = `600 13px ${TXT}`, W = wrap(c, d.fact, ff, m).slice(0, 4), y0 = W.length > 3 ? h - 60.5 : h - 49;
  W.forEach((t, i) => word(c, t, x, y0 + i * 15, ff, CREAM, m));
}

;return { GROUND, small, medium, large, tall, front, places };
  })();
  // The nearest frame, centered in this size. On a wider device a few points of ground show at its sides.
  const fit = (w, h) => {
    const [name, W, H] = w > 1.5 * h ? ["medium", 342, 162] : h > 1.3 * w ? ["tall", 342, 554] : w < 250 ? ["small", 162, 162] : ["large", 342, 358];
    const k = Math.min(w / W, h / H);
    return { name, W, H, k, left: (w - W * k) / 2, top: (h - H * k) / 2 };
  };
  return {
    GROUND: art.GROUND,
    picture(c, w, h, d) {
      const { name, W, H, k, left, top } = fit(w, h);
      c.fillStyle = art.GROUND;
      c.fillRect(0, 0, w, h);
      c.transform(k, 0, 0, k, left, top);
      art[name](c, W, H, d);
    },
    front(c, w, h, d) {
      const { name, k, left, top } = fit(w, h);
      c.transform(k, 0, 0, k, left, top);
      art.front(c, name, d);
    },
    places(ctx, d) {
      const { name, k, left, top } = fit(ctx.width, ctx.height);
      return art.places(name, d).map(({ x, y, w, h, ...rest }) => ({ ...rest, offset: { x: left + x * k, y: top + y * k }, width: w * k, height: h * k }));
    },
  };
})();
