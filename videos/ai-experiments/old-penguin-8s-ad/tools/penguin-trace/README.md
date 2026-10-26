# Penguin rig tracer

The penguin in `index.html` is vectorized from the brand's own ads, not drawn by hand.

- `trace.py` reads reference frames and writes `peng.json`. It needs Python with numpy, opencv-python-headless and pillow.
  - The body, flippers, feet, face mask, belly shading, gloss and cheeks come from the Halloween ad at 4.5s (`hw_4.5.png`).
  - Eyes and beaks come from the Halloween ad at 7.0s and 9.0s, and the pink-background Kling ad at 1.0s, 3.9s and 4.6s. Each one is lined up to the base body using the two blush cheeks.
- `gen_svg.py peng.json rig.svg rig_meta.json` builds the `<svg id="pSvg">` rig: the traced parts plus outfits and props, all in the 720×1280 frame's coordinates.
- `splice.mjs index.html rig.svg pose_block.js` swaps the rig and the pose timeline into the composition.

To extract frames:
- `ffmpeg -ss 4.5 -i ".../nokkomo_halloween_ad_original.mp4" -frames:v 1 hw_4.5.png`
- Save the others as `h_<t>.png` and `k_<t>.png` the same way.
