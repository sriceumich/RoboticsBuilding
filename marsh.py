"""MARSH open-top research tank in Garage 1230, AC-01.

Nominal water dimensions follow U-M's announcement. The three viewing
panes follow the proposal drawing. Frame, poses and finishes are estimates.
https://robotics.umich.edu/news/2025/new-robotics-research-water-tank/
"""
from math import sin,cos,pi
import numpy as np
from rehab import block,line
from seating import proxy

X=10*.3048/2
Y=17*.3048/2
DEPTH=6.5*.3048
BED=.159
RIM=2.302


def water(m):
    """Closed volume with slight cross ripples. Mean depth at rest is 6.5 ft."""
    n=(42,17,4)[m.lod]
    x,y=np.meshgrid(np.linspace(-X,X,n+1),np.linspace(-Y,Y,2*n+1))
    waves=.005*np.sin(11*x+17*y)+.003*np.sin(18*x-14*y+.7*np.sin(21*x+5*y))
    waves+=.002*np.sin(33*x+12*y)
    grid=np.stack([x,y,BED+DEPTH+waves],axis=-1)
    a,b,c,d=grid[:-1,:-1],grid[:-1,1:],grid[1:,1:],grid[1:,:-1]
    tris=[np.stack(q,axis=-2).reshape(-1,3,3) for q in ((a,b,c),(a,c,d))]
    edge=np.concatenate((grid[0,:-1],grid[:-1,-1],grid[-1,:0:-1],grid[:0:-1,0]))
    low=edge.copy()
    low[:,2]=BED
    following=np.roll(edge,-1,axis=0)
    below=np.roll(low,-1,axis=0)
    for q in ((low,below,following),(low,following,edge),
              (below,low,np.broadcast_to((0,0,BED),low.shape))):
        tris.append(np.stack(q,axis=1))
    m.add('vision',np.concatenate(tris))


def windows(m):
    # Continuous sill and header with four piers leaving genuine openings.
    for z,h in ((.35,.402),(1.947,.707)):
        block(m,'trim',(-1.572,0,z),(.092,5.20,h))
    edges=(-2.599,-2.126,-1.073,-.526,.526,1.073,2.126,2.599)
    for a,b in zip(edges[::2],edges[1::2]):
        block(m,'trim',(-1.572,(a+b)/2,1.072),(.092,b-a,1.046))
    for y in (-1.6,0,1.6):
        block(m,'glass_clear',(-1.562,y,1.072),(.066,1.054,1.049))
        for s in (-1,1):
            block(m,'seal',(-1.608,y+s*.512,1.072),(.051,.05,1.068))
            block(m,'seal',(-1.608,y,1.072+s*.511),(.051,.984,.052))
            block(m,'aluminium',(-1.633,y+s*.548,1.072),(.028,.075,1.169))
            block(m,'aluminium',(-1.633,y,1.072+s*.548),(.028,1.02,.075))
            if m.lod:continue
            for j in range(-3,4):
                for u,z in ((s*.548,j*.156),(j*.156,s*.548)):
                    m.rod('graphite',(-1.646,y+u,1.072+z),(-1.655,y+u,1.072+z),.013,6)
                    m.rod('steel',(-1.653,y+u,1.072+z),(-1.658,y+u,1.072+z),.008,10)
    if not m.lod:
        block(m,'dark',(-1.625,2.343,1.248),(.016,.119,1.852))
        for i in range(37):
            block(m,'white',(-1.635,2.337, .35+.05*i),(.006,.077 if i%4==0 else .038,.006))


def vessel(m):
    proxy(m,(0,0,1.17),(3.33,5.424,2.34))
    block(m,'graphite',(0,0,.045),(3.248,5.388,.09))
    block(m,'teal',(0,0,.123),(3.225,5.377,.07))
    block(m,'trim',(1.572,0,1.222),(.092,5.202,2.156))
    block(m,'teal',(1.526,0,1.193),(.003,5.181,2.088))
    for s in (-1,1):
        block(m,'trim',(0,s*(Y+.05),1.218),(3.236,.097,2.164))
        block(m,'teal',(0,s*(Y+.002),1.193),(3.049,.003,2.088))
        for z in (.195,RIM):
            block(m,'steel',(s*1.587,0,z),(.147,5.415,.063))
            block(m,'steel',(0,s*2.647,z),(3.024,.121,.064))
        for x in (-1.569,-.535,.535,1.569):
            block(m,'satin',(x,s*2.693,1.22),(.091,.045,2.11))
        for y in (-2.58,-.799,.799,2.58):
            block(m,'satin',(s*1.618,y,1.25),(.043,.105,2.067))
    windows(m)
    water(m)


