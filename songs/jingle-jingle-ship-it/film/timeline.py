"""The film's scene table. One row per scene: (id, t0, t1, title, ground, window number or None).
Times are seconds of the song; cuts sit on measured word onsets / kicks (see core.SPOKEN, core.CHANT*). A scene module film_v5/scenes/<id>.py
replaces the plain stub the moment it exists. Loud scenes (ground 'ivory') own their entrance: for the first ENTER seconds they show the
camera going through their window (core.through_window); the bar line / first word lands at t0 + ENTER."""
ENTER = 0.40
SCENES = [
    ("s00_open",       0.00,   3.00, "Cold open: the building, push in to window 1", "night", 1),
    ("s01_letter",     3.00,  12.30, "Window 1: the letter to Santa (the real terminal)", "night", 1),
    ("s01b_title",    12.30,  25.70, "Back outside, then through window 2: the title number (band in at 18.78)", "ivory", 2),
    ("s02_list",      25.70,  45.40, "Window 2: the list, one line long", "ivory", 2),
    ("s03_streak",    45.40,  54.60, "Window 3: nice since 3:30 pm, a login by the tree", "ivory", 3),
    ("s04_nice",      54.60,  67.93, "Stop: have I been nice? (her living room)", "night", 4),
    ("s05_prechorus", 67.93,  86.40, "Window 5: pre-chorus (not an addiction, business expense, job description)", "ivory", 5),
    ("s06_alter",     86.40,  93.60, "Window 6: one for me, one for my alter ego", "night", 6),
    ("s07_chant1",    93.60, 108.74, "Window 7: chant 1, then Who approved it? (sign-off sheet, stamp)", "ivory", 7),
    ("s07b_break",   108.74, 114.16, "Break: the building on the beat, the sleigh, into window 8", "night", 8),
    ("s08_official", 114.16, 144.24, "Window 8: verse 2 (her profile, it's official, Google it, months, twig tree, the card)", "ivory", 8),
    ("s09_second",   144.24, 153.26, "Stop: what's the second one for? (living room, the calendar)", "night", 9),
    ("s10_stocking", 153.26, 167.94, "Window 10: pre-chorus 2, the stocking as tall as the building", "ivory", 10),
    ("s10b_chant2",  167.94, 183.84, "Chant 2 (bigger, the conveyor), then Did we test it? (0 tests ran, stamp)", "ivory", 10),
    ("s11_applepay", 183.84, 195.12, "Stop: I have Apple Pay (her face, the receipt), then the break", "night", 11),
    ("s12_tag",      195.12, 207.44, "Window 12: all I got for Christmas, the tag, acted shocked", "ivory", 12),
    ("s12b_swarm",   207.44, 219.18, "Look what I can do! The city's windows swarm into JINGLE JINGLE SHIP IT, Claude as Santa, last chant", "night", 12),
    ("s13_outro",    219.18, 236.20, "Outro: the bench, usage limit on both, Hey Santa? Ho, ho, ho.", "night", None),
]
def scene_at(t):
    for s in SCENES:
        if s[1] <= t < s[2]: return s
    return SCENES[-1]
def get(sid): return next(s for s in SCENES if s[0] == sid)
