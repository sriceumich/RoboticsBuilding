"""Open stair at 2247 / 3245, based on AC-02, AC-03 and AC-04.

The stair rises west from L2 to L3. The opening continues to L4, where
the perimeter partitions look into the well. Finishes are illustrative.
"""
import numpy as np
import shapely as sh
from geometry import BOX
from seating import proxy
from partitions import PX, Z, xy

TOP=486
BASE=555
NORTH=319.5
SOUTH=332.
WIDTH=(SOUTH-NORTH)*PX
RUN=(BASE-TOP)*PX
LANDING=11*PX
FLIGHT=(RUN-LANDING)/2
HEIGHT=Z[2]-Z[1]
RISE=HEIGHT/24
GOING=FLIGHT/11
ORIGIN=xy(TOP,(SOUTH+NORTH)/2)


def opening(level):
    """Return the well in building plan coordinates, in metres."""
    if level==3:
        loop=[(487,296.5),(566.5,296.5),(566.5,NORTH),(BASE,NORTH),
              (BASE,SOUTH),(TOP,SOUTH),(TOP,NORTH),(487,NORTH)]
    elif level==4:
        loop=[(488,296.5),(566.5,296.5),(566.5,333),(488,333)]
    else:
        return sh.Polygon()
    return sh.Polygon([xy(x,y) for x,y in loop])


def steps():
    """Tread intervals in local eastings, from the upper floor down."""
    for i in range(11):
        yield GOING*i,GOING*(i+1),HEIGHT-(i+1)*RISE
    yield FLIGHT,FLIGHT+LANDING,HEIGHT/2
    for i in range(11):
        start=FLIGHT+LANDING+GOING*i
        yield start,start+GOING,(11-i)*RISE


def strip(m,mat,y,width,a,b,low,high,solid=False):
    """Shear the two ends vertically. The glass joins are plumb at landings."""
    t=BOX.copy()
    u=t[:,:,0]+.5
    t[:,:,0]=a[0]+.0005+u*(b[0]-a[0]-.001)
    t[:,:,1]=y+width*t[:,:,1]
    t[:,:,2]=low+t[:,:,2]*(high-low)+(high-low)*.5+a[1]+u*(b[1]-a[1])
    m.add(mat,t,solid)


def flight(m):
    side=WIDTH/2-.042
    for a,b,z in steps():
        x=(a+b)*.5
        proxy(m,(x,0,z-RISE*.5),(b-a,WIDTH-.036,RISE))
        m.box('satin',(x,0,z-RISE*.5-.018),(b-a-.001,WIDTH-.036,RISE-.036),solid=False)
        m.box('graphite',(x,0,z-.019),(b-a+.007,WIDTH-.032,.037),solid=False)
        if m.lod<2:
            m.box('aluminium',(b-.013,0,z-.008),(.034,WIDTH-.037,.016),solid=False)
            m.box('maize',(b-.032,0,z-.0005),(.018,WIDTH-.161,.003),solid=False)
        if not m.lod:
            for dx in (.069,.085):
                m.box('seal',(b-dx,0,z),(.006,WIDTH-.184,.002),solid=False)
    # There are twelve risers per flight. The upper slab and middle
    # landing each supply the last walking surface of a flight.
    points=((0,HEIGHT),(FLIGHT,HEIGHT*.5+RISE),
            (FLIGHT+LANDING,HEIGHT*.5+RISE),(RUN,RISE))
    for s in (-1,1):
        y=side*s
        for j,(a,b) in enumerate(zip(points,points[1:])):
            # Panels have a separate steel base channel and a continuous
            # tubular cap. A second rail on the inside is fixed to the posts.
            strip(m,'white',y,.078,a,b,-RISE,.017)
            strip(m,'aluminium',y,.056,a,b,.016,.077)
            strip(m,'glass_clear',y,.018,a,b,.061,1.056,True)
            m.rod('steel',(a[0]+.002,y,1.066+a[1]),(b[0]-.002,y,1.066+b[1]),.023,12 if m.lod==0 else 6)
            if not m.lod:
                strip(m,'maize',y+.042*s,.008,a,b,-.137,-.043)
                m.rod('aluminium',(a[0]+.002,y-s*.061,.846+a[1]),(b[0]-.002,y-s*.061,.846+b[1]),.018,12)
            n=1 if j==1 else 3
            for i in range(n+(j==2)):
                u=i/n
                x=a[0]+.0005+u*(b[0]-a[0]-.001)
                z=a[1]+u*(b[1]-a[1])
                # A small horizontal offset keeps adjacent rod end caps
                # separate within the same joint sleeve.
                if i==0:x+=.008
                if i==n:x-=.016
                m.rod('steel',(x,y,z-.004),(x,y,z+1.08),.019,10 if not m.lod else 6)
                if not m.lod:
                    m.rod('steel',(x,y,z+.846),(x,y-s*.063,z+.846),.009,8)
                    m.rod('steel',(x,y,z+.014),(x,y,z+.109),.029,12)
    # Boxed soffits follow the step line clear of the floor at both ends.
    upper=(0,HEIGHT-RISE-.015)
    middle=(FLIGHT,HEIGHT*.5-.015)
    edge=(FLIGHT+LANDING,HEIGHT*.5-.015)
    lower=(edge[0],edge[1]-RISE)
    foot=(RUN-GOING*.8,RISE*.8-.015)
    for a,b in ((upper,middle),(middle,edge),(lower,foot)):
        strip(m,'white',0,WIDTH-.101,a,b,-.120,0)