def access(m):
    # Raised grating, perimeter stringers and bracing along the east side.
    proxy(m,(2.08,0,.788),(.86,5.29,1.576))
    proxy(m,(2.474,0,2.101),(.055,5.22,1.074))
    for y in (-2.56,-.85,.85,2.56):
        block(m,'steel',(2.088,y,1.441),(.754,.048,.076))
    for x in (1.711,2.464):
        block(m,'panel',(x,0,1.476),(.071,5.279,.118))
        for y in (-2.56,-.85,.85,2.56):
            block(m,'steel',(x,y,.751),(.06,.063,1.45))
            block(m,'panel',(x,y,.024),(.112,.156,.048))
        if m.lod<2:
            for s in (-1,1):
                m.beam('steel',(x,s*.85,.081),(x,s*2.56,1.419),.033,.041)
    if m.lod:
        block(m,'maize',(2.087,0,1.55),(.832,5.281,.034))
    else:
        for y in np.linspace(-2.616,2.616,127):
            block(m,'maize',(2.087,y,1.55),(.839,.012,.038))
        for x in np.linspace(1.679,2.492,13):
            block(m,'maize',(x,0,1.553),(.012,5.261,.027))
    for z in (1.615,2.083,2.602):
        if z==1.615:block(m,'maize',(2.491,0,z),(.016,5.272,.124))
        else:line(m,'steel',[(2.469,-2.592,z),(2.469,2.594,z),(1.715,2.594,z)],.022,12)
    for y in (-2.583,-1.292,0,1.292,2.58):
        line(m,'steel',[(2.47,y,1.463),(2.47,y,2.611)],.024,12)
    # Ladder at the open south end. Uprights turn over into the handholds.
    proxy(m,(2.082,-2.754,.797),(.631,.302,1.594))
    for x in (1.785,2.383):
        line(m,'steel',[(x,-2.892,.026),(x,-2.678,1.536),(x,-2.659,2.496),
             (x,-2.634,2.56),(x,-2.566,2.582),(x,-2.434,2.582),
             (x,-2.397,2.521),(x,-2.397,1.556)],.024,14)
    for j in range(6):
        z=.234+j*.251
        block(m,'steel',(2.086,-2.902+.141*z,z),(.61,.122,.038))
        if not m.lod:block(m,'dark',(2.086,-2.93+.141*z,z+.019),(.553,.028,.004))


def optical(m,x,y,z,wet):
    # Cylindrical housings in the water, compact box cameras above it.
    n=(18,10,6)[m.lod]
    a=np.array([x,y,z])
    v=np.array([-x,-y,1.21-z])
    v/=np.linalg.norm(v)
    def p(t):return a+v*t
    if wet:
        m.rod('steel',p(-.074),p(.074),.071,n)
        m.rod('anodized',p(-.067),p(.034),.073,n)
    else:
        m.beam('graphite',p(-.087),p(.067),.145,.14)
    m.rod('seal',p(.055),p(.097),.069,n)
    m.rod('screen',p(.096),p(.109),.054,n)
    m.rod('spandrel',p(.108),p(.114),.029,n)
    if not m.lod:
        u=np.cross([0,0,1],v)
        u/=np.linalg.norm(u)
        for i in range(10):
            theta=i*pi/5
            w=.044*(u*cos(theta)+np.cross(u,v)*sin(theta))
            m.rod('trim',p(.108)+w,p(.111)+w,.004,8)


def frame(m):
    for s in (-1,1):
        # Slotted longitudinal rails on the rim and on the camera bridge.
        for h in (2.365,3.398):
            block(m,'aluminium',(s*1.577,0,h),(.059,5.332,.066))
            if m.lod<2:
                block(m,'dark',(s*1.606,0,h),(.004,5.318,.011))
        for y in (-2.55,2.55):
            x=s*1.576
            block(m,'steel',(x,y,2.886),(.061,.055,1.036))
            if m.lod<2:
                block(m,'graphite',(x+s*.03,y,2.892),(.005,.009,1.016))
                m.beam('steel',(x,y,3.036),(x,y*.858,3.379),.033,.034)
            block(m,'aluminium',(x*.928,y,3.397),(.235,.043,.061))
            line(m,'graphite',[(x*.844,y*.961,3.409),(x*.82,y*.941,3.231)],.021)
            optical(m,x*.82,y*.941,3.204,False)
        for y in (-1.999,-.687,.687,1.999):
            z=.681 if (s*y>0) != (abs(y)>1) else 1.524
            x=s*1.442
            block(m,'steel',(s*1.508,y,2.37),(.214,.041,.044))
            block(m,'steel',(x,y,(2.371+z)/2),(.031,.031,2.434-z))
            block(m,'dark',(s*1.379,y,z),(.154,.048,.046))
            optical(m,s*1.305,y,z,True)
            if not m.lod:
                line(m,'seal',[(s*1.347,y,z),(s*1.419,y+.049,z+.081),
                    (s*1.438,y+.032,z+.164),(s*1.438,y+.032,2.355),
                    (s*1.467,y+.032,2.409),(s*1.581,y+.032,2.405)],.007)
        block(m,'aluminium',(0,s*2.446,3.401),(3.124,.056,.061))
        if not m.lod:block(m,'dark',(0,s*2.474,3.398),(3.11,.005,.01))


def tank(m):
    vessel(m)
    access(m)
    frame(m)
