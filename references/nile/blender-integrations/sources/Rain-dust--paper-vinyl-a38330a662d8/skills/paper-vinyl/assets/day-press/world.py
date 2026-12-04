"""Day Press, a paper citrus squeezer. Lengths are in the turntable rig's units."""
from math import cos, sin, pi, tau, radians


def colors(stage):
    if hasattr(stage, 'citrus_colors'):
        return stage.citrus_colors
    specs = {
        'ink': ('lacquer','143E46'), 'blue': ('lacquer','067F87'),
        'teal': ('paper','148D7D'), 'green': ('paper','4A9354'),
        'leaf': ('paper','93B94D'), 'peel': ('paper','EF5419'),
        'pulp': ('paper','F39516'), 'light': ('paper','FFC94C'),
        'cream': ('paper','F5DB99'), 'white': ('paper','F9ECC8'),
        'metal': ('brushed_metal','CFBC80'), 'red': ('lacquer','D94A23'),
    }
    stage.citrus_colors = {k:stage.surface('Day Press | '+k,*v) for k,v in specs.items()}
    return stage.citrus_colors


def citrus_disc(s, name, radius, parent, materials, at=(0,0,0), seed=True):
    m=materials
    p=s.MeshParts()
    for i in range(10):
        a,b=(i+.07)*tau/10,(i+.93)*tau/10
        wedge=[(.13*radius*cos((a+b)/2),.13*radius*sin((a+b)/2))]
        wedge += [(.84*radius*cos(a+(b-a)*j/5),.84*radius*sin(a+(b-a)*j/5)) for j in range(6)]
        s.card_xy(p,wedge,.025,.016,m['pulp'] if i%3 else m['light'],m['peel'])
        if seed and i%3==1:
            ang=(a+b)/2; x,y=.54*radius*cos(ang),.54*radius*sin(ang)
            offsets=[(-.060,0),(.01,-.019),(.052,0),(.01,.019)]
            s.card_xy(p,[(x+radius*(u*cos(ang)-v*sin(ang)),y+radius*(u*sin(ang)+v*cos(ang))) for u,v in offsets],.043,.004,m['white'])
    for r,z,depth,mat in [(radius,0,.018,m['peel']),(.93*radius,.018,.007,m['cream'])]:
        s.little_cylinder(p,0,0,z,r,depth,mat,steps=48)
    return p.build(name,s.paper,parent,at)


def shell(s,name,parent,at,profile,mats,segments=12):
    """A stack of connected, score-folded coaxial rings."""
    p=s.MeshParts()
    for r,z in profile:
        p.verts.extend([(r*cos(i*tau/segments),r*sin(i*tau/segments),z) for i in range(segments)])
    p.face(tuple(reversed(range(segments))),mats[0])
    for j in range(len(profile)-1):
        for i in range(segments):
            k=(i+1)%segments
            p.face((j*segments+i,j*segments+k,(j+1)*segments+k,(j+1)*segments+i),mats[(j if len(mats)>1 else 0)%len(mats)])
    p.face(tuple((len(profile)-1)*segments+i for i in range(segments)),mats[-1])
    return p.build(name,s.paper,parent,at)


def build_case(s):
    m=colors(s)
    for x in (-2.23,2.23):
        for y in (-1.76,1.76):
            s.cylinder('Isolating shoe',.19,.12,(x,y,.06),m['ink'],segments=18)
    for name,xyz,dims,mat,bevel in [
        ('Bottle green foot',(0,0,.16),(5.5,4.33,.2),'ink',.095),
        ('Pressed enamel body',(0,0,.278),(5.6,4.42,.25),'blue',.12),
        ('Citrus pith seam',(0,0,.408),(5.55,4.37,.085),'light',.041),
        ('Ivory worktop',(0,0,.452),(5.47,4.30,.084),'white',.039),
    ]:
        s.box(name,xyz,dims,m[mat],bevel=bevel)
    for i in range(15):
        s.box('Vent flute %02d'%i,(-1.0+i*.145,-2.205,.284),(.067,.025,.11),m['ink'],bevel=.012)
    for i in (-1,0,1):
        s.box('Orange cabinet pinstripe',(-1.98,-2.201,.277+i*.039),(.76,.015,.012),m['light'])
    for y,r in [(-1.57,.23),(-.94,.145)]:
        s.cylinder('Segmented enamel dial seat',r+.03,.04,(2.29,y,.508),m['ink'],segments=32)
        dial=s.cylinder('Pressed citrus control',r,.092,(2.29,y,.572),m['pulp'],segments=12,bevel=.008)
        s.box('Cream pointer',(.0,-r/2,.049),(.029,r*.63,.009),m['white'],parent=dial)


