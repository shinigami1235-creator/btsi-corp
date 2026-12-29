"""Trims each product out of its white photo into assets/cut/<slug>.webp.

Run after adding product photos: python tools/cutouts.py
Needs pillow, numpy and scipy. A product with no cut-out still shows its photo.
A photo that fills its frame, such as a screenshot, is skipped.
"""
import glob, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
from scipy import ndimage as nd

# Dark products photographed with a pale shadow need a lower limit for "white".
PALE = {"desq": 226, "radius": 226, "vset": 226, "powerstation": 226, "qor16": 226, "qor32": 226, "iq-aoip-mixing-console": 222, "studioengine": 236, "iport": 236, "fusion-aoip-mixing-console": 236,
        "omnia-9-audio-processor": 236, "omnia11": 236, "liveshot-rackmount": 236, "hx": 236, "ecos": 236, "axia-altus-se": 240, "telos-vx-duo": 240, "tsda-c-cube": 236}
# Antennas are open frames, so white seen between the rods goes too.
OPEN = {"psi-fm5clog", "psi-fmt", "psi-fmy4", "aldena-acf-02-02-218", "aldena-asr-03-02-318", "mika-desktop-mic-arm", "tv-mic-arm", "telos-infinity-beltpack"}
# Pale fronts that run to the bottom edge, so nothing is trimmed underneath.
NO_TRIM = {"teko-axon-30w", "raq", "tv-mic-arm", "mika-desktop-mic-arm", "telos-infinity-beltpack"}
# Pale front panels with straight edges: cropped to a rectangle, since the panel is as light as the paper.
BOX = {"echos3", "fm-digital-transmitter", "fm-solar-renewable", "fm-transmitters-20w-2000w"}
# White charts and screens that lose their content when the white goes.
WHOLE = {"emlab", "winsales"}

def cut(f):
    s = os.path.splitext(os.path.basename(f))[0]
    a = np.asarray(Image.open(f).convert("RGB")).astype(float)
    if s in WHOLE:
        return s, None
    if (np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]]).min(1) > 240).mean() < .8:
        return s, None
    low = a.min(2)
    lab, _ = nd.label(np.pad(low >= PALE.get(s, 185 if s.startswith("xda-") else 243), 1, constant_values=True))
    bg = (lab == lab[0, 0])[1:-1, 1:-1]
    if s in BOX:
        dark = low < 252
        ys = np.where(dark.mean(1) > .5)[0]
        xs = np.where(dark[ys.min():ys.max() + 1].mean(0) > .5)[0]
        bg[:] = True
        bg[ys.min():ys.max() + 1, xs.min():xs.max() + 1] = False
    if s in OPEN:
        holes, n = nd.label(low >= 250)
        wide = np.ptp(np.where(~bg)[1])
        size = np.bincount(holes.ravel())
        size[0] = 0      # small bright spots are highlights on the metal, so they stay
        bg |= (size > (.0012 * wide ** 2 if "mic-arm" in s else 0))[holes]
    # a pale reflection floating under the product is not part of it
    parts, n = nd.label(~bg)
    for i, box in enumerate(nd.find_objects(parts), 1):
        here = parts[box] == i
        if n > 1 and np.median(low[box][here]) > 222 and here.sum() < .2 * (~bg).sum():
            bg[box] |= here
    # the pale glow under a unit: going up each column, drop light pixels that end at a dark edge close by
    ys, xs = np.where(~bg)
    tall = ys.max() - ys.min()
    if s not in BOX and s not in NO_TRIM and (xs.max() - xs.min()) >= 2.2 * tall:
        cutat = np.full(low.shape[1], -1)
        for x in range(xs.min(), xs.max() + 1):
            col = np.where(~bg[:, x])[0]
            if len(col):
                y = end = col.max()
                while y > end - .22 * tall and low[y, x] > 120:
                    y -= 1
                if low[y, x] <= 120:
                    cutat[x] = y
        ok = np.where(cutat >= 0)[0]
        if len(ok) > .5 * (xs.max() - xs.min()):
            line = nd.median_filter(np.interp(np.arange(len(cutat)), ok, cutat[ok]), 31)
            bg |= np.arange(low.shape[0])[:, None] > line[None] + 1
    alpha = np.ones(low.shape)
    edge = nd.binary_dilation(bg, iterations=2) & ~bg
    alpha[bg] = 0
    alpha[edge] = 1 if s in BOX else np.clip((255 - low[edge]) / 60, 0, 1)
    m = alpha > .02
    a[m] = np.clip((a[m] - 255 * (1 - alpha[m])[:, None]) / alpha[m][:, None], 0, 255)
    ys, xs = np.where(alpha > .15)
    im = Image.fromarray(np.dstack([a, alpha * 255]).astype(np.uint8), "RGBA")
    im = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    im.save("assets/cut/%s.webp" % s, quality=88, method=4)
    return s, im.size

if __name__ == "__main__":
    os.makedirs("assets/cut", exist_ok=True)
    with ProcessPoolExecutor(5) as ex:
        out = dict(ex.map(cut, sorted(glob.glob("assets/products/*")), chunksize=6))
    print(sum(v is not None for v in out.values()), "cut out. Kept whole:", ", ".join(k for k, v in out.items() if not v))
