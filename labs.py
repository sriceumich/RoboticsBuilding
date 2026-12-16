"""Replaceable research equipment in the McNeil Walking Robotics and Fly Labs.

The marked equipment footprint on AC-01, university tour photos 110 and 120
and interior reference views guide the layout. Equipment is static exhibit
geometry. Local fronts face -Y. All dimensions are in metres.
"""
from math import sin,cos,pi
import numpy as np
from partitions import xy
from geometry import rot
from seating import round_box, tube, spindle, proxy

def panel(m,c,p,s,a=0):
    m.box(c,p,s,a,False)

def casing(m,c,p,s,r=.025):
    if m.lod:panel(m,c,p,s)
    else:round_box(m,c,p,s,r,min(r*.49,min(s)*.39),3)

def link(m,c,p,q,r,b=None):
    if m.lod:m.rod(c,p,q,r,6)
    else:tube(m,c,[p,q],(r,b if b else r),12)

def hub(m,p,r,w):
    x,y,z=p
    m.rod('graphite',(x-w,y,z),(x+w,y,z),r,16 if not m.lod else 7)
    if m.lod:return
    for s in (-1,1):
        for i,(c,rad) in enumerate([('aluminium',.84),('dark',.54),('satin',.31)]):
            m.rod(c,(x+s*(w+i*.003),y,z),(x+s*(w+(i+1)*.003),y,z),rad*r,14)

def deck(m):
    # Exposed surface of a recessed rig, almost level with the concrete finish.
    m.box('seal',(0,0,.002),(3.45,4.05,.004))
    panel(m,'charcoal',(0,0,.005),(2.49,3.46,.004))
    for s in (-1,1):
        for j in range(4):
            panel(m,'black',(s*1.485,(j-1.5)*1.01,.007),(.467,1.003,.009))
            if not m.lod:
                for a in (-1,1):
                    for b in (-1,1):
                        x=s*1.485+a*.182
                        y=(j-1.5)*1.01+b*.45
                        link(m,'steel',(x,y,.011),(x,y,.014),.014)
        panel(m,'black',(0,s*1.886,.007),(2.495,.268,.009))
        if m.lod<2:
            link(m,'graphite',(-1.24,s*1.739,-.022),(1.24,s*1.739,-.022),.033)
            for j in range(-10,11):
                panel(m,'maize',(s*1.65,j*.18,.012),(.092,.052,.002),-42)
            for j in range(-6,7):
                panel(m,'maize',(j*.18,s*1.963,.012),(.094,.052,.002),-42)
        if not m.lod:
            for j in range(-1,2):
                panel(m,'satin',(s*1.438,j*1.01+.255,.013),(.224,.09,.003))
                for t in range(3):
                    panel(m,'dark',(s*1.438,j*1.01+.23+t*.022,.015),(.162,.009,.001))
    # Overhead test carriage. Pivot marked by the suspension line.
    for s in (-1,1):
        panel(m,'steel',(s*.52,0,4.824),(.112,5.1,.24))
        panel(m,'graphite',(s*.52,0,4.702),(.133,5.1,.022))
    panel(m,'blue',(0,0,4.635),(1.26,.195,.123))
    casing(m,'maize',(0,0,4.494),(.321,.274,.204))
    link(m,'blue',(0,0,4.4),(0,0,1.285),.009)

