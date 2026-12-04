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
FPS = 24
DISC_X = -0.40
DISC_Z = 0.582
DISC_R = 1.975
NEEDLE_ANGLE = RADIANS(-22)
NEEDLE_R = 1.89
LAND_AT = 1.25
PERIOD = 4.928
DURATION = 24.0
FRAME_END = round(DURATION * FPS)
SECTOR_COUNT = 8
SECTOR_ARC = TAU / SECTOR_COUNT
FIRST_SECTOR = NEEDLE_ANGLE + RADIANS(10.5)
def parse_arguments():
    parser = argparse.ArgumentParser(description="Build and render the Paper Vinyl demo scene.")
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--config", type=Path)
    parser.add_argument("--mode", choices=("proof", "preview", "final"), default="final")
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
scene.render.resolution_x = 1800
scene.render.resolution_y = 1200
scene.render.resolution_percentage = 100
scene.render.engine = "BLENDER_EEVEE" if OPTIONS.engine == "eevee" else "CYCLES"
if OPTIONS.engine == "eevee":
    scene.eevee.taa_render_samples = 24 if OPTIONS.mode == "final" else 10
else:
    scene.cycles.samples = 24 if OPTIONS.mode == "final" else 12
    scene.cycles.use_denoising = True
if OPTIONS.mode != "final":
    scene.render.resolution_percentage = 48

scene.render.use_persistent_data = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = -0.26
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
ochre = material("Goldenrod cardstock", "DDA43F", .72, paper_bump=True)
terra = material("Terracotta cardstock", "B85135", .7, paper_bump=True)
tomato = material("Vermilion print", "CA5F3E", .68, paper_bump=True)
teal = material("Petrol-blue cardstock", "346263", .73, paper_bump=True)
olive = material("Olive cardstock", "66774D", .78, paper_bump=True)
sand = material("Sandstone paving", "D1A973", .76, paper_bump=True)
dark = material("Charcoal ink", "342D27", .64)
ink = material("Brass-colored scoring ink", "AA8553", .56, .12)
glass = material("Printed blue-black glass", "233D3E", .33)
warmglass = material("Printed honey shop light", "F9BC50", .65, emit=.22)
dark_skin = material("Umber print", "70432A", .71)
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
serif = configured_font("serif_font", bpy.data.fonts.load(str(FONT_DIR / "DMSerifText-Regular.ttf")))
TITLE = CONFIG.get("title", "SIDEWALK GROOVE")



def text(name, value, size, at, mat, font=bold, parent=None, rotate=(0,0,0), tracking=1):
    data = bpy.data.curves.new(name, "FONT")
    data.body = value
    data.align_x = "CENTER"
    data.align_y = "CENTER"
    data.font = font
    data.size = size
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
box("Oiled walnut plinth",(.04,0,.257),(5.53,4.51,.314),wood,bevel=.115)
box("Inset graphite faceplate",(.04,0,.414),(5.43,4.41,.103),graphite,bevel=.074)
box("Brass front fascia",(.04,-2.256,.251),(1.45,.018,.082),dark,bevel=.01)
text("Front model mark","S I D E W A L K   •   H I - F I",.045,(.04,-2.268,.252),machined,rotate=(math.pi/2,0,0))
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
text("Label A side","PAPER / LP",.099,(0,-.171,.008),lightcream,bold,rotor,tracking=1.15)
text("Label album title",TITLE,.040,(0,.187,.008),lightcream,bold,rotor,tracking=1.07)
text("Label catalog mark","01 + 02",.046,(0,-.295,.008),lightcream,bold,rotor)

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


def dancer_shape(parts, dx, base, scale, flip, outfit, trousers, skin_tone, backcolor=None):
    """Layer print-color pieces into a visibly flat paper silhouette."""
    silhouette = [(-.28,.08),(-.11,.37),(-.105,.49),(-.21,.61),(-.30,.77),
        (-.258,.79),(-.18,.68),(-.085,.66),(-.072,.77),(-.115,.83),(-.11,.94),
        (-.04,1.01),(.057,1.009),(.125,.94),(.13,.875),(.095,.82),(.104,.75),
        (.202,.81),(.231,.98),(.281,.985),(.28,.812),(.246,.754),(.134,.61),
        (.102,.46),(.148,.307),(.255,.136),(.324,.117),(.318,.056),(.214,.057),
        (.049,.257),(.013,.334),(-.082,.208),(-.152,.072),(-.221,.037),(-.293,.037)]
    pieces = [
        ([(-.21,.61),(-.3,.771),(-.255,.786),(-.172,.674),(-.083,.656),(-.091,.584)], skin_tone),
        ([(.132,.68),(.211,.791),(.233,.984),(.278,.986),(.274,.809),(.242,.756),(.13,.617)], skin_tone),
        ([(-.106,.828),(-.114,.942),(-.038,1.012),(.056,1.01),(.123,.949),(.126,.876),(.082,.824)], dark),
        ([(-.04,.894),(.082,.919),(.11,.872),(.078,.807),(.048,.787),(-.038,.817)], skin_tone),
        ([(-.089,.731),(-.035,.816),(.069,.787),(.107,.743),(.143,.655),(.11,.597),(.087,.479),(-.10,.457),(-.11,.572)], outfit),
        ([(-.106,.463),(.096,.479),(.149,.313),(.256,.135),(.214,.067),(.047,.261),(.015,.333),
          (-.08,.206),(-.155,.076),(-.244,.084),(-.159,.253)], trousers),
        ([(-.245,.09),(-.153,.074),(-.207,.041),(-.29,.041),(-.282,.065)], dark),
        ([(.246,.134),(.315,.114),(.309,.06),(.217,.061),(.208,.082)], dark),
        ([(-.012,.734),(.056,.752),(.085,.694),(.013,.675)], cream)]
    transform = lambda pts: [(dx + x*scale*flip, base+z*scale) for x,z in pts]
    parts.xz(transform(silhouette), -.013,.019,backcolor or cream,cream)
    for layer, (pts, mat) in enumerate(pieces):
        cx=sum(x for x,z in pts)/len(pts)
        cz=sum(z for x,z in pts)/len(pts)
        trimmed=[(cx+(x-cx)*.968,cz+(z-cz)*.964) for x,z in pts] if scale < 1 else pts
        parts.xz(transform(trimmed), .005+layer*.00043, .00148,mat)
        if scale < 1:
            parts.xz(transform(trimmed), -.0147-layer*.00051, .00139,mat)


sleeve = add_object("SIDEWALK GROOVE | square LP sleeve",None,deck,loc=(-4.035,1.33,1.10))
sleeve.rotation_euler = (0,0,RADIANS(9))
sleeve.scale=(.93,.93,.93)
sleeve.location.z=1.022
sleeve_size = 2.22
box("Rigid jacket board",(0,.020,0),(sleeve_size,.093,sleeve_size),sand,parent=sleeve,bevel=.015)

stand=MeshParts()
for x in (-.64,.64):
    stand.prism([(x,.042,-1.109),(x,.38,-1.109),(x,.043,-.53)],(1,0,0),.062,sand)
stand.box((0,.057,-.810),(1.403,.058,.174),sand)
stand.build("Folded card easel behind the sleeve",deck,sleeve)
box("Terracotta printed jacket face",(0,-.036,0),(2.15,.020,2.145),terra,parent=sleeve,bevel=.008)
cover = MeshParts()
for layer,(radius,mat) in enumerate([(1.007,teal),(.865,ochre),(.700,cream),(.554,terra),(.409,ochre),(.259,cream)]):
    cover.xz([(radius*math.cos(i*TAU/80),-.09+radius*math.sin(i*TAU/80)) for i in range(80)],
             -.047-(layer+1)*.004,.002,mat)
cover.build("Silkscreen concentric album artwork",deck,sleeve)
# Reflect the cutouts to bring their inked front around to the cover's camera-facing side.
art = MeshParts()
dancer_shape(art,-.35,-.993,1.37,1,terra,cream,dark_skin,cream)
dancer_shape(art,.38,-.967,1.51,-1,ochre,terra,skin,cream)
art_obj=art.build("Silkscreen dancer silhouettes",deck,sleeve,(0,-.080,0))
art_obj.rotation_euler.z=math.pi
text("Jacket typography",TITLE,min(.212,3.05/max(len(TITLE),1)),(0,-.104,.830),lightcream,serif,sleeve,(math.pi/2,0,0),.94)
text("Jacket lower imprint","P A P E R   T R A C K S     /     V O L .   0 1",.054,
     (0,-.105,-.991),lightcream,bold,sleeve,(math.pi/2,0,0),.88)


def eased(v):
    v = min(1., max(0., v))
    return v*v*(3-2*v)


def polar(r, theta, z):
    return r*math.cos(theta), r*math.sin(theta), z



def hinge(name, parts, parent_turn, theta, radius, tangent, height, look=0):
    root = add_object(name+" | paper crease",None,paper,parent_turn,polar(radius,theta,height))
    heading = theta+math.pi/2
    root.location += Vector((math.cos(heading)*tangent, math.sin(heading)*tangent,0))
    root.rotation_euler.z = heading + look
    parts.build(name,paper,root)
    return root



def envelope(local, delay, rise, fall_by, fall_span):
    return eased((local-delay)/rise) * (1-eased((local-fall_by)/fall_span))



TRACK_B_LAND = 7.62
LIFT_AT = 6.178
LOWER_B_AT = 7.12
MOVE_START = 6.54
MOVE_END = 7.12
yaw_b = yaw - RADIANS(8.8)
bx = base_pivot[0] + length*math.cos(yaw_b)
by = base_pivot[1] + length*math.sin(yaw_b)
needle_b_angle = math.atan2(by,bx-DISC_X)
needle_b_r = math.hypot(bx-DISC_X,by)


def play_phase(t, first):
    return (t-first)%PERIOD if t>=first else -1e5


def set_hidden(obj, visible, frame):
    obj.hide_render = not visible
    obj.keyframe_insert(data_path="hide_render",frame=frame)


fold_depth={}
def key_hinge(obj,amount,frame,shake=0):
    obj.rotation_euler.x = -math.pi*.5*(1-amount) + amount*shake
    obj.keyframe_insert(data_path="rotation_euler",index=0,frame=frame)
    obj.location.z = .019+.021*(1-amount)
    # Each side gusset compresses as its main flap approaches the lacquer.
    # The far edge stays above the vinyl even for a deep cafe canopy.
    if obj.name not in fold_depth:
        fold_depth[obj.name]=max([.001]+[v.co.y for ch in obj.children if ch.type=="MESH" for v in ch.data.vertices])
    clearance=max(.004,obj.location.z-.012)
    tilt=max(0.,-math.sin(obj.rotation_euler.x))
    lim=clearance/max(.0001,fold_depth[obj.name]*tilt)
    obj.scale.y=min(.13+.87*eased(amount),lim)
    obj.keyframe_insert(data_path="scale",index=1,frame=frame)
    obj.keyframe_insert(data_path="location",index=2,frame=frame)
    packet=eased(amount/.20)
    obj.scale.x=.009+.991*packet
    obj.scale.z=.020+.980*packet
    obj.keyframe_insert(data_path="scale",index=0,frame=frame)
    obj.keyframe_insert(data_path="scale",index=2,frame=frame)
    for ch in obj.children:
        if ch.type=="MESH":
            set_hidden(ch,amount>=.008,frame)
        elif ch.type=="EMPTY":
            for nested in ch.children:
                set_hidden(nested,amount>=.008,frame)



a_asphalt=material("Slate gray printed asphalt","394355",.68,paper_bump=True)
a_tar=material("Plum paper shadows","363442",.65,paper_bump=True)
a_coral=material("Hot persimmon risograph ink","DC593E",.61,paper_bump=True)
a_yellow=material("Signal yellow paper","EEC050",.62,paper_bump=True)
a_blu=material("Ink-blue coach jacket","1B738D",.66,paper_bump=True)
a_blue2=material("Ice blue screenprint","70B4BD",.64,paper_bump=True)
a_bone=material("White blockprint","F8EAD1",.67,paper_bump=True)
a_rust=material("Rust textured paper","9D3428",.68,paper_bump=True)
a_tan=material("Brown skin card stock","A86140",.64,paper_bump=True)
a_skin_high=material("Ochre highlight card","CA8D57",.66,paper_bump=True)
a_night=material("Ink black cotton paper","272832",.72,paper_bump=True)
cyan_ink=material("Sea teal print line","458E87",.6,.16)
b_teal=material("Deep ocean cut-paper","046675",.61,paper_bump=True)
b_ocean=material("Lagoon cut-paper","168F98",.6,paper_bump=True)
b_tide=material("Seafoam cut-paper","72CDB9",.59,paper_bump=True)
b_aqua=material("Aqua paper edge","B6E5CA",.64,paper_bump=True)
b_foam=material("Sea salt paper edge","F1F1D3",.63,paper_bump=True)
b_red=material("Vermilion manta wing paper","E45C3C",.64,paper_bump=True)
b_sienna=material("Burnt red folded wing paper","A2342C",.62,paper_bump=True)
b_apricot=material("Apricot folded wing paper","F6A163",.68,paper_bump=True)
b_dark=material("Indigo wave shadow","075567",.65,paper_bump=True)
b_amber=material("Marigold shell trim","F4C578",.63,paper_bump=True)


def card_xy(parts, outline, z, depth, tint, edge=None):
    parts.prism([(x,y,z) for x,y in outline],(0,0,1),depth,tint,edge)


def sloped_paper(parts, coords, material, edge=None):
    parts.prism(coords,(0,0,1),.012,material,edge)



street_paving=material("Limestone sidewalk paper","D4BE96",.75,paper_bump=True)
street_tile=material("Oxide brick sidewalk paper","A86C50",.72,paper_bump=True)
park_paper=material("Olive felt cardstock","687F60",.76,paper_bump=True)
cream_paper=material("Warm yellow vellum","E5D0A5",.70,paper_bump=True)
brick_paper=material("Burnt clay cardstock","A75B49",.73,paper_bump=True)
brick_lip=material("Light mineral cardstock","D9AE84",.71,paper_bump=True)
window_paper=material("Slated petrol-blue ink","314A54",.57)
window_glint=material("Slate and sky two-tone ink","849B9B",.57)
shore_sand=material("Dry golden dune paper","D6B880",.76,paper_bump=True)
wet_sand=material("Wet sand paper edge","C9AB77",.72,paper_bump=True)
shore_rock=material("Blue-green shale cardstock","718A83",.72,paper_bump=True)
shore_rock_dark=material("Slate sea rock creases","486767",.76,paper_bump=True)
coral_shadow=material("Faded coral paper shadows","9E493B",.72,paper_bump=True)


def ground_finish(ob,theta):
    natural=ob.shape_key_add(name="Unfolded and supporting the scene")
    pleat=ob.shape_key_add(name="Radial pleat along the paper score")
    seed=ob.shape_key_add(name="Paper nested at the stylus")
    seed.relative_key=pleat
    is_street=ob.name.startswith("A floor")
    groove=NEEDLE_R if is_street else needle_b_r
    for origin,fold,pin in zip(natural.data,pleat.data,seed.data):
        z=origin.co.z
        d=(math.atan2(origin.co.y,origin.co.x)-theta+math.pi)%TAU-math.pi
        r=math.hypot(*origin.co[:2])
        fold.co=polar(r,theta+.055*d,.006+z*.63+.020*(.5+.5*math.cos(d*32)))
        pin.co=polar(groove+(r-groove)*.009,theta+.009*d,.003+z*.16)
    return ob,(pleat,seed)


def surf_quad(builder,theta,j,steps,r0,r1,tint,edge,z=.006,thick=.008):
    t0=theta+(-.497+j*.994/steps)*SECTOR_ARC+.00032
    t1=theta+(-.497+(j+1)*.994/steps)*SECTOR_ARC-.00032
    points=[polar(r0(t0)+.001,t0,z),polar(r1(t0)-.001,t0,z),
            polar(r1(t1)-.001,t1,z),polar(r0(t1)+.001,t1,z)]
    builder.prism(points,(0,0,1),thick,tint,edge)


def constant(r):
    return lambda _theta:r


