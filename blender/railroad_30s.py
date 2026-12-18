import math
import os
import bpy
from mathutils import Vector

scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 720
scene.render.fps = 24

res_scale = float(os.environ.get("RES_SCALE", "0.5"))
if res_scale > 1.0:
    res_scale = res_scale / 100.0
samples = int(os.environ.get("RENDER_SAMPLES", "16"))

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = samples
scene.cycles.use_denoising = True
scene.render.resolution_x = max(360, int(1080 * res_scale))
scene.render.resolution_y = max(640, int(1920 * res_scale))
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 720
scene.render.fps = 24
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = samples
scene.cycles.use_denoising = True
scene.render.resolution_x = max(360, int(1080 * res_scale))
scene.render.resolution_y = max(640, int(1920 * res_scale))
scene.render.image_settings.file_format = "PNG"

def make_mat(name, color, metallic=0.0, roughness=0.5, emission=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emission
    return mat

# Procedural cloud sky
world = bpy.data.worlds.new("CloudSky")
scene.world = world
world.use_nodes = True
wnt = world.node_tree
wnt.nodes.clear()
out = wnt.nodes.new("ShaderNodeOutputWorld")
bg = wnt.nodes.new("ShaderNodeBackground")
tex_coord = wnt.nodes.new("ShaderNodeTexCoord")
mapping = wnt.nodes.new("ShaderNodeMapping")
mapping.inputs["Scale"].default_value = (0.015, 0.015, 0.06)
noise = wnt.nodes.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value = 3.2
noise.inputs["Detail"].default_value = 8.0
noise.inputs["Roughness"].default_value = 0.58
ramp = wnt.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].position = 0.45
ramp.color_ramp.elements[0].color = (0.16, 0.34, 0.62, 1.0)
ramp.color_ramp.elements[1].position = 0.72
ramp.color_ramp.elements[1].color = (0.95, 0.96, 0.98, 1.0)
bg.inputs["Strength"].default_value = 1.15
wnt.links.new(tex_coord.outputs["Generated"], mapping.inputs["Vector"])
wnt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
wnt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
wnt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
wnt.links.new(bg.outputs["Background"], out.inputs["Surface"])

# Sun light
sun_data = bpy.data.lights.new("Sun", type="SUN")
sun_data.energy = 3.8
sun_data.angle = math.radians(2.5)
sun_obj = bpy.data.objects.new("Sun", sun_data)
scene.collection.objects.link(sun_obj)
sun_obj.rotation_euler = (math.radians(52), math.radians(18), math.radians(-35))

# Materials
mat_steel = make_mat("SteelRail", (0.55, 0.58, 0.62), metallic=0.92, roughness=0.28)
mat_wood = make_mat("SleeperWood", (0.16, 0.10, 0.06), roughness=0.88)
mat_ballast = make_mat("Ballast", (0.28, 0.26, 0.24), roughness=0.95)
mat_rock = make_mat("CanyonRock", (0.42, 0.23, 0.14), roughness=0.9)
mat_loco = make_mat("LocoBody", (0.09, 0.16, 0.28), metallic=0.45, roughness=0.35)
mat_stripe = make_mat("LocoStripe", (0.92, 0.45, 0.08), metallic=0.2, roughness=0.4)
mat_glass = make_mat("CabGlass", (0.08, 0.14, 0.20), metallic=0.1, roughness=0.08)
mat_lamp = make_mat("Headlamp", (1.0, 0.92, 0.72), emission=18.0)

def track_y(x):
    return 14.0 * math.sin(x * 0.014) + 4.0 * math.cos(x * 0.005)

def track_z(x):
    return 0.0

# Ballast bed + sleepers + rails
length_x = 560.0
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(length_x * 0.5 - 40, track_y(length_x * 0.5 - 40), -0.45))
bed = bpy.context.active_object
bed.scale = (length_x, 7.5, 0.7)
bed.data.materials.append(mat_ballast)

sleeper_mesh = bpy.data.meshes.new("SleeperMesh")
rail_l_verts, rail_r_verts = [], []
sleeper_count = 340
for i in range(sleeper_count):
    x = -30.0 + i * 1.55
    y = track_y(x)
    dy = track_y(x + 0.5) - y
    ang = math.atan2(dy, 0.5)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(x, y, -0.06))
    sl = bpy.context.active_object
    sl.scale = (0.32, 2.7, 0.16)
    sl.rotation_euler = (0, 0, ang)
    sl.data.materials.append(mat_wood)