def walker(m):
    # Biped in mid-stride. Narrow sprung legs, paired pivots and sloping shoulders.
    proxy(m,(0,0,.731),(.66,.55,1.452))
    casing(m,'blue',(0,0,1.103),(.298,.224,.485),.067)
    casing(m,'steel',(0,0,1.319),(.417,.23,.131),.046)
    casing(m,'satin',(0,0,.857),(.275,.19,.156),.034)
    link(m,'aluminium',(0,0,1.38),(0,0,1.48),.071)
    link(m,'black',(0,0,1.41),(0,0,1.47),.079)
    if not m.lod:
        panel(m,'maize',(-.071,-.114,1.196),(.059,.008,.039))
        for i in range(6):
            panel(m,'white',(.005+i*.014,-.114,1.196),(.008,.006,.026))
        for j in range(8):
            panel(m,'graphite',(0,.111,.99+.026*j),(.18,.008,.012))
    for s in (-1,1):
        x=.134*s
        p=(x,0,.85)
        q=(x,-.136+s*.088,.532)
        r=(x,.064+s*.164,.225)
        f=(x,s*.181,.052)
        for point,radius in [(p,.081),(q,.06),(r,.041)]:
            hub(m,point,radius,radius*.82)
        link(m,'blue',p,q,.078,.051)
        link(m,'steel',q,r,.043,.031)
        link(m,'blue',r,f,.034,.021)
        if not m.lod:
            link(m,'black',(x*1.36,q[1],q[2]),(x*1.26,r[1],r[2]),.012)
            link(m,'steel',(x*1.26,r[1],r[2]),(x*1.09,f[1]-.033,.046),.012)
        casing(m,'satin',(x,f[1]-.042,.027),(.074,.182,.038),.02)
        shoulder=(.217*s,0,1.3)
        elbow=(.366*s,s*.088,1.071)
        wrist=(.384*s,-.143+s*.19,.874)
        hub(m,shoulder,.063,.045)
        hub(m,elbow,.042,.036)
        link(m,'blue',shoulder,elbow,.062,.041)
        link(m,'black',elbow,wrist,.041,.019)
        link(m,'graphite',wrist,(wrist[0],wrist[1]-.051,.829),.021,.019)

def dog(m,paint):
    proxy(m,(0,0,.313),(.464,.834,.626))
    casing(m,'graphite',(0,0,.493),(.302,.714,.212),.067)
    casing(m,paint,(0,-.303,.505),(.308,.214,.218),.058)
    casing(m,paint,(0,.293,.493),(.306,.198,.193),.045)
    casing(m,'aluminium',(0,-.008,.603),(.197,.378,.044),.019)
    casing(m,'black',(0,-.408,.524),(.225,.018,.081),.009)
    for s in (-1,1):
        link(m,'screen',(s*.065,-.404,.521),(s*.065,-.425,.521),.024)
        if not m.lod:
            for j in range(13):
                panel(m,'steel',(s*.139,(j-6)*.026,.55),(.032,.012,.086))
        for sign in (-1,1):
            hip=(s*.164,sign*.268,.503)
            knee=(s*.213,sign*.144,.266)
            foot=(s*.221,sign*.266,.039)
            hub(m,hip,.074,.055)
            link(m,paint,hip,knee,.059,.034)
            hub(m,knee,.046,.033)
            link(m,'charcoal',knee,foot,.029,.016)
            casing(m,'seal',(foot[0],foot[1],.031),(.054,.077,.062),.023)
            if not m.lod:
                link(m,'aluminium',(hip[0]*1.15,hip[1],.451),(knee[0],knee[1],.308),.018,.011)
                link(m,'black',(knee[0]-.021*s,knee[1],knee[2]),(foot[0]-.013*s,foot[1],foot[2]),.008)

def manipulator(m):
    # White mobile base with a folded arm, mast and stereo head.
    proxy(m,(0,.025,.652),(.614,.663,1.304))
    if m.lod:
        m.rod('white',(0,0,.043),(0,0,.36),.306,10)
    else:
        spindle(m,'dark',0,0,[(.015,.226),(.069,.297),(.095,.308),(.18,.31)],32)
        spindle(m,'white',0,0,[(.176,.31),(.292,.308),(.328,.28),(.339,.242)],32)
        spindle(m,'blue',0,0,[(.129,.312),(.172,.312)],32)
        for i in range(8):
            theta=(i+.5)*pi/4
            panel(m,'black',(.309*cos(theta),.309*sin(theta),.231),(.008,.069,.046),theta*180/pi)
    casing(m,'white',(0,.124,.746),(.187,.159,.861),.045)
    casing(m,'teal',(0,.098,1.197),(.311,.176,.145),.041)
    casing(m,'black',(0,.015,1.21),(.261,.025,.092),.011)
    for s in (-1,1):
        link(m,'screen',(s*.08,.013,1.211),(s*.08,-.018,1.211),.031)
        hub(m,(s*.264,.007,.104),.103,.037)
    arm=[(0,.038,.922),(.163,-.064,.851),(.193,-.109,.554),(.067,-.183,.51),(-.13,-.178,.48)]
    for j,(a,b) in enumerate(zip(arm,arm[1:])):
        link(m,'white',a,b,.059,.049)
        for t,c in [(.87,'teal'),(.92,'blue')]:
            link(m,c,np.array(a)*t+np.array(b)*(1-t),np.array(a)*(t-.081)+np.array(b)*(1.081-t),.064)
        hub(m,b,.054,.048)
    for dz in [-.048,.048]:
        panel(m,'graphite',(-.217,-.178,.48+dz),(.14,.029,.019))

