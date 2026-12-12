# Penn Station main waiting room, v1 block-out with real proportions.
# X = length (west -> east), Y = width (south -> north), Z = up. Metres.
import bpy, math, random, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a.split("=", 1) for a in argv)
RES_X = int(OPT.get("w", 1200)); RES_Y = int(OPT.get("h", 900))
SAMPLES = int(OPT.get("samples", 128))
CAM = OPT.get("cam", "sw")
OUT = OPT.get("out", "/home/sprite/penn/out/v1_" + CAM + ".png")
VOLUME = float(OPT.get("fog", 0.0))

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
random.seed(4)

L = 84.4; W = 31.4; R = W / 2; CROWN = 45.7; S = CROWN - R  # 1910 PRR booklet: 277 x 103 ft, 150 ft to roof
NB = 3; BAY = L / NB; A = BAY / 2
COLS_X = [-L / 2 + BAY * k for k in range(NB + 1)]

# ---------- materials ----------
def stone(name, col, rough=0.65, scale=1.2, pores=True, bump=0.25):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 10
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (col[0] * .82, col[1] * .80, col[2] * .76, 1)
    cr.color_ramp.elements[1].color = (min(1, col[0] * 1.1), min(1, col[1] * 1.1), min(1, col[2] * 1.08), 1)
    nt.links.new(n.outputs["Fac"], cr.inputs["Fac"])
    # v4 grime: soot settles in crevices (AO) + big blotchy water/soot stains + vertical streaks
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.6
    st = nt.nodes.new("ShaderNodeTexNoise"); st.inputs["Scale"].default_value = 0.18; st.inputs["Detail"].default_value = 8; st.inputs["Roughness"].default_value = 0.7
    nt.links.new(tc.outputs["Object"], st.inputs["Vector"])
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (3.0, 3.0, 0.15)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    sk = nt.nodes.new("ShaderNodeTexNoise"); sk.inputs["Scale"].default_value = 1.5; sk.inputs["Detail"].default_value = 4
    nt.links.new(mp.outputs["Vector"], sk.inputs["Vector"])
    sr = nt.nodes.new("ShaderNodeMapRange"); sr.inputs["From Min"].default_value = 0.42; sr.inputs["From Max"].default_value = 0.68
    sr.inputs["To Min"].default_value = 1.0; sr.inputs["To Max"].default_value = 0.62
    nt.links.new(st.outputs["Fac"], sr.inputs["Value"])
    kr = nt.nodes.new("ShaderNodeMapRange"); kr.inputs["From Min"].default_value = 0.45; kr.inputs["From Max"].default_value = 0.75
    kr.inputs["To Min"].default_value = 1.0; kr.inputs["To Max"].default_value = 0.8
    nt.links.new(sk.outputs["Fac"], kr.inputs["Value"])
    ar = nt.nodes.new("ShaderNodeMapRange"); ar.inputs["To Min"].default_value = 0.45; ar.inputs["To Max"].default_value = 1.0
    nt.links.new(ao.outputs["AO"], ar.inputs["Value"])
    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"
    nt.links.new(sr.outputs["Result"], m1.inputs[0]); nt.links.new(kr.outputs["Result"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"
    nt.links.new(m1.outputs["Value"], m2.inputs[0]); nt.links.new(ar.outputs["Result"], m2.inputs[1])
    gm = nt.nodes.new("ShaderNodeMix"); gm.data_type = "RGBA"; gm.blend_type = "MULTIPLY"; gm.inputs["Factor"].default_value = 1.0
    nt.links.new(cr.outputs["Color"], gm.inputs[6]); nt.links.new(m2.outputs["Value"], gm.inputs[7])
    nt.links.new(gm.outputs[2], b.inputs["Base Color"])
    h = nt.nodes.new("ShaderNodeTexNoise"); h.inputs["Scale"].default_value = 35; h.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], h.inputs["Vector"])
    height = h.outputs["Fac"]
    if pores:  # travertine pits
        v = nt.nodes.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 18
        nt.links.new(tc.outputs["Object"], v.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 0.08
        nt.links.new(v.outputs["Distance"], mr.inputs["Value"])
        mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
        nt.links.new(h.outputs["Fac"], mul.inputs[0]); nt.links.new(mr.outputs["Result"], mul.inputs[1])
        height = mul.outputs["Value"]
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.02
    nt.links.new(height, bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m

def plain(name, col, rough=0.5, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m

def floor_mat():
    m = stone("floor", (0.58, 0.53, 0.45), rough=0.38, scale=0.6, pores=False, bump=0.1)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = [n for n in nt.nodes if n.bl_idname == "ShaderNodeTexCoord"][0]
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 0.33; br.inputs["Mortar Size"].default_value = 0.004
    br.inputs["Color1"].default_value = (1, 1, 1, 1); br.inputs["Color2"].default_value = (0.86, 0.86, 0.86, 1)
    br.inputs["Mortar"].default_value = (0.35, 0.35, 0.35, 1); br.offset = 0.5
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    src = b.inputs["Base Color"].links[0].from_socket  # v4: now the grime mix, not the ramp
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    nt.links.new(src, mix.inputs[6]); nt.links.new(br.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    return m

M_TRAV = stone("travertine", (0.66, 0.58, 0.47))
M_TRAV_D = stone("travertine_dark", (0.55, 0.48, 0.39))
M_VAULT = stone("vault_plaster", (0.62, 0.58, 0.52), rough=0.85, scale=2.5, pores=True, bump=0.35)  # v2: cast "Roman travertine", grittier, less creamy
M_FLOOR = floor_mat()
M_IRON = plain("iron", (0.03, 0.03, 0.03), 0.6, 0.4)
M_WOOD = stone("oak", (0.24, 0.14, 0.07), rough=0.4, scale=6.0, pores=False, bump=0.08)  # v4: grain + wear

# ---------- mesh builder ----------
class MB:
    def __init__(self): self.v = []; self.f = []
    def add(self, verts, faces):
        o = len(self.v); self.v += verts; self.f += [tuple(i + o for i in fc) for fc in faces]
    def box(self, x0, x1, y0, y1, z0, z1):
        self.add([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)],
                 [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    def lathe(self, cx, cy, prof, segs=48, rfn=None):
        verts = []; faces = []
        for (r, z) in prof:
            for k in range(segs):
                t = 2 * math.pi * k / segs
                rr = rfn(r, z, t) if rfn else r
                verts.append((cx + rr * math.cos(t), cy + rr * math.sin(t), z))
        for i in range(len(prof) - 1):
            for k in range(segs):
                a = i * segs + k; b = i * segs + (k + 1) % segs
                faces.append((a, b, b + segs, a + segs))
        self.add(verts, faces)
    def flush(self, name, mat, smooth=False, solid=0.0):
        me = bpy.data.meshes.new(name); me.from_pydata(self.v, [], self.f); me.validate(); me.update()
        if smooth: me.shade_smooth()
        o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.data.materials.append(mat)
        if solid:
            md = o.modifiers.new("solid", "SOLIDIFY"); md.thickness = solid; md.offset = 0
        return o

# ---------- coffered groin vaults ----------
def coffer(u, v, P=4.4):  # v2: HABS 05/06 show big octagonal coffers, ~4-5 m pitch (v1 2.7 read as bubbles)
    p = (u / P - math.floor(u / P + 0.5)) * P; q = (v / P - math.floor(v / P + 0.5)) * P
    ap, aq = abs(p), abs(q)
    # v5: hand-cast variation per coffer (judge v4: "mathematical regularity, identical bosses")
    ci = math.floor(u / P + 0.5); cj = math.floor(v / P + 0.5)
    hsh = (math.sin(ci * 12.9898 + cj * 78.233) * 43758.5453) % 1.0
    hs2 = (math.sin(ci * 39.346 + cj * 11.135) * 24634.6345) % 1.0
    p += (hs2 - 0.5) * 0.05; q += (hsh - 0.5) * 0.05
    ap, aq = abs(p), abs(q)
    dj = 0.9 + 0.2 * hsh; rj = 0.8 + 0.4 * hs2
    if hsh > 0.93: rj = 0.0  # a few bosses lost/missing
    o = max(ap, aq)  # v4: square stepped coffers with crisp frames (judge read v3 octagons as Voronoi blobs)
    rr = math.hypot(p, q)
    if rr < P * 0.09 * rj: return 0.55 * dj  # rosette boss
    if rr < P * 0.13 * rj: return 0.80 * dj
    if o < P * 0.30: return 1.0 * dj
    if o < P * 0.335: return 0.72 * dj
    if o < P * 0.37: return 0.45 * dj
    if o < P * 0.40: return 0.25
    return 0.0

vault = MB()
N = 520  # v3: ~0.17 m step so coffer steps resolve as hard edges
for bi in range(NB):
    cx = -L / 2 + BAY * (bi + 0.5)
    verts = []
    for i in range(N + 1):
        al = -math.pi / 2 + math.pi * i / N
        for j in range(N + 1):
            be = -math.pi / 2 + math.pi * j / N
            x = cx + A * math.sin(al); y = R * math.sin(be)
            cA = math.cos(be); cB = math.cos(al)
            if cA >= cB:
                z = S + R * cA; d = coffer(x, R * be); n = (0, math.sin(be), math.cos(be))
            else:
                z = S + R * cB; d = coffer(y + 0.0, R * al); n = (math.sin(al), 0, math.cos(al))
            verts.append((x + n[0] * d, y + n[1] * d, z + n[2] * d))
    faces = []
    for i in range(N):
        for j in range(N):
            a = i * (N + 1) + j
            faces.append((a, a + N + 1, a + N + 2, a + 1))
    vault.add(verts, faces)
vault.flush("vaults", M_VAULT)

# ---------- walls (2D in wall plane, mapped to 3D) ----------
def wall_with_arch(mb, half, top, w, hs, rr, mapf, steps=32):
    # piers
    quads = []
    quads.append([(-half, 0), (-w / 2, 0), (-w / 2, top), (-half, top)])
    quads.append([(w / 2, 0), (half, 0), (half, top), (w / 2, top)])
    for k in range(steps):
        t0 = math.pi - math.pi * k / steps; t1 = math.pi - math.pi * (k + 1) / steps
        s0, z0 = rr * math.cos(t0), hs + rr * math.sin(t0)
        s1, z1 = rr * math.cos(t1), hs + rr * math.sin(t1)
        quads.append([(s0, z0), (s1, z1), (s1, top), (s0, top)])
    quads.append([(-w / 2, hs), (-w / 2, hs), (-w / 2, top), (-w / 2, top)]) if False else None
    for q in quads:
        mb.add([mapf(s, z) for s, z in q], [(0, 1, 2, 3)])
    # arch soffit + jambs (reveal depth)
    d = 1.4
    for k in range(steps):
        t0 = math.pi - math.pi * k / steps; t1 = math.pi - math.pi * (k + 1) / steps
        p = [(rr * math.cos(t0), hs + rr * math.sin(t0)), (rr * math.cos(t1), hs + rr * math.sin(t1))]
        mb.add([mapf(p[0][0], p[0][1], -d), mapf(p[1][0], p[1][1], -d), mapf(p[1][0], p[1][1], d), mapf(p[0][0], p[0][1], d)], [(0, 1, 2, 3)])
    for sx in (-w / 2, w / 2):
        mb.add([mapf(sx, 0, -d), mapf(sx, hs, -d), mapf(sx, hs, d), mapf(sx, 0, d)], [(0, 1, 2, 3)])

def lunette(mb_frame, mb_bars, half, rad, mapf, inset=1.3, steps=48):
    ia, ir = half - inset, rad - inset
    for k in range(steps):
        t0 = math.pi * k / steps; t1 = math.pi * (k + 1) / steps
        o0 = (half * math.cos(t0), S + rad * math.sin(t0)); o1 = (half * math.cos(t1), S + rad * math.sin(t1))
        i0 = (ia * math.cos(t0), S + 0.6 + (ir - 0.6) * math.sin(t0)); i1 = (ia * math.cos(t1), S + 0.6 + (ir - 0.6) * math.sin(t1))
        mb_frame.add([mapf(*o0), mapf(*o1), mapf(*i1), mapf(*i0)], [(0, 1, 2, 3)])
        # reveal
        mb_frame.add([mapf(*i0, -0.9), mapf(*i1, -0.9), mapf(*i1, 0.9), mapf(*i0, 0.9)], [(0, 1, 2, 3)])
    mb_frame.add([mapf(-half, S), mapf(half, S), mapf(ia, S + 0.6), mapf(-ia, S + 0.6)], [(0, 1, 2, 3)])
    top = lambda s: S + 0.6 + (ir - 0.6) * math.sqrt(max(0, 1 - (s / ia) ** 2))
    # v4: actual glazing (judge: blank white glass), fan of quads at the wall plane
    if GLASS is not None:
        for k in range(steps):
            s0 = -ia + 2 * ia * k / steps; s1 = -ia + 2 * ia * (k + 1) / steps
            GLASS.add([mapf(s0, S + 0.6, 0.02), mapf(s1, S + 0.6, 0.02), mapf(s1, top(s1), 0.02), mapf(s0, top(s0), 0.02)], [(0, 1, 2, 3)])
    # two heavy mullions (thermal window = 3 lights)
    for sx in (-ia / 3, ia / 3):
        h = top(sx); bw = 0.45
        mb_frame.add([mapf(sx - bw, S + 0.6, -0.5), mapf(sx + bw, S + 0.6, -0.5), mapf(sx + bw, h, -0.5), mapf(sx - bw, h, -0.5)], [(0, 1, 2, 3)])
        mb_frame.add([mapf(sx - bw, S + 0.6, 0.5), mapf(sx + bw, S + 0.6, 0.5), mapf(sx + bw, h, 0.5), mapf(sx - bw, h, 0.5)], [(0, 1, 2, 3)])
        mb_frame.add([mapf(sx - bw, S + 0.6, -0.5), mapf(sx - bw, h, -0.5), mapf(sx - bw, h, 0.5), mapf(sx - bw, S + 0.6, 0.5)], [(0, 1, 2, 3)])
        mb_frame.add([mapf(sx + bw, S + 0.6, -0.5), mapf(sx + bw, h, -0.5), mapf(sx + bw, h, 0.5), mapf(sx + bw, S + 0.6, 0.5)], [(0, 1, 2, 3)])
    # iron muntin grid
    bw = 0.05; step = 1.45
    s = -ia + step
    while s < ia:
        h = top(s)
        mb_bars.add([mapf(s - bw, S + 0.6, 0), mapf(s + bw, S + 0.6, 0), mapf(s + bw, h, 0), mapf(s - bw, h, 0)], [(0, 1, 2, 3)])
        mb_bars.add([mapf(s, S + 0.6, -0.08), mapf(s, S + 0.6, 0.08), mapf(s, h, 0.08), mapf(s, h, -0.08)], [(0, 1, 2, 3)])
        s += step
    z = S + 0.6 + step
    while z < S + ir:
        e = ia * math.sqrt(max(0, 1 - ((z - S - 0.6) / (ir - 0.6)) ** 2))
        mb_bars.add([mapf(-e, z - bw, 0), mapf(e, z - bw, 0), mapf(e, z + bw, 0), mapf(-e, z + bw, 0)], [(0, 1, 2, 3)])
        mb_bars.add([mapf(-e, z, -0.08), mapf(e, z, -0.08), mapf(e, z, 0.08), mapf(-e, z, 0.08)], [(0, 1, 2, 3)])
        z += step

GLASS = MB()
walls = MB(); frames = MB(); bars = MB()
for side in (-1, 1):
    for bi in range(NB):
        cx = -L / 2 + BAY * (bi + 0.5)
        mapf = (lambda cx, side: (lambda s, z, d=0.0: (cx + s, side * (R + d), z)))(cx, side)
        wall_with_arch(walls, A, S, 11.0, 12.5, 5.5, mapf)
        lunette(frames, bars, A, R, mapf)
    mapf = (lambda side: (lambda s, z, d=0.0: (side * (L / 2 + d), s, z)))(side)
    wall_with_arch(walls, R, S, 14.0, 11.0, 7.0, mapf)
    lunette(frames, bars, R, R, mapf)
walls.flush("walls", M_TRAV, solid=1.0)
frames.flush("window_frames", M_TRAV)
bars.flush("muntins", M_IRON)
# v4 glazing: dirty, slightly diffusing old glass (translucent so the sun still comes through)
M_GLASS = bpy.data.materials.new("old_glass"); M_GLASS.use_nodes = True
_nt = M_GLASS.node_tree; _out = _nt.nodes["Material Output"]; _nt.nodes.remove(_nt.nodes["Principled BSDF"])
_tr = _nt.nodes.new("ShaderNodeBsdfTransparent"); _tr.inputs["Color"].default_value = (0.82, 0.80, 0.74, 1)
_tl = _nt.nodes.new("ShaderNodeBsdfTranslucent"); _tl.inputs["Color"].default_value = (0.7, 0.68, 0.62, 1)
_nz = _nt.nodes.new("ShaderNodeTexNoise"); _nz.inputs["Scale"].default_value = 0.6; _nz.inputs["Detail"].default_value = 6
_mr = _nt.nodes.new("ShaderNodeMapRange"); _mr.inputs["To Min"].default_value = 0.15; _mr.inputs["To Max"].default_value = 0.55
_nt.links.new(_nz.outputs["Fac"], _mr.inputs["Value"])
_mx = _nt.nodes.new("ShaderNodeMixShader"); _nt.links.new(_mr.outputs["Result"], _mx.inputs[0])
_nt.links.new(_tr.outputs[0], _mx.inputs[1]); _nt.links.new(_tl.outputs[0], _mx.inputs[2])
_nt.links.new(_mx.outputs[0], _out.inputs["Surface"])
GLASS.flush("glass", M_GLASS)

# ---------- entablature band, cornice ----------
ent = MB()
E0, E1 = 23.0, 26.6
for side in (-1, 1):
    y0 = side * R
    ent.box(-L / 2, L / 2, min(y0, y0 - side * 0.7), max(y0, y0 - side * 0.7), E0, E1)
    ent.box(-L / 2, L / 2, min(y0, y0 - side * 1.5), max(y0, y0 - side * 1.5), E1 - 0.55, E1)
    ent.box(-L / 2, L / 2, min(y0, y0 - side * 1.0), max(y0, y0 - side * 1.0), E0 + 1.2, E0 + 1.35)
    ent.box(-L / 2, L / 2, min(y0, y0 - side * 1.1), max(y0, y0 - side * 1.1), S - 0.4, S)
    x0 = side * L / 2
    ent.box(min(x0, x0 - side * 0.7), max(x0, x0 - side * 0.7), -R, R, E0, E1)
    ent.box(min(x0, x0 - side * 1.5), max(x0, x0 - side * 1.5), -R, R, E1 - 0.55, E1)
    ent.box(min(x0, x0 - side * 1.1), max(x0, x0 - side * 1.1), -R, R, S - 0.4, S)
ent.flush("entablature", M_TRAV)

# ---------- Corinthian columns ----------
cols = MB(); caps = MB()
def column(cx, cy, side):
    cols.box(cx - 1.65, cx + 1.65, cy - 1.65, cy + 1.65, 0, 0.35)
    cols.box(cx - 1.5, cx + 1.5, cy - 1.5, cy + 1.5, 0.35, 2.9)
    cols.box(cx - 1.65, cx + 1.65, cy - 1.65, cy + 1.65, 2.9, 3.2)
    cols.box(cx - 1.35, cx + 1.35, cy - 1.35, cy + 1.35, 3.2, 3.5)
    cols.lathe(cx, cy, [(1.28, 3.5), (1.33, 3.6), (1.28, 3.72), (1.12, 3.78), (1.06, 3.9), (1.1, 3.96), (1.18, 4.02), (1.12, 4.1), (1.0, 4.12)], 64)
    z0, z1 = 4.12, 20.6
    prof = []
    for k in range(48):
        t = k / 47; z = z0 + (z1 - z0) * t
        r = 1.0 - 0.15 * max(0, (t - 0.33) / 0.67) ** 1.6
        prof.append((r, z))
    nfl = 24
    def flute(r, z, th):
        f = (th / (2 * math.pi) * nfl) % 1.0
        if 0.08 < f < 0.92:
            u = (f - 0.08) / 0.84
            return r - 0.075 * r * math.sqrt(max(0, 1 - (2 * u - 1) ** 2))
        return r
    cols.lathe(cx, cy, prof, nfl * 8, flute)
    cols.lathe(cx, cy, [(0.85, 20.6), (0.93, 20.66), (0.93, 20.78), (0.86, 20.84)], 64)
    # capital: bell with two rows of leaves faked by angular lobes
    cprof = [(0.86, 20.84 + 2.0 * k / 20) for k in range(21)]
    def leaves(r, z, th):
        t = (z - 20.84) / 2.0
        base = 0.86 + 0.42 * t ** 1.4
        row = 1 if t > 0.38 else 0
        ph = th * 8 + (math.pi / 8 if row else 0)
        lobe = max(0, math.cos(ph)) ** 0.6
        tt = (t - 0.38) / 0.62 if row else t / 0.45
        bulge = 0.16 * math.sin(math.pi * min(1, max(0, tt))) * lobe
        curl = 0.12 * max(0, tt - 0.75) * 4 * lobe
        return base + bulge + curl + 0.02 * math.sin(th * 40 + z * 30)
    caps.lathe(cx, cy, cprof, 192, leaves)
    caps.box(cx - 1.55, cx + 1.55, cy - 1.55, cy + 1.55, 22.84, 23.0)
    # volutes (corner scrolls, crude)
    for dx in (-1, 1):
        for dy in (-1, 1):
            caps.box(cx + dx * 1.15 - 0.22, cx + dx * 1.15 + 0.22, cy + dy * 1.15 - 0.22, cy + dy * 1.15 + 0.22, 22.3, 22.84)
    # entablature block back to the wall
    wy = side * R
    ent2 = MB()
    y0, y1 = sorted((cy - side * 1.75, wy))
    cols.box(cx - 1.75, cx + 1.75, y0, y1, E0, E1 - 0.55)
    y0, y1 = sorted((cy - side * 2.1, wy))
    cols.box(cx - 2.1, cx + 2.1, y0, y1, E1 - 0.55, E1)
    cols.box(cx - 1.75, cx + 1.75, *sorted((cy - side * 1.75, wy)), E1, S)

for side in (-1, 1):
    for x in COLS_X:
        xx = max(-L / 2 + 2.6, min(L / 2 - 2.6, x))
        column(xx, side * (R - 3.0), side)
cols.flush("columns", M_TRAV, smooth=False)
caps.flush("capitals", M_TRAV_D)

# ---------- floor, side halls, enclosure ----------
fl = MB(); fl.add([(-80, -60, 0), (80, -60, 0), (80, 60, 0), (-80, 60, 0)], [(0, 1, 2, 3)]); fl.flush("floor", M_FLOOR)
enc = MB()
HW = 14.0; HH = 24.0
for side in (-1, 1):
    enc.box(-L / 2 - 12, L / 2 + 12, *sorted((side * (R + HW), side * (R + HW + 1))), 0, HH)
    enc.box(-L / 2 - 12, L / 2 + 12, *sorted((side * R, side * (R + HW))), HH, HH + 1)
    enc.box(*sorted((side * (L / 2 + 12), side * (L / 2 + 13))), -R - HW, R + HW, 0, HH)
    enc.box(*sorted((side * L / 2, side * (L / 2 + 12))), -R, R, HH, HH + 1)
enc.flush("halls", M_TRAV_D)

# benches: long oak benches down the middle of the hall
bn = MB()
for bx in (-32, -16, 0, 16, 32):
    for by in (-6.0, -2.2, 2.2, 6.0):
        bx2 = bx + random.uniform(-0.25, 0.25); by2 = by + random.uniform(-0.08, 0.08)  # v4: not CAD-perfect
        for sx0 in (-5.0, 0.05):  # two 5 m sections with a gap, armrests between
            x0 = bx2 + sx0; x1 = x0 + 4.95
            for k in range(5):  # seat slats
                yk = by2 - 0.5 + k * 0.205
                bn.box(x0, x1, yk, yk + 0.18, 0.43, 0.47 + random.uniform(-0.004, 0.004))
            bn.box(x0, x1, by2 - 0.09, by2 + 0.09, 0.47, 0.52)  # spine rail
            for zk in (0.62, 0.78, 0.94):  # back slats
                bn.box(x0, x1, by2 - 0.035, by2 + 0.035, zk, zk + 0.11)
            bn.box(x0, x1, by2 - 0.06, by2 + 0.06, 1.05, 1.1)  # top rail
            for ax in (x0, x1 - 0.09):  # armrest ends with turned-ish post
                bn.box(ax, ax + 0.09, by2 - 0.55, by2 + 0.55, 0.0, 0.09)
                bn.box(ax, ax + 0.09, by2 - 0.55, by2 + 0.55, 0.66, 0.72)
                for py in (-0.48, 0.48):
                    bn.lathe(ax + 0.045, by2 + py, [(0.035, 0.0), (0.05, 0.08), (0.03, 0.2), (0.045, 0.4), (0.03, 0.55), (0.04, 0.66)], segs=10)
                bn.box(ax, ax + 0.09, by2 - 0.05, by2 + 0.05, 0.0, 1.1)
bn.flush("benches", M_WOOD, smooth=True)

# v5: people. Every real HABS/PRR photo of this room has travellers in it; an empty hall reads as CGI.
# Lathe figures (coat, shoulders, head, hat), dark wool, a few seated on benches. Walkers get a short
# displacement keyframe so Cycles motion blur smears them like a 1/8 s exposure.
M_COAT = plain("wool", (0.035, 0.032, 0.03), 0.95)
M_SKIN = plain("skin", (0.42, 0.3, 0.24), 0.6)
random.seed(1910)
def person(x, y, h=1.75, seated=False, walk=None, idx=0):
    pm = MB(); hm = MB()
    s = h / 1.75
    if seated:
        prof = [(0.0, 0.43), (0.2, 0.43), (0.22, 0.6), (0.2, 0.95), (0.23, 1.15), (0.12, 1.25), (0.0, 1.27)]
        hz = 1.27
    else:
        flare = random.uniform(0.2, 0.3)
        prof = [(0.0, 0.0), (0.09, 0.0), (0.1, 0.45), (flare, 0.5), (0.2, 1.0), (0.24, 1.38), (0.13, 1.47), (0.0, 1.49)]
        hz = 1.49
    pm.lathe(x, y, [(r * s, z * s) for r, z in prof], segs=12)
    hm.lathe(x, y, [(0.0, hz * s), (0.07 * s, (hz + 0.02) * s), (0.095 * s, (hz + 0.12) * s), (0.07 * s, (hz + 0.22) * s), (0.0, (hz + 0.24) * s)], segs=10)
    if random.random() < 0.7:  # fedora / homburg
        pm.lathe(x, y, [(0.0, (hz + 0.2) * s), (0.17 * s, (hz + 0.2) * s), (0.17 * s, (hz + 0.215) * s), (0.1 * s, (hz + 0.22) * s), (0.095 * s, (hz + 0.31) * s), (0.0, (hz + 0.31) * s)], segs=12)
    o = pm.flush("person_%d" % idx, M_COAT, smooth=True); oh = hm.flush("head_%d" % idx, M_SKIN, smooth=True)
    if walk is not None:
        for ob in (o, oh):
            ob.location = (0, 0, 0); ob.keyframe_insert("location", frame=1)
            ob.location = (walk[0], walk[1], 0); ob.keyframe_insert("location", frame=2)
            for fc in ob.animation_data.action.fcurves:
                fc.extrapolation = "LINEAR"
                for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
for i in range(int(OPT.get("people", 34))):
    x = random.uniform(-L / 2 + 4, L / 2 - 4); y = random.uniform(-R + 2.5, R - 2.5)
    if abs(y) < 7.2 and any(abs(x - bx) < 5.6 for bx in (-32, -16, 0, 16, 32)):
        continue
    ang = random.uniform(0, 2 * math.pi); sp = random.choice([0.0, 0.0, 0.17, 0.17, 0.17])
    if sp and OPT.get("cam") == "walk": sp = 0.058  # real walking pace at 24 fps; stills keep a 1/8 s-style smear
    person(x, y, h=random.uniform(1.6, 1.85), walk=(sp * math.cos(ang), sp * math.sin(ang)) if sp else None, idx=i)
for i in range(14):
    bx = random.choice((-32, -16, 0, 16, 32)) + random.uniform(-4.5, 4.5); by = random.choice((-6.0, -2.2, 2.2, 6.0))
    person(bx, by + random.choice((-0.3, 0.3)), h=random.uniform(1.6, 1.8), seated=True, idx=100 + i)

# ---------- light ----------
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = float(OPT.get("sun", 7.0)); sun.data.angle = math.radians(0.6)
sun.data.color = (1.0, 0.96, 0.9)  # v2: less warm
d = Vector((0.55, 0.62, -0.56)).normalized()
sun.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
sc.collection.objects.link(sun)
for side in (-1, 1):
    al = bpy.data.objects.new("hall_glow", bpy.data.lights.new("hall_glow%d" % side, "AREA"))
    al.data.energy = 60000; al.data.size = 10; al.data.color = (1.0, 0.85, 0.65)
    al.location = (side * (L / 2 + 6), 0, HH - 1); sc.collection.objects.link(al)
world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.55, 0.65, 0.85, 1); bg.inputs["Strength"].default_value = float(OPT.get("sky", 1.6))
if VOLUME > 0:
    vb = MB(); vb.box(-L / 2, L / 2, -R, R, 0, CROWN + 1); vo = vb.flush("air", plain("x", (1, 1, 1)))
    vm = bpy.data.materials.new("haze"); vm.use_nodes = True; nt = vm.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    vs = nt.nodes.new("ShaderNodeVolumeScatter"); vs.inputs["Density"].default_value = VOLUME; vs.inputs["Anisotropy"].default_value = 0.6
    nt.links.new(vs.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    vo.data.materials.clear(); vo.data.materials.append(vm)

# ---------- camera ----------
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.sensor_width = 36
if CAM == "sw":
    loc = Vector((-L / 2 + 7, -R + 7.5, 1.6)); tgt = Vector((L / 2, R * 0.55, 1.6)); cam.data.lens = 17; shift = 0.28
else:  # axial from west end
    loc = Vector((-L / 2 + 4, 0, 1.6)); tgt = Vector((L / 2, 0, 1.6)); cam.data.lens = 16; shift = 0.22
cam.location = loc
yaw = math.atan2(tgt.y - loc.y, tgt.x - loc.x)
cam.rotation_euler = (math.radians(90), 0, yaw - math.pi / 2)
cam.data.shift_y = shift
cam.data.clip_end = 500
# v4: walk-through camera. Walk in from the west arch along the hall axis, drifting slightly
# south and panning, eye height 1.65 m with a faint handheld bob; frames set by frames=N.
if CAM == "walk":
    NF = int(OPT.get("frames", 240)); sc.frame_start = 1; sc.frame_end = NF
    sc.render.fps = 24
    cam.data.lens = 18; cam.data.shift_y = 0.22
    for f in range(1, NF + 1, 4):
        t = (f - 1) / max(1, NF - 1); e = t * t * (3 - 2 * t)
        x = -L / 2 - 8 + e * (L * 0.62)
        y = -2.5 + 1.8 * math.sin(e * math.pi * 0.9)
        z = 1.65 + 0.015 * math.sin(f * 0.52)
        yaw = math.radians(-6 + 14 * e) + 0.004 * math.sin(f * 0.31)
        cam.location = (x, y, z)
        cam.rotation_euler = (math.radians(90 + 0.3 * math.sin(f * 0.23)), 0.002 * math.sin(f * 0.17), yaw - math.pi / 2)
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)

# ---------- render ----------
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 4; sc.cycles.glossy_bounces = 2
sc.render.resolution_x = RES_X; sc.render.resolution_y = RES_Y
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
sc.view_settings.exposure = float(OPT.get("ev", 0.0))
sc.render.filepath = OUT
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 1.0 if CAM != "walk" else 0.5
bpy.ops.wm.save_as_mainfile(filepath="/home/sprite/penn/waiting_room.blend")
if CAM == "walk":  # frames as PNGs (OUT is a prefix like /path/walk_####); film.py + ffmpeg afterwards
    fs = int(OPT.get("fstart", 1)); fe = int(OPT.get("fend", sc.frame_end))
    sc.frame_start = fs; sc.frame_end = fe
    sc.render.image_settings.file_format = "PNG"
    sc.render.use_overwrite = False; sc.render.use_placeholder = True  # resumable: a dropped box only loses the frame in flight
    bpy.ops.render.render(animation=True)
else:
    bpy.ops.render.render(write_still=True)
print("DONE", OUT)
