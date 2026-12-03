"""Original real-mesh Blender starter. Run with Blender's Python interpreter."""
import argparse
import json
import math
from pathlib import Path
import sys
import bpy
from mathutils import Vector

p = argparse.ArgumentParser()
p.add_argument('--project', type=Path, required=True)
p.add_argument('--proof', action='store_true')
a = p.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
root = a.project.resolve()
cfg = json.loads((root / 'project.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
supported_engines = {x.identifier for x in scene.render.bl_rna.properties['engine'].enum_items}
scene.render.engine = next(x for x in ['BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'] if x in supported_engines)
scene.render.resolution_x, scene.render.resolution_y = cfg['width'], cfg['height']
scene.render.resolution_percentage = 100
scene.render.fps = cfg['fps']
scene.frame_start, scene.frame_end = 1, round(cfg['duration'] * cfg['fps'])
scene.world = bpy.data.worlds.new('Original studio world')
scene.world.color = (0.025, 0.04, 0.06)

def material(name, color):
    mat = bpy.data.materials.new(name); mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*color, 1)
    shader.inputs['Roughness'].default_value = 0.45
    return mat

bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=2.6, depth=0.3, location=(0, 0, -0.15))
stage = bpy.context.object; stage.data.materials.append(material('Teal stage', (0.05, 0.18, 0.23)))
bpy.ops.mesh.primitive_cube_add(size=1.3, location=(0, 0, 0.9))
hero = bpy.context.object; hero.name = 'Original cube hero'
hero.data.materials.append(material('Warm hero', (0.95, 0.45, 0.08)))
bevel = hero.modifiers.new('Readable edge highlights', 'BEVEL'); bevel.width = 0.08; bevel.segments = 3
hero.rotation_euler.z = 0; hero.keyframe_insert('rotation_euler', frame=1)
hero.rotation_euler.z = math.pi * 1.6; hero.keyframe_insert('rotation_euler', frame=scene.frame_end)
bpy.ops.object.light_add(type='AREA', location=(3, -4, 6))
light = bpy.context.object; light.data.energy = 1100; light.data.shape = 'DISK'; light.data.size = 5
light.rotation_euler = (Vector((0, 0, 0.6)) - light.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.camera_add(location=(4, -6, 3.3))
camera = bpy.context.object; camera.data.lens = 48
camera.rotation_euler = (Vector((0, 0, 0.6)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
scene.camera = camera
(root / 'proof').mkdir(exist_ok=True)
(root / 'out/frames').mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(root / 'proof/original-scene.blend'))
scene.render.image_settings.file_format = 'PNG'
if a.proof:
    frames = sorted({1, max(1, scene.frame_end // 2), scene.frame_end})
    for frame in frames:
        scene.frame_set(frame)
        scene.render.filepath = str(root / 'proof' / f'{frame:06}.png')
        bpy.ops.render.render(write_still=True)
else:
    scene.render.filepath = str(root / 'out/frames/frame-')
    bpy.ops.render.render(animation=True)
print(json.dumps({'status':'rendered', 'technique':'real mesh 3D', 'purpose':'technical starter, not a finished film'}))
