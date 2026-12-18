# Fatima Doesn't Wait

[![Fatima Doesn't Wait: watch on YouTube](thumbnail.jpg)](https://youtu.be/u9CvsQ0d0Z0)

**▶ [Watch it on YouTube](https://youtu.be/u9CvsQ0d0Z0)**

<!-- model: GPT-6.3 Astra -->

> Great story. They got one thing wrong: Fatima doesn't wait. In The Alchemist she promises to wait at the oasis while the boy goes after his treasure. This is her side of it: she has had a dream of her own since her first breath, so she goes too, and the whole oasis gets up and follows her.

The third film in my Alchemist series, after [It's Written](../its-written) and
[Under the Sycamore](../under-the-sycamore-daybreak). Inspired by The Alchemist by Paulo Coelho.

## What you see

An old illustrated book, open on a desk. The verses happen on its pages, where the print keeps saying what Fatima is
supposed to do and she keeps correcting it with a red pencil. The choruses happen inside its pictures, in colour, where
she just goes.

- **Great story (0:00):** an engraved plate of a girl at a well, and a caption that says she waits. She taps her toe, catches us looking, steps down over the printed border, puts on her red LOVE hat and crosses out the verb.
- **He came with a map (0:21):** Santiago arrives holding his map upside down. "Best thing I found on the way" gets an asterisk, and his excuse leaves the page with him.
- **A lamp in the sand? (0:36):** the book gives her three duties: keep a lamp lit, search the dunes, listen to the wind. Each one gets a bigger question mark in the margin.
- **The oasis comes too (0:51):** she puts the lamp down and walks into the first picture, and the oasis pulls up its roots and follows her: the palms, the well, the tent, the string of lamps. The littlest palm trips and sprints to keep up. On the missing beat everything hangs in the air, she whistles without looking back, and they all spring forward.
- **Before you came (1:21):** the star chart. The book joined the stars into a girl and captioned her "waiting". The caption gets struck out and the same stars get joined into somebody else.
- **Lights out (1:40):** the second picture is the chart itself. A red road leaves the ground, every lantern goes dark at once and the stars get brighter, and a falling star stops so she can take it.
- **Have you seen him? (2:08):** one unbroken look at his portrait. A heart gets started and rubbed out.
- **The girl at the well (2:27):** she adds "personal" to the map's key and ticks it as hers. For a moment there is a small figure alone on a blank page.
- **Go find your treasure (2:55):** her own page. A dune breaks like a wave and turns to gold as it falls, and a city comes up behind it. At the gate she hands his map back the right way up, and there is one last smile.
- **Maktub (3:24):** the red line runs off the edge of the book and onto the desk, and everything on it follows her out: four camels, two palms carrying the lights, the well, the tent and one small palm. She writes one last word and closes the cover.

## The code

The film is code I made with Claude and Codex. GPT-6.3 Astra drew all of it in Python: vector drawing with Skia, one
frame at a time, with a small C++ routine that presses every frame into paper. Claude directed. It's all drawn: no image
model and no 3D, just curves placed one at a time (the wood of the desk is the one photograph). Each frame is a function
of the film frame number, so a pencil stroke lands on the word it crosses out, and all of it rendered on my MacBook.

`book/` is the pages and `pictures/` is the colour pictures inside them. The film was built in layers (an earlier cut,
look tests, the passes these files import from), and those stay in the studio, so read this as the recipe rather than
something that runs on its own. The fonts and the song aren't here either.

<!-- excerpt: pictures/v3_scene.py exposure -->

| File | Lines | What it is |
|---|---:|---|
| [`pictures/v3_scene.py`](pictures/v3_scene.py) | 59 | One exposure of the film: which page or picture a frame number belongs to. The book, the three pictures and the desk are all one function of the frame. |
| [`pictures/v3_opening.py`](pictures/v3_opening.py) | 179 | The first plate: the girl at the well as the book printed her, before she steps down out of it. |
| [`pictures/v3_gate.py`](pictures/v3_gate.py), [`v3_hinge.py`](pictures/v3_hinge.py) | 265 | Getting in and out of a picture: one doorway and one action on the hinge of her glasses, and a single swing of the camera on the spoken "but". |
| [`pictures/v3_troupe.py`](pictures/v3_troupe.py) | 308 | The things she was supposed to leave behind: the date palms, the well, the tent and the string of lamps, each walking on its own roots. |
| [`pictures/v3_parade.py`](pictures/v3_parade.py) | 215 | The camera stations along the caravan. The red hat always leads to screen left. |
| [`pictures/v3_actor.py`](pictures/v3_actor.py), [`v3_walkclose.py`](pictures/v3_walkclose.py), [`v3_gait.py`](pictures/v3_gait.py), [`v3_wool.py`](pictures/v3_wool.py), [`v3_sleeves.py`](pictures/v3_sleeves.py), [`v3_whistle.py`](pictures/v3_whistle.py) | 471 | Her walk: the approved drawing carried down to a rolling heel, the same walk at portrait distance, the camels' pace, the knit of the hat, and the whistle. |
| [`pictures/v3_land.py`](pictures/v3_land.py), [`v3_travel.py`](pictures/v3_travel.py), [`v3_crane.py`](pictures/v3_crane.py) | 475 | The dunes: the horizon, the windward and lee slopes, the planes that pass the camera, and the crane back over three switchbacks. |
| [`pictures/v3_angles.py`](pictures/v3_angles.py) | 274 | Two closer drawings of her: low and near for the gold lamps, full profile for the whistle. |
| [`pictures/v3_hanging.py`](pictures/v3_hanging.py), [`v3_spurt.py`](pictures/v3_spurt.py) | 278 | The missing beat: the camera keeps travelling through a stopped sculpture of water and runners, then three missed steps while the oasis catches up. |
| [`pictures/v3_starlight.py`](pictures/v3_starlight.py) | 127 | The second picture: a road that leaves the ground, inside the star chart. |
| [`pictures/v3_nightflight.py`](pictures/v3_nightflight.py) | 271 | The camera meets the company at road level, flies up with them and falls back to the map. |
| [`pictures/v3_celestial.py`](pictures/v3_celestial.py) | 137 | The chart itself, in separate planes: the engraved sky, luminous dust, moving stars and foil. |
| [`pictures/v3_sitter.py`](pictures/v3_sitter.py), [`v3_lens.py`](pictures/v3_lens.py), [`v3_santiago.py`](pictures/v3_santiago.py) | 724 | The bridge, one unbroken portrait: his engraved plate, the living picture under it (sun, hair, glance, smile) and her second look. |
| [`pictures/v3_tempest.py`](pictures/v3_tempest.py), [`v3_crossing.py`](pictures/v3_crossing.py) | 426 | The third picture: the breaking dune as an engraving, down to its hanging spray, and her walk into the gap as it turns to gold. |
| [`pictures/v3_exit.py`](pictures/v3_exit.py), [`v3_neighbors.py`](pictures/v3_neighbors.py) | 269 | The ending: the red line and everything on it cross the fore edge of the book onto the desk. |
| [`pictures/v3_print.py`](pictures/v3_print.py) | 83 | The printer: sets one whole sentence on the book's fixed measure, for the captions she corrects. |
| [`pictures/hero.py`](pictures/hero.py), [`hero_portrait.py`](pictures/hero_portrait.py), [`hero_knit.py`](pictures/hero_knit.py), [`hero_tresses.py`](pictures/hero_tresses.py), [`hero_stride.py`](pictures/hero_stride.py), [`hero_oasis.py`](pictures/hero_oasis.py), [`hero_dawn.py`](pictures/hero_dawn.py), [`hero_ink.py`](pictures/hero_ink.py) | 1,355 | The colour plate everything else was matched to: her portrait, the knit hat, her curls, her clothes in stride, the walking oasis and the dawn light. |
| [`book/press.py`](book/press.py) | 172 | The rostrum. Every drawing tool the book uses, in points on a 1920 by 1080 page, and the type. |
| [`book/engrave.py`](book/engrave.py) | 278 | Hand-cut plate proofs: the light marks are incisions and the ink is the surface left high. |
| [`book/cast.py`](book/cast.py), [`couture.py`](book/couture.py), [`portrait.py`](book/portrait.py) | 508 | Fatima on the page: the pencil, the jug, her legs, sleeves, hands and face, the hat and scarf, and the portrait cut in reserve. |
| [`book/timecode.py`](book/timecode.py), [`story.py`](book/story.py), [`scene.py`](book/scene.py) | 142 | The clock and the plan: every frame knows its shot, its section, the last kick and the last snare, and the stops where the song holds its breath. |
| [`book/finish.py`](book/finish.py), [`fibre.cpp`](book/fibre.cpp) | 85 | The paper: one small C++ routine presses the tooth of the sheet and the bite of the plate into every frame. |
| [`book/promenade.py`](book/promenade.py), [`folded.py`](book/folded.py) | 473 | Verse one: the travelling verses, and his map as a real fold-out. |
| [`book/objections.py`](book/objections.py), [`questions.py`](book/questions.py) | 275 | Verse two: the three duties the book gives her, and the question marks she leaves in the margin. |
| [`book/chart.py`](book/chart.py), [`asterism.py`](book/asterism.py), [`origami.py`](book/origami.py) | 412 | Verse three: the star chart, two readings of the very same stars, and the roof that folds into a boat. |
| [`book/illumination.py`](book/illumination.py), [`romance.py`](book/romance.py) | 412 | The build and the first bridge: the illuminated page where the lamp, the letters and the ornament all take his side. |
| [`book/popup.py`](book/popup.py), [`popstage.py`](book/popstage.py), [`harmony.py`](book/harmony.py), [`roads.py`](book/roads.py) | 714 | The last chorus as book engineering: ground hinges, cut profiles, folds and paper tabs, three folded scenes, and the oasis from the air. |
| [`book/binding.py`](book/binding.py) | 234 | The last page and the cover. |
| [`book/spread.py`](book/spread.py), [`surf.py`](book/surf.py) | 488 | The turning sheets and the wood type. The first cut staged the choruses here, on the page, and the rest of the book still leans on them. |

## By the numbers

- 3:32 long, 6,372 frames at 30 fps, finished at 1920×1080, all rendered on my MacBook
- 60 takes, 3 pictures you can walk into, 1 book
- 10,109 lines in this folder
- 43 lyric lines, 306 words
- 3 long stops where the picture holds its breath with the song
- 9 things walk out of the book at the end
- 0 lamps left in the window

## Credits

Inspired by The Alchemist by Paulo Coelho. Type: EB Garamond, Anton and Caveat (SIL Open Font License). Desk: wood
texture from Poly Haven (CC0).

Song, lyrics and concept by aditazzz, made with Suno and mastered through DistroKid (Mixea). The audio isn't in this
repo.
