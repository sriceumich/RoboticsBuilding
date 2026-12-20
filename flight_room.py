"""AC-01 flight room and control office, AC-02/03 galleries and AC-04 infill.

Instrument positions and finishes are illustrative. The alternate kit leaves
the same flight opening at level four and moves the lighting to the roof.
"""
from math import ceil, hypot
import numpy as np
import shapely as sh
from geometry import rot
from partitions import xy, Z, Wing

# The flight room and Stair 1 follow the southwest grid, rotated 39 degrees.
ORIGIN=xy(159,623)
ANGLE=39.
R=rot(ANGLE)
P=(154.70,669.40)
Q=(201.09,631.84)
END=(219.06,654.03)
FRONT=(218,618)
WEST=(102.76,605.19)
NORTH=(157,542)

def local(x,y,z=0):
    return np.array([*ORIGIN,0])+R@[x,y,z]

def aperture():
    # Extend the two end points out through the curved external wall. The
    # envelope clips this edge to the same segmented arc as each upper slab.
    return sh.Polygon([xy(*p) for p in [WEST,P,Q,FRONT,NORTH,(145,528),(88,589)]])

def boundaries(k):
    ground=Wing(k,1,'fly_lab_ground',*NORTH)
    import lab_partition
    lab_partition.build(k,NORTH,(231,631))
    ground.run((231,631),(239,638))
    ground.run((239,638),END,(13.3,15.4),glass=True)
    ground.run((172.68,691.60),(158,705))
    # Control Room 1002 looks into 1010. The opening at the stair return
    # leads directly into the flight bay, without crossing the lab bench.
    ground.run((123.2,582.9),(178,650.5),(79.1,11.95),glass=True)
    for level in (2,3):
        wall=Wing(k,level,'fly_galleries',*NORTH)
        k.placements[-1]['group']=f'L{level}/flight_boundary'
        wall.h=Z[level]-Z[level-1]
        wall.run(WEST,P,glass=True)
        wall.run(Q,FRONT)
        wall.run(FRONT,NORTH,glass=True)
        # The enclosed stair forms the central section of the rim. Wrap
        # the floor edge so that the flight zone has no exposed slab gap.
        if wall.module is not None:
            for a,b in [(P,Q)]:
                av=np.array(xy(*a))-xy(*NORTH)
                bv=np.array(xy(*b))-xy(*NORTH)
                wall.module.beam('wall',(*av,wall.h-.12),(*bv,wall.h-.12),.15,.24,True)
    # Line the stair enclosure on the flight side at each open level.
    m=k.part('fly_stair_back')
    a,b=xy(*P),xy(*Q)
    m.beam('concrete',(*a,2.21),(*b,2.21),.075,4.42,True)
    for level in (2,3):
        k.place(m.name,(*(.088*R[:2,1]),Z[level-1]),group=f'L{level}/flight_boundary')

