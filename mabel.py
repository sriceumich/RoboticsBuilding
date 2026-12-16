"""MABEL in mid-stride. Freestanding exhibit on the east side of the forum.

The lengths of the two links are from Grizzle et al., figure 1. Bodywork,
leg angles, fixture and case are a visual reconstruction in local XZ plan.
The case and robot share an origin so they can be detached in the kit.
"""
import json
from math import cos, sin, pi, sqrt
import numpy as np
import shapely as sh
from geometry import Part, ROOT
from seating import Frame, round_box, tube, proxy

CENTER = (28., -6., 0.)
DECK = .318
HIP = DECK + sqrt(.25-.091**2) + sqrt(.25-.235**2) + .022
BLUE = 'anodized'
LETTERS = json.loads((ROOT/'mabel_lettering.json').read_text())
POSE = ((-1,.364,.116),(1,-.091,-.235))


def points(side, dx, step):
    y = side*.144
    k = HIP - sqrt(.25-dx**2)
    return ((0,y,HIP), (dx,y,k), (dx+step,y,k-sqrt(.25-step**2)))


def cut(m, mat, profile, y, width):
    # Extrude the front elevation about the local Y axis. Work at millimetre
    # scale to retain even small openings through lettering and pulley rims.
    tmp = Part('waterjet',0)
    tmp.plate(mat, sh.transform(profile,lambda a:a*1000),-500*width,500*width,False)
    for t in tmp.faces[mat]:
        m.add(mat, t[:,:,[0,2,1]] * [.001,-.001,.001] + [0,y,0])


def word(m, text, x, y, z, height, mat):
    geo = sh.Polygon()
    for loop in LETTERS[text]:
        geo = geo.symmetric_difference(sh.Polygon(np.asarray(loop)*height+[x,z]))
    cut(m,mat,geo,y,.003)


