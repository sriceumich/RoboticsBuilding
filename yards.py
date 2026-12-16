"""Outdoor research modules, in the building frame.

Camera and plan references constrain the bed alignments. The tread profiles,
stone field, vegetation, terrain samples and grades are reconstructed estimates.
"""
from math import sin, cos, pi, exp, radians
from random import Random
import shapely as sh
import numpy as np
from geometry import rectangle, prism
from partitions import xy

GROUP='L1/outdoors'
# The garden runs diagonally along the west arc of the walking laboratory.
ANGLE=-15
def garden(u,v):
    a=radians(ANGLE)
    return -11.8+u*cos(a)-v*sin(a),12+v*cos(a)+u*sin(a)

def mars(u,v):
    # Parallelogram between the service drive and the footpath.
    return 82.3+9.1*u+9.1*v,18.4-1.65*u+15.75*v

def footprints():
    from fabric import envelope
    wall=[]
    for kind,run in envelope(1):
        if run[0]==(220,230) or wall:
            wall.extend([xy(*p) for p in run[:-1]])
            if run[-1][1]==542:
                wall.append(xy(*run[-1]))
                break
    if not wall:raise ValueError('The west apron requires a matching wall')
    w=sh.Polygon(wall+[(-13.4,-4.45),(-21.95,-1.8),(-13.0,31.9),(-11.4,34.0)])
    e=sh.Polygon([(xy(823,542)[0],5.8),(82.0,15.75),(92.25,15.36),(101.47,32.94),
                  (91.25,35.28),(73.30,29.7),(xy(823,542)[0],24.7)])
    return w,e

def place(k,m,pos=(0,0),z=0,angle=0):
    k.place(m.name,(*pos,z),angle,GROUP)

def rail(m,mat,points,z,w,h,solid=False):
    for a,b in zip(points,points[1:]):
        m.beam(mat,(*a,z),(*b,z),w,h,solid)

def hill(m,mat,p,grid,base,collision):
    """Sealed regular height field with independent convex contact wedges."""
    def samples(nx,ny):
        return np.array([[p(i/nx,j/ny) for j in range(ny+1)] for i in range(nx+1)])
    def cells(v):
        for a,b in zip(v,v[1:]):
            for u,w,s,t in zip(a,b,b[1:],a[1:]):
                yield (u,w,s)
                yield (u,s,t)
    vs=samples(*grid)
    faces=list(cells(vs))
    border=np.concatenate([vs[:-1,0],vs[-1,:-1],vs[:0:-1,-1],vs[0,:0:-1]])
    center=vs.mean(axis=(0,1))
    center[2]=base
    for a,b in zip(border,np.roll(border,-1,axis=0)):
        lo=(*a[:2],base)
        hi=(*b[:2],base)
        faces.extend(rectangle(lo,hi,b,a))
        faces.append((hi,lo,center))
    m.add(mat,faces)
    if collision:
        for tri in cells(samples(*collision)):
            mesh=np.array(prism([pt[:2] for pt in tri],base,1.))
            for pt in tri:
                select=((mesh[:,:,:2]==pt[:2]).all(2)) & (mesh[:,:,2]==1.)
                mesh[select,2]=pt[2]
            m.hulls.append(mesh)

