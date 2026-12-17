import math
import os
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)

scene = bpy.context.scene
props = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in props else "BLENDER_EEVEE"
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 24  # Quick cloud render test

scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"

os.makedirs("build/frames", exist_ok=True)
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = os.path.abspath("build/frames/frame_")


def make_material(name, rgba, roughness=0.35):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = roughness
    return mat


bpy.ops.mesh.primitive_plane_add(size=12, location=(0.0, 0.0, 0.0))
floor = bpy.context.active_object
floor.data.materials.append(make_material("FloorMat", (0.14, 0.16, 0.22, 1.0), roughness=0.7))

bpy.ops.mesh.primitive_cube_add(size=1.2, location=(0.0, 0.0, 1.3))
torso = bpy.context.active_object
torso.scale = (1.0, 0.65, 1.1)
torso.data.materials.append(make_material("TorsoMat", (0.20, 0.65, 1.0, 1.0)))

bpy.ops.mesh.primitive_cube_add(size=0.95, location=(0.0, 0.0, 2.45))
head = bpy.context.active_object
head.data.materials.append(make_material("HeadMat", (1.0, 0.82, 0.25, 1.0)))

bpy.ops.object.camera_add(location=(0.0, -7.5, 2.2), rotation=(math.radians(84.0), 0.0, 0.0))
scene.camera = bpy.context.active_object

bpy.ops.object.light_add(type="SUN", location=(4.0, -4.0, 8.0), rotation=(math.radians(35.0), math.radians(15.0), math.radians(-25.0)))
bpy.context.active_object.data.energy = 3.0

for f in range(scene.frame_start, scene.frame_end + 1):
    scene.frame_set(f)
    t = (f - 1) / scene.render.fps
    hop = abs(math.sin(t * math.pi * 3.0)) * 0.85
    squash = 1.0 + 0.18 * math.cos(t * math.pi * 6.0)
    stretch = max(0.72, 1.0 / math.sqrt(squash))

    torso.location.z = 1.3 + hop
    torso.scale = (squash, squash * 0.75, 1.1 * stretch)
    torso.rotation_euler.z = math.sin(t * math.pi * 2.0) * 0.65

    head.location.z = 2.15 + hop + (1.1 * stretch) * 0.55
    head.rotation_euler.z = math.sin(t * math.pi * 4.0 + 0.5) * 0.9

    torso.keyframe_insert(data_path="location", frame=f)
    torso.keyframe_insert(data_path="scale", frame=f)
    torso.keyframe_insert(data_path="rotation_euler", frame=f)
    head.keyframe_insert(data_path="location", frame=f)
    head.keyframe_insert(data_path="rotation_euler", frame=f)

bpy.ops.render.render(animation=True)