def city_ground(idx,theta):
    parts=MeshParts()
    row=[.53,.695,.868,1.070,1.261,1.431,1.504,1.658,1.790]
    for i,(lo,hi) in enumerate(zip(row,row[1:])):
        for j in range(9):
            if i in (2,3,4):
                tint=a_asphalt if (idx+i+j)%9 else a_tar
            elif i==5:
                tint=street_paving if j not in (0,8) else a_bone
            elif i>=6:
                tint=((street_tile,street_paving,street_paving,park_paper,street_paving,brick_lip,
                       street_tile,park_paper)[idx])
                if i==7 and idx in (0,1,4,6) and j%4==1:tint=brick_lip
            else:
                tint=(street_paving,street_tile,street_paving,park_paper,street_paving,cream_paper,
                      street_tile,park_paper)[idx] if i==1 else street_paving
            surf_quad(parts,theta,j,9,constant(lo),constant(hi),tint,a_bone)
    # Paired brass rails and occasional wooden sleepers on the inner circular right of way.
    for j in range(12):
        a=theta+(-.49+j/12)*SECTOR_ARC
        b=a+.079*SECTOR_ARC
        for r in (.701,.807):
            parts.prism([polar(r-.006,a,.016),polar(r+.006,a,.016),polar(r+.006,b,.016),polar(r-.006,b,.016)],(0,0,1),.0025,dark)
        if j%3==1:
            parts.prism([polar(.674,a,.015),polar(.837,a,.015),polar(.837,a+.011,.015),polar(.674,a+.011,.015)],(0,0,1),.001,street_tile)
    if idx in (0,4):
        left=theta-.084 if idx==0 else theta+.069
        for j in range(6):
            a=left+(j-2.5)*.042
            q=[polar(.918,a,.015),polar(1.395,a+.015,.015),
               polar(1.397,a+.035,.015),polar(.920,a+.019,.015)]
            parts.prism(q,(0,0,1),.004,a_bone)
    else:
        for j in range(4):
            a=theta+(j-1.5)*.150
            q=[polar(1.027,a,.015),polar(1.055,a,.015),polar(1.055,a+.060,.015),polar(1.027,a+.060,.015)]
            parts.prism(q,(0,0,1),.003,a_yellow if idx!=5 else cream_paper)
    if idx in (1,3,5,7):
        # Radial stone joints around the doors continue into neighboring sidewalks.
        for k in range(4):
            a=theta+(k-1.5)*.089
            q=[polar(1.519,a,.015),polar(1.76,a+.002,.015),polar(1.76,a+.013,.015),
               polar(1.519,a+.012,.015)]
            parts.prism(q,(0,0,1),.002,cream_paper)
    if idx in (2,6):
        for i in (-1,0,1):
            a=theta+SECTOR_ARC*i*.218
            q=[polar(1.442,a,.016),polar(1.47,a+.012,.016),polar(1.473,a+.080,.016),
               polar(1.442,a+.071,.016)]
            parts.prism(q,(0,0,1),.003,b_foam)
    return ground_finish(parts.build(f"A floor fold {idx+1:02}",paper,rotor),theta)


def shore_at(theta):
    d=theta-first_b
    return .938+.122*math.cos(d*1.0+.8)+.104*math.sin(d*2.0-.22)+.053*math.sin(d*4+.35)


def coast_ground(idx,theta):
    p=MeshParts()
    boundaries=[constant(.532),lambda t:.53+(shore_at(t)-.53)*.56,
                lambda t:shore_at(t)-.054, lambda t:shore_at(t)+.013,
                lambda t:shore_at(t)+.088,lambda t:shore_at(t)+.45*(1.57-shore_at(t)),constant(1.567)]
    shades=[shore_sand,shore_sand,wet_sand,b_foam,b_tide,b_teal]
    for row,(inner,outer) in enumerate(zip(boundaries,boundaries[1:])):
        for j in range(11):
            hue=shades[row]
            if row==0 and idx in (1,3,5):hue=brick_lip if idx==5 else wet_sand
            if row==1 and idx in (3,6,7):hue=shore_rock
            if row==4 and (j+idx)%5==0:hue=b_aqua
            if row==5 and (j+idx)%7 in (0,1):hue=b_ocean
            surf_quad(p,theta,j,11,inner,outer,hue,b_aqua)
    if idx in (0,2,4,6,7):
        strips=[(1.619,1.678), (1.681,1.739)] if idx in (2,7) else [(1.619,1.725)]
        for i,(inner,outer) in enumerate(strips):
            for j in range(9):
                if (j+idx)%7==0 or (i==1 and j%3!=0):continue
                a=theta+(.10*j-.45)*SECTOR_ARC
                b=a+.084*SECTOR_ARC
                v=outer+.023*math.sin(idx*1.65+j*1.1)
                p.prism([polar(inner,a,.01),polar(inner,b,.01),polar(v,b,.01),polar(v+.014,(a+b)/2,.01),
                         polar(v-.013,a,.01)],(0,0,1),.006,b_ocean if i==0 else b_tide,b_foam)
    return ground_finish(p.build(f"B floor fold {idx+1:02}",paper,rotor),theta)


def shifted_plate(part,pts,x,z,y,d,tint,edge=None):
    part.xz([(a+x,b+z) for a,b in pts],y,d,tint,edge)


def disc_xz(parts,x,z,y,r,thick,hue,edge=None,steps=24):
    pts=[(x+r*math.cos(i*TAU/steps),z+r*math.sin(i*TAU/steps)) for i in range(steps)]
    parts.xz(pts,y,thick,hue,edge)


def little_cylinder(parts,x,y,z,r,d,hue,edge=None,steps=12):
    pts=[(x+r*math.cos(i*TAU/steps),y+r*math.sin(i*TAU/steps)) for i in range(steps)]
    card_xy(parts,pts,z,d,hue,edge)


def wall_window(p,x,z,y,h=.102,w=.065,slate=window_paper):
    p.rect(x-w*.62,x+w*.62,z-.010,z+h+.014,y,.013,cream_paper,street_paving)
    p.rect(x-w*.48,x+w*.48,z+.007,z+h-.003,y+.014,.006,slate)
    p.rect(x-.007,x+.007,z+.009,z+h-.005,y+.021,.005,cream_paper)
    p.rect(x-w*.46,x+w*.46,z+h*.52,z+h*.62,y+.022,.004,window_glint)


def plant_leaf(p,x,z,y,w,h,hue):
    shifted_plate(p,[(-.055*w,0),(-.68*w,.38*h),(-.52*w,.63*h),
                     (-.23*w,.43*h),(-.14*w,.79*h),(.09*w,h),(.30*w,.69*h),
                     (.26*w,.40*h),(.58*w,.67*h),(.70*w,.40*h),(.15*w,.02*h)],
                    x,z,y,.012,hue,cream_paper)


def planter(p,x,y,z=.014,shade=park_paper):
    p.box((x,y,z+.031),(.128,.094,.056),brick_paper)
    p.box((x,y,z+.058),(.147,.105,.019),brick_lip)
    plant_leaf(p,x,z+.058,y-.005,.095,.144,shade)


def record_store():
    p=MeshParts()
    p.box((0,-.052,.183),(.486,.092,.335),brick_paper)
    p.box((0,.019,.018),(.559,.233,.030),street_paving)
    p.rect(-.254,.254,.323,.376,-.108,.111,cream_paper,brick_lip)
    p.rect(-.250,.248,.376,.401,-.108,.141,a_blu,a_bone)
    p.rect(-.239,.239,.282,.328,.004,.026,a_blu)
    p.box((-.064,.008,.137),(.153,.032,.232),window_paper)
    p.rect(-.106,-.013,.066,.210,.027,.009,window_glint)
    p.rect(.049,.216,.093,.225,.007,.030,cream_paper)
    p.rect(.065,.202,.112,.212,.039,.008,window_paper)
    for j,x in enumerate((.087,.134,.184)):
        p.rect(x-.018,x+.016,.121,.157,.049,.004,(a_coral,a_yellow,b_ocean)[j])
    disc_xz(p,-.154,.300,.030,.038,.007,a_night,a_bone)
    disc_xz(p,-.154,.300,.038,.011,.005,a_coral)
    for j in range(5):
        x=-.090+j*.053
        p.rect(x,x+.030,.297,.311,.031+j*.0003,.005,cream_paper)
    p.rect(-.237,.010,.025,.047,.032,.101,cream_paper)
    planter(p,.222,.091,.011)
    # Painted reverse facade, clerestory and double-sided projecting record sign.
    p.box((-.021,-.063,.453),(.412,.086,.149),brick_paper)
    p.box((-.021,-.064,.528),(.435,.105,.019),a_bone)
    for face in (-.111,-.014):
        for x in (-.154,-.066,.029,.119):
            p.rect(x-.024,x+.026,.422,.491,face,.006,window_paper)
            p.rect(x-.020,x-.003,.455,.484,face-.003,.012,window_glint)
    for x in (-.16,-.062,.05,.156):
        p.rect(x-.030,x+.031,.058,.196,-.104,.004,window_paper)
    p.rect(.188,.209,.382,.510,-.046,.018,a_night)
    disc_xz(p,.199,.533,-.055,.071,.034,a_night,cream_paper,28)
    for y in (-.060,-.018):
        disc_xz(p,.199,.533,y,.026,.005,a_coral)
    return p


def sidewalk_cafe():
    p=MeshParts()
    p.box((-.072,.023,.016),(.590,.325,.022),street_tile)
    p.rect(-.294,-.015,.035,.167,-.071,.071,cream_paper)
    p.rect(-.304,.011,.159,.183,-.088,.102,brick_lip)
    for x in (-.27,-.027):
        p.rect(x-.011,x+.011,.169,.357,-.074,.022,a_blu)
    p.rect(-.309,.012,.343,.385,-.089,.088,a_coral,a_bone)
    for i in range(7):
        x=-.305+i*.045
        sloped_paper(p,[(x,-.081,.377),(x+.041,-.081,.377),(x+.041,.045,.324),(x,.045,.324)],
                       a_bone if i%2 else a_coral)
    x1,y1=.169,.115
    little_cylinder(p,x1,y1,.027,.018,.114,a_night)
    little_cylinder(p,x1,y1,.134,.093,.016,cream_paper,a_bone,22)
    little_cylinder(p,x1-.012,y1+.007,.151,.019,.026,a_blu)
    for j,(x,y) in enumerate(((.244,.002),(.103,.185))):
        p.box((x,y,.045),(.059,.052,.055),a_blu if j else brick_paper)
        p.rect(x-.028,x+.028,.065,.113,y-.029,.014,cream_paper)
    planter(p,-.283,.142)
    return p


def park_rails():
    p=MeshParts()
    for i,x in enumerate((-.324,-.091,.162,.311)):
        p.rect(x-.012,x+.012,.014,.199+(i%3==0)*.04,-.016,.025,window_paper)
        p.rect(x-.031,x+.031,.01,.035,-.024,.049,cream_paper)
    for y,z in [(.011,.119),(.023,.176)]:
        p.rect(-.337,.323,z,z+.013,y,.014,window_glint)
    p.box((-.172,.105,.104),(.231,.065,.023),brick_paper)
    for x in (-.240,-.095):
        p.box((x,.105,.058),(.029,.056,.07),window_paper)
    planter(p,.257,.096,.01,park_paper)
    return p


def playground():
    p=MeshParts()
    p.box((.18,.065,.018),(.206,.164,.031),brick_lip)
    p.rect(.111,.133,.023,.264,.011,.026,a_blu)
    p.rect(.047,.206,.229,.330,.030,.014,cream_paper)
    p.rect(.078,.183,.25,.30,.046,.006,a_coral)
    little_cylinder(p,.126,.137,.242,.053,.011,a_yellow,a_bone,24)
    little_cylinder(p,.126,.137,.254,.040,.006,brick_paper,cream_paper,24)
    p.rect(-.256,-.038,.014,.067,-.019,.117,a_coral,brick_lip)
    p.rect(-.271,-.019,.067,.087,-.032,.133,cream_paper)
    for j,x in enumerate((-.267,-.030)):
        p.box((x,.113,.040),(.101,.089,.049),brick_lip)
        plant_leaf(p,x,.028,.135,.069,.17+j*.02,park_paper)
    return p


def news_and_crates():
    p=MeshParts()
    p.box((0,-.032,.104),(.310,.131,.196),a_blu)
    p.rect(-.181,.184,.188,.212,-.119,.263,cream_paper)
    for x in (-.14,.14):
        p.rect(x-.011,x+.011,.196,.348,-.072,.024,a_yellow)
    sloped_paper(p,[(-.182,-.104,.369),(.184,-.104,.369),(.185,.116,.327),(-.184,.116,.327)],brick_paper)
    p.rect(-.183,.189,.313,.336,.118,.015,a_coral)
    for j in range(4):
        x=-.127+j*.070
        p.rect(x-.022,x+.017,.094,.147,.039+j*.001,.011,(a_bone,a_coral,park_paper,a_yellow)[j])
    for x,y,z in ((.244,.058,.017),(.267,.141,.024),(-.248,.079,.017)):
        p.box((x,y,z+.037),(.097,.086,.058),street_tile)
        p.rect(x-.041,x+.042,z+.044,z+.060,y+.044,.011,cream_paper)
    return p


def transit_shelter():
    p=MeshParts()
    p.box((0,.019,.019),(.592,.248,.027),street_paving)
    for j,(x,y) in enumerate(((-.268,-.077),(.258,-.077),(-.251,.080),(.251,.092))):
        p.box((x,y,.174+j*.001),(.024,.023,.319),a_blu)
    p.box((0,.013,.335),(.604,.246,.028),window_paper)
    p.box((0,.028,.352),(.554,.202,.016),cream_paper)
    p.box((.003,-.042,.131),(.321,.065,.024),street_tile)
    for x in (-.116,.117):
        p.box((x,-.038,.077),(.028,.039,.087),window_paper)
    p.rect(-.129,.134,.187,.286,-.072,.009,window_glint)
    p.rect(-.060,.076,.215,.256,-.063,.004,cream_paper)
    p.rect(.302,.318,.013,.290,-.022,.023,window_paper)
    disc_xz(p,.312,.303,-.034,.035,.045,a_yellow,a_bone,19)
    return p


def delivery_van():
    p=MeshParts()
    outline=[(-.205,.045),(-.205,.157),(-.148,.214),(.090,.214),(.148,.160),
             (.204,.144),(.215,.054),(.167,.040),(-.137,.040)]
    p.xz(outline,-.085,.176,a_blu,cream_paper)
    for y in (-.090,.092):
        p.rect(-.149,.044,.094,.168,y,.006,cream_paper)
        p.rect(-.115,.013,.119,.148,y+.006,.004,a_coral)
        p.xz([(.061,.148),(.069,.195),(.105,.190),(.146,.154)],y+.007,.004,window_paper)
    for j,x in enumerate((-.126,.132)):
        disc_xz(p,x,.040,-.103,.039,.026,a_night,window_paper,21)
        disc_xz(p,x,.040,.083,.039,.022,a_night,window_paper,21)
        disc_xz(p,x,.040,.108,.017,.006,cream_paper)
    p.rect(.164,.202,.077,.098,.091,.009,b_amber)
    return p


def courtyard_houses():
    p=MeshParts()
    specs=[(-.185,.30,.335,brick_paper),(.134,.273,.407,cream_paper)]
    for i,(x,w,h,body) in enumerate(specs):
        start=x-w/2
        stop=x+w/2
        p.rect(start,stop,.019,h-.041,-.083,.104,body,brick_lip)
        shifted_plate(p,[(-w/2,h-.059),(0,h+.015),(w/2,h-.059)],x,0,-.089,.121,
                      a_rust if i==0 else a_blu,cream_paper)
        p.rect(x-.040,x+.046,.031,.157,.027,.026,window_paper if i else a_blu)
        p.rect(start+.018,stop-.015,.164,.185,.0321,.017,brick_lip)
        for j,u in enumerate((x-.072,x+.069)):
            wall_window(p,u,.192+(h-.335)*.55,.028+j*.002,.101,.055)
        p.box((x,.071,.026),(.129,.093,.038),brick_lip)
        p.box((x,.115,.013),(.152,.071,.021),street_paving)
    for x,z in ((-.22,.12),(-.14,.12),(-.22,.245),(-.14,.245),(.078,.151),(.165,.151),(.078,.277),(.165,.277)):
        p.rect(x-.024,x+.024,z,z+.055,-.091,.006,window_paper)
    p.rect(.194,.226,.351,.475,-.044,.044,brick_paper)
    p.rect(.188,.232,.468,.490,-.051,.056,cream_paper)
    planter(p,.287,.102,.014)
    return p


