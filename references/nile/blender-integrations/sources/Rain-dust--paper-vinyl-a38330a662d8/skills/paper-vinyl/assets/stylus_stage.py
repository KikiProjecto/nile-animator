"""Blank Paper Vinyl rig. Load an authored world with --world."""

import argparse
import json
import math
import runpy
import sys
from pathlib import Path
from types import SimpleNamespace

import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

sys.path.insert(0, str(Path(__file__).resolve().parent))
from world_timeline import read_timeline
from craft_surfaces import surface
from miniature_surfaces import miniature

TAU = math.tau
RADIANS = math.radians
DISC_X = -.40
DISC_Z = .582
DISC_R = 1.975
NEEDLE_ANGLE = RADIANS(-22)
NEEDLE_R = 1.89
SECTOR_COUNT = 16
SECTOR_ARC = TAU / SECTOR_COUNT
FIRST_SECTOR = NEEDLE_ANGLE + SECTOR_ARC*.5 - .0003

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--out", type=Path, required=True)
parser.add_argument("--world", type=Path, help="Python module with build(stage) returning an update function")
parser.add_argument("--project-sound", type=Path, help="Aligned soundtrack to pack into the editable project")
parser.add_argument("--config", type=Path, help="JSON look and timeline configuration")
parser.add_argument("--mode", choices=("proof","preview","final","build"),default="final")
parser.add_argument("--engine", choices=("eevee","cycles"),default="eevee")
OPTIONS = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
REVIEW_DIR = OPTIONS.out.expanduser().resolve()
REVIEW_DIR.mkdir(parents=True,exist_ok=True)
CONFIG = json.loads(OPTIONS.config.read_text(encoding="utf-8-sig")) if OPTIONS.config else {}
timeline = read_timeline(CONFIG)
FPS, FRAME_END = timeline.fps, timeline.frames
LENGTH, LAND_AT, LIFT_AT = timeline.duration, timeline.land, timeline.lift
BEAT = 60 / timeline.bpm
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = FPS
scene.frame_start = 1
scene.frame_end = FRAME_END
size = CONFIG.get("resolution", [1920, 1080])
if not isinstance(size, list) or len(size) != 2 or any(type(n) is not int or not 16 <= n <= 16384 for n in size):
    raise ValueError("resolution must be [width, height] using integers from 16 to 16384")
scene.render.resolution_x, scene.render.resolution_y = size
scene.render.resolution_percentage = 100
scene.render.engine = "BLENDER_EEVEE" if OPTIONS.engine == "eevee" else "CYCLES"
if OPTIONS.engine == "eevee":
    scene.eevee.taa_render_samples = 18 if OPTIONS.mode in ("build", "final") else 10
else:
    scene.cycles.samples = 24 if OPTIONS.mode == "final" else 12
    scene.cycles.use_denoising = True
if OPTIONS.mode in ("proof", "preview"):
    scene.render.resolution_percentage = 50

scene.render.use_persistent_data = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = .20
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"


def collection(name, parent=None):
    group = bpy.data.collections.new(name)
    (parent or scene.collection).children.link(group)
    return group


deck = collection("01 | Turntable & sleeve")
paper = collection("02 | Rotating paper scenery")
lights = collection("03 | Studio")
stock_case = collection("Stock case and controls", deck)
stock_arm = collection("Stock arm body, bearing and rest", deck)
stock_head = collection("Stock pickup shell and cartridge", deck)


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
TITLE = CONFIG.get("title", "PAPER VINYL")
ARTIST = CONFIG.get("artist_credit", "PAPER VINYL")


def text(name, value, size, at, mat, font=bold, parent=None, rotate=(0,0,0), tracking=1, group=deck):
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
    obj = add_object(name,data,group,parent,at)
    obj.rotation_euler = rotate
    return obj



# The body is deliberately scene-neutral. Local material overrides carry the
# case and sleeve palette into a new short without importing its scenery.
ground = box("Studio ground",(0,0,-.07),(200,200,.12),tabletop,lights)
hull_material=material("Deck body","29363A",.43,.12,paper_bump=True)
edge_material=material("Deck face trim","946738",.42,.24,paper_bump=True)
upper_material=material("Deck face","455553",.49,.08,paper_bump=True)
panel_material=material("Deck badge","D1B38D",.56,.16)
face_dark=material("Deck controls","282A29",.43)
for x in (-2.3,2.36):
    for y in (-1.72,1.68):
        cylinder("Vibration isolation foot",.204,.106,(x,y,.053),rubber,segments=32,group=stock_case,bevel=.024)
