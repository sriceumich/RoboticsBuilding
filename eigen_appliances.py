"""Self-service counter for Eigen Café, in metres. Customers face local -Y."""
import numpy as np
from seating import Frame, proxy, round_box, spindle, tube


def case(m,mat,p,size,r=.012,front=False,solid=False):
    """Use a front-facing rounded profile for appliance doors and bezels."""
    if m.lod:
        m.box(mat,p,size,solid=solid)
        return
    if solid:
        proxy(m,p,size)
    w,d,h=size
    if front:
        frame=Frame(m,p,np.array([[1,0,0],[0,0,-1],[0,1,0]]))
        round_box(frame,mat,(0,0,0),(w,h,d),r,.34*r,flat_caps=mat=='white')
    else:
        round_box(m,mat,p,size,r,.34*r,flat_caps=mat=='white')


def cabinet(m):
    # Recessed plinth, inset reveals between white doors, solid surface top.
    m.box('graphite',(0,-.047,.056),(2.646,.545,.112))
    m.box('white',(0,-.033,.483),(2.729,.620,.758))
    case(m,'white',(0,0,.885),(2.8,.73,.05),.019,solid=True)
    case(m,'white',(0,-.345,.981),(2.791,.034,.15),.009,solid=True)
    if m.lod==2:return
    m.box('charcoal',(0,.282,.479),(2.713,.015,.754),solid=False)
    for j in range(6):
        x=(j-2.5)*.451
        case(m,'white',(x,.297,.48),(.447,.023,.744),.005,True)
        if not m.lod:
            h=x+(.162 if j%2==0 else -.162)
            tube(m,'aluminium',[(h,.302,.624),(h,.33,.624),(h,.34,.634),
                                (h,.34,.793),(h,.33,.803),(h,.302,.803)],.008,10)


def clock(m,x,y,z):
    # Four luminous seven-segment digits on the oven timer.
    for i,segments in enumerate(('bc','abdeg','abcdef','abcdef')):
        cx=x+(.023,.010,-.010,-.023)[i]
        for j,(dx,dz) in enumerate(((0,1),(-.5,.5),(-.5,-.5),(0,-1),(.5,-.5),(.5,.5),(0,0))):
            if 'abcdefg'[j] in segments:
                size=(.0018,.002,.0076) if dx else (.0076,.002,.0018)
                m.box('light',(cx+.01*dx,y,z+.01*dz),size,solid=False)
    for dz in (-.004,.004):
        m.box('light',(x,y,z+dz),(.002,.002,.002),solid=False)


def microwave(m,x):
    # Closed cavity on rubber feet. Door hinge on the customer's left.
    b=Frame(m,(x,0,0)).block
    case(m,'satin',(x,-.026,1.103),(.584,.474,.347),.021,True,True)
    case(m,'black',(x+.056,.226,1.11),(.449,.044,.299),.015,True,True)
    case(m,'screen',(x+.066,.249,1.113),(.345,.009,.201),.022,True)
    case(m,'dark',(x-.224,.228,1.11),(.103,.039,.298),.009,True)
    if m.lod==2:
        b('seal',(0,-.04,.922),(.512,.399,.024))
        return
    for dx in (-.234,.234):
        for y in (-.2,.159):
            m.rod('seal',(x+dx,y,.910),(x+dx,y,.935),.022,10)
    # Brushed handle with two returns on the door stile.
    h=x-.139
    tube(m,'aluminium',[(h,.241,1.006),(h,.283,1.006),(h,.296,1.019),
                        (h,.296,1.206),(h,.283,1.219),(h,.241,1.219)],.011,10)
    b('screen',(-.224,.249,1.216),(.088,.007,.041))
    b('aluminium',(-.224,.249,.991),(.083,.013,.034))
    if m.lod:return
    clock(m,x-.224,.253,1.217)
    for row in range(5):
        for col in range(3):
            u=-.224+(col-1)*.028
            z=1.175-.034*row
            mat=('green','graphite','cranberry')[col] if row==4 else 'graphite'
            b(mat,(u,.249,z),(.024,.006,.027))
            b('trim',(u,.252,z),(.008,.002,.003))
    for j in range(32):
        b('charcoal',(.066,.254,1.023+j*.0058),(.319,.0016,.0013))
    case(m,'glass_clear',(x+.066,.256,1.113),(.347,.004,.205),.017,True)
    for j in range(17):
        b('graphite',(-.224+.018*j,-.198,1.277),(.006,.093,.002))
    for side in (-1,1):
        for j in range(9):
            b('charcoal',(side*.292,-.149,1.003+j*.012),(.003,.127,.005))
    for j in range(23):
        b('charcoal',(-.204+.018*j,.211,.946),(.009,.004,.012))


