"""Ground-floor operable glass between 1010 and 1020, measured from the shared AC-01 run."""
import math
import numpy as np
from geometry import BOX, rot
from partitions import xy, Z, SLAB

OPENING=5.6
HEAD=2.95


def moving_panel(m):
    # Each framed panel gets one continuous collider, including its shoes.
    m.hulls.append(BOX*(1.398,.048,2.935)+[0,0,1.4765])
    def trim(mat,x,z,w,h,depth=.048):
        m.box(mat,(x,0,z),(w,depth,h),solid=False)
    trim('glass_clear',0,1.464,1.329,2.721,.016)
    trim('aluminium',0,.058,1.394,.098)
    trim('aluminium',0,2.882,1.394,.124)
    for side in (-1,1):
        trim('steel',side*.677,1.4635,.036,2.713)
        trim('seal',side*.697,1.4765,.004,2.934,.027)
        if m.lod<2:
            trim('black',side*.657,1.462,.005,2.711,.02)
            for z in (.081,2.858):
                m.rod('dark',(side*.585,-.024,z),(side*.585,.024,z),.008,8)
            for y in (-.014,.014):
                m.box('satin',(side*.624,y,1.056),(.058,.012,.31),solid=False)
                m.box('dark',(side*.624,y*1.37,1.056),(.034,.008,.234),solid=False)
    if m.lod==0:
        for i in range(-6,7):
            m.rod('white',(i*.096,-.009,1.29),(i*.096,.009,1.29),.019,12)
    else:
        trim('white',0,1.29,1.28,.018,.019)


def fixed_frame(m,span):
    half=OPENING/2
    height=Z[1]-SLAB
    flank=(span-OPENING)/2
    for side in (-1,1):
        for i in range(3):
            x=side*(half+(i+.5)*flank/3)
            m.box('glass_clear',(x,0,HEAD/2),(flank/3-.016,.022,HEAD))
            if m.lod<2:
                m.box('white',(x,0,1.29),(flank/3-.04,.025,.018),solid=False)
        for i in range(4):
            x=side*(half+.022+i*(flank-.044)/3)
            m.box('trim',(x,0,HEAD/2),(.044,.04,HEAD),solid=False)
        m.box('steel',(side*(half+flank/2),0,.058),(flank,.039,.116),solid=False)
    m.box('aluminium',(0,.04,HEAD+.092),(span,.24,.184))
    m.box('wall',(0,0,height-.22),(span,.156,.44))
    h=height-HEAD-.624
    for i in range(9):
        x=(i-4)*span/9
        m.box('glass_clear',(x,0,HEAD+.184+h/2),(span/9-.01,.022,h))
        if i!=4:
            m.box('trim',(x-math.copysign(span/18,x),0,HEAD+.184+h/2),(.044,.082,h),solid=False)
    if m.lod==0:
        for y in (.049,.110):
            m.box('seal',(0,y,2.948),(8.72,.031,.007),solid=False)
        for i in range(-7,8):
            m.rod('steel',(i*.56,-.084,3.032),(i*.56,.165,3.032),.009,8)


def build(k,start,end):
    a,b=np.array(xy(*start)),np.array(xy(*end))
    mid=(a+b)/2
    yaw=round(math.degrees(math.atan2(*(b-a)[::-1])),7)
    def at(x,y):
        return [round(float(v),7) for v in np.r_[mid,0.]+rot(yaw)@[x,y,0.]]
    frame=k.part('fly_partition_track')
    fixed_frame(frame,float(np.linalg.norm(b-a)))
    k.place(frame.name,at(0,0),yaw,'L1/partition_frame')
    panel=k.part('fly_sliding_glass')
    moving_panel(panel)
    panels=[]
    for side in (-1,1):
        for track,y in enumerate((.049,.110)):
            p=dict(module=panel.name,index=len(k.placements),
                   closed=at(side*(.7+track*1.4),y),open=at(side*3.51,y))
            k.place(panel.name,p['closed'],yaw,'L1/partition')
            panels.append(p)
    k.partition=dict(version=1,id='mcneil_flight',center=at(0,0),yaw=yaw,width=OPENING,
                     height=HEAD,travel_seconds=3.,radius=3.,panels=panels)


def schedule(k,roof):
    indices={id(p):i for i,p in enumerate(roof)}
    panels=[dict(p,roof_index=indices[id(k.placements[p['index']])]) for p in k.partition['panels']]
    return dict(k.partition,panels=panels)