def whiteboard(m):
    m.box('white',(0,0,1.266),(1.86,.041,1.152))
    for s in (-1,1):
        link(m,'aluminium',(s*.94,0,.08),(s*.94,0,1.843),.021)
        panel(m,'steel',(s*.94,0,.105),(.045,.608,.046))
        for d in (-1,1):hub(m,(s*.94,d*.276,.047),.047,.024)
        panel(m,'steel',(0,0,1.266+s*.577),(1.897,.055,.025))
    panel(m,'aluminium',(0,-.066,.693),(1.75,.098,.02))
    if m.lod:return
    for j,c in enumerate(['orange','blue','graphite']):
        x=-.651+j*.185
        link(m,c,(x,-.079,.712),(x+.132,-.079,.712),.012)
    # Drawn gait traces on a demonstration board.
    for i in range(2):
        z=1.472-i*.447
        panel(m,'graphite',(-.042,-.022,z),(1.405,.004,.004))
        panel(m,'graphite',(-.741,-.022,z),(.005,.004,.381))
        xs=np.linspace(-.741,.674,43)
        pts=[(x,-.023,z+.125*sin(11*x+i)*cos(3*x)) for x in xs]
        for a,b in zip(pts,pts[1:]):
            m.beam(['blue','orange'][i],a,b,.004,.006)
    # Clip-on miniature basketball hoop from the studio reference.
    panel(m,'trim',(.597,-.037,1.875),(.272,.025,.176))
    points=[(.597+.113*cos(t),-.153+.113*sin(t),1.849) for t in np.linspace(0,2*pi,23)]
    for i,(a,b) in enumerate(zip(points,points[1:])):
        link(m,'orange',a,b,.006)
        if i%2==0:link(m,'white',a,((a[0]-.597)*.61+.597,(a[1]+.153)*.61-.153,1.713),.002)

def tool_cart(m):
    proxy(m,(0,0,.537),(1.233,.639,1.074))
    casing(m,'dark',(0,0,.537),(1.193,.619,.838),.028)
    casing(m,'oak',(0,0,.978),(1.231,.645,.056),.016)
    for s in (-1,1):
        for y in (-.239,.239):hub(m,(s*.514,y,.078),.078,.04)
    if m.lod==2:return
    for i in range(6):
        panel(m,'black',(0,-.315,.232+.124*i),(1.124,.022,.114))
        panel(m,'steel',(0,-.339,.271+.124*i),(1.062,.035,.019))
    casing(m,'graphite',(-.345,.06,1.145),(.423,.287,.282))
    panel(m,'screen',(-.35,-.09,1.15),(.312,.011,.193))
    for i in range(7):panel(m,'teal',(-.453+.035*i,-.097,1.15),(.021,.004,.016+i*.012))