def wheel(m, x, y, z, radius, width, outer, bore=0):
    n = (12 if m.lod else 40)
    if bore and not m.lod:
        center=sh.Point(x,z)
        cut(m,outer,center.buffer(radius,n//4).difference(center.buffer(bore,n//4)),y,width)
    else:
        m.rod(outer,(x,y-width/2,z),(x,y+width/2,z),radius,n)


def pulley(m, x, y, z, r, w, bore=0):
    wheel(m,x,y,z,r*.94,w,BLUE,bore)
    if m.lod: return
    for s in (-1,1):
        face=y+s*w/2
        wheel(m,x,face,z,r,.012,'black',bore)
        wheel(m,x,face+s*.007,z,r*.75,.006,'steel',bore or r*.56)
        if not bore:
            wheel(m,x,face+s*.011,z,r*.42,.016,BLUE)
            wheel(m,x,face+s*.019,z,r*.18,.009,'aluminium')
        for j in range(8):
            a=j*pi/4
            wheel(m,x+r*.866*cos(a),face+s*.007,z+r*.866*sin(a),.0038,.005,'satin')
        for j in (0,1):
            wheel(m,x,face-s*(.016+.009*j),z,r*.966,.004,'steel',max(bore,r*.876))


def leg(m, sign, dx, step):
    hip,knee,foot=points(sign,dx,step)
    for index,(a,b) in enumerate(((hip,knee),(knee,foot))):
        ax,y,az=a
        ux,uz=2*(b[0]-ax),2*(b[2]-az)
        def loc(u,v):
            return (ax+ux*u-uz*v,az+uz*u+ux*v)
        # Twin milled cheeks and a carbon web with a narrow notch in each shin.
        outline=([(0,-.079),(.14,-.067),(.394,-.048),(.495,-.058),(.495,.058),(.26,.059),(.075,.093),(0,.08)]
                 if not index else [(0,-.051),(.155,-.038),(.2,-.017),(.221,-.038),(.499,-.029),
                                     (.499,.029),(.235,.037),(.2,.016),(.161,.038),(0,.051)])
        if m.lod:
            m.beam(BLUE,a,b,.075,.103 if not index else .063)
            continue
        face=sh.Polygon([loc(*p) for p in outline]).buffer(.004,3)
        if not index:
            face=face.union(sh.Point(*loc(.5,0)).buffer(.066,12))
            face=face.difference(sh.Point(*loc(.5,0)).buffer(.037,10))
        else:
            face=face.difference(sh.Point(*loc(0,0)).buffer(.037,10))
        for s in (-1,1):
            # Nest the narrower shin inside the thigh at the knee bearing.
            offset=.023 if index else .040
            cut(m,BLUE,face,y+s*offset,.014)
            for u in (.095,.147,.266,.339,.418):
                for v in (-1,1):
                    x,z=loc(u,v*(.041 if index==0 else .021))
                    wheel(m,x,y+s*(offset+.009),z,.0046,.008,'steel')
        web=sh.Polygon([loc(u,v) for u,v in ((.04,-.018),(.442,-.018),(.442,.018),(.04,.018))])
        cut(m,'black',web,y,.034 if index else .072)
        for s in (-1,1):
            path=[(*loc(u,s*v),) for u,v in ((0,.08),(.245,.065),(.50,.057))]
            if index==0:
                tube(m,'satin',[(x,y+sign*.053,z) for x,z in path],.0027,7)
    pulley(m,*knee,.072,.107,.034)
    pulley(m,*hip,.105,.112,.039)
    wheel(m,*foot,.022,.071,'seal')


def replica(m):
    for pose in POSE:
        leg(m,*pose)
    # The frame bridges two stacks of cable-driven differentials. Both top
    # capstans have open centers, as on the early blue configuration.
    for s in (-1,1):
        y=s*.143
        for x,z,r in ((-.142,.168,.078),(.16,.251,.089),(-.027,.418,.085),(.004,.652,.091)):
            pulley(m,x,y,HIP+z,r,.122,.053 if z>.6 else 0)
        p=sh.Polygon([(-.081,.432),(-.077,.655),(.083,.655),(.058,.405)])
        p=p.union(sh.Point(.004,.652).buffer(.081,10)).difference(sh.Point(.004,.652).buffer(.054,10))
        cut(m,'black',sh.transform(p,lambda a:a+[0,HIP]),y+s*.068,.019)
        # Blue edging behind the carbon outer fairing.
        shell=sh.Polygon([(-.22,.278),(-.188,.066),(-.054,-.043),(.07,-.013),
                          (.237,.235),(.244,.449),(.176,.462),(.017,.344)]).buffer(.021,5)
        shell=sh.transform(shell,lambda a:a+[0,HIP])
        cut(m,BLUE,shell,s*.244,.036)
        cut(m,'black',shell.buffer(-.006),s*.265,.009)
        wheel(m,0,s*.28,HIP+.054,.042,.053,'steel')
        wheel(m,0,s*.324,HIP+.054,.029,.084,'black')
        if not m.lod:
            for x,z in [(-.206,.268),(-.176,.077),(.152,.147),(.224,.411),(.19,.433),(.052,.016)]:
                wheel(m,x,s*.271,HIP+z,.0054,.009,'satin')
            word(m,'M',.004,s*.272,HIP+.224,.103,'maize')
            m.box('blue',(.004,s*.275,HIP+.226),(.162,.027,.032),solid=False)
            if s<0:word(m,'MICHIGAN',.004,-.290,HIP+.226,.019,'maize')
            # Leaf springs, cable guides, harnesses and the return run.
            for a in (-1,1):
                x,h=(-.362,.253) if a<0 else (.343,.521)
                m.beam('graphite',(a*.104,s*.225,HIP+.031),(x,s*.225,HIP+h),.047,.016)
                wheel(m,x,s*.225,HIP+h,.017,.066,BLUE)
                wheel(m,x,s*.225,HIP+h,.007,.075,'satin')
                tube(m,'steel',[(x,s*.251,HIP+h),(-.081 if a<0 else .056,s*.234,HIP+.42)],.0031,7)
            for i in range(5):
                d=i*.009
                tube(m,('seal','steel','black','black','satin')[i],
                     [(-.15+d,s*.125,HIP+.16),(-.174+d,s*.156,HIP+.014),
                      (-.155+d,s*.185,HIP-.086),(-.08+d,s*.184,HIP-.109),
                      (.032+d,s*.169,HIP-.06),(.088+d,s*.147,HIP+.093)],.004,7)
                tube(m,'steel',[(.085+d,s*.143,HIP+.244),(-.077+d,s*.143,HIP+.386),(-.073+d,s*.14,HIP+.622)],.002,6)
    for x,z in ((-.142,.168),(.16,.251),(-.027,.418),(0,0)):
        wheel(m,x,0,HIP+z,.052,.22,'black')
        if not m.lod:
            for d in (-.052,.052):
                wheel(m,x,d,HIP+z,.058,.02,'aluminium')
    m.beam('dark',(-.047,-.16,HIP+.38),(-.047,.16,HIP+.38),.041,.053)


def showcase(m):
    def box(mat,xyz,size):
        m.box(mat,xyz,size,solid=False)
    proxy(m,(0,0,1.096),(1.70,1.012,2.192))
    box('seal',(0,0,.044),(1.53,.89,.088))
    if m.lod:
        box('blue',(0,0,.184),(1.69,1.,.216))
    else:
        round_box(Frame(m),'blue',(0,0,.184),(1.69,1.,.216),.022,.006,flat_caps=True)
        box('maize',(-.784,-.502,.183),(.013,.012,.116))
        word(m,'MABEL',-.474,-.504,.183,.099,'white')
        word(m,'PLANAR BIPED',.335,-.504,.184,.033,'white')
        word(m,'2008',.652,-.504,.184,.033,'maize')
    box('aluminium',(0,0,.297),(1.7,1.012,.018))
    box('white',(0,0,.312),(1.66,.97,.012))
    for s in (-1,1):
        box('glass_clear',(0,s*.495,1.232),(1.676,.01,1.852))
        box('glass_clear',(s*.843,0,1.232),(.01,.998,1.852))
        if not m.lod:
            box('light',(0,s*.405,2.147),(1.51,.024,.014))
            for j in (-1,1):
                box('steel',(s*.84,j*.495,1.233),(.012,.012,1.86))
                for z in (.34,2.123):
                    box('aluminium',(s*.783,j*.5,z),(.064,.014,.064))
                    wheel(m,s*.783,j*.508,z,.01,.005,'graphite')
    box('satin',(0,0,2.162),(1.7,1.012,.028))
    box('dark',(0,0,2.184),(1.668,.978,.016))
    # Removable rear support fits the original boom pivot.
    box('graphite',(0,.391,.798),(.039,.046,.963))
    box('steel',(0,.392,.328),(.274,.122,.02))
    wheel(m,0,.36,HIP+.054,.037,.112,'steel')


def build(k):
    for name,fn in [('mabel_biped',replica),('mabel_vitrine',showcase)]:
        fn(k.part(name))
        k.place(name,CENTER,90,group='L1/exhibits')
