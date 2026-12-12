# Batch version of film.py for animation frames: same 1962 HABS print look, per-frame grain seed so grain dances.
# usage: blender -b -P film_seq.py -- in_dir out_dir
import bpy, sys, os, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]
src_dir, dst_dir = a[0], a[1]
os.makedirs(dst_dir, exist_ok=True)

def blur(x, n):
    for _ in range(n):
        x = (x + np.roll(x, 1, 0) + np.roll(x, -1, 0) + np.roll(x, 1, 1) + np.roll(x, -1, 1)) / 5
    return x

files = sorted(f for f in os.listdir(src_dir) if f.endswith(".png"))
vig = None
for i, fn in enumerate(files):
    img = bpy.data.images.load(os.path.join(src_dir, fn)); w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    rgb = px[..., :3]
    y = rgb[..., 0] * 0.36 + rgb[..., 1] * 0.52 + rgb[..., 2] * 0.12
    y = 1.0 - np.exp(-y * 1.9)
    y = y / 0.9  # fixed normalisation so exposure doesn't pump between frames
    if vig is None:
        yy, xx = np.mgrid[0:h, 0:w]
        r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
        vig = 1.0 - 0.28 * np.clip(r, 0, 1.5) ** 2.2
    y = y * vig
    k = blur(y.copy(), 6)
    y = y + 0.18 * np.clip(k - 0.6, 0, 1)
    rng = np.random.default_rng(1000 + i)
    g = 0.6 * blur(rng.normal(0, 1, (h, w)).astype(np.float32), 1) + 0.4 * 2.2 * blur(rng.normal(0, 1, (h, w)).astype(np.float32), 3)
    y = np.clip(y, 0, 1)
    y = y * (1 + g * 0.055 * (1.1 - y)) + g * 0.008
    y = 0.55 * y + 0.45 * blur(y, 1)
    y = y * (1 + 0.012 * np.sin(i * 1.7))  # faint projector flicker
    y = np.clip(y, 0, 1); y = 0.04 + 0.93 * (3 * y ** 2 - 2 * y ** 3) * 0.55 + 0.93 * y * 0.45
    y = np.clip(y, 0, 1)
    img.pixels[:] = np.dstack([y, y, y, np.ones_like(y)]).ravel()
    img.filepath_raw = os.path.join(dst_dir, fn); img.file_format = "PNG"; img.save()
    bpy.data.images.remove(img)
print("FILMSEQ", len(files))
