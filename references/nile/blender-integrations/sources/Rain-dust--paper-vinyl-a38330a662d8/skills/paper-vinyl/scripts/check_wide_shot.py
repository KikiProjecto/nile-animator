"""Check a locked camera and optional framing witnesses in an editable Blender scene."""
import argparse
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector


def camera_signature(scene, camera):
    # The world-space frustum catches lens, shift, transform and orthographic zoom.
    return [tuple(camera.matrix_world @ corner) for corner in camera.data.view_frame(scene=scene)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--object", action="append", default=[], help="Named mesh inside the frame; repeat as needed.")
    parser.add_argument("--margin", type=float, default=0., help="Normalized clearance on each edge.")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    if not 0 <= args.margin < .5:
        parser.error("Margin must be between 0 and 0.5.")
    scene = bpy.context.scene
    anchors = []
    for name in args.object:
        obj = scene.objects.get(name)
        if not obj or obj.type != "MESH":
            parser.error(f"Choose a mesh in this scene: {name}")
        anchors.append(obj)
    begin = scene.frame_current
    try:
        scene.frame_set(scene.frame_start)
        base = scene.camera
        if base is None:
            raise ValueError("The scene needs a camera.")
        if scene.render.use_border and scene.render.use_crop_to_border:
            raise ValueError("Render region cropping is active.")
        dg = bpy.context.evaluated_depsgraph_get()
        ref = camera_signature(scene,base.evaluated_get(dg))
        for f in range(scene.frame_start,scene.frame_end+1):
            scene.frame_set(f)
            if scene.camera != base:
                raise ValueError(f"Camera switch at frame {f}.")
            cam = base.evaluated_get(dg)
            now = camera_signature(scene,cam)
            if any(abs(q-p)>1e-5 for a,b in zip(ref,now) for p,q in zip(a,b)):
                raise ValueError(f"Camera framing changes at frame {f}.")
            for obj in anchors:
                active = obj.evaluated_get(dg)
                if active.hide_render:
                    raise ValueError(f"{obj.name} hidden at frame {f}.")
                for corner in active.bound_box:
                    v=world_to_camera_view(scene,cam,active.matrix_world @ Vector(corner))
                    if v.z <= 0 or min(v.x,v.y,1-v.x,1-v.y)<args.margin:
                        raise ValueError(f"{obj.name} bounds reach outside margin at frame {f}.")
        print(f"Fixed camera across {scene.frame_end-scene.frame_start+1} frames; checked {len(anchors)} named bounds.")
    finally:
        scene.frame_set(begin)


if __name__ == "__main__":
    main()