def rock(m,mat,center,r,seed,solid=False):
    # Tilted split faces from matched polygonal rings. Angular variation is
    # shared by all courses, keeping the upper rim inside the base footprint.
    rng=Random(seed)
    n=(9,7,5)[m.lod]
    rings=[]
    fac=rng.uniform(.48,.92)
    tilt=rng.uniform(-.22,.22)
    a=rng.uniform(0,2*pi)
    phi=[a+(i+rng.uniform(-.24,.24))*2*pi/n for i in range(n)]
    outline=np.array([(cos(t),sin(t)*fac) for t in phi])
    outline*=np.array([rng.uniform(.81,1.18) for i in phi])[:,None]
    profile=[(-.54,.54),(-.12,.96),(.29,.88),(.66,.49)] if not m.lod else [(-.54,.46),(.05,1.),(.63,.47)]
    for h,w in profile:
        ring=[]
        for x,y in outline:
            ring.append(np.add(center,r*np.array([x*w+h*.16,y*w,h+tilt*x*w+rng.uniform(-.079,.075)])))
        rings.append(np.array(ring))
    faces=[]
    for bottom,top in zip(rings,rings[1:]):
        for i in range(n):
            faces.extend(rectangle(bottom[i-1],bottom[i],top[i],top[i-1]))
    for ring in (rings[0][::-1],rings[-1]):
        mid=ring.mean(axis=0)
        for i in range(n):faces.append([ring[i-1],ring[i],mid])
    m.add(mat,faces)
    if solid:
        rr=.77*r
        m.hulls.append(np.array(prism([(rr*cos(i*pi/3),rr*fac*sin(i*pi/3))
                                       for i in range(6)],-.36*r,.52*r))+center)

def dune(u,v):
    x,y=mars(u,v)
    h=1.21*exp(-((u-.54)/.222)**2-((v-.57)/.192)**2)
    h+=.36*exp(-((u-.51)/.248)**2-((v-.31)/.196)**2)
    ripple=.038*sin(4.1*x+1.7*y)+.022*sin(7.5*y-1.1*x)+.014*cos(11*x+12*y)
    return x,y,.014+max(0.,h*(1+.055*sin(x*2.28)+.055*cos(y*3))+ripple*max(0.,sin(pi*u)*sin(pi*v)))

def mars_yard(k):
    m=k.part('mars_regolith')
    hill(m,'mars_soil',dune,[(52,72),(26,36),(13,18)][k.lod],-.143,(10,14))
    boundary=[mars(*p) for p in ((0,0),(1,0),(1,1),(0,1),(0,0))]
    rail(m,'yard_concrete',boundary,.002,.145,.07)
    place(k,m)
    m=k.part('mars_verge')
    patch=sh.Polygon([(71.,22.31),(81.18,18.63),(89.43,32.88),(73.55,29.18)])
    m.plate('yard_grass',patch,-.082,.006)
    rail(m,'yard_concrete',list(patch.exterior.coords),.012,.135,.069)
    for x,y in [(75.9,27.5),(77.63,27.5)]:
        m.box('yard_concrete',(x,y,.07),(1.64,1.31,.14))
        m.box('graphite',(x,y,.79),(1.49,1.17,1.32))
        m.box('charcoal',(x,y,1.48),(1.54,1.19,.074),solid=False)
        if not m.lod:
            for i in range(5):
                m.box('dark',(x,y-.592,.5+.042*i),(1.31,.017,.023),solid=False)
    place(k,m)
    m=k.part('mars_boulder_field')
    rng=Random(655)
    for i in range([177,88,42][k.lod]):
        u,v=rng.uniform(.041,.96),rng.uniform(.038,.962)
        if i<34:
            u,v=rng.uniform(.23,.833),rng.uniform(.293,.826)
        r=rng.uniform(.123,.326) if i<35 else rng.uniform(.027,.108)
        x,y,z=dune(u,v)
        rock(m,'mars_stone' if i%4 else 'mars_soil',(x,y,z+.07*r),r,218+i,i<35)
    place(k,m)

