# Audio Twin (Hey Spotify)

[![Audio Twin (Hey Spotify): watch on YouTube](thumbnail.jpg)](https://www.youtube.com/@adita_zzz)

**▶ [Watch it on YouTube](https://www.youtube.com/@adita_zzz)** · 🎧 [Spotify](https://open.spotify.com/track/2mHRfGumtyFCugEmcmuRMy)

<!-- model: Claude Opus 5.5 -->

> Spotify gave me an audio twin, then refused to tell me who it is. So I wrote a petition. You sign it by pressing play.

## What you see

Ninety-three story cards, one for every line of the song, each sliding in on the word it belongs to. The bars at the
top fill as the vocal moves through the section, the colour disc in the corner pulses on the kick drum, and every
word lights up when it's sung.

- **The petition (0:00):** "This is not a song. This is a petition." Then the signature line: my Spotify artist card
  with its green play button, because pressing play is how you sign.
- **Out-streamed (0:23):** a play counter runs to 400 on one song, then ticks to 401. Somebody else. Okay. Okay.
- **Twin, twin, redacted twin (0:59):** the chorus, where every answer comes back REDACTED.
- **Statistically significant other (1:18):** "I mean friend," with the word it replaces struck through.
- **Hold the phone (1:33):** a playlist of the same three songs, and an eight-hour road trip drawn as a route.
- **New rule (2:01):** "Show me your Spotify," and an emotional availability check that comes back VERIFIED.
- **Not my mom (2:26):** the top-listener card, with Mom crossed out.
- **Spotify, cutie pie (3:06):** a contact card for a guy named Claude, a cursor drifting toward Cancel Premium, and a
  dictionary entry for "tenacious." The last card: "Your audio twin:" REDACTED.

## The code

The film is code I made with Claude: Claude Opus 5.5 wrote every card as a React component in
[Remotion](https://www.remotion.dev/), rendered frame by frame in headless Chrome, with no video editor and no image
model. Every card is a function of the frame number. The timing comes from the song itself: each line's time and each
word's time were measured on the separated vocal, and the kick drum's hits on the instrumental, so a card lands on its
word and the colour disc pulses with the beat.

The same timing drives two cuts: the 16:9 film for YouTube (`Cards.tsx`) and a vertical one in the style of Spotify
Wrapped 2026 (`CardsW.tsx`), which the Shorts are cut from.

This folder holds the files the final cut was rendered from. The song, the fonts and the images aren't here, so read it
as the recipe rather than something that runs on its own.

<!-- excerpt: remotion/Cards.tsx AudioTwinCards -->

| File | Lines | What it is |
|---|---:|---|
| [`remotion/Cards.tsx`](remotion/Cards.tsx) | 357 | The 16:9 film: the card for each line (the petition, the play counter, the road trip, the contact card, the dictionary entry), the slide from card to card, the section bars and the end card. |
| [`remotion/CardsW.tsx`](remotion/CardsW.tsx) | 438 | The vertical cut in the style of Wrapped 2026: ring auras drawn with layered strokes, wide centred type, story bars, the "Sign this petition" pill, and the covers. |
| [`remotion/lines.ts`](remotion/lines.ts) | 96 | Every line of the song with its time and its kind (sung, spoken, a big word, a clear screen), measured on the vocal. |
| [`remotion/wordtimes.json`](remotion/wordtimes.json) | 94 | The time of every word in every line, so each word lights up as it's sung. |
| [`remotion/kicks.json`](remotion/kicks.json) | 306 | The kick drum's hits, found on the instrumental, which drive the pulse. |
| [`remotion/Root.tsx`](remotion/Root.tsx) | 11 | The compositions: the 16:9 film, the vertical cut and the two covers. |
| [`remotion/index.ts`](remotion/index.ts) | 3 | Remotion's entry point. |

## By the numbers

- 3:38 long, 6,564 frames at 30 fps, finished at 1920×1080 and 1080×1920
- 93 story cards, each timed to the vocal
- 8 Shorts cut from the vertical
- 1 audio twin, still redacted

## Credits

Song, lyrics and concept by aditazzz, made with Suno. The audio isn't in this repo; the timing data derived from it is
(`remotion/lines.ts`, `remotion/wordtimes.json`, `remotion/kicks.json`).