box("Rounded mechanical plinth",(.0,0,.233),(5.53,4.56,.282),hull_material,group=stock_case,bevel=.139)
box("Contrasting deck perimeter",(.0,0,.361),(5.475,4.505,.099),edge_material,group=stock_case,bevel=.052)
box("Deck inset panel",(.0,0,.412),(5.35,4.365,.101),upper_material,group=stock_case,bevel=.062)
box("Inset front plaque",(-1.76,-2.264,.242),(1.24,.065,.126),panel_material,group=stock_case,bevel=.026)
text("Plinth design name",CONFIG.get("plinth_mark","PAPER VINYL"),.066,(-1.76,-2.300,.248),
     face_dark,bold,rotate=(math.pi/2,0,0),tracking=1.10,group=stock_case)
for x in (.91,1.121,1.333):
    obj=cylinder("Front mechanical button",.042,.036,(x,-2.279,.249),arm_gold,segments=24,group=stock_case,bevel=.007)
    obj.rotation_euler.x=math.pi/2
for x in (-.634,-.514,-.394,-.274,-.154,-.034,.086,.206,.326,.446):
    box("Recessed front grille",(x,-2.282,.243),(.052,.014,.045),face_dark,group=stock_case,bevel=.005)
# Flush hardware on the right of the platter catches the rim light.
for y in (-2.02,2.008):
    for x in (-2.425,2.474):
        cylinder("Deck panel machine screw",.030,.011,(x,y,.463),machined,segments=24,group=stock_case,bevel=.003)
        box("Screw head slot",(x,y,.469),(.038,.004,.0018),face_dark,group=stock_case)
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
text("Label A side","SIDE A",.099,(0,-.171,.008),lightcream,bold,rotor,tracking=1.15)
text("Label album title",TITLE,.041,(0,.187,.008),lightcream,bold,rotor,tracking=1.07)
text("Label catalog mark",ARTIST,.046,(0,-.295,.008),lightcream,bold,rotor)

for i in range(25):
    theta = i*TAU/25
    if i < 23:
        at = (2.25+math.cos(theta)*.193,-1.72+math.sin(theta)*.193,.539)
        mark=box("Knob knurl",at,(.016,.018,.063),arm_gold,group=stock_case,bevel=.003)
        mark.rotation_euler.z=theta
cylinder("Knob seat",.213,.023,(2.25,-1.72,.479),rubber,segments=64,group=stock_case,bevel=.010)
cylinder("Brass playback knob",.190,.099,(2.25,-1.72,.533),arm_gold,segments=64,group=stock_case,bevel=.021)
box("Knob index",(2.221,-1.80,.585),(.018,.057,.008),dark,group=stock_case,bevel=.004)
cylinder("Recessed pilot lamp socket",.042,.012,(2.60,-1.72,.471),machined,segments=32,group=stock_case,bevel=.005)
cylinder("Amber pilot light",.030,.013,(2.60,-1.72,.483),led,segments=32,group=stock_case,bevel=.006)

base_pivot = (2.035,1.37,.984)
nx = DISC_X+NEEDLE_R*math.cos(NEEDLE_ANGLE)
ny = NEEDLE_R*math.sin(NEEDLE_ANGLE)
yaw = math.atan2(ny-base_pivot[1], nx-base_pivot[0])
length = math.hypot(nx-base_pivot[0], ny-base_pivot[1])
for i,(r,d,z,m) in enumerate([
    (.352,.050,.489,rubber),(.326,.095,.554,arm_gold),
    (.255,.142,.663,arm_gold),(.197,.149,.808,machined),
    (.153,.125,.924,arm_gold)]):
    cylinder(f"Tonearm pivot collar {i}",r,d,(*base_pivot[:2],z),m,group=stock_arm,segments=64,bevel=.014)
arm_rot = add_object("Tonearm lateral cue",None,deck,loc=base_pivot)
arm_lift = add_object("Tonearm lift hinge",None,deck,parent=arm_rot)
curve("Continuous brass S tube",
      [(-.68,0,0),(-.26,0,0),(.34,-.035,0),(.70,-.16,-.012),
       (1.13,-.24,-.040),(length-.27,-.09,-.055),(length-.12,0,-.068)],
      .058,arm_gold,group=stock_arm,parent=arm_lift,bezier=True)