def course_steps(k):
    # The tiers wind between unequal radii, spreading wider toward the south.
    # Follow a common eccentric centre so intermediate risers never cross.
    for j in range(7):
        m=k.part('garden_tread_%02d'%(j+1))
        def edge(t):
            # Squared ellipse with a long, nearly straight west tangent.
            c,s=cos(t),sin(t)
            u=(2.17-.194*j)*c-.163*j
            v=(6.52-.352*j)*s+.141*j
            return (u+.181*(c+1)*sin(.46*v),v)
        n=[84,42,28][m.lod]
        pts=[edge(i*2*pi/n) for i in range(n)]
        top=.16+.131*j
        if m.lod:
            m.plate('yard_concrete',sh.Polygon(pts),top-.157,top,False)
        else:
            # A 12 mm cast nosing radius forms the highlight above each riser.
            centre=np.array((-.163*j,.141*j))
            d=np.roll(pts,-1,axis=0)-np.roll(pts,1,axis=0)
            inside=d[:,::-1]*[-1,1]/np.linalg.norm(d,axis=1)[:,None]
            def ring(offset,z):
                return np.column_stack((pts+offset*inside,np.full(n,z)))
            rings=[ring(0,top-.157),ring(0,top-.012),ring(.004,top-.003),ring(.012,top)]
            faces=[]
            for a,b in zip(rings,rings[1:]):
                for i in range(n):
                    faces.extend(rectangle(a[i-1],a[i],b[i],b[i-1]))
            for rim in [rings[0][::-1],rings[-1]]:
                for i in range(n):
                    faces.append([rim[i-1],rim[i],(*centre,rim[0,2])])
            m.add('yard_concrete',faces)
        # The tier outline is convexified in narrow slices for collision.
        poly=sh.Polygon([edge(i*2*pi/24) for i in range(24)])
        for tr in sh.get_parts(sh.constrained_delaunay_triangles(poly)):
            m.hulls.append(np.asarray(prism(list(sh.orient_polygons(tr).exterior.coords)[:3],top-.157,top)))
        if not m.lod:
            for i in range(4):
                t=-.95+i*.63
                a=edge(t)
                b=(a[0]-(1.4 if j==6 else .54),a[1]+.12)
                m.beam('charcoal',(*a,top-.0035),(*b,top-.0035),.008,.01)
                m.beam('charcoal',(*a,top-.133),(*a,top-.004),.009,.01)
        place(k,m,garden(-.88,0),angle=ANGLE)

def garden_ramp(k):
    # South extension of the cast steps. Hold the south run planar so each
    # score follows the actual slope at every resolution.
    m=k.part('garden_scored_ramp')
    def ramp(s,t):
        return -3.02+(3.68-1.93*t*t)*s,-12+9.32*t,.047+.895*min(1,t/.75)
    hill(m,'yard_concrete',ramp,[(8,32),(6,16),(4,8)][k.lod],-.137,(4,16))
    if k.lod<2:
        for i in range(7):
            x=-2.22+i*.245
            a,b=[(x,y,z-.004) for _,y,z in (ramp(0,.245),ramp(0,.427))]
            m.beam('charcoal',a,b,.043,.014)
            if not k.lod:
                m.beam('concrete',np.add(a,[.026,0,.004]),np.add(b,[.026,0,.004]),.009,.01)
        for t in (.125,.5,.75,.875):
            m.beam('charcoal',ramp(.006,t),ramp(.994,t),.011,.008)
    place(k,m,garden(0,0),angle=ANGLE)

def sand(u,v):
    # Corrugated sand approach, fading at the edge of the crushed rock.
    x,y=-2.95+3.71*u,6.58+4.56*v
    h=(.35+.11*cos(6*u+14*v)+.145*sin(19*v-1.9*u))*sin(pi*u)*sin(pi*v)
    return x,y,.018+h

