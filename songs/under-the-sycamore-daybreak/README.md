# Under the Sycamore

[![Under the Sycamore: watch on YouTube](thumbnail.jpg)](https://youtu.be/MYneGBgP6_w)

**▶ [Watch it on YouTube](https://youtu.be/MYneGBgP6_w)**

<!-- model: GPT-6.3 Astra -->

> She crossed the whole wide world for the gold she dreamed of, and found it right where she left it. A film about leaving home to learn your own address, inspired by The Alchemist by Paulo Coelho.

The second film in my Alchemist series, after [It's Written](../its-written) and before
[Fatima Doesn't Wait](../fatima-doesnt-wait).

## What you see

One walk home, at sunrise, and everything it took to get there. The lyrics are made of sand: each word settles out of
the wind as it's sung and blows away before the next line.

- **The girl who dreamed it (0:00):** a little girl asleep under a young sycamore that grows up through the floor of a church with no roof. The wind lifts the title off the near dune, and a thread of gold light sets out across the sand.
- **The gate with the broken latch (0:19):** a woman in a red hat pushes the sagging gate on its one hinge and walks in, a red silk string trailing behind her. The tree is there between the open arches. Where the child slept there is a hollow in the sand, and a feather settles into it. On the ridge five people laugh as she goes by, each in their own way.
- **The ride through the roots (0:51):** her heel leaves a print, the print opens, and the first chorus is a ride down through the roots of the tree on a banked road of light. It comes out as the vein of a single leaf.
- **I washed glass (1:28):** light held in a jar under a tap. Then the door, and daylight.
- **Sang till dawn (1:40):** two roads share a stretch and then part. Her hand closes over the small light at her chest on "hush", and when it gets out it lights the dunes and carries the morning across the sky.
- **I turned into wind (1:49):** she opens her arms on the ridge and lets the wind take her.
- **Across the sea (2:00):** the second chorus is a chase behind the red hat: down into the troughs of the dunes and past the sun on the water, with other travellers' paths turning silver on the waves, until the first pyramid shows through a gap in the ridges.
- **The stranger's map (2:36):** a stranger laughs and draws in the sand with a stick: a broken arch, a tree, its roots. She laughs back. He has just drawn her the way home.
- **Dig right here (2:59):** the camera lets go of the ground and climbs until the roads she took are lines on the planet, then follows the lit river all the way back down to the roots. She kneels, and the little girl is there.
- **Right where I left it (3:35):** they hold on. An owl lands on a branch above them, and the girl catches a falling leaf.

There are a few small things hidden in it for a second watch: something carved, something in a pocket, something on a
doorframe, a word in the sand, a bird before the turn.

## The code

The film is code I made with Claude and Codex. GPT-6.3 Astra built the picture in Blender, from Python: every dune,
root, leaf, feather and grain is a mesh or a cloud of points made in code and rendered in Cycles, and the lyrics are a
separate pass of sand that lands on each word as it's sung. Claude directed. Distances are in metres, every frame is a
function of the film frame number, and all of it rendered on my MacBook.

The film was built in six sections and then gone over once more (`daybreak/`), and each section was built in layers
(look tests, rough cuts, earlier passes these files import from). This folder holds the last layer of each part, and the
rest stays in the studio, so read it as the recipe rather than something that runs on its own. The character rig, her
look files, the baked scenes and the song aren't here either.

<!-- excerpt: lettering/lyrics.py layer -->

| File | Lines | What it is |
|---|---:|---|
| [`lettering/lyrics.py`](lettering/lyrics.py) | 157 | The sand lyrics, as their own pass over the picture: grains arrive on the vocal, hold the word and blow clear before the next line. |
| [`lettering/letter.py`](lettering/letter.py) | 128 | The same lettering for the finished film, with the bounds of every word measured so a line can move aside and never land on her. |
| [`lettering/film.py`](lettering/film.py) | 112 | Every film frame can be rendered on its own, by number, on the CPU or the GPU, so a stopped render picks up at the first missing picture. |
| [`world/sand.py`](world/sand.py) | 300 | Dune profiles, a wind-sorted surface, and the prints pressed into it. |
| [`world/land.py`](world/land.py), [`wind.py`](world/wind.py) | 210 | Land-scale travel: one surface for the sand, the paths of light and the blowing grains, and the ridge where the wind takes her. |
| [`world/dream.py`](world/dream.py), [`grove.py`](world/grove.py), [`sets.py`](world/sets.py) | 512 | Where it starts: the young tree, the open stone nave and the child's resting place, the roofless east bay, and first light through amber. |
| [`world/planes.py`](world/planes.py), [`ascent.py`](world/ascent.py) | 290 | Leaving the road at the scale of a leaf, following one fork of the tree down to her knee, and the other side of the last leaf. |
| [`world/stage.py`](world/stage.py), [`light.py`](world/light.py), [`morning.py`](world/morning.py) | 267 | The shared kit: lenses, lamps, the red silk, the dust and the feather. |
| [`journey/ride.py`](journey/ride.py), [`ride_path.py`](journey/ride_path.py) | 445 | The ride through the roots: a tunnel built around one continuous banked road, and the single camera model that rides it. |
| [`journey/choice.py`](journey/choice.py) | 265 | A shelf, an unlocked door, a wind-carved word. |
| [`journey/passage.py`](journey/passage.py) | 257 | The sea passage, in metres, with the pyramids ahead. |
| [`journey/atlas.py`](journey/atlas.py) | 500 | The end of the line: the stranger's drawing in the sand, where the tip of the stick and the grooves it leaves share one path. |
| [`journey/cast.py`](journey/cast.py), [`actors.py`](journey/actors.py), [`craft.py`](journey/craft.py) | 621 | The people on the ridge and at the bridge, and their performances. |
| [`home/home.py`](home/home.py) | 177 | Home: the two roofless arcades with the sun in the eastern opening, the camera coming back in, and the place under the tree. |
| [`home/owl.py`](home/owl.py), [`landing.py`](home/landing.py) | 293 | A barn owl, in metres: a swept fan of primaries, the flare, the weight coming onto the branch, the wings folding. And one falling leaf. |
| [`home/crown.py`](home/crown.py), [`sycamore.py`](home/sycamore.py) | 238 | The grown sycamore: branching in successive flushes of light, bark and leaf, with backlit leaves. |
| [`home/tie.py`](home/tie.py) | 77 | The red string, tied round one finger. |
| [`home/orbital.py`](home/orbital.py), [`planet.py`](home/planet.py), [`basin.py`](home/basin.py), [`routes.py`](home/routes.py), [`atlas.py`](home/atlas.py) | 656 | The pull-out: low Earth orbit in the same frame as the sand, the planet as concentric terrain, and her road as one drawing from the courtyard to the globe. |
| [`daybreak/entry.py`](daybreak/entry.py) | 168 | The last pass. The gate, the dry seed heads, the open eaves and the step into the walk. |
| [`daybreak/singing.py`](daybreak/singing.py), [`songlight.py`](daybreak/songlight.py) | 245 | "Sang till dawn": the hush on her palm, then the light that gets out and carries the morning across the sky. |
| [`daybreak/embrace.py`](daybreak/embrace.py), [`pressure.py`](daybreak/pressure.py) | 208 | The hug: a kneel, a hold and a release, with the hands fitted to the wool. |
| [`daybreak/reprises.py`](daybreak/reprises.py), [`dreamline.py`](daybreak/dreamline.py), [`river.py`](daybreak/river.py) | 230 | Beats added in the last pass, the title written by the wind along the low dune, and the return along the lit river. |
| [`daybreak/contact_light.py`](daybreak/contact_light.py), [`continuation.py`](daybreak/continuation.py), [`footfall.py`](daybreak/footfall.py), [`print_fix.py`](daybreak/print_fix.py) | 177 | Small contacts: motion carried through the bed of grains and a leaf, dust at a footfall, a heel pressed into sand. |

The song's timing is in [`build/`](build/): every word's time measured on the vocal (`timed.json`), the beats and the
sections.

## By the numbers

- 3:53 long, 6,996 frames at 30 fps, finished at 1920×1080, all rendered on my MacBook
- 50 lyric lines, 394 words, every one made of sand
- 6 sections and 5 joins, then 1,202 frames shot again in the last pass
- about 5 seconds a frame in Cycles
- 6,533 lines in this folder
- 5 small things hidden for a second watch
- 1 red string, 1 owl

## Credits

Inspired by The Alchemist by Paulo Coelho. Character rig: Rain Rig (c) Blender Foundation | cloud.blender.org
(CC BY 4.0), modified. Type: EB Garamond (SIL Open Font License).

Song, lyrics and concept by aditazzz, made with Suno and mastered through DistroKid (Mixea). The audio isn't in this
repo; the timing data derived from it is (`build/`).