def skate_ramp(idx):
    p=MeshParts()
    w=.264
    x0=-.343
    x1=.284
    p.prism([(x0,-w/2,.014),(x1,-w/2,.152),(x1,w/2,.152),(x0,w/2,.014)],
            (0,0,1),.020,a_coral,a_bone)
    for k,side in enumerate((-1,1)):
        p.xz([(x0+.0037,.003),(x1-.0012,.003),(x1-.0012,.152),(x0+.0037,.017)],side*(w/2)-.004,.008,a_rust,a_bone)
    for j in range(3):
        x=.107+j*.061
        def z(v): return .038+(v-x0)/(x1-x0)*.138
        p.prism([(x,-.119,z(x)),(x+.023,-.119,z(x+.023)),
                 (x+.022,.119,z(x+.022)),(x,.119,z(x))],(0,0,1),.003,a_bone)
    return p


def wave_fold(seed,width,height,face):
    p=MeshParts()
    points=[(-.50,0),(.50,0),(.50,.18),(.420,.25),(.330,.424),(.200,.624),
            (.078,.770),(-.022,.892),(-.119,.975),(-.220,.916),(-.295,.726),
            (-.259,.554),(-.156,.469),(-.069,.522),(-.145,.394),(-.273,.314),
            (-.423,.157),(-.5,.165)]
    p.xz([(x*width,z*height) for x,z in points],-.016,.034,face,b_aqua)
    crest=[(-.287,.732),(-.222,.921),(-.119,.991),(-.012,.910),
           (.091,.796),(.241,.629),(.361,.445),(.433,.333),
           (.32,.358),(.181,.539),(.066,.66),(-.062,.786),(-.124,.792),(-.182,.762),
           (-.220,.651),(-.229,.598)]
    if seed%2==0:
        shade=b_foam
    else:
        shade=b_aqua
    p.xz([(x*width,z*height) for x,z in crest],.019,.005,shade)
    p.xz([(x*width,z*height) for x,z in crest],-.022,.004,shade)
    return p



def layered_rock(p,x,y,z,w,d,h,shade):
    ring=[(-.48,-.25),(-.28,-.49),(.24,-.43),(.48,-.10),
          (.44,.28),(.04,.49),(-.39,.30)]
    floor=[(x+w*u,y+d*v,z) for u,v in ring]
    p.prism(floor,(0,0,1),h*.36,shade,shore_rock_dark)
    low=[(x+w*(u*.89-.036),y+d*(v*.90+.034),z+h*.37) for u,v in ring]
    p.prism(low,(0,0,1),h*.33,shore_rock_dark if shade==shore_rock else shore_rock,b_aqua)
    top=[(x+w*(u*.62-.070),y+d*(v*.68+.057),z+h*.704) for u,v in ring]
    p.prism(top,(0,0,1),h*.25,shade,b_aqua)


def shell_on_sand(p,x,y,z,scale,shade):
    w,h=.134*scale,.056*scale
    card_xy(p,[(x-w*.60,y+.022*scale),(x-w*.46,y-.035*scale),(x,y-.047*scale),
               (x+w*.49,y-.025*scale),(x+w*.58,y+.017*scale),(x+w*.21,y+.038*scale),
               (x-w*.23,y+.040*scale)],z,hue_depth(scale),shade,b_foam)
    for i in range(5):
        x0=x-w*.43+w*.21*i
        q=[(x0,y-.029*scale,z+h*.16),(x0+.011*scale,y-.032*scale,z+h*.18),
           (x+(i-2)*.014*scale,y+.026*scale,z+h*.54)]
        sloped_paper(p,q,b_foam if i%2 else b_apricot)


def hue_depth(scale):
    return .008*scale


def rocky_point():
    p=MeshParts()
    layered_rock(p,-.147,-.007,.012,.373,.273,.128,shore_rock)
    layered_rock(p,.115,.072,.0138,.263,.219,.082,b_teal)
    layered_rock(p,.215,-.068,.013,.181,.147,.109,shore_rock_dark)
    for j,(x,y) in enumerate(((-.270,.10),(-.127,.131),(.203,.130))):
        plant_leaf(p,x,.023,y,.082,.13+j*.017,b_ocean if j%2 else park_paper)
    shell_on_sand(p,-.015,.146,.016,.72,b_apricot)
    return p


def fishing_pier():
    p=MeshParts()
    for j in range(9):
        y=-.228+.047*j
        p.box((-.004,y,.085),(.345+.020*int(j<2),.043,.018),
              street_paving if j%2 else brick_lip)
    for x,y,h in [(-.152,-.202,.145),(.15,-.202,.147),(-.149,-.053,.160),(.151,-.055,.156),
                  (-.142,.112,.162),(.144,.117,.165)]:
        p.box((x,y,h*.51),(.022,.022,h),b_sienna)
    for j,x in enumerate((-.156,.155)):
        p.box((x,-.045,.133+j*.003),(.018,.335,.017),cream_paper)
    p.box((-.002,.193,.048),(.243,.114,.036),brick_paper)
    p.box((-.002,.161,.068),(.229,.105,.025),cream_paper)
    for j,(x,y) in enumerate(((-.089,.007),(.075,.091))):
        little_cylinder(p,x,y,.098,.035+.007*j,.053,b_sienna,b_amber)
        little_cylinder(p,x,y,.151,.037+.007*j,.008,b_amber)
    return p


def umbrella(p,x,y,scale,shade):
    p.box((x,y,.132*scale),(.019*scale,.020*scale,.235*scale),cream_paper)
    little_cylinder(p,x,y,.015,.058*scale,.018,shore_rock)
    for i in range(10):
        q=i*TAU/10
        b=q+TAU/10-.013
        prev=(x+.115*scale*math.cos(q),y+.092*scale*math.sin(q),.216*scale)
        nextp=(x+.115*scale*math.cos(b),y+.092*scale*math.sin(b),.217*scale)
        sloped_paper(p,[(x,y,.283*scale),prev,nextp],shade if i%2==0 else cream_paper,b_foam)
    little_cylinder(p,x,y,.283*scale,.011*scale,.014,cream_paper)


def little_beach():
    p=MeshParts()
    umbrella(p,-.141,.043,1.06,b_red)
    umbrella(p,.112,-.092,.78,b_amber)
    for j,(x,y) in enumerate(((-.166,-.071),(.005,.098),(.201,.057))):
        p.box((x,y,.018),(.069,.119,.008),(b_tide,b_red,b_ocean)[j])
        for sign in (-1,1):
            p.box((x,y+sign*.041,.024+j*.0002),(.065,.011,.003),b_foam)
    shell_on_sand(p,.03,-.028,.017,.75,b_apricot)
    shell_on_sand(p,.237,-.018,.018,.61,b_amber)
    plant_leaf(p,.247,.017,.099,.093,.193,park_paper)
    return p


def low_lighthouse():
    p=MeshParts()
    layered_rock(p,0,.008,.013,.379,.253,.082,shore_rock)
    sides=12
    radii=[.083,.075,.068,.061,.057]
    levels=[.066,.130,.226,.308,.362]
    for band,(l,h) in enumerate(zip(levels,levels[1:])):
        tint=b_red if band%2 else cream_paper
        loops=[]
        for radius,z in ((radii[band],l),(radii[band+1],h)):
            loops.append([(radius*math.cos(i*TAU/sides+.16),
                           radius*math.sin(i*TAU/sides+.16),z) for i in range(sides)])
        block=MeshParts()
        block.prism(loops[0],(0,0,1),h-l,tint,brick_lip)
        count=len(loops[0])
        for i,v in enumerate(loops[1]):
            block.verts[count+i]=Vector(v)
        offset=len(p.verts)
        p.verts.extend(block.verts)
        for face,i in zip(block.faces,block.indices):
            p.face(tuple(x+offset for x in face),block.materials[i])
    little_cylinder(p,0,0,.36,.075,.025,b_teal,cream_paper)
    little_cylinder(p,0,0,.382,.049,.060,warmglass,cream_paper)
    for i in range(5):
        a=TAU*i/5
        p.box((.050*math.cos(a),.05*math.sin(a),.414),(.012,.012,.071),b_teal)
    little_cylinder(p,0,0,.444,.070,.018,b_red)
    little_cylinder(p,0,0,.461,.043,.019,b_red,cream_paper)
    little_cylinder(p,0,0,.479,.018,.023,cream_paper)
    p.rect(-.032,.032,.104,.17,.077,.01,window_paper)
    p.rect(-.022,.023,.259,.298,.066,.007,window_glint)
    return p


def tidal_pools():
    p=MeshParts()
    data=[(-.126,.054,.157,.112,b_ocean),(.139,-.009,.117,.098,b_teal)]
    for i,(x,y,u,v,shade) in enumerate(data):
        poly=[(x+u*math.cos(j*TAU/20),y+v*math.sin(j*TAU/20)) for j in range(20)]
        card_xy(p,poly,.012+i*.001,.010,b_aqua)
        card_xy(p,[(x+(xx-x)*.79,y+(yy-y)*.72) for xx,yy in poly],.024+i*.001,.008,shade)
        for j in range(5):
            a=j*TAU/5+.2*i
            layered_rock(p,x+u*.93*math.cos(a),y+v*.85*math.sin(a),.02537+.00123*(j+i*5),.083,.056,.038+(j%3)*.013,
                         shore_rock if j%2 else shore_rock_dark)
    shell_on_sand(p,.063,.089,.018,.87,b_red)
    return p


def fishing_hut():
    p=MeshParts()
    p.box((0,.015,.036),(.450,.201,.028),street_paving)
    for x in (-.189,.18):
        p.box((x,-.075,.160),(.031,.027,.21),b_teal)
        p.box((x,.097,.166),(.028,.029,.227),b_teal)
    p.box((-.011,-.072,.158),(.343,.024,.213),cream_paper)
    wall_window(p,.037,.149,-.055,.072,.061,b_teal)
    p.rect(-.121,-.021,.078,.232,-.049,.013,brick_paper)
    sloped_paper(p,[(-.248,-.109,.271),(.238,-.109,.271),(.220,.018,.354),(-.218,.018,.354)],b_red,cream_paper)
    sloped_paper(p,[(-.214,.022,.354),(.218,.022,.354),(.232,.143,.282),(-.238,.143,.282)],b_sienna,cream_paper)
    p.rect(-.103,.094,.066,.084,.102,.089,brick_lip)
    for x,y in ((.247,.110),(-.236,.133)):
        little_cylinder(p,x,y,.016,.031,.052,brick_paper,b_foam,14)
        little_cylinder(p,x,y,.068,.0315,.010,b_amber)
    p.rect(-.187,.182,.140,.153,.083,.030,b_teal)
    for j,a in enumerate((-.028,.046)):
        p.rect(a-.02,a+.018,.128,.172,.087,.022,b_amber if j else b_red)
    return p


def saffron_reef():
    p=MeshParts()
    for i,(x,y,w,h) in enumerate(((-.218,-.008,.142,.112),(-.048,.067,.171,.218),(.128,.043,.129,.164),(.233,-.033,.115,.102))):
        layered_rock(p,x,y,.015,w,.107,.047,shore_rock if i%2 else shore_rock_dark)
        plant_leaf(p,x,.046,y-.014,w*.80,h,(b_red,b_tide,b_amber,b_ocean)[i])
    shell_on_sand(p,.071,-.102,.023,.82,b_red)
    return p


def driftwood_bank():
    p=MeshParts()
    for k,(x,y) in enumerate(((-.239,-.043),(.026,.087),(.235,.028))):
        layered_rock(p,x,y,.018,.149,.146,.086,shore_rock if k==0 else shore_rock_dark)
    p.xz([(-.273,.043),(-.233,.071),(.163,.046),(.243,.083),(.255,.075),
          (.171,.028),(-.081,.045),(-.248,.034)],.019,.056,brick_lip,cream_paper)
    for j,(x,y,h) in enumerate(((-.162,.052,.129),(-.040,.116,.192),(.235,.104,.142))):
        plant_leaf(p,x,.019,y,.079,h,park_paper if j%2 else b_ocean)
    little_cylinder(p,.294,.055,.016,.050,.025,b_red,cream_paper)
    little_cylinder(p,.294,.055,.041,.032,.029,b_amber)
    return p


def foam_bank(idx):
    p=MeshParts()
    if idx==7:
        return wave_fold(idx,.635,.217,b_teal)
    if idx==2:
        # A long shallow lip catches the light without hiding the shoreline.
        p.xz([(-.345,.006),(.346,.006),(.336,.062),(.214,.082),(.127,.137),(-.01,.164),
              (-.095,.119),(-.184,.081),(-.302,.064)],-.014,.031,b_tide,b_foam)
        p.xz([(-.265,.066),(-.194,.090),(-.091,.132),(-.012,.173),(.137,.147),
              (.215,.097),(.116,.122),(-.013,.143),(-.124,.098)],.019,.008,b_foam)
        return p
    return wave_fold(idx,.629 if idx==0 else .484,.284 if idx==0 else .145,b_ocean if idx==0 else b_tide)


ring("Inner groove | Paper Tide",needle_b_r,.0013,.0032,cyan_ink,rotor)
ring("Outer groove | Jump Cut",NEEDLE_R,.0020,.0026,ink,rotor)
phase_b = TAU*(TRACK_B_LAND-LAND_AT)/PERIOD
first_b=needle_b_angle+phase_b+RADIANS(8.5)

bands_a=[]
bands_b=[]
scored_by_sector=[[],[]]
a_marks=[]
b_marks=[]
a_layout=[
    ("Record shop with glass display",record_store,1.669,-.021,.041),
    ("Sidewalk coffee bar and outdoor chairs",sidewalk_cafe,1.717,.020,-.080),
    ("Skate park guardrail and paper bench",park_rails,1.714,-.011,.047),
    ("Pocket court and its painted hoop",playground,1.632,.002,-.049),
    ("News kiosk with delivery crates",news_and_crates,1.631,.021,.055),
    ("Sheltered street stop with route sign",transit_shelter,1.625,-.043,-.071),
    ("Panel van in the loading bay",delivery_van,1.562,.037,.19),
    ("Two row houses on a shared stoop",courtyard_houses,1.620,-.019,-.046),
]
b_layout=[
    ("Rock pool at the headland",rocky_point,.777,.004,-.075),
    ("Fishing pier with plank steps and barrels",fishing_pier,.804,.0,.095),
    ("Striped parasols at the dune beach",little_beach,.803,.018,-.20),
    ("Striped lighthouse and shale point",low_lighthouse,.756,-.031,.12),
    ("Two tidal pools and shell path",tidal_pools,.829,.013,-.037),
    ("Open fishing hut with tin roof",fishing_hut,.825,-.024,.084),
    ("Saffron and teal reef shelves",saffron_reef,.982,.023,.069),
    ("Driftwood bank and mooring float",driftwood_bank,.884,-.019,-.09),
]
for idx,(a_site,b_site) in enumerate(zip(a_layout,b_layout)):
    mark_a_start,mark_b_start=len(a_marks),len(b_marks)
    t_a=FIRST_SECTOR+idx*SECTOR_ARC
    part_a,key_a=city_ground(idx,t_a)
    a_name,a_build,a_rad,a_side,a_yaw=a_site
    structure=hinge(a_name,a_build(),rotor,t_a,a_rad,a_side,.019,a_yaw)
    if idx in (1,2):
        for vertex in structure.children[0].data.vertices:
            vertex.co.y *= .57 if idx==1 else .78
    stage_delay=1.127 if idx==0 else .409 if idx==1 else .104+.036*(idx%3)
    props_a=[(structure,stage_delay,.303+.034*(idx%2),.781)]
    if idx==2:
        ramp=hinge("Street launch bank 03",skate_ramp(idx),rotor,t_a,
                   1.219,.001,.017,-.02)
        props_a.append((ramp,.13,.32,.752))
    if idx in (0,4,5):
        for j in range(3):
            a=t_a+(j-1)*.084
            a_marks.append(curve(f"A crosswalk print {idx:02}.{j}",
                [polar(.931,a,.0018),polar(1.385,a+.016,.0018)],.0034,ink,parent=rotor))
    a_marks.append(ring(f"A groove pulse {idx:02}",1.856,.0021,.0021,ink,rotor,
                        length=SECTOR_ARC*(.17+.031*idx),start=t_a-SECTOR_ARC*.127))
    bands_a.append((part_a,key_a,props_a))
    t_b=first_b+idx*SECTOR_ARC
    part_b,key_b=coast_ground(idx,t_b)
    b_name,b_build,b_rad,b_side,b_yaw=b_site
    site=hinge(b_name,b_build(),rotor,t_b,b_rad,b_side,.019,b_yaw)
    at=.886 if idx==0 else .114+.043*(idx%3)
    props_b=[(site,at,.35+.037*(idx%2),.775)]
    if idx in (0,2,4,7):
        tide=hinge(f"Wave at the outer shore {idx+1:02}",foam_bank(idx),rotor,t_b,
                   1.367 if idx!=7 else 1.309, .011,.020,idx*.015-.047)
        props_b.append((tide,.158,.403,.778))
    if idx in (1,5):
        for j in range(3):
            az=t_b+(j-1)*.048
            b_marks.append(curve(f"B pier print {idx:02}.{j}",
                [polar(.852,az,.0021),polar(1.117,az+.004,.0021)],.0029,cyan_ink,parent=rotor))
    else:
        knots=[polar(shore_at(t_b)*.947+.115+.031*math.sin(k*.174+idx*.73),
                     t_b+(k/48-.5)*SECTOR_ARC*.72,.0019) for k in range(49)]
        b_marks.append(curve(f"B irregular contour {idx:02}",knots,.0031,cyan_ink,parent=rotor))
    bands_b.append((part_b,key_b,props_b))
    for side,new in enumerate((a_marks[mark_a_start:],b_marks[mark_b_start:])):
        scored_by_sector[side].append([(ob,ob.data.bevel_depth) for ob in new])



