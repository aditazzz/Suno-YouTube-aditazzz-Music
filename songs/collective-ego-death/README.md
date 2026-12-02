# Collective Ego Death

[![Collective Ego Death: watch on YouTube](thumbnail.jpg)](https://youtu.be/JIa_zQeYtlc)

**▶ [Watch it on YouTube](https://youtu.be/JIa_zQeYtlc)** · 🎧 [Spotify](https://open.spotify.com/track/5OHLlGx3Q9H8VpciWDMIdc)

<!-- model: Claude Fable 5.2 -->

> We built artificial intelligence to make ourselves more powerful. What if it makes us less attached to power?

## What you see

One golden line runs through the whole film, drawn like a living engraving on a dark metal plate. It keeps turning into
whatever the song is about, and in seven movements it goes from the pedestals we built at school, through the jungle,
the hammock and the orchid, to a toaster that makes better toast than its owner and a phone that only needs to hear "Hey."

- **I flew to the jungle for this (0:00):** a blinking cursor, then the trip on a phone that lights up as the Claude app. The line flies out, bursts into a star, and its dust settles into the two of them as stone. Verse 1 is drawn in things you can name: her chalkboard, his easel, the crate and the books they stand on. Then a small phone draws all of it again in a second and a half.
- **Collective ego death (0:50):** her own outline is redrawn again and again until it is a shell that cinches on every beat. It lets go in the post-chorus, the credentials come off as dust, life comes into her from the crown down, and she opens her eyes.
- **Does the orchid ever ask? (1:34):** the line becomes a stem and a flower opens. A cold apparatus measures it and reads out a score; the flower keeps opening past its measurement, and on "It was never zero-sum" a second bloom opens where the number was.
- **A bitter vine, a hammock bed (2:06):** she sleeps in a hammock woven on the beats. The net pulls taut, seven threads snap one per beat, and every thread lets go into fibres that stream across the frame and turn from gold to green.
- **The experience is now scalable (2:36):** the line holds her like a well-fitted mattress, then runs on both ways and grows into a tree, fork after fork, with her as the one warm point in it. A phone says "Hey".
- **We already are (3:03):** at the key change her outline unfurls like a fern into a bough of leaves and blossoms. It draws one small engraved star that turns real, the canopy turns into stars, and in the close-up she smiles and a single tear of light runs down her cheek.
- **My toaster makes better toast (3:42):** a hard cut to a toaster on a pedestal, engraved like a great invention. A thinner line does the math (the Lorenz equations, drawn as the path that never repeats), the line rears up into a great wave with the two of them at ease inside it, and it ends as the cursor of a chat box: "Hey Claude, does that make sense?" Sent. No reply.

## The code

The film is code I made with Claude: Claude Fable 5.2 drew every frame. It's plain Canvas 2D in JavaScript, drawn in
headless Chromium and saved frame by frame, with no WebGL, no 3D engine, no video editor and no image model. The look
is metal relief: variable-width engraved ribbons that glint with their orientation, plate texture, inlay shadow and
bloom, a tilting camera with depth of field, grain and vignette. The people are layered skin, hair and cloth in low
relief, shaded with copperplate stipple. Every scene is a function of the film frame number, so each move lands on the
word or beat it belongs to.

This folder holds the files the final cut was rendered from. The film was built over eight cuts, and the earlier
versions these files grew out of stay in the studio, so read this as the recipe rather than something that runs on its
own. The song isn't here either.

<!-- excerpt: living-line/a_connect8.js connect8 -->

| File | Lines | What it is |
|---|---:|---|
| [`living-line/a_connect8.js`](living-line/a_connect8.js) | 335 | The final chorus: her outline lets go and unfurls into a bough of blossoms, a star that turns real, the close-up with the tear of light. |
| [`living-line/a_open4.js`](living-line/a_open4.js) | 348 | The cold open and verse 1: the cursor, the phone, the star that settles into the two of them as stone, the pedestals drawn line by line. |
| [`living-line/a_shell8.js`](living-line/a_shell8.js) | 195 | The shell: her outline redrawn into rings that cinch on the beat and let her go. |
| [`living-line/a_orchid4.js`](living-line/a_orchid4.js), [`f_orchid.js`](living-line/f_orchid.js) | 221 | The orchid, the apparatus that scores it, and the second bloom. |
| [`living-line/a_weave6.js`](living-line/a_weave6.js), [`f_bridge6.js`](living-line/f_bridge6.js), [`f_bridge5.js`](living-line/f_bridge5.js) | 729 | The bridge: the hammock woven on the beats, the threads that snap and fray into green. |
| [`living-line/a_scale5.js`](living-line/a_scale5.js) | 189 | The line that holds her and grows into a tree; the phone that only needs "Hey". |
| [`living-line/a_toaster8.js`](living-line/a_toaster8.js), [`f_power8.js`](living-line/f_power8.js) | 426 | The spoken outro: the toaster, the Lorenz attractor, the great wave and the chat box at the end. |
| [`living-line/f_people8.js`](living-line/f_people8.js), [`f_people.js`](living-line/f_people.js), [`human.js`](living-line/human.js) | 680 | The two of them: faces, hair and clothes as engraved relief, from stone statue to alive. |
| [`living-line/a_look4.js`](living-line/a_look4.js), [`a_look5.js`](living-line/a_look5.js), [`f_wonder.js`](living-line/f_wonder.js), [`f_wonder5.js`](living-line/f_wonder5.js), [`f_rise4.js`](living-line/f_rise4.js), [`f_rest.js`](living-line/f_rest.js) | 1171 | The approved look frames the scenes are built from: the great wave, her in wonder, asleep, rising. |
| [`living-line/f_bloom.js`](living-line/f_bloom.js), [`f_objects.js`](living-line/f_objects.js), [`f_cradle.js`](living-line/f_cradle.js), [`f_phone.js`](living-line/f_phone.js), [`f_phone4.js`](living-line/f_phone4.js), [`f_cut4.js`](living-line/f_cut4.js) | 554 | Blossoms, the named objects of verse 1, the cradle of light, the phone and its screens. |
| [`living-line/lib.js`](living-line/lib.js), [`intaglio.js`](living-line/intaglio.js), [`sdf.js`](living-line/sdf.js) | 478 | The look: engraved ribbons, noise, text on a path, the metal relief and its glint, the tilt camera, distance fields for the contour rings. |
| [`living-line/render.js`](living-line/render.js), [`index.html`](living-line/index.html) | 162 | The renderer: headless Chromium (Playwright) draws each frame at 1.25x and saves it, resumable, with a status file that records any page error. |
| [`living-line/assemble8.py`](living-line/assemble8.py) | 156 | The edit: the seven scenes joined into the film in chunks, the master laid under it, and a frame-to-frame check for jumps. |

The fonts in `living-line/vendor/fonts/` are Cormorant Garamond and JetBrains Mono (SIL Open Font License). The song's
timing is in [`build/`](build/): every word's time measured on the vocal (`timed.json`) and the sections.

## By the numbers

- 4:40 long, 6,714 frames at 24 fps, finished at 1920×1080, all rendered on my MacBook
- 7 movements, 1 golden line, 8 cuts
- 5,600+ lines of code in the final film
- 1 toaster, 0 identity crises

## Credits

Song, lyrics and concept by aditazzz, made with Suno and mastered through DistroKid (Mixea). The audio isn't in this
repo; the timing data derived from it is (`build/`).
