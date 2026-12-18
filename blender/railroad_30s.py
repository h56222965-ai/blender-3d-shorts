import math
import os
import bpy
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = int(os.environ.get("RENDER_SAMPLES", "10"))
scene.cycles.use_denoising = False

# 30 seconds at 24 fps = 720 frames (1080x1920 vertical Short)
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = int(os.environ.get("RES_SCALE", "50"))
scene.frame_start = 1
scene.frame_end = 720
scene.render.fps = 24

# Sky & warm canyon sunlight
world = bpy.data.worlds.new("CanyonSky")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.18, 0.42, 0.85, 1.0)
    bg.inputs[1].default_value = 1.1

sun_data = bpy.data.lights.new("CanyonSun", type="SUN")
sun_data.energy = 3.5
sun_data.color = (1.0, 0.84, 0.62)
sun_obj = bpy.data.objects.new("CanyonSun", sun_data)
scene.collection.objects.link(sun_obj)
sun_obj.location = (12.0, -10.0, 18.0)
sun_obj.rotation_euler = (math.radians(48), math.radians(12), math.radians(28))

def make_mat(name, color, emit_color=None, emit_strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = color
    if emit_color and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = emit_color
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    return mat

canyon_left_mat = make_mat("CanyonLeft", (0.78, 0.26, 0.12, 1.0))
canyon_right_mat = make_mat("CanyonRight", (0.85, 0.42, 0.14, 1.0))
tie_mat = make_mat("RailTie", (0.22, 0.14, 0.09, 1.0))
gap_rail_mat = make_mat("GapRail", (0.25, 0.85, 0.45, 1.0), (0.1, 0.6, 0.25, 1.0), 1.5)
buckle_rail_mat = make_mat("BuckleRail", (0.95, 0.22, 0.22, 1.0), (0.9, 0.15, 0.15, 1.0), 2.5)
train_body_mat = make_mat("TrainBody", (0.14, 0.16, 0.22, 1.0))
train_trim_mat = make_mat("TrainTrim", (0.95, 0.72, 0.15, 1.0), (0.9, 0.65, 0.1, 1.0), 1.2)
hero_mat = make_mat("EngineerBlock", (0.12, 0.65, 0.62, 1.0))
boss_mat = make_mat("BossBlock", (0.58, 0.18, 0.78, 1.0))

# Canyon walls along Y (0..120) with a deep drop in the middle
for i in range(12):
    y_pos = i * 10.0 + 5.0
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-9.5, y_pos, -4.0))
    wl = bpy.context.active_object
    wl.scale = (6.0, 10.2, 24.0)
    wl.data.materials.append(canyon_left_mat)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(9.5, y_pos, -4.0))
    wr = bpy.context.active_object
    wr.scale = (6.0, 10.2, 24.0)
    wr.data.materials.append(canyon_right_mat)

# Wooden railway ties
for t in range(90):
    ty = t * 1.15
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, ty, -0.15))
    tie = bpy.context.active_object
    tie.name = f"Tie_{t}"
    tie.scale = (3.4, 0.35, 0.25)
    tie.data.materials.append(tie_mat)

# Section A (y = 0..42): Expansion-gapped rails (green accent)
for seg in range(14):
    y0 = seg * 3.0
    for side_x in (-0.9, 0.9):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(side_x, y0 + 1.32, 0.08))
        r = bpy.context.active_object
        r.name = f"GapRail_{seg}_{side_x:.1f}"
        r.scale = (0.16, 2.65, 0.22)
        r.data.materials.append(gap_rail_mat)

# Section B (y = 44..95): Continuous "perfect" rails that buckle sideways under heat (red accent)
buckle_segments = []
for seg in range(24):
    y_mid = 44.0 + seg * 2.0
    for side_x in (-0.9, 0.9):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(side_x, y_mid, 0.08))
        r = bpy.context.active_object
        r.name = f"BuckleRail_{seg}_{side_x:.1f}"
        r.scale = (0.16, 2.05, 0.22)
        r.data.materials.append(buckle_rail_mat)
        buckle_segments.append((seg, side_x, r))

# Stylized engineer & boss stand-ins
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-1.8, 12.0, 0.9))
eng = bpy.context.active_object
eng.name = "YoungEngineer"
eng.scale = (0.8, 0.8, 1.8)
eng.data.materials.append(hero_mat)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(1.8, 22.0, 1.0))
boss = bpy.context.active_object
boss.name = "Boss"
boss.scale = (0.9, 0.9, 2.0)
boss.data.materials.append(boss_mat)

# Moving locomotive
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 4.0, 1.3))
train = bpy.context.active_object
train.name = "Locomotive"
train.scale = (2.1, 4.6, 2.2)
train.data.materials.append(train_body_mat)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 6.4, 1.3))
light_box = bpy.context.active_object
light_box.name = "Headlamp"
light_box.parent = train
light_box.scale = (0.45, 0.2, 0.45)
light_box.data.materials.append(train_trim_mat)