def islands(mesh):
    parent=list(range(len(mesh.vertices)))
    def leader(k):
        while parent[k]!=k:
            parent[k]=parent[parent[k]]
            k=parent[k]
        return k
    for e in mesh.edges:
        a,b=e.vertices
        parent[leader(a)]=leader(b)
    out={}
    for v in mesh.vertices:out.setdefault(leader(v.index),[]).append(v.index)
    return out.values()


def detail_fold(root,style):
    # Each cut piece keeps its full topology. The awnings hinge on the lintel,
    # the two gables fold towards their wall, and umbrellas close along their posts.
    mesh=next(ch for ch in root.children if ch.type=="MESH")
    mesh.shape_key_add(name="Built form")
    key=mesh.shape_key_add(name="Close roof and fittings while the supports stand")
    for ids in islands(mesh.data):
        vv=[mesh.data.vertices[i].co for i in ids]
        low=min(p.z for p in vv);top=max(p.z for p in vv)
        cx=sum(p.x for p in vv)/len(vv)
        cy=sum(p.y for p in vv)/len(vv)
        if style=="sunshades":
            mx,my,sc=(-.141,.043,1.06) if cx<-.018 else (.112,-.092,.78)
            if low<.202*sc or math.hypot(cx-mx,cy-my)>.122:continue
            for ix in ids:
                x,y,z=mesh.data.vertices[ix].co
                dist=math.hypot(x-mx,y-my)
                key.data[ix].co=(mx+(x-mx)*.09,my+(y-my)*.09,.271*sc+(z-.283*sc)*.20-dist*.93)
            continue
        if style=="tower":
            if top<.35 or low<.305:continue
            for ix in ids:
                x,y,z=mesh.data.vertices[ix].co
                key.data[ix].co=(x*.86,y*.86,.304+(z-.304)*.105)
            continue
        if style=="store":
            if low<.375:continue
            hinge_y,hinge_z,turn=-.06,.376,-1.41
        elif style=="cafe":
            if low<.313:continue
            hinge_y,hinge_z,turn=-.072*.57,.364,-1.25
        elif style=="stand":
            if low<.304:continue
            hinge_y,hinge_z,turn=-.074,.348,-1.38
        elif style=="stop":
            if low<.315:continue
            hinge_y,hinge_z,turn=-.073,.331,-1.36
        elif style=="hut":
            if low<.26:continue
            hinge_y,hinge_z,turn=.02,.354,-1.15 if cy>.02 else 1.15
        elif style=="houses":
            if low<(.269 if cx<0 else .345):continue
            hinge_y,hinge_z,turn=-.074,.278 if cx<0 else .347,-1.29
        else:continue
        sine,cosine=math.sin(turn),math.cos(turn)
        for ix in ids:
            x,y,z=mesh.data.vertices[ix].co
            dy,dz=y-hinge_y,z-hinge_z
            key.data[ix].co=(x,hinge_y+dy*cosine-dz*sine,hinge_z+dy*sine+dz*cosine)
    return key

detail_keys={}
for band,styles in ((bands_a,{0:"store",1:"cafe",4:"stand",5:"stop",7:"houses"}),
                    (bands_b,{2:"sunshades",3:"tower",5:"hut"})):
    for index,style in styles.items():
        root=band[index][2][0][0]
        detail_keys[root.name]=detail_fold(root,style)


def flat_piece(name,outline,fill,parent,y=0,detail=None):
    parts=MeshParts()
    parts.xz(outline,y-.013,.026,fill,a_bone)
    if detail:
        for k,(path,mat) in enumerate(detail):
            parts.xz(path,y+.014+k*.0011,.0008,mat)
            parts.xz([(x,z) for x,z in path],y-.0155-k*.0011,.0010,mat)
    return parts.build(name,paper,parent)


def leg_piece(name,length,w0,w1,tint,y,parent):
    profile=[(-w0,.006),(w0,0),(w0*.89,.36*length),(w1,.97*length),
             (.25*w1,1.055*length),(-w1,1.00*length),(-w1*1.08,.64*length)]
    stripe=[(-w0*.85,.022),(-w0*.66,.024),(-w1*.52,length*.95),(-w1*.88,length*.93)]
    ob=flat_piece(name,profile,tint,parent,detail=[(stripe,a_blu if tint==a_night else a_blue2)])
    return ob,length,y


def arm_piece(name,length,w0,w1,tint,y,parent):
    profile=[(-w0,0),(.37*w0,-.006),(w0,.016),(w1,length*.96),
             (.30*w1,length*1.025),(-w1,length*.979)]
    end=[(-w1*.75,length*.745),(w1*.92,length*.763),(w1,length*.949),(-w1*.55,length*.956)]
    return flat_piece(name,profile,tint,parent,detail=[(end,a_bone)]),length,y


skater=add_object("Skater | path on the rotating record",None,paper,rotor)
sk_fold=add_object("Skater | flat print rises at stylus",None,paper,skater)
board_root=add_object("Skateboard | pitch and landing",None,paper,sk_fold)
board=MeshParts()
deck_outline=[(-.305,-.048),(-.268,-.095),(-.137,-.098),(.178,-.098),
              (.285,-.074),(.310,-.015),(.307,.044),(.261,.091),(.120,.100),
              (-.148,.099),(-.258,.088),(-.304,.048)]
card_xy(board,deck_outline,.067,.026,a_coral,a_yellow)
card_xy(board,[(x*.927,y*.833) for x,y in deck_outline],.0935,.009,a_night,a_yellow)
for j in (-1,1):
    card_xy(board,[(.12*j-.021,-.072),(.12*j+.010,-.073),(.12*j+.038,.070),
                   (.12*j+.009,.071)],.104,.002,a_blue2)
board.build("Red and black paper skateboard deck",paper,board_root)
for x in (-.187,.187):
    bar=cylinder("Paper skateboard axle",.010,.205,(x,0,.040),machined,paper,board_root,18)
    bar.rotation_euler.x=math.pi/2
    for side in (-1,1):
        y=side*.100
        wheel=cylinder("Skateboard ochre wheel",.040,.027,(x,y,.041),a_yellow,paper,board_root,36,.004)
        wheel.rotation_euler.x=math.pi/2
        cap=cylinder("Skateboard wheel hub",.018,.004,(x,y+side*.0156,.041),a_blu,paper,board_root,24)
        cap.rotation_euler.x=math.pi/2

torso=add_object("Skater windbreaker bend",None,paper,sk_fold)
body_outline=[(-.121,.016),(-.143,.133),(-.124,.237),(-.056,.260),(.058,.254),
              (.125,.218),(.148,.095),(.157,.011),(.101,-.043),(-.087,-.034)]
inner_panel=[(-.104,.212),(-.055,.250),(.013,.210),(.042,.130),(.051,-.019),
             (-.087,-.021),(-.123,.031)]
shell_marks=[(inner_panel,a_blu),([(-.014,.205),(.007,.201),(.072,.042),(.045,.008)],a_yellow),
             ([(.074,.108),(.125,.113),(.132,.072),(.079,.064)],a_bone),
             ([(-.137,.058),(-.075,.062),(-.056,.029),(-.125,.018)],a_blue2),
             ([(-.077,.25),(-.031,.255),(.007,.214),(-.036,.212)],a_bone)]
flat_piece("Skater | screenprinted blue windbreaker",body_outline,a_blu,torso,detail=shell_marks)
flat_piece("Skater | rust neck scarf",[(-.041,.202),(.043,.212),(.053,.272),
                                    (.011,.305),(-.046,.287)],a_rust,torso,.004)
head_joint=add_object("Skater cap turn",None,paper,torso,(.021,0,.246))
head=[(-.082,.042),(-.090,.110),(-.042,.163),(.033,.174),(.083,.135),(.099,.091),
      (.125,.066),(.088,.048),(.081,.016),(.028,-.009),(-.046,.001)]
flat_piece("Skater | warm paper face",head,a_tan,head_joint,detail=[
    ([(-.068,.086),(-.021,.142),(.053,.122),(.074,.080),(.067,.031),(.022,.010),(-.042,.020)],a_skin_high),
    ([(.016,.101),(.097,.105),(.092,.070),(.027,.067),(.012,.078)],a_night),
    ([(.062,.034),(.095,.044),(.087,.026),(.069,.024)],a_rust)])
cap=[(-.090,.096),(-.097,.147),(-.058,.186),(.016,.205),(.074,.182),
     (.106,.144),(.157,.127),(.152,.110),(.083,.105),(-.017,.112)]
flat_piece("Skater | coral five-panel cap",cap,a_coral,head_joint,.007,detail=[
    ([(-.084,.15),(-.043,.183),(.002,.196),(.018,.150),(-.018,.114),(-.079,.115)],a_rust),
    ([(.026,.151),(.057,.147),(.066,.132),(.034,.131)],a_yellow)
])

legs=[]
arms=[]
for side in (-1,1):
    sidey=.042*side
    legs.append((
        leg_piece(f"{side} skater trouser thigh",.212,.060,.049,a_night if side<0 else a_tar,sidey,sk_fold),
        leg_piece(f"{side} skater trouser shin",.214,.051,.033,a_night if side<0 else a_tar,sidey+.002,sk_fold),
        flat_piece(f"{side} skater paper sneaker",[(-.076,-.009),(-.067,.034),(.012,.038),
                   (.045,.012),(.101,.007),(.104,-.017),(-.075,-.021)],
                   a_bone,sk_fold,detail=[
                   ([(-.071,-.018),(.099,-.017),(.096,-.028),(-.066,-.028)],a_blue2),
                   ([(-.064,.009),(-.047,.015),(.009,-.004),(-.027,-.010)],a_coral)])
    ))
    sidey=.086*side
    arms.append((
        arm_piece(f"{side} skater jacket upper sleeve",.179,.045,.030,a_blu,sidey,sk_fold),
        arm_piece(f"{side} skater folded sleeve cuff",.164,.034,.025,a_blu,sidey+.002,sk_fold),
        flat_piece(f"{side} skater cutout hand",[(-.036,-.010),(-.031,.032),
                   (-.013,.051),(.009,.042),(.031,.033),(.036,.000),(.014,-.013)],
                   a_tan,sk_fold)
    ))


def subtree_mesh(root):
    result=[]
    pending=list(root.children)
    while pending:
        current=pending.pop()
        if current.type=="MESH":result.append(current)
        pending.extend(current.children)
    return result


skater_meshes=subtree_mesh(skater)


def p2(x,z): return Vector((x,z))


def joint_ik(origin,tip,l1,l2,bend):
    delta=tip-origin
    d=min(l1+l2-.0015,max(abs(l1-l2)+.0015,delta.length))
    axis=delta.normalized() if delta.length>.0001 else p2(0,-1)
    along=(d*d+l1*l1-l2*l2)/(2*d)
    bulge=math.sqrt(max(.00001,l1*l1-along*along))
    return origin+axis*along+p2(-axis.y,axis.x)*bulge*bend


def key_location(obj,where,f):
    obj.location=where
    obj.keyframe_insert(data_path="location",frame=f)


def key_rotation(obj,angles,f):
    obj.rotation_euler=angles
    obj.keyframe_insert(data_path="rotation_euler",frame=f)


def key_scale(obj,scale,f):
    obj.scale=scale
    obj.keyframe_insert(data_path="scale",frame=f)


def move_limb(piece,start,end,f):
    ob,base,y=piece
    delta=end-start
    key_location(ob,(start.x,y,start.y),f)
    key_rotation(ob,(0,math.atan2(delta.x,delta.y),0),f)
    key_scale(ob,(1,1,max(.001,delta.length)/base),f)


def turn2(p,tilt):
    c,s=math.cos(tilt),math.sin(tilt)
    return p2(p.x*c+p.y*s,p.y*c-p.x*s)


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


SKATE_START=LAND_AT+(10.5/360.)*PERIOD
SKATE_LIFT=3.408
SKATE_LAND=4.122
SKATE_PATH=[
    (0,-22,1.47),(.38,-49,1.374),(.68,-61,1.27),(1.16,-70,1.123),
    (1.52,-76,1.161),(2.014,-83,1.200),(2.33,-112,1.130),
    (2.70,-147,1.201),(3.07,-166,1.260),(3.62,-187,1.197),
    (4.17,-221,1.274),(4.46,-238,1.34),(4.70,-251,1.392),(5.05,-267,1.41)
]


def shot_coords(angle,rad,z,spin):
    a=RADIANS(angle)-spin
    return (rad*math.cos(a),rad*math.sin(a),z)