collar=cylinder("Counterweight",.180,.269,(-.48,0,.012),arm_gold,group=stock_arm,parent=arm_lift,segments=72,bevel=.019)
collar.rotation_euler.y=math.pi/2
collar=cylinder("Counterweight rubber collar",.141,.052,(-.326,0,.012),rubber,group=stock_arm,parent=arm_lift,segments=48,bevel=.008)
collar.rotation_euler.y=math.pi/2
box("Headshell",(length-.012,0,-.095),(.31,.184,.060),graphite,parent=arm_lift,bevel=.018,group=stock_head)
for x in (length-.104,length-.004):
    for y in (-.046,.046):
        cylinder("Headshell brass fastener",.020,.009,(x,y,-.061),machined,parent=arm_lift,segments=18,bevel=.002,group=stock_head)
box("Phono cartridge",(length+.025,0,-.184),(.185,.138,.126),dark,parent=arm_lift,bevel=.012,group=stock_head)
box("Ivory stylus carrier",(length+.022,0,-.273),(.132,.104,.058),cream,parent=arm_lift,bevel=.006,group=stock_head)
curve("Diamond cantilever",[(length+.039,0,-.294),(length+.014,0,DISC_Z-base_pivot[2]+.040),
                           (length,0,DISC_Z-base_pivot[2]+.0015)],.012,machined,parent=arm_lift)
tip = cylinder("Needle tip",.012,.025,(length,0,DISC_Z-base_pivot[2]+.0125),dark,parent=arm_lift,segments=12)
# A felt-lined brass yoke supports the arm in its returned position.
rest_az=yaw+RADIANS(31)
rest_len=1.65
rest_yaw=RADIANS(6.9)
rest_x=base_pivot[0]+rest_len*math.cos(rest_yaw)*math.cos(rest_az)+.14*math.sin(rest_az)
rest_y=base_pivot[1]+rest_len*math.cos(rest_yaw)*math.sin(rest_az)-.14*math.cos(rest_az)
rest_z=base_pivot[2]+rest_len*math.sin(rest_yaw)-.054
cylinder("Arm rest brass foot",.095,.033,(rest_x,rest_y,.485),machined,group=stock_arm,segments=40,bevel=.008)
cylinder("Arm rest post",.036,rest_z-.564,(rest_x,rest_y,(rest_z-.564)*.5+.50),arm_gold,group=stock_arm,segments=32)
for sign in (-1,1):
    coords=[]
    for across,up in ((0,-.064),(.037,-.061),(.071,-.035),(.086,.057)):
        coords.append((rest_x-across*sign*math.sin(rest_az),rest_y+across*sign*math.cos(rest_az),rest_z+up))
    curve("Felt-lined cue yoke",coords,.0125,rubber,group=stock_arm,bezier=True)
curve("Manual lift lever",[(2.385,1.36,.582),(2.49,1.38,.63),(2.536,1.38,.87)],.020,arm_gold,group=stock_arm)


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

def unfold(beat, start, rise):
    """An opening joint that stays deployed on later revolutions."""
    return eased((beat-start)/rise)

def activate_surface(keys,level,f):
    pleat,seed=keys
    pleat.value=1-eased((level-.12)/.88)
    seed.value=1-eased(level/.52)
    pleat.keyframe_insert(data_path="value",frame=f)
    seed.keyframe_insert(data_path="value",frame=f)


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



sleeve=add_object("Record sleeve stand",None,deck,loc=(-3.98,1.40,1.181))
sleeve.rotation_euler.z=RADIANS(11)
paper_cover=material("Sleeve cover","D9C29A",.66,paper_bump=True)
paper_print=material("Sleeve ink","273B44",.65,paper_bump=True)
paper_spot=material("Sleeve accent","975737",.59,paper_bump=True)
box("Separate standing sleeve",(0,.019,0),(2.282,.11,2.34),paper_cover,parent=sleeve,bevel=.018)
box("Sleeve dark spine",(-1.115,.025,0),(.048,.118,2.25),paper_print,parent=sleeve,bevel=.007)
for x in (-.74,.74):
    stand=MeshParts()
    stand.prism([(x,.055,-1.171),(x,.44,-1.171),(x,.071,-.62)],(1,0,0),.041,paper_print)
    stand.build("Sleeve stand foot",deck,sleeve)
text("Track title",TITLE,.273,(0,-.066,.83),paper_print,bold,sleeve,(math.pi/2,0,0),.93)
text("Artist name",ARTIST,.108,(0,-.068,-.944),paper_print,bold,sleeve,(math.pi/2,0,0),1.08)

def revolutions(q):
    # The first lap scans the sectors quickly. The follow-through is slower so
    # the scene remains readable. Both phases are continuous at the join.
    q=max(0.,q)
    if q<=7.6:
        return q/8
    if q>=8.4:
        return 1.0138+(q-8.4)*.0345
    u=(q-7.6)/.8
    return .95+.1*u+(.0345-.125)*.8*(u**3-.5*u**4)