def guard(m,p,q):
    """Short L3 glass returns at the exposed edges of the well."""
    a=np.array([*xy(*p),0])
    b=np.array([*xy(*q),0])
    length=np.linalg.norm(b-a)
    unit=(b-a)/length
    for material,z,w,h in (('steel',.056,.086,.112),('glass_clear',.582,.021,.972)):
        m.beam(material,a+[0,0,z],b+[0,0,z],w,h,True)
    m.rod('steel',a+[0,0,1.073],b+[0,0,1.073],.025,12 if not m.lod else 6)
    if m.lod<2:
        for u in (.025,length*.5,length-.025):
            pos=a+unit*u
            m.rod('aluminium',pos+[0,0,.082],pos+[0,0,1.089],.019,8)


def build(k):
    flight(k.part('commons_stair'))
    k.place('commons_stair',(*ORIGIN,Z[1]),group='L2/stairs')
    m=k.part('commons_guard')
    guard(m,(486.55,296),(486.55,NORTH))
    guard(m,(555.44,331.99),(555.44,320))
    guard(m,(555.1,319.93),(567,319.93))
    k.place('commons_guard',(0,0,Z[2]),group='L3/rails')


def check(k):
    """Compare the actual collision treads to both landings and the slab cuts."""
    from fabric import slab
    m=k.parts['commons_stair']
    assert len(m.hulls)==23+6
    tops=[h[:,:,2].max() for h in m.hulls[:23]]
    assert np.allclose(np.diff([HEIGHT,*tops,0]),-RISE)
    upper=slab(3)
    base=slab(2)
    assert upper.covers(sh.Point(ORIGIN[0]-.12,ORIGIN[1]))
    assert base.covers(sh.Point(ORIGIN[0]+RUN+.12,ORIGIN[1]))
    for hull,(a,b,z) in zip(m.hulls[:23],steps(),strict=True):
        low,high=hull.min((0,1)),hull.max((0,1))
        assert np.allclose((low[0],high[0],high[2]),(a,b,z))
        for soffit in m.faces['white'][-3:]:
            profile=soffit.reshape(-1,3)[:,[0,2]]
            x0,x1=profile[:,0].min(),profile[:,0].max()
            if x0<b and x1>a:
                z0=profile[profile[:,0]==x0,1].max()
                z1=profile[profile[:,0]==x1,1].max()
                assert np.interp(max(a,x0),[x0,x1],[z0,z1])<z
        p=sh.Point(ORIGIN[0]+(a+b)*.5,ORIGIN[1])
        assert upper.distance(p)>.12
    assert slab(4).disjoint(opening(4).buffer(-.002))


if __name__=='__main__':
    from fabric import assemble
    for lod in range(3):
        check(assemble(lod))
        print('Commons stair clear at LOD',lod)