def skater_pose(t,spin,frame):
    age=t-SKATE_START
    up=eased((age-.024)/.50)
    sink=eased((t-(LIFT_AT-.33))/.57)
    rise=up*(1-sink)
    active=age>.022 and t<LIFT_AT+.238
    for ob in skater_meshes:
        set_hidden(ob,active,frame)
    path_age=min(max(age,0),SKATE_PATH[-1][0])
    angle,radius=smoothpath(SKATE_PATH,path_age)
    arc=eased((t-(SKATE_LIFT-.24))/.24)*(1-eased((t-SKATE_LAND)/.15))
    air=max(0.,min(1.,(t-SKATE_LIFT)/(SKATE_LAND-SKATE_LIFT)))
    airborne=(math.sin(math.pi*air)**1.07 if 0.<air<1. else 0.)
    hang=.433*airborne
    dip=eased((t-(SKATE_LIFT-.235))/.205)*(1-eased((t-SKATE_LIFT)/.23))
    landing=.080*math.sin(math.pi*max(0.,min(1.,(t-SKATE_LAND)/.31)))
    z=.019+(.068*arc*(1-air))+hang
    if not active: z=.018
    # The paper limbs rise as a silhouette, then bear weight independently.
    key_location(skater,shot_coords(angle,radius,z,spin),frame)
    h_turn=angle-90+17+14*math.sin(age*2.13)+(-20*airborne)+12*eased((age-2.85)/.43)
    key_rotation(skater,(0,0,RADIANS(h_turn)-spin),frame)
    key_rotation(sk_fold,(math.pi*.5*(1-rise),.078*rise*math.sin(age*4.2),0),frame)
    pitch=RADIANS(-18)*dip+RADIANS(18)*airborne*math.sin(air*TAU+.8)
    deck_roll=RADIANS(12)*airborne*math.sin(air*math.pi*1.16)
    key_rotation(board_root,(deck_roll,pitch,0),frame)

    pushes=0.
    push_pull=0.
    for onset in (.49,1.09):
        x=max(0.,min(1.,(age-onset)/.32))
        pushes=max(pushes,math.sin(math.pi*x)**1.25)
        push_pull+=math.sin(math.pi*x)
    hip=p2(-.006+.121*push_pull+.10*airborne+.032*landing,
           .427-.098*dip-.096*airborne-.53*landing-.037*pushes)
    lean=.145+.49*pushes-.385*airborne+.38*dip+.26*landing
    key_location(torso,(hip.x,0,hip.y),frame)
    key_rotation(torso,(0,lean,.045*math.sin(age*5.9)),frame)
    key_rotation(head_joint,(0,-lean*.59+.14*airborne,-.17+.16*math.sin(age*4.1)),frame)
    for i,(thigh,shin,shoe) in enumerate(legs):
        side=(-1,1)[i]
        foot=turn2(p2(.145*side,.127),pitch)
        if side<0:
            foot=p2(foot.x-.172*pushes,foot.y-.091*pushes)
        high_leg=p2(hip.x+.055*side,hip.y-.013)
        knee=joint_ik(high_leg,foot,.214,.215,1 if side<0 else .91)
        move_limb(thigh,high_leg,knee,frame)
        move_limb(shin,knee,foot,frame)
        key_location(shoe,(foot.x,.043*side,foot.y),frame)
        key_rotation(shoe,(deck_roll,pitch-.11*pushes*int(side<0),0),frame)
    for i,(upper,fore,hand) in enumerate(arms):
        side=(-1,1)[i]
        shoulder=hip+turn2(p2(.09*side,.213),lean)
        counter=side*(.11*math.sin(age*8.8)+.178*airborne+.11*dip)
        desc=.228-.212*airborne-.053*dip+.023*pushes
        hand_target=shoulder+p2(counter-.085*pushes*side, -desc+side*.082*airborne)
        elbow=joint_ik(shoulder,hand_target,.176,.161,-side*.94)
        move_limb(upper,shoulder,elbow,frame)
        move_limb(fore,elbow,hand_target,frame)
        key_location(hand,(hand_target.x,side*.089,hand_target.y),frame)
        key_rotation(hand,(0,math.atan2(hand_target.x-elbow.x,hand_target.y-elbow.y),0),frame)


manta=add_object("Paper manta | path above the record",None,paper,rotor)
manta_body=add_object("Paper manta | central folded spine",None,paper,manta)
manta_shell=MeshParts()
outline=[(-.406,0),(-.295,-.102),(-.109,-.177),(.205,-.149),(.358,-.085),
         (.441,-.031),(.27,.006),(.433,.054),(.345,.096),(.188,.158),(-.127,.174),(-.307,.093)]
card_xy(manta_shell,outline,-.019,.035,b_red,b_foam)
sloped_paper(manta_shell,[(-.383,0,.017),(.337,-.081,.017),(.282,0,.085),(-.10,0,.112)],b_sienna)
sloped_paper(manta_shell,[(-.379,.003,.019),(-.102,.002,.114),(.283,.002,.087),(.342,.091,.018)],b_apricot,b_foam)
sloped_paper(manta_shell,[(-.249,-.125,.018),(.134,-.155,.018),(.243,-.057,.032),(-.103,-.041,.067)],b_red)
sloped_paper(manta_shell,[(-.225,.130,.020),(-.097,.048,.061),(.239,.060,.036),(.138,.151,.02)],b_apricot)
for side in (-1,1):
    y=.106*side
    card_xy(manta_shell,[(.209,y),(.241,y+.020),(.276,y+.003),(.249,y-.019)],
            .025,.010,a_night)
    card_xy(manta_shell,[(.245,y+.003),(.250,y+.009),(.260,y+.004),(.254,y-.005)],
            .036,.005,b_foam)
manta_shell.build("Manta folded head and vermilion spine",paper,manta_body,(0,0,0))

wing_roots=[]
outer_roots=[]
for side in (-1,1):
    wing=add_object("Manta near wing" if side<0 else "Manta far wing",None,paper,manta_body,(0,.107*side,0))
    wing_roots.append((side,wing))
    outline=[(-.292,0),(.282,0),(.159,.209),(.049,.372),(-.144,.389),(-.259,.225)]
    slab=MeshParts()
    card_xy(slab,[(x,y*side) for x,y in outline],-.017,.027,b_red,b_foam)
    sloped_paper(slab,[(-.277,0,.013),(.267,0,.012),(.041,.364*side,.029),(-.056,.221*side,.067)],b_apricot)
    sloped_paper(slab,[(-.292,0,.013),(-.060,.228*side,.062),(-.150,.380*side,.026),(-.252,.228*side,.012)],b_sienna)
    card_xy(slab,[(-.213,.106*side),(-.159,.142*side),(.092,.233*side),(.062,.248*side),(-.173,.178*side)],
            .027,.007,b_foam)
    slab.build(f"Manta inner origami leaf {side}",paper,wing)
    outer=add_object(f"Manta outer wing hinge {side}",None,paper,wing,(-.002,.356*side,.013))
    outer_roots.append((side,outer))
    q=MeshParts()
    card_xy(q,[(.080,-.02*side),(.043,.098*side),(-.027,.214*side),(-.147,.328*side),
               (-.241,.247*side),(-.240,.121*side),(-.148,-.019*side)],
              -.014,.024,b_sienna,b_foam)
    sloped_paper(q,[(.070,-.020*side,.012),(-.147,.317*side,.011),(-.054,.148*side,.064)],b_red,b_foam)
    sloped_paper(q,[(-.234,.240*side,.012),(-.148,.316*side,.012),(-.054,.148*side,.064)],b_apricot,b_foam)
    card_xy(q,[(-.149,.290*side),(-.205,.247*side),(-.132,.191*side),(.057,.003*side),(.031,.081*side)],
            .013,.007,b_apricot)
    q.build(f"Manta folded wing tip {side}",paper,outer)

tail_a=add_object("Manta tail root crease",None,paper,manta_body,(-.359,0,0))
tail_b=add_object("Manta tail secondary crease",None,paper,tail_a,(-.260,0,0))
ta=MeshParts()
card_xy(ta,[(.034,-.026),(.038,.025),(-.117,.017),(-.273,.014),(-.279,-.013),(-.116,-.018)],-.009,.024,b_apricot,b_foam)
ta.build("Manta flexible tail root",paper,tail_a)
tb=MeshParts()
card_xy(tb,[(.023,-.014),(.022,.015),(-.263,.020),(-.299,-.016),
            (-.210,-.004),(-.047,-.012)],-.008,.017,b_red,b_foam)
tb.build("Manta flexible tail tip",paper,tail_b)
manta_meshes=subtree_mesh(manta)
MANTA_START=TRACK_B_LAND+(8.5/360)*PERIOD
MANTA_PATH=[
    (0,-22,1.31,.031),(.31,-39,1.23,.082),(.59,-58,1.098,.237),
    (.96,-83,1.019,.448),(1.35,-104,1.156,.624),(1.83,-124,1.055,.741),
    (2.25,-151,1.108,.544),(2.68,-176,1.089,.289),(3.12,-198,1.219,.421),
    (3.58,-225,1.088,.645),(4.10,-253,.952,.765),(4.48,-285,1.058,.594),
    (4.88,-305,1.034,.314),(5.32,-320,1.135,.055),(5.58,-334,1.14,.019)
]


def manta_pose(t,spin,frame):
    age=t-MANTA_START
    az,r,z=smoothpath(MANTA_PATH,min(max(0.,age),5.58))
    fold_in=eased((age-.035)/.63)
    fold_out=eased((age-4.975)/.539)
    extent=fold_in*(1-fold_out)
    visible=.02<age<5.51
    for ob in manta_meshes:
        set_hidden(ob,visible,frame)
    beat_phase=(t-TRACK_B_LAND)*TAU/(60/124.48*2)
    clearance=.59*trigger_hold(t,9.78,.27,11.22,.48)+.39*trigger_hold(t,12.35,.31,13.11,.26)
    key_location(manta,shot_coords(az,r,z+clearance,spin),frame)
    yaw=RADIANS(az-90+12+18*math.sin(age*1.62))-spin
    key_rotation(manta,(extent*(.19*math.sin(age*2.86)+.081*math.sin(beat_phase)),
                        -extent*(.20*math.sin(age*3.69))+.37*(1-extent),
                        yaw),frame)
    key_rotation(manta_body,(0,-.079*extent*math.cos(beat_phase),0),frame)
    for side,obj in wing_roots:
        origami=2.99*(1-extent)
        flying=extent*(.49*math.sin(beat_phase+side*.45)+.128*math.cos(age*3.1)+.16)
        key_rotation(obj,(side*(origami+flying),0,side*.06*extent*math.sin(beat_phase)),frame)
    for side,obj in outer_roots:
        uplift=eased((age-.16)/.51)*(1-fold_out)
        key_rotation(obj,(-side*(2.63*(1-uplift)+uplift*.32*math.sin(beat_phase-.78+side*.35)),
                          0,0),frame)
    key_rotation(tail_a,(0,.78*(1-extent)+extent*.20*math.sin(beat_phase*.89-.72),
                         extent*.30*math.sin(age*4.76)),frame)
    key_rotation(tail_b,(0,.71*(1-extent)+extent*.25*math.sin(beat_phase*.89-1.6),
                         extent*.28*math.sin(age*4.76-.98)),frame)


chips_a=[]
chips_b=[]
for i in range(14):
    seed=MeshParts()
    size=.025+.014*(i%4)
    card_xy(seed,[(-size,.0),(-size*.30,-size*.27),(size,.006),
                  (size*.27,size*.27)],0,.009,a_yellow if i%3!=1 else a_coral)
    chips_a.append(seed.build(f"Paper skate fleck {i+1:02}",paper,rotor))
for i in range(9):
    chip=MeshParts()
    size=.027+.007*(i%4)
    card_xy(chip,[(-1.6*size,-.005),(-.40*size,.022),(1.36*size,.008),
                  (.63*size,-.021),(-.12*size,-.018)],0,.008,b_foam if i%3 else b_aqua)
    chips_b.append(chip.build(f"Manta wake paper curl {i+1:02}",paper,rotor))


def lively_particles(t,rot,frame):
    for i,ob in enumerate(chips_a):
        onset=SKATE_LIFT if i<7 else SKATE_LAND+.012
        life=t-onset-.015*(i%7)
        active=0<life<.47
        set_hidden(ob,active,frame)
        x=max(0.,min(1.,life/.47))
        angle,rad=smoothpath(SKATE_PATH,onset-SKATE_START)
        angle+=(1 if i%2 else -1)*(3+(i%7)*2)*x
        rad+=.17*x*math.sin(i*2.181)
        up=(.073+.106*(i%4)/4)*max(0.,math.sin(x*math.pi))
        key_location(ob,shot_coords(angle,rad,.025+up+(.037 if i<7 else 0),rot),frame)
        key_rotation(ob,(i*1.89+x*3.75,x*2.1,RADIANS(angle)-rot),frame)
        keyed=math.sqrt(max(.0001,math.sin(x*math.pi)))
        key_scale(ob,(keyed,keyed,keyed),frame)
    age=t-MANTA_START
    for i,ob in enumerate(chips_b):
        trail=.18+.055*i
        az,r,z=smoothpath(MANTA_PATH,max(0,age-trail))
        active=.40<age-trail<5.2
        set_hidden(ob,active,frame)
        offset=(-.5+i%3*.5)*.148*(.65+i*.051)
        r+=offset
        wobble=.028+.030*max(0.,math.sin(age*9.3-i*.78))
        key_location(ob,shot_coords(az,r,wobble,rot),frame)
        key_rotation(ob,(.07*math.sin(age*9.2+i),0,RADIANS(az-90)-rot),frame)
        amp=(.80+.16*math.sin(age*8.2-i))*trigger_hold(age-trail,.40,.19,4.90,.30)
        key_scale(ob,(amp,amp,amp),frame)




# Interactions are positioned on the recorded path at the frame the skater or ray reaches them.
def spin_at(t):
    pre=min(1.,t/LAND_AT)
    return .32-.32*pre*pre-TAU*max(0.,t-LAND_AT)/PERIOD


def groove_read(theta,begin,needle_az):
    waiting=(theta+spin_at(begin)-needle_az)%TAU
    return begin+waiting*PERIOD/TAU


def trigger_hold(t,start,up,stop,down):
    return eased((t-start)/up)*(1-eased((t-stop)/down))


def close_track_a(t):
    return 1-eased((t-(LIFT_AT-.23))/.52)


def gate_panel(idx):
    p=MeshParts()
    if idx%3==0:
        outline=[(-.089,.023),(-.116,.102),(-.048,.224),(.066,.203),(.099,.089),(.056,.015)]
        hue=a_coral
    elif idx%3==1:
        outline=[(-.101,.028),(-.090,.136),(.003,.221),(.103,.140),(.093,.032)]
        hue=a_yellow
    else:
        outline=[(-.111,.055),(-.113,.171),(-.080,.197),(.093,.194),(.104,.142),
                 (.104,.076),(.066,.044)]
        hue=a_blu
    p.xz(outline,-.012,.024,hue,a_bone)
    arrow=[(-.079,.098),(-.025,.138),(-.043,.160),(.067,.127),(.010,.076),(.022,.107),(-.064,.068)]
    for y in (-.016,.013):
        p.xz(arrow,y,.003,a_bone)
    p.rect(-.016,.016,.000,.044,-.016,.032,a_rust)
    return p


def street_gate_anchor(idx):
    p=MeshParts()
    p.rect(-.136,.136,.001,.031,-.037,.074,a_night,a_bone)
    p.rect(-.116,.118,.030,.049,-.034,.065,a_rust,a_bone)
    p.rect(-.078,.082,.050,.060,-.026,.052,a_yellow)
    return p


marks_a=[]
for i,touch in enumerate((2.235,3.038)):
    az,rr=smoothpath(SKATE_PATH,touch-SKATE_START)
    theta=RADIANS(az)-spin_at(touch)
    r=rr+.267+(.012 if i%2 else 0)
    parent=add_object(f"Skate route marker {i+1:02}",None,paper,rotor,polar(r,theta,.017))
    parent.rotation_euler.z=theta+math.pi/2
    stand=street_gate_anchor(i).build(f"Road marker grounded tab {i+1:02}",paper,parent)
    bracket=add_object(f"Marker bend hinge {i+1:02}",None,paper,parent,(0,0,.058))
    flap=gate_panel(i).build(f"Reflective paper paddle {i+1:02}",paper,bracket)
    born=max(LAND_AT+.26,groove_read(theta,LAND_AT,NEEDLE_ANGLE)+.083)
    marks_a.append((touch,born,stand,bracket,flap))


def bird_body(idx):
    p=MeshParts()
    outline=[(-.129,-.013),(-.070,-.043),(.033,-.054),(.091,-.029),
             (.133,-.002),(.092,.024),(.035,.053),(-.074,.042)]
    card_xy(p,outline,-.008,.027,a_blu if idx==1 else a_asphalt,a_bone)
    sloped_paper(p,[(-.097,-.037,.015),(.089,-.024,.017),(.102,0,.042),(-.040,.001,.053)],
                   a_blue2 if idx!=2 else a_bone)
    sloped_paper(p,[(-.096,.037,.014),(-.040,.002,.054),(.102,.001,.043),(.086,.025,.016)],a_blu)
    card_xy(p,[(.111,-.013),(.162,-.001),(.108,.016)],.003,.015,a_yellow)
    for side in (-1,1):
        card_xy(p,[(.090,.014*side),(.101,.017*side),(.104,.009*side),(.094,.007*side)],.025,.007,a_night)
    card_xy(p,[(-.104,-.022),(-.176,-.036),(-.157,.011),(-.182,.038),(-.104,.026)],
            -.002,.012,a_night,a_blue2)
    return p