def fly_frame(m):
    # A full-height perimeter with camera bars and two fine rear screens.
    for s in (-1,1):
        m.box('graphite',(s*4.53,2.337,6.835),(.078,4.73,.11),solid=False)
        for x in [-4.53,4.53]:
            m.box('graphite',(x,s*4.683,6.82),(.101,.098,13.64))
        for z in [3.115,7.18,12.91]:
            panel(m,'steel',(0,s*4.683,z),(9.2,.109,.087))
            panel(m,'steel',(s*4.53,0,z),(.073,9.36,.094))
            if m.lod==2:continue
            for x in [-3.92,-.659,3.92]:
                panel(m,'black',(x,s*4.619,z-.153),(.132,.211,.265))
                link(m,'graphite',(x,s*4.528,z-.137),(x,s*4.483,z-.137),.063)
                link(m,'screen',(x,s*4.48,z-.137),(x,s*4.471,z-.137),.04)
                panel(m,'display',(x,s*4.51,z-.235),(.026,.012,.011))
    # A fine open mesh over the upper field.
    for s in (-1,1):
        for y in (-.73,1.481):
            panel(m,'dark',(s*4.53,y,1.557),(.101,.102,3.114))
            panel(m,'trim',(s*4.53,y,2.975),(.192,.21,.074))

    if not m.lod:
        for x in np.linspace(-4.53,4.53,82):
            panel(m,'dark',(x,4.683,8.103),(.005,.005,9.771))
        for z in np.linspace(3.245,12.96,86):
            panel(m,'dark',(0,4.68,z),(9.06,.006,.006))
    for x in [-3.,3.]:
        panel(m,'light',(x,0,13.71),(.144,8.74,.089))
        for y in [-3.,3.]:
            link(m,'steel',(x,y,13.72),(x,y,13.794),.016)

def rotorcraft(m):
    # Bench-top display with segmented outer hoops, visible wiring and rotor disks.
    proxy(m,(0,0,.522),(1.36,.916,1.044))
    casing(m,'oak',(0,0,.816),(1.36,.916,.052),.029)
    panel(m,'charcoal',(0,0,.845),(1.052,.789,.006))
    for s in (-1,1):
        for d in (-1,1):
            panel(m,'graphite',(s*.584,d*.368,.395),(.043,.043,.79))
            x,y=s*.215,d*.208
            paint='maize' if s>0 else 'blue'
            link(m,'dark',(0,0,1.005),(x,y,1.005),.018)
            link(m,'graphite',(x,y,.973),(x,y,1.046),.029)
            if m.lod<2:
                link(m,'orange',(.01,.01,1.02),(x,y,1.018),.004)
                panel(m,'dark',(x,y,1.053),(.261,.025,.014),s*31+d*27)
                panel(m,'black',(x,y,1.067),(.025,.016,.019))
                for j in range(12):
                    t=j*pi/6
                    a=(x+.156*cos(t),y+.156*sin(t),1.064)
                    b=(x+.156*cos(t+pi/6),y+.156*sin(t+pi/6),1.064)
                    link(m,paint,a,b,.006)
                    if j%3==0:link(m,paint,a,(x,y,1.004),.005)
        link(m,'dark',(s*.045,0,1.001),(s*.108,0,.859),.011)
        link(m,'black',(s*.108,-.134,.858),(s*.108,.134,.858),.011)
    casing(m,'orange',(0,0,1.004),(.158,.213,.074))
    casing(m,'black',(0,0,1.069),(.129,.154,.067))

def ceiling(m):
    """Suspended linear lights, cable trays, utility drops and retractable cords."""
    for x in (-2.15,2.15,5.54):
        panel(m,'graphite',(x,0,4.432),(.075,10.84,.073))
        for y in [-5.,-2.5,0,2.5,5.]:
            link(m,'steel',(x,y,4.451),(x,y,4.94),.014)
        for y in [-3.66,0,3.66]:
            panel(m,'trim',(x,y,4.36),(.212,2.96,.076))
            panel(m,'light',(x,y,4.316),(.16,2.934,.017))
    for x in [-2.623,5.962]:
        link(m,'satin',(x,-5.73,4.629),(x,5.53,4.629),.151)
        for y in np.linspace(-5.62,5.41,8):
            link(m,'aluminium',(x,y-.032,4.629),(x,y+.032,4.629),.169)
            link(m,'graphite',(x,y,4.777),(x,y,4.94),.018)
    if m.lod==2:return
    for y in (-5.194,-2.105,3.046):
        for dx in [-.143,.143]:
            panel(m,'aluminium',(1.89,y+dx,4.033),(10.271,.041,.105))
        for x in (-3.1,2.09,6.72):
            link(m,'dark',(x,y,4.034),(x,y,4.94),.012)
            panel(m,'graphite',(x,y,4.035),(.094,.353,.11))
        for x in np.linspace(-3.132,6.86,46):
            panel(m,'steel',(x,y,4.008),(.032,.28,.021))
        x=6.539
        hub(m,(x,y,3.904),.15,.06)
        link(m,'black',(x,y+.114,3.86),(x,y+.114,1.868),.009)
        casing(m,'maize',(x,y+.114,1.838),(.06,.058,.138),.008)
        if not m.lod:
            tube(m,'black',[(x,y+.114,1.77),(x,y+.114,1.349),(x+.126,y+.114,1.214),
                            (x+.278,y+.114,1.297),(x+.466,y+.114,1.681),
                            (x+.585,y+.114,1.871),(x+.59,y+.114,3.982)],.008)