for gauge, name in [(-0.85, "RailL"), (0.85, "RailR")]:
    pts = []
    for i in range(180):
        x = -30.0 + i * 3.0
        y = track_y(x)
        dy = track_y(x + 0.5) - y
        ang = math.atan2(dy, 0.5)
        nx = -math.sin(ang) * gauge
        ny = math.cos(ang) * gauge
        pts.append((x + nx, y + ny, 0.08))
    curve = bpy.data.curves.new(name, type="CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = 0.065
    curve.bevel_resolution = 4
    spline = curve.splines.new("POLY")
    spline.points.add(len(pts) - 1)
    for idx, p in enumerate(pts):
        spline.points[idx].co = (*p, 1.0)
    obj = bpy.data.objects.new(name, curve)
    scene.collection.objects.link(obj)
    obj.data.materials.append(mat_steel)

# Canyon cliffs wide enough to avoid camera clipping
for side, sign in [("Left", -1.0), ("Right", 1.0)]:
    for i in range(26):
        x = -35.0 + i * 21.0
        y = track_y(x) + sign * (13.5 + (i % 3) * 2.2)
        h = 18.0 + (i % 4) * 6.5
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(x, y, h * 0.5 - 1.5))
        cliff = bpy.context.active_object
        cliff.scale = (22.5, 8.0, h)
        cliff.rotation_euler = (0, 0, math.radians(sign * (3.0 + (i % 2) * 2.0)))
        cliff.data.materials.append(mat_rock)

# Multi-part train (locomotive + 2 coaches)
train_root = bpy.data.objects.new("TrainRoot", None)
scene.collection.objects.link(train_root)

def add_part(name, loc, scale, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.parent = train_root
    obj.scale = scale
    obj.rotation_euler = rot
    obj.data.materials.append(mat)
    return obj

add_part("LocoHull", (0, 0, 1.75), (8.2, 2.55, 2.5), mat_loco)
add_part("LocoNose", (4.35, 0, 1.25), (1.4, 2.35, 1.45), mat_stripe)
add_part("CabWindshield", (3.65, 0, 2.35), (0.8, 2.1, 0.95), mat_glass)
add_part("Headlight", (5.08, 0, 1.35), (0.18, 0.55, 0.42), mat_lamp)
add_part("Coach1", (-9.4, 0, 1.72), (8.4, 2.5, 2.42), mat_loco)
add_part("Coach1Band", (-9.4, 0, 1.35), (8.45, 2.56, 0.35), mat_stripe)
add_part("Coach2", (-18.6, 0, 1.72), (8.4, 2.5, 2.42), mat_loco)

# Bogie wheels
for wx in (-3.0, -1.2, 2.2, 3.6, -12.0, -6.8, -21.2, -16.0):
    for wy in (-1.05, 1.05):
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.45, depth=0.22, location=(wx, wy, 0.48))
        w = bpy.context.active_object
        w.parent = train_root
        w.rotation_euler = (math.radians(90), 0, 0)
        w.data.materials.append(mat_steel)

# Camera & Aim Target with safe clearance
cam_data = bpy.data.cameras.new("Cam")
cam_data.lens = 28.0
cam_data.clip_end = 1000.0
cam_obj = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

target = bpy.data.objects.new("AimTarget", None)
scene.collection.objects.link(target)
track_c = cam_obj.constraints.new(type="TRACK_TO")
track_c.target = target
track_c.track_axis = "TRACK_NEGATIVE_Z"
track_c.up_axis = "UP_Y"

for f in range(scene.frame_start, scene.frame_end + 1, 4):
    t = (f - 1) / (scene.frame_end - 1)
    tx = 18.0 + t * 360.0
    ty = track_y(tx)
    ty_next = track_y(tx + 2.0)
    yaw = math.atan2(ty_next - ty, 2.0)
    train_root.location = (tx, ty, 0.0)
    train_root.rotation_euler = (0.0, 0.0, yaw)
    train_root.keyframe_insert(data_path="location", frame=f)
    train_root.keyframe_insert(data_path="rotation_euler", frame=f)

    # Orbiting chase camera outside the canyon wall bounds
    orbit = t * math.pi * 2.0
    cx = tx - 11.5 * math.cos(orbit * 0.5) - 5.0
    cy = ty + 5.8 * math.sin(orbit)
    # Clamp inside canyon corridor
    max_y = ty + 8.8
    min_y = ty - 8.8
    cy = max(min_y, min(max_y, cy))
    cz = 3.6 + 1.8 * math.sin(orbit * 0.5)

    cam_obj.location = (cx, cy, cz)
    cam_obj.keyframe_insert(data_path="location", frame=f)

    target.location = (tx + 1.5, ty, 1.5)
    target.keyframe_insert(data_path="location", frame=f)

out_dir = os.path.abspath("build/frames_30s")
os.makedirs(out_dir, exist_ok=True)
scene.render.filepath = os.path.join(out_dir, "frame_")

if os.environ.get("DRY_RUN") == "1":
    print(f"Dry run OK: {scene.frame_end - scene.frame_start + 1} frames -> {out_dir}")
else:
    bpy.ops.render.render(animation=True)
