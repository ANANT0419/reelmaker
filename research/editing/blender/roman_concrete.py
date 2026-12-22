"""Blender feasibility test (owner via lead, Dec 22): one 12 s scene in the Zack D. Films style.

    blender -b --factory-startup --python research/editing/blender/roman_concrete.py -- \
        TIMELINE.json ASSETS_DIR OUT_DIR [WIDTH HEIGHT FPS SAMPLES]

"Roman concrete heals itself": a harbour wall at sunset over a moving sea, "2,000 YEARS" in the scene, then a
macro of a crack opening, seawater running in, a lime lump dissolving and crystals growing to seal it.
A new camera every 1-2 s, every camera moving. Shot times come from the narration timeline (narrate.py).
Assets: Poly Haven (CC0) belfast_sunset HDRI and chipped_concrete textures. Cycles here (no GPU in the cloud);
on the owner's M1 the same file renders with EEVEE on Metal.
"""
import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
TL, ASSETS, OUT = Path(argv[0]), Path(argv[1]), Path(argv[2])
W, H, FPS, SAMPLES = (int(argv[3]), int(argv[4]), int(argv[5]), int(argv[6])) if len(argv) > 6 and argv[3].isdigit() else (720, 1280, 30, 10)
ENGINE = next((a for a in argv if a in ("EEVEE", "CYCLES")), "CYCLES")   # EEVEE on the Mac (Metal), Cycles on CPU
FONT = Path(__file__).resolve().parents[3] / "assets" / "fonts" / "BebasNeue-Regular.ttf"
tl = json.loads(TL.read_text())
T = {s["id"]: (s["start"], s["end"]) for s in tl["shots"]}
END = tl["total"]
f = lambda t: int(round(t * FPS)) + 1          # seconds -> frame

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene
if ENGINE == "EEVEE":
    for eid in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            sc.render.engine = eid; break
        except TypeError:
            continue
    sc.eevee.taa_render_samples = max(16, SAMPLES)
    try:
        sc.eevee.use_raytracing = True
    except AttributeError:
        pass
else:
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
print("ENGINE", sc.render.engine)
sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, f(END)
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.4
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Punchy"
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = str(OUT / "f_")

# ---------- world: sunset HDRI ----------
world = bpy.data.worlds.new("sky"); sc.world = world; world.use_nodes = True
nt = world.node_tree; nt.nodes.clear()
env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(str(ASSETS / "sky2.hdr"))
mp = nt.nodes.new("ShaderNodeMapping"); tc = nt.nodes.new("ShaderNodeTexCoord")
mp.inputs["Rotation"].default_value[2] = math.radians(200)
bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = 0.9
out = nt.nodes.new("ShaderNodeOutputWorld")
nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); nt.links.new(mp.outputs[0], env.inputs["Vector"])
nt.links.new(env.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], out.inputs[0])

sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 4.5; sun.color = (1.0, 0.93, 0.82); sun.angle = math.radians(3)
so = bpy.data.objects.new("sun", sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(55), 0, math.radians(-25))


def mat(name, color, rough=0.5, emit=0.0, metal=0.0, trans=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if trans:
        b.inputs["Transmission Weight"].default_value = trans
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1); b.inputs["Emission Strength"].default_value = emit
    return m


# ---------- sea: Ocean modifier ----------
bpy.ops.mesh.primitive_plane_add(size=2); sea = bpy.context.object; sea.name = "sea"
oc = sea.modifiers.new("ocean", "OCEAN"); oc.resolution = 10; oc.spatial_size = 120; oc.size = 1.0
oc.repeat_x = oc.repeat_y = 6; oc.wave_scale = 0.6; oc.choppiness = 1.0; oc.wind_velocity = 7
sea.location = (-200, -360, -0.6)
oc.time = 1.0; oc.keyframe_insert("time", frame=1); oc.time = 1.0 + END; oc.keyframe_insert("time", frame=f(END))
sea.data.materials.append(mat("water", (0.0, 0.07, 0.13), rough=0.22))
bpy.ops.object.shade_smooth()

# ---------- the harbour wall: concrete ----------
bpy.ops.mesh.primitive_cube_add(size=1); wall = bpy.context.object; wall.name = "wall"
wall.scale = (30, 4, 7); wall.location = (0, 0, 1.5)
bv = wall.modifiers.new("bevel", "BEVEL"); bv.width = 0.12; bv.segments = 3
cm = bpy.data.materials.new("concrete"); cm.use_nodes = True; n = cm.node_tree.nodes; l = cm.node_tree.links
b = n["Principled BSDF"]; tco = n.new("ShaderNodeTexCoord"); mpp = n.new("ShaderNodeMapping")
mpp.inputs["Scale"].default_value = (0.35, 0.35, 0.35)
l.new(tco.outputs["Object"], mpp.inputs["Vector"])
def tex(fn, non_color=False):
    t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(ASSETS / fn)); t.projection = "BOX"; t.projection_blend = 0.25
    if non_color:
        t.image.colorspace_settings.name = "Non-Color"
    l.new(mpp.outputs[0], t.inputs["Vector"]); return t