def fitout(k):
    from labs import link,panel
    def place(name,x,y,angle=0,z=0,group='L1/fly_lab'):
        k.place(name,local(x,y,z),ANGLE+angle,group)
    for y in (-.92,1.07,3.06):
        place('faculty_desk',-1.09,y,-90,group='L1/control_1002')
    for y in (1.83,3.68):
        place('faculty_desk',-4.74,y,90,group='L1/control_1002')
    place('walk_tool_cart',-4.95,-.26,90,group='L1/control_1002')
    place('fly_demonstrator',2.66,2.77,-16)
    place('research_bench',2.42,5.25,0)
    place('walk_tool_cart',4.69,3.16,-90)
    for x in (-1.65,1.72):
        for y in (-1.04,1.06,3.16):
            place('faculty_desk',x,y,90 if x<0 else -90,Z[3],'L4/flight_infill')
    # Equipment rack in the corner of the control office, on levelling feet.
    m=k.part('fly_control_rack')
    m.box('graphite',(0,0,1.024),(.648,.826,1.978))
    for i in range(10 if k.lod<2 else 4):
        z=.244+i*.159
        panel(m,'black',(0,-.417,z),(.579,.026,.142))
        panel(m,'steel',(-.103,-.436,z),(.255,.013,.042))
        for j in range(3):
            panel(m,'display' if j==0 else 'teal',(.152+.026*j,-.436,z),(.012,.012,.009))
    for s in (-1,1):
        panel(m,'steel',(.301*s,-.426,1.024),(.029,.034,1.978))
        for sign in (-1,1):
            panel(m,'black',(.26*s,.36*sign,.023),(.082,.082,.046))
    place(m.name,-3.24,4.64,group='L1/control_1002')

    # Multi-level perimeter rails. The lower ring follows the narrower
    # flight footprint. The upper two span the expanded opening over 1002.
    for base in (True,False):
        m=k.part('fly_tracking_base' if base else 'fly_tracking_gallery')
        xmin=.04 if base else -3.31
        xmax=5.12
        lo,hi=-3.34,5.11
        height=Z[1] if base else Z[2]-Z[1]
        z=height-.61
        corners=[(xmin,lo),(xmax,lo),(xmax,hi),(xmin,hi)]
        for i,(x,y) in enumerate(corners):
            u,v=corners[(i+1)%4]
            # Keep access to both doors clear below the control window head.
            foot=2.41 if base and y==lo else 0.
            m.box('graphite',(x,y,(foot+height)/2),(.081,.081,height-foot),solid=foot==0)
            for dz in (-.116,.116):
                m.beam('aluminium',(x,y,z+dz),(u,v,z+dz),.051,.051)
            if k.lod<2:
                n=ceil(hypot(x-u,y-v)/.44)
                for j in range(n):
                    a=j/n
                    b=(j+1)/n
                    f=.116*(-1)**j
                    m.beam('steel',(x+a*(u-x),y+a*(v-y),z+f),
                           (x+b*(u-x),y+b*(v-y),z-f),.019,.019)
            # One tracking camera on each corner mount, looking inward.
            dx,dy=(1 if x==xmin else -1),(1 if y==lo else -1)
            panel(m,'dark',(x,y,z-.252),(.17,.17,.47))
            panel(m,'black',(x,y,z-.44),(.224,.226,.196),45)
            link(m,'graphite',(x+.09*dx,y+.09*dy,z-.44),(x+.16*dx,y+.16*dy,z-.44),.071)
            link(m,'screen',(x+.16*dx,y+.16*dy,z-.44),(x+.17*dx,y+.17*dy,z-.44),.057)
            panel(m,'display',(x+dx*.09,y+dy*.09,z-.372),(.036,.037,.011))
        # Fine mesh along the long face, clear below the entry transoms.
        bottom=2.62 if base else 0.
        if not k.lod:
            for y in np.linspace(lo,hi,72):
                panel(m,'dark',(xmax,y,(bottom+height)/2),(.004,.004,height-bottom))
            for h in np.arange(bottom+.075,height,.128):
                panel(m,'dark',(xmax,(lo+hi)/2,h),(.005,hi-lo,.004))
        if base:
            place(m.name,0,0)
        else:
            for level in (2,3):
                place(m.name,0,0,0,Z[level-1],f'L{level}/flight_boundary')
    m=k.part('fly_ceiling_rails')
    for x in (-2.54,4.28):
        for y in (-2.78,1.,4.53):
            link(m,'steel',(x,y,-.24),(x,y,-.52),.013)
        panel(m,'aluminium',(x,.88,-.52),(.176,7.93,.097))
        for y in (-2.,.88,3.76):
            panel(m,'light',(x,y,-.578),(.143,2.103,.025))
    place(m.name,0,0,0,Z[3],'L3/flight_lights')
    # Support the two wider overhead tracks on the first-floor header.
    m=k.part('fly_header')
    for x in (-3.31,5.12):
        panel(m,'white',(x,.88,5.06),(.23,9.06,.24))
    for y in (-3.34,5.11):
        panel(m,'steel',(.90,y,5.06),(8.46,.15,.235))
    for x in (.04,5.12):
        m.beam('graphite',(x,-3.34,2.41),(x,-3.66,2.41),.081,.081)
    # The inner glass has a head rail under the open volume.
    m.beam('fin',(-.28,-3.58,4.934),(-.28,5.78,4.934),.21,.054)
    place(m.name,0,0)

    # Blockwork lining on the inside of the curved external wall. Keep
    # the wall offsets tied to the curtain segments, including the reveal.
    from fabric import west,segments,span
    m=k.part('fly_lining')
    for a,b in segments(west(542,621)):
        (x,y),length,yaw=span(a,b)
        center=np.array([x,y,0])
        align=rot(yaw)
        def finish(mat,u,d,z,l,w,h):
            panel(m,mat,center+align@[u,d,z],(l,w,h),yaw)
        finish('trim',0,.214,2.47,length,.078,4.94)
        if not m.lod:
            for j in range(24):
                u=-length/2
                while u<length/2-.009:
                    extent=min((.206 if j%2 and u==-length/2 else .412),length/2-u)
                    finish('concrete',u+extent/2,.262,(j+.5)*4.94/24,
                           extent-.007,.021,4.94/24-.007)
                    u+=extent
    k.place(m.name,(0,0,0),group='L1/fly_lab')

    # Two suspended rows above the operators, tied to the wall at each end.
    m=k.part('fly_control_services')
    for x in (-4.23,-1.65):
        panel(m,'satin',(x,.93,3.56),(.103,9.10,.086))
        for y in (-1.94,.89,3.74):
            panel(m,'light',(x,y,3.507),(.086,2.23,.025))
    link(m,'satin',(-.55,-3.63,4.06),(-.55,5.78,4.06),.145)
    for y in np.arange(-3,5.65,1.13):
        link(m,'aluminium',(-.55,y,4.06),(-.55,y+.044,4.06),.157)
        panel(m,'steel',(-.423,y,4.06),(.28,.061,.053))
    for y in (-3.55,5.18):
        m.beam('steel',(-5.32,y,3.61),(-.28,y,3.61),.067,.099)
    place(m.name,0,0,group='L1/control_1002')

def roof_placements(rows):
    """Leave the AC-04 office out and extend the glazed ring one more floor."""
    def raised(row,group):
        x,y,z=row['xyz']
        return dict(row,group=group,xyz=[x,y,round(z+Z[4]-Z[3],7)])
    result=[]
    for row in rows:
        group=row['group']
        if group=='L4/flight_infill':
            continue
        if group=='L3/flight_lights':
            result.append(raised(row,'L4/flight_lights'))
            continue
        result.append(row)
        if group=='L3/flight_boundary':
            result.append(raised(row,'L4/flight_boundary'))
    return result