def garden_hurdle(k):
    m=k.part('garden_sand_hummocks')
    hill(m,'yard_sand',sand,[(28,48),(14,24),(7,12)][k.lod],-.102,(6,18))
    rng=Random(1254)
    for i in range((100,35,12)[k.lod]):
        x,y,z=sand(rng.uniform(.07,.94),rng.uniform(.05,.96))
        if abs(y-9.35)<.36:continue
        r=rng.uniform(.15,.35) if i<12 else rng.uniform(.04,.115)
        rock(m,'mars_stone' if i%3 else 'yard_gravel',(x,y,z),r,780+i,i<12)
    place(k,m,garden(0,0),angle=ANGLE)
    m=k.part('garden_field_hurdle')
    for d in (-1,1):
        x=1.04*d
        m.box('satin',(x,0,.78),(.208,.251,1.582))
        if k.lod<2:
            m.box('graphite',(x,0,.087),(.36,.41,.173),solid=False)
            m.box('aluminium',(x,0,1.574),(.219,.257,.026),solid=False)
            if not k.lod:
                for y in (-.126,.126):
                    for z in (.711,.862,1.385,1.521):
                        m.rod('steel',(x,y,z),(x,y*1.077,z),.015,8)
    for z in (.78,1.45):
        m.box('satin',(0,0,z),(1.89,.155,.231))
        if k.lod<2:
            m.box('aluminium',(0,0,z+.114),(1.89,.161,.017),solid=False)
    place(k,m,garden(-1.04,9.35),angle=ANGLE)

def garden_bed(k):
    m=k.part('garden_test_lane')
    # Separate quiet strips for crushed rock, exposed sand and the stepping area.
    poly=sh.Polygon([garden(u,v) for u,v in [(-3.7,-12.7),(.6,-13.72),(2.83,-10.1),
         (3.58,.2),(3.23,9.6),(1.8,12.83),(-3.4,12.2)]])
    m.plate('yard_gravel',poly,-.18,.002)
    edge=[garden(.24*sin(i*.70)+1.39,-10+.91*i) for i in range(23)]
    m.plate('yard_sand',sh.Polygon([garden(-3.25,-11.32),garden(.82,-11.32),*edge,
                                    garden(.82,11.2),garden(-3.20,11.2)]),-.072,.014)
    # Darker bedding beneath the mixed stones, beside a pale gravel verge.
    ribbon=[(1.19+.23*sin(.82*v)+.57*exp(-((v-5.44)/.93)**2),v)
            for v in np.linspace(-10.1,10,26)]
    outline=[garden(u,v) for u,v in ribbon]+[garden(u+.805,v) for u,v in reversed(ribbon)]
    m.plate('charcoal',sh.Polygon(outline),-.052,.017,False)
    rail(m,'yard_concrete',list(poly.exterior.coords),.008,.124,.086)
    if k.lod<2:
        # Saw cuts in the existing apron slab. No lip across lab entrances.
        for v,w in [(-10,6.31),(-7.5,6.97),(-5,7.51),(-2.5,8.06),(0,8.44),
                    (2.5,8.68),(5,8.77),(7.5,8.73),(10,8.52),(12.5,8.17),
                    (15,7.46),(17.5,6.73)]:
            a=-4.85 if v>12.5 else 2.38
            rail(m,'charcoal',[garden(a,v),garden(w,v)],-.016,.013,.008)
        rail(m,'charcoal',[garden(4.16,-11.2),garden(4.16,17.5)],-.015,.016,.008)
    place(k,m)
    m=k.part('garden_cobbles')
    rng=Random(421)
    # Larger loose pieces sit on the inside edge of the gravel. Keep the
    # apron and the flat walking strip east of the course clear.
    for i,(u,v,r) in enumerate([(-1.95,7.24,.355),(-2.34,7.63,.253),(.45,7.8,.26),
              (.88,-8.2,.25),(.89,-8.98,.36),(.84,-7.07,.33),(.43,-6.26,.21)]):
        rock(m,'mars_stone',(*garden(u,v),.046),r,552+i,True)
    for i in range((536,162,41)[k.lod]):
        v=rng.uniform(-10.15,10.1)
        band=rng.random()
        u=1.15+.23*sin(.82*v)+1.34*band
        if (u-2.82)**2+(v-2.89)**2<1.24 or (u-1.30)**2+(v-5.44)**2<.14:continue
        r=rng.uniform(.044,.119) if band<.65 else rng.uniform(.028,.064)
        mat=('charcoal','mars_stone','graphite','charcoal','yard_gravel')[i%5] if band<.65 else 'yard_gravel'
        rock(m,mat,(*garden(u,v),.014),r,332+i)
    place(k,m)
    course_steps(k)
    garden_ramp(k)
    garden_hurdle(k)