d = tex("concrete_diff.jpg"); r = tex("concrete_rough.jpg", True); nm = tex("concrete_nor.jpg", True)
hue = n.new("ShaderNodeHueSaturation"); hue.inputs["Saturation"].default_value = 0.8; hue.inputs["Value"].default_value = 1.15
l.new(d.outputs[0], hue.inputs["Color"]); l.new(hue.outputs[0], b.inputs["Base Color"]); l.new(r.outputs[0], b.inputs["Roughness"])
nmap = n.new("ShaderNodeNormalMap"); nmap.inputs["Strength"].default_value = 1.6
l.new(nm.outputs[0], nmap.inputs["Color"]); l.new(nmap.outputs[0], b.inputs["Normal"])
wall.data.materials.append(cm)

# ---------- "2,000 YEARS": a number inside the scene ----------
fnt = bpy.data.fonts.load(str(FONT))
bpy.ops.object.text_add(); txt = bpy.context.object; txt.data.body = "2,000 YEARS"; txt.data.font = fnt
txt.data.align_x = "CENTER"; txt.data.extrude = 0.15; txt.data.size = 3.2; txt.data.bevel_depth = 0.03
txt.rotation_euler = (math.radians(90), 0, 0); txt.location = (-6, -2.05, 3.2)
txt.data.materials.append(mat("gold", (1.0, 0.78, 0.25), rough=0.25, metal=0.9, emit=0.4))

# ---------- the crack (front face y = -2.0, around x = 0, z = 1.5) ----------
random.seed(4)
pts = [Vector((-1.6, -2.004, 2.6))]
for i in range(1, 40):
    p = pts[-1]
    pts.append(Vector((p.x + 0.08 + random.uniform(-0.02, 0.03), -2.004, p.z - 0.055 + random.uniform(-0.05, 0.05))))
def curve(name, width, material):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = width; cu.bevel_resolution = 2
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for k, q in enumerate(pts):
        sp.points[k].co = (*q, 1)
    ob = bpy.data.objects.new(name, cu); sc.collection.objects.link(ob); cu.materials.append(material); return ob
crack = curve("crack", 0.0, mat("dark", (0.004, 0.004, 0.004), rough=0.9))
water = curve("seep", 0.0, mat("seawater", (0.05, 0.45, 0.6), rough=0.02, emit=1.2))
water.location.y = -0.006
mid = pts[20] + Vector((0, -0.02, 0))
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=0.06, location=mid); lime = bpy.context.object; lime.name = "lime"
dsp = lime.modifiers.new("lumpy", "DISPLACE"); tx = bpy.data.textures.new("lump", "CLOUDS"); tx.noise_scale = 0.08; dsp.texture = tx; dsp.strength = 0.035
lime.data.materials.append(mat("lime", (0.95, 0.94, 0.88), rough=0.7))

# crystals: small octahedra along the crack, built outward from the lime (Build modifier, face order = distance)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1); proto = bpy.context.object
crys = []
seg_pts = []
for a, b_ in zip(pts, pts[1:]):
    for k in range(8):
        seg_pts.append(a.lerp(b_, k / 8))
seg_pts.sort(key=lambda q: (q - mid).length)
verts, faces = [], []
for q in seg_pts:
    for _ in range(3):
        s = random.uniform(0.006, 0.016); c = q + Vector((random.uniform(-0.022, 0.022), -0.008, random.uniform(-0.022, 0.022)))
        base = len(verts)
        oct_v = [(s, 0, 0), (-s, 0, 0), (0, s, 0), (0, -s * 1.6, 0), (0, 0, s * 1.8), (0, 0, -s * 1.8)]
        verts += [tuple(c + Vector(v)) for v in oct_v]
        faces += [(base + i, base + j, base + k) for i, j, k in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5))]
bpy.data.objects.remove(proto, do_unlink=True)
me = bpy.data.meshes.new("crystals"); me.from_pydata(verts, [], faces); cr = bpy.data.objects.new("crystals", me); sc.collection.objects.link(cr)
cr.data.materials.append(mat("calcite", (0.95, 0.98, 1.0), rough=0.2, emit=0.25))
bm = cr.modifiers.new("grow", "BUILD")

