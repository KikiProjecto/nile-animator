from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

TAU = math.tau
RADIANS = math.radians
sys.path.insert(0, str(Path(__file__).resolve().parent))
from control_room_cues import BEAT, FPS, LAND_AT, LENGTH, LIFT_AT, cue_times, meter_levels

DISC_X = -0.40
DISC_Z = 0.582
DISC_R = 1.975
NEEDLE_ANGLE = RADIANS(-22)
NEEDLE_R = 1.89
FRAME_END = round(LENGTH * FPS)
SECTOR_COUNT = 16
SECTOR_ARC = TAU / SECTOR_COUNT
FIRST_SECTOR = NEEDLE_ANGLE + RADIANS(7.5)
SITE_ANGLE=RADIANS(-85)
def parse_arguments():
    parser = argparse.ArgumentParser(description="Build and render the Paper Vinyl demo scene.")
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--config", type=Path)
    parser.add_argument("--mode", choices=("proof", "preview", "final", "build"), default="final")
    parser.add_argument("--engine", choices=("eevee", "cycles"), default="eevee")
    return parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])


OPTIONS = parse_arguments()
REVIEW_DIR = OPTIONS.out.expanduser().resolve()
REVIEW_DIR.mkdir(parents=True, exist_ok=True)
CONFIG = json.loads(OPTIONS.config.read_text(encoding="utf-8-sig")) if OPTIONS.config else {}


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = FPS
scene.frame_start = 1
scene.frame_end = FRAME_END
scene.render.resolution_x = 1608
scene.render.resolution_y = 1072
scene.render.resolution_percentage = 100
scene.render.engine = "BLENDER_EEVEE" if OPTIONS.engine == "eevee" else "CYCLES"
if OPTIONS.engine == "eevee":
    scene.eevee.taa_render_samples = 18 if OPTIONS.mode in ("build", "final") else 10
else:
    scene.cycles.samples = 24 if OPTIONS.mode == "final" else 12
    scene.cycles.use_denoising = True
if OPTIONS.mode in ("proof", "preview"):
    scene.render.resolution_percentage = 48

scene.render.use_persistent_data = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = .20
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"


def collection(name):
    group = bpy.data.collections.new(name)
    scene.collection.children.link(group)
    return group


deck = collection("01 | Turntable & sleeve")
paper = collection("02 | Eight paper panels")
lights = collection("03 | Studio")


def add_object(name, data, group, parent=None, loc=(0, 0, 0)):
    obj = bpy.data.objects.new(name, data)
    group.objects.link(obj)
    obj.parent = parent
    obj.location = loc
    return obj


def linear_channel(value):
    return value / 12.92 if value < 0.04045 else ((value + 0.055) / 1.055) ** 2.4


def color(hex_rgb):
    return tuple(linear_channel(int(hex_rgb[i:i+2], 16) / 255) for i in (0, 2, 4))


