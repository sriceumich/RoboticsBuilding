"""Stair 1 (10S1 to 40S1) on the angled grid beside the Fly Lab.

Local +X follows the long enclosure wall northeast. The lower landing opens
into Control 1002. On the upper levels the doorway turns onto the short end
beside Walkways 2002 and 3002 and the fourth-floor corridor.
"""
import numpy as np
from shapely.geometry import Polygon

from geometry import BOX, rot
from partitions import SLAB, Z, xy


ORIGIN = xy(154.7, 669.4)
YAW = 39.
LENGTH, DEPTH = 6.52, 3.12
WALL = .15
START, TURN = 1.50, 5.09


def cutout():
    """Leave the entry landing as part of the level slab."""
    edge = WALL / 2
    inner = [(START, -edge), (START, edge - DEPTH),
             (LENGTH-edge, edge-DEPTH), (LENGTH-edge, -edge)]
    return Polygon(np.asarray(inner) @ rot(YAW)[:2,:2].T + ORIGIN)


def enclosure(m, level, height):
    ground = level == 1
    top = height - SLAB
    # Each jamb and the header are physical, including in the low detail kit.
    def piece(mat, start, end, low, high, thick=WALL, offset=0, solid=True):
        centre = (start+end)/2
        z = (low+high)/2
        pos = (centre,offset,z) if ground else (offset,-centre,z)
        dims = (end-start,thick) if ground else (thick,end-start)
        m.box(mat,pos,(*dims,high-low),solid=solid)

    door = .81 if ground else 2.23
    left, right = door-.57, door+.57
    piece('wall',-WALL/2,left,0,top)
    piece('wall',right,LENGTH-WALL/2 if ground else DEPTH-WALL/2,0,top)
    piece('wall',left,right,2.25,top)
    piece('fin',left,right,2.18,2.25,.188)
    piece('fin',left,left+.055,0,2.18,.188)
    piece('fin',right-.055,right,0,2.18,.188)
    if ground:
        m.box('wall',(0,-DEPTH/2,top/2),(WALL,DEPTH-WALL,top))
    else:
        m.box('wall',(LENGTH/2,0,top/2),(LENGTH-WALL,WALL,top))
    m.box('wall',(LENGTH,-DEPTH/2,top/2),(WALL,DEPTH+WALL,top))
    m.box('wall',((LENGTH-WALL)/2,-DEPTH,top/2),(LENGTH,WALL,top))

    # A pair of jamb stops, hinges and backlit transom trim frame the opening.
    if m.lod < 2:
        for side in [left+.062,right-.062]:
            piece('steel',side-.008,side+.008,0,2.18,.028,-.041,False)
        for z in (.26,1.08,1.90):
            piece('satin',left+.046,left+.068,z,z+.115,.026,-.10,False)
        piece('graphite',door-.20,door+.20,2.33,2.51,.062,-.100,False)
        piece('light',door-.17,door+.17,2.355,2.485,.006,-.132,False)
    m.box('fin',(.803,-1.58,top-.046),(.144,1.30,.090),solid=False)
    m.box('light',(.803,-1.58,top-.094),(.102,1.24,.008),solid=False)


def switchback(m, level, height):
    steps = 15 if level == 1 else 13
    run = TURN-START
    rise, going = height/(steps*2), run/steps
    half = height/2
    width = 1.407
    middle = -DEPTH/2
    far = LENGTH-WALL/2
    rail = 1.09
    sides = (16,10,8)[m.lod]

    def tube(a,b):
        m.rod('steel',a,b,.028,sides)

    def post(x,y,z):
        m.rod('steel',(x,y,z-.034),(x,y,z+rail+.026),.031,sides)
        if m.lod==0:
            m.rod('satin',(x,y,z),(x,y,z+.027),.062,14)
            m.rod('satin',(x,y,z+rail-.04),(x,y,z+rail+.029),.034,14)

    def guard(x,a,b,z):
        tube((x,a,z+rail),(x,b,z+rail))
        m.box('trim',(x,(a+b)/2,z+.543),(.043,b-a,1.062))

    m.box('concrete',((far+TURN)/2,middle,half-.116),(far-TURN,DEPTH-WALL,.232))
    m.box('light',((far+TURN)/2,middle,half-.256),(.106,1.21,.048),solid=False)
    outer = DEPTH/2-.165
    inner = .108
    rear = far-.09
    # The returning rail wraps around the turn, including the short inner U.
    tube((rear,middle-outer,half+rail),(rear,middle+outer,half+rail))
    guard(TURN,middle-inner,middle+inner,half)
    guard(START,middle-inner,middle+inner,height)
    if level==1:
        guard(START,middle-inner,middle+inner,0)
        post(START,middle+inner,0)
    if level==3:
        guard(START,middle-outer,middle-inner,height)
        post(START,middle-outer,height)
        post(START,middle-inner,height)

    for sign in (-1,1):
        base = 0 if sign==-1 else half
        landing = 0 if sign==-1 else height
        begin,end = (START,TURN) if sign==-1 else (TURN,START)
        y = middle + sign*(width/2+.062)
        for j in range(steps):
            x = begin-sign*(j+.5)*going
            z = base+(j+1)*rise
            m.box('concrete',(x,y,z-rise*.55),(going,width,rise*1.10))
            if m.lod==0:
                m.box('graphite',(x+sign*(going/2-.024),y,z+.001),(.033,width-.03,.003),solid=False)
        m.beam('white',(begin,y,base-.116),(end,y,base+half-.116),width,.215)

        for lateral in (inner,outer):
            cy = middle + sign*lateral
            m.beam('trim',(begin,cy,base-.047),(end,cy,base+half-.047),.086,.257)
            tube((begin,cy,base+rail),(end,cy,base+half+rail))
            post(START,cy,landing)
            post(TURN,cy,half)
            if lateral==outer:
                tube((TURN,cy,half+rail),(rear,cy,half+rail))
                post(rear,cy,half)
                tube((START,cy,landing+rail),(START,middle+sign*(DEPTH/2-WALL/2),landing+rail))
            else:
                # A continuous diagonal infill with physical thickness. End posts
                # also carry the transverse guards on the adjacent landings.
                infill = BOX*(run,.039,1.058)
                infill[:,:,2] -= sign*infill[:,:,0]*half/run
                m.add('trim',infill+[(TURN+START)/2,cy,base+half/2+.546],True)
            if m.lod<2:
                for j in range(1,4):
                    x = begin-sign*run*j/4
                    z = base+half*j/4
                    m.rod('graphite',(x,cy,z-.023),(x,cy,z+rail),.021,8)


def build(k):
    for level in range(1,5):
        z=Z[level-1]
        height=Z[level]-z
        case=k.part('stair_1_enclosure_ground' if level==1 else 'stair_1_enclosure_upper')
        if not case.count:
            enclosure(case,level,height)
        k.place(case.name,(*ORIGIN,z),YAW,group=f'L{level}/partitions')
        if level<4:
            flight=k.part(f'stair_1_turn_{level}')
            switchback(flight,level,height)
            k.place(flight.name,(*ORIGIN,z),YAW,group=f'L{level}/stairs')
