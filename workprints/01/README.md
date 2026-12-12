# Penn Station, circa 1911 · Workprint 01

[Silent MP4 on IPFS](https://gateway.pinata.cloud/ipfs/bafybeigyik27yiinp6zpek5kae6yvexy7hqtffgx6vr7qlj47z4awp5tq4) · 720 × 404 · 24 fps · no score

A new original Blender 4.2.3 scene (`hall.py`) with procedural period actors (`cast.py`) and an OpenCV grade (`grade.py`). The waiting room uses 277 × 103 × 150 feet as its dimensional reference. This is an interpretation, not a surveyed reconstruction. References: [Pennsylvania Railroad booklet](https://archive.org/details/pennsylvaniastat00penn) and Library of Congress, Historic American Buildings Survey, NY-5471.

## Rebuild from this directory

Use Blender 4.2.3, Python 3 with NumPy and OpenCV, and FFmpeg with minterpolate. The command overrides the script defaults for the workprint. Render every other frame, grade the sequence at 12 fps, then interpolate to 24 fps. The encoding command is a reconstruction, not a bit-exact recipe.

```sh
mkdir -p cut
blender -b -P hall.py --python-expr 'import bpy; s=bpy.context.scene; s.cycles.samples=4; s.render.resolution_percentage=75' -o //cut/f -s 1 -e 144 -j 2 -a
cd cut
python3 ../grade.py 'f*.png'
ffmpeg -framerate 12 -i p%04d.jpg -vf 'crop=720:404,minterpolate=fps=24' -an -c:v libx264 -pix_fmt yuv420p workprint-01.mp4
```
