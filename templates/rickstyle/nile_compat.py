"""Nile's explicit Blender compatibility layer for the pinned Rickstyle kit."""
import bpy
import json
from pathlib import Path


def action_curves(action):
    if hasattr(action, 'fcurves'):
        return action.fcurves
    return [fc for layer in action.layers for strip in layer.strips
            for bag in strip.channelbags for fc in bag.fcurves]


def compositor_tree(scene):
    if hasattr(scene, 'node_tree'):
        scene.use_nodes = True
        return scene.node_tree
    if scene.compositing_node_group is None:
        tree = bpy.data.node_groups.new('NileRickstyleCompositor', 'CompositorNodeTree')
        tree.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        scene.compositing_node_group = tree
    return scene.compositing_node_group


def eevee_engine(scene):
    for name in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
        try:
            scene.render.engine = name
            return
        except TypeError:
            pass
    raise RuntimeError('No supported EEVEE renderer is available')


def mix_input(node, key):
    if node.bl_idname == 'ShaderNodeMix':
        key = {'Fac': 0, 1: 6, 2: 7}.get(key, key)
    return node.inputs[key]


def setup_compositor(scene, glow_threshold=1.18, glow_strength=0.65,
                     glow_size=0.82, vignette=0.14, dispersion=0.002):
    nt = compositor_tree(scene)
    nt.nodes.clear()
    modern = not hasattr(scene, 'node_tree')
    rl = nt.nodes.new('CompositorNodeRLayers')
    rl.scene = scene
    glare = nt.nodes.new('CompositorNodeGlare')
    if hasattr(glare, 'glare_type'):
        glare.glare_type = 'FOG_GLOW'
        glare.quality = 'HIGH'
    else:
        glare.inputs['Type'].default_value = 'Fog Glow'
        glare.inputs['Quality'].default_value = 'High'
    for name, value in [('Threshold', glow_threshold), ('Strength', glow_strength), ('Size', glow_size)]:
        glare.inputs[name].default_value = value
    cb = nt.nodes.new('CompositorNodeColorBalance')
    grade = {'Lift': (0.985, 0.992, 1.018), 'Gamma': (1.012, 1.006, 0.998),
             'Gain': (1.035, 1.022, 1.000)}
    if hasattr(cb, 'correction_method'):
        cb.correction_method = 'LIFT_GAMMA_GAIN'
        for name, value in grade.items():
            setattr(cb, name.lower(), value)
    else:
        cb.inputs['Type'].default_value = 'Lift/Gamma/Gain'
        for name, value in grade.items():
            socket = next(s for s in cb.inputs if s.name == name and s.type == 'RGBA')
            socket.default_value = (*value, 1.0)
    em = nt.nodes.new('CompositorNodeEllipseMask')
    em.inputs['Value'].default_value = 1.0
    em.inputs['Position'].default_value = (0.5, 0.5)
    em.inputs['Size'].default_value = (0.90, 0.92)
    blur = nt.nodes.new('CompositorNodeBlur')
    if hasattr(blur, 'filter_type'):
        blur.filter_type = 'GAUSS'
    else:
        blur.inputs['Type'].default_value = 'Gaussian'
    blur.inputs['Size'].default_value = (260.0, 260.0)

    def mix(mode):
        node = nt.nodes.new('ShaderNodeMix' if modern else 'CompositorNodeMixRGB')
        if modern:
            node.data_type = 'RGBA'
        node.blend_type = mode
        return node

    vig = mix('MULTIPLY')
    mix_input(vig, 'Fac').default_value = vignette
    lens = nt.nodes.new('CompositorNodeLensdist')
    lens.inputs['Distortion'].default_value = 0.0
    lens.inputs['Dispersion'].default_value = dispersion
    lens.inputs['Fit'].default_value = True
    flash = mix('MIX')
    mix_input(flash, 'Fac').default_value = 0.0
    mix_input(flash, 2).default_value = (1.0, 0.98, 0.90, 1.0)
    out = nt.nodes.new('NodeGroupOutput' if modern else 'CompositorNodeComposite')
    mix_output = lambda node: node.outputs[2] if modern else node.outputs['Image']
    for source, destination in [
        (rl.outputs['Image'], glare.inputs['Image']), (glare.outputs['Image'], cb.inputs['Image']),
        (em.outputs['Mask'], blur.inputs['Image']), (cb.outputs['Image'], mix_input(vig, 1)),
        (blur.outputs['Image'], mix_input(vig, 2)), (mix_output(vig), lens.inputs['Image']),
        (lens.outputs['Image'], mix_input(flash, 1)), (mix_output(flash), out.inputs['Image'])]:
        nt.links.new(source, destination)
    return {'glare': glare, 'color_balance': cb, 'vignette_mix': vig,
            'lens_dist': lens, 'flash_mix': flash}