def brewer(m,x,accent):
    # The dispensing recess is open all the way from the grate to the nozzles.
    b=Frame(m,(x,0,0)).block
    case(m,'black',(x,-.101,1.243),(.426,.404,.666),.035,solid=True)
    case(m,'graphite',(x,.174,.95),(.421,.246,.079),.029,solid=True)
    case(m,'seal',(x,.16,1.435),(.423,.203,.278),.028,True,True)
    case(m,'screen',(x,.265,1.44),(.343,.013,.218),.016,True)
    case(m,'satin',(x,.173,1.279),(.152,.121,.063),.015,solid=True)
    # Clear twin bean hoppers with removable lids.
    for side in (-1,1):
        u=x+side*.096
        case(m,'vision',(u,-.09,1.654),(.182,.309,.163),.024,solid=True)
        case(m,'black',(u,-.09,1.742),(.187,.313,.022),.015)
        if m.lod<2:
            case(m,'garden_metal',(u,-.09,1.626),(.158,.289,.127-.026*side),.013)
            b('satin',(side*.21,-.106,1.258),(.016,.327,.597))
            b('aluminium',(side*.19,.256,1.441),(.017,.02,.221))
            m.rod('steel',(x+side*.022,.192,1.220),(x+side*.022,.192,1.255),.013,12)
    if m.lod==2:return
    b('satin',(0,.197,.993),(.305,.166,.014))
    b('light',(0,.111,1.175),(.178,.024,.022))
    b(accent,(0,.272,1.52),(.297,.004,.025))
    b('aluminium',(0,.107,1.091),(.265,.015,.193))
    for i in range(3):
        u=(i-1)*.098
        b('dark',(u,.273,1.43),(.089,.005,.112))
        b('white',(u,.276,1.415),(.044,.004,.027+i*.009))
        b(accent,(u,.277,1.387),(.067,.003,.006))
    if m.lod:return
    # Slotted tray, steam wand, touch menu highlights and fan grille.
    for j in range(16):
        b('charcoal',((j-7.5)*.018,.196,1.001),(.007,.133,.003))
    tube(m,'steel',[(x+.139,.162,1.299),(x+.139,.162,1.264),
                    (x+.155,.185,1.217),(x+.155,.185,1.128)],.008,12)
    m.rod('seal',(x+.155,.185,1.117),(x+.155,.185,1.153),.012,10)
    for side in (-1,1):
        for j in range(12):
            b('charcoal',(side*.218,-.158,1.041+j*.012),(.003,.15,.005))
    for i in range(3):
        u=x+(i-1)*.098
        z=1.42+i*.0045
        tube(m,'white',[(u+.02,.277,z),(u+.032,.277,z),
                        (u+.032,.277,z-.013),(u+.020,.277,z-.013)],.0025,6)
        for j in range(2):
            b('trim',((i-1)*.098,.276,1.462+.009*j),(.041-.009*j,.003,.003))
    # Cup in one dispensing bay.
    if accent=='teal':
        spindle(m,'white',x,.201,[(1.003,.029),(1.007,.033),(1.123,.046),
                (1.125,.048),(1.128,.047),(1.128,.043),(1.017,.03)],20)
        spindle(m,'oak',x,.201,[(1.028,.037),(1.084,.044)],20)


def dispenser(m,x):
    case(m,'graphite',(x,-.04,.994),(.331,.479,.168),.023,solid=True)
    case(m,'steel',(x,.208,.973),(.329,.132,.126),.018,solid=True)
    for j in range(3):
        u=x+(j-1)*.105
        z=1.281+.046*j
        n=(18,10,6)[m.lod]
        spindle(m,'white',u,-.118,[(1.071,.044),(z-.125,.045),(z-.12,.048),(z,.034)],n)
        proxy(m,(u,-.118,(1.071+z)/2),(.088,.088,z-1.071))
        if m.lod==2:continue
        m.rod('seal',(u,-.118,1.075),(u,-.118,1.091),.051,n)
        m.rod('black',(u,.048,1.067),(u,.048,1.193-.021*j),.046,n)
        if not m.lod:
            for i in range(9+4*j):
                a=1.093+.011*i
                m.rod('trim',(u,-.118,a),(u,-.118,a+.004),.048,n)
            for i in range(7):
                a=1.183-.021*j-.012*i
                m.rod('charcoal',(u,.048,a),(u,.048,a+.005),.049,n)
            for i in range(8):
                m.box(('trim','cranberry','blue')[j],(u,.155+i*.014,1.035+.003*(i%3)),
                      (.081,.008,.047),solid=False)


def station(m):
    """One freestanding counter, including two ovens, two brewers and caddy."""
    cabinet(m)
    for x in (.363,1.031):
        microwave(m,x)
    brewer(m,-1.104,'teal')
    brewer(m,-.609,'cranberry')
    dispenser(m,-.159)
