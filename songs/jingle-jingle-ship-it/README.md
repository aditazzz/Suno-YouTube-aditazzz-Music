# Jingle, Jingle, Ship It

[![Jingle, Jingle, Ship It: watch on YouTube](thumbnail.jpg)](https://youtu.be/_OOzrkSQM3M)

**▶ [Watch it on YouTube](https://youtu.be/_OOzrkSQM3M)** · 🎧 [Spotify](https://open.spotify.com/track/7jEhXnoRNYgHfVZAfWEtLC)

<!-- model: Claude Opus 5.5 -->

> All I want for Christmas is another Claude subscription. It's not an addiction, it's technically a business expense.

The holiday sequel to [Look What I Can Do](../look-what-i-can-do) ([watch Part 1](https://youtu.be/SpaSjbRM8nQ)). Same
city, same building, same Claude, a month later: the usage bar is at 100% again, and the letter to Santa is one line long.

## What you see

The building from the first film is now an advent calendar. Its twelve lit windows are the twelve doors, and the film
goes through them one at a time: every loud part of the song happens inside a window, every quiet spoken part happens
in her living room or outside in the snow. All the lettering is piped on like icing.

- **Hey Claude? (0:00):** the building at blue hour in the snow, SHIP IT! on the roof. The camera goes through window 1 into a real Claude Code terminal, where Claude starts the letter to Santa and the candy-cane usage bar fills to 100% on "Ultra" and snaps on "again".
- **The title (0:12):** back outside, the windows count 1 to 12 on the sleigh bells, and on the kick the camera goes through window 2 into the title, piped across an ivory page.
- **The list (0:25):** one line on cream letter paper, "1. a claude subscription". Every "No ..." gets struck out in red pen on the beat. The dog crosses out "puppy" himself.
- **Since half past three (0:45):** a nice-streak tracker at streak 1, and under the tree one tiny present whose tag says "login".
- **Have I been nice? (0:54):** her living room, Claude on the sofa beside her, her own covers framed on the wall. One cutaway on "ChatGPT.": "my therapist:".
- **Business expense (1:07):** a ticked checkbox for "not an addiction", an expense report (business purpose: slop empire) and a job posting that reports to herself.
- **The alter ego (1:26):** two of her by the fire, stockings ME and ALSO ME. "She has a slop empire to build!": a night skyline whose towers are built floor by floor out of every thumbnail on the channel.
- **The chant (1:33):** one present in four states: wrapped, broken, taped, shipped on a small sleigh marked PROD. "Who approved it?" gets a sign-off sheet and a stamp.
- **It's official (1:54):** her profile picks up its new titles, a search result proves it, twelve framed Employee of the Month certificates, twelve agents trim the tree down to a twig, and a card from me to me.
- **What's the second one for? (2:24):** the living room again, then a wall calendar where the whole of January is circled in red.
- **The stocking (2:33):** a knitted stocking as tall as the building unrolls down its front: ONE (1) CLAUDE ULTRA. NO SUBSTITUTIONS.
- **Did we test it? (2:47):** the chant again, bigger, on a conveyor belt. "0 tests ran", and a stamp.
- **I have Apple Pay (3:03):** the real iOS Apple Pay sheet, confirmed with a double click, and outside the presents start falling out of the sky onto the snow by the door.
- **To me, from me (3:15):** the gift tag: "with insufficient supervision!". She wraps it and acts shocked.
- **Look what I can do! (3:27):** the city's lit windows lift off their buildings and swarm into JINGLE JINGLE SHIP IT, like the first film's cover, and Claude glides in at the top as Santa.
- **On both (3:39):** a bench in the snow. "You've reached your usage limit. Again." Two candy canes snap. "Hey Santa?" "Ho, ho, ho."

## The code

The film is code I made with Claude: Claude Opus 5.5 directed and built it, and the first look frames were explored
with Claude Fable 5.2. It's made of two kinds of picture:

- **3D plates** (`blender/`): the building on its Christmas street, her living room, the fireplace with the alter ego,
  the bench, the hero present and the falling snow, each built from Python in Blender and rendered with Cycles on the
  GPU of my Mac. They're stills (and a seamless snow loop), so the 2D layer can move over and through them.
- **2D scenes** (`film/`): everything inside the windows, drawn in Python with Pillow, NumPy and OpenCV, one frame at a
  time as a function of the song's time in seconds. The plates are composited in the same pass.

Most of the look is one idea: piped lettering. `film/pipe.py` stores each letter as centrelines and pipes a round bead
along them (a dome of shading, a small highlight and a contact shadow), so any word can be written on over time, on the
syllable it's sung. The chenille capitals, the candy canes, the rope and the snowflakes come from the same file.

Every cut sits on a measured word onset or a tracked kick. The tempo drifts between 137 and 142 bpm, so there's no
fixed grid: `film/core.py` holds the beats and onsets measured on the master and the separated vocal, and
`film/timeline.py` is the scene table.

The film went through a look round, a rough cut and two rounds of review where she paused on single frames and wrote a
note on each (that's where the real Apple Pay sheet, the hand-knitted stocking and the thumbnail skyline came from;
some file headers quote the note they answer). The Blender files, the earlier passes these scripts import from, the
fonts, the song and the plates aren't here, so read this as the recipe rather than something that runs on its own.

<!-- excerpt: film/pipe.py piped -->

| File | Lines | What it is |
|---|---:|---|
| [`film/pipe.py`](film/pipe.py) | 598 | The piped lettering: a hand-drawn alphabet as centrelines, a round nozzle, a shaded bead, and a `progress` argument so a word pipes on as it's sung. Also chenille, candy canes, rope, flakes and the ivory and night grounds. |
| [`film/core.py`](film/core.py), [`timeline.py`](film/timeline.py), [`render.py`](film/render.py) | 404 | What every scene shares (measured timing, the camera, going through a window, the cast plates, the snow) and the scene table, one row per window. |
| [`film/building_plate.py`](film/building_plate.py), [`signs.py`](film/signs.py), [`scenes/ext.py`](film/scenes/ext.py), [`scenes/s00_open.py`](film/scenes/s00_open.py), [`scenes/s01b_title.py`](film/scenes/s01b_title.py), [`scenes/s07b_break.py`](film/scenes/s07b_break.py) | 254 | The advent calendar is a building: finds the twelve lit windows in the 4K plate, keeps its signs crisp, flashes the windows on the beat and pushes the camera through one into the next scene. |
| [`film/session.py`](film/session.py), [`candy.py`](film/candy.py), [`scenes/s01_letter.py`](film/scenes/s01_letter.py) | 484 | A real Claude Code terminal drawn from scratch, the letter to Santa scrolling in it, and the candy-cane usage bar that fills and snaps. |
| [`film/scenes/s02_list.py`](film/scenes/s02_list.py), [`s03_streak.py`](film/scenes/s03_streak.py), [`s05_prechorus.py`](film/scenes/s05_prechorus.py) | 468 | Verse one and the pre-chorus: the one-line list and its red pen, the nice streak, and three documents that make it a business expense. |
| [`film/parcel.py`](film/parcel.py), [`chorus.py`](film/chorus.py), [`scenes/chant_kit.py`](film/scenes/chant_kit.py), [`scenes/s07_chant1.py`](film/scenes/s07_chant1.py), [`scenes/s10b_chant2.py`](film/scenes/s10b_chant2.py) | 905 | The chant: one present lit like a product photo in four states (wrapped, broke, fixed, shipped), the PROD sleigh, the conveyor, the stamps. |
| [`film/scenes/slop_empire.py`](film/scenes/slop_empire.py) | 151 | The slop empire: steel skeletons that fill floor by floor with every thumbnail on the channel, shown exactly as published, then the pull back to the whole skyline. |
| [`film/official.py`](film/official.py), [`scenes/s08_official.py`](film/scenes/s08_official.py) | 771 | Verse two: the profile and its new titles, the search result, twelve months of certificates, the tree trimmed to a twig, the card. |
| [`film/stocking2.py`](film/stocking2.py), [`scenes/s10_stocking.py`](film/scenes/s10_stocking.py) | 457 | The stocking: stockinette knit modelled stitch by stitch (every V two lit yarn loops with fuzz), a blanket-stitched heel and toe, a chenille inscription landing a line per word, unrolling down the building. |
| [`film/applepay_ui.py`](film/applepay_ui.py), [`scenes/s11_applepay.py`](film/scenes/s11_applepay.py), [`scenes/brk2.py`](film/scenes/brk2.py) | 405 | The Apple Pay sheet in dark mode on a titanium phone, built to the real layout (card row, line item, total, side-button confirm, Face ID, Done), then fourteen presents dropping onto the snow on the beats. |
| [`film/tag.py`](film/tag.py), [`scenes/s12_tag.py`](film/scenes/s12_tag.py) | 369 | The money shot: a real gift tag on wrapping paper, "to: me / from: me / with insufficient supervision!", and the ribbon going round. |
| [`film/title_sky.py`](film/title_sky.py), [`scenes/s12b_swarm.py`](film/scenes/s12b_swarm.py) | 968 | The city at night whose lit rooms spell the title, each letter its own neon colour with snow on every sill, and the swarm: every window lifts off its building and flies to its place in a letter. This is also the thumbnail. |
| [`film/outro.py`](film/outro.py), [`scenes/s13_outro.py`](film/scenes/s13_outro.py) | 383 | The rate-limit ending: the bench plate, the terminal strip and two candy-cane bars set in the clear sky, one slow push through the whole scene so on the cut to Santa only the gag changes. |
| [`film/stops.py`](film/stops.py), [`scenes/s04_nice.py`](film/scenes/s04_nice.py), [`scenes/s06_alter.py`](film/scenes/s06_alter.py), [`scenes/s09_second.py`](film/scenes/s09_second.py), [`scenes/stub.py`](film/scenes/stub.py) | 470 | The spoken stops: a shot table of plates cut on the lines with a slow drift, the therapist cutaway, and a real printed wall calendar with January circled. |
| [`blender/building2.py`](blender/building2.py), [`xmaslib.py`](blender/xmaslib.py) | 690 | The building on an extravagant Christmas street: bare trees wrapped in lights, a decorated fir, garlands and wreaths on every shop front, wrapped lamp posts, deeper snow, and a car at the kerb. `xmaslib.py` is the set dressing as plain mesh data. |
| [`blender/living2.py`](blender/living2.py), [`alter4.py`](blender/alter4.py), [`alter_room.py`](blender/alter_room.py), [`earrings.py`](blender/earrings.py) | 1,563 | Her living room dressed for Christmas, and the fireplace with her alter ego: knitted stockings with chenille letters, a real fire, and Santa-hat earrings hung from the ear lobes of the rig. |
| [`blender/stock7_part.py`](blender/stock7_part.py), [`present_plate.py`](blender/present_plate.py), [`bench3.py`](blender/bench3.py), [`snow_loop.py`](blender/snow_loop.py) | 421 | Embroidery and velvet materials for the stockings, the hero present with a blank tag (lettered in 2D, so it's sharp), the bench in the snow, and a seamless falling-snow loop in three depth layers. |

## By the numbers

- 3:56 long, 7,086 frames at 30 fps, finished at 1920×1080, all rendered on my Mac
- 12 windows, 1 building, 18 scenes
- 9,761 lines in this folder
- 98 lyric lines, 436 words
- 1 line on the list
- 2 Ultras, both at their usage limit

## Credits

Type: Anton, Caveat, Inter and JetBrains Mono (SIL Open Font License); the Claude Code terminal and the Apple Pay sheet
use the system fonts they use on a Mac, which aren't included. The car at the kerb is "Porsche 911 GT3 RS (991.1) '16"
by Mona x Supercars (sketchfab.com/Car2022), CC BY 4.0, modified (repainted, no crest). Lighting and set textures are
CC0 from [Poly Haven](https://polyhaven.com/), among them the christmas_photo_studio_04 sky.

Song, lyrics and concept by aditazzz, made with Suno and mastered through DistroKid (Mixea). The audio isn't in this
repo.
