"""Build the fuzzy green Tibi in Blender and render a still on the T4."""
import glob
import math
import os
import subprocess
import sys

BL = open("/content/blender_path.txt").read().strip()
OUT = os.environ.get("JOB_OUT", "/content/out")
os.makedirs(OUT, exist_ok=True)

SCENE = r'''
import bpy, math, os, random, sys
from mathutils import Vector

OUT = os.environ["JOB_OUT"]
RES = int(os.environ.get("TIBI_RES", "640"))
SAMPLES = int(os.environ.get("TIBI_SAMPLES", "96"))
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat_principled(name, color, rough=0.5, metal=0.0, coat=0.0, emit=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    if emit:
        b.inputs["Emission Color"].default_value = emit
        b.inputs["Emission Strength"].default_value = 0.6
    return m

def sphere(name, loc, scale, mat, seg=64):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat)
    return o

# ---------- fur material (root dark -> tip light, along the strand) ----------
def fur_material(name, root, tip, mid=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    hair = nt.nodes.new("ShaderNodeBsdfHairPrincipled")
    hair.parametrization = "COLOR"
    info = nt.nodes.new("ShaderNodeHairInfo")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = root
    ramp.color_ramp.elements[1].color = tip
    if mid:
        e = ramp.color_ramp.elements.new(0.5)
        e.color = mid
    rnd = nt.nodes.new("ShaderNodeValue")
    nt.links.new(info.outputs["Intercept"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], hair.inputs["Color"])
    hair.inputs["Roughness"].default_value = 0.35
    hair.inputs["Radial Roughness"].default_value = 0.6
    hair.inputs["Coat"].default_value = 0.1
    hair.inputs["IOR"].default_value = 1.45
    nt.links.new(hair.outputs["BSDF"], out.inputs["Surface"])
    return m

M_FUR = fur_material("fur", (0.07, 0.26, 0.09, 1), (0.52, 0.86, 0.28, 1), (0.22, 0.58, 0.16, 1))
M_FUR_FACE = fur_material("furface", (0.18, 0.45, 0.14, 1), (0.78, 0.95, 0.5, 1), (0.4, 0.75, 0.3, 1))
M_SKIN = mat_principled("skin", (0.10, 0.30, 0.10, 1), rough=0.9)   # under-fur base
M_EYE = mat_principled("eye", (0.01, 0.015, 0.02, 1), rough=0.04, coat=1.0)
M_WHITE = mat_principled("white", (1, 1, 1, 1), rough=0.1, emit=(1, 1, 1, 1))
M_IRIS = mat_principled("iris", (0.1, 0.55, 0.25, 1), rough=0.1, emit=(0.15, 0.9, 0.4, 1))
M_CHEEK = mat_principled("cheek", (1.0, 0.45, 0.5, 1), rough=0.9)
M_MOUTH = mat_principled("mouth", (0.18, 0.05, 0.05, 1), rough=0.6)
M_GOLD = mat_principled("gold", (1.0, 0.68, 0.12, 1), rough=0.25, metal=0.6, coat=0.5)
M_STEM = mat_principled("stem", (0.35, 0.5, 0.12, 1), rough=0.5)

def add_fur(obj, mat, count, length, seed, mask=None, child=18, radius=0.0035):
    obj.data.materials.append(mat)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.particle_system_add()
    ps = obj.particle_systems[-1]
    s = ps.settings
    s.type = "HAIR"
    s.count = count
    s.hair_length = length
    s.use_advanced_hair = True
    s.child_type = "INTERPOLATED"
    s.rendered_child_count = child
    s.child_percent = 10
    s.child_length = 1.0
    s.child_radius = 0.06
    s.child_roundness = 1.0
    s.clump_factor = 0.15
    s.roughness_1 = 0.03
    s.roughness_1_size = 0.6
    s.roughness_2 = 0.02
    s.roughness_endpoint = 0.04
    s.use_rotation_instance = False
    s.hair_step = 5
    s.brownian_factor = 0.01
    s.root_radius = radius
    s.tip_radius = radius * 0.25
    s.radius_scale = 1.0
    s.material = len(obj.data.materials)
    ps.seed = seed
    print("FURDBG", obj.name, s.hair_length, s.count, s.child_type, s.rendered_child_count, obj.scale[:])
    if mask:
        ps.vertex_group_density = mask
    # slight randomness in length
    s.length_random = 0.0
    s.hair_length = length
    s.normal_factor = 1.0
    s.tangent_factor = 0.0
    s.use_hair_bspline = True
    return ps

# ---------- body ----------
body = sphere("body", (0, 0, 1.15), (1.0, 0.93, 0.95), M_SKIN, seg=96)
# vertex group: lighter/short fur on the face patch
vg = body.vertex_groups.new(name="furmask")
c = Vector((0, -0.93, 1.05))
for v in body.data.vertices:
    p = body.matrix_world @ v.co
    d = (Vector((p.x * 1.0, p.y, (p.z - 0.0) * 1.0)) - c).length
    w = 1.0
    if p.y < 0:
        face_d = math.hypot((p.x) / 0.62, (p.z - 1.02) / 0.5)
        w = min(1.0, max(0.55, face_d))
    vg.add([v.index], w, "REPLACE")
add_fur(body, M_FUR, 9000, 0.13, 1, mask="furmask", child=24)

feet = []
for sx in (-1, 1):
    f = sphere("foot", (0.42 * sx, -0.22, 0.2), (0.34, 0.42, 0.22), M_SKIN, seg=48)
    add_fur(f, M_FUR, 1400, 0.09, 3 + int(sx > 0), child=22)
    feet.append(f)

arms = []
for sx in (-1, 1):
    a = sphere("arm", (0.98 * sx, -0.18, 1.0), (0.2, 0.22, 0.32), M_SKIN, seg=48)
    a.rotation_euler = (0, math.radians(18 * sx), math.radians(-8 * sx))
    add_fur(a, M_FUR, 1500, 0.08, 6 + int(sx > 0), child=22)
    arms.append(a)

# ---------- face ----------
for sx in (-1, 1):
    eye = sphere("eye", (0.33 * sx, -0.86, 1.24), (0.17, 0.12, 0.22), M_EYE, seg=48)
    iris = sphere("iris", (0.33 * sx, -0.965, 1.18), (0.11, 0.025, 0.14), M_IRIS, seg=32)
    sphere("hl1", (0.37 * sx, -0.985, 1.30), (0.052, 0.02, 0.06), M_WHITE, seg=24)
    sphere("hl2", (0.29 * sx, -0.985, 1.12), (0.025, 0.015, 0.028), M_WHITE, seg=24)
    cheek = sphere("cheek", (0.62 * sx, -0.80, 1.0), (0.17, 0.05, 0.1), M_CHEEK, seg=32)
    cheek.rotation_euler = (0, math.radians(-22 * sx), 0)

# mouth: smile arc as a bevelled curve
cu = bpy.data.curves.new("mouth", "CURVE")
cu.dimensions = "3D"
cu.bevel_depth = 0.018
cu.bevel_resolution = 4
sp = cu.splines.new("BEZIER")
sp.bezier_points.add(2)
pts = [(-0.16, -0.945, 0.93), (0.0, -0.975, 0.84), (0.16, -0.945, 0.93)]
for bp, p in zip(sp.bezier_points, pts):
    bp.co = p
    bp.handle_left_type = bp.handle_right_type = "AUTO"
mo = bpy.data.objects.new("mouth", cu)
bpy.context.collection.objects.link(mo)
mo.data.materials.append(M_MOUTH)

# ---------- golden sprout ----------
cu = bpy.data.curves.new("stem", "CURVE")
cu.dimensions = "3D"
cu.bevel_depth = 0.028
cu.bevel_resolution = 6
sp = cu.splines.new("BEZIER")
sp.bezier_points.add(2)
for bp, p in zip(sp.bezier_points, [(0, 0.02, 2.04), (0.02, 0.0, 2.24), (0.06, -0.02, 2.40)]):
    bp.co = p
    bp.handle_left_type = bp.handle_right_type = "AUTO"
st = bpy.data.objects.new("stem", cu)
bpy.context.collection.objects.link(st)
st.data.materials.append(M_STEM)

def leaf(sx):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, location=(0.06 + 0.17 * sx, -0.02, 2.46))
    o = bpy.context.object
    o.name = "leaf"
    o.scale = (0.2, 0.045, 0.1)
    o.rotation_euler = (0, math.radians(-22 * sx), 0)
    bpy.ops.object.shade_smooth()
    o.data.materials.append(M_GOLD)
    return o
leaf(-1)
leaf(1)

# ---------- ground shadow catcher ----------
bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 0, 0))
ground = bpy.context.object
ground.is_shadow_catcher = True

# ---------- lights ----------
def area(loc, energy, size, color=(1, 1, 1)):
    bpy.ops.object.light_add(type="AREA", location=loc)
    l = bpy.context.object
    l.data.energy = energy
    l.data.size = size
    l.data.color = color
    d = Vector((0, 0, 1.2)) - Vector(loc)
    l.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return l
area((-3.5, -5, 5.5), 900, 4.5, (1.0, 0.97, 0.92))      # key
area((4.5, -3, 2.0), 260, 5, (0.8, 0.9, 1.0))            # fill
area((0.5, 4.5, 4.0), 700, 4, (1.0, 1.0, 1.0))           # rim
world = bpy.data.worlds.new("w")
sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.85, 0.92, 0.88, 1)
bg.inputs["Strength"].default_value = 0.55

# ---------- camera ----------
bpy.ops.object.camera_add(location=(0, -8.6, 1.65))
cam = bpy.context.object
cam.data.lens = 70
cam.data.sensor_width = 36
cam.rotation_euler = (math.radians(90.0), 0, 0)
cam.location.z = 1.42
sc.camera = cam

# ---------- render ----------
sc.render.engine = "CYCLES"
sc.cycles.device = "GPU"
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.cycles.denoiser = "OPENIMAGEDENOISE"
sc.cycles.max_bounces = 6
sc.cycles.transparent_max_bounces = 6
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = RES
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "Filmic" if "Filmic" in [x.identifier for x in bpy.types.ColorManagedViewSettings.bl_rna.properties["view_transform"].enum_items] else "AgX"
sc.view_settings.look = "None"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"
prefs.get_devices()
for d in prefs.devices:
    d.use = d.type == "OPTIX"
sc.render.filepath = os.path.join(OUT, os.environ.get("TIBI_NAME", "tibi_idle") + ".png")
bpy.ops.render.render(write_still=True)
print("DONE", sc.render.filepath)
'''
open("/content/tibi_scene.py", "w").write(SCENE)
env = dict(os.environ, JOB_OUT=OUT, TIBI_RES="480", TIBI_SAMPLES="48", TIBI_NAME="tibi_idle")
p = subprocess.run([BL, "-b", "--factory-startup", "-P", "/content/tibi_scene.py"], env=env,
                   capture_output=True, text=True, timeout=1500)
out = (p.stdout + p.stderr)
lines = [l for l in out.splitlines() if ("Fra:" not in l or "Finished" in l)]
print("\n".join(lines[-40:]))
print(os.listdir(OUT))