def audit_scene(scene, destination):
    """Check real geometry, resources and deterministic sampled object transforms."""
    missing = [im.filepath for im in bpy.data.images if im.source == 'FILE'
               and not im.packed_file and not Path(bpy.path.abspath(im.filepath)).is_file()]
    meshes = [ob for ob in scene.objects if ob.type == 'MESH']
    curves = [ob for ob in scene.objects if ob.type == 'CURVE']
    frames = sorted({scene.frame_start, (scene.frame_start + scene.frame_end) // 2,
                     scene.frame_end})

    def sample(frame):
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        return {ob.name: [round(v, 7) for row in ob.matrix_world for v in row]
                for ob in scene.objects}

    forward = {str(frame): sample(frame) for frame in frames}
    reverse = {str(frame): sample(frame) for frame in reversed(frames)}
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    hero = [ob for ob in scene.objects if ob.name.startswith('Hero_')
            and ob.type in {'MESH', 'CURVE'} and not ob.hide_render]
    framing = []
    for frame in sorted({scene.frame_start + round(i * (scene.frame_end - scene.frame_start) / 24)
                         for i in range(25)}):
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        depsgraph = bpy.context.evaluated_depsgraph_get()
        projected = []
        for ob in hero:
            evaluated = ob.evaluated_get(depsgraph)
            if ob.type == 'CURVE':
                # Curve control bounds can extend far beyond the rendered bevel.
                # Use evaluated geometry, including modifiers, for framing proof.
                mesh = evaluated.to_mesh()
                try:
                    projected.extend(world_to_camera_view(scene, scene.camera,
                        evaluated.matrix_world @ vertex.co) for vertex in mesh.vertices)
                finally:
                    evaluated.to_mesh_clear()
            else:
                projected.extend(world_to_camera_view(scene, scene.camera,
                    evaluated.matrix_world @ Vector(corner)) for corner in evaluated.bound_box)
        if projected:
            framing.append({'frame': frame,
                            'min_xy': [round(min(p.x for p in projected), 5), round(min(p.y for p in projected), 5)],
                            'max_xy': [round(max(p.x for p in projected), 5), round(max(p.y for p in projected), 5)],
                            'inside': all(0 <= p.x <= 1 and 0 <= p.y <= 1 and p.z > 0 for p in projected)})
    report = {'blender': bpy.app.version_string, 'engine': scene.render.engine,
              'dimensions': [scene.render.resolution_x, scene.render.resolution_y],
              'frame_range': [scene.frame_start, scene.frame_end],
              'mesh_objects': len(meshes), 'curve_objects': len(curves),
              'vertices': sum(len(ob.data.vertices) for ob in meshes),
              'actions': len(bpy.data.actions), 'images': len(bpy.data.images),
              'missing_images': missing, 'sample_frames': frames,
              'reverse_seek_transforms_match': forward == reverse,
              'starter_hero_framing': {'all_samples_inside': bool(framing) and all(x['inside'] for x in framing),
                                       'samples': framing},
              'scope': 'Sampled object matrices; not a complete contact, deformation or film QA test.'}
    Path(destination).write_text(json.dumps(report, indent=2) + '\n')
    scene.frame_set(scene.frame_start)
    if missing or not meshes or not curves or forward != reverse:
        raise RuntimeError('Rickstyle scene audit failed; inspect scene-facts.json')