# Animate locomotive continuously along the tracks (frames 1..720)
for f, ty, bend in [
    (1,   4.0,  0.0),
    (240, 26.0, 0.0),
    (480, 52.0, 0.4),
    (720, 82.0, 2.8),
]:
    train.location = (bend, ty, 1.3)
    train.rotation_euler = (0.0, 0.0, -bend * 0.12)
    train.keyframe_insert(data_path="location", frame=f)
    train.keyframe_insert(data_path="rotation_euler", frame=f)

# Animate thermal buckling on Section B rails during the final third (frames 460..720)
for seg, side_x, r_obj in buckle_segments:
    dist_factor = math.sin(min(1.0, seg / 23.0) * math.pi)
    for f, amp in [(1, 0.0), (460, 0.0), (600, 0.65), (720, 2.6)]:
        offset_x = side_x + amp * dist_factor
        r_obj.location = (offset_x, r_obj.location.y, r_obj.location.z)
        r_obj.rotation_euler = (0.0, 0.0, -amp * dist_factor * 0.18)
        r_obj.keyframe_insert(data_path="location", frame=f)
        r_obj.keyframe_insert(data_path="rotation_euler", frame=f)

# Gliding camera target Empty (never stops)
bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0.0, 8.0, 1.0))
target = bpy.context.active_object
target.name = "TrackingTarget"

cam_data = bpy.data.cameras.new("FastDocCam")
cam_data.lens = 26.0
cam_obj = bpy.data.objects.new("FastDocCam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

track = cam_obj.constraints.new(type="TRACK_TO")
track.target = target
track.track_axis = "TRACK_NEGATIVE_Z"
track.up_axis = "UP_Y"

# Fast-paced 30s camera beats across 720 frames (camera + target always moving)
beats = [
    (1,   (-3.6,  1.5,  1.8), ( 0.0,  7.5, 1.1), 24.0),
    (120, ( 3.2, 11.0,  2.4), (-1.4, 14.0, 1.2), 30.0),
    (240, (-2.8, 20.5,  1.5), ( 1.2, 23.5, 1.2), 35.0),
    (360, ( 0.0, 31.0,  5.5), ( 0.0, 38.0, 0.2), 24.0),
    (480, (-3.4, 45.0,  2.2), ( 0.4, 52.0, 1.1), 32.0),
    (600, ( 3.8, 56.0,  3.6), ( 1.2, 64.0, 0.8), 28.0),
    (720, ( 0.0, 62.0,  6.5), ( 1.5, 74.0, 0.8), 36.0),
]

for frame, c_pos, t_pos, lens_val in beats:
    cam_obj.location = Vector(c_pos)
    cam_obj.keyframe_insert(data_path="location", frame=frame)
    target.location = Vector(t_pos)
    target.keyframe_insert(data_path="location", frame=frame)
    cam_data.lens = lens_val
    cam_data.keyframe_insert(data_path="lens", frame=frame)

def iter_action_fcurves(adt, action):
    if not action:
        return
    # Blender 5.0+ slotted Actions
    slots = getattr(action, "slots", None)
    channelbags = getattr(action, "channelbags", None)
    layers = getattr(action, "layers", None)
    if slots and layers:
        slot = getattr(adt, "action_slot", None) or slots[0]
        for layer in layers:
            for strip in getattr(layer, "strips", ()):
                bags = getattr(strip, "channelbags", None)
                if bags:
                    bag = None
                    slot_id = getattr(slot, "identifier", None)
                    for b in bags:
                        b_slot = getattr(b, "slot", None)
                        if b_slot == slot or (slot_id and getattr(b_slot, "identifier", None) == slot_id):
                            bag = b
                            break
                    if bag is None:
                        for b in bags:
                            if getattr(b, "slot", None) == slot:
                                bag = b
                                break
                    if bag and getattr(bag, "fcurves", None):
                        for fc in bag.fcurves:
                            yield fc
        return
    if channelbags:
        for bag in channelbags:
            for fc in getattr(bag, "fcurves", ()):
                yield fc
        return
    # Legacy Blender fallback
    if hasattr(action, "fcurves"):
        for fc in action.fcurves:
            yield fc

for obj in (cam_obj, target, cam_data, train):
    adt = getattr(obj, "animation_data", None)
    act = getattr(adt, "action", None) if adt else None
    for fc in iter_action_fcurves(adt, act):
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"

out_dir = os.path.abspath("build/frames_30s")
os.makedirs(out_dir, exist_ok=True)
scene.render.filepath = os.path.join(out_dir, "frame_")
scene.render.image_settings.file_format = "PNG"

if os.environ.get("DRY_RUN", "0") == "1":
    print(f"Dry run OK: {scene.frame_end - scene.frame_start + 1} frames (30s @ {scene.render.fps}fps) -> {out_dir}")
else:
    bpy.ops.render.render(animation=True)
