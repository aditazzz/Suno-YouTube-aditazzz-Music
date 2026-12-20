"""Wire the cast session's building plate into the film: python building_plate.py
Finds the twelve lit windows in build/cast_v1/building_lit_4k.png and writes film_v5/building_plate.json (the plate's own 3840x2160 pixels are
the exterior 'world'; scenes look at it through 16:9 framings). Delete the json to go back to the look round's 2D stand-in building."""
import os, json
import numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); CAST = os.environ.get("JJ_CAST") or os.path.join(os.path.dirname(HERE), "build", "cast_v1"); FILE = "building_lit_4k.png"
def main():
    im = np.asarray(Image.open(os.path.join(CAST, FILE)).convert("RGB")).astype(np.int32)
    assert im.shape[1] == 3840, im.shape
    warm = ((im[..., 0] - im[..., 2] > 28) & (im[..., 0] > 150)).astype(np.uint8); x0, x1, y0, y1 = 1690, 2150, 1090, 1600          # the hero facade's lit block
    sub = cv2.morphologyEx(cv2.morphologyEx(warm[y0:y1, x0:x1], cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(sub, 8)
    wins = [[int(x0 + s[0]), int(y0 + s[1]), int(x0 + s[0] + s[2]), int(y0 + s[1] + s[3])] for s in st[1:] if s[4] > 1200]
    wins.sort(key=lambda b: (round((b[1] - 1150) / 170), b[0])); assert len(wins) == 12, len(wins)
    cfg = dict(file=FILE, size=[3840, 2160], windows=wins,
               title_xh=150, title_cy=372,                      # 'jingle jingle ship it' piped big across the plate's sky (whole-building framing only)
               number_h=50,                                     # ink height of the piped window numbers, in plate px
               framings=dict(wide=[0, 0, 3840, 2160],           # the whole street, the sky for the title
                             cal=[1066, 700, 2773, 1660],       # the advent calendar: roof sign and the twelve windows, numbers at reading size
                             street=[1120, 1260, 2720, 2160]),   # the door, the marquee and the snow, the lower two rows of numbered windows above
               door=[1920, 2018], ground_y=2018, roof_y=862, facade=[1503, 2336], sign=[1695, 765, 2145, 861])
    json.dump(cfg, open(os.environ.get("JJ_PLATECFG") or os.path.join(HERE, "building_plate.json"), "w"), indent=1); print("wrote building_plate.json;", len(wins), "windows", wins[0], wins[-1])
if __name__ == "__main__": main()
