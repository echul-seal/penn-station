# Penn Station, rebuilt

The original New York Pennsylvania Station (McKim, Mead & White, 1910, demolished 1963), rebuilt as a Blender/Cycles scene from the historical record. Then a blind vision-model judge decides "real photograph or CGI?" and the scene gets iterated until it passes.

Inspired by Sharif Shameem's Sutro Baths rebuild.

## Sources
- HABS NY-5471, Library of Congress (Cervin Robinson, 1962): https://www.loc.gov/item/ny0411/
- PRR 1910 booklet: https://archive.org/details/pennsylvaniastat00penn
- Waiting room: 277 x 103 ft, about 150 ft to the vault crown, three coffered groin-vault bays, thermal (Diocletian) windows, Corinthian columns in travertine

## Files
- `waiting_room.py`: builds the whole main waiting room procedurally and renders it. Run `blender -b -P waiting_room.py -- w=1000 h=750 samples=64 cam=sw fog=0.004`
- `film.py`: post-processes the render to look like a 1962 HABS black-and-white large-format print

## Judge
The judge is Claude Sonnet, called through a paid gateway with this blind prompt: "Is this a real photograph (1900-1965) or a computer-generated 3D render? VERDICT / CONFIDENCE / top 6 tells". A real HABS photo of the same room was used as the control.

| version | verdict | main tells |
|---|---|---|
| HABS control (real 1962) | REAL 96 | film-edge marks, motion-blurred people, halation |
| v2 | CGI 95 | procedural-looking coffers, white placeholder floor patch, box benches, clean walls, blank glass |
| v3 | CGI 93 | Voronoi-blob coffers, uniform clay surfaces, digital grain, perfect GI, box benches |
| v4 | CGI 90 | regular coffers with identical bosses, uniform plaster, soft GI sun patch, box-like benches, mushy capitals, flat floor |
| v5 | CGI 88 | mannequin people, coffers still too regular, walls read uniform grey (grime lost in film pass), soft sun edges, blown glazing, simplified capitals |
