"""Photo-matched acoustic rafts, linear slots, inlays and gallery fins."""
from math import atan2, degrees, dist
import shapely as sh
from partitions import xy,Z

def build(k):
    from fabric import slab, outline
    # Inlay bands at the lab glazing and at the floor control joints. Clip to
    # the bending window line and stop at the shop, stair and vestibule.
    m=k.part('lobby_inlays')
    def strip(a,b,width,mat,dz):
        p,q=xy(*a),xy(*b)
        m.beam(mat,(*p,dz),(*q,dz),width,.002)
    if m.lod<2:
        for x,end in [(244,718),(318,712),(400,734),(486,713),(569,684),(653,647),(736,602)]:
            strip((x,648 if x<300 else 582 if x<390 else 543),(x,end),.127,'white',.0013)
        for y,end in [(567,737),(607,726),(646,642),(688,545)]:
            strip((402 if y<646 else 236,y),(end,y),.011,'steel',.00145)
        strip((242,648),(320,588),.118,'white',.00183)
    m.box('white',(*xy(578,548),.0015),(39.1,.138,.002),solid=False)
    k.place(m.name,(0,0,0),group='L1/finishes')

    m=k.part('atrium_acoustic_rafts')
    # The high ceiling occupies only the open atrium. Slot lights cross the
    # suspended white rafts. Black shadow gaps are visible from the floor.
    atrium=outline(2).difference(slab(4))
    atrium=atrium.intersection(sh.box(*xy(236,778),*xy(739,568))).buffer(-.14)
    x1,y1,x2,y2=atrium.bounds
    def parts(g):
        for p in sh.get_parts(g):
            if p.area>.004:yield p
    for i in range(24):
        x=x1+i*2.39
        profile=atrium.intersection(sh.box(x,y1,x+2.31,y2))
        for p in parts(profile):
            m.plate('white',p,-.374,-.245,False)
        for p in parts(atrium.intersection(sh.box(x+2.31,y1,x+2.39,y2))):
            m.plate('seal',p,-.341,-.246,False)
        if m.lod<2:
            for j in range(6):
                y=y2-1.6-j*3.31
                for p in parts(profile.intersection(sh.box(x+.082,y,x+2.228,y+.071))):
                    m.plate('light',p,-.397,-.369,False)
    k.place(m.name,(0,0,Z[-1]),group='roof')
    for j in range(1,4):
        m=k.part('gallery_screen')
        if not m.count:
            n=22 if m.lod<2 else 9
            for l in range(n):
                m.box('aluminium',(.19*l*22/n,0,2.166),(.036,.211,4.332),solid=False)
            for z in [.08,4.11]:
                m.box('trim',(2,.056,z),(4.09,.186,.104),solid=False)
        for x in [429,612]:
            k.place(m.name,(*xy(x,569.7),Z[j]-.14),group=f'L{j+1}/rails')