def build_arm(s):
    m=colors(s); x,y,_=s.pivot.location
    for radius,depth,z,color in [(.31,.075,.53,'ink'),(.26,.14,.64,'blue'),(.20,.19,.785,'cream'),(.152,.14,.93,'metal')]:
        s.cylinder('Enamel cue bearing',radius,depth,(x,y,z),m[color],segments=24,bevel=.015)
    L=s.arm_length
    for sign in (-1,1):
        s.curve('Forked press-link tonearm', [(-.37,sign*.078,0),(.24,sign*.084,0),(.72,sign*.075-.13,-.018),(L-.30,sign*.048-.08,-.047),(L-.08,0,-.081)],.032,m['blue'],parent=s.arm)
    s.box('Polished linkage bridge',(.02,0,0),(.48,.22,.08),m['metal'],parent=s.arm,bevel=.028)
    w=s.cylinder('Orange counterweight',.17,.30,(-.45,0,.014),m['red'],parent=s.arm,segments=12,bevel=.02)
    w.rotation_euler.y=pi/2


def build_counter(s):
    # The plinth feet meet the wood; the tiled sill carries daylight behind the press.
    oak = s.materials('Oiled counter | honey oak', '906A48', .53)
    plaster = s.materials('Glazed wall | shadow in joints', '658D87', .79)
    tile_colors = ('7DAAA3', '83AFA6', '79A69E')
    tiles = [s.surface('Celadon tile ' + hue, 'lacquer', hue) for hue in tile_colors]
    maple = s.materials('Sill | maple edge', 'BE996B', .62)
    sky = s.materials('Sunlit window glass', 'C4DCCA', .65, emit=.22)
    s.ground.hide_render = True
    s.box('Serving counter', (-1, -1, -.12), (21, 14, .24), oak, bevel=.035)
    s.box('Citrus bar | splashback', (-1, 3.7, .72), (21, .14, 1.44), plaster)
    for row in range(2):
        for col in range(12):
            x = (col - 6) * 1.7 + .85 * (row % 2)
            s.box('Hand-glazed backsplash tile', (x, 3.61, .36 + .72*row), (1.687, .045, .709), tiles[(2*col+row)%3], bevel=.009)
    s.box('Daylight | rear window', (-1, 3.81, 3.98), (22, .10, 5.1), sky)
    s.box('Window sill', (-1, 3.57, 1.46), (21, .36, .09), maple, bevel=.017)
    for x in (-6.0, 2.9, 7.0):
        s.box('Window stile', (x, 3.7, 3.9), (.10, .15, 5.1), maple, bevel=.009)


