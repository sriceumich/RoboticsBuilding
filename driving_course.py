"""A removable small-map floor for the Fly Lab self-driving car studio.

The 4.8 by 2.8 m format is published by Quanser. Street artwork and room
placement are original estimates. All ink is visual and shares the existing
floor collider, so wheels never hit a ridge at a lane line.
"""
import shapely as sh
from shapely.affinity import rotate
from math import atan2, degrees

SIZE = (4.8, 2.8)
CENTER = (2.60, -1.89)
HALF_STRAIGHT = .99
RADIUS = .925
LANE = .335
NAME = 'fly_driving_course'


def path(r, quality):
    return sh.LineString([(-HALF_STRAIGHT, 0), (HALF_STRAIGHT, 0)]).buffer(r, quad_segs=quality)


def artwork(m):
    q = (32, 20, 12)[m.lod]
    def line(mat, x, y, w, h, angle=0):
        m.box(mat,(x,y,.0035),(w,h,.0016),angle,False)

    def ink(mat, poly):
        m.plate(mat,poly,.0026,.0043,False)

    # The loop and the north/south link form two T intersections.
    m.box('charcoal',(0,0,.00085),(*SIZE,.0016),solid=False)
    outer = path(RADIUS+LANE+.035, q)
    inner = path(RADIUS-LANE-.035, q)
    foot = sh.box(-LANE-.035,-1,LANE+.035,1)
    islands = inner.difference(foot).buffer(-.106,quad_segs=q).buffer(.106,quad_segs=q)
    m.plate('black',outer.difference(islands),.001,.003,False)
    for island in sh.get_parts(islands):
        ink('white',island.buffer(.039,quad_segs=q).difference(island.buffer(.02,quad_segs=q)))
        m.plate('green',island.buffer(-.047,quad_segs=q),.00145,.00265,False)
    ink('white',path(RADIUS+LANE+.008,q).difference(path(RADIUS+LANE-.011,q)))
    link = sh.box(-.40,-1.26,.40,1.26)
    for shift in (-.017,.017):
        radius = RADIUS+shift
        band = path(radius+.007,q).difference(path(radius-.007,q))
        ink('maize',band.difference(link))
        line('maize',shift,0,.014,.934)
    # Dashed lines through the junctions, stop bars, zebra crossings and
    # directional arrows on the two opposing outer lanes.
    for side in (-1,1):
        for j in range(-2,3):
            line('maize',j*.16,side*RADIUS,.087,.015)
        line('white',side*.18,side*.46,.284,.026)
        for j in range(-5,6):
            line('white',.595*side,side*(RADIUS+.056*j),.184,.031)
        line('white',.743*side,side*(RADIUS+.167),.032,.285)
        line('white',.448*side,side*(RADIUS-.167),.032,.276)
        if m.lod<2:
            arrow=sh.Polygon([(.081,1.075),(.18,1.011),(.18,1.057),(.29,1.057),
                              (.29,1.093),(.18,1.093),(.18,1.139)])
            ink('white',rotate(arrow,0 if side>0 else 180,origin=(0,0)))
            for j in range(8):
                x = -1.1+(j+.5)*.061
                line('white' if j%2 else 'graphite',side*x,side*1.348,.059,.049)
            for j in range(4):
                line('white',side*(2.235+j*.031),side*.19,.012,.07)
        if not m.lod:
            # Registration marks on the outside margin.
            for t in (-1,1):
                x,y = 2.29*t,1.291*side
                line('white',x,y,.122,.124)
                m.box('seal',(x,y,.00445),(.10,.10,.0011),solid=False)
                for i,j in [(0,0),(1,1),(-1,1),(t,-1),(0,side)]:
                    m.box('white',(x+i*.021,y+j*.021,.0051),(.019,.019,.0009),solid=False)


def gallery(k, start, end):
    # Closed maintenance doors in the glazed catwalk wall. The existing
    # solid glass and sill continue to guard the open drop in both plans.
    from partitions import xy,Z
    import numpy as np
    a,b = np.array(xy(*start)),np.array(xy(*end))
    d = b-a
    yaw = degrees(atan2(d[1],d[0]))
    m=k.part('fly_gallery_leaf')
    def bar(c,x,z,width,height,depth=.068):
        m.box(c,(x,0,z),(width,depth,height),solid=False)
    for s in (-1,1):
        bar('aluminium',s*.609,1.23,.054,2.19,.124)
        bar('steel',s*.551,1.224,.049,2.138)
        bar('seal',s*.58,1.225,.009,2.16,.086)
    bar('aluminium',0,2.32,1.28,.061,.132)
    bar('trim',0,2.262,1.118,.052)
    bar('trim',0,.191,1.113,.076)
    if m.lod<2:
        for z in (.406,1.254,2.105):
            m.rod('steel',(-.58,-.056,z-.062),(-.58,-.056,z+.062),.017,10)
        for sign in (-1,1):
            for z in (.987,1.198):
                m.rod('steel',(.551,.031*sign,z),(.551,.103*sign,z),.012,10)
            m.rod('steel',(.551,.107*sign,.964),(.551,.107*sign,1.221),.015,12)
            m.box('blue',(.397,sign*.026,1.494),(.18,.012,.122),solid=False)
            m.box('maize',(.397,sign*.033,1.494),(.127,.005,.015),solid=False)
    for level in (2,3):
        # Align to the two end lights of the seven-bay glazing system.
        for u in (1.5/7,5.5/7):
            k.place(m.name,(*(a+d*u),Z[level-1]),yaw,f'L{level}/flight_boundary')


def build(k):
    from flight_room import ANGLE, local, NORTH, FRONT
    m = k.part(NAME)
    artwork(m)
    k.place(NAME,local(*CENTER),ANGLE,'L1/fly_lab')
    gallery(k,FRONT,NORTH)
