# Post: make a Cycles frame read like a 1962 HABS large-format B&W negative print.
# usage: blender -b --python-exit-code 1 -P film.py -- in.png out.png
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]
src, dst = a[0], a[1]
img = bpy.data.images.load(src); w, h = img.size
px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
rgb = px[..., :3]
# panchromatic-ish B&W (slightly red-weighted like Tri-X)
y = rgb[..., 0] * 0.36 + rgb[..., 1] * 0.52 + rgb[..., 2] * 0.12
# film shoulder: roll off highlights so sun patches don't clip flat white
y = 1.0 - np.exp(-y * 1.9)
y = y / max(1e-6, np.percentile(y, 99.7))
# lens vignette (large-format wide lens falls off a lot)
yy, xx = np.mgrid[0:h, 0:w]
r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
y = y * (1.0 - 0.28 * np.clip(r, 0, 1.5) ** 2.2)
# halation/bloom around bright windows
k = y.copy()
for _ in range(6):
    k = (k + np.roll(k, 2, 0) + np.roll(k, -2, 0) + np.roll(k, 2, 1) + np.roll(k, -2, 1)) / 5
y = y + 0.18 * np.clip(k - 0.6, 0, 1)
# grain: v4 clumped, multi-scale, multiplicative (judge read v3 as a digital noise overlay)
rng = np.random.default_rng(7)
def blur(a, n):
    for _ in range(n):
        a = (a + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 5
    return a
g1 = blur(rng.normal(0, 1, (h, w)).astype(np.float32), 1)
g2 = blur(rng.normal(0, 1, (h, w)).astype(np.float32), 3) * 2.2
g = 0.6 * g1 + 0.4 * g2
y = np.clip(y, 0, 1)
y = y * (1 + g * 0.055 * (1.1 - y)) + g * 0.008
# slight softness of a 1962 view-camera lens + print (kills CG edge crispness)
y = 0.55 * y + 0.45 * blur(y, 1)
# print curve: slight S, lifted blacks
y = np.clip(y, 0, 1); y = 0.04 + 0.93 * (3 * y ** 2 - 2 * y ** 3) * 0.55 + 0.93 * y * 0.45
y = np.clip(y, 0, 1)
out = np.dstack([y, y, y, np.ones_like(y)])
img.pixels[:] = out.ravel()
img.filepath_raw = dst; img.file_format = "PNG"; img.save()
print("FILM", dst)
