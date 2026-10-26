      // ---------- penguin expression + outfit switching ----------
      // Eyes and beaks are traced from the Halloween and pink-background ads; outfits sit on top.
      const GROUPS = ["#ev-worried", "#ev-open", "#ev-grin", "#ev-yell", "#ev-closed", "#ev-laugh", "#ev-wink", "#ev-sparkle", "#ev-tired", "#ev-spiral",
        "#bk-worried", "#bk-smile", "#bk-open", "#bk-yell", "#bk-grin", "#bk-laugh",
        "#tuft", "#tuft-slick", "#o-date", "#o-finals", "#o-speech", "#o-flight", "#o-seatback", "#o-pool", "#o-poolback",
        "#rose", "#pencil", "#mintHold", "#sweat", "#hearts", "#qmarks", "#bang", "#zz", "#sparkles"];
      function look(t, on) {
        GROUPS.forEach((g) => tl.set(g, { opacity: on.includes(g) ? 1 : 0 }, t));
      }
      function hop(t, h) {
        tl.to("#pMove", { y: -h, duration: 0.12, ease: "power2.out" }, t);
        tl.to("#pMove", { y: 0, duration: 0.12, ease: "power2.in" }, t + 0.12);
        tl.to("#pShadow", { scale: 0.7, opacity: 0.6, duration: 0.12, ease: "power2.out" }, t);
        tl.to("#pShadow", { scale: 1, opacity: 1, duration: 0.12, ease: "power2.in" }, t + 0.12);
        tl.to("#pSquash", { scaleY: 0.86, scaleX: 1.1, duration: 0.05, ease: "power2.out" }, t + 0.24);
        tl.to("#pSquash", { scaleY: 1, scaleX: 1, duration: 0.14, ease: "back.out(3)" }, t + 0.29);
      }
      function poof(t, seed) {
        tl.fromTo(makePoof(seed), { scale: 0.85, opacity: 1, transformOrigin: `${PX}px ${PY}px` },
          { scale: 1.35, opacity: 0, duration: 0.32, ease: "power2.out", immediateRender: false }, t);
      }
      function pop(sel, t, origin) {
        tl.fromTo(sel, { scale: 0.4, svgOrigin: origin }, { scale: 1, duration: 0.26, ease: "back.out(3)", svgOrigin: origin }, t);
      }
      function squash(t) {
        tl.to("#pSquash", { scaleY: 0.88, scaleX: 1.08, duration: 0.05, ease: "power2.out" }, t);
        tl.to("#pSquash", { scaleY: 1, scaleX: 1, duration: 0.14, ease: "back.out(3)" }, t + 0.05);
      }
      const FL = "158 912", FR = "556 910", TILT = "357 1150", CHEEK = "359 815", EYES = "357 745";

      // Continuous life: breathing for the whole film.
      tl.to("#pBreath", { scaleY: 1.025, scaleX: 0.99, duration: 0.25, ease: "sine.inOut", yoyo: true, repeat: 47 }, 0);
      // Sweat drops loop while things are going badly (0 – 4.8s).
      document.querySelectorAll("#sweat .drop").forEach((d, i) => {
        tl.fromTo(d, { y: 0, opacity: 1 }, { y: 40, opacity: 0, duration: 0.4, ease: "power1.in", repeat: 11 }, i * 0.13);
      });

      // ===== 0.0 – 0.8  "POV: your mouth…" — the worried face from the Halloween ad =====
      look(0, ["#ev-worried", "#bk-worried", "#tuft", "#sweat"]);
      tl.fromTo("#pSquash", { scaleY: 0.82, scaleX: 1.14 }, { scaleY: 1, scaleX: 1, duration: 0.3, ease: "back.out(3)" }, 0);
      tl.to("#flipL", { rotation: 12, svgOrigin: FL, duration: 0.2, ease: "sine.inOut", yoyo: true, repeat: 3 }, 0);
      tl.to("#flipR", { rotation: -12, svgOrigin: FR, duration: 0.2, ease: "sine.inOut", yoyo: true, repeat: 3 }, 0);
      tl.fromTo("#tilt", { rotation: -4, svgOrigin: TILT }, { rotation: 4, duration: 0.38, ease: "sine.inOut", yoyo: true, repeat: 1, svgOrigin: TILT }, 0);
      tl.fromTo("#bk-worried", { scaleY: 1, svgOrigin: "357 760" }, { scaleY: 1.08, duration: 0.1, ease: "sine.inOut", yoyo: true, repeat: 7, svgOrigin: "357 760" }, 0);

      // ===== 0.8 – 1.8  "on a first date:" =====
      poof(0.8, 101);
      hop(0.8, 70);
      look(0.8, ["#ev-grin", "#bk-worried", "#tuft-slick", "#o-date", "#rose", "#hearts", "#sweat"]);
      pop("#rose", 0.82, "60 950");
      tl.to("#cheeks", { scale: 1.45, svgOrigin: CHEEK, duration: 0.15, ease: "back.out(3)" }, 0.82);
      tl.to("#flipL", { rotation: 45, svgOrigin: FL, duration: 0.14, ease: "back.out(2)" }, 0.8);
      tl.to("#flipL", { rotation: 34, svgOrigin: FL, duration: 0.14, ease: "sine.inOut", yoyo: true, repeat: 4 }, 0.96);
      tl.to("#flipL", { rotation: 0, svgOrigin: FL, duration: 0.08 }, 1.7);
      tl.to("#flipR", { rotation: -16, svgOrigin: FR, duration: 0.09, ease: "sine.inOut", yoyo: true, repeat: 9 }, 0.82);
      tl.to("#ev-grin", { x: 9, duration: 0.06, ease: "power2.out" }, 0.94);
      tl.to("#ev-grin", { x: -9, duration: 0.08, ease: "power2.inOut" }, 1.22);
      tl.to("#ev-grin", { x: 0, duration: 0.06, ease: "power2.in" }, 1.55);
      tl.to("#tilt", { rotation: 6, svgOrigin: TILT, duration: 0.12, ease: "power2.out" }, 0.82);
      tl.to("#tilt", { rotation: -3, svgOrigin: TILT, duration: 0.16, ease: "sine.inOut" }, 1.22);
      tl.to("#tilt", { rotation: 0, svgOrigin: TILT, duration: 0.08 }, 1.7);
      document.querySelectorAll("#hearts .heart").forEach((h, i) => {
        tl.fromTo(h, { y: 20, scale: 0.4, opacity: 0 }, { y: -50, scale: 1.15, opacity: 1, duration: 0.35, ease: "power2.out" }, 0.86 + i * 0.12);
        tl.to(h, { y: -100, opacity: 0, duration: 0.3, ease: "power1.in" }, 1.3 + i * 0.1);
      });

      // ===== 1.8 – 2.8  "during finals:" =====
      poof(1.8, 202);
      hop(1.8, 70);
      look(1.8, ["#ev-spiral", "#bk-yell", "#o-finals", "#pencil", "#qmarks", "#sweat"]);
      tl.to("#cheeks", { scale: 1, svgOrigin: CHEEK, duration: 0.08 }, 1.8);
      tl.fromTo("#o-finals", { y: -90 }, { y: 0, duration: 0.22, ease: "back.out(2)" }, 1.8);
      pop("#pencil", 1.82, "654 960");
      tl.to("#spL", { rotation: 720, transformOrigin: "50% 50%", duration: 1.0, ease: "none" }, 1.8);
      tl.to("#spR", { rotation: -720, transformOrigin: "50% 50%", duration: 1.0, ease: "none" }, 1.8);
      tl.fromTo("#tongueY", { scaleY: 0.85, svgOrigin: "357 880" }, { scaleY: 1.12, duration: 0.1, ease: "sine.inOut", yoyo: true, repeat: 7, svgOrigin: "357 880" }, 1.85);
      tl.to("#flipR", { rotation: -22, svgOrigin: FR, duration: 0.07, ease: "sine.inOut", yoyo: true, repeat: 13 }, 1.83);
      tl.to("#tassel", { rotation: 14, svgOrigin: "494 618", duration: 0.12, ease: "sine.inOut", yoyo: true, repeat: 7 }, 1.83);
      tl.to("#tilt", { rotation: -7, svgOrigin: TILT, duration: 0.12, ease: "sine.out" }, 1.8);
      tl.to("#tilt", { rotation: 7, svgOrigin: TILT, duration: 0.2, ease: "sine.inOut", yoyo: true, repeat: 3 }, 1.92);
      tl.to("#tilt", { rotation: 0, svgOrigin: TILT, duration: 0.06 }, 2.72);
      document.querySelectorAll("#qmarks .q").forEach((q, i) => {
        tl.fromTo(q, { scale: 0, rotation: -30, transformOrigin: "50% 50%" }, { scale: 1, rotation: 0, duration: 0.22, ease: "back.out(3)", transformOrigin: "50% 50%" }, 1.85 + i * 0.08);
        tl.to(q, { rotation: 18, y: -12, duration: 0.15, ease: "sine.inOut", yoyo: true, repeat: 3, transformOrigin: "50% 50%" }, 2.1 + i * 0.08);
      });

      // ===== 2.8 – 3.8  "giving a speech:" =====
      poof(2.8, 303);
      hop(2.8, 50);
      look(2.8, ["#ev-yell", "#bk-worried", "#tuft", "#o-speech", "#bang", "#sweat"]);
      tl.fromTo("#o-speech", { y: 160 }, { y: 0, duration: 0.24, ease: "back.out(1.6)" }, 2.8);
      tl.fromTo("#pShake", { x: -6 }, { x: 6, duration: 0.035, ease: "none", yoyo: true, repeat: 25 }, 2.85);
      tl.set("#pShake", { x: 0 }, 3.77);
      tl.fromTo("#bang", { scale: 0, svgOrigin: "588 640" }, { scale: 1, duration: 0.2, ease: "back.out(3)", svgOrigin: "588 640" }, 2.82);
      tl.to("#bang", { scale: 1.18, duration: 0.09, ease: "sine.inOut", yoyo: true, repeat: 7, svgOrigin: "588 640" }, 3.04);
      tl.to("#flipL", { rotation: 14, svgOrigin: FL, duration: 0.05, ease: "sine.inOut", yoyo: true, repeat: 17 }, 2.82);
      tl.to("#flipR", { rotation: -14, svgOrigin: FR, duration: 0.05, ease: "sine.inOut", yoyo: true, repeat: 17 }, 2.82);
      tl.fromTo("#tuft", { scaleY: 1, svgOrigin: "357 602" }, { scaleY: 1.45, duration: 0.08, ease: "power2.out", yoyo: true, repeat: 3, svgOrigin: "357 602" }, 2.82);

      // ===== 3.8 – 4.8  "on a long flight:" — airline seat, headphones, seatbelt, dozing off =====
      poof(3.8, 404);
      hop(3.8, 50);
      look(3.8, ["#ev-tired", "#bk-worried", "#tuft", "#o-flight", "#o-seatback", "#zz"]);
      tl.fromTo("#o-seatback", { y: 180 }, { y: 0, duration: 0.24, ease: "back.out(1.6)" }, 3.8);
      tl.to("#flipL", { rotation: -8, svgOrigin: FL, duration: 0.12 }, 3.8);
      tl.to("#flipR", { rotation: 8, svgOrigin: FR, duration: 0.12 }, 3.8);
      tl.to("#tilt", { rotation: 8, svgOrigin: TILT, duration: 0.35, ease: "sine.inOut" }, 3.9);
      tl.to("#tilt", { rotation: -2, svgOrigin: TILT, duration: 0.12, ease: "back.out(3)" }, 4.36);
      tl.to("#tilt", { rotation: 7, svgOrigin: TILT, duration: 0.28, ease: "sine.inOut" }, 4.48);
      document.querySelectorAll("#zz .z").forEach((z, i) => {
        tl.fromTo(z, { y: 20, opacity: 0, scale: 0.5, transformOrigin: "50% 50%" }, { y: -40, opacity: 1, scale: 1, duration: 0.5, ease: "power1.out", transformOrigin: "50% 50%" }, 3.9 + i * 0.25);
      });
      tl.fromTo("#plane", { x: 1180, y: 0, rotation: -4 }, { x: -320, y: -40, rotation: -4, duration: 1.0, ease: "none" }, 3.8);

      // ===== 4.8 – 5.55  the mint drops in, chomp, fizz =====
      poof(4.8, 505);
      look(4.8, ["#ev-sparkle", "#bk-open", "#tuft", "#sparkles"]);
      tl.to("#flipL", { rotation: 100, svgOrigin: FL, duration: 0.12, ease: "back.out(2)" }, 4.81);
      tl.to("#flipR", { rotation: -100, svgOrigin: FR, duration: 0.12, ease: "back.out(2)" }, 4.81);
      tl.to("#tilt", { rotation: -4, svgOrigin: TILT, duration: 0.12, ease: "power2.out" }, 4.81);
      tl.to("#pMove", { y: -24, duration: 0.18, ease: "power2.out" }, 4.81);
      tl.fromTo("#sparkles .spk", { scale: 0, rotation: -90, transformOrigin: "50% 50%" }, { scale: 1.2, rotation: 0, duration: 0.2, ease: "back.out(3)", transformOrigin: "50% 50%", stagger: 0.04 }, 4.83);
      tl.set("#fallMint", { scale: 0.42 }, 0);
      tl.fromTo("#fallMint", { y: -1600, rotation: -220 }, { y: 0, rotation: 0, duration: 0.24, ease: "power2.in" }, 4.8);
      tl.to("#fallMint", { scale: 0, duration: 0.05, ease: "power2.in" }, 5.04);
      look(5.04, ["#ev-closed", "#bk-smile", "#tuft"]);
      tl.to("#cheeks", { scale: 1.55, svgOrigin: CHEEK, duration: 0.06, ease: "power2.out" }, 5.04);
      tl.to("#cheeks", { scale: 1, svgOrigin: CHEEK, duration: 0.16, ease: "back.out(3)" }, 5.16);
      tl.to("#pMove", { y: 0, duration: 0.08, ease: "power2.in" }, 5.0);
      squash(5.04);
      tl.fromTo("#fizz", { scale: 0 }, { scale: 16, duration: 0.42, ease: "power2.in" }, 5.1);
      fizzBubbles.forEach((b) => {
        tl.fromTo(b.el, { y: 0, opacity: 0, scale: 0.3 }, { y: -b.rise, opacity: 1, scale: 1, duration: 0.45, ease: "power1.out" }, 5.1 + b.delay);
      });
      look(5.2, ["#ev-sparkle", "#bk-open", "#tuft"]);
      tl.to("#pMove", { y: -170, duration: 0.2, ease: "power2.out" }, 5.22);
      tl.to("#pShadow", { opacity: 0, duration: 0.15 }, 5.22);
      tl.to("#flipL", { rotation: 60, svgOrigin: FL, duration: 0.06, ease: "sine.inOut", yoyo: true, repeat: 5 }, 5.22);
      tl.to("#flipR", { rotation: -60, svgOrigin: FR, duration: 0.06, ease: "sine.inOut", yoyo: true, repeat: 5 }, 5.22);
      tl.to("#tilt", { rotation: 360, svgOrigin: "357 860", duration: 0.36, ease: "power1.inOut" }, 5.22);
      tl.set("#tilt", { rotation: 0, svgOrigin: TILT }, 5.6);

      // ===== 5.55 – 9.3  splash into the water: message + flavors =====
      look(5.58, ["#ev-laugh", "#bk-laugh", "#tuft", "#o-pool", "#o-poolback"]);
      tl.to("#flipL", { rotation: 0, svgOrigin: FL, duration: 0.1 }, 5.45);
      tl.to("#flipR", { rotation: 0, svgOrigin: FR, duration: 0.1 }, 5.45);
      tl.to("#pMove", { y: 80, duration: 0.16, ease: "power2.in" }, 5.42);
      tl.fromTo("#waves", { y: 320 }, { y: 0, duration: 0.18, ease: "power2.out" }, 5.42);
      tl.fromTo("#waves", { x: 0 }, { x: -1080, duration: 3.9, ease: "none", immediateRender: false }, 5.45);
      squash(5.58);
      makeSplash(7, 540, 1800, 12, 300).forEach((s) => {
        tl.fromTo(s.el, { x: 0, y: 0, opacity: 1, scale: 1 }, { x: s.dx, y: s.dy, opacity: 0, scale: 0.5, duration: 0.5, ease: "power2.out", immediateRender: false }, 5.58);
      });
      tl.to("#pMove", { y: 100, duration: 0.35, ease: "sine.inOut", yoyo: true, repeat: 7 }, 5.75);
      tl.to("#flipR", { rotation: -98, svgOrigin: FR, duration: 0.15, ease: "back.out(2)" }, 5.8);
      tl.to("#flipR", { rotation: -122, svgOrigin: FR, duration: 0.15, ease: "sine.inOut", yoyo: true, repeat: 19 }, 5.95);
      tl.to("#flipL", { rotation: 22, svgOrigin: FL, duration: 0.2, ease: "sine.inOut", yoyo: true, repeat: 15 }, 5.8);
      tl.to("#tilt", { rotation: 5, svgOrigin: TILT, duration: 0.35, ease: "sine.inOut", yoyo: true, repeat: 7 }, 5.75);
      // "WATER." lands: sparkle eyes.
      look(6.1, ["#ev-sparkle", "#bk-open", "#tuft", "#o-pool", "#o-poolback"]);
      // Flavors: each chip pops and the float changes to that flavor's color.
      const FLAVORS = [["#e5273d", ["#ev-open", "#bk-open"]], ["#f7cf1d", ["#ev-wink", "#bk-open"]],
        ["#36b24a", ["#ev-grin", "#bk-grin"]], ["#7b3fbf", ["#ev-laugh", "#bk-laugh"]]];
      FLAVORS.forEach(([color, face], i) => {
        const t = 6.9 + i * 0.45;
        look(t, [...face, "#tuft", "#o-pool", "#o-poolback"]);
        tl.to(["#floatBackC", "#floatFrontC"], { attr: { stroke: color }, duration: 0.1 }, t);
        squash(t);
      });
      look(8.55, ["#ev-closed", "#bk-laugh", "#tuft", "#o-pool", "#o-poolback"]);

      bubbles3.forEach((b) => {
        tl.fromTo(b.el, { y: 120 }, { y: -b.rise, duration: 3.8, ease: "none" }, 5.55 + b.delay * 0.3);
      });
      tl.fromTo("#msg .l1", { y: 80, opacity: 0, scale: 0.85 }, { y: 0, opacity: 1, scale: 1, duration: 0.32, ease: "back.out(2)" }, 5.65);
      tl.fromTo("#msg .l2", { y: 60, opacity: 0 }, { y: 0, opacity: 1, duration: 0.28, ease: "power3.out" }, 5.85);
      tl.fromTo("#label", { scale: 0, rotation: -16 }, { scale: 1, rotation: -3, duration: 0.42, ease: "back.out(2.4)" }, 6.05);
      tl.fromTo(".drip", { scaleY: 0 }, { scaleY: 1, duration: 0.6, ease: "power2.out", stagger: 0.1 }, 6.35);
      tl.fromTo(".chip", { y: 80, opacity: 0, scale: 0.8 }, { y: 0, opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.4)", stagger: 0.45 }, 6.9);
      tl.to(["#msg", "#chips"], { opacity: 0, y: -60, duration: 0.2, ease: "power2.in" }, 8.85);

      // ===== 9.0 – 9.4  leap out of the water into the end card =====
      poof(9.0, 606);
      tl.to("#pMove", { y: -150, duration: 0.2, ease: "power2.out" }, 9.0);
      tl.to("#pMove", { y: 0, duration: 0.2, ease: "power2.in" }, 9.2);
      tl.to("#waves", { y: 420, duration: 0.25, ease: "power2.in" }, 9.0);
      tl.to("#flipR", { rotation: 0, svgOrigin: FR, duration: 0.12 }, 9.0);
      tl.to("#flipL", { rotation: 0, svgOrigin: FL, duration: 0.12 }, 9.0);
      tl.fromTo("#wipe", { scale: 0 }, { scale: 18, duration: 0.3, ease: "power2.in" }, 9.03);
      look(9.02, ["#ev-wink", "#bk-smile", "#tuft", "#mintHold"]);
      pop("#mintHold", 9.04, "662 992");
      tl.to("#pShadow", { opacity: 1, duration: 0.1 }, 9.3);
      squash(9.4);

      // ===== 9.3 – 12.0  end card =====
      tl.fromTo("#logo", { scale: 0, rotation: -14 }, { scale: 1, rotation: 0, duration: 0.45, ease: "back.out(2)" }, 9.35);
      tl.to("#logo", { y: -12, duration: 0.5, ease: "sine.inOut", yoyo: true, repeat: 3 }, 9.85);
      tl.fromTo("#line", { y: 40, opacity: 0, scale: 0.9 }, { y: 0, opacity: 1, scale: 1, duration: 0.32, ease: "back.out(1.8)" }, 9.65);
      tl.fromTo("#details", { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: 0.28, ease: "power3.out" }, 9.85);
      tl.fromTo("#handle", { y: 30, opacity: 0, scale: 0.9 }, { y: 0, opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)" }, 10.05);
      tl.to("#flipR", { rotation: -100, svgOrigin: FR, duration: 0.16, ease: "back.out(2)" }, 9.4);
      tl.to("#flipR", { rotation: -120, svgOrigin: FR, duration: 0.14, ease: "sine.inOut", yoyo: true, repeat: 13 }, 9.56);
      tl.to("#tilt", { rotation: -5, svgOrigin: TILT, duration: 0.3, ease: "sine.inOut", yoyo: true, repeat: 5 }, 9.45);
      look(10.4, ["#ev-open", "#bk-open", "#tuft", "#mintHold"]);
      hop(10.4, 40);
      tl.to("#ev-open", { scaleY: 0.1, duration: 0.05, yoyo: true, repeat: 1, svgOrigin: EYES }, 11.2);
      look(11.5, ["#ev-closed", "#bk-smile", "#tuft", "#mintHold"]);
      tl.to("#cheeks", { scale: 1.3, svgOrigin: CHEEK, duration: 0.15, ease: "back.out(3)" }, 11.5);

