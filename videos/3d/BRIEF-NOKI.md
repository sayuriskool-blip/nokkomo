# Nokkomo 3D, second set: three videos starring a 3D Noki (stage 1 = rough previews)

Read `C:\Users\PC\Nokkomo-3D\BRIEF.md` first. Its quality bar, "previews first, no final renders", deliverables, brand rules, computer rules and Bob facts all apply here, with the changes below. Then read `shared\README.md` (tools, bottle, sound, Bob lessons).

## What changes
- **Noki is a real 3D character here.** The owner was shown five looks (`noki-3d-looks\all-five-looks.png`) and chose these for one video each. Every video must be a different story.
  | Video | Look | Reference still |
  |---|---|---|
  | 4 | **Movie Fur** (the owner's favourite: give it the most care) | `noki-3d-looks\1-movie-fur.png` |
  | 5 | **Clay** | `noki-3d-looks\3-clay.png` |
  | 6 | **Comic 3D** | `noki-3d-looks\4-comic.png` |
- The character must look like the approved still in every shot: same proportions, exactly two hair strands from one point, big black eyes with white sparkles, pink blush, orange beak and three-toed feet, paddle flippers with no fingers, no hat or anything over the hair.
- Ignore the "do not sculpt Noki" rule in `BRIEF.md` for these three videos only. All other brand rules stand: real bottle label, pure white mints, no medical claims, caption position, clean content for students.
- Folders and files: `4-<slug>\`, `5-<slug>\`, `6-<slug>\` and `previews\4-...`, `5-...`, `6-...`. Videos 1 to 3 belong to another team working at the same time: do not touch their folders. Treat `shared\` as read only; put new shared things in `shared-noki\`.

## The character's source
`noki-3d-looks\src\`: `base.py` (body mesh with UVs, painted face, head turn, feet), `looks.py` (all parts and the materials and lights of each look), `ink.py` (comic outlines and dot shading from three clean passes), `grade.py` (final colour). Python environment: `noki-3d-looks\src\.venv\Scripts\python.exe`. Copy what you need; leave the originals alone. Units there: 1 = 1 m, Noki is 0.32 m tall and faces -Y.
Known flaws to fix in the animated version: a small pinched notch at the tip of the beak, and hard square reflections in the eyes that can make them look half closed.
Fur renders on the GPU: about 28 s per 1080x1920 frame at 40 spp (checked). For previews use 540x960, low samples and thinner fur, and only render what is in shot.

## The three stories
All about 10 s, vertical, looping, action from the first frame, one clear "wow" moment, sounds locked to the action. The mint is the fix inside the joke, never an ad.

4. **`4-last-bus`, Movie Fur, Watermelon.** Caption: `me yelling "WAIT" at the last bus of the night:`
   Snowy campus street at blue hour, warm windows, falling snow. Noki waddles flat out after a glowing bus that is pulling away, tries to shout, and only a puff of dust comes out. The street dries into desert dunes around the lamp posts, with a tumbleweed crossing. One mint, a fizz of bubbles, a huge breath, and the shout goes out as a visible ring that blasts the snow and sand off the entire street, sets every window glowing and stops the bus. Doors open with a hiss. Wow moment: the ring rolling down the whole street.
5. **`5-ramen-show`, Clay, Lemon.** Caption: `me narrating my 1am ramen like a cooking show:`
   Everything is clay, moving in stop-motion (new pose every second frame, 12 poses a second). Noki presents to an imaginary audience: noodles stretch and fold, scallions chop, an egg halves perfectly, each with its own crisp sound. The talking dries everything out: the counter cracks and re-sculpts itself into a tiny clay desert, cactus and all. One mint, and clay bubbles and a rolling clay wave re-model the desert into the finished, perfectly arranged bowl. Wow moment: the whole set re-sculpting itself in one move.
6. **`6-group-chat-lore`, Comic 3D, Passion Fruit.** Caption: `me telling the group chat lore in person:`
   The camera flies through a comic book whose panels are deep 3D rooms. Noki acts out the story panel by panel, bigger and bigger, bursting through the panel borders. Right at the big reveal the voice gives out: the speech bubble cracks and crumbles into sand, and the panel turns to desert. One mint, a burst of comic bubbles, and the story explodes across the page. Wow moment: the pull-back showing dozens of living panels folding into one giant 3D page.
Improve these if you see something better, but keep the three clearly different from each other, from videos 1 to 3, and from the past videos in `workflow\ideas\history.md` of the Nokkomo repo.