def flight_console(m):
    """High control window, overhead duct and test instruments behind the drone table."""
    m.box('charcoal',(0,0,1.609),(6.477,.17,3.218))
    panel(m,'screen',(0,-.09,1.897),(5.571,.043,1.406))
    panel(m,'satin',(0,-.135,1.187),(5.647,.236,.059))
    panel(m,'graphite',(0,0,3.23),(6.483,.311,.102))
    for x in (-2.793,0,2.793):
        panel(m,'steel',(x,-.112,1.9),(.066,.072,1.411))
    link(m,'aluminium',(-4.542,.028,3.718),(4.542,.028,3.718),.174)
    for x in [-3.62,-1.82,0,1.82,3.62]:
        link(m,'steel',(x-.038,.028,3.718),(x+.038,.028,3.718),.187)
        panel(m,'dark',(x,.028,3.343),(.039,.044,.483))
    if m.lod==2:return
    for x in [-2.13,-1.64,-.65,.44,1.086,2.14]:
        panel(m,'trim',(x,-.195,1.315),(.355,.116,.2))
        panel(m,'dark',(x,-.262,1.328),(.26,.024,.127))
        panel(m,'teal',(x-.051,-.279,1.326),(.133,.01,.089))
        panel(m,'display',(x+.088,-.28,1.328),(.028,.011,.021))

def build(k):
    parts={'walk_recess':deck,'walk_biped':walker,'walk_yellow':lambda m:dog(m,'maize'),
           'walk_teal':lambda m:dog(m,'teal'),'walk_mobile_arm':manipulator,
           'walk_marker_board':whiteboard,'walk_tool_cart':tool_cart,
           'fly_mocap':fly_frame,'fly_demonstrator':rotorcraft}
    for name,draw in parts.items():draw(k.part(name))
    def add(name,x,y,yaw=0,z=0):
        k.place(name,(*xy(x,y),z),yaw,group='L1/'+('fly_lab' if name.startswith('fly') else 'walk_lab'))
    ceiling(k.part('walk_services'))
    add('walk_services',234,484)
    add('walk_recess',234,484)
    add('walk_biped',234,484,0,.007)
    m=k.part('walk_training_mats')
    for i in range(3):
        for j in range(3):
            panel(m,'charcoal' if (i+j)%2 else 'dark',((i-1)*.731,(j-1)*.731,.006),(.73,.73,.012))
    panel(m,'green',(1.847,.28,.012),(1.399,1.531,.024))
    add('walk_training_mats',243,533)
    add('walk_yellow',241,534,28,.012)
    add('walk_teal',260,529,-24,.024)
    add('walk_mobile_arm',226,529,-24)
    add('walk_marker_board',218,514,9)
    add('walk_tool_cart',205,477,64)
    add('walk_tool_cart',277,448,0)
    for x in (237,259,281):
        add('faculty_desk',x,441)
    for y in (457,476,495,514):
        add('faculty_desk',309,y,-90)
    # AC-01 Fly Lab is rotated to align with the southwest end of the envelope.
    add('fly_mocap',159,623,41.35)
    def place(name,x,y,yaw):
        loc=np.array([*xy(159,623),0])+rot(41.35)@np.array([x,y,0])
        k.place(name,loc,41.35+yaw,group='L1/fly_lab')
    flight_console(k.part('fly_control'))
    place('fly_control',0,4.872,0)
    place('fly_demonstrator',-1.63,1.33,-22)
    place('research_bench',-3.92,-1.727,90)
    place('faculty_desk',1.957,3.8,0)
    place('walk_tool_cart',3.916,1.221,-90)