def curve(v):
    return -3.61+.67*(v/15)**2

def berm(u,v):
    t=-13.8+28.8*v
    x,y=garden(-5.82+(curve(t)+5.82)*u,t)
    return x,y,.022+.85*(.97-.31*u+.18*sin(8*v))*min(1,12*v,12*(1-v))

def garden_retaining(k):
    m=k.part('garden_retaining_wall')
    hill(m,'yard_grass',berm,[(12,56),(6,28),(4,14)][k.lod],-.156,(2,10))
    path=[garden(curve(y),y) for y in np.linspace(-13.6,13.8,29)]
    rail(m,'yard_concrete',path,.40,.18,.89,True)
    rail(m,'yard_concrete',path,.847,.19,.021)
    place(k,m)
    m=k.part('garden_bank_boulders')
    rng=Random(712)
    for i in range((53,28,14)[k.lod]):
        r=rng.uniform(.29,.65) if i<14 else rng.uniform(.111,.25)
        p=berm(rng.uniform(.28,.7),.09+.83*((i*.618)%1))
        rock(m,'mars_stone' if i%3 else 'yard_gravel',p,r,1204+i,i<14)
    place(k,m)
    m=k.part('garden_prairie_clump')
    rng=Random(101)
    for j in range((24,9,3)[k.lod]):
        a=2*pi*rng.random()
        r=rng.uniform(.13,.39)
        h=rng.uniform(.23,.55)
        # Closed tapered blades, with the base skirt buried just into the grade.
        d=np.array([cos(a),sin(a),0])
        v=np.array([-d[1],d[0],0])
        lo=.16*r*d+[0,0,-.16]
        mid=.41*r*d+[0,0,.64*h]
        top=r*d+[0,0,h]
        def tri(p):
            return [p-.021*v,p+.021*v,p-.012*d]
        A,B=tri(lo),tri(mid)
        faces=[A[::-1]]
        for i in range(3):
            faces.extend(rectangle(A[i-1],A[i],B[i],B[i-1]))
            faces.append([B[i-1],B[i],top])
        m.add('green' if j%3 else 'yard_grass',faces)
    rng=Random(1804)
    for i in range(124):
        x,y,z=berm(rng.uniform(.19,.89),(i+.5)/124)
        place(k,m,(x,y),z,rng.random()*360)

def garden_poles(k):
    m=k.part('garden_capture_mast')
    n=(20,12,8)[k.lod]
    m.rod('black',(0,0,-.056),(0,0,6.85),.081,n,True)
    m.rod('graphite',(0,0,.018),(0,0,.27),.146,n)
    m.rod('light',(0,0,6.82),(0,0,7.7),.083,n)
    m.rod('seal',(0,0,7.67),(0,0,7.731),.09,n)
    if k.lod<2:
        for z in [.45,5.83]:
            m.rod('graphite',(0,0,z),(0,0,z+.047),.102,n)
        m.box('black',(.122,0,5.85),(.18,.042,.042),solid=False)
        m.box('seal',(.224,0,5.82),(.16,.106,.104),solid=False)
        m.rod('screen',(.301,0,5.82),(.322,0,5.82),.035,16)
    for u in (-3.28,3.51):
        for v in (-10,-4,3,9):
            place(k,m,garden(u,v),.02,ANGLE+(180 if u>0 else 0))

def build(k):
    west,east=footprints()
    for name,patch in [('garden_apron',west),('mars_apron',east)]:
        m=k.part(name)
        m.plate('yard_concrete',patch,-.231,-.014)
        place(k,m)
    mars_yard(k)
    garden_bed(k)
    garden_retaining(k)
    garden_poles(k)
