// Interactive figures of the report. DATA and IMG are defined by the page before this script.
"use strict";

const SVG_NS = "http://www.w3.org/2000/svg";
const TEAL = "#008c7e", TEAL_LIGHT = "#a9d6d0", RUST = "#b0471f", BAND = "#e3efec", MUTED = "#575757", RULE = "#c9c9c9", INK = "#20201f";

function svg(tag, attrs, parent, text) {
  const e = document.createElementNS(SVG_NS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  if (text !== undefined) e.textContent = text;
  if (parent) parent.appendChild(e);
  return e;
}

function html(tag, attrs, parent, text) {
  const e = document.createElement(tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  if (text !== undefined) e.textContent = text;
  if (parent) parent.appendChild(e);
  return e;
}

function bc(se) {
  return `${312 - se}/${311 - se} BC`;
}

// ---------- photos ----------

function setUpPhotos() {
  for (const img of document.querySelectorAll("img[data-img]")) {
    img.src = IMG[img.dataset.img];
    img.addEventListener("click", () => openPhoto(img));
  }
}

function openPhoto(img) {
  const box = html("div", { class: "lightbox", role: "dialog", "aria-label": img.alt }, document.body);
  html("img", { src: img.src, alt: img.alt }, box);
  html("p", {}, box, img.alt + " (select to close)");
  const close = () => box.remove();
  box.addEventListener("click", close);
  document.addEventListener("keydown", function onKey(ev) {
    if (ev.key === "Escape") { close(); document.removeEventListener("keydown", onKey); }
  });
}

// ---------- figure 1: the Lunar Six ----------

const SIX = [
  { name: "sunset to moonset", sign: "NA", day: "Day 1", sun: 180, moon: 166,
    text: "The new crescent. The Sun sets, and the thin Moon is still above the western horizon. The scribe measures the time until the Moon sets.",
    quote: "Month XI, the 1st, sunset to moonset: 22° 50'" },
  { name: "moonset to sunrise", sign: "ŠÚ", day: "About day 13", sun: -14, moon: 180,
    text: "Just before full moon. The Moon sets in the west before the Sun rises in the east. The scribe measures the time from moonset to sunrise.",
    quote: "The 13th, moonset to sunrise: 6° 20'" },
  { name: "sunrise to moonset", sign: "NA", day: "About day 14", sun: 0, moon: 166,
    text: "Just after full moon. The Sun rises, and the Moon is still above the western horizon. The scribe measures the time until the Moon sets.",
    quote: "The 14th, sunrise to moonset: 4° 20'" },
  { name: "moonrise to sunset", sign: "ME", day: "About day 14", sun: 166, moon: 0,
    text: "Just before full moon. The Moon rises in the east before the Sun sets in the west. The scribe measures the time from moonrise to sunset.",
    quote: "The 14th, moonrise to sunset: 12° 50'" },
  { name: "sunset to moonrise", sign: "GE₆", day: "About day 15", sun: 180, moon: -14,
    text: "Just after full moon. The Sun sets, and the Moon is still below the eastern horizon. The scribe measures the time until the Moon rises.",
    quote: "The 15th, sunset to moonrise: 9° 20'" },
  { name: "moonrise to sunrise", sign: "KUR", day: "About day 27", sun: -14, moon: 0,
    text: "The last crescent. The thin Moon rises in the east shortly before the Sun. The scribe measures the time from moonrise to sunrise.",
    quote: "The 27th, moonrise to sunrise: 12° 50'" },
];

function lunarSix(root) {
  const cx = 260, cy = 150, r = 120;
  const pos = (deg) => [cx - r * Math.cos(deg * Math.PI / 180), cy - r * Math.sin(deg * Math.PI / 180)];
  const buttons = html("div", { class: "choices", role: "group", "aria-label": "The six intervals" }, root);
  const pic = svg("svg", { viewBox: "0 0 520 232", role: "img" }, root);
  const note = html("p", { class: "readout", "aria-live": "polite" }, root);
  const quote = html("p", { class: "quote" }, root);

  svg("path", { d: `M ${cx - r} ${cy} A ${r} ${r} 0 0 1 ${cx + r} ${cy}`, fill: "none", stroke: RULE, "stroke-width": 1.5 }, pic);
  svg("path", { d: `M ${cx - r} ${cy} A ${r} ${r} 0 0 0 ${cx + r} ${cy}`, fill: "none", stroke: RULE, "stroke-width": 1.5, "stroke-dasharray": "3 5" }, pic);
  svg("line", { x1: 40, y1: cy, x2: 480, y2: cy, stroke: INK, "stroke-width": 1.5 }, pic);
  svg("text", { x: 42, y: cy - 8, fill: MUTED }, pic, "east");
  svg("text", { x: 478, y: cy - 8, "text-anchor": "end", fill: MUTED }, pic, "west");
  svg("text", { x: cx, y: cy - r - 10, "text-anchor": "middle", fill: MUTED }, pic, "the sky, as seen when you face south");
  svg("text", { x: cx, y: cy + 22, "text-anchor": "middle", fill: MUTED }, pic, "below the horizon");
  const gap = svg("path", { fill: "none", stroke: TEAL, "stroke-width": 6, "stroke-linecap": "round" }, pic);
  const gapLabel = svg("text", { fill: TEAL, "font-weight": 600 }, pic, "the interval");
  const sun = svg("g", {}, pic);
  svg("circle", { r: 13, fill: "#e9a93a", stroke: "#fff", "stroke-width": 2 }, sun);
  const sunLabel = svg("text", { fill: INK }, pic, "Sun");
  const moon = svg("g", {}, pic);
  svg("circle", { r: 11, fill: "#f4f1e8", stroke: INK, "stroke-width": 1.5 }, moon);
  const moonLabel = svg("text", { fill: INK }, pic, "Moon");

  function show(i) {
    const c = SIX[i];
    [...buttons.children].forEach((b, k) => b.setAttribute("aria-pressed", k === i ? "true" : "false"));
    const [sx, sy] = pos(c.sun), [mx, my] = pos(c.moon);
    sun.setAttribute("transform", `translate(${sx} ${sy})`);
    moon.setAttribute("transform", `translate(${mx} ${my})`);
    // Each name sits outside the circle, on the line from the centre through the body.
    const place = (label, deg) => {
      const rad = deg * Math.PI / 180;
      label.setAttribute("x", cx - (r + 24) * Math.cos(rad));
      // A name on the horizon line moves below it, so that the line does not cross the name.
      label.setAttribute("y", cy - (r + 24) * Math.sin(rad) + (deg % 180 === 0 ? 18 : 4));
      label.setAttribute("text-anchor", deg > 90 ? "start" : "end");
    };
    place(sunLabel, c.sun);
    place(moonLabel, c.moon);
    // The interval is the arc between the body that is off the horizon and the horizon that it moves to.
    const off = c.sun % 180 !== 0 ? c.sun : c.moon;
    const edge = off > 90 ? 180 : 0;
    const [ax, ay] = pos(off), [bx, by] = pos(edge);
    // A body moves from east to west, which is clockwise in this drawing.
    gap.setAttribute("d", `M ${ax} ${ay} A ${r} ${r} 0 0 1 ${bx} ${by}`);
    const east = edge === 0;
    gapLabel.setAttribute("x", east ? cx - r + 30 : cx + r - 30);
    gapLabel.setAttribute("y", off < 0 ? cy + 42 : cy - 30);
    gapLabel.setAttribute("text-anchor", east ? "start" : "end");
    note.textContent = `${c.day}: ${c.name}. ${c.text}`;
    quote.textContent = `On a tablet: "${c.quote}"`;
  }

  SIX.forEach((c, i) => {
    const b = html("button", { type: "button" }, buttons);
    html("b", {}, b, c.sign);
    html("span", {}, b, " " + c.name);
    b.addEventListener("click", () => show(i));
  });
  show(0);
}

// ---------- figure 2: try a year ----------

function explorer(root) {
  const ids = Object.keys(DATA.fragments);
  const state = { id: ids.includes("X600165") ? "X600165" : ids[0], year: 0 };
  const W = 720, H = 150, L = 8, R = 712, FLOOR = -30;

  const tabs = html("div", { class: "choices", role: "group", "aria-label": "Fragment" }, root);
  const readout = html("p", { class: "readout", "aria-live": "polite" }, root);
  const bars = svg("svg", { viewBox: `0 0 ${W} ${H + 50}`, role: "img", "aria-label": "Score of each candidate goal year" }, root);
  const tools = html("div", { class: "choices" }, root);
  const lower = html("div", { class: "split" }, root);
  const scatter = svg("svg", { viewBox: "0 0 360 360", role: "img", "aria-label": "Value on the tablet against computed value" }, lower);
  const side = html("div", { class: "side" }, lower);
  const photo = html("img", { alt: "" }, side);
  const key = html("p", { class: "key" }, side);
  key.innerHTML = `<span class="dot" style="background:${TEAL}"></span> within 3° of the computed value<br><span class="dot" style="background:${RUST}"></span> more than 3° from it`;

  const frag = () => DATA.fragments[state.id];
  const x = (year) => L + (year - 50) / 210 * (R - L);
  const ranked = () => frag().scores.map((s, i) => [s, frag().first + i]).sort((a, b) => b[0] - a[0]);

  function drawBars(hover) {
    bars.replaceChildren();
    const f = frag();
    svg("line", { x1: L, y1: H, x2: R, y2: H, stroke: RULE }, bars);
    f.scores.forEach((s, i) => {
      const year = f.first + i;
      const h = Math.max(2, (Math.max(s, FLOOR) - FLOOR) / -FLOOR * (H - 26));
      const chosen = year === state.year;
      svg("rect", { x: x(year) - 1.2, y: H - h, width: 2.4, height: h, fill: chosen ? RUST : year === f.goal ? TEAL : year === hover ? MUTED : TEAL_LIGHT }, bars);
    });
    const mark = (year, label, color) => {
      const s = f.scores[year - f.first];
      const top = H - Math.max(2, (Math.max(s, FLOOR) - FLOOR) / -FLOOR * (H - 26));
      const anchor = year > 215 ? "end" : year < 95 ? "start" : "middle";
      svg("text", { x: x(year), y: top - 6, "text-anchor": anchor, fill: color, "font-weight": 600 }, bars, label);
    };
    mark(f.goal, `SE ${f.goal} · ${bc(f.goal)}`, TEAL);
    if (state.year !== f.goal) mark(state.year, `SE ${state.year} · ${bc(state.year)}`, RUST);
    for (let year = 50; year <= 260; year += 30) {
      const anchor = year === 50 ? "start" : year === 260 ? "end" : "middle";
      svg("text", { x: x(year), y: H + 16, "text-anchor": anchor, fill: INK }, bars, `SE ${year}`);
      svg("text", { x: x(year), y: H + 30, "text-anchor": anchor, fill: MUTED }, bars, `${312 - year} BC`);
    }
    svg("text", { x: W / 2, y: H + 46, "text-anchor": "middle", fill: MUTED }, bars, "candidate goal year (select a bar)");
    const pad = svg("rect", { x: 0, y: 0, width: W, height: H, fill: "transparent", style: "cursor:pointer" }, bars);
    const yearAt = (ev) => {
      const box = bars.getBoundingClientRect();
      const px = (ev.clientX - box.left) / box.width * W;
      return Math.min(260, Math.max(50, Math.round(50 + (px - L) / (R - L) * 210)));
    };
    pad.addEventListener("mousemove", (ev) => { const y = yearAt(ev); if (y !== hover) drawBars(y); describe(y); });
    pad.addEventListener("mouseleave", () => { drawBars(); describe(); });
    pad.addEventListener("click", (ev) => select(yearAt(ev)));
  }

  function fitOf(year) {
    const rows = frag().fits[year];
    if (!rows) return null;
    return { rows, good: rows.filter((r) => Math.abs(r[1] - r[2]) <= 3).length };
  }

  function describe(hover) {
    const f = frag();
    const year = hover || state.year;
    const s = f.scores[year - f.first];
    const fit = fitOf(year);
    const place = year === f.goal ? "the best score" : `score ${(-s).toFixed(1)} below the best`;
    const count = fit ? `${fit.good} of ${fit.rows.length} intervals within 3°` : "the months of the fragment do not fit this year";
    readout.textContent = `${f.museum}, goal year SE ${year} (${bc(year)}): ${count}; ${place}.`;
  }

  function drawScatter() {
    scatter.replaceChildren();
    const x0 = 48, y0 = 312, size = 290, top = 30;
    const px = (v) => x0 + Math.min(Math.max(v, 0), top) / top * size;
    const py = (v) => y0 - Math.min(Math.max(v, 0), top) / top * size;
    svg("polygon", { points: `${px(0)},${py(3)} ${px(27)},${py(30)} ${px(30)},${py(30)} ${px(30)},${py(27)} ${px(3)},${py(0)} ${px(0)},${py(0)}`, fill: BAND }, scatter);
    for (let v = 0; v <= 30; v += 10) {
      svg("line", { x1: px(v), y1: py(0), x2: px(v), y2: py(30), stroke: RULE, "stroke-width": 0.6 }, scatter);
      svg("line", { x1: px(0), y1: py(v), x2: px(30), y2: py(v), stroke: RULE, "stroke-width": 0.6 }, scatter);
      svg("text", { x: px(v), y: y0 + 16, "text-anchor": "middle", fill: MUTED }, scatter, `${v}°`);
      svg("text", { x: x0 - 8, y: py(v) + 4, "text-anchor": "end", fill: MUTED }, scatter, `${v}°`);
    }
    svg("line", { x1: px(0), y1: py(0), x2: px(30), y2: py(30), stroke: MUTED }, scatter);
    svg("text", { x: x0 + size / 2, y: y0 + 36, "text-anchor": "middle", fill: INK }, scatter, "value on the tablet");
    svg("text", { transform: `translate(12 ${y0 - size / 2}) rotate(-90)`, "text-anchor": "middle", fill: INK }, scatter, "computed value");
    const fit = fitOf(state.year);
    if (!fit) {
      svg("text", { x: x0 + size / 2, y: y0 - size / 2, "text-anchor": "middle", fill: MUTED }, scatter, "No fit for this year");
      return;
    }
    for (const [kind, text, computed] of fit.rows) {
      const good = Math.abs(text - computed) <= 3;
      const dot = svg("circle", { cx: px(text), cy: py(computed), r: 5, fill: good ? TEAL : RUST, stroke: "#fff", "stroke-width": 1.5 }, scatter);
      svg("title", {}, dot, `${DATA.kinds[kind]}: tablet ${text.toFixed(1)}°, computed ${computed.toFixed(1)}°`);
    }
  }

  function select(year) {
    state.year = year;
    drawBars();
    drawScatter();
    describe();
  }

  function choose(id) {
    state.id = id;
    [...tabs.children].forEach((b) => b.setAttribute("aria-pressed", b.dataset.id === id ? "true" : "false"));
    photo.src = IMG[`ebl_${frag().museum.replace(" ", ".")}.jpg`] || "";
    photo.alt = `The fragment ${frag().museum}`;
    select(frag().goal);
  }

  for (const id of ids) {
    const b = html("button", { type: "button", "data-id": id }, tabs, DATA.fragments[id].museum);
    b.addEventListener("click", () => choose(id));
  }
  const tool = (label, fn) => html("button", { type: "button" }, tools, label).addEventListener("click", fn);
  tool("Best year", () => select(ranked()[0][1]));
  tool("Second best", () => select(ranked()[1][1]));
  tool("Third best", () => select(ranked()[2][1]));
  tool("← one year earlier", () => select(Math.max(50, state.year - 1)));
  tool("one year later →", () => select(Math.min(260, state.year + 1)));
  root.chooseFragment = choose;
  choose(state.id);
}

// ---------- figure 3: when to trust a result ----------

function validation(root) {
  const W = 720, L = 150, R = 700, CAP = 15, BIN = 0.5;
  const rows = [["tablets", "Whole dated tablets"], ["pieces", "Two-month pieces"], ["crossfit", "Pieces, stricter test"]];
  const names = { tablets: "whole tablets", pieces: "pieces", crossfit: "pieces in the stricter test" };
  const last = 120 + (rows.length - 1) * 135;
  const control = html("label", { class: "slider" }, root);
  html("span", {}, control, "Claim a year when the margin is at least ");
  const out = html("b", {}, control, "5");
  const slider = html("input", { type: "range", min: 0, max: 10, step: 0.5, value: 5, "aria-label": "Smallest margin for a claim" }, control);
  const readout = html("p", { class: "readout", "aria-live": "polite" }, root);
  const pic = svg("svg", { viewBox: `0 0 ${W} ${120 + 2 * 135 + 60}`, role: "img", "aria-label": "Right and wrong goal years of dated tablets, by margin" }, root);
  const x = (m) => L + Math.min(m, CAP + BIN) / (CAP + 2 * BIN) * (R - L);

  function draw() {
    const limit = Number(slider.value);
    out.textContent = limit.toFixed(1).replace(".0", "");
    pic.replaceChildren();
    const parts = [];
    rows.forEach(([key, title], k) => {
      const base = 120 + k * 135;
      const items = DATA.validation[key];
      const bins = new Map();
      for (const [m, right] of items) {
        const b = Math.min(Math.floor(m / BIN), CAP / BIN);
        if (!bins.has(b)) bins.set(b, [0, 0]);
        bins.get(b)[right ? 0 : 1] += 1;
      }
      const tallest = Math.max(...[...bins.values()].map(([a, c]) => a + c));
      const step = Math.min(9, 100 / tallest);
      svg("text", { x: 8, y: base - 40, fill: INK, "font-weight": 600 }, pic, title);
      svg("line", { x1: L, y1: base, x2: R, y2: base, stroke: RULE }, pic);
      for (const [b, [right, wrong]] of bins) {
        for (let i = 0; i < right + wrong; i++) {
          const isRight = i < right;
          const on = b * BIN >= limit;
          svg("circle", { cx: x(b * BIN + BIN / 2), cy: base - 5 - i * step, r: Math.min(3.6, step / 2), fill: isRight ? TEAL : RUST, opacity: on ? 1 : 0.28 }, pic);
        }
      }
      const kept = items.filter(([m]) => m >= limit);
      const good = kept.filter(([, right]) => right).length;
      svg("text", { x: 8, y: base - 22, fill: MUTED }, pic, `${good} of ${kept.length} right`);
      parts.push(`${good} of ${kept.length} ${names[key]}`);
    });
    const base = last;
    for (let m = 0; m <= CAP; m += 5) svg("text", { x: x(m), y: base + 18, "text-anchor": "middle", fill: MUTED }, pic, m === CAP ? "15 or more" : String(m));
    svg("text", { x: (L + R) / 2, y: base + 38, "text-anchor": "middle", fill: INK }, pic, "margin (best score minus second-best score)");
    svg("line", { x1: x(limit), y1: 12, x2: x(limit), y2: base, stroke: INK, "stroke-width": 1.2 }, pic);
    svg("text", { x: x(limit) + 6, y: 22, fill: INK }, pic, "claims start here");
    svg("circle", { cx: 12, cy: last + 52, r: 4, fill: TEAL }, pic);
    svg("text", { x: 22, y: last + 56, fill: INK }, pic, "right goal year");
    svg("circle", { cx: 132, cy: last + 52, r: 4, fill: RUST }, pic);
    svg("text", { x: 142, y: last + 56, fill: INK }, pic, "wrong goal year");
    readout.textContent = `With a margin of ${out.textContent} or more, the program finds the right year for ${parts.join(", ")}.`;
  }

  slider.addEventListener("input", draw);
  draw();
}

// ---------- start ----------

function start() {
  setUpPhotos();
  lunarSix(document.getElementById("fig-six"));
  const ex = document.getElementById("fig-explorer");
  explorer(ex);
  validation(document.getElementById("fig-validation"));
  for (const card of document.querySelectorAll("[data-fragment]")) {
    card.addEventListener("click", (ev) => {
      if (ev.target.tagName === "IMG") return;
      ex.chooseFragment(card.dataset.fragment);
      if (ex.scrollIntoView) ex.scrollIntoView({ behavior: "smooth" });
    });
  }
}

if (typeof document !== "undefined") document.addEventListener("DOMContentLoaded", start);
