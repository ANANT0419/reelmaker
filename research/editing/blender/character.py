import bpy, math, os
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
D = "/root/.config/blender/4.5/extensions/.user/user_default/mpfb/data"
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
bm = HumanService.create_human(macro_detail_dict={"gender": 1.0, "age": 0.5, "muscle": 0.6, "weight": 0.55, "height": 0.55,
    "proportions": 0.6, "race": {"african": 0.15, "asian": 0.7, "caucasian": 0.15}})
HumanService.add_builtin_rig(bm, "default")
HumanService.set_character_skin(os.path.join(D, "skins/middleage_asian_male/middleage_asian_male.mhmat"), bm, skin_type="ENHANCED_SSS")
for t, f in (("Eyes", "eyes/high-poly/high-poly.mhclo"), ("Eyebrows", "eyebrows/eyebrow001/eyebrow001.mhclo"),
             ("Eyelashes", "eyelashes/eyelashes01/eyelashes01.mhclo"), ("Hair", "hair/short02/short02.mhclo"),
             ("Clothes", "clothes/male_casualsuit03/male_casualsuit03.mhclo"), ("Clothes", "clothes/shoes02/shoes02.mhclo")):
    p = os.path.join(D, f)
    if os.path.exists(p):
        HumanService.add_mhclo_asset(p, bm, asset_type=t, subdiv_levels=0)
    else:
        print("MISSING", f)
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 24; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.12, 0.45, 0.62, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
for rot, e in (((50, 0, -30), 4.0), ((60, 0, 140), 1.5)):
    l = bpy.data.lights.new("k", "SUN"); l.energy = e; o = bpy.data.objects.new("k", l); sc.collection.objects.link(o); o.rotation_euler = [math.radians(a) for a in rot]
cam = bpy.data.cameras.new("c"); cam.lens = 50; co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
co.location = (0.6, -2.6, 1.55)
from mathutils import Vector
co.rotation_euler = (Vector((0, 0, 1.35)) - co.location).to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = os.path.abspath("char.png"); bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("char.blend"))