def material(name, tone, rough=.46, metal=0, paper_bump=False, emit=0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tone = CONFIG.get("materials", {}).get(name, tone)
    rgba = (*color(tone), 1)
    mat.diffuse_color = rgba
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit:
        bsdf.inputs["Emission Color"].default_value = rgba
        bsdf.inputs["Emission Strength"].default_value = emit
    if paper_bump:
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 145
        noise.inputs["Detail"].default_value = 2
        coord = nodes.new("ShaderNodeTexCoord")
        links.new(coord.outputs["Object"], noise.inputs["Vector"])
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = .20
        bump.inputs["Distance"].default_value = .009
        links.new(noise.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


cream = material("Uncoated cream cardstock", "F1D9A4", .74, paper_bump=True)
lightcream = material("Warm ivory cardstock", "F2E3BE", .72, paper_bump=True)
terra = material("Terracotta cardstock", "B85135", .7, paper_bump=True)
olive = material("Olive cardstock", "66774D", .78, paper_bump=True)
dark = material("Charcoal ink", "342D27", .64)
ink = material("Brass-colored scoring ink", "AA8553", .56, .12)
skin = material("Sienna print", "A75E42", .69)
arm_gold = material("Brushed brass tonearm", "D7AB69", .255, .74)
machined = material("Champagne anodized aluminum", "B8A289", .30, .76)
rubber = material("Rubber", "252323", .69)
graphite = material("Graphite metal faceplate", "333231", .48, .17, paper_bump=True)
label = material("Burnt-orange center label", "CB471C", .65, paper_bump=True)
led = material("Warm pilot lamp", "FFAD43", .44, emit=2.4)
tabletop = material("Warm studio backdrop", "D4A579", .79)

vinyl = material("Pressed vinyl | spiral grooves", "171411", .30, .13)
nodes = vinyl.node_tree.nodes
links = vinyl.node_tree.links
bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
coord = nodes.new("ShaderNodeTexCoord")
radius = nodes.new("ShaderNodeVectorMath")
radius.operation = "LENGTH"
links.new(coord.outputs["Object"], radius.inputs[0])
freq = nodes.new("ShaderNodeMath")
freq.operation = "MULTIPLY"
freq.inputs[1].default_value = 370
links.new(radius.outputs[0], freq.inputs[0])
sine = nodes.new("ShaderNodeMath")
sine.operation = "SINE"
links.new(freq.outputs[0], sine.inputs[0])
ramp = nodes.new("ShaderNodeMapRange")
ramp.inputs["From Min"].default_value = -1
ramp.inputs["From Max"].default_value = 1
ramp.inputs["To Min"].default_value = .24
ramp.inputs["To Max"].default_value = .45
links.new(sine.outputs[0], ramp.inputs["Value"])
links.new(ramp.outputs[0], bsdf.inputs["Roughness"])
grooves = nodes.new("ShaderNodeBump")
grooves.inputs["Strength"].default_value = .12
grooves.inputs["Distance"].default_value = .0030
links.new(sine.outputs[0], grooves.inputs["Height"])
links.new(grooves.outputs["Normal"], bsdf.inputs["Normal"])

wood = material("Oiled walnut with long grain", "814622", .30)
nodes = wood.node_tree.nodes
links = wood.node_tree.links
tex_coord = nodes.new("ShaderNodeTexCoord")
stretch = nodes.new("ShaderNodeVectorMath")
stretch.operation = "MULTIPLY"
stretch.inputs[1].default_value = (1.6, 27., 45.)
links.new(tex_coord.outputs["Object"], stretch.inputs[0])
noise = nodes.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value = 2.2
noise.inputs["Detail"].default_value = 4
noise.inputs["Roughness"].default_value = .66
links.new(stretch.outputs[0], noise.inputs["Vector"])
palette = nodes.new("ShaderNodeValToRGB")
palette.color_ramp.elements[0].position = .18
palette.color_ramp.elements[0].color = (*color("32180D"), 1)
palette.color_ramp.elements[1].position = .83
palette.color_ramp.elements[1].color = (*color("85502B"), 1)
links.new(noise.outputs["Fac"], palette.inputs[0])
links.new(palette.outputs[0], next(n for n in nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"])


class MeshParts:
    def __init__(self):
        self.verts, self.faces, self.materials, self.indices = [], [], [], []

    def face(self, indices, mat):
        if mat not in self.materials:
            self.materials.append(mat)
        self.indices.append(self.materials.index(mat))
        self.faces.append(indices)

    def prism(self, point_loop, normal, depth, mat, edge=None):
        """Build a closed, independently extruded paper shape."""
        ring = [Vector(p) for p in point_loop]
        face_normal = sum((a.cross(b) for a, b in zip(ring, ring[1:] + ring[:1])), Vector())
        if face_normal.dot(Vector(normal)) < 0:
            ring.reverse()
        offset = len(self.verts)
        n = len(ring)
        top = [p + Vector(normal) * depth for p in ring]
        self.verts.extend(ring + top)
        lookup = {tuple(p): i for i, p in enumerate(ring)}
        for triangle in tessellate_polygon([ring]):
            ids = [p if isinstance(p, int) else lookup[tuple(p)] for p in triangle]
            a, b, c = [ring[i] for i in ids]
            if (b-a).cross(c-a).dot(Vector(normal)) < 0:
                ids.reverse()
            self.face(tuple(offset + k for k in reversed(ids)), mat)
            self.face(tuple(offset + n + k for k in ids), mat)
        for i in range(n):
            j = (i + 1) % n
            self.face((offset+i, offset+j, offset+n+j, offset+n+i), edge or mat)

    def xz(self, pts, y, depth, mat, edge=None):
        self.prism([(x,y,z) for x,z in pts], (0,1,0), depth, mat, edge)

    def rect(self, left, right, bottom, top, y, depth, mat, edge=None):
        self.xz([(left,bottom),(right,bottom),(right,top),(left,top)], y, depth, mat, edge)

    def box(self, at, size, mat):
        x,y,z = at
        w,d,h = [v/2 for v in size]
        self.rect(x-w,x+w,z-h,z+h,y-d,d*2,mat)

    def build(self, name, group, parent=None, loc=(0,0,0)):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], self.faces)
        mesh.update()
        obj = add_object(name, mesh, group, parent, loc)
        for mat in self.materials:
            mesh.materials.append(mat)
        for poly, idx in zip(mesh.polygons, self.indices):
            poly.material_index = idx
        return obj


def box(name, at, size, mat, group=deck, parent=None, bevel=0):
    parts = MeshParts()
    parts.box((0,0,0),size,mat)
    obj = parts.build(name,group,parent,at)
    if bevel:
        modifier = obj.modifiers.new("Soft machined edges","BEVEL")
        modifier.width = bevel
        modifier.segments = 3
        modifier.harden_normals = True
    return obj


def cylinder(name, rad, depth, at, mat, group=deck, parent=None, segments=96, bevel=0):
    parts = MeshParts()
    parts.prism([(rad*math.cos(TAU*i/segments),rad*math.sin(TAU*i/segments),-depth/2) for i in range(segments)],
                (0,0,1),depth,mat)
    obj = parts.build(name,group,parent,at)
    for face in obj.data.polygons:
        face.use_smooth = len(face.vertices) == 4
    if bevel:
        mod = obj.modifiers.new("Turned edge","BEVEL")
        mod.width = bevel
        mod.segments = 3
        mod.harden_normals = True
    return obj


def curve(name, coords, radius, mat, group=deck, parent=None, bezier=False):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "3D"
    data.resolution_u = 20
    data.bevel_depth = radius
    data.bevel_resolution = 3
    data.use_fill_caps = True
    if bezier:
        spl = data.splines.new("BEZIER")
        spl.bezier_points.add(len(coords)-1)
        for p, co in zip(spl.bezier_points, coords):
            p.co = co
            p.handle_left_type = p.handle_right_type = "AUTO"
    else:
        spl = data.splines.new("POLY")
        spl.points.add(len(coords)-1)
        for p, co in zip(spl.points, coords):
            p.co = (*co, 1)
    data.materials.append(mat)
    return add_object(name,data,group,parent)


def ring(name, radius, z, thickness, mat, parent=None, length=TAU, start=0):
    steps = max(48, round(length*37))
    return curve(name, [(radius*math.cos(start+length*j/steps),
                         radius*math.sin(start+length*j/steps),z) for j in range(steps+1)],
                 thickness,mat,parent=parent)


def configured_font(key, fallback):
    value = CONFIG.get(key)
    if not value:
        return fallback
    path = Path(value).expanduser()
    if not path.is_absolute():
        path = OPTIONS.config.parent / path
    return bpy.data.fonts.load(str(path.resolve()))


FONT_DIR = Path(__file__).resolve().parent / "fonts"
bold = configured_font("sans_font", bpy.data.fonts.load(str(FONT_DIR / "Barlow-SemiBold.ttf")))
TITLE = CONFIG.get("title", "CONTROL ROOM")
ARTIST = CONFIG.get("artist_credit", "PAPER VINYL")


def text(name, value, size, at, mat, font=bold, parent=None, rotate=(0,0,0), tracking=1):
    data = bpy.data.curves.new(name, "FONT")
    data.body = value
    data.align_x = "CENTER"
    data.align_y = "CENTER"
    data.font = font
    fit = {"Track title": 14, "Artist name": 17}.get(name)
    data.size = size * min(1, fit/max(1, len(value))) if fit else size
    data.space_character = tracking
    data.extrude = .0005
    data.materials.append(mat)
    obj = add_object(name,data,deck,parent,at)
    obj.rotation_euler = rotate
    return obj


box("Studio ground",(0,0,-.07),(200,200,.12),tabletop,lights)
for x in (-2.36, 2.38):
    for y in (-1.78, 1.79):
        cylinder("Isolating rubber foot",.219,.115,(x,y,.058),rubber,segments=32,bevel=.02)

oxide=material("Deep oxblood enamel on cast casing","813140",.33,.28)
oxide_edge=material("Burnished brick-red factory edges","B84F5B",.31,.37)
enamel=material("Petrol blue enamel with hammered texture","24283E",.37,.23,paper_bump=True)
enamel_lip=material("Dark bonded rubber edge","283739",.55,.17)
Alu=material("Cream aluminum lettering and tilt panel","CDB693",.35,.59)
face_dark=material("Tobacco brown smoked level window","282927",.35,.14)
warm_pilot=material("Warm VU segment","FF806A",.36,emit=1.5)
green_pilot=material("Sea glass VU segment","C6F268",.38,emit=1.0)
muted_segment=material("Darkened meter mark","4A4840",.66,.18)
# Rounded, sloped industrial broadcast deck chassis, with rear and front sections
# at different widths to give it the profile of a compact tabletop amplifier.
box("Oxblood enamel lower shell",(.02,-.025,.235),(5.58,4.61,.254),oxide,bevel=.132)
case_band=MeshParts()
low=[(-2.67,-2.25,.280),(2.73,-2.25,.28),(2.73,2.212,.28),(-2.66,2.212,.28)]
high=[(-2.553,-2.143,.408),(2.620,-2.143,.408),(2.620,2.139,.408),(-2.554,2.139,.408)]
for i,(a,b) in enumerate(zip(low,low[1:]+low[:1])):
    c=high[(i+1)%4];d=high[i]
    normal=(Vector(b)-Vector(a)).cross(Vector(d)-Vector(a)).normalized()
    case_band.prism([a,b,c,d],normal,.023,oxide_edge)
case_band.build("Sloping enamel rim surrounds the inset panel",deck)
box("Petrol inset instrument panel",(.04,.013,.419),(5.328,4.324,.088),enamel,bevel=.081)
box("Nickel isolation lip",(.04,.013,.367),(5.36,4.35,.029),enamel_lip,bevel=.09)
box("Aluminum amp recess",(.020,-2.318,.238),(4.96,.039,.155),Alu,bevel=.020)
box("Smoked instrument strip",(-.713,-2.346,.240),(2.272,.029,.117),face_dark,bevel=.010)
# Two columns of real LED segments, switched one by one using the music envelope.
vu=[]
for row in range(2):
    for i in range(22):
        x=-1.749+i*.096
        z=.216+row*.042
        box("Unlit meter segment",(x,-2.366,z),(.063,.011,.021),muted_segment,bevel=.002)
        lit=box("Backlit meter segment",(x,-2.373,z),(.060,.010,.016),
                green_pilot if i<15 else warm_pilot,bevel=.002)
        vu.append((lit,row,i))
for j,x in enumerate((.692,.982,1.27)):
    trim=cylinder("Nickel amp inset socket",.059,.027,(x,-2.350,.240),face_dark,segments=36,bevel=.006)
    trim.rotation_euler.x=math.pi*.5
    button=cylinder("Bronze amp switch",.043,.028,(x,-2.370,.240),arm_gold if j==0 else oxide_edge,segments=36,bevel=.006)
    button.rotation_euler.x=math.pi*.5
text("Cast chassis model mark","BASS ROOM",.093,(1.9,-2.348,.249),face_dark,bold,rotate=(math.pi/2,0,0),tracking=1.11)
for side in (-1,1):
    for i in range(16):
        slot=box("Recessed amp vent",((2.733 if side>0 else -2.685),1.95-i*.070,.258),
                 (.013,.038,.056),face_dark,bevel=.004)
        slot.rotation_euler.x=.22
# Flush hardware on the right of the platter catches the rim light.
for y in (-2.02,2.008):
    for x in (-2.425,2.474):
        cylinder("Deck panel machine screw",.030,.011,(x,y,.463),machined,segments=24,bevel=.003)
        box("Screw head slot",(x,y,.469),(.038,.004,.0018),face_dark)
cylinder("Fixed center spindle",.04,.15,(DISC_X,0,DISC_Z+.071),machined,segments=36,bevel=.012)
cylinder("Platter lower rubber layer",2.004,.069,(DISC_X,0,.489),rubber,bevel=.014)
cylinder("Platter champagne rim",2.004,.060,(DISC_X,0,.539),machined,segments=192,bevel=.010)
rotor = add_object("Vinyl rotation | one whole turn per musical phrase",None,deck,loc=(DISC_X,0,DISC_Z))
cylinder("Thin pressed black vinyl",DISC_R,.025,(0,0,-.0125),vinyl,parent=rotor,segments=256,bevel=.004)
# Five cutting bands carry the catchlight across the exposed black lacquer.
etch=material("Graphite etched into the lacquer","302E2E",.33,.29)
for index,r in enumerate((.542,.562,.587,.615,.647,.682,.820,.839,.986,1.014,1.214,1.233,1.457,1.490,1.628,1.651,1.798,1.826,1.844,1.913,1.952)):
    ring("Lathe cutting band %02d"%index,r,.00054,.0016 if index%3 else .0021,etch,rotor)
cylinder("Round orange paper label",.507,.006,(0,0,.0030),label,parent=rotor,segments=120)
ring("Label printed circle",.467,.0070,.004,cream,rotor)
ring("Vinyl run-in groove",1.937,.0011,.002,graphite,rotor)
text("Label A side","BASS ROOM",.099,(0,-.171,.008),lightcream,bold,rotor,tracking=1.15)
text("Label album title",TITLE,.041,(0,.187,.008),lightcream,bold,rotor,tracking=1.07)
text("Label catalog mark",ARTIST,.046,(0,-.295,.008),lightcream,bold,rotor)

for i in range(25):
    theta = i*TAU/25
    if i < 23:
        at = (2.25+math.cos(theta)*.193,-1.72+math.sin(theta)*.193,.539)
        mark=box("Knob knurl",at,(.016,.018,.063),arm_gold,bevel=.003)
        mark.rotation_euler.z=theta
cylinder("Knob seat",.213,.023,(2.25,-1.72,.479),rubber,segments=64,bevel=.010)
cylinder("Brass playback knob",.190,.099,(2.25,-1.72,.533),arm_gold,segments=64,bevel=.021)
box("Knob index",(2.221,-1.80,.585),(.018,.057,.008),dark,bevel=.004)
cylinder("Recessed pilot lamp socket",.042,.012,(2.60,-1.72,.471),machined,segments=32,bevel=.005)
cylinder("Amber pilot light",.030,.013,(2.60,-1.72,.483),led,segments=32,bevel=.006)

base_pivot = (2.035,1.37,.984)
nx = DISC_X+NEEDLE_R*math.cos(NEEDLE_ANGLE)
ny = NEEDLE_R*math.sin(NEEDLE_ANGLE)
yaw = math.atan2(ny-base_pivot[1], nx-base_pivot[0])
length = math.hypot(nx-base_pivot[0], ny-base_pivot[1])
for i,(r,d,z,m) in enumerate([
    (.352,.050,.489,rubber),(.326,.095,.554,arm_gold),
    (.255,.142,.663,arm_gold),(.197,.149,.808,machined),
    (.153,.125,.924,arm_gold)]):
    cylinder(f"Tonearm pivot collar {i}",r,d,(*base_pivot[:2],z),m,segments=64,bevel=.014)
arm_rot = add_object("Tonearm lateral cue",None,deck,loc=base_pivot)
arm_lift = add_object("Tonearm lift hinge",None,deck,parent=arm_rot)
curve("Continuous brass S tube",
      [(-.68,0,0),(-.26,0,0),(.34,-.035,0),(.70,-.16,-.012),
       (1.13,-.24,-.040),(length-.27,-.09,-.055),(length-.12,0,-.068)],
      .058,arm_gold,parent=arm_lift,bezier=True)
collar=cylinder("Counterweight",.180,.269,(-.48,0,.012),arm_gold,parent=arm_lift,segments=72,bevel=.019)
collar.rotation_euler.y=math.pi/2
collar=cylinder("Counterweight rubber collar",.141,.052,(-.326,0,.012),rubber,parent=arm_lift,segments=48,bevel=.008)
collar.rotation_euler.y=math.pi/2
box("Headshell",(length-.012,0,-.095),(.31,.184,.060),graphite,parent=arm_lift,bevel=.018)
for x in (length-.104,length-.004):
    for y in (-.046,.046):
        cylinder("Headshell brass fastener",.020,.009,(x,y,-.061),machined,parent=arm_lift,segments=18,bevel=.002)
box("Phono cartridge",(length+.025,0,-.184),(.185,.138,.126),dark,parent=arm_lift,bevel=.012)
box("Ivory stylus carrier",(length+.022,0,-.273),(.132,.104,.058),cream,parent=arm_lift,bevel=.006)
curve("Diamond cantilever",[(length+.039,0,-.294),(length+.014,0,DISC_Z-base_pivot[2]+.040),
                           (length,0,DISC_Z-base_pivot[2]+.0015)],.012,machined,parent=arm_lift)
cylinder("Needle tip",.012,.025,(length,0,DISC_Z-base_pivot[2]+.0125),dark,parent=arm_lift,segments=12)
# A felt-lined brass yoke supports the arm in its returned position.
rest_az=yaw+RADIANS(31)
rest_len=1.65
rest_yaw=RADIANS(6.9)
rest_x=base_pivot[0]+rest_len*math.cos(rest_yaw)*math.cos(rest_az)+.14*math.sin(rest_az)
rest_y=base_pivot[1]+rest_len*math.cos(rest_yaw)*math.sin(rest_az)-.14*math.cos(rest_az)
rest_z=base_pivot[2]+rest_len*math.sin(rest_yaw)-.054
cylinder("Arm rest brass foot",.095,.033,(rest_x,rest_y,.485),machined,segments=40,bevel=.008)
cylinder("Arm rest post",.036,rest_z-.564,(rest_x,rest_y,(rest_z-.564)*.5+.50),arm_gold,segments=32)
for sign in (-1,1):
    coords=[]
    for across,up in ((0,-.064),(.037,-.061),(.071,-.035),(.086,.057)):
        coords.append((rest_x-across*sign*math.sin(rest_az),rest_y+across*sign*math.cos(rest_az),rest_z+up))
    curve("Felt-lined cue yoke",coords,.0125,rubber,bezier=True)
curve("Manual lift lever",[(2.385,1.36,.582),(2.49,1.38,.63),(2.536,1.38,.87)],.020,arm_gold)


def eased(v):
    v = min(1., max(0., v))
    return v*v*(3-2*v)


def polar(r, theta, z):
    return r*math.cos(theta), r*math.sin(theta), z


def set_hidden(obj, visible, frame):
    obj.hide_render = not visible
    obj.keyframe_insert(data_path="hide_render",frame=frame)


def card_xy(parts, outline, z, depth, tint, edge=None):
    parts.prism([(x,y,z) for x,y in outline],(0,0,1),depth,tint,edge)


def ground_finish(ob,theta):
    natural=ob.shape_key_add(name="Unfolded and supporting the scene")
    pleat=ob.shape_key_add(name="Radial pleat along the paper score")
    seed=ob.shape_key_add(name="Paper nested at the stylus")
    seed.relative_key=pleat
    groove=NEEDLE_R
    for origin,fold,pin in zip(natural.data,pleat.data,seed.data):
        z=origin.co.z
        d=(math.atan2(origin.co.y,origin.co.x)-theta+math.pi)%TAU-math.pi
        r=math.hypot(*origin.co[:2])
        fold.co=polar(r,theta+.055*d,.006+z*.63+.020*(.5+.5*math.cos(d*32)))
        pin.co=polar(groove+(r-groove)*.009,theta+.009*d,.003+z*.16)
    return ob,(pleat,seed)


def disc_xz(parts,x,z,y,r,thick,hue,edge=None,steps=24):
    pts=[(x+r*math.cos(i*TAU/steps),z+r*math.sin(i*TAU/steps)) for i in range(steps)]
    parts.xz(pts,y,thick,hue,edge)


def little_cylinder(parts,x,y,z,r,d,hue,edge=None,steps=12):
    pts=[(x+r*math.cos(i*TAU/steps),y+r*math.sin(i*TAU/steps)) for i in range(steps)]
    card_xy(parts,pts,z,d,hue,edge)


def key_location(obj,where,f):
    obj.location=where
    obj.keyframe_insert(data_path="location",frame=f)


def key_rotation(obj,angles,f):
    obj.rotation_euler=angles
    obj.keyframe_insert(data_path="rotation_euler",frame=f)


def key_scale(obj,scale,f):
    obj.scale=scale
    obj.keyframe_insert(data_path="scale",frame=f)


def smoothpath(points,t):
    if t<=points[0][0]: return points[0][1:]
    if t>=points[-1][0]: return points[-1][1:]
    for i in range(len(points)-1):
        a,b=points[i:i+2]
        if a[0]<=t<=b[0]:
            before=points[max(0,i-1)]
            after=points[min(i+2,len(points)-1)]
            dt=b[0]-a[0]
            x=(t-a[0])/dt
            out=[]
            for j in range(1,len(a)):
                m0=(b[j]-before[j])/(b[0]-before[0])
                m1=(after[j]-a[j])/(after[0]-a[0])
                out.append((2*x**3-3*x*x+1)*a[j]+(x**3-2*x*x+x)*dt*m0
                           +(-2*x**3+3*x*x)*b[j]+(x**3-x*x)*dt*m1)
            return tuple(out)


def phase_open(t,start,rise,close,fall):
    return eased((t-start)/rise)*(1.-eased((t-close)/fall))

def activate_surface(keys,level,f):
    pleat,seed=keys
    pleat.value=1-eased((level-.12)/.88)
    seed.value=1-eased(level/.52)
    pleat.keyframe_insert(data_path="value",frame=f)
    seed.keyframe_insert(data_path="value",frame=f)


# Hi-fi sleeve, cut from two offset sheets and screen printed with its own graphics.
sleeve=add_object("Separate paper record sleeve",None,deck,loc=(-4.04,1.39,1.155))
sleeve.rotation_euler.z=RADIANS(9)
fuchsia=material("Fluorescent raspberry paper","BE2E61",.64,paper_bump=True)
lime=material("Acid lime paper","CBEC50",.62,paper_bump=True)
ultra=material("Ultramarine paper","4946B1",.65,paper_bump=True)
inkblack=material("Ink blue paper","191A35",.69,paper_bump=True)
shell=material("Eggshell Manila paper","F2D3AA",.70,paper_bump=True)
slate2=material("Concrete paper","78647D",.74,paper_bump=True)
box("Chipboard sleeve",(0,.026,0),(2.32,.101,2.29),slate2,parent=sleeve,bevel=.011)
box("Oxide-red printed sleeve",(0,-.033,0),(2.25,.017,2.23),fuchsia,parent=sleeve,bevel=.006)
box("Dark sleeve spine",(-1.124,.010,0),(.046,.090,2.25),inkblack,parent=sleeve)
for x in (-.74,.74):
    stand=MeshParts()
    stand.prism([(x,.041,-1.143),(x,.46,-1.143),(x,.057,-.613)],(1,0,0),.037,inkblack)
    stand.build("Folded cover stand",deck,sleeve)
art=MeshParts()
for i,(radius,mat) in enumerate(((.80,inkblack),(.72,slate2),(.695,inkblack),(.56,ultra),(.391,fuchsia),(.285,lime))):
    pts=[(.15+radius*math.cos(j*TAU/96),-.18+radius*math.sin(j*TAU/96)) for j in range(96)]
    art.xz(pts,-.052-i*.003,.002,mat)
# Two distinct print finishes and a torn arrow over the record graphic.
art.xz([(-.955,-.28),(-.84,-.56),(.815,.123),(.64,.141),(.923,.46),(.13,.303),(.307,.233)],
       -.085,.010,shell,lime)
art.xz([(-.98,-.34),(-.91,-.46),(-.205,-.138),(-.262,-.124)],-.104,.005,lime)
for i in range(12):
    x=-.95+i*.037
    art.rect(x,x+.010+(i%3)*.005,-.964,-.803,-.073,.009,inkblack)
art.build("Original print / torn arrow and lacquer circles",deck,sleeve)
text("Track title",TITLE,.251,(0,-.086,.846),shell,bold,sleeve,(math.pi/2,0,0),.90)
text("Artist name",ARTIST,.113,(.204,-.088,-.908),shell,bold,sleeve,(math.pi/2,0,0),.94)


def light(name, at, target, power, tone, size, size_y=None):
    data=bpy.data.lights.new(name,"AREA")
    data.energy=power
    data.color=tuple(int(tone[i:i+2],16)/255 for i in (0,2,4))
    data.shape="RECTANGLE" if size_y else "DISK"
    data.size=size
    if size_y:
        data.size_y=size_y
    ob=add_object(name,data,lights,loc=at)
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat("-Z","Y").to_euler()
    return ob


def piece(name,xyz=(0,0,0),parent=None):
    return add_object(name,None,paper,parent or rotor,xyz)


def polar_mesh(p,r0,r1,a0,a1,z,thick,mat,edge=None):
    pts=[polar(r,a,z) for r,a in ((r0,a0),(r1,a0),(r1,a1),(r0,a1))]
    p.prism(pts,(0,0,1),thick,mat,edge)


def scaling(root,meshes,amount,f,zfloor=.009):
    s=.004+.996*amount
    key_scale(root,(s,s,zfloor+(1-zfloor)*amount),f)
    for ob in meshes:set_hidden(ob,amount>.003,f)


def revolutions(q):
    q=max(0,q)
    if q<=7.6:return q/8
    if q>=8.4:return 1.0138+(q-8.4)*.0345
    u=(q-7.6)/.8
    return .95+.1*u+(.0345-.125)*.8*(u**3-.5*u**4)


night=material("Black-violet paper stage","25263D",.72,paper_bump=True)
floor_g=material("Gray violet textured floor","413C51",.78,paper_bump=True)
floor_h=material("Sharply creased purple graphite","61536B",.71,paper_bump=True)
deep_g=material("Ink-dark stage braces","16192C",.64,paper_bump=True)
graph=material("Folded speaker slate","44384E",.70,paper_bump=True)
foil=material("Champagne screenprint foil","E9CEAC",.39,.40,paper_bump=True)
acid=material("Citron card strip","B8DA43",.58,paper_bump=True)
acid_e=material("Citron lamp in the speaker grille","D1FC55",.46,emit=1.8)
pink_e=material("Raspberry stage inner lamp","F85D91",.43,emit=1.65)
blue_e=material("Cobalt paper edge light","65D6FC",.40,emit=1.45)
dust_e=material("Foiled salmon impulse stripe","FFA784",.42,emit=1.2)
staging=piece("Linked underground sound-test floor and arch")
staging.rotation_euler.z=SITE_ANGLE

# The first revolution unfolds one floor with a continuous shared rim.
def floor_panel(index,theta):
    p=MeshParts()
    for j in range(8):
        a=theta+SECTOR_ARC*(j/8-.499)+.00008
        b=theta+SECTOR_ARC*((j+1)/8-.499)-.00008
        polar_mesh(p,.511,1.767,a,b,.003,.010,night,night)
        polar_mesh(p,1.754,1.775,a,b,.012,.005,floor_h)
        if j in (1,5):polar_mesh(p,1.615,1.660,a,a+(b-a)*.44,.016,.004,foil,graph)
    return ground_finish(p.build("Joined iris floor leaf %02d"%index,paper,rotor),theta)

ground=[floor_panel(i,FIRST_SECTOR+i*SECTOR_ARC) for i in range(16)]

def onstage(name,xy=(0,0,0),parent=None):
    return piece(name,xy,parent or staging)

def xpaper(p,pts,mat,edge=None,thick=.012):
    a,b,c=(Vector(v) for v in pts[:3])
    normal=(b-a).cross(c-a).normalized()
    if normal.z<0:normal=-normal
    poly=[Vector(x) for x in pts]
    for tri in tessellate_polygon([poly]):
        tris=[poly[i] if isinstance(i,int) else i for i in tri]
        if (tris[1]-tris[0]).cross(tris[2]-tris[0]).length_squared>1e-12:
            p.prism(tris,normal,thick,mat,edge)

def segment(p,a,b,y,z,w,material):
    tip=Vector((b-a[0],0,z-a[1]))
    normal=tip.cross(Vector((0,1,0))).normalized()
    start=Vector((a[0],y,a[1]))
    end=Vector((b,y,z))
    p.prism([start-normal*w/2,end-normal*w/2,end+normal*w/2,start+normal*w/2],
             (0,1,0),.048,material,deep_g)

# Four connected spans share one curved stage edge, rather than repeated vignettes.
stage_sections=[]
for i in range(4):
    x=.944-(i+.5)*.472
    section=onstage("One section of a linked speaker plinth",(x,.865,.019))
    pp=MeshParts()
    pp.box((0,-.014,.025),(.471,.608,.040),graph)
    pp.box((0,-.317,.030),(.471,.027,.046),floor_h)
    for r in range(4):
        xx=-.175+r*.112
        pp.box((xx,-.337,.035),(.063,.014,.015),acid if (i+r)%3==0 else floor_g)
    stage_sections.append((section,pp.build("Joined plinth face and exposed front bolts",paper,section),i))

# A single sculptural portal traces the cutaway around the three cabinets.
portal=[]
profiles=[
    ((-1.123,.056),(-1.147,.412),(-.872,.928),(-.486,1.042)),
    ((-.486,1.042),(0,1.198),(.486,1.042)),
    ((.486,1.042),(.872,.928),(1.147,.412),(1.123,.056)),
]
for i,profile in enumerate(profiles):
    base=onstage("Paper tunnel portal")
    stamped=MeshParts()
    for (x,z),(xx,zz) in zip(profile,profile[1:]):
        for y in (.633,1.093):
            segment(stamped,(x,z),xx,y,zz,.094,graph)
            if y<.8:
                segment(stamped,(x,z+.033),xx,y-.018,zz+.033,.020,foil)
        xpaper(stamped,[(x,.619,z+.030),(xx,.619,zz+.030),(xx,1.153,zz+.030),(x,1.153,z+.030)],
               floor_h if i!=1 else deep_g,graph)
    portal.append((base,stamped.build("Connected folded tunnel edge and rear backing",paper,base),i))

underprint=MeshParts()
for i in range(17):
    a=RADIANS(-155+i*8.1)
    polar_mesh(underprint,.538,.558,a,a+RADIANS(7.75),.017,.003,floor_h)
    for k in (0,1):
        r=.71 if k==0 else 1.416
        polar_mesh(underprint,r,r+.013,a,a+RADIANS(7.75),.018,.003,floor_h)
for x in (-.14,.14):
    for j in range(4):
        y=-1.462+.087*j
        underprint.box((x,y,.018),(.095,.012,.003),foil)
print_obj=underprint.build("Thin stage-stencil in the listening pit",paper,staging)

cabinets=[]
for i,x in enumerate((-.688,0,.688)):
    foot=onstage("Speaker base stays with the common platform",(x,.862,.057))
    w=.578 if i==1 else .441
    h=.812 if i==1 else .698
    # Thin cutaway edge and beveled cabinet silhouette work from front and back.
    frame=MeshParts()
    body=[(-w*.5,.071),(-w*.51,h-.091),(-w*.42,h),(.41*w,h),(.51*w,h-.071),
          (.50*w,.068),(.38*w,.012),(-.39*w,.012)]
    frame.xz(body,-.204,.408,graph,night)
    frame.box((0,0,.052),(w*.94,.409,.032),foil)
    for side in (-1,1):
        y=side*.209
        frame.xz([(-w*.45,.078),(-w*.45,h-.105),(-w*.36,h-.027),
                 (w*.35,h-.027),(w*.45,h-.084),(w*.43,.071)],
                 y-.005,.010,night,deep_g)
        frame.rect(-.105,.105,h-.065,h-.045,y+side*.007-.004,.008,acid if i==1 else fuchsia)
        for j in range(3):
            x0=-.096+j*.066
            frame.rect(x0,x0+.039,.078,.095,y+side*.007-.004,.008,foil)
    lamp=frame.build("Speaker cabinet with chrome and lime bezel",paper,foot)
    cones=[]
    for j,z in enumerate((.294,.572 if i==1 else .533)):
        rad=(.212 if i==1 else .154) if j==0 else (.136 if i==1 else .107)
        for side in (-1,1):
            mount=onstage("Fixed cone frame",(0,side*.231,z),foot)
            lip=MeshParts()
            disc_xz(lip,0,0,-.013,rad,.025,foil,deep_g,48)
            disc_xz(lip,0,0,-.018,rad*.86,.036,deep_g,graph,44)
            rim=lip.build("Machined loudspeaker rim",paper,mount)
            coil=onstage("Loudspeaker piston",(0,.010*side,0),mount)
            cone=MeshParts()
            for a in range(18):
                t=TAU*a/18
                n=TAU*(a+1)/18-.001
                def rx(r,b,depth):return (rad*r*math.cos(b),depth*side,rad*r*math.sin(b))
                quad=[rx(.791,t,.015),rx(.791,n,.015),rx(.28,n,.052),rx(.28,t,.052)]
                xpaper(cone,quad,(floor_h,deep_g,graph)[(a+i+j)%3],deep_g,.012)
            disc_xz(cone,0,0,.050*side-.013,rad*.295,.028,acid if j else floor_g,acid,32)
            marker=cone.build("Visible corrugated paper speaker diaphragm",paper,coil)
            glow=MeshParts()
            disc_xz(glow,0,0,.066*side-.004,rad*.219,.009,
                    (pink_e,acid_e,blue_e)[i],foil,30)
            lens=glow.build("Pulse on the cone dust cap",paper,coil)
            cones.append((mount,rim,coil,marker,lens,side,rad,j))
    cabinets.append((foot,lamp,cones,i))

# One row of articulated reflectors over the studio, in three colors.
shutter=[]
for i in range(9):
    x=(i-4)*.219
    cap=onstage("Paper reflector hinge beneath the hood",(x,.614,.861+(4-abs(i-4))*.035))
    p=MeshParts()
    p.box((0,0,-.085),(.186,.078,.172),graph)
    p.rect(-.077,.077,-.148,-.024,-.045,.014,(fuchsia,foil,acid)[i%3],deep_g)
    p.rect(-.070,.070,-.140,-.035,-.055,.007,(pink_e,dust_e,acid_e)[i%3])
    p.rect(-.071,.072,-.141,-.023,.038,.008,(pink_e,dust_e,acid_e)[i%3])
    shutter.append((cap,p.build("Broad stage reflector changes angle",paper,cap),i))

floor_tiles=[]
for j in (0,1,2,8,9,10,11):
    a=RADIANS(-154+j*12.4)
    ctr=polar(1.012,a,.026)
    pivot=onstage("Bass-shaker pavement hinge",ctr)
    p=MeshParts()
    # Centered, deep tiles from one radial pavement band.
    pts=[(.167,-.094),(.172,.094),(-.257,.074),(-.260,-.075)]
    card_xy(p,pts,0,.023,(graph,floor_g,night)[j%3],deep_g)
    p.box((.168,0,.022),(.019,.166,.016),(pink_e,acid_e,blue_e)[(j//4)%3])
    p.box((-.222,0,.024),(.015,.129,.006),foil)
    floor_tiles.append((pivot,p.build("Hinged bass-shaker paving leaf",paper,pivot),j,a))

# Foil strokes travel on the kick while offbeats occupy the arch, above them.
travels=[]
for i in range(2):
    p=MeshParts()
    for j in range(24):
        a=RADIANS(-158+j*12.88)
        if 1.05<a<1.90:continue
        b=a+RADIANS(12.1 if j%5!=0 else 8.0)
        polar_mesh(p,.984,1.066 if i==0 else 1.041,a,b,.015+.008*i,.004,acid_e if i==0 else pink_e)
    travels.append(p.build("Sound pressure foil expands along the disc",paper,staging))

kick_time, reply_time = cue_times(CONFIG)
hero=(9,17,25)
def kick(t,idx):
    d=t-kick_time[idx]
    return eased((d+.019)/.056)*(1-eased((d-.053)/.277))

def accents(t,events):
    return max((eased((t-x+.017)/.046)*(1-eased((t-x-.024)/.126)) for x in events),default=0)

def draw_room(t,q,f):
    b=max(0,min(31,round(q)))
    pump=kick(t,b)
    burst=accents(t,[kick_time[i] for i in hero])
    off=accents(t,reply_time)
    on=phase_open(q,2.09,.66,32.9,.61)
    stage_start=[.36,1.03,1.55,2.12]
    for root,obj,i in stage_sections:
        amount=phase_open(q,stage_start[i],.45,33.01+i*.086,.53)
        scaling(root,[obj],amount,f)
    mark=phase_open(q,7.15,.74,33.24,.59)
    set_hidden(print_obj,mark>.009,f)
    key_scale(print_obj,(.019+.981*mark,.019+.981*mark,1),f)
    for root,obj,i in portal:
        start=(1.48,3.35,.82)[i]
        k=phase_open(q,start,.64,32.04+i*.11,.61)
        scaling(root,[obj],k,f)
    for root,cab,cones,i in cabinets:
        form=phase_open(q,(2.44,2.92,1.15)[i],.67,32.0+i*.24,.55)
        parent_scale=.016+.984*eased(form)
        driver=kick(t,max(0,min(31,b))) if i==1 else accents(t,[(kick_time[b]+(-.018 if i==0 else .024))])
        key_scale(root,(parent_scale,parent_scale,parent_scale*(1+.056*driver+.035*burst)),f)
        key_location(root,((i-1)*.688,.862,.057+.025*form*driver),f)
        for item in (cab,):set_hidden(item,form>.006,f)
        for mount,rim,coil,diaphragm,lens,side,rad,h in cones:
            blow=(.107 if h==0 and i==1 else .088 if h==0 else .056)*max(pump,.52*off)
            key_location(coil,(0,side*(.010+blow*form),0),f)
            key_scale(coil,(1+.095*driver,.88+driver*.39,1+.095*driver),f)
            for mesh in (rim,diaphragm):set_hidden(mesh,form>.006,f)
            set_hidden(lens,form>.5 and (driver+.44*off)>.21,f)
    for pivot,obj,i in shutter:
        age=phase_open(q,3.42+.115*i,.34,31.83-.019*i,.45)
        select=(.04+.026*(i if b%2==0 else 8-i))
        flutter=accents(t,[(reply_time[b]-select+.096),(kick_time[b]+.132+.017*i)])
        arch=age*(.08+.91*flutter+.23*burst)
        key_rotation(pivot,(1.18*(1-age)-arch,.11*arch*math.sin(i*1.9),0),f)
        scale=.009+.991*eased(age)
        key_scale(pivot,(scale,scale,scale),f)
        set_hidden(obj,age>.008,f)
    for root,obj,i,az in floor_tiles:
        f0=phase_open(q,4.26+i*.28,.51,32.4+i*.040,.52)
        delay=(.009*i if b%2==0 else .009*(11-i))
        d=t-kick_time[b]-delay
        wave=eased((d+.018)/.057)*(1-eased((d-.025)/.26))
        tilt=(1-f0)*.42+.36*f0*wave+.26*burst*f0
        slim=.008+.992*eased(f0)
        fulcrum=max(.026+.045*wave*f0+.034*burst*f0,.018+.261*slim*math.sin(tilt))
        x,y,_=polar(1.012,az,0)
        key_location(root,(x,y,fulcrum),f)
        key_rotation(root,(0,-tilt,az),f)
        key_scale(root,(slim,slim,.30+.70*slim),f)
        set_hidden(obj,f0>.008,f)
    for i,obj in enumerate(travels):
        d=t-kick_time[b]-i*.098
        strength=eased((d+.024)/.054)*(1-eased((d-.21)/.209))
        r=.60+.613*eased(d/.405)
        key_scale(obj,(r,r,1),f)
        set_hidden(obj,q>=6.2 and q<31.94 and strength>.14,f)
    return pump,off,burst


# A shared, curved floor assembly under the cabinets. The outer rim stays clear
# for the stylus, and the orange center label remains visible.
hinge_ink=material("Oxblood ink in footlight hinges","643049",.63,paper_bump=True)
tough_gold=material("Screenprinted brass for the front edge","BD8341",.48,.22,paper_bump=True)
slat_top=(graph,deep_g,floor_g)
slat_foil=(dust_e,pink_e,blue_e)
rails=MeshParts()
for j in range(34):
    a=RADIANS(-176+j*5.07)
    b=a+RADIANS(4.98)
    polar_mesh(rails,1.314,1.350,a,b,.013,.011,deep_g,graph)
    polar_mesh(rails,1.325,1.333,a,b,.0245,.003,tough_gold)
    polar_mesh(rails,1.714,1.739,a,b,.013,.012,graph,deep_g)
    polar_mesh(rails,1.719,1.728,a,b,.0255,.004,foil)
    if j%4==0:
        polar_mesh(rails,1.687,1.702,a,b,.014,.005,hinge_ink)
rails_ob=rails.build("Sculpted floor | paired arc rails",paper,staging)

joints=[]
def mount_floor_hinge(a,r,width,depth):
    origin=onstage("Floor spring | mounting plate",polar(r,a,.013))
    origin.rotation_euler.z=a
    p=MeshParts()
    card_xy(p,[(-.131,-.036),(-.049,-.058),(.018,-.052),(.038,-.029),
               (.038,.029),(.018,.052),(-.049,.058),(-.131,.036)],
            0,.012,deep_g,graph)
    card_xy(p,[(-.118,-.023),(-.056,-.034),(-.034,-.017),
               (-.034,.016),(-.056,.034),(-.118,.023)],
            .0105,.0065,hinge_ink,graph)
    disc_xz(p,0,depth,-width,depth*.59,2*width,tough_gold,graph,20)
    hinge=p.build("Sculpted floor | rolled hinge",paper,origin)
    joints.append(hinge)


slats=[]
for i in range(13):
    a=RADIANS(-154.5+i*10.9)
    mode=(0,0,0,1,1,1,1,1,2,2,2,2,2)[i]
    root=onstage("Floor spring | radial fold",polar(1.432,a,.032))
    length=(.237,.263,.250)[mode]
    width=(.093,.105,.086)[mode]
    mount_floor_hinge(a,1.432,width*.77,.019)
    panel=MeshParts()
    if mode==0:
        outline=[(0,-width),(.78*length,-width), (length,-width*.63),
                 (length,width*.63),(.78*length,width),(0,width)]
    elif mode==1:
        outline=[(0,-width*.92),(.68*length,-width), (length,-width*.69),
                 (.85*length,width*.89),(.31*length,width),(0,width*.79)]
    else:
        outline=[(0,-width),(.53*length,-width),(length,-width*.39),
                 (length,width*.45),(.60*length,width),(0,width)]
    card_xy(panel,outline,0,.017,slat_top[mode],deep_g)
    card_xy(panel,[(.032,-width*.67),(.045,width*.67),(.065,width*.66),(.049,-width*.67)],
            .0154,.0053,tough_gold)
    card_xy(panel,[(length*.52,-width*.72),(length*.71,-width*.53),
                   (length*.71,width*.51),(length*.52,width*.72)],
            .0154,.0077,slat_foil[mode],hinge_ink)
    card_xy(panel,[(length*.77,-width*.34),(length*.84,-width*.28),
                   (length*.83,width*.26),(length*.76,width*.33)],
            .0154,.0069,(foil,acid,foil)[mode])
    # When the leaf snaps up, the audience sees a flash of the underside ink.
    card_xy(panel,[(.069,-width*.62),(length*.70,-width*.51),
                   (length*.79,-width*.21),(length*.72,width*.48),(.069,width*.62)],
            -.0041,.0061,(hinge_ink,fuchsia,floor_h)[mode],deep_g)
    card_xy(panel,[(length*.63,-width*.43),(length*.75,-width*.30),
                   (length*.72,width*.31),(length*.61,width*.42)],
            -.0074,.0059,slat_foil[mode],hinge_ink)
    slats.append((root,panel.build("Sculpted floor | hinged vent fin",paper,root),a,i))

pedals=[]
for side,deg in enumerate((-166.4,-13.8)):
    a=RADIANS(deg)
    root=onstage("Floor spring | end pad crease",polar(1.402,a,.036))
    mount_floor_hinge(a,1.402,.094,.023)
    pad=MeshParts()
    card_xy(pad,[(0,-.124),(.206,-.121),(.288,-.076),(.304,.037),
                 (.244,.118),(.053,.136),(0,.086)],
            0,.029,hinge_ink,deep_g)
    card_xy(pad,[(.034,-.106),(.201,-.099),(.259,-.060),(.275,.026),
                 (.219,.092),(.053,.104)],
            .027,.011,floor_g if side else graph,deep_g)
    for j in range(3):
        x=.07+j*.044
        card_xy(pad,[(x,-.081),(x+.017,-.081),(x+.040,.070),(x+.026,.079)],
                .036,.0065,acid_e if side else dust_e,foil)
    pedals.append((root,pad.build("Sculpted floor | bass pressure pad",paper,root),a,side))

# Thin printed strokes sit in the groove around the label. A separate bright
# pass chases the treble across the same staves.
staves=MeshParts()
tick_lights=[]
for i in range(21):
    a=RADIANS(-169+16.1*i)
    b=a+RADIANS(9.5 if i%4==0 else 5.6 if i%2==0 else 3.7)
    r=.576+(.025 if i%3==2 else 0)
    polar_mesh(staves,r,r+.047,a,b,.0157,.0038,foil if i%5==0 else floor_h,deep_g)
    polar_mesh(staves,.655,.672,a+.012,b+.009,.0157,.0038,hinge_ink)
    tick=MeshParts()
    polar_mesh(tick,r+.003,r+.043,a+.004,b-.004,.0204,.004,
               (blue_e,blue_e,pink_e,dust_e,acid_e)[(i//4)%5])
    tick_lights.append(tick.build("Groove print | chased ink tick",paper,staging))
staves_ob=staves.build("Groove print | staves around center label",paper,staging)


def spring_strike(t,passage,rise,hold,release):
    return eased((t-passage+.022)/rise)*(1-eased((t-passage-hold)/release))


def animate_floor_score(t,q,f):
    beat=max(0,min(31,round(q)))
    impact=kick_time[beat]
    answer=reply_time[beat]
    stage_ready=phase_open(q,5.18,.63,31.70,.49)
    set_hidden(rails_ob,stage_ready>.17,f)
    key_scale(rails_ob,(1,1,.38+.62*stage_ready),f)
    for hinge in joints:set_hidden(hinge,stage_ready>.19,f)
    set_hidden(staves_ob,stage_ready>.17,f)
    key_scale(staves_ob,(1,1,.48+.52*stage_ready),f)
    for root,obj,a,i in slats:
        age=phase_open(q,5.26+.083*i,.47,31.44+.018*(12-i),.43)
        order=i if beat%2==0 else 12-i
        main=spring_strike(t,impact+.008*order,.063,.038,.238)
        severe=spring_strike(t,impact+.005*order,.061,.024,.168) if beat in hero else 0
        roll=spring_strike(t,answer+.018*order,.055,.028,.13)
        head=.17+.04*math.sin(1.4*i)
        tip=min(1.28,head+.69*main+.41*severe+.70*roll)
        key_rotation(root,(0,-age*tip,a),f)
        key_scale(root,(.037+.963*age,.21+.79*age,.22+.78*age),f)
        set_hidden(obj,stage_ready>.18 and age>.035,f)
    for root,obj,a,side in pedals:
        age=phase_open(q,6.12+side*.40,.46,31.26+side*.20,.37)
        drive=spring_strike(t,impact+side*.034,.061,.042,.201)
        rebound=spring_strike(t,impact+.194+side*.039,.054,.017,.117)
        angle=age*(.095+.80*drive+.31*rebound)
        key_rotation(root,(0,-angle,a),f)
        key_scale(root,(.033+.967*age,.18+.82*age,.42+.58*age),f)
        set_hidden(obj,stage_ready>.18 and age>.035,f)
    for i,obj in enumerate(tick_lights):
        order=(i if beat%2==0 else 20-i)
        d=t-answer-.012*order
        lightfall=eased((d+.025)/.059)*(1-eased((d-.010)/.078))
        set_hidden(obj,stage_ready>.85 and lightfall>.20,f)


# Three stations and the tape cases share the speaker room's paper floor.
# The controls open once the floor beneath their creases has passed the needle.
console_blue=material("Control room | petrol tool enamel","34505D",.48,paper_bump=True)
tape_red=material("Control room | oxblood edge paper","863950",.56,paper_bump=True)
tape_coat=material("Control room | brown oxide tape","60392D",.47,.14)
signal_face=material("Control room | blue meter glass","2C484F",.37)
signal_gold=material("Control room | warm cream meter ink","F5B761",.46,emit=.77)
signal_green=material("Control room | bright olive meter ink","BCDC5F",.45,emit=.69)
signal_blue=material("Control room | blue lamp ink","68C7D3",.43,emit=.56)

def trim_on_slope(p,x,y,w,d,z,ink):
    p.prism([(x-w,y-d,z(y-d)-.006),(x+w,y-d,z(y-d)-.006),
             (x+w,y+d,z(y+d)-.006),(x-w,y+d,z(y+d)-.006)],(0,0,1),.010,ink,graph)


def console_top(y):
    return .114+.238*(y+.203)


desk=onstage("Mix desk accordion crease",(0,-.988,.014))
console=MeshParts()
outline=[(-.203,0),(.196,0),(.196,console_top(.196)),(-.203,console_top(-.203))]
console.prism([(-.437,y,z) for y,z in outline],(1,0,0),.874,console_blue,deep_g)
for side in (-1,1):
    cheek=[(-.211,.003),(.202,.006),(.202,.105),(.142,.195),(-.203,.131)]
    console.prism([(side*.437-.008,y,z) for y,z in cheek],(1,0,0),.016,tape_red,foil)
    trim_on_slope(console,.412*side,-.008,.006,.184,lambda y:console_top(y)+.002,foil)
console.rect(-.389,.389,.051,.094,-.2054,.005,deep_g,graph)
for i in range(10):
    x=-.331+i*.073
    console.rect(x-.018,x+.018,.062,.079,-.2081,.0047,foil if i in (0,9) else floor_h)
faders=[]
for i in range(6):
    x=(i-2.5)*.124
    trim_on_slope(console,x,-.048,.012,.122,lambda y:console_top(y)+.004,deep_g)
    for k in range(8):
        y=-.152+.025*k
        trim_on_slope(console,x+.028,y,.010 if k%3==0 else .007,.0022,
                      lambda v:console_top(v)+.004,foil)
    little_cylinder(console,x,.094,console_top(.094)+.001,.024,.029,
                    (tape_red,foil,olive)[i%3],deep_g,16)
    tab=onstage("Fader riding the console track",parent=desk)
    hand=MeshParts()
    card_xy(hand,[(-.040,-.015),(.038,-.015),(.043,.010),(-.037,.022)],
            0,.019,(cream,acid,terra)[i%3],deep_g)
    card_xy(hand,[(-.026,-.003),(.027,-.006),(.028,.001),(-.026,.005)],.018,.003,deep_g)
    faders.append((tab,hand.build("Mix console | sliding fader cap",paper,tab),x))
desk_ob=console.build("Mix console | sloped six-channel cabinet",paper,desk)

meters=[]
for i in range(2):
    hinge=onstage("VU paper hinge",((i-.5)*.406,.151,.211),desk)
    monitor=MeshParts()
    monitor.xz([(-.186,0),(.186,0),(.179,.146),(.147,.174),(-.166,.174),(-.184,.151)],
               -.021,.049,deep_g,console_blue)
    monitor.rect(-.156,.153,.024,.143,-.026,.008,signal_face,graph)
    monitor.rect(-.155,.151,.150,.159,-.026,.008,foil)
    monitor.rect(-.163,.162,.087,.115,.028,.004,console_blue)
    bulbs=[]
    for j in range(6):
        tint=signal_green if j<4 else signal_gold
        for k in range(3):
            x=-.126+j*.050
            z=.038+k*.028
            monitor.rect(x-.016,x+.016,z,z+.013,-.028,.004,floor_g)
            cell=MeshParts()
            cell.rect(x-.013,x+.013,z+.002,z+.012,-.032,.005,tint)
            bulbs.append((cell.build("Mix console | meter lamp",paper,hinge),j,k))
    meters.append((hinge,monitor.build("Mix console | hinged stereo level screen",paper,hinge),bulbs))


tape=onstage("Tape case accordion crease",(-1.263,.467,.014))
shell=MeshParts()
shell.xz([(-.202,0),(.194,0),(.203,.383),(.164,.453),(-.165,.453),(-.204,.410)],
         -.113,.235,console_blue,deep_g)
for side in (-1,1):
    x=.202*side
    shell.prism([(x-.011,y,z) for y,z in ((-.122,.0031),(.123,.0031),(.127,.367),(.072,.449),(-.104,.419))],
                (1,0,0),.021,tape_red,foil)
shell.rect(-.178,.173,.138,.427,-.127,.017,deep_g,graph)
shell.rect(-.178,.172,.108,.136,-.130,.018,foil)
shell.rect(-.179,.175,.036,.099,-.128,.017,graph)
shell.rect(-.169,.169,.105,.112,.123,.008,cream)
for i in range(5):
    shell.rect(-.138+i*.048,-.106+i*.048,.401,.409,-.131,.011,foil)
    shell.rect(-.140+i*.060,-.112+i*.060,.053,.075,-.133,.012,cream if i<3 else tape_red)
for x in (-.132,0,.132):
    disc_xz(shell,x,.180,-.152,.018,.027,machined,graph,18)
shell.xz([(-.136,.192),(-.104,.219),(.100,.217),(.133,.192),(.120,.173),(-.129,.174)],
         -.146,.006,tape_coat,deep_g)
shell.rect(-.159,.160,.025,.038,.121,.008,foil)
tape_ob=shell.build("Tape machine | warm edged upright case",paper,tape)
spools=[]
for i,x in enumerate((-.101,.099)):
    fixture=onstage("Reel spindle",(x,-.149,.309),tape)
    fixture.rotation_euler.x=math.pi/2
    motor=onstage("Reel motor",parent=fixture)
    reel=MeshParts()
    little_cylinder(reel,0,0,-.002,(.067,.052)[i],.019,tape_coat,deep_g,36)
    little_cylinder(reel,0,0,.016,.026,.015,foil,graph,24)
    outer=(.089,.084)[i]
    for j in range(40):
        a=j*TAU/40+.0003
        b=(j+1)*TAU/40-.0003
        polar_mesh(reel,outer-.014,outer,a,b,.028,.011,machined,foil)
    for j in range(3):
        angle=j*TAU/3+.29
        polar_mesh(reel,.019,outer-.006,angle-.158,angle+.158,.024,.014,foil,graph)
        polar_mesh(reel,.049,outer-.017,angle-.076,angle+.077,.039,.004,
                   tape_red if i==0 else console_blue)
    spools.append((motor,reel.build("Tape machine | revolving three-spoke reel",paper,motor)))
record=MeshParts()
disc_xz(record,.148,.072,-.139,.014,.009,pink_e,graph,18)
record_ob=record.build("Tape machine | record lamp",paper,tape)

tower=onstage("Monitor light folded base",(1.372,.529,.014))
foot=MeshParts()
print_foot=[(-.158,-.143),(.167,-.125),(.173,.117),(.139,.178),(-.148,.155),(-.175,.073)]
card_xy(foot,print_foot,0,.025,tape_red,deep_g)
card_xy(foot,[(-.121,-.097),(.129,-.088),(.130,.106),(-.123,.106)],
        .023,.017,console_blue,foil)
for i in range(3):
    card_xy(foot,[(-.128,-.106+i*.019),(-.055,-.113+i*.019),
                  (-.056,-.103+i*.019),(-.128,-.095+i*.019)],.039,.004,foil)
frame=onstage("Scored light-tower riser",(0,0,.034),tower)
post=MeshParts()
for x in (-.119,.109):
    post.xz([(x-.022,0),(x+.021,0),(x+.016,.381),(x-.007,.428),(x-.032,.407)],
            -.049,.108,graph,foil)
post.rect(-.124,.135,.090,.120,-.036,.071,console_blue,deep_g)
post.rect(-.125,.137,.353,.393,-.041,.079,console_blue,foil)
post.xz([(-.130,.111),(-.107,.105),(.123,.356),(.099,.367)],-.035,.043,graph,foil)
light_base=foot.build("Monitor light | floor socket",paper,tower)
light_riser=post.build("Monitor light | cantilevered paper frame",paper,frame)
heads_lamp=[]
for i,z in enumerate((.235,.390)):
    glider=onstage("Monitor lamp angle hinge",(0,-.045,z),frame)
    hood=MeshParts()
    hood.xz([(-.098,-.040),(.102,-.038),(.126,.061),(.109,.105),(-.108,.104),(-.124,.059)],
            -.062,.128,console_blue,graph)
    hood.rect(-.099,.100,-.015,.069,-.069,.010,deep_g,foil)
    for j in range(4):
        x=-.069+j*.046
        hood.rect(x-.012,x+.011,-.007,.060,-.070,.004,foil)
    heads_lamp.append((glider,hood.build("Monitor light | tilting slatted lamp hood",paper,glider)))
    lit=MeshParts()
    lit.rect(-.082,.081,.006,.045,-.075,.009,signal_blue if i else signal_gold,deep_g)
    heads_lamp[-1]+= (lit.build("Monitor light | warm lens behind the grille",paper,glider),)

crates=onstage("Rear flight cases folded seam",(-.087,1.405,.014))
cases=MeshParts()
cases.box((-.250,0,.058),(.280,.274,.116),console_blue)
cases.box((.080,.021,.090),(.336,.239,.180),tape_red)
for x,z,w in ((-.250,.058,.280),(.08,.090,.336)):
    cases.rect(x-w*.40,x+w*.40,z-.032,z+.038,.135,.008,foil,deep_g)
    cases.rect(x-w*.34,x+w*.34,z-.025,z+.031,.143,.005,deep_g)
    cases.rect(x-.043,x+.047,z+.005,z+.036,.148,.005,ink)
cases_ob=cases.build("Tape crates | stacked paper flight cases",paper,crates)
lid=onstage("Flight case lid hinge",(.078,.141,.182),crates)
flap=MeshParts()
card_xy(flap,[(-.168,-.257),(.168,-.257),(.170,.006),(-.170,.006)],0,.018,graph,foil)
for x in (-.109,.111):card_xy(flap,[(x-.018,-.250),(x+.016,-.250),(x+.016,-.006),(x-.018,-.006)],
                            .017,.005,tape_red)
lid_ob=flap.build("Tape crates | sprung paper lid",paper,lid)

# The copper and blue patch lines run flat in the seams of the sound floor.
wiring=MeshParts()
for side in (-1,1):
    chain=[(.418,-1.015),(.584,-1.006),(.784,-.855),(.985,-.647),
           (1.171,-.403),(1.238,-.168),(1.218,.051),(1.236,.268),(1.267,.380 if side<0 else .397)]
    for j in range(2):
        for a,b in zip(chain,chain[1:]):
            v=Vector((a[0]*side+j*.027,a[1]))
            w=Vector((b[0]*side+j*.027,b[1]))
            delta=(w-v).normalized()
            n=Vector((-delta.y,delta.x))*(.010 if j==0 else .006)
            card_xy(wiring,[tuple(v-n),tuple(w-n),tuple(w+n),tuple(v+n)],
                    .0138+j*.0018,.004,tape_red if j==0 else foil,deep_g)
    for x,y in chain[1:-1:2]:
        wiring.box((x*side,y,.018),(.057,.021,.010),deep_g)
wiring_ob=wiring.build("Floor wiring | fixed patch runs between stations",paper,staging)


def animate_studio(t,q,f,pump,off):
    beat=max(0,min(31,round(q)))
    hit=kick_time[beat]
    reply=reply_time[beat]
    response = meter_levels(t, kick_time, reply_time)
    mix=phase_open(q,5.56,.62,31.41,.49)
    screen=phase_open(q,6.11,.54,30.86,.48)
    scaling(desk,[desk_ob],mix,f)
    for i,(tab,ob,x) in enumerate(faders):
        main=spring_strike(t,hit+.012*i,.059,.045,.233)
        answer=spring_strike(t,reply+.018*(5-i),.055,.028,.151)
        motion=main*(1 if i%2==beat%2 else .41)-.51*answer
        y=-.113+.021*i+.072*motion
        key_location(tab,(x,y,console_top(y)+.011),f)
        key_rotation(tab,(.20,0,0),f)
        set_hidden(ob,mix>.045,f)
    for i,(hinge,monitor,bulbs) in enumerate(meters):
        key_rotation(hinge,(1.19*(1-screen)+screen*(.048+.105*off),0,0),f)
        set_hidden(monitor,screen>.029,f)
        for cell,j,k in bulbs:
            glow=.77*response[i]+.28*pump+.16*off-.045*k*j/5
            set_hidden(cell,screen>.24 and glow>.26+.102*j+.12*k,f)

    tape_raise=phase_open(q,3.22,.59,31.34,.45)
    tape_run=phase_open(q,3.51,.46,31.04,.41)
    scaling(tape,[tape_ob],tape_raise,f)
    jumps=sum(eased((t-mark+.014)/.222) for mark in kick_time)
    rotations=(t*.64+.074*jumps)*TAU
    for i,(motor,reel) in enumerate(spools):
        key_rotation(motor,(0,0,rotations*(1 if i==0 else 1.29)),f)
        key_scale(motor,(.75+.25*tape_run,.75+.25*tape_run,.10+.90*tape_run),f)
        set_hidden(reel,tape_run>.06,f)
    set_hidden(record_ob,tape_run>.45 and .69*pump+.46*off>.26,f)

    mast=phase_open(q,7.51,.54,31.14,.47)
    scale=phase_open(q,7.64,.57,30.64,.51)
    scaling(tower,[light_base],mast,f)
    scaling(frame,[light_riser],scale,f)
    for i,(pivot,shade,lens) in enumerate(heads_lamp):
        blink=spring_strike(t,reply+.027+i*.045,.056,.037,.155)
        key_rotation(pivot,(-.16-.30*blink,.18*(i-.5),
                            -.38+.52*blink if i else -.28-.46*blink),f)
        set_hidden(shade,scale>.07,f)
        set_hidden(lens,scale>.50 and (blink+.24*pump)>.19,f)

    cases=phase_open(q,5.87,.64,31.32,.48)
    lid_gate=phase_open(q,6.30,.52,30.73,.51)
    set_hidden(lid_ob,cases>.02,f)
    scaling(crates,[cases_ob],cases,f)
    key_rotation(lid,(-.88*lid_gate-.32*lid_gate*off,0,0),f)
    harness=phase_open(q,7.53,.36,31.17,.43)
    set_hidden(wiring_ob,harness>.09,f)
    key_scale(wiring_ob,(1,1,.28+.72*harness),f)


ochre_note=material("Golden ochre crease-print paper","F2AB33",.48,paper_bump=True)
gold_back=material("Burnt orange on the reverse of the gold note","A74A24",.59,paper_bump=True)
rose_note=material("Punch pink screen ink","F14376",.52,paper_bump=True,emit=.11)
rose_back=material("Dark berry paper fold","9D3155",.57,paper_bump=True)
blue_note=material("Pool blue screen ink","2BBED2",.50,paper_bump=True,emit=.09)
blue_back=material("Petrol blue paper fold","246C8D",.55,paper_bump=True)
lime_note=material("Acid green screen ink","C5DF42",.47,paper_bump=True)
lime_back=material("Olive tint on the cut fold","729932",.58,paper_bump=True)
note_edge=material("Mulberry core across the cut edge","6F4D54",.62,paper_bump=True)

# Two planar faces share the scored diagonal. The dyed paper edge has
# thickness, and the crease is part of the closed silhouette.
def scored_stock(p,points,a,b,tint,shade,depth=.052,bend=.40):
    ring=[Vector((x,0,z)) for x,z in points]
    count=len(ring)
    chord=(ring[b]-ring[a]).normalized()
    off=len(p.verts)
    for v in ring:
        offset=abs(chord.cross(v-ring[a]).y)*bend
        p.verts.append((v.x,-depth*.5-offset,v.z))
    p.verts.extend((v.x,depth*.5,v.z) for v in ring)
    order=list(range(count))
    lookup={tuple(v):i for i,v in enumerate(ring)}
    facets=[(order[a:b+1],tint),(order[b:]+order[:a+1],shade)]
    for ids,ink in facets:
        polygon=[ring[i] for i in ids]
        for tris in tessellate_polygon([polygon]):
            face=[ids[v] if isinstance(v,int) else lookup[tuple(v)] for v in tris]
            v,w,u=[ring[i] for i in face]
            if (w-v).cross(u-v).y>0:
                face.reverse()
            p.face(tuple(off+i for i in face),ink)
            p.face(tuple(off+count+i for i in reversed(face)),tint)
    normal=sum((v.cross(w) for v,w in zip(ring,ring[1:]+ring[:1])),Vector())
    if normal.y<0:
        order.reverse()
    for i,j in zip(order,order[1:]+order[:1]):
        p.face((off+i,off+j,off+count+j,off+count+i),note_edge)


def cut_head(p,tint,shade,scale=1):
    # An italic lozenge with a deliberately clipped corner and an off-axis crease.
    points=[(-.207,-.033),(-.182,-.077),(-.119,-.108),(-.013,-.109),
            (.083,-.079),(.157,-.028),(.207,.035),(.184,.080),(.119,.106),
            (.016,.097),(-.089,.070),(-.181,.020)]
    scored_stock(p,[(x*scale,z*scale) for x,z in points],2,7,tint,shade,.061,.39)


def single_note(name,ink,shade,sz,arch):
    root=piece(name)
    head=piece(name+" / diagonal scored head",(-.126,0,.108),root)
    h=MeshParts()
    cut_head(h,ink,shade)
    head_mesh=h.build(name+" cut and letterpressed notehead",paper,head)
    stem=piece(name+" / spring loaded stem",(.046,0,.147),root)
    b=MeshParts()
    scored_stock(b,[(-.055,-.034),(.035,-.016),(.084,.205),(.182,.510),
                    (.123,.518),(.072,.438),(-.013,.153)],0,3,ink,shade,.044,.27)
    stem_mesh=b.build(name+" pulled italic stem",paper,stem)
    flag=piece(name+" / folded brushstroke",(.133,0,.475),stem)
    ribbon=MeshParts()
    if arch:
        outline=[(-.052,-.008),(.045,.027),(.132,-.026),(.230,-.069),(.323,-.137),
                 (.354,-.228),(.339,-.318),(.265,-.418),(.283,-.299),(.264,-.246),
                 (.217,-.242),(.234,-.205),(.169,-.167),(.088,-.148),(-.011,-.101)]
    else:
        outline=[(-.051,-.029),(.036,.029),(.140,.009),(.250,-.045),(.305,-.111),
                 (.336,-.202),(.294,-.310),(.233,-.372),(.247,-.260),(.238,-.181),
                 (.170,-.141),(.115,-.143),(.129,-.169),(.028,-.116),(-.025,-.083)]
    scored_stock(ribbon,outline,3,8,ink,shade,.049,.41)
    flag_mesh=ribbon.build(name+" corner cut quaver flag",paper,flag)
    return dict(root=root,heads=[head],stems=[stem],flag=flag,join=None,
                meshes=[head_mesh,stem_mesh,flag_mesh],size=sz)


def beamed_notes(name,ink,shade,sz):
    root=piece(name)
    heads=[]; stems=[]; meshes=[]
    for k,(x,z) in enumerate(((-.289,.061),(.254,.166))):
        head=piece(name+" / creased note head",(x,0,z),root)
        h=MeshParts()
        cut_head(h,ink,shade,1 if k==0 else .91)
        heads.append(head)
        meshes.append(h.build(name+" paired notehead",paper,head))
        stem=piece(name+" / spring loaded stem",(x+.139,0,z+.026),root)
        s=MeshParts()
        scored_stock(s,[(-.039,-.019),(.041,-.021),(.121,.478),(.142,.549),
                        (.081,.551),(.037,.461)],0,3,ink,shade,.050,.30)
        stems.append(stem)
        meshes.append(s.build(name+" rising paired stems",paper,stem))
    join=piece(name+" / slashed beam fold",(-.057,0,.620),root)
    bar=MeshParts()
    scored_stock(bar,[(-.067,-.004),(.116,.014),(.333,.068),(.570,.140),(.622,.256),
                      (.417,.192),(.195,.128),(-.034,.088)],0,4,ink,shade,.064,.34)
    scored_stock(bar,[(.059,-.098),(.242,-.085),(.482,-.014),(.578,.073),(.426,.031),
                      (.269,-.002),(.094,-.032)],0,3,ink,shade,.040,.24)
    meshes.append(bar.build(name+" two diagonally cut beams",paper,join))
    return dict(root=root,heads=heads,stems=stems,flag=None,join=join,meshes=meshes,size=sz)


gold_motif=single_note("Main gold eighth note",ochre_note,gold_back,1.24,True)
echo_motif=single_note("Small blue answer note",blue_note,blue_back,.73,False)
double_motif=beamed_notes("Magenta beamed notes",rose_note,rose_back,1.19)
green_motif=single_note("Citron accent eighth note",lime_note,lime_back,.84,True)


def stage_note_source(q,x):
    theta=SITE_ANGLE-TAU*revolutions(q)
    y=.185
    return (x*math.cos(theta)-y*math.sin(theta),
            x*math.sin(theta)+y*math.cos(theta),.680)

# The dominant note lands on the measured bass onset. Responses use the
# measured treble time. The last phrase separates its three silhouettes in depth.
music_clips=[
 (gold_motif,kick_time[9],reply_time[9],1.56,.0,
   [(.15,.54,-.38,1.04),(.30,.22,-.67,1.28),(.52,-.27,-.64,1.53),
    (.80,-.88,-.24,1.60),(1.13,-1.20,.30,1.41),(1.56,-1.24,.65,1.13)]),
 (echo_motif,reply_time[9],kick_time[10],1.06,.21,
   [(.13,1.05,-.14,.92),(.31,1.28,.10,1.25),(.63,1.30,.34,1.46),
    (.91,.96,.53,1.34),(1.06,.80,.60,1.16)]),
 (double_motif,kick_time[17],reply_time[17],1.67,-.09,
   [(.16,-.66,-.37,.98),(.33,-.95,-.15,1.30),(.55,-.56,.20,1.62),
    (.83,.23,.39,1.58),(1.24,.93,.41,1.40),(1.67,1.20,.00,1.02)]),
 (echo_motif,reply_time[17],kick_time[18],1.11,.27,
   [(.13,.55,-.78,.86),(.31,1.05,-1.07,1.13),(.59,1.39,-1.00,1.10),
    (1.11,1.48,-.51,.86)]),
 (double_motif,kick_time[25],reply_time[25],2.04,.0,
   [(.14,-.23,-.29,1.05),(.31,.22,-.50,1.44),(.52,.60,-.30,1.72),
    (.89,.72,.20,1.75),(1.20,.43,.61,1.52),(1.62,-.15,.72,1.54),(2.04,-.66,.69,1.52)]),
 (gold_motif,reply_time[25],kick_time[26],1.23,-.27,
   [(.135,-.83,-.19,.85),(.31,-1.21,.03,1.13),(.59,-1.41,.37,1.35),
    (.94,-1.40,.74,1.33),(1.23,-1.0,.87,1.12)]),
 (green_motif,kick_time[26],reply_time[26],1.25,.33,
   [(.13,.90,-.71,.92),(.31,1.38,-.89,1.22),(.67,1.58,-.89,1.42),
    (1.02,1.42,-.60,1.31),(1.25,1.19,-.40,1.05)]),
]

scores=[]
for symbol,start,accent,duration,x,route in music_clips:
    px,py,pz=stage_note_source((start-LAND_AT)/BEAT,x)
    first_t,nx,ny,nz=route[0]
    rise=min(1.36,max(nz,route[1][3]+.065))
    scores.append((symbol,start,accent,duration,[(0,px,py,pz),
                    (.051,px+.22*(nx-px),py+.22*(ny-py),1.411),
                    (first_t,nx,ny,rise+.101),*route[1:]]))


# Small fragments of the same screenprint follow each main attack,
# traced behind the note on its own flight arc.
trailing_paper={}
for symbol,ink in ((gold_motif,ochre_note),(double_motif,rose_note)):
    strokes=[]
    for j in range(3):
        pivot=piece("Torn ink | trailing pivot")
        mark=MeshParts()
        width=(.044,.058,.034)[j]
        scored_stock(mark,[(-.207,.003),(.032,-width*.67),(.112,-width*.17),(.175,width*.30),
                           (.041,width)],0,3,ink,foil,.013,.31)
        strokes.append((pivot,mark.build(symbol["root"].name+" trailing ink cut",paper,pivot)))
    trailing_paper[symbol["root"].name]=strokes


def animate_notes(t,spin,f):
    for symbol in (gold_motif,echo_motif,double_motif,green_motif):
        root=symbol["root"]
        fragments=trailing_paper.get(root.name,())
        clip=next((v for v in scores if v[0] is symbol and v[1]-.018<=t<v[1]+v[3]),None)
        if clip is None:
            for ob in symbol["meshes"]:set_hidden(ob,False,f)
            for _,ob in fragments:set_hidden(ob,False,f)
            continue
        _,start,echo,duration,path=clip
        age=max(0,t-start)
        x,y,z=smoothpath(path,age)
        entry=eased((age+.003)/.119)
        tuck=1-eased((age-duration+.292)/.265)
        shown=entry*tuck
        high=eased((t-echo+.009)/.088)*(1-eased((t-echo-.064)/.269))
        sign=1 if symbol is double_motif or symbol is echo_motif else -1
        throw=math.sin(math.pi*min(age/.445,1))*math.exp(-1.9*age)
        recoil=math.sin(19*(t-echo))*math.exp(-6*max(t-echo,0)) if t>=echo else 0
        tilty=sign*(.056+.61*throw+.28*high-.17*eased(age/.85)+.15*recoil)
        face_az=.094+sign*(.40*throw-.224*high)+.089*math.sin(age*4.3)+.10*recoil
        key_location(root,(math.cos(spin)*x+math.sin(spin)*y,-math.sin(spin)*x+math.cos(spin)*y,z),f)
        key_rotation(root,(.052-.31*throw+.14*high,tilty,face_az-spin),f)
        overall=.893*symbol["size"]*(.010+.990*shown)
        squeeze=.09*high-.15*throw
        key_scale(root,(overall*(1+squeeze),overall,overall*(.27+.73*eased(shown/.92)-.63*squeeze)),f)
        for ob in symbol["meshes"]:set_hidden(ob,shown>.004,f)
        for j,(pivot,mesh) in enumerate(fragments):
            swish=eased((age-.257-.021*j)/.073)*(1-eased((age-.43-.026*j)/.15))
            l=max(.167,age-.102-.051*j)
            u,v,w=smoothpath(path,l)
            v-=.185+.034*j
            w=max(1.37,w-.051*j)+.104
            key_location(pivot,(math.cos(spin)*u+math.sin(spin)*v,-math.sin(spin)*u+math.cos(spin)*v,w),f)
            roll=math.atan2(z-w,x-u)
            key_rotation(pivot,(.10,-roll,.159-spin),f)
            key_scale(pivot,(.012+.90*swish*(1-.13*j),.61,.54+.40*swish),f)
            set_hidden(mesh,swish>.055,f)
        for j,hd in enumerate(symbol["heads"]):
            key_rotation(hd,(.12*high*sign,.17*(1-entry),.076*high),f)
        for j,stem in enumerate(symbol["stems"]):
            form=eased((age-.022-.026*j)/.122)*eased(tuck/.58)
            key_rotation(stem,(-.39*(1-form),.82*(1-form)*sign,0),f)
            key_scale(stem,(1,1,.031+.969*form),f)
        if symbol["flag"]:
            flag=symbol["flag"]
            form=eased((age-.052)/.118)*eased(tuck/.61)
            key_rotation(flag,(-1.41*(1-form)+.58*high+.20*recoil,.19*high,-.42*high),f)
            key_scale(flag,(.018+.982*form,1,.36+.64*form),f)
        if symbol["join"]:
            join=symbol["join"]
            form=eased((age-.086)/.128)*eased(tuck/.51)
            key_rotation(join,(1.27*(1-form)-.35*high+.12*recoil,0,.13*high),f)
            key_scale(join,(.032+.968*form,1,.31+.69*form),f)

bass_fins=[]
for dir in (-1,1):
    root=onstage("Synchronized paper resonator spring",(.738*dir,.900,.687))
    stack=MeshParts()
    for j in range(4):
        beam=onstage("Individual linked resonator lobe",(.028*dir*j,.086*(j-1.5),.054*j),root)
        skin=MeshParts()
        profile=[(-.034,0),(.102*dir,.122),(.201*dir,.272+.044*j),
                 (.176*dir,.374+.049*j),(.051*dir,.302+.044*j),(-.049*dir,.097)]
        skin.xz(profile,-.017,.034,fuchsia if dir==-1 else acid,foil)
        skin.xz([(dir*.006,.042),(dir*.130,.190+.018*j),(dir*.171,.325+.040*j),
                 (dir*.11,.273+.036*j),(dir*.048,.145)],-.020,.006,
                pink_e if dir==-1 else acid_e,foil)
        skin.xz([(dir*.015,.065),(dir*.129,.194+.020*j),(dir*.160,.315+.040*j),
                 (dir*.111,.271+.037*j),(dir*.055,.157)],.018,.005,
                pink_e if dir==-1 else acid_e,foil)
        bass_fins.append((beam,skin.build("Large beat-driven paper resonator flank",paper,beam),dir,j))


# Short theatrical streaks in stage coordinates. The choreography uses the
# same measured kick markers as the cabinet cones and lifted floor leaves.
fire_face=material("Spark | honey gold across the short trail","FFB842",.35,emit=3.8)
fire_core=material("Spark | warm white burst core","FFF1AD",.31,emit=5.4)
fire_ember=material("Spark | coral at the edge of the fan","FF6639",.45,emit=3.5)
fire_red=material("Spark | rose screenprint flare","F54C57",.43,emit=2.9)
fire_socket=material("Spark | burnt copper nozzle lip","B46C47",.41,.34,paper_bump=True)
fire_well=material("Spark | dark cutout in the floor","222132",.62,paper_bump=True)


def spark_prism(index):
    p=MeshParts()
    outline=[(-.48,-.32),(-.19,-.61),(.16,-.52),(.47,-.04),
             (.26,.38),(.02,.62),(-.22,.41)]
    tint,edge=((fire_core,fire_face),(fire_face,fire_ember),
              (fire_ember,fire_face),(fire_red,fire_ember))[index]
    p.xz(outline,-.5,1.,tint,edge)
    return p


def nozzle_at(side):
    at=(side*1.012,.186 if side<0 else .280,.0134)
    heel=onstage("Fountain nozzle anchored to paper floor",at)
    body=MeshParts()
    outline=[(-.094,-.054),(-.039,-.087),(.046,-.085),(.092,-.045),
             (.093,.046),(.048,.083),(-.044,.082),(-.094,.046)]
    card_xy(body,outline,0,.016,graph,deep_g)
    little_cylinder(body,0,0,.014,.059,.016,fire_socket,graph,24)
    little_cylinder(body,0,0,.027,.042,.005,fire_well)
    for i in range(4):
        x=-.030+i*.02
        card_xy(body,[(x-.004,-.019),(x+.005,-.018),(x+.006,.019),
                      (x-.003,.019)],.030,.005,deep_g)
    fitting=body.build("Fountain | floor-mounted perforated plate",paper,heel)
    glow=MeshParts()
    little_cylinder(glow,0,0,.037,.036,.011,fire_core,fire_face,16)
    hot=glow.build("Fountain | bright mouth on impact",paper,heel)
    bounce_data=bpy.data.lights.new("Amber reflection from floor spark","POINT")
    bounce_data.energy=0
    bounce_data.color=color("FF9144")
    bounce_data.shadow_soft_size=.21
    bounce=add_object("Fountain | small reflected flash",bounce_data,lights,parent=heel,
                      loc=(0,-.07,.146))
    return heel,fitting,hot,bounce


# (beat index, strength, which side fires first, paired burst).
spark_score=((9,.92,-1,True),(12,.46,1,False),(14,.44,-1,False),
             (17,.98,1,True),(20,.49,-1,False),(25,1.06,-1,True),
             (26,.52,1,False),(29,.46,1,False))
spark_fountains=[]
for side in (-1,1):
    heel,fitting,hot,bounce=nozzle_at(side)
    pieces=[]
    for j in range(44):
        choice=0 if j<5 or 24<=j<31 else 1 if j%6!=0 else 2
        if j>=16 and j%4==2 and not 24<=j<31:choice=3
        particle=spark_prism(choice).build("Fountain | rising spark streak",paper,heel)
        seed=(j+1)*1.70+(1.1 if side>0 else 0)
        fan=math.sin(seed*2.65)
        width=.016+.013*(.5+.5*math.sin(seed*3.21))
        if j<7:
            height=.52+.34*(.5+.5*math.sin(seed*5.47))
            fan*=.77
            delay=.007+.010*j
            length=.098+.048*(.5+.5*math.cos(seed*3.9))
        elif j<15:
            height=.36+.44*(.5+.5*math.cos(seed*2.9))
            delay=.032+.011*(j-7)
            length=.074+.061*(.5+.5*math.sin(seed*4.5))
        else:
            height=.26+.49*(.5+.5*math.sin(seed*3.3))
            delay=.059+.012*(j-15)
            length=.050+.049*(.5+.5*math.sin(seed*2.47))
        life=.318+.158*(.5+.5*math.sin(seed*2.33))+.034*(j>=12)
        depth=.07+.21*(.5+.5*math.cos(seed*3.27))
        if 24<=j<31:
            height=.61+.21*(.5+.5*math.cos(seed*5.17))
            delay=.014+.009*(j-24)
            length=.132+.032*(.5+.5*math.sin(seed*4.31))
            life=.38+.082*(.5+.5*math.sin(seed*2.1))
            fan*=.61
        elif j>=31:
            height=.36+.40*(.5+.5*math.sin(seed*3.5))
            delay=.091+.007*(j-31)
            length=.060+.042*(.5+.5*math.cos(seed*2.87))
            life=.345+.116*(.5+.5*math.sin(seed*4.1))
            depth+=.06
        pieces.append((particle,seed,fan,width,height,delay,length,life,depth))
    events=[
        (kick_time[k]+(.032 if side!=first else 0),strength*(.88 if side!=first else 1))
        for k,strength,first,paired in spark_score if paired or side==first]
    spark_fountains.append((side,heel,fitting,hot,bounce,pieces,events))


def skip_hops(u):
    # A quick, long launch followed by a short curved ember fall.
    return 3.76*u-3.02*u*u


def draw_sparks(t,q,f):
    for side,heel,fitting,hot,bounce,pieces,events in spark_fountains:
        anchored=phase_open(q,5.05 if side<0 else 7.52,.62,31.04,.51)
        scene_cue=next(((t-start,power) for start,power in events if -.003<=t-start<.71),None)
        set_hidden(fitting,anchored>.06,f)
        key_scale(heel,(.08+.92*anchored,.08+.92*anchored,.17+.83*anchored),f)
        age,power=scene_cue or (-1,0)
        major=power>.71
        flash=eased((age+.009)/.038)*(1-eased((age-.046)/.119))
        bloom=eased((age-.073)/.056)*(1-eased((age-.149)/.157)) if major else 0
        set_hidden(hot,flash+.40*bloom>.056,f)
        bloom_scale=.41+.59*flash+.34*bloom
        key_scale(hot,(bloom_scale,bloom_scale,.23+.77*flash+.27*bloom),f)
        bounce.data.energy=power*(68*flash+22*bloom if major else 53*flash)
        bounce.data.keyframe_insert(data_path="energy",frame=f)
        count=44 if major else 15
        for j,(particle,seed,fan,width,height,delay,length,life,depth) in enumerate(pieces):
            start=age-delay
            u=start/(life+.053*major)
            alive=j<count and 0<=u<1
            set_hidden(particle,alive,f)
            if not alive:
                continue
            flight=.36+.64*power
            sx=.035*math.sin(seed*4.2)
            sy=.020*math.cos(seed*3.7)
            if major:
                fan_width=.46 if j<31 else .66
                dx=(fan_width*fan+side*.191)*flight
                dy=(-depth-.065)*flight
                height*=1.41 if j<31 else 1.28
            else:
                dx=(.40*fan+side*.081)*flight
                dy=-depth*flight
            arc=(.025 if major else .016)*math.sin(11*u+seed)*u
            rise=height*flight*skip_hops(u)
            key_location(particle,(sx+dx*u+arc,sy+dy*u,
                                   .077+rise+.023*major*(1-eased(u/.18))),f)
            dz=height*flight*(3.76-6.04*u)
            direction=Vector((dx+.05*math.cos(11*u+seed),dy,dz+.08))
            key_rotation(particle,direction.to_track_quat("Z","Y").to_euler(),f)
            burn=eased((u+.034)/.14)*(1-eased((u-.69)/.31))
            w=width*(.22+.78*burn)*(.63+.37*flight)*(1.16 if major else 1)
            streak=length*(.58+.42*power)*(.28+.72*burn)*(.37+.63*(1-u)**1.35)
            if major:
                streak*=1.21+.18*(1-u)
            key_scale(particle,(w,.58*w,streak),f)


def flare_room(t,q,f):
    amount=phase_open(q,6.07,.74,31.91,.38)
    for pivot,obj,dir,j in bass_fins:
        hits=[kick_time[k]+.018*j+.079*(dir>0) for k in (8,9,12,14,16,17,20,24,25,26,28,30)]
        delay=accents(t,hits)
        mass=.012+.988*max(.06*amount,amount*delay)
        key_scale(pivot,(.23+.77*mass,.43+.57*mass,mass),f)
        key_rotation(pivot,(-.77*(1-delay)*amount,dir*(.15+(.42*j/3))*delay,dir*.11*delay),f)
        set_hidden(obj,amount>.018 and delay>.073,f)

world=bpy.data.worlds.new("After-midnight listening room")
world.use_nodes=True
world.node_tree.nodes["Background"].inputs[0].default_value=(.25,.21,.39,1)
world.node_tree.nodes["Background"].inputs[1].default_value=.41
scene.world=world
main=light("Soft key and the cover ink",(-4.4,-5.1,6.65),(DISC_X,0,.64),1550,"FFDCC1",4.25)
rear=light("Blue room rim",(-.8,3.6,4.9),(DISC_X,.36,.71),1320,"7F90FF",3.65,1.65)
side=light("Magenta cabinet rake",(3.8,-1.4,4.20),(DISC_X,.07,.64),315,"FF8CBA",2.13)
spark=light("Local citrus pulse across the iris",(-1.18,-.98,2.20),(DISC_X,.26,.57),0,"CFEE81",1.55)
light("White lacquer stripe",(-2.9,-1.,4.6),(DISC_X,0,.50),196,"F6EFFF",3.1,.49)
bg=tabletop.node_tree
n=bg.nodes;l=bg.links
uv=n.new("ShaderNodeTexCoord"); noise=n.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value=.39
noise.inputs["Detail"].default_value=1.1
l.new(uv.outputs["Object"],noise.inputs[0])
grad=n.new("ShaderNodeValToRGB")
grad.color_ramp.elements[0].position=.13
grad.color_ramp.elements[0].color=(*color("25263C"),1)
grad.color_ramp.elements[1].position=.86
grad.color_ramp.elements[1].color=(*color("59455F"),1)
l.new(noise.outputs["Fac"],grad.inputs[0])
l.new(grad.outputs[0],next(x for x in n if x.type=="BSDF_PRINCIPLED").inputs["Base Color"])
cd=bpy.data.cameras.new("Unbroken low turntable overview")
cd.type="ORTHO"
cam=add_object("Bass room master camera",cd,lights,loc=(1.14,-10.45,6.78))
scene.camera=cam
for f in range(1,FRAME_END+1):
    t=(f-1)/FPS
    q=(t-LAND_AT)/BEAT
    brake=min(1,max(0,t-LIFT_AT)/1.10)
    early=min(1,t/LAND_AT)
    start=(TAU/(8*BEAT))*LAND_AT*(.5-early**3+.5*early**4)
    spin=start if q<0 else -TAU*revolutions(min(q,32))-TAU*.0345/BEAT*1.10*(brake-brake**3+.5*brake**4)
    rotor.rotation_euler.z=spin
    rotor.keyframe_insert(data_path="rotation_euler",index=2,frame=f)
    lateral=(1-eased((t-.13)/.61))+eased((t-LIFT_AT-.32)/.78)
    arm_rot.rotation_euler.z=yaw+lateral*RADIANS(31)
    arm_lift.rotation_euler.y=-RADIANS(10.8)*(1-eased((t-.68)/(LAND_AT-.68))
                             +eased((t-LIFT_AT)/.37)-.361*eased((t-LIFT_AT-.98)/.38))
    arm_rot.keyframe_insert(data_path="rotation_euler",index=2,frame=f)
    arm_lift.keyframe_insert(data_path="rotation_euler",index=1,frame=f)
    for i,(obj,keys) in enumerate(ground):
        power=phase_open(q,.5*i+.055,.43,33.5+i*.017,.37)
        activate_surface(keys,power,f)
        set_hidden(obj,power>.00022,f)
    pump,off,burst=draw_room(t,q,f)
    flare_room(t,q,f)
    animate_floor_score(t,q,f)
    animate_studio(t,q,f,pump,off)
    animate_notes(t,spin,f)
    draw_sparks(t,q,f)
    groove=phase_open(q,3.4,1.5,32.06,.8)
    section=phase_open(q,23.65,.92,31.83,.65)
    spark.data.energy=groove*(169*pump+193*burst+65*section)
    side.data.energy=270+groove*(147*off+225*section+164*burst)
    rear.data.energy=1230+groove*(179*pump+104*off)
    for lit in (spark,side,rear):lit.data.keyframe_insert(data_path="energy",frame=f)
    levels = meter_levels(t, kick_time, reply_time)
    for item,row,index in vu:
        v = .68*levels[row]+.34*pump if 0<=q<=32 else 0.
        set_hidden(item,(index+1)/22<v,f)
    move=eased((t-2.2)/14.9)
    back=eased((t-LIFT_AT)/1.65)
    cam.location=(1.14-.29*move+.29*back,-10.45,6.78-.29*move+.29*back)
    cam.rotation_euler=(Vector((-1.025,.12,.814))-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.keyframe_insert(data_path="location",frame=f)
    cam.keyframe_insert(data_path="rotation_euler",frame=f)
    cd.ortho_scale=9.22-.25*move+.25*back-.064*burst
    cd.keyframe_insert(data_path="ortho_scale",frame=f)

for name,seconds in (("Needle",LAND_AT),("Bass room opens",LAND_AT+3.4*BEAT),
    ("Gold eighth note",kick_time[9]),("Beamed pair",kick_time[17]),
    ("Three note accents",kick_time[25]),("Needle lift",LIFT_AT)):
    scene.timeline_markers.new(name,frame=round(seconds*FPS)+1)
scene.frame_set(round(kick_time[25]*FPS)+1)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(REVIEW_DIR/"paper-vinyl.blend"))
if OPTIONS.mode=="proof":
    marks = (.78, LAND_AT+.04, 3.67, 5.47, 6.53,
             kick_time[9]+.23, kick_time[17]+.24, kick_time[25]+.23,
             reply_time[25]+.31, LIFT_AT, 23.36, LENGTH-.075)
    for i,t in enumerate(marks):
        scene.frame_set(round(t*FPS)+1)
        scene.render.filepath=str(REVIEW_DIR/("proof_%02d.png"%i))
        bpy.ops.render.render(write_still=True)
elif OPTIONS.mode!="build":
    frames=REVIEW_DIR/"frames"
    frames.mkdir(exist_ok=True)
    scene.render.filepath=str(frames/"s_")
    bpy.ops.render.render(animation=True)