def build(s):
    build_counter(s)
    m=colors(s)
    s.scene.view_settings.exposure=-.52
    if s.scene.render.engine=='BLENDER_EEVEE':
        s.scene.eevee.taa_render_samples=28
    # Reserve the sleeve for a simple, screenprinted, two-colour orange.
    fruits=citrus_disc(s,'Sleeve | orange cross section',.755,s.cover,m,(0,-.076,-.06))
    fruits.rotation_euler.x=pi/2
    leaf=s.MeshParts()
    leaf.xz([(-.54,.44),(-.76,.55),(-.88,.80),(-.55,.74),(-.38,.56)],-.12,.026,m['teal'])
    leaf.xz([(-.55,.46),(-.68,.60),(-.83,.74),(-.57,.62)],-.124,.004,m['ink'])
    leaf.build('Sleeve | leaf and midrib',s.paper,s.cover)
    # The first cue prints a peel ribbon from the outer groove to the spindle.
    axle=s.place('Ribbon anchored at the needle groove',parent=s.rotor)
    nx,ny=s.needle_xy
    from math import atan2,hypot
    theta=atan2(ny,nx-s.disc_x); r=hypot(nx-s.disc_x,ny)
    axle.location=(r*cos(theta),r*sin(theta),.015)
    axle.rotation_euler.z=theta+pi
    p=s.MeshParts()
    s.card_xy(p,[(0,-.036),(r-.12,-.09),(r,.0),(r-.12,.09),(0,.036)],.0,.012,m['pulp'],m['cream'])
    stripe=p.build('Run-in | peel ribbon score',s.paper,axle)
    floor=[]
    # A folded peel mat opens outward in overlapping radial folds.
    for i in range(12):
        radial=s.place('Mat | tangent score %02d'%i)
        a=i*tau/12
        radial.rotation_euler.z=a
        radial.location=(.39*cos(a),.39*sin(a),.03)
        p=s.MeshParts()
        s.card_xy(p,[(0,-.095),(.65,-.24),(1.03,-.29),(1.17,-.19),(1.22,0),(1.17,.19),(1.03,.29),(.65,.24),(0,.095)],0,.016,m['cream'] if i%2 else m['light'],m['pulp'])
        s.card_xy(p,[(.18,-.012),(.98,-.021),(1.14,0),(.98,.021),(.18,.012)],.017,.004,m['pulp'])
        ob=p.build('Mat | scored citrus leaf %02d'%i,s.paper,radial)
        floor.append(ob)
    body=s.place('Press | center folding assembly',(0,0,.063))
    # Let the rear cheeks pass directly in front of the fruit during the silent bar.
    body.rotation_euler.z=radians(-86)
    shell(s,'Octagonal turquoise pedestal',body,(0,0,0),[(.70,0),(.70,.07),(.59,.12),(.58,.17)], [m['ink'],m['blue'],m['teal']])
    shell(s,'Orange tray | drip pan',body,(.14,0,.17),[(.40,0),(.40,.07),(.45,.10),(.48,.18)], [m['metal'],m['blue'],m['teal']])
    shell(s,'Fruit holder | cream china',body,(.18,0,.35),[(.21,0),(.26,.10),(.40,.18),(.40,.22)], [m['cream'],m['white'],m['blue']])
    shell(s,'Fruit | orange rind and pith',body,(.18,0,.56),[(.36,0),(.37,.055),(.32,.14),(.23,.205),(.10,.244),(.02,.248)], [m['cream'],m['peel'],m['pulp'],m['pulp'],m['light']],16)
    # Flat upright cheeks have a long open throat so the fruit stays visible.
    for y in (-.13,.10):
        p=s.MeshParts()
        p.xz([(-.59,.12),(-.39,.12),(-.38,.66),(-.26,1.08),(-.39,1.34),(-.44,1.43),(-.57,1.44),(-.68,1.32),(-.67,.59)],y,.055,m['blue'],m['ink'])
        p.xz([(-.553,.23),(-.507,.24),(-.506,.70),(-.43,1.04),(-.48,1.08),(-.564,.70)],y-.004,.065,m['teal'])
        p.build('Folded enamel cheek',s.paper,body)
    pivot=s.place('Press | hand lever axle',(-.49,0,1.33),body)
    p=s.MeshParts()
    p.xz([(-.11,-.075),(.76,-.078),(.97,-.044),(1.49,.12),(1.51,.19),(1.42,.24),(.88,.047),(.59,.066),(-.08,.092),(-.145,.03)],-.071,.142,m['ink'],m['blue'])
    p.xz([(1.06,.039),(1.48,.146),(1.53,.22),(1.49,.29),(1.40,.30),(.999,.132)],-.093,.186,m['red'],m['peel'])
    p.build('Long press lever | orange insulated handle',s.paper,pivot)
    for side in (-1,1):
        pin=s.cylinder('Hinge rivet',.099,.05,(0,side*.177,0),m['light'],parent=pivot,segments=20,bevel=.008)
        pin.rotation_euler.x=pi/2
    piston=s.place('Press | vertical plunger',(.18,0,0),body)
    shell(s,'Press | faceted orange bell',piston,(0,0,0),[(.395,0),(.41,.065),(.32,.145),(.13,.215)], [m['ink'],m['peel'],m['pulp']])
    s.box('Press | sliding follower stem',(0,0,.358),(.075,.09,.34),m['metal'],parent=piston,bevel=.01)
    s.box('Press | horizontal roller slot',(.02,0,.53),(.32,.15,.08),m['blue'],parent=piston,bevel=.018)
    foliage=[]
    for i,(x,y,a) in enumerate([(-.22,-.91,-1.88),(.19,1.0,1.34)]):
        bed=s.place('Orchard | folded cutting %02d'%i,(x,y,.059))
        bed.rotation_euler.z=a
        for j,ang in enumerate((-.32,.28)):
            fold=s.place('Orchard | leaf midrib',parent=bed)
            fold.rotation_euler.z=ang
            lp=s.MeshParts()
            outline=[(0,0),(.16,-.13),(.40,-.165),(.58,-.11),(.79,0),(.44,0)]
            s.card_xy(lp,outline,.01,.019,m['teal'],m['ink'])
            s.card_xy(lp,[(x,-y) for x,y in outline],.01,.019,m['leaf'] if j==0 else m['green'])
            blade=lp.build('Orchard | bicolour paper leaf',s.paper,fold)
            foliage.append((blade,i,j))
    # Playback follows the actual low transient grid, with the 2.98 second rest left open.
    attacks=[1.12,1.74,2.36,3.60,4.22,4.84,5.46]
    replies=[.81,1.43,2.05,2.67,3.91,4.53,5.15]
    for t in attacks:
        s.scene.timeline_markers.new('Orange meets the press',frame=1+round(t*s.fps))
    for t in replies:
        s.scene.timeline_markers.new('Leaf tip answers',frame=1+round(t*s.fps))
    s.scene.timeline_markers.new('Rest | hold open',frame=1+round(2.98*s.fps))
    def bump(t,mark,prep,recovery):
        dt=t-mark
        if dt< -prep or dt>recovery:return 0.
        return s.ease((dt+prep)/prep) if dt<0 else 1-s.ease(dt/recovery)
    def update(f,t,beat,spin):
        feed=s.ease((t-.49)/.17)
        s.scale(stripe,(max(.001,feed),1,1),f)
        s.visible(stripe,feed>.002,f)
        for i,ob in enumerate(floor):
            opened=s.ease((t-.59-i*.016)/.25)
            s.rotate(ob,(0,-1.42*(1-opened),0),f)
            s.scale(ob,(max(.005,opened),max(.005,opened),1),f)
            s.visible(ob,opened>.012,f)
        erected=s.ease((t-.68)/.30)
        s.scale(body,(max(.004,erected),max(.004,erected),max(.008,erected)),f)
        press=max(bump((f-1)/s.fps,round(at*s.fps)/s.fps,.19,.26) for at in attacks)
        phi=.67*(1-press)
        s.rotate(pivot,(0,-phi,0),f)
        s.move(piston,(.18,0,.808+.75*sin(phi)),f)
        for ob,i,j in foliage:
            opened=s.ease((t-.81-.17*i-.078*j)/.31)
            flutter=max(bump(t,at+.023*i+.016*j,.092,.20) for at in replies)
            s.scale(ob,(max(.001,opened),max(.001,opened),1),f)
            s.rotate(ob,(0,-(.19+.14*j+.64*flutter)*opened,0),f)
            s.visible(ob,opened>.01,f)
    return update