def bird_wing(side,idx):
    p=MeshParts()
    outline=[(-.075,0),(.067,0),(.063,.079),(.018,.152),(-.070,.199),
             (-.112,.167),(-.127,.119),(-.112,.055)]
    card_xy(p,[(x,y*side) for x,y in outline],-.010,.017,a_night if idx!=1 else a_blu,a_bone)
    card_xy(p,[(-.042,.025*side),(.048,.031*side),(.010,.119*side),(-.096,.159*side),
               (-.089,.089*side)],.008,.008,a_blue2,a_bone)
    card_xy(p,[(-.072,.117*side),(-.098,.158*side),(-.071,.174*side),(-.030,.143*side)],
            .017,.004,a_bone)
    return p


birds=[]
for idx in range(3):
    lift=SKATE_LAND+.045+idx*.093
    az,r=smoothpath(SKATE_PATH,lift-SKATE_START)
    theta=RADIANS(50.5+idx*5.5)
    az=math.degrees(theta+spin_at(lift))
    body=add_object(f"Paper pigeon in the street {idx+1:02}",None,paper,rotor)
    central=bird_body(idx).build(f"Pigeon printed body {idx+1:02}",paper,body)
    wing_rig=[]
    for side in (-1,1):
        wing=add_object(f"Pigeon hinge {idx+1:02}.{side}",None,paper,body,(-.009,.025*side,.009))
        bird_wing(side,idx).build(f"Pigeon feather cutout {idx+1:02}.{side}",paper,wing)
        wing_rig.append((side,wing))
    born=groove_read(theta,LAND_AT,NEEDLE_ANGLE)+.24
    birds.append((body,wing_rig,subtree_mesh(body),idx,lift,min(1.763,r+.435+idx*.034),theta,az,born))


def sailboat_details():
    p=MeshParts()
    edge=[(-.256,-.023),(-.149,-.092),(.125,-.091),(.258,-.032),
          (.284,.002),(.233,.056),(.080,.085),(-.146,.080),(-.244,.040)]
    card_xy(p,edge,.008,.038,b_sienna,b_foam)
    card_xy(p,[(x*.886,y*.793) for x,y in edge],.047,.010,b_amber,b_foam)
    p.rect(-.175,.177,.014,.024,.083,.012,b_foam)
    p.rect(-.014,.014,.043,.096,-.013,.024,b_amber)
    p.rect(-.182,-.103,.054,.095,-.038,.069,b_red)
    return p


def drifting_sails():
    p=MeshParts()
    p.rect(-.016,.019,.071,.452,-.012,.023,b_amber)
    p.xz([(-.014,.415),(-.107,.307),(-.178,.151),(-.020,.129),(-.007,.196)],
         -.011,.023,b_foam,b_aqua)
    p.xz([(-.140,.206),(-.111,.245),(-.013,.268),(-.016,.228)],.015,.004,b_red)
    p.xz([(-.140,.207),(-.111,.244),(-.013,.267),(-.016,.227)],-.017,.005,b_red)
    p.xz([(.011,.347),(.122,.218),(.154,.144),(.012,.129)],
         -.014,.029,b_red,b_foam)
    p.xz([(.017,.426),(.097,.398),(.014,.389)],-.007,.018,b_amber)
    return p


BOAT_WAKE=10.36
boat_a,boat_r,_=smoothpath(MANTA_PATH,BOAT_WAKE-MANTA_START)
boat_a-=5.6
boat_theta=RADIANS(boat_a)-spin_at(BOAT_WAKE)
boat_ratio=min(1.266,boat_r+.154)
b_birth=groove_read(boat_theta,TRACK_B_LAND,needle_b_angle)+.735
boat=add_object("Harbor sailboat | rides the manta wake",None,paper,rotor,polar(boat_ratio,boat_theta,.017))
boat.rotation_euler.z=boat_theta+math.pi/2
b_hull=sailboat_details().build("Painted hull and slender paper mast",paper,boat)
b_sail_control=add_object("Two sails | luff hinge",None,paper,boat,(0,0,0))
b_sail=drifting_sails().build("Coral and ivory wind-filled sails",paper,b_sail_control)
boat_mesh=subtree_mesh(boat)


def fish_shape(idx):
    palette=(b_amber,b_red,b_tide,b_apricot)
    picked=palette[idx%len(palette)]
    p=MeshParts()
    points=[(-.102,.004),(-.026,.046),(.047,.050),(.110,.026),(.139,.003),
            (.101,-.024),(.031,-.053),(-.036,-.042)]
    p.xz(points,-.010,.022,picked,b_foam)
    p.xz([(-.070,.004),(.009,.043),(.083,.031),(.021,.004)],.014,.006,b_foam)
    p.xz([(-.071,.005),(.007,-.040),(.103,-.017),(.031,.004)],-.016,.006,picked)
    for y in (-.018,.021):
        p.xz([(.085,.019),(.096,.016),(.101,.007),(.088,.007)],y,.003,a_night)
    tail=MeshParts()
    tail.xz([(.039,0),(-.064,.058),(-.087,.040),(-.052,0),(-.091,-.045),(-.063,-.057),(.040,-.008)],
            -.009,.015,picked,b_foam)
    return p,tail


fish=[]
for idx,leap in enumerate((10.52,10.70,10.93,11.112)):
    prev_az,prev_r,_=smoothpath(MANTA_PATH,leap-MANTA_START-.185)
    root=add_object(f"Wake fish jump {idx+1:02}",None,paper,rotor)
    body,fin=fish_shape(idx)
    shape=body.build(f"Fish folded body {idx+1:02}",paper,root)
    tail=add_object(f"Fish tail fold {idx+1:02}",None,paper,root,(-.086,0,.002))
    fin.build(f"Fish two forked tail leaves {idx+1:02}",paper,tail)
    fish.append((root,tail,subtree_mesh(root),idx,leap,prev_az,min(1.45,prev_r+[.018,.168,.238,.071][idx])))


reef_fans=[]
for idx,when in enumerate((8.72,9.34,10.12,11.56)):
    origin_az,origin_r,_=smoothpath(MANTA_PATH,when-MANTA_START-.2)
    origin_az+=(-5 if idx%2 else 12)
    theta=RADIANS(origin_az)-spin_at(when)
    root=add_object(f"Reef hinge at wave front {idx+1:02}",None,paper,rotor,polar(.91+idx%2*.108,theta,.018))
    root.rotation_euler.z=theta+math.pi/2
    pieces=[]
    for j in range(4):
        x=(j-1.5)*.068
        blade=add_object(f"Reef paper fan leaf {idx+1:02}.{j}",None,paper,root,(x,0,.012))
        head=.146+.072*math.sin((j+.3)*math.pi/4)
        face=MeshParts()
        outline=[(-.022,0),(.020,0),(.038,head*.63),(.014,head*.96),(-.012,head),
                 (-.042,head*.58)]
        face.xz(outline,-.008,.019,(b_red,b_amber,b_tide,b_ocean)[(j+idx)%4],b_foam)
        face.xz([(-.007,.028),(.005,.030),(.002,head*.84),(-.006,head*.72)],.013,.004,b_foam)
        leaf=face.build(f"Coral colored reef sliver {idx+1:02}.{j}",paper,blade)
        pieces.append((blade,leaf,j))
    reef_fans.append((root,pieces,when))


def stage_interactions(t,spin,frame):
    for i,(touch,born,stand,bracket,flap) in enumerate(marks_a):
        form=eased((t-born)/.24)*close_track_a(t)
        duration=t-touch
        kick=max(0.,duration)
        drive=eased(kick/.15)*(1-eased((kick-.52)/.55))
        flick=(.24*math.sin(kick*25.)*math.exp(-kick*4.1)) if duration>0 else 0
        pitch=-math.pi*.5*(1-form)+form*(.72*(1-drive)+flick)
        key_rotation(bracket,(pitch,form*.11*math.sin(kick*12),form*(.88*drive+flick)*(-1 if i%2 else 1)),frame)
        plate=.011+.989*eased(form/.32)
        key_scale(stand.parent,(plate,plate,.08+.92*eased(form/.44)),frame)
        set_hidden(stand,form>.023,frame)
        set_hidden(flap,form>.023,frame)

    ramp=bpy.data.objects.get("Street launch bank 03 | paper crease")
    if ramp:
        press=trigger_hold(t,SKATE_LIFT-.29,.19,SKATE_LIFT-.037,.060)
        free=max(0,t-SKATE_LIFT)
        snap=.17*math.sin(free*23.)*math.exp(-free*6.9)
        ramp.rotation_euler.y= .158*press-snap
        ramp.keyframe_insert(data_path="rotation_euler",index=1,frame=frame)

    for root,rig,children,i,lift,r,theta,az,born in birds:
        time=t-lift
        fly=max(0.,min(1.,time/(1.43-.081*i)))
        active=t>born and t<lift+1.62-.06*i
        for child in children:
            set_hidden(child,active,frame)
        if time<=0:
            pos=polar(r,theta,.021+.041*eased((t-born)/.27))
            heading=theta+math.pi/2+.43*i
            spread=.07*math.sin(t*3.3+i)
            flap=0
        else:
            world=az+(59+9*i)*eased(fly*.91)+14.5*math.sin(fly*math.pi)*(i-1)
            flight_radius=r+.039*eased(fly/.40)-.245*eased((fly-.45)/.55)+.032*math.sin(fly*TAU+i)
            land_time=1.43-.081*i
            world-=360/PERIOD*max(0,time-land_time)
            flight_radius-=.445*eased((fly-.44)/.54)
            z=.047+(.59+.103*i)*max(0.,math.sin(fly*math.pi))**.95+.165*trigger_hold(time,0,.11,.44,.23)
            pos=shot_coords(world,flight_radius,z,spin)
            heading=RADIANS(world+86-17*math.sin(fly*4.6))+(-.3+i*.59)-spin
            spread=eased(time/.19)*(1-eased((time-1.25)/.28))
            flap=math.sin(TAU*(5.8+i*.36)*time+i*.42)
        key_location(root,pos,frame)
        key_rotation(root,(.19*spread*math.sin(time*5.4+i),-.30*spread*math.cos(fly*math.pi),heading),frame)
        for side,joint in rig:
            wing_X=side*(2.53*(1-spread)+spread*(.56+.66*flap))
            key_rotation(joint,(wing_X,0,side*.08*spread*math.sin(TAU*5.8*time)),frame)
        if time<0:
            sc=.58+.42*eased((t-born)/.28)
        else:
            sc=1.-.12*eased((time-1.18)/.36)
        key_scale(root,(sc,sc,sc),frame)

    age=t-BOAT_WAKE
    born=trigger_hold(t,b_birth,.40,12.88,.48)
    swell=0.0 if age<0 else .49*math.sin((age+.021)*13)*math.exp(-1.81*age)
    bob=born*(.019+.014*math.sin((t-b_birth)*8.6)+.026*max(0,swell))
    course=boat_theta+math.pi/2+.21*swell+.044*math.sin(t*9)
    boat.location.z=.019+bob
    boat.keyframe_insert(data_path="location",index=2,frame=frame)
    key_rotation(boat,(born*(.083*math.sin(t*8.4)+swell),
                       born*.048*math.sin(t*7),course),frame)
    sail_extent=trigger_hold(t,b_birth+.15,.43,12.49,.49)
    key_scale(b_sail_control,(.39+.61*sail_extent,.65+.35*sail_extent,.35+.65*sail_extent),frame)
    key_rotation(b_sail_control,(0,-1.47*(1-sail_extent)-.12*math.sin(t*5)*sail_extent,
                                 born*(.18*math.sin(t*11.7)+.46*swell)),frame)
    for item in boat_mesh:
        set_hidden(item,born>.012,frame)

    for root,tail,children,i,start,az,r in fish:
        time=t-start
        dur=.59+.052*(i%3)
        q=max(0.,min(1.,time/dur))
        peak=math.sin(math.pi*q)
        pos=shot_coords(az-(16+4*i)*q,r+.21*(i/3.-.65)*q,.021+(.255+.067*(i%3))*peak,spin)
        key_location(root,pos,frame)
        key_rotation(root,(.36*math.sin(q*TAU+i),RADIANS(-53+109*q),
                           RADIANS(az-91-23*q+i*7)-spin),frame)
        key_rotation(tail,(.28*math.sin(q*TAU+i),.50*math.sin(q*TAU*2.4+i*.55),0),frame)
        s=.58+.47*eased(q/.17)-.34*eased((q-.82)/.18)
        key_scale(root,(s,s,s),frame)
        for item in children:
            set_hidden(item,0<time<dur,frame)

    for _,leaves,start in reef_fans:
        for limb,sliver,j in leaves:
            d=t-start-.093*j
            fraction=eased((d+.24)/.45)*(1-eased((d-1.17)/.53))
            pulse=.11*fraction*math.sin((t-start)*10-j*.46)
            key_rotation(limb,(-math.pi*.5*(1-fraction)+pulse,((j-1.52)*.26)*fraction,0),frame)
            rolled=.006+.994*eased(fraction/.32)
            key_scale(limb,(rolled,rolled,rolled),frame)
            set_hidden(sliver,fraction>.018,frame)




life_amber=material("Ginger ink on paper","BB733C",.65,paper_bump=True)
cat_c=FIRST_SECTOR+SECTOR_ARC
paper_cat=add_object("Ginger paper cat follows the inside sidewalk",None,paper,rotor)
cat=MeshParts()
outline=[(-.143,.068),(-.111,.108),(.008,.118),(.064,.098),(.090,.135),
         (.080,.178),(.106,.160),(.126,.174),(.131,.141),(.161,.128),
         (.156,.103),(.119,.082),(.061,.054),(-.041,.050)]
cat.xz(outline,-.011,.022,life_amber,cream_paper)
for y in (-.015,.012):
    cat.xz([(.111,.132),(.121,.135),(.126,.130),(.117,.125)],y,.002,a_night)
    cat.xz([(.134,.111),(.151,.116),(.153,.107),(.138,.104)],y+.0004,.002,cream_paper)
cat.xz([(-.046,.067),(.077,.061),(.112,.080),(.087,.081),(-.034,.087)],.0115,.003,cream_paper)
cat.build("Ginger cat folded head and shoulders",paper,paper_cat)
cat_tail=add_object("Bent tail crease",None,paper,paper_cat,(-.121,0,.09))
tail=MeshParts()
tail.xz([(.011,-.015),(-.035,.010),(-.076,.066),(-.111,.096),
         (-.143,.113),(-.132,.134),(-.096,.121),(-.054,.077),(-.012,.031)],
        -.007,.014,life_amber,cream_paper)
tail.build("Cat tail paper silhouette",paper,cat_tail)
cat_paws=[]
for i,x in enumerate((-.087,-.047,.055,.088)):
    y=.009 if i%2 else -.01
    foot=add_object(f"Cat ankle crease {i+1:02}",None,paper,paper_cat,(x,y,.061))
    po=MeshParts()
    po.xz([(-.015,.010),(.012,.009),(.015,-.031),(.029,-.051),
           (.025,-.058),(-.009,-.057),(-.019,-.019)],-.007,.014,
          life_amber if i%2 else brick_paper,cream_paper)
    po.build(f"Cat moving paw {i+1:02}",paper,foot)
    cat_paws.append(foot)
cat_children=subtree_mesh(paper_cat)

crab_c=first_b+.033*SECTOR_ARC
sand_crab=add_object("A coral crab crosses the beach",None,paper,rotor)
cr=MeshParts()
shell=[(-.068,-.044),(-.084,.001),(-.054,.042),(-.011,.058),(.050,.049),
       (.080,.013),(.077,-.030),(.042,-.048)]
card_xy(cr,shell,.027,.028,b_red,coral_shadow)
card_xy(cr,[(x*.718,y*.729) for x,y in shell],.056,.010,b_apricot)
for x in (-.037,.039):
    cr.box((x,.046,.055),(.013,.012,.047),b_sienna)
    little_cylinder(cr,x,.046,.078,.012,.012,a_night,b_foam,11)
