"""Regression check for the bundled Sidewalk Groove scene. Run inside Blender."""
import bpy,math,json
s=bpy.context.scene
o=bpy.data.objects
rho=.582
groups=[("A","A floor fold ",("Record shop with glass display","Sidewalk coffee bar and outdoor chairs","Skate park guardrail and paper bench","Pocket court and its painted hoop","News kiosk with delivery crates","Sheltered street stop with route sign","Panel van in the loading bay","Two row houses on a shared stoop")),
        ("B","B floor fold ",("Rock pool at the headland","Fishing pier with plank steps and barrels","Striped parasols at the dune beach","Striped lighthouse and shale point","Two tidal pools and shell path","Open fishing hut with tin roof","Saffron and teal reef shelves","Driftwood bank and mooring float"))]
actors=[("A",n) for n in ("Skater | path on the rotating record","Second pass | folding city tram","Ginger paper cat follows the inside sidewalk","Paper pigeon in the street 01","Paper pigeon in the street 02","Paper pigeon in the street 03")]+[("B",n) for n in ("Paper manta | path above the record","Harbor sailboat | rides the manta wake","Final chorus | folded humpback","A coral crab crosses the beach")]+[("B","Wake fish jump %02d"%i) for i in range(1,5)]
meshes={n:[m for m in o[n].children_recursive if m.type=="MESH"] for side,n in actors}
floorobjs={side:[o[prefix+"%02d"%(i+1)] for i in range(8)] for side,prefix,_ in groups}
buildings={side:[o[n] for n in names] for side,prefix,names in groups}
master=next(x for x in s.objects if x.name.startswith("Vinyl rotation"))
tip=o["Needle tip"]
s.frame_set(308)
bx,by,_=tip.matrix_world.translation
angB=math.atan2(by,bx+.40)+(7.62-1.25)*math.tau/4.928+math.radians(8.5)
angles={"A":math.radians(-11.5),"B":angB}
prev={}
bad={};support={};tops={}
def note(d,k,f):d.setdefault(k,[]).append(f)
for frame in range(1,577):
    s.frame_set(frame)
    retracting={}
    for side,prefix,names in groups:
        for ix,obj in enumerate(floorobjs[side]):
            sh=obj.data.shape_keys.key_blocks[1].value
            key=(side,ix)
            prev_sheet=prev.get(key,sh)
            toward_closed=sh-prev_sheet>.00015 and sh>.0003
            retracting[key]=toward_closed or (sh>.04 and (side=="A" and frame>=269 or side=="B" and frame>=539))
            prev[key]=sh
            body=buildings[side][ix]
            wall=1+body.parent.rotation_euler.x/(math.pi/2)
            if toward_closed and wall>.035 and not body.hide_render:note(bad,body.name,frame)
            if body.data.shape_keys:
                roof=body.data.shape_keys.key_blocks[1].value
                if roof<.98 and wall<.965 and not body.hide_render:note(tops,body.name,frame)
    rot=master.rotation_euler.z
    for side,n in actors:
        active=[m for m in meshes[n] if not m.hide_render]
        if not active:continue
        pos=[m.matrix_world@v.co for m in active for v in m.data.vertices]
        if max(v.x for v in pos)-min(v.x for v in pos)<.065 and max(v.y for v in pos)-min(v.y for v in pos)<.065:continue
        hits=set()
        for v in pos:
            x,y=v.x+.40,v.y
            if v.z>rho+.047 or not .55**2<x*x+y*y<(1.79 if side=="A" else 1.73)**2:continue
            i=math.floor((math.atan2(y,x)-rot-angles[side])/(math.tau/8)+.5)%8
            if retracting[(side,i)]:hits.add(i)
        for i in hits:note(support,n+" #"+str(i+1),frame)
def ranges(d):return {k:(min(v),max(v),len(v)) for k,v in d.items()}
result = {"floor_retracts_before_walls": ranges(bad),
          "roof_remains_open_while_walls_fold": ranges(tops),
          "floor_retracts_under_actors": ranges(support)}
print(json.dumps(result, indent=2, ensure_ascii=False), flush=True)
if any(result.values()):
    raise RuntimeError("Paper Vinyl retirement sequence check failed")
