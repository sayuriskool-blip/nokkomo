# Video 6, `group-chat-lore`: Comic 3D, Passion Fruit
Caption (on from frame 0): **me telling the group chat lore in person:** Loop: 10.0 s, 24 fps, 9:16. A comic book whose panels are deep rooms; one camera flies through all of it, no cuts except two white impact frames at 6.33 that hide the change from desert to page.

| Time | Shot | What happens |
|---|---|---|
| 0.0 to 1.06 | Panel 1, violet room, push-in | Noki checks left, right, blinks, leans in and whispers behind a flipper. Bubble: a bitten cookie |
| 1.06 to 1.45 | Whip with speed lines, a catch on the way | A picture hangs on the closed curtain: the duck tiptoes off with the cookie. It plants the ending |
| 1.45 to 2.13 | Panel 2, orange burst | Dip, then the GASP, both flippers up |
| 2.13 to 2.46 | Whip back past the duck | The duck is a bit further; the picture drops as the curtain opens |
| 2.46 to 3.4 | Panel 3, theatre stage | Spotlight, squash, leap at the lens: Noki fills the picture, the frame of the panel breaks and its pieces fly past the lens on all sides (8 frames). Landing, "who ate the cookie?" |
| 3.5 to 4.3 | Same shot | Voice breaks, one cough of dust from the beak. The bubble dries, cracks, crumbles to sand; the back wall falls flat and there is the desert |
| 4.3 to 5.3 | Push-in to the dry face | Cracked tongue, heavy lids, one slow blink, sand trickles, a tumbleweed rolls past the feet |
| 5.3 to 6.3 | Bottle beat | Passion Fruit bottle hops in (whole label in the picture 5.5 to 6.1 s), lid clicks, one white mint flies into the beak, gulp, bubbles, breath, near silence |
| **6.3 to 8.24** | **Wow: the pull-back** | The shout. Camera flies back out of the panel; 34 panels tumble, unfold and land one by one, all alive, until the whole page is composed, with the caption in its title band. Stamp at 8.24 |
| 8.44 to 9.36 | Push in on the centre panel (80 to 82 % of the width) | Punch line: it was the duck. Everybody on the page gasps, the teller giggles. Close from 8.76 to 9.36 |
| 9.36 to 10.0 | Dive | Down into panel 1, where Noki is already checking left and right. Last frame = first frame |

**Sound** (all synthesised, `src/audio.mjs`): whispered syllables 0.40 to 0.98 · page flips 1.05, 1.31, 2.11 · duck steps 1.16, 1.28, 2.23, 2.33 · breath in 1.42, gasp 1.55 · picture drops 2.36, curtain 2.40, lamp 2.44 · leap 2.70, frame smash 2.80, pieces past the lens 2.98 to 3.17, landing 3.10 · big voice 3.15 · voice cracks and cough 3.50 · bubble cracks 3.56 to 3.77, crumble and sand 3.80 to 4.9 · wall falls 4.02 · wind 3.9 to 5.9 · tumbleweed 4.50, 4.72, 4.98 · bottle 5.47, lid 5.60, mint 5.99, gulp 6.05, fizz, breath 6.11 · near silence 6.27 · shout and boom 6.33 · rising whoosh, and one paper clap plus a note up the scale for every panel at the moment it lands (6.66 to 8.05) · stamp 8.24 · duck 8.46, quack 8.60, everybody gasps 8.70, giggle 9.0 · dive 9.32. Temp music: tiptoe plucks, nothing in the desert, a run at the end.

**What the final adds:** 1080x1920, full meshes instead of the light ones, 256 samples of light, 64 of colour, ids at 2160 px (clean thin lines), living-panel pictures at double size and 24 instead of 12 pictures a second, motion smears on the two whips and the smash, more grains in the crumbling bubble, real mix with final music.

**Render time, measured in round 1 (not repeated in round 2) on one real 1080x1920 frame of the heaviest moment (pull-back, 7.6 s, all 35 panels, full meshes):** ids 2160 px, 1 sample 9.9 s · colour, 64 samples 12.8 s · light, 256 samples 15.7 s · ink 6.3 s = **45 s a frame, passes one after the other**, start-up included, one other job on the GPU. 240 frames: **3 hours at most** if every frame were this heavy and nothing ran side by side; about 1 to 1.5 hours with the three passes side by side (estimate, not measured: 240 x the slowest pass = 1.05 h). Most of it is building the scene, not tracing, so more samples cost little. On top: rendering the living-panel pictures again at double size (not measured). Test frame: `work/final/ink_0000.png`.
