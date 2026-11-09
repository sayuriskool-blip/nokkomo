// Shared helpers for the Noki shorts. Every video loads this after gsap.
// Characters are the Noki kit's own pose images (assets/chars, 2x upscaled), never redrawn.
window.NK = (() => {
  // w,h image size; fx centre of the feet; b lowest painted row; t highest painted row
  const META = {
    "noki-front": { w: 580, h: 752, fx: 289.5, b: 731, t: 20 }, "noki-wave": { w: 566, h: 732, fx: 292.0, b: 711, t: 19 },
    "noki-laugh": { w: 520, h: 734, fx: 247.0, b: 713, t: 21 }, "noki-surprised": { w: 496, h: 728, fx: 255.0, b: 707, t: 19 },
    "noki-side": { w: 522, h: 752, fx: 298.0, b: 730, t: 19 }, "noki-three-quarter": { w: 498, h: 762, fx: 231.5, b: 741, t: 19 },
    // new expressions drawn as edits of the kit front pose (same size and feet as noki-front)
    "noki-dry-mouth": { w: 580, h: 752, fx: 289.5, b: 731, t: 20 }, "noki-parched": { w: 580, h: 752, fx: 289.5, b: 731, t: 20 }, "noki-tired": { w: 580, h: 752, fx: 289.5, b: 731, t: 20 },
    "grandma-neutral": { w: 556, h: 728, fx: 277.0, b: 707, t: 19 }, "grandma-front": { w: 586, h: 776, fx: 293.5, b: 755, t: 11 },
    "grandma-laugh": { w: 550, h: 728, fx: 274.0, b: 706, t: 20 }, "grandma-surprised": { w: 556, h: 740, fx: 276.5, b: 719, t: 21 },
    "grandma-skeptical": { w: 542, h: 722, fx: 262.0, b: 700, t: 21 },
    "grandpa-neutral": { w: 554, h: 738, fx: 277.0, b: 717, t: 19 }, "grandpa-front": { w: 582, h: 778, fx: 291.0, b: 756, t: 9 },
    "grandpa-laugh": { w: 522, h: 726, fx: 246.0, b: 706, t: 21 }, "grandpa-surprised": { w: 552, h: 740, fx: 275.5, b: 719, t: 21 },
    "grandpa-asleep": { w: 620, h: 726, fx: 345.0, b: 705, t: 20 },
    "grandpa-dry-mouth": { w: 552, h: 740, fx: 275.5, b: 719, t: 21 }, // edit of grandpa-surprised
    "grandma-dry-mouth": { w: 556, h: 740, fx: 276.5, b: 719, t: 21 }, // edit of grandma-surprised
    // side (walking) poses, 2x LANCZOS like the rest; fx = body centre, matching noki-side
    "grandpa-side": { w: 530, h: 764, fx: 305.0, b: 743, t: 16 }, "grandma-side": { w: 556, h: 762, fx: 321.0, b: 741, t: 20 },
  };

  let seed = 7;
  const rand = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;
  const seedRand = (s) => { seed = s; };
  const $ = (id) => document.getElementById(id);
  const el = (tag, cls, parent, style = {}, html = "") => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    Object.assign(e.style, style);
    if (html) e.innerHTML = html;
    (typeof parent === "string" ? $(parent) : parent).appendChild(e);
    return e;
  };

  // Place one character's poses, all lined up on the same feet point. Returns a handle with geometry helpers.
  function place(parentId, char, poses, { prefix, scale, x, foot, mirror = false, first }) {
    const box = el("div", "char", parentId, { position: "absolute", left: "0", top: "0", width: "1080px", height: "1920px", transformOrigin: `${x}px ${foot}px` });
    box.id = prefix;
    poses.forEach((p) => {
      const M = META[`${char}-${p}`];
      const fx = mirror ? M.w - M.fx : M.fx;
      const img = el("img", "pose", box, { width: `${M.w * scale}px`, height: `${M.h * scale}px`, left: `${x - fx * scale}px`, top: `${foot - M.b * scale}px` });
      img.id = `${prefix}-${p}`;
      img.src = `assets/chars/${char}-${p}.png`;
      img.alt = "";
      if (mirror) img.style.transform = "scaleX(-1)";
      if (p !== (first || poses[0])) gsap.set(img, { opacity: 0 });
    });
    const geo = (p) => {
      const M = META[`${char}-${p}`];
      const top = foot - (M.b - M.t) * scale;
      return { top, beak: [x, top + 0.49 * (M.b - M.t) * scale], head: [x, top + 0.3 * (M.b - M.t) * scale], height: (M.b - M.t) * scale };
    };
    return { box, poses, prefix, geo, x, foot };
  }

  // Switch to one pose at time t (others hidden).
  function pose(tl, who, name, t) {
    who.poses.forEach((p) => tl.set(`#${who.prefix}-${p}`, { opacity: p === name ? 1 : 0 }, t));
  }

  function hop(tl, who, t, h = 60, times = 1) {
    tl.to(who.box, { y: -h, duration: 0.14, yoyo: true, repeat: times * 2 - 1, ease: "sine.out" }, t);
  }
  function wiggle(tl, target, t, n = 6, deg = 4, step = 0.09) {
    for (let i = 0; i < n; i++) tl.to(target, { rotation: i % 2 ? -deg : deg, duration: step, ease: "sine.inOut" }, t + i * step);
    tl.to(target, { rotation: 0, duration: step }, t + n * step);
  }
  function shake(tl, target, t, n = 8, amp = 16, step = 0.05) {
    for (let i = 0; i < n; i++) tl.to(target, { x: i % 2 ? -amp : amp, y: i % 2 ? amp * 0.5 : -amp * 0.5, duration: step, ease: "none" }, t + i * step);
    tl.to(target, { x: 0, y: 0, duration: step }, t + n * step);
  }

  const bottle = (parentId, flavor, x, y, w = 150) =>
    el("div", "bottle", parentId, { left: `${x}px`, top: `${y}px`, width: `${w}px`, height: `${w * 1.752}px` }, `<img src="assets/brand/bottle-${flavor}.png" alt="Nokkomo ${flavor} bottle" />`);

  const mint = (parentId) => { const m = el("div", "mint", parentId); gsap.set(m, { opacity: 0 }); return m; };
  // white oval mint flips from `from` to `to` (both centre points), arcing up to peakY
  function mintArc(tl, m, from, to, t, peakY, dur = 0.42) {
    tl.set(m, { x: from[0] - 23, y: from[1] - 17, rotation: 0 }, t);
    tl.to(m, { opacity: 1, duration: 0.03 }, t);
    tl.to(m, { x: to[0] - 23, rotation: 540, duration: dur, ease: "none" }, t);
    tl.to(m, { y: peakY, duration: dur / 2, ease: "power2.out" }, t);
    tl.to(m, { y: to[1] - 17, duration: dur / 2, ease: "power2.in" }, t + dur / 2);
    tl.to(m, { opacity: 0, duration: 0.03 }, t + dur);
  }

  const SPARK = `<svg viewBox="0 0 40 40"><path d="M20 0 L24 16 L40 20 L24 24 L20 40 L16 24 L0 20 L16 16Z" fill="#ffd23f" stroke="#8a6a10" stroke-width="2"/></svg>`;
  const sparkles = (parentId, pts) => pts.map(([x, y]) => { const s = el("div", "spark", parentId, { left: `${x}px`, top: `${y}px` }, SPARK); gsap.set(s, { opacity: 0 }); return s; });
  function sparkleIn(tl, els, t, hold = 0.6) {
    els.forEach((s, i) => {
      tl.fromTo(s, { opacity: 0, scale: 0, rotation: 0 }, { opacity: 1, scale: 1.3, rotation: 90, duration: 0.3, ease: "back.out(2)", immediateRender: false }, t + i * 0.04);
      tl.to(s, { opacity: 0, scale: 0.4, duration: 0.2 }, t + hold + i * 0.03);
    });
  }

  // fizz bubbles: pop out from (cx,cy) then rise away
  function bubbles(parentId, cx, cy, n, { spread = 260, rmin = 20, rmax = 55 } = {}) {
    return Array.from({ length: n }, (_, i) => {
      const a = (i / n) * Math.PI * 2 + rand() * 0.4, d = spread * (0.45 + rand() * 0.6), r = rmin + rand() * (rmax - rmin);
      const b = el("div", i % 3 === 1 ? "bubble pk" : "bubble", parentId, { left: `${cx - r}px`, top: `${cy - r}px`, width: `${r * 2}px`, height: `${r * 2}px` });
      gsap.set(b, { opacity: 0 });
      return { el: b, dx: Math.cos(a) * d, dy: Math.sin(a) * d * 0.85, rise: 700 + rand() * 600 };
    });
  }
  function burst(tl, list, t, life = 1.5) {
    list.forEach(({ el: b, dx, dy, rise }, i) => {
      const s = t + (i % 6) * 0.025;
      tl.fromTo(b, { opacity: 0, scale: 0.2, x: 0, y: 0 }, { opacity: 1, scale: 1, x: dx, y: dy, duration: 0.4, ease: "power3.out", immediateRender: false }, s);
      tl.to(b, { y: dy - rise, duration: life, ease: "power1.in" }, s + 0.4);
      tl.to(b, { opacity: 0, duration: 0.3 }, s + 0.25 + life);
    });
  }

  function rays(parentId, cx, cy, color = "#ffffff", alpha = 0.32) {
    const R = 1500;
    const polys = Array.from({ length: 18 }, (_, i) => {
      const a0 = (i / 18) * Math.PI * 2, a1 = a0 + Math.PI / 18;
      return `<polygon points="${R},${R} ${R + R * Math.cos(a0)},${R + R * Math.sin(a0)} ${R + R * Math.cos(a1)},${R + R * Math.sin(a1)}" fill="${color}" opacity="${alpha}"/>`;
    }).join("");
    const r = el("div", "rays", parentId, { left: `${cx - R}px`, top: `${cy - R}px`, width: `${2 * R}px`, height: `${2 * R}px` }, `<svg viewBox="0 0 ${2 * R} ${2 * R}">${polys}</svg>`);
    gsap.set(r, { opacity: 0, transformOrigin: "50% 50%" });
    return r;
  }
  function raysOn(tl, r, t, dur = 1.8) {
    tl.fromTo(r, { opacity: 0, rotation: 0 }, { opacity: 1, duration: 0.15, immediateRender: false }, t);
    tl.to(r, { rotation: 45, duration: dur + 0.4, ease: "none" }, t);
    tl.to(r, { opacity: 0, duration: 0.4 }, t + dur);
  }
  function flash(tl, f, t, peak = 0.85) {
    tl.fromTo(f, { opacity: peak }, { opacity: 0, duration: 0.3, immediateRender: false }, t);
  }

  function dots(parentId, n = 22, light = true) {
    for (let i = 0; i < n; i++) {
      const r = 14 + rand() * 48;
      el("div", i % 3 === 0 ? "dot dk" : "dot", parentId, { left: `${rand() * 1080 - r}px`, top: `${rand() * 1920 - r}px`, width: `${r * 2}px`, height: `${r * 2}px`, opacity: light ? 1 : 0.5 });
    }
  }

  // FIZZ! word pop
  function word(tl, w, t, hold = 1.2) {
    tl.fromTo(w, { opacity: 0, scale: 0.3, rotation: -14, transformOrigin: "50% 50%" }, { opacity: 1, scale: 1, rotation: -6, duration: 0.25, ease: "back.out(3)", immediateRender: false }, t);
    tl.to(w, { opacity: 0, scale: 1.2, duration: 0.2 }, t + hold);
  }
  function say(tl, s, t, hold = 1.0, origin = "15% 100%") {
    tl.fromTo(s, { opacity: 0, scale: 0.4, transformOrigin: origin }, { opacity: 1, scale: 1, duration: 0.22, ease: "back.out(2.6)", immediateRender: false }, t);
    tl.to(s, { opacity: 0, duration: 0.15 }, t + hold);
  }

  // logo + handle end tag
  function endTag(tl, t) {
    tl.fromTo("#logo", { scale: 0.3, rotation: -25, opacity: 0 }, { scale: 1, rotation: 0, opacity: 1, duration: 0.4, ease: "back.out(1.8)", immediateRender: false }, t);
    tl.fromTo("#handle", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.25, immediateRender: false }, t + 0.15);
  }

  // Seamless loop (BRIEF.md "Profile grid and seamless loop"). Call last, once the whole timeline is built:
  // from t, everything the timeline animates tweens back to its frame-0 value (pose images swap at `swap`),
  // so the last frame equals the first. Frame-0 values are read from the timeline itself, so they can't drift.
  // Tweens still running after t override it: end wiggles/hops by t. `skip` = selectors you return by hand
  // (e.g. a clock hand that should spin forward to 1440 instead of rewinding to 0).
  // Captions are clips: fade the payoff caption out yourself and add a copy of caption 1 as a clip at the end.
  function loopBack(tl, t, dur = 0.42, { skip = [], swap = t + dur * 0.5, ease = "power3.inOut" } = {}) {
    const KEYS = ["x", "y", "xPercent", "yPercent", "scaleX", "scaleY", "rotation", "opacity", "filter", "backgroundColor", "strokeDashoffset"];
    const IDENT = { sepia: 0, grayscale: 0, invert: 0, blur: "0px", saturate: 1, brightness: 1, contrast: 1, "hue-rotate": "0deg" };
    const skipped = new Set(skip.flatMap((s) => (typeof s === "string" ? [...document.querySelectorAll(s)] : [s])));
    const anim = new Map();
    tl.getChildren(true, true, false).forEach((tw) => {
      const v = tw.vars;
      tw.targets().forEach((e) => {
        if (!(e instanceof Element) || skipped.has(e)) return;
        const a = anim.get(e) || { keys: new Set(), attrs: new Set(), origin: false, filter: null };
        Object.keys(v).forEach((k) => {
          if (k === "scale") { a.keys.add("scaleX"); a.keys.add("scaleY"); }
          else if (KEYS.includes(k)) a.keys.add(k);
          else if (k === "attr") Object.keys(v.attr).forEach((n) => a.attrs.add(n));
          else if (k === "transformOrigin") a.origin = true;
          if (k === "filter") a.filter = v.filter;
        });
        anim.set(e, a);
      });
    });
    tl.totalTime(0.001, true); tl.totalTime(0, true); // render the frame-0 state, then read it
    const start = [...anim].map(([e, a]) => {
      const s = {};
      a.keys.forEach((k) => (s[k] = gsap.getProperty(e, k)));
      // "none" can't be tweened to; use the same filter functions at their identity values
      if (a.keys.has("filter") && (!s.filter || s.filter === "none") && a.filter) s.filter = a.filter.replace(/([a-z-]+)\([^)]*\)/g, (m, f) => `${f}(${IDENT[f] ?? 0})`);
      const at = {};
      a.attrs.forEach((n) => (at[n] = e.getAttribute(n)));
      return { e, s, at, origin: a.origin ? gsap.getProperty(e, "transformOrigin") : null };
    });
    start.forEach(({ e, s, at, origin }) => {
      if (e.classList.contains("pose")) { tl.set(e, { opacity: s.opacity }, swap); return; }
      if (origin) tl.set(e, { transformOrigin: origin }, t);
      const to = { ...s, duration: dur, ease };
      if (Object.keys(at).length) to.attr = at;
      tl.to(e, to, t);
    });
  }

  return { META, rand, seedRand, $, el, place, pose, hop, wiggle, shake, bottle, mint, mintArc, sparkles, sparkleIn, bubbles, burst, rays, raysOn, flash, dots, word, say, endTag, loopBack };
})();
