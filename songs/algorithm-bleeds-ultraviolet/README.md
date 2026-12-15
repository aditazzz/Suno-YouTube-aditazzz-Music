# Algorithm Bleeds Ultraviolet

[![Algorithm Bleeds Ultraviolet: watch on YouTube](thumbnail.jpg)](https://youtu.be/ld_fdfL-vIo)

**▶ [Watch it on YouTube](https://youtu.be/ld_fdfL-vIo)**

<!-- model: Claude Fable 5.2 -->

> I left one comment on a story about the colours in a garage: purple, yellow, red. I never searched for a car. Then my feed turned
> purple, then the billboards, then the whole town, and now a purple race car is parked in my driveway next to my
> perfectly good white one. Did the algorithm read my mind, or did it put the idea there?

## What you see

The film never answers that question. Wherever the Ultraviolet reaches, things read a second way, and you can't tell
whether the light is showing what was already there or putting it there. Nobody drives the car.

- **The garage (0:00):** a low wide shot at floor level: the Ultraviolet nose with its DKWHEEL plate, a red jack, a
  racing-yellow tool chest. The camera pushes into the headlamp, the message about the colours goes out, and three
  windows open on the sung words "purple", "yellow", "red". Then the dive into "purple", down to the display's
  sub-pixels, recoloured to those same three colours.
- **The feed (0:45):** her phone, and posts you can actually read (pause on them: every one is a joke). The scroll
  becomes the road: a canyon at golden hour, a salt flat at sunset, the coast at blue hour, swiped like a carousel.
- **The town (1:23):** her feed laid out as streets. Night, wet, nobody around, and every billboard is a post. The town
  folds into the Explore grid: every post is a lit room set into a concrete wall that scrolls.
- **Dear Meta (2:18):** a plain diagnostic screen in a dark room logs every word of the bridge as engagement, and the
  confidence meter climbs to purchase intent.
- **Engine out (2:38):** the guitar solo in a factory hall: the engine hangs on its carrier and the finished car shows up
  first as a reflection in the polished floor.
- **The world is the scroll wheel (2:55):** the final chorus. Pull to refresh, launch, slow motion on the second drop,
  the old town rising in a wave, then the city curls into a tube and the car climbs the wall, roof to roof with its
  twin, until the whole world shrinks into one card in the feed.
- **The driveway (3:18):** an ordinary late afternoon, my white car, a laptop on its roof running a Claude Code
  session. The 911's own vertices leave the tool output, and the car is rendered in front of you, block by block.

## The code

The film is code I made with Claude: Claude Fable 5.2 directed and built it, with Claude Opus 5.5 on the routine work
(render chains, checks, packaging). Everything 3D is a Blender scene built from Python: the garage, the road, the town,
the Explore wall, the factory hall, the final chorus and the driveway, plus the 911 itself, rendered with Cycles on the
GPU of my Mac. The phone screens, the posts, the classifier display and the Claude Code session are drawn in code (Python
with Pillow and NumPy) and warped onto the glass in each frame. No video editor: one assembler stitches the frames to
the song.

Everything is timed to the song from one file. `timeline/timeline.json` holds the beats, bars and cue words measured on
the master and the separated vocal; every scene reads its frame numbers from it (`frame = round(seconds × 30)`), so a
camera move or a window opening lands on its sung word.

The film was made in seven sections, and each one went through several passes (a blocked animatic, a look round, a
rough cut, two refine passes after reviews). This folder holds the scripts that made the frames in the final cut. The
Blender files, the song, the fonts and the CC0 assets aren't here, and the section scripts import helpers from earlier
passes, so read it as the recipe rather than something that runs on its own.

<!-- excerpt: f_final_chorus/f2.py hero_frame -->

| File | Lines | What it is |
|---|---:|---|
| [`f_final_chorus/f2.py`](f_final_chorus/f2.py) | 1105 | The final chorus as one Blender scene and one camera, 13 shots on the measured music. The car's speed is integrated from a velocity curve shaped by the gear changes and a slowed world clock, and the city is a drum: it folds from flat road to canyon to a closed tube, and the car's lane climbs the wall (`hero_frame` keeps it glued to the curved road). |
| [`f_final_chorus/f2_comp.py`](f_final_chorus/f2_comp.py) | 140 | The 2D pieces on top of those frames: the hall going dark, the pull-to-refresh spinner that fills blade by blade and dissolves into the wheel, and the world shrinking into a card in the feed. |
| [`f_final_chorus/render_chain_f2.sh`](f_final_chorus/render_chain_f2.sh) | 55 | The resumable render chain: short GPU jobs through a queue, each chunk composited as it lands. |
| [`car/build_car_p4.py`](car/build_car_p4.py) | 240 | The 911's finish pass, run once on the model: chrome reflector bowls and a refractive projector lens in the headlamps, see-through tinted glass, real tyre rubber with a loaded contact patch, cross-drilled ceramic discs, and a faint pearl flake in the clear coat without touching the paint colour. |
| [`car/car_p4.py`](car/car_p4.py) | 671 | The one car module every section imports: loads the car, the Ultraviolet paint, the wing, the wheels and plates, and the rig that steers, spins the wheels and squats the body on its springs. |
| [`look/look_p3.py`](look/look_p3.py) | 296 | The look every section shares: Cycles settings, one AgX grade for the whole film, a small material library (concrete, graphite, glass, asphalt, brushed metal), and the rule that nothing glows unless it's a light. |
| [`timeline/tl.py`](timeline/tl.py) | 16 | The timing helper: cue words, bars and beat phase from [`timeline/timeline.json`](timeline/timeline.json). |
| [`a_garage/garage_epic.py`](a_garage/garage_epic.py) | 185 | The opening garage: the set, the car on the floor, and the camera move into the headlamp. |
| [`a_garage/hook_epic.py`](a_garage/hook_epic.py) | 441 | The garage's look layer, run at the end of the scene script: materials, the low morning sun through the open door, the closed room, the reflections that trace the car's nose. |
| [`a_garage/comp_epic.py`](a_garage/comp_epic.py) | 63 | The opening's composite, with the three colour windows snapped to the words as they're sung on the vocal stem. |
| [`b_feed_and_road/phoneB.py`](b_feed_and_road/phoneB.py) | 234 | Her phone shot: the feed rendered as a real interface, warped onto the phone's glass, flicked with vertical motion blur and stopped on the readable posts. |
| [`b_feed_and_road/phoneV2.py`](b_feed_and_road/phoneV2.py) | 345 | The later phone shots on top of it: a carousel post with a horizontal swipe on the beat, and a match cut from the post into the car's wheel. |
| [`b_feed_and_road/make_art.py`](b_feed_and_road/make_art.py) | 117 | The posts' artwork: each render with its punchline set on the image, sized so it reads on a phone. |
| [`b_feed_and_road/wB2.py`](b_feed_and_road/wB2.py) | 754 | The road world: the car's path, the canyon, the salt flat, the coast and the portal out of the feed. |
| [`b_feed_and_road/cutB2.py`](b_feed_and_road/cutB2.py) | 544 | The road's finished look: scanned CC0 cliffs with banded strata in the shader, boulders, scrub and gravel shoulders, distance haze, and the light swinging from golden hour to sunset to blue hour. |
| [`b_feed_and_road/compB2.py`](b_feed_and_road/compB2.py) | 151 | The road's composite: the wheel shrinking into the stories row, and the landscapes swiped sideways like a carousel. |
| [`c_town_and_hall/c_tl.py`](c_town_and_hall/c_tl.py) | 249 | The town's timeline as pure math: camera keys anchored to the car, to her or to the world, evaluated each frame and run through a Catmull-Rom so the camera can hand over between moving anchors without a jump. |
| [`c_town_and_hall/c_world_p3.py`](c_town_and_hall/c_world_p3.py) | 1008 | The town: the wet street, the facades and billboards that carry the posts, and the collapse into the Explore grid. |
| [`c_town_and_hall/hook_r3.py`](c_town_and_hall/hook_r3.py) | 736 | The Explore wall's look: every post a deep, warm-lit room behind glass in a concrete coffer, the blocks sliding on steel runners, the wall rising into haze. |
| [`d_classifier/ui_room.py`](d_classifier/ui_room.py) | 186 | The classifier display for "Dear Meta": plain and unbranded, one detection at a time, each on its lyric word. |
| [`d_classifier/d2.py`](d_classifier/d2.py), [`compRoom.py`](d_classifier/compRoom.py) | 154 | The 2D toolkit (fonts, drawing, perspective warp onto a frame, easing) and the composite onto the room's monitor. |
| [`m_factory/mballet_p3.py`](m_factory/mballet_p3.py) | 729 | The factory hall in the guitar solo: the engine on its carrier, the arms and the camera, keyed to the solo. |
| [`m_factory/hook_epic.py`](m_factory/hook_epic.py), [`compM.py`](m_factory/compM.py) | 184 | The camera tilting down so the floor carries the finished car's reflection, and the hand-over from the classifier's tach dial to the engine's crank pulley. |
| [`o_driveway/outro4.py`](o_driveway/outro4.py) | 483 | The driveway: the house front, the planted wall, a low golden sun, her car, and her rendered in the scene with a real shadow. |
| [`o_driveway/ui4.py`](o_driveway/ui4.py) | 296 | The laptop's Claude Code session as it really looks, her phone's post, and the last card. |
| [`o_driveway/comp4.py`](o_driveway/comp4.py) | 169 | The ending: inside the session, the 911's vertices fly out of the tool output into place, then the car arrives as a render pass, coarse samples first, then a denoise sweep from tail to nose. |
| [`finish/assemble_cut2.py`](finish/assemble_cut2.py) | 33 | The assembler: for every frame of the song, the newest pass of its section, then the master audio, film grain and BT.709 tags in one encode. |
| [`finish/yellow_lattice.py`](finish/yellow_lattice.py) | 99 | A last fix in 2D on finished frames: the sub-pixels of the dive recoloured from red, green, blue to purple, yellow, red. |
| [`finish/make_ig.py`](finish/make_ig.py) | 112 | The Instagram edit under three minutes, from a cut list: picture from the film, sound spliced from the master with short crossfades just before the downbeat. |

## By the numbers

- 3:44 long, 6,715 frames at 30 fps, finished at 1920×1080, rendered on my Mac
- 7 sections, about 9,800 lines of Python in this folder
- 1 comment on a story, 0 searches
- 1 purple car that followed me home

## Credits

3D car model: "Porsche 911 GT3 RS (991.1) '16" by Mona x Supercars (sketchfab.com/Car2022), CC BY 4.0, modified
(repainted Ultraviolet, yellow calipers, finish pass in `car/build_car_p4.py`). My white car in the driveway was built in
code for the film and isn't in this folder.

Set dressing, rock scans, textures and skies are CC0 from [Poly Haven](https://polyhaven.com/) (among them the
coastal and Namaqualand cliff scans, aerial_rocks_02, worn_asphalt, concrete_wall_008, rogland_moonlit_night and
syferfontein_18d_clear_puresky).

Song, lyrics and concept by aditazzz, made with Suno. The audio isn't in this repo; the timing derived from it is
(`timeline/timeline.json`).