floor=[]


def add_floor(tint, rim):
    if floor:
        raise ValueError("The shared floor can be built once.")
    for i in range(SECTOR_COUNT):
        theta=FIRST_SECTOR+i*SECTOR_ARC
        parts=MeshParts()
        for j in range(8):
            a=theta+SECTOR_ARC*(j/8-.499)+.00008
            b=theta+SECTOR_ARC*((j+1)/8-.499)-.00008
            polar_mesh(parts,.514,1.743,a,b,.003,.010,tint,tint)
            polar_mesh(parts,1.736,1.755,a,b,.012,.004,rim)
        floor.append(ground_finish(parts.build(f"Scored floor leaf {i+1:02d}",paper,rotor),theta))


def support_ready(x,y):
    angle=math.atan2(y,x)
    index=math.floor(((angle-FIRST_SECTOR+SECTOR_ARC*.5)%TAU)/SECTOR_ARC)
    return .5*index+.49


def place(name,xyz=(0,0,0),parent=None):
    return add_object(name,None,paper,parent if parent is not None else rotor,xyz)


camera=bpy.data.cameras.new("Full machine overview")
camera.type="ORTHO"
cam=add_object("Paper Vinyl camera",camera,lights)
scene.camera=cam

stage=SimpleNamespace(
    scene=scene, config=CONFIG, materials=material,
    surface=lambda name, kind, tone: surface(material, name, kind, tone),
    miniature_surface=lambda name, kind, tone: miniature(material, name, kind, tone),
    box=box, cylinder=cylinder, curve=curve,
    MeshParts=MeshParts, add_object=add_object, card_xy=card_xy, disc_xz=disc_xz,
    little_cylinder=little_cylinder, polar_mesh=polar_mesh, ease=eased, phase=phase_open, unfold=unfold,
    visible=set_hidden, move=key_location, rotate=key_rotation, scale=key_scale,
    fold=scaling, path=smoothpath, support_ready=support_ready, add_floor=add_floor,
    place=place, text=text, paper=paper, deck=deck, lights=lights, rotor=rotor,
    cover=sleeve, ground=ground, camera=cam, pivot=arm_rot, arm=arm_lift, tip=tip,
    arm_length=length, disc_x=DISC_X, disc_z=DISC_Z, disc_radius=DISC_R, needle_xy=(nx,ny),
    land=LAND_AT, lift=LIFT_AT, ending=timeline.ending, duration=LENGTH, beat=BEAT, fps=FPS,
    paper_cover=paper_cover, paper_print=paper_print, paper_spot=paper_spot,
)
update=None
if OPTIONS.world:
    world_path=OPTIONS.world.resolve()
    sys.path.insert(0,str(world_path.parent))
    module=runpy.run_path(str(world_path))
    for hook, original in (("build_case",stock_case), ("build_arm",stock_arm), ("build_head",stock_head)):
        if hook in module:
            original.hide_render=True
            original.hide_viewport=True
            module[hook](stage)
        else:
            # Earlier world modules may look up stock pieces directly in stage.deck.objects.
            for part in list(original.objects):
                deck.objects.link(part)
                original.objects.unlink(part)
    update=module["build"](stage)

world=bpy.data.worlds.new("Studio surroundings")
world.use_nodes=True
world.node_tree.nodes["Background"].inputs[0].default_value=(*color(CONFIG.get("ambient","486D77")),1)
world.node_tree.nodes["Background"].inputs[1].default_value=CONFIG.get("ambient_strength",.49)
scene.world=world
light("Wide paper softbox",CONFIG.get("key_position",[-4.3,-5.5,6.9]),(DISC_X,0,.7),
      CONFIG.get("key_power",1510),CONFIG.get("key_light","FFE1C6"),CONFIG.get("key_size",4.4))
light("Cool edge above the record",(1.0,3.9,4.9),(DISC_X,.3,.79),CONFIG.get("rim_power",1270),
      CONFIG.get("rim_light","8AC9E9"),3.4,1.5)
light("Warm tabletop bounce",(4.4,-1.6,3.6),(DISC_X,0,.7),CONFIG.get("fill_power",380),
      CONFIG.get("fill_light","ECB788"),2.8)
background=tabletop.node_tree
nodes=background.nodes
links=background.links
coordinates=nodes.new("ShaderNodeTexCoord")
noise=nodes.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value=.38
noise.inputs["Detail"].default_value=1.0
links.new(coordinates.outputs["Object"],noise.inputs[0])
ramp=nodes.new("ShaderNodeValToRGB")
colors=CONFIG.get("backdrop",["2D3947","566775"])
ramp.color_ramp.elements[0].position=.13
ramp.color_ramp.elements[1].position=.86
for i,tone in enumerate(colors):
    ramp.color_ramp.elements[i].color=(*color(tone),1)
