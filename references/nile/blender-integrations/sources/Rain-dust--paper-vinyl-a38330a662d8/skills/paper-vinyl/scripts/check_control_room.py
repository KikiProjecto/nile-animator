"""Check the bundled Control Room build across its full Blender timeline."""
import bpy,bmesh,json,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene
o=bpy.data.objects
land_prefix=("Joined plinth face","Connected folded tunnel edge","Speaker cabinet with chrome","Hinged bass-shaker paving","Large beat-driven paper resonator")
stage=[m for m in s.objects if m.type=="MESH" and m.name.startswith(land_prefix+("Sculpted floor","Groove print","Fountain | floor-mounted"))]
studio_names=("Mix console | sloped","Mix console | sliding","Mix console | hinged",
              "Tape machine | warm","Tape machine | revolving","Monitor light | floor",
              "Monitor light | cantilevered","Monitor light | tilting","Tape crates | stacked","Tape crates | sprung")
studio=[m for m in s.objects if m.type=="MESH" and m.name.startswith(studio_names)]
old_stage=list(stage)
stage+=studio
accent=[m for m in old_stage if m.name.startswith(("Sculpted floor | hinged","Sculpted floor | bass"))]
heads=("Main gold eighth note","Small blue answer note","Magenta beamed notes","Citron accent eighth note")
notes=[m for n in heads for m in o[n].children_recursive if m.type=="MESH"]
notes.extend(m for m in s.objects if m.type=="MESH" and "trailing ink cut" in m.name)
sparks=[m for m in s.objects if m.type=="MESH" and m.name.startswith("Fountain | rising")]
arm=[x for x in o["Tonearm lateral cue"].children_recursive if x.type in ("MESH","CURVE")]
whole=[o[n] for n in ("Oxblood enamel lower shell","Chipboard sleeve","Thin pressed black vinyl","Counterweight")]
pairs={};below={};bounds={};bad=[]
attachments={}
parents=(("Mix console | hinged","Mix console | sloped"),
         ("Tape machine | revolving","Tape machine | warm"),
         ("Monitor light | tilting","Monitor light | floor"))
def note(d,k,f):d.setdefault(k,[]).append(f)
def bvh(obj,dp):
    obj=obj.evaluated_get(dp);m=obj.to_mesh()
    b=BVHTree.FromPolygons([obj.matrix_world@p.co for p in m.vertices],[tuple(p.vertices) for p in m.polygons])
    obj.to_mesh_clear()
    return b
for obj in stage+notes+sparks:
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    t=tuple([sum(f.calc_area()<1e-10 for f in bm.faces),sum(not e.is_manifold for e in bm.edges),sum(e.is_manifold and not e.is_contiguous for e in bm.edges)])
    if any(t):bad.append([obj.name,t])
    bm.free()
for f in range(1,s.frame_end+1):
    s.frame_set(f);dp=bpy.context.evaluated_depsgraph_get()
    active=[x for x in stage if not x.hide_render]
    flying=[x for x in notes if not x.hide_render]
    lit=[x for x in sparks if not x.hide_render]
    for child,base in parents:
        if any(x.name.startswith(child) for x in active) and not any(x.name.startswith(base) for x in active):
            note(attachments,child,f)
    for obj in whole+active+flying+lit:
        for p in obj.bound_box:
            uv=world_to_camera_view(s,s.camera,obj.matrix_world@Vector(p))
            if not (.006<uv.x<.994 and .006<uv.y<.994):note(bounds,obj.name,f)
    for obj in active:
        if min((obj.matrix_world@p.co).z for p in obj.data.vertices)<.5815:note(below,obj.name,f)
    shapes={x:bvh(x,dp) for x in active+flying+lit}
    for p in lit:
        if min((p.matrix_world@v.co).z for v in p.data.vertices)<.601:note(below,p.name,f)
        for obj in active+flying:
            if shapes[p].overlap(shapes[obj]):note(pairs,p.name+" / "+obj.name,f)
    for a in arm:
        if not shapes:continue
        tr=bvh(a,dp)
        for obj,c in shapes.items():
            if tr.overlap(c):note(pairs,a.name+" / "+obj.name,f)
    for m in studio:
        if m not in shapes:continue
        for other in active:
            if other is m:continue
            if other in studio:
                if other.name<=m.name or other.name.split(" | ")[0]==m.name.split(" | ")[0]:continue
            if shapes[m].overlap(shapes[other]):note(pairs,m.name+" / "+other.name,f)
    for m in accent:
        if m not in shapes:continue
        for other in active:
            if other in studio or other is m or other.name.startswith(("Sculpted floor | paired","Sculpted floor | rolled","Groove print")):continue
            if other in accent and other.name<=m.name:continue
            if shapes[m].overlap(shapes[other]):note(pairs,m.name+" / "+other.name,f)
    for b in flying:
        for a in active:
            if shapes[b].overlap(shapes[a]):note(pairs,b.name+" / "+a.name,f)
        nb=next(n for n in heads if b.name.startswith(n))
        for m in flying:
            if m.name<=b.name:continue
            na=next(n for n in heads if m.name.startswith(n))
            if nb!=na and shapes[b].overlap(shapes[m]):note(pairs,nb+" / "+na,f)
def report(d):return {k:[min(v),max(v),len(set(v))] for k,v in d.items()}
report={"out_of_frame":report(bounds),"collisions":report(pairs),"below_record":report(below),
        "bad_mesh":bad,"attachment_without_base":report(attachments)}
print(json.dumps(report, indent=2, ensure_ascii=False),flush=True)
if any(report.values()):
    raise RuntimeError("Paper Vinyl Control Room check failed")