cr.build("Crab colored carapace and eyes",paper,sand_crab)
crab_rigs=[]
for side in (-1,1):
    claw=add_object(f"Crab claw hinge {side}",None,paper,sand_crab,(.057*side,.033,.030))
    p=MeshParts()
    points=[(.009,.006),(.051,.022),(.072,.051),(.066,.083),(.080,.103),
            (.097,.071),(.093,.039),(.064,.025),(.023,-.009)]
    card_xy(p,[(x*side,y) for x,y in points],0,.013,b_red,b_foam)
    p.build(f"Coral raised claw {side}",paper,claw)
    feet=[]
    for j in range(3):
        u=add_object(f"Crab little paper step {side}.{j}",None,paper,sand_crab,(.033*side,-.024-.019*j,.023))
        mesh=MeshParts()
        mesh.prism([(.0,-.012,.007),(.066*side,-.017,-.014),
                    (.067*side,.004,-.01432),(.0,.009,.007)],(0,0,1),.009,b_sienna,b_red)
        mesh.build(f"Crab red jointed foot {side}.{j}",paper,u)
        feet.append(u)
    crab_rigs.append((side,claw,feet))
crab_mesh=subtree_mesh(sand_crab)


def sidewalk_and_beach_life(t,f):
    cat_start=2.16
    d=t-cat_start
    active=0<d<1.73
    show=eased(d/.21)*(1-eased((d-1.44)/.29))
    theta=cat_c-.205+.430*eased(d/1.67)
    stride=TAU*3.7*d
    key_location(paper_cat,polar(.724+.032*math.sin(d*2.4),theta,.019+.025*max(0,math.sin(stride))**2),f)
    key_rotation(paper_cat,(-math.pi/2*(1-show),.050*math.sin(stride),theta+math.pi/2+.037*math.sin(d*6)),f)
    for i,paw in enumerate(cat_paws):
        key_rotation(paw,(0,.47*show*math.sin(stride+i*math.pi*.832),0),f)
    key_rotation(cat_tail,(.085*math.sin(stride*.72),.31*math.sin(stride*.43),0),f)
    for ob in cat_children:
        set_hidden(ob,active,f)

    begin=9.146
    d=t-begin
    theta=crab_c-.21+.417*eased(d/2.52)
    r=1.114+.120*eased((d-1.57)/.28)+.017*math.sin(d*3.2)
    rise=eased(d/.24)*(1-eased((d-2.18)/.33))
    key_location(sand_crab,polar(r,theta,.014+.011*max(0,math.sin(d*44))),f)
    key_rotation(sand_crab,(0,-.93*(1-rise),theta+.41*math.sin(d*4.0)),f)
    for side,claw,feet in crab_rigs:
        key_rotation(claw,(.38*rise*(1+math.sin(d*12.0+side)),-.22*side*math.sin(d*5),.25*side*rise*math.sin(d*9)),f)
        for j,foot in enumerate(feet):
            key_rotation(foot,(0,.19*rise*math.cos(d*39+j*.8+side),.39*rise*math.sin(d*37+j*.9+side)),f)
    for ob in crab_mesh:
        set_hidden(ob,0<d<2.51,f)



FINAL_LIFT=LIFT_AT+PERIOD
FINAL_B=TRACK_B_LAND+PERIOD
END_LIFT=22.405
END_REST=23.58

tram=add_object("Second pass | folding city tram",None,paper,rotor)
car_base=MeshParts()
car_base.box((0,0,.057),(.646,.196,.047),a_night)
car_base.box((0,0,.083),(.675,.211,.020),cream_paper)
for x in (-.196,.192):
    for sy in (-1,1):
        disc_xz(car_base,x,.040,sy*.074-.015,.041,.029,a_night,window_paper,20)
car_base.build("Tram | wheelsets and varnished running board",paper,tram)
cabin=add_object("Tram | concertina sides",None,paper,tram,(0,0,.088))
body=MeshParts()
shape=[(-.312,.018),(-.318,.076),(-.296,.115),(.284,.115),(.314,.094),(.316,.015),(.277,.0),(-.263,.0)]
body.xz(shape,-.090,.181,a_rust,a_coral)
for sign in (-1,1):
    side=.092*sign
    for a,b,m in ((.019,.031,cream_paper),(.083,.098,a_yellow)):
        body.rect(-.29,.29,a,b,side-.004,.008,m)
    for x in (-.286,-.196,-.097,0,.097,.196,.286):
        body.rect(x-.008,x+.008,.100,.240,side-.008,.016,cream_paper)
    for j,x in enumerate((-.151,-.050,.050,.150)):
        body.rect(x-.036,x+.037,.126,.226,side*.86-.007,.014,window_paper)
        body.xz([(x-.027,.139),(x-.012,.140),(x+.022,.218),(x+.009,.218)],side*.96-.003,.006,window_glint)
    body.rect(-.281,.281,.227,.242,side-.009,.018,a_yellow)
for x in (-.301,.301):
    body.box((x,0,.125),(.015,.164,.016),a_yellow)
    body.box((x,0,.052),(.021,.049,.035),warmglass)
body.build("Tram | enamel sides and seven window posts",paper,cabin)
roof=add_object("Tram | roof settles on the posts",None,paper,tram)
ro=MeshParts()
ro.box((0,0,.009),(.693,.240,.022),cream_paper)
ro.xz([(-.315,.021),(-.265,.066),(.255,.066),(.319,.021)],-.092,.184,a_yellow,brick_lip)
ro.rect(-.215,.202,.058,.082,-.063,.127,teal,cream_paper)
for j in range(6):
    x=-.172+j*.062
    ro.box((x,0,.084),(.012,.111,.006),cream_paper)
ro.build("Tram | ochre clerestory roof",paper,roof)
pole=add_object("Tram | bow collector",None,paper,roof,(-.054,0,.085))
pp=MeshParts()
for yy in (-.037,.037):
    pp.xz([(-.004,0),(.014,.0),(.163,.139),(.145,.139)],yy,.009,a_night)
pp.box((.165,0,.140),(.091,.115,.013),arm_gold)
pp.build("Tram | bent brass bow",paper,pole)
tram_meshes=subtree_mesh(tram)

def tram_action(t,spin,f):
    age=t-(LAND_AT+PERIOD+.126)
    open_=trigger_hold(age,0.,.48,4.36,.38)
    body_open=trigger_hold(age,.06,.38,4.34,.32)
    roof_open=trigger_hold(age,.14,.39,4.30,.34)
    # Most of a turn on the rails with a brief deceleration by the tram stop.
    a,r=smoothpath([(0,-21,.754),(.45,-57,.754),(1.32,-92,.754),(2.08,-119,.754),
                    (2.64,-125,.754),(3.09,-131,.754),(3.92,-164,.754),(4.78,-205,.754)],max(0,min(age,4.78)))
    key_location(tram,shot_coords(a,r,.020,spin),f)
    key_rotation(tram,(.016*open_*math.sin(age*13),0,RADIANS(a-90)-spin),f)
    key_scale(tram,(.12+.88*open_,.20+.80*open_,.13+.87*open_),f)
    key_scale(cabin,(1,1,.089+.911*body_open),f)
    key_location(roof,(0,0,.096+.233*roof_open+.011*open_*math.sin(max(0,age-.28)*17)*math.exp(-3.*max(0,age-.28))),f)
    key_rotation(pole,(0,.71*(1-roof_open),0),f)
    for ob in tram_meshes:set_hidden(ob,0<age<4.74,f)


whale_ink=material("Indigo ink on the humpback","214656",.64,paper_bump=True)
whale_light=material("Prussian blue folded ridge","497889",.70,paper_bump=True)
whale_deep=material("Atlantic shadow at the fold","173848",.69,paper_bump=True)
whale_belly=material("Unbleached belly pleats","E2D7B4",.70,paper_bump=True)
whale=add_object("Final chorus | folded humpback",None,paper,rotor)
wb=MeshParts()
cross=[(-.54,.014,.014,.031),(-.39,.048,.054,.035),(-.22,.096,.105,.034),
       (-.02,.143,.157,.016),(.20,.152,.170,-.003),(.375,.141,.132,-.007),
       (.47,.096,.086,.004),(.524,.055,.052,.012),(.538,.021,.026,.014)]
# Closed octagonal cross-sections follow the hump, broad head and pinched tailstock.
for x,w,h,z in cross:
    wb.verts.extend([(x,0,z+h),(x,-w*.78,z+h*.59),(x,-w,z+.02*h),
                     (x,-.82*w,z-.56*h),(x,0,z-h),(x,.82*w,z-.56*h),
                     (x,w,z+.02*h),(x,.78*w,z+.59*h)])
colors=(whale_light,whale_ink,whale_deep,whale_belly,whale_belly,whale_deep,whale_ink,whale_light)
for i in range(len(cross)-1):
    for j,hue in enumerate(colors):
        a=i*8+j;b=i*8+(j+1)%8;c=b+8;d=a+8
        wb.face((a,b,c),hue);wb.face((a,c,d),hue)
wb.face(tuple(reversed(range(8))),whale_deep)
wb.face(tuple(range((len(cross)-1)*8,len(cross)*8)),whale_ink)
wb.xz([(-.296,.099),(-.251,.189),(-.246,.236),(-.135,.164),(-.079,.144)],-.012,.024,whale_ink,whale_light)
wb.build("Humpback | eight folded longitudinal facets",paper,whale)
mark=MeshParts()
for sign in (-1,1):
    # Ink eye, a pale ring and a cheek crease lie on both sides of the head.
    for x,z,r,tint,dy in ((.223,.039,.023,whale_belly,.007),(.224,.040,.014,a_night,.011),(.227,.045,.004,b_foam,.015)):
        disc_xz(mark,x,z,sign*(.143+dy)-.003,r,.006,tint,steps=16)
    # A long smile and the throat furrows are printed as tapered facets.
    mark.xz([(.160,-.018),(.270,-.025),(.384,-.015),(.478,.011),(.451,-.004),(.354,-.032),(.246,-.042),(.161,-.030)],sign*.141-.002,.005,whale_belly)
    for j in range(3):
        x=.236+j*.048
        y=sign*(.126-j*.006)
        mark.xz([(x,-.042),(x+.013,-.038),(x+.065,-.071),(x+.054,-.075)],y-.002,.004,whale_light)
mark.build("Humpback | eye rings and ventral grooves",paper,whale)
flippers=[]
for side in (-1,1):
    root=add_object("Humpback | pectoral crease %s"%side,None,paper,whale,(.095,.106*side,-.045))
    v=MeshParts()
    pts=[(.046,.003),(.039,.091),(-.020,.206),(-.149,.333),(-.234,.365),(-.215,.295),(-.115,.129),(-.058,.025)]
    card_xy(v,[(x,y*side) for x,y in pts],0,.014,whale_belly,whale_light)
    card_xy(v,[(.016,.051*side),(-.030,.171*side),(-.147,.304*side),(-.061,.152*side)],.0145,.003,whale_light)
    v.build("Humpback | long pale pectoral %s"%side,paper,root)
    flippers.append((side,root))
tail=add_object("Humpback | fluke joint",None,paper,whale,(-.523,0,.036))
fl=MeshParts()
for side in (-1,1):
    xy=[(.023,0),(-.004,.066),(-.047,.169),(-.089,.230),(-.184,.339),(-.218,.355),
        (-.170,.230),(-.165,.157),(-.154,.112),(-.162,.086),(-.129,.035),(-.092,.0)]
    card_xy(fl,[(x,y*side) for x,y in xy],0,.018,whale_ink,whale_belly)
    card_xy(fl,[(-.023,.045*side),(-.073,.158*side),(-.145,.249*side),(-.083,.139*side)],.0185,.003,whale_light)
fl.build("Humpback | notched paired flukes",paper,tail)
whale_mesh=subtree_mesh(whale)
splash=[]
for i in range(8):
    p=MeshParts()
    shape=[(-.023,.0),(-.041,.027),(-.031,.092),(.003,.163),(.023,.098),(.029,.041),(.017,.006)]
    p.xz(shape,-.008,.016,b_foam if i%3 else b_tide,b_aqua)
    ob=p.build("Breach splash | paper shard %02d"%i,paper,rotor)
    splash.append(ob)

def whale_action(t,spin,f):
    age=t-(FINAL_B+PERIOD+.14)
    u=max(0.,min(4.66,age))
    bound=trigger_hold(age,0,.75,3.92,.68)
    fold=trigger_hold(age,.08,.80,3.77,.81)
    angle,rad,height,pitch=smoothpath([
        (0,math.degrees(needle_b_angle),1.50,.029,-3),(.40,-56,1.62,.090,-8),
        (.90,-80,1.64,.230,-11),(1.38,-99,1.64,.505,-23),
        (1.86,-117,1.64,.960,-30),(2.23,-130,1.61,1.21,-12),
        (2.60,-143,1.59,1.040,8),(3.15,-164,1.63,.405,25),
        (3.63,-179,1.63,.248,17),(3.96,-193,1.665,.265,6),(4.36,-208,1.58,.111,1),(4.66,-218,1.49,.025,0)],u)
    s=.16+.84*bound
    # Secondary shoulder roll lets the ivory pleats and long pale flipper turn into the light.
    key_location(whale,shot_coords(angle,rad,height,spin),f)
    key_rotation(whale,(RADIANS(17)*math.sin((u-.64)*1.78)*fold,RADIANS(pitch)*fold,RADIANS((angle-90)*(1-.88*fold)+(-174.-6.*u)*.88*fold)-spin),f)
    key_scale(whale,(1.12*s,.36+.76*fold,.09+1.03*fold),f)
    for side,root in flippers:
        key_rotation(root,(side*(1.47*(1-fold)+fold*(-.20+.34*math.sin(u*4.2-.50))),0,side*.13*math.sin(u*3.9)),f)
    key_rotation(tail,(-fold*(.52+.27*math.sin(u*3.1)),fold*(.16+.41*math.sin(u*4.0-.54)),.12*fold*math.cos(u*3.29)),f)
    for ob in whale_mesh:set_hidden(ob,.0<age<4.59,f)
    for i,ob in enumerate(splash):
        start=2.97+.040*(i%4)
        d=age-start
        dur=.57+.060*(i%3)
        q=max(0,min(1,d/dur))
        az=-164-4.0*(i%4)-q*(i-4)*3.6
        r=1.58+.058*(i%3)+.14*q*math.sin(i*1.73)
        arch=math.sin(q*math.pi)
        key_location(ob,shot_coords(az,r,.026+(.146+.038*(i%4))*arch,spin),f)
        key_rotation(ob,(.26*math.sin(i+.6*q),(.73*q-.25)*(-1 if i%2 else 1),RADIANS(az-84+i*17)-spin),f)
        size=.07+.96*arch
        key_scale(ob,(size,size,size),f)
        set_hidden(ob,0<d<dur,f)


# A record-plane parent lets thick characters collapse in the plane of the disc.
# Each pivot stays at its own feet while the final sliver tucks into the score.
actor_carriers={}
def mount(actor,side):
    holder=add_object("Contact plane / "+actor.name,None,paper,rotor)
    actor.parent=holder
    actor_carriers[actor]=(holder,side,subtree_mesh(actor))

for actor in [skater,tram,paper_cat]+[row[0] for row in birds]+[row[2].parent for row in marks_a]:
    mount(actor,0)
for actor in [manta,whale,sand_crab,boat]+[row[0] for row in fish]+[row[0] for row in reef_fans]:
    mount(actor,1)

def press_packet(root,amount,f):
    holder=actor_carriers[root][0]
    amount=min(1.,max(0.,amount))
    width=.005+.995*eased(amount)
    height=.003+.997*eased(amount)
    x,y,_=root.location
    key_location(holder,(x*(1-width),y*(1-width),.015*(1-height)),f)
    key_scale(holder,(width,width,height),f)

