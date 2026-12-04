"""Tapered limbs, laden boughs, sprays of needles and drifts of settled snow."""
from math import sin,cos,pi,tau
from mathutils import Vector
import random
def tube(p,points,radii,mat,n=9,vertical=1):
    idx=len(p.verts);P=[Vector(v) for v in points]
    for i,v in enumerate(P):
        t=(P[min(i+1,len(P)-1)]-P[max(0,i-1)]).normalized()
        ref=Vector((0,0,1)) if abs(t.z)<.91 else Vector((0,1,0))
        u=t.cross(ref).normalized();w=t.cross(u).normalized()
        for j in range(n):
            d=(u*cos(tau*j/n)+w*sin(tau*j/n))*radii[i];d.z*=vertical;p.verts.append(tuple(v+d))
    for i in range(len(P)-1):
        for j in range(n):
            k=(j+1)%n;b=idx+i*n;p.face((b+j,b+k,b+n+k,b+n+j),mat)
    p.face(tuple(idx+i for i in reversed(range(n))),mat);p.face(tuple(idx+(len(P)-1)*n+i for i in range(n)),mat)
def smooth(obj):
    for f in obj.data.polygons:f.use_smooth=True
    return obj
def pine(s,m,parent,at,h,seed,lean):
    rng=random.Random(seed);wood=s.MeshParts();snow=s.MeshParts();needles=s.MeshParts()
    def trunk(u):return Vector((lean*u*u+.03*sin(u*6),.065*sin(4*u),u*h))
    tube(wood,[trunk(i/17) for i in range(18)],[h*(.062*(1-i/18)**.8+.002) for i in range(18)],m['bark'],13)
    for j in range(24):
        u=.18+.79*(j+rng.uniform(-.21,.21))/24;a=j*2.39996+rng.uniform(-.23,.23)
        if seed==34 and .42<u<.67 and cos(a)>.05:continue
        D=Vector((cos(a),sin(a),0));side=Vector((-sin(a),cos(a),0));up=Vector((0,0,1))
        origin=trunk(u);L=h*(.67*(1-u)**.58+.055)*rng.uniform(.65,1.06)
        def curve(t):
            return origin+D*L*t+side*.047*sin(t*pi)+up*(L*(.36*t-.81*t*t+.18*t**5))
        tube(wood,[curve(k/14) for k in range(15)],[.039*h*(1-k/15)**.8+.003 for k in range(15)],m['bark'],8)
        # Each secondary shoot has its own bowed centreline. Fluffy irregular snow sits on top.
        for k in range(8):
            t=.15+.10*k;A=curve(t)
            for sign in (-1,1):
                H=(D*.52+sign*side*.85).normalized();span=L*(.34*(1-t)+.14)*rng.uniform(.72,1.18)
                def shoot(v):return A+H*span*v+up*(.045*sin(v*pi)-span*.38*v*v)
                S=[shoot(i/8) for i in range(9)]
                tube(wood,S,[.012*(1-i/10)+.002 for i in range(9)],m['bark'],5)
                for z in range(11):
                    v=(z+.35)/11;B=shoot(v)
                    for b in range(5):
                        ang=a+sign*.8+rng.uniform(-1.9,1.9);ll=rng.uniform(.047,.11)*min(1,h)
                        tip=B+Vector((ll*cos(ang),ll*sin(ang),rng.uniform(-.043,.034)));cross=Vector((-sin(ang),cos(ang),.2))*rng.uniform(.003,.006)
                        idx=len(needles.verts);needles.verts.extend([B-cross,B+cross,tip]);needles.face((idx,idx+1,idx+2),m['pine'] if b%3 else m['spruce'])
                if rng.random()>.08:
                    ns=[shoot(i/10)+up*(.018+.011*sin(i*pi/10)) for i in range(11)]
                    radii=[(.013+.048*sin(pi*i/10)**.63)*rng.uniform(.81,1.21)*min(1,h) for i in range(11)]
                    tube(snow,ns,radii,m['snow'],9,.67)
        ridge=[curve(i/15)+up*(.026+.022*sin(pi*i/15)) for i in range(2,16)]
        tube(snow,ridge,[.018+.044*max(0,sin(pi*i/(len(ridge)-1)))**.65 for i in range(len(ridge))],m['snow'],10,.72)
    for p,n in [(wood,'Wind-bent pine | bark'),(snow,'Snow load | undulating shoulders'),(needles,'Needle sprays | exposed underside')]:
        ob=p.build(n,s.paper,parent,at)
        if p is not needles:smooth(ob)

