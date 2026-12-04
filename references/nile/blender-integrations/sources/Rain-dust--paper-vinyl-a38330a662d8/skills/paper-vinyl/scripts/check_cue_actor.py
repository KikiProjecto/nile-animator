"""Inspect a physical contact point against the camera and its recovery pose at each scored frame."""
import argparse
import json
import sys
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--marker-prefix',required=True)
    parser.add_argument('--object',required=True,help='Mesh or joint carrying the physical contact point.')
    parser.add_argument('--local',nargs=3,type=float,default=(0,0,0))
    parser.add_argument('--recover',type=int,required=True,help='Frames to a distinct recovery pose.')
    parser.add_argument('--min-pixels',type=float,default=3)
    parser.add_argument('--allow',action='append',default=[],help='Visible parts of the same action, exact object names.')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    scene=bpy.context.scene; actor=scene.objects.get(args.object);cam=scene.camera
    if not actor or not cam or args.recover<=0 or args.min_pixels<=0:parser.error('Check camera, actor, recovery and pixel threshold.')
    frames=sorted({m.frame for m in scene.timeline_markers if m.name.startswith(args.marker_prefix)})
    if len(frames)<2:parser.error('Need repeated scored events.')
    start=scene.frame_current;bad=[];motions=[]
    def point():return actor.matrix_world@Vector(args.local)
    try:
        for i,f in enumerate(frames):
            scene.frame_set(f);p=point();v=world_to_camera_view(scene,cam,p)
            if not (v.z>0 and 0<v.x<1 and 0<v.y<1):bad.append((f,'outside'));continue
            direction=cam.matrix_world.to_quaternion()@Vector((0,0,-1)) if cam.data.type=='ORTHO' else (p-cam.matrix_world.translation).normalized()
            length=cam.data.clip_end
            ok,hit,_,_,obj,_=scene.ray_cast(bpy.context.evaluated_depsgraph_get(),p-direction*length,direction,distance=length)
            if ok and obj!=actor and obj.name not in args.allow and (p-hit).length>.018:bad.append((f,'occluded by '+obj.name))
            later=min(f+args.recover,scene.frame_end,frames[i+1]-1 if i+1<len(frames) else scene.frame_end)
            if later<=f:bad.append((f,'no recovery frames'));continue
            scene.frame_set(later);w=world_to_camera_view(scene,cam,point())
            dx=(w.x-v.x)*scene.render.resolution_x;dy=(w.y-v.y)*scene.render.resolution_y
            motion=(dx*dx+dy*dy)**.5*scene.render.resolution_percentage/100;motions.append(motion)
            if motion<args.min_pixels:bad.append((f,'insufficient visible travel'))
    finally:scene.frame_set(start)
    print(json.dumps(dict(events=len(frames),min_motion_px=round(min(motions),2) if motions else None,issues=bad)))
    if bad:raise ValueError('Inspect reported cues in the final wide shot.')

if __name__=='__main__':main()