def resolve_exits(t,v,f):
    press_packet(skater,trigger_hold(v,SKATE_START+.026,.42,LIFT_AT-.27,.49),f)
    press_packet(manta,trigger_hold(v,MANTA_START+.02,.58,MANTA_START+4.80,.70),f)
    press_packet(tram,trigger_hold(t,LAND_AT+PERIOD+.126,.30,FINAL_LIFT-.50,.42),f)
    press_packet(whale,trigger_hold(t,FINAL_B+PERIOD+.14,.50,FINAL_B+PERIOD+4.05,.67),f)
    press_packet(paper_cat,trigger_hold(v,2.16,.23,3.59,.29),f)
    press_packet(sand_crab,trigger_hold(v,9.146,.25,11.27,.38),f)
    press_packet(boat,trigger_hold(v,b_birth,.31,12.99,.36),f)
    for root,_,_,i,lift,r,theta,az,born in birds:
        press_packet(root,trigger_hold(v,born,.22,lift+1.36-.06*i,.25),f)
    for root,_,_,i,start,az,r in fish:
        dur=.59+.052*(i%3)
        press_packet(root,trigger_hold(v,start,.14,start+dur-.17,.17),f)

for frame in range(1,FRAME_END+1):
    t=(frame-1)/FPS
    omega=TAU/PERIOD
    if t<LAND_AT:
        u=t/LAND_AT
        spin=omega*LAND_AT*(.5-u**3+.5*u**4)
    elif t<END_LIFT:
        spin=-omega*(t-LAND_AT)
    else:
        braking=1.16
        u=min(1.,(t-END_LIFT)/braking)
        spin=-omega*(END_LIFT-LAND_AT+braking*(u-u**3+.5*u**4))
    cue_t=t if t<=LIFT_AT else max(LIFT_AT-.001,t-PERIOD)
    late_arm=eased((t-END_LIFT)/.40)
    return_arm=eased((t-END_LIFT-.32)/.78)
    dock=eased((t-END_LIFT-.98)/.42)
    rotor.rotation_euler.z=spin
    rotor.keyframe_insert(data_path="rotation_euler",index=2,frame=frame)

    lateral_entry=RADIANS(31)*(1-eased((t-.19)/.62))
    inward=(yaw_b-yaw)*eased((cue_t-MOVE_START)/(MOVE_END-MOVE_START))
    arm_rot.rotation_euler.z=yaw+lateral_entry+inward+(RADIANS(31)-(yaw_b-yaw))*return_arm
    pre_lift=RADIANS(-10.8)*(1-eased((t-.72)/(LAND_AT-.72)))
    mid_lift=-RADIANS(10.1)*eased((cue_t-LIFT_AT)/.32)*(1-eased((cue_t-LOWER_B_AT)/(TRACK_B_LAND-LOWER_B_AT)))
    arm_lift.rotation_euler.y=pre_lift+mid_lift-RADIANS(10.8)*late_arm+RADIANS(3.9)*dock
    arm_rot.keyframe_insert(data_path="rotation_euler",index=2,frame=frame)
    arm_lift.keyframe_insert(data_path="rotation_euler",index=1,frame=frame)


    performer_t=t if t<LIFT_AT+.50 else min(TRACK_B_LAND-.02,max(6.98,t-PERIOD)) if t<FINAL_B else t-PERIOD
    skater_pose(performer_t,spin,frame)
    manta_pose(performer_t,spin,frame)
    lively_particles(performer_t,spin,frame)
    stage_interactions(performer_t,spin,frame)
    sidewalk_and_beach_life(performer_t,frame)
    tram_action(t,spin,frame)
    whale_action(t,spin,frame)
    resolve_exits(t,performer_t,frame)



# Measure the actual animated footprints before assigning the floor's closing time.
# A floor touched by a wheel, foot, hull or fin keeps its support through that passage.
def plan_support():
    needs=[[set() for _ in range(SECTOR_COUNT)] for _ in range(2)]
    for f in range(1,FRAME_END+1):
        scene.frame_set(f)
        spin=rotor.rotation_euler.z
        for actor,(holder,side,objects) in actor_carriers.items():
            visible=[o for o in objects if not o.hide_render]
            if not visible:continue
            # Rows without an entry packet use a plain parent.
            static_packet=actor not in [skater,tram,paper_cat,boat,whale,manta,sand_crab] and not any(actor==row[0] for row in birds+fish)
            if static_packet:
                holder.location.z=0.
                bpy.context.view_layer.update()
            points=[o.matrix_world@v.co for o in visible for v in o.data.vertices]
            bottom=min(p.z for p in points)
            lift=max(0., DISC_Z+.014-bottom)
            if lift>0.00001 or static_packet:
                holder.location.z+=lift
                holder.keyframe_insert(data_path="location",index=2,frame=f)
            theta0=FIRST_SECTOR if side==0 else first_b
            for p in points:
                if p.z+lift>DISC_Z+.136:continue
                x,y=p.x-DISC_X,p.y
                r2=x*x+y*y
                if not .50**2<r2<(1.825 if side==0 else 1.75)**2:continue
                angle=math.atan2(y,x)-spin-theta0
                sector=math.floor(angle/SECTOR_ARC+.5)%SECTOR_COUNT
                needs[side][sector].add(f)
        for side,items,theta0 in ((0,chips_a,FIRST_SECTOR),(1,chips_b+splash,first_b)):
            for obj in items:
                if obj.hide_render or min(obj.scale)<.04:continue
                pos=obj.matrix_world.translation
                if pos.z>DISC_Z+.15:continue
                angle=math.atan2(pos.y,pos.x-DISC_X)-spin-theta0
                sector=math.floor(angle/SECTOR_ARC+.5)%SECTOR_COUNT
                needs[side][sector].add(f)
    return needs

def phase_open(t,start,rise,close,fall):
    return eased((t-start)/rise)*(1.-eased((t-close)/fall))

def activate_surface(keys,level,f):
    pleat,seed=keys
    pleat.value=1-eased((level-.12)/.88)
    seed.value=1-eased(level/.52)
    pleat.keyframe_insert(data_path="value",frame=f)
    seed.keyframe_insert(data_path="value",frame=f)

def resolve_records(needs):
    for side,band in enumerate((bands_a,bands_b)):
        land,stop,reg=(LAND_AT,FINAL_LIFT,10.5) if side==0 else (FINAL_B,END_LIFT,8.5)
        for index,(floor,keys,props) in enumerate(band):
            first=land+(index+reg/45.)*PERIOD/SECTOR_COUNT
            releases=[]
            # Includes the overlap at subsequent revolutions. The old sheet can stay
            # put while a tram crosses the score that has just come round again.
            for turn in range(2):
                start=first+turn*PERIOD
                occupied=[(f-1)/FPS for f in needs[side][index] if start <= (f-1)/FPS < min(stop+.05,start+PERIOD+.29)]
                last=max(occupied,default=start)
                close=max(start+PERIOD-.56,last+.115)
                if last>start+PERIOD-.39:close=max(close,start+PERIOD+.50)
                releases.append((start,close))
            # The next groove to reach the stylus drains first, continuing the direction of rotation.
            rank=((index)%SECTOR_COUNT)
            end=stop+.055*rank
            for f in range(1,FRAME_END+1):
                t=(f-1)/FPS
                playback=min(t,stop)
                level=max(phase_open(playback,st,.47,cl,.43) for st,cl in releases)
                if t>=stop:level*=1-eased((t-(end+.52))/.36)
                for mark,width in scored_by_sector[side][index]:
                    if side==0:
                        ink_level=1-eased((t-(end+.85))/.17)
                    else:
                        ink_level=eased((t-first+.024)/.23)*(1-eased((t-(end+.85))/.19))
                    mark.data.bevel_factor_end=.0002+.9998*ink_level
                    mark.data.bevel_depth=width*(.12+.88*ink_level)
                    mark.data.keyframe_insert(data_path="bevel_factor_end",frame=f)
                    mark.data.keyframe_insert(data_path="bevel_depth",frame=f)
                activate_surface(keys,level,f)
                set_hidden(floor,level>.0002,f)
                for ob,delay,rise,fall in props:
                    delay=.49+min(.16,max(0.,delay-.15)*.20)
                    if side==0 and index==0:delay=1.12
                    wall=max(phase_open(playback,st+(1.38 if side==1 and index==0 and lap==1 and ob.name.startswith("Wave at ") else delay),.29,st+PERIOD-1.03,.34) for lap,(st,_) in enumerate(releases))
                    wall*=1-eased((t-(end+.185))/.30)
                    # Preserve the exact fold depth and keep every wall anchored on an open floor.
                    wall=min(wall,eased((level-.965)/.034))
                    beat=(t-land)*TAU/(PERIOD/8 if side==0 else 60/124.48*2)
                    flex=(.165*math.sin(beat-index*.64)+.043*math.sin(beat*2+index*.54)) if ob.name.startswith("Wave at ") else 0.
                    key_hinge(ob,wall,f,flex)
                    roof=detail_keys.get(ob.name)
                    if roof:
                        caps=max(phase_open(playback,st+delay+.285,.24,st+PERIOD-1.35,.25) for st,_ in releases)
                        caps*=1-eased((t-end)/.17)
                        caps=min(caps,eased((wall-.97)/.03))
                        roof.value=1-caps
                        roof.keyframe_insert(data_path="value",frame=f)

resolve_records(plan_support())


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


world = bpy.data.worlds.new("Soft warm ambient")
world.use_nodes=True
scene.world=world
world.node_tree.nodes.get("Background").inputs[0].default_value=(.43,.45,.48,1)
world.node_tree.nodes.get("Background").inputs[1].default_value=.31
light("Honey sunlight through studio window",(-4.20,-3.15,7.60),(0,0,0),1660,"FFE0AC",3.12)
light("Front card-shaped reflector",(3.40,-4.70,5.25),(0,0,.32),414,"E4EEFF",5.5)
light("Brass and record rim",(2.55,4.8,6.35),(0,0,.45),1240,"FFCB8F",4.4,1.65)
light("White vinyl highlight strip",(-3.0,.95,6.4),(DISC_X,0,.42),211,"FFF3DE",5.5,.53)

bay_light=light("Cool reflection from the paper sea",(-1.5,-2.6,3.9),(DISC_X,0,.65),0,"97E3EF",4.35)
warm_window=bpy.data.objects["Honey sunlight through studio window"]
for at,warm,cool in [(0,1480,0),(11.02,1480,0),(11.43,1420,34),(12.64,1140,280),(22.05,1140,280),(23.52,1310,105)]:
    key=round(at*FPS)+1
    warm_window.data.energy=warm
    bay_light.data.energy=cool
    warm_window.data.keyframe_insert(data_path="energy",frame=key)
    bay_light.data.keyframe_insert(data_path="energy",frame=key)


def physical_print():
    nodes=tabletop.node_tree.nodes
    links=tabletop.node_tree.links
    coord=nodes.new("ShaderNodeTexCoord")
    sep=nodes.new("ShaderNodeSeparateXYZ")
    links.new(coord.outputs["Object"],sep.inputs[0])
    x,y=sep.outputs[0],sep.outputs[1]

    def formula(mode,*args):
        node=nodes.new("ShaderNodeMath")
        node.operation=mode
        for i,input in enumerate(args):
            if isinstance(input,(float,int)):
                node.inputs[i].default_value=input
            else:
                links.new(input,node.inputs[i])
        return node.outputs[0]

    def ramp(source,start,end,low,high):
        node=nodes.new("ShaderNodeMapRange")
        node.interpolation_type="SMOOTHSTEP"
        links.new(source,node.inputs["Value"])
        node.inputs["From Min"].default_value=start
        node.inputs["From Max"].default_value=end
        node.inputs["To Min"].default_value=low
        node.inputs["To Max"].default_value=high
        return node.outputs["Result"]

    def blend(mask,a,b):
        node=nodes.new("ShaderNodeMixRGB")
        if isinstance(mask,(float,int)):
            node.inputs[0].default_value=mask
        else:
            links.new(mask,node.inputs[0])
        for i,source in enumerate((a,b),1):
            if isinstance(source,str):
                node.inputs[i].default_value=(*color(source),1)
            else:
                links.new(source,node.inputs[i])
        return node

    def distance(a,b,sx=1.,sy=1.):
        u=formula("MULTIPLY",formula("SUBTRACT",x,a),sx)
        v=formula("MULTIPLY",formula("SUBTRACT",y,b),sy)
        return formula("SQRT",formula("ADD",formula("MULTIPLY",u,u),formula("MULTIPLY",v,v)))

    def soft_ring(d,r,w):
        return ramp(formula("ABSOLUTE",formula("SUBTRACT",d,r)),w*.37,w,1.,0.)

    backstage=ramp(y,2.48,3.36,0.,1.)
    circle=distance(1.54,5.75,.924,1.085)
    warm_orbit=formula("MAXIMUM",soft_ring(circle,1.24,.107),
                       formula("MAXIMUM",soft_ring(circle,1.56,.091),soft_ring(circle,1.94,.114)))
    warm_core=ramp(circle,.98,1.18,.25,0.)
    warm_field=blend(ramp(y,2.1,7.4,0.,.62),*CONFIG.get("street_backdrop", ["B98D6C","DDC3A5"]))
    warm_motif=blend(formula("MULTIPLY",backstage,formula("MAXIMUM",warm_core,warm_orbit)),
                     warm_field.outputs[0],"B7846A")

    wave=formula("ADD",y,formula("MULTIPLY",formula("SINE",formula("MULTIPLY",formula("ADD",x,.9),.77)),.42))
    tide=formula("MAXIMUM",soft_ring(wave,4.75,.17),
                 formula("MAXIMUM",soft_ring(wave,5.20,.13),soft_ring(wave,5.70,.096)))
    teal_field=blend(ramp(y,.5,7.7,.11,.80),*CONFIG.get("shore_backdrop", ["A7B0A1","83A8A1"]))
    teal_motif=blend(formula("MULTIPLY",backstage,tide),teal_field.outputs[0],"88AAA4")
    pale_sun=ramp(distance(1.37,6.44,1.10,1.06),.83,1.09,.69,0.)
    harbor_print=blend(formula("MULTIPLY",backstage,pale_sun),teal_motif.outputs[0],"E3B381")
    finish=blend(0.0,warm_motif.outputs[0],harbor_print.outputs[0])
    for tim,mix in ((0,0.),(11.15,0.),(12.04,.59),(12.81,1.),(23.99,1.)):
        finish.inputs[0].default_value=mix
        finish.inputs[0].keyframe_insert(data_path="default_value",frame=round(tim*FPS)+1)
    links.new(finish.outputs[0],next(n for n in nodes if n.type=="BSDF_PRINCIPLED").inputs["Base Color"])

physical_print()

cam_data=bpy.data.cameras.new("Locked overhead product framing")
cam_data.type="ORTHO"
cam_data.ortho_scale=8.96
cam=add_object("Whole turntable | fixed frame",cam_data,lights,loc=(1.48,-10.7,6.63))
cam.rotation_euler=(Vector((-1.05,.12,.61))-cam.location).to_track_quat("-Z","Y").to_euler()
scene.camera=cam




# Keep both cue times and a single low camera registered to the whole turntable.
for name,time in [
    ("Outer groove | street music cue",LAND_AT),
    ("Skater pushes off",SKATE_START+.54),
    ("Ollie",SKATE_LIFT),
    ("Land the board",SKATE_LAND),
    ("Lift stylus",LIFT_AT),
    ("Inner groove | shore music cue",TRACK_B_LAND),
    ("Manta wing folds open",MANTA_START+.32),
    ("Manta clears the wave",MANTA_START+1.14),
]:
    scene.timeline_markers.new(name,frame=round(time*FPS)+1)

scene.frame_set(round(9.10*FPS)+1)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(REVIEW_DIR / "paper-vinyl.blend"))

if OPTIONS.mode == "proof":
    for label, timing in (("01-cue",1.25),("02-skater",3.80),("03-tram",8.54),("04-lift",11.30),
                          ("05-street-fold",12.06),("06-coast",16.52),("07-whale",19.88),
                          ("08-shore-fold",23.03),("09-dock",23.88)):
        scene.frame_set(round(timing*FPS)+1)
        scene.render.filepath=str(REVIEW_DIR / (label + ".png"))
        bpy.ops.render.render(write_still=True)
else:
    frames=REVIEW_DIR / "frames"
    frames.mkdir(exist_ok=True)
    scene.render.filepath=str(frames / "s_")
    bpy.ops.render.render(animation=True)
