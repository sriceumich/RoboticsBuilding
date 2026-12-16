"""Fixed study counter following the glass in café seating area 1000-Z2."""
import numpy as np
from geometry import rot
from seating import Frame, round_box, outlet, proxy, hardcover, laptop, spindle


def counter(m):
    # At the inside radius the joints are narrower than the glazing chord.
    width=1.712
    b=m.box
    b('charcoal',(0,.24,.344),(1.719,.114,.688))
    b('oak',(0,.395,.683),(width,.375,.053))
    if not m.lod:
        round_box(m,'white',(0,.534,.734),(width,.742,.05),.012,.006,3,flat_caps=True)
        proxy(m,(0,.534,.734),(width,.742,.05))
        outlet(m,0,.291,.759)
        for x in (-.742,.742):
            b('dark',(x,.518,.676),(.034,.462,.054),solid=False)
            m.beam('graphite',(x,.298,.389),(x,.71,.662),.03,.03)
            b('steel',(x,.301,.492),(.058,.015,.399),solid=False)
            for z in (.35,.578):
                m.rod('aluminium',(x,.307,z),(x,.32,z),.009,10)
        # Slots in the perimeter grille leave the glass line unobstructed.
        for i in range(9):
            b('steel',(0,.05+.014*i,.022),(1.717,.009,.015),solid=False)
        b('trim',(.853,.535,.729),(.008,.708,.052),solid=False)
    else:
        b('white',(0,.534,.734),(width,.742,.05))
        if m.lod==1:
            b('graphite',(0,.291,.764),(.237,.075,.009),solid=False)
    b('black',(0,.105,.011),(1.717,.159,.022),solid=False)


def study_set(m):
    """One removable laptop, a book and a takeaway cup."""
    if m.lod==2:
        m.box('aluminium',(0,0,.009),(.337,.247,.018),solid=False)
        m.box('dark',(0,-.132,.119),(.337,.017,.207),solid=False)
        return
    if m.lod:
        m.box('aluminium',(0,0,.009),(.337,.247,.018),solid=False)
        m.box('dark',(0,-.132,.119),(.337,.017,.207),solid=False)
        m.box('screen',(0,-.122,.119),(.312,.005,.188),solid=False)
    else:
        laptop(Frame(m,(-.59,-.169,-.759)))
        hardcover(m,.335,-.021,0,'blue',-14,.149,.206,.023)
    spindle(m,'white',-.253,-.086,[(0,.033),(.012,.035),(.122,.045)],16)
    spindle(m,'oak',-.253,-.086,[(.032,.038),(.091,.044)],16)
    spindle(m,'dark',-.253,-.086,[(.121,.048),(.129,.047),(.138,.042)],16)


def build(k):
    from fabric import envelope, segments, span
    from furniture import seat as chair
    counter(k.part('eigen_window_worktop'))
    seat=k.part('eigen_window_chair')
    chair(seat,0,0,-1,'white')
    proxy(seat,(0,0,.234),(.442,.426,.468))
    proxy(seat,(0,.245,.654),(.433,.063,.409))
    study_set(k.part('eigen_window_study_set'))
    path=next(pts for kind,pts in envelope(1) if kind=='store')
    for i,(a,b) in enumerate(segments(path)):
        # Stop short of the market at the west end and the east vestibule.
        if not 1<=i<=20:continue
        (x,y),length,yaw=span(a,b)
        assert abs(length-1.726)<.004
        def put(key,u,v,z=0,angle=0):
            k.place(key,np.array([x,y,0])+rot(yaw)@[u,v,z],yaw+angle,group='L1/eigen_windows')
        put('eigen_window_worktop',0,0)
        for j,u in enumerate((-.416,.416)):
            put('eigen_window_chair',u,1.067+.025*((i+j)%3),angle=(i*7+5*j)%11-5)
            if (i,j) in [(2,0),(5,1),(8,0),(13,0),(15,1),(19,1)]:
                put('eigen_window_study_set',u,.635,.759,(i%5)-2)
