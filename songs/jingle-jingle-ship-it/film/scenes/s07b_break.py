"""Break after chant 1, 107.80-114.16 s (four loud bars). Outside: the building on the beat. The PROD sleigh with the present leaves window 7
and flies off over the roofs (shipped), the windows chase on the beats, window 8 answers, and the camera closes on window 8 for verse 2."""
import core as C, ext
T0, T1 = 108.74, 114.16          # r2: starts on the beat at 108.74 (was 107.80) so the sign-off sheet holds longer
SHOTS = [("the building on the beat, the sleigh ships, push to window 8", T0, T1)]
def render(t): return ext.break_shot(t, T0, T1, 8, "s08_official", launch=7)