# ---------- animation of the crack story ----------
c0, c1 = T["crack"]; w0, w1 = T["water"]; h0, h1 = T["heal"]
cd = crack.data
cd.bevel_factor_end = 0.0; cd.keyframe_insert("bevel_factor_end", frame=f(c0))
cd.bevel_depth = 0.0; cd.keyframe_insert("bevel_depth", frame=f(c0))
cd.bevel_factor_end = 1.0; cd.keyframe_insert("bevel_factor_end", frame=f(c0 + 1.1))
cd.bevel_depth = 0.011; cd.keyframe_insert("bevel_depth", frame=f(c0 + 0.9))
cd.keyframe_insert("bevel_depth", frame=f(h0 + 0.6))
cd.bevel_depth = 0.0; cd.keyframe_insert("bevel_depth", frame=f(h0 + 2.2))
wd = water.data
wd.bevel_depth = 0.007; wd.keyframe_insert("bevel_depth", frame=f(w0))
wd.bevel_factor_end = 0.0; wd.keyframe_insert("bevel_factor_end", frame=f(w0))
wd.bevel_factor_end = 1.0; wd.keyframe_insert("bevel_factor_end", frame=f(w0 + 1.2))
wd.keyframe_insert("bevel_depth", frame=f(h0 + 0.8))
wd.bevel_depth = 0.0; wd.keyframe_insert("bevel_depth", frame=f(h0 + 2.0))
lime.scale = (0, 0, 0); lime.keyframe_insert("scale", frame=f(c0))
lime.scale = (1, 1, 1); lime.keyframe_insert("scale", frame=f(c0 + 0.6)); lime.keyframe_insert("scale", frame=f(h0))
lime.scale = (0.25, 0.25, 0.25); lime.keyframe_insert("scale", frame=f(h0 + 2.0))
bm.frame_start = f(h0 + 0.1); bm.frame_duration = f(1.9)

# ---------- cameras: a new shot every 1-2 s, all moving ----------
def cam(name, lens, keys, dof=None):
    """keys: [(t, location, look_at)] in seconds."""
    cd_ = bpy.data.cameras.new(name); cd_.lens = lens; co = bpy.data.objects.new(name, cd_); sc.collection.objects.link(co)
    tgt = bpy.data.objects.new(name + "_at", None); sc.collection.objects.link(tgt)
    if dof:                                       # focus locked on what the camera looks at
        cd_.dof.use_dof = True; cd_.dof.focus_object = tgt; cd_.dof.aperture_fstop = dof[1]
    for t, loc, at in keys:
        co.location = loc; tgt.location = at
        co.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        co.keyframe_insert("location", frame=f(t)); co.keyframe_insert("rotation_euler", frame=f(t))
        tgt.keyframe_insert("location", frame=f(t))
    return co
a0, a1 = T["wall"]; s0, s1 = T["sea"]
shots = [
    (0.0, cam("fly_in", 22, [(0, (-14, -46, 1.2), (-4, 0, 3.2)), (1.7, (-8, -17, 2.6), (-5, -2, 3.6))])),
    (1.7, cam("number", 32, [(1.7, (-1, -9, 2.4), (-6, -2, 3.9)), (a1, (-11, -8.5, 3.0), (-6, -2, 3.9))], dof=(0, 5.6))),
    (s0, cam("waves", 18, [(s0, (14, -7, 0.2), (4, -2, 0.8)), (s1, (8, -6, 0.6), (-2, -2, 1.4))])),
    (c0, cam("macro_crack", 35, [(c0, (-1.4, -3.1, 2.7), (-0.5, -2, 2.2)), (c1, (0.4, -2.9, 1.9), (0.2, -2, 1.7))], dof=(0, 4.0))),
    (w0, cam("water_track", 40, [(w0, (-1.0, -2.75, 2.45), (-0.7, -2, 2.2)), (w0 + 0.9, (0.0, -2.7, 1.85), (0.0, -2, 1.75))], dof=(0, 3.2))),
    (w0 + 0.9, cam("lime", 60, [(w0 + 0.9, (mid.x + 0.35, -2.55, mid.z + 0.18), tuple(mid)), (w1, (mid.x - 0.3, -2.5, mid.z + 0.08), tuple(mid))], dof=(0, 2.8))),
    (h0, cam("grow", 50, [(h0, (mid.x - 0.45, -2.6, mid.z + 0.25), tuple(mid)), (h0 + 1.7, (mid.x + 0.5, -2.55, mid.z - 0.05), tuple(mid))], dof=(0, 3.2))),
    (h0 + 1.7, cam("sealed", 32, [(h0 + 1.7, (-1.2, -3.8, 2.4), (0, -2, 1.7)), (h0 + 2.9, (1.4, -4.2, 2.0), (0, -2, 1.6))], dof=(0, 5.6))),
    (h0 + 2.9, cam("pull_back", 22, [(h0 + 2.9, (2, -10, 2.5), (0, 0, 2.5)), (END, (-10, -42, 5), (-3, 0, 3.5))])),
]
for t, co in shots:
    mk = sc.timeline_markers.new(co.name, frame=f(t)); mk.camera = co
sc.camera = shots[0][1]
OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "scene.blend"))
if "--norender" not in argv:
    bpy.ops.render.render(animation=True)