links.new(noise.outputs["Fac"],ramp.inputs[0])
links.new(ramp.outputs[0],next(n for n in nodes if n.type=="BSDF_PRINCIPLED").inputs["Base Color"])

base_camera=CONFIG.get("camera",[1.18,-10.6,6.4])
target=Vector(CONFIG.get("camera_target",[-1.02,.08,.85]))
width=float(CONFIG.get("camera_width",9.7))
locked=CONFIG.get("camera_locked",True)
approach_scale=min(1., LAND_AT/.8)
for f in range(1,FRAME_END+1):
    t=(f-1)/FPS
    q=(t-LAND_AT)/BEAT
    lift_beat=(LIFT_AT-LAND_AT)/BEAT
    brake=eased((t-LIFT_AT)/1.18)
    early=min(1.,t/LAND_AT)
    landing=(TAU/(8*BEAT))*LAND_AT*(.5-early**3+.5*early**4)
    spin=landing if q<0 else -TAU*(revolutions(min(q,lift_beat)) + .031*brake)
    rotor.rotation_euler.z=spin
    rotor.keyframe_insert(data_path="rotation_euler",index=2,frame=f)
    lateral=1-eased((t/approach_scale-.12)/.59)+eased((t-LIFT_AT-.30)/.79)
    arm_rot.rotation_euler.z=yaw+lateral*RADIANS(31)
    arm_lift.rotation_euler.y=-RADIANS(10.8)*(1-eased((t-.64*approach_scale)/(LAND_AT-.64*approach_scale))
                             +eased((t-LIFT_AT)/.37)-.36*eased((t-LIFT_AT-.98)/.38))
    arm_rot.keyframe_insert(data_path="rotation_euler",index=2,frame=f)
    arm_lift.keyframe_insert(data_path="rotation_euler",index=1,frame=f)
    for i,(obj,keys) in enumerate(floor):
        power=unfold(q,.5*i,.43) if timeline.ending=="hold" else phase_open(q,.5*i,.43,lift_beat+.86+i*.023,.49)
        activate_surface(keys,power,f)
        set_hidden(obj,power>.00022,f)
    if update:
        update(f,t,q,spin)
    move=eased((t-2)/(max(2.,LIFT_AT-5.)))
    back=eased((t-LIFT_AT)/1.38)
    if locked:
        move=back=0.
    cam.location=(base_camera[0]-.24*move+.24*back,
                  base_camera[1],base_camera[2]-.24*move+.24*back)
    cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
    camera.ortho_scale=width-.27*move+.27*back
    if not locked:
        cam.keyframe_insert(data_path="location",frame=f)
        cam.keyframe_insert(data_path="rotation_euler",frame=f)
        camera.keyframe_insert(data_path="ortho_scale",frame=f)

scene.timeline_markers.new("Needle lands",frame=round(LAND_AT*FPS)+1)
if timeline.ending=="lift":
    scene.timeline_markers.new("Needle lifts",frame=round(LIFT_AT*FPS)+1)
scene.frame_set(round(.68*FRAME_END))
if OPTIONS.project_sound:
    editor=scene.sequence_editor or scene.sequence_editor_create()
    track=editor.strips.new_sound("Film mix",str(OPTIONS.project_sound.resolve()),1,scene.frame_start)
    track.sound.pack()
    track.sound.filepath="//"+OPTIONS.project_sound.name
    scene.render.use_sequencer=False
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(REVIEW_DIR/"paper-vinyl.blend"))
if OPTIONS.mode=="proof":
    ending_mark=LIFT_AT+.34 if timeline.ending=="lift" else LENGTH*.9
    marks=CONFIG.get("proof_times",[min(.6,LAND_AT*.6),LAND_AT+.05,LENGTH*.26,LENGTH*.51,LENGTH*.76,ending_mark,LENGTH-1/FPS])
    for i,t in enumerate(marks):
        scene.frame_set(max(1,min(FRAME_END,round(t*FPS)+1)))
        scene.render.filepath=str(REVIEW_DIR/f"proof_{i:02d}.png")
        bpy.ops.render.render(write_still=True)
elif OPTIONS.mode!="build":
    frames=REVIEW_DIR/"frames"
    frames.mkdir(exist_ok=True)
    scene.render.filepath=str(frames/"s_")
    bpy.ops.render.render(animation=True)
