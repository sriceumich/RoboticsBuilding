"""Movable FRB fit-out, in local metres, with an independent placement list.

The 2021 composite plans inform the furniture groupings. The cafe, research
fixtures, and colours are interpretations informed by the U-M audio tour,
especially /100-atrium.html, /145-water-tank.html, and /210-rob-550.html.
All placement coordinates use the common grid registered to the first sheet.
"""

from math import cos, sin, pi, degrees
from shapely import Polygon
import seating


def detail(m, material, x, y, z, w, d, h, angle=0):
    m.box(material, (x, y, z), (w, d, h), yaw=angle, solid=False)


def seat(m, x, y, direction, colour, swivel=False):
    """Stacking chair facing Y for direction 1, and its office variation."""
    if not m.lod:
        return seating.chair(m,x,y,direction,colour,swivel)
    b = lambda mat, a, c, z, w, d, h: detail(m, mat, x+a, y+direction*c, z, w, d, h)
    b(colour, 0, 0, .455, .459, .434, .066)
    b(colour, 0, -.237, .719, .435, .045, .285)
    if m.lod == 2:
        b('graphite', 0, 0, .211, .28, .28, .422)
        return
    for a in (-.17, .17):
        b('graphite', a, -.21, .516, .028, .033, .24)
        if not swivel:
            for c in (-.158, .158):
                b('graphite', a, c, .211, .028, .028, .422)
    if swivel:
        b('black', 0, 0, .252, .082, .082, .341)
        for i in range(5):
            t = i * 2*pi/5
            a, c = .144*cos(t), .144*sin(t)
            detail(m, 'graphite', x+a, y+c, .083, .284, .044, .041, 72*i)


def desk(m, x, y, w, d, top='oak', height=.752, legs='aluminium'):
    if not m.lod:
        return seating.desk(m,x,y,w,d,top,height,legs)
    m.box(top, (x,y,height-.023), (w,d,.046))
    for s in (-1,1):
        a = x+s*(w/2-.143)
        if m.lod==2:
            detail(m, legs, a, y, (height-.046)/2, .08, d-.216, height-.046)
        else:
            for side in (-1,1):
                detail(m, legs, a, y+side*(d/2-.108), (height-.046)/2,
                       .052,.052,height-.046)
            detail(m, legs, a, y, .076, .047, d-.216, .055)
    if m.lod<2:
        detail(m, 'graphite', x, y, height-.104, w-.286, .058, .116)


def computer(m, x, y, z):
    if not m.lod:
        return seating.workstation(m,x,y,z)
    detail(m, 'dark', x, y, z+.31, .556,.043,.339)
    detail(m, 'graphite', x, y, z+.098, .061,.04,.196)
    if m.lod<2:
        detail(m, 'screen', x, y-.023, z+.31, .531,.004,.306)
        detail(m, 'black', x, y, z+.008, .233,.163,.016)
        detail(m, 'graphite', x, y-.276, z+.014, .415,.141,.028)


def study_table(m, places, top, colour):
    size = .708*places+.12
    desk(m, 0,0,size,1.247,top)
    for i in range(places):
        x = (i-(places-1)/2)*.708
        for d in (-1,1):
            seat(m,x,-d*.838,d,colour)
    if not m.lod:
        for i in (-1,1):
            seating.outlet(m,i*size*.251,0,.752)


def faculty(m):
    desk(m, 0, 0, 1.673, .797)
    seat(m, -.182, -.61, 1, 'graphite', True)
    computer(m, -.16, .181, .752)
    if not m.lod:
        seating.mobile_file(m)
        for i,mat in enumerate(('blue','white','fabric')):
            seating.hardcover(m,.528,.024,.752+.038*i,mat,7*i,.179,.264,.038)
        return
    detail(m,'trim',.526,0,.353,.337,.562,.706)
    if m.lod < 2:
        for z in (.231,.476,.633):
            detail(m, 'white',.526,-.289,z,.323,.016,.12)
            detail(m, 'aluminium',.526,-.317,z+.02,.155,.041,.016)
        for i,mat in enumerate(('blue','white','fabric')):
            detail(m,mat,.528,.024,.771+.038*i,.179,.264,.038,7*i)


def commons(m):
    """Paired upholstered settees and an occasional table."""
    if not m.lod:
        return seating.lounge(m)
    for side in (-1,1):
        m.box('fabric', (0,side*.981,.234), (1.725,.682,.412))
        detail(m,'fabric',0,side*1.288,.617,1.725,.157,.527)
        for s in (-1,1):
            detail(m,'fabric',s*.808,side*.916,.497,.146,.552,.194)
            if m.lod<2:
                detail(m,'teal',s*.364,side*.916,.448,.713,.566,.073)
                detail(m,'maize' if s==side else 'blue',s*.542,side*1.12,.633,.294,.153,.296)
    detail(m,'oak',0,0,.389,1.059,.537,.048)
    detail(m,'graphite',0,0,.1825,.645,.21,.365)


def crescent(m):
    """Curved grey seating and side table facing the atrium video wall."""
    if not m.lod:
        return seating.crescent(m)
    def ring(r, t):
        return (r*sin(t), 3.48-r*cos(t))

    def upholstery(ri, ro, lo, hi, z, top, n):
        angles = [lo+(hi-lo)*i/n for i in range(n+1)]
        outline = [ring(ro,a) for a in angles]+[ring(ri,a) for a in reversed(angles)]
        m.plate('fabric',Polygon(outline),z,top,solid=False)

    segments = (4,2,1)[m.lod]
    for j in range(5):
        t = (j-2)*.174
        lo,hi = t-.0865,t+.0865
        m.box('graphite',(*ring(3.48,t),.066),(.578,.597,.132),yaw=degrees(t))
        upholstery(3.126,3.859,lo,hi,.105,.384,segments)
        upholstery(3.102,3.693,lo,hi,.386,.463,segments)
        upholstery(3.692,3.866,lo,hi,.384,.846,segments)
    n = (32,16,8)[m.lod]
    m.rod('oak',(.17,1.048,.408),(.17,1.048,.445),.415,n=n)
    m.rod('black',(.17,1.048,.02),(.17,1.048,.408),.049,n=n)
    m.rod('graphite',(.17,1.048,0),(.17,1.048,.022),.29,n=n)


def collaboration(m):
    """Oak study bench and suspended acoustic baffle with an inset ring light."""
    def slab(center,size):
        if m.lod:
            m.box('oak',center,size)
        else:
            seating.oak_slab(m,center,size)
    slab((0,0,.732),(2.248,.846,.054))
    for side in (-1,1):
        slab((0,.816*side,.432),(2.248,.332,.045))
        for a in (-.818,.818):
            detail(m,'trim',a,.563*side,.029,.073,1.122,.058)
            m.beam('trim',(a,.58*side,.027),(a,.287*side,.715),.068,.07)
            m.beam('trim',(a,.96*side,.027),(a,.724*side,.417),.068,.07)
    if m.lod==0:
        seating.laptop(m)
        seating.hardcover(m,-.41,-.159,.759,'blue',-17,.211,.272,.026)
    # Exposed slots between the wood frame and dark fabric reveal the luminous ring.
    detail(m,'graphite',0,0,3.135,2.201,1.988,.059)
    for s in (-1,1):
        for t in (-1,1):
            detail(m,'steel',s*.905,t*.797,3.665,.012,.012,1.006 if not m.lod else 1.)
    for i in range(6):
        t = i*pi/3
        detail(m,'oak',.848*sin(t),.848*cos(t),3.058,1.,.17,.135,-60*i)
    n = (32,16,8)[m.lod]
    m.rod('light',(0,0,3.074),(0,0,3.108 if not m.lod else 3.101),.432,n=n)
    m.rod('dark',(0,0,3.063),(0,0,3.076 if not m.lod else 3.073),.373,n=n)


def round_table(m, pair):
    if not m.lod:
        return seating.cafe_table(m,pair)
    m.box('aluminium',(0,0,.369),(.078,.078,.738))
    count = (24,12,6)[m.lod]
    if pair:
        m.rod('white',(0,0,.713),(0,0,.752),.46,n=count)
    else:
        detail(m,'white',0,0,.7325,1.094,.885,.039)
    m.rod('steel',(0,0,0),(0,0,.037),.262,n=count)
    for side in (-1,1):
        for i in ((0,) if pair else (-1,1)):
            seat(m,i*.273,-side*.642,side,'white' if pair else 'trim')


def cafe(m):
    # The customer side faces north into the atrium.
    m.box('oak',(0,0,.49),(5.98,.798,.98))
    detail(m,'white',0,0,1.011,6.112,.927,.062)
    detail(m,'graphite',0,.407,.066,5.98,.022,.132)
    if not m.lod:
        for i in range(-58,59):
            detail(m,'oak',i*.05,.419,.545,.029,.043,.817)
    # Glass-fronted service case and counter display.
    detail(m,'glass_clear',1.562,.268,1.353,2.127,.02,.615)
    for sign in (-1,1):
        detail(m,'aluminium',1.562+sign*1.037,0,1.353,.042,.55,.622)
        detail(m,'trim',1.562,0,1.343+sign*.309,2.1,.554,.029)
    detail(m,'aluminium',1.562,0,1.351,2.067,.503,.023)
    detail(m,'graphite',-.263,.127,1.191,.351,.212,.298)
    detail(m,'screen',-.263,.241,1.254,.327,.021,.153)
    if not m.lod:
        seating.espresso(m)
        seating.pastries(m)
    else:
        detail(m,'steel',-1.653,-.021,1.298,1.065,.532,.512)
        detail(m,'black',-1.653,.248,1.316,.927,.02,.261)
        if m.lod<2:
            for i in range(3):
                for row in range(3):
                    col = 'orange' if row==1 else 'white'
                    m.rod(col,(-1.944+i*.129,.07,1.554+.081*row),
                          (-1.944+i*.129,.07,1.635+.081*row),.047,n=10)
            for i in range(6):
                for j in range(2):
                    detail(m,'oak' if i%2 else 'maize',.701+i*.329,0,1.122+j*.303,.21,.269,.11)
    # Freestanding gantry carrying hanging menu boards.
    for s in (-1,1):
        detail(m,'graphite',s*2.917,-.341,2.023,.046,.046,2.004)
    detail(m,'graphite',0,-.341,3.026,5.88,.072,.061)
    for i in (-1,0,1):
        x = i*1.398
        detail(m,'dark',x,-.341,2.585,1.291,.066,.824)
        if m.lod<2:
            detail(m,'maize',x,-.306,2.841,.46,.005,.042)
            for j,w in enumerate((.801,.921,.758,.688,.856)):
                detail(m,'trim',x-.462+w/2,-.306,2.704-j*.091,w,.005,.012)


def bench(m, course=False):
    """Research fixture or teaching bench with a depth camera and test blocks."""
    desk(m,0,0,2.083,.921,'oak',height=.888,legs='graphite')
    computer(m,-.639,.164,.888)
    if course:
        for s in (-1,1):
            detail(m,'aluminium',s*.938,.411,1.535,.042,.052,1.294)
        detail(m,'aluminium',0,.411,2.167,1.919,.066,.052)
        detail(m,'graphite',.284,.223,2.126,.046,.456,.052)
        detail(m,'black',.284,0,2.077,.183,.055,.072)
        detail(m,'trim',.357,-.028,.898,1.037,.752,.02)
        if not m.lod:
            # Simple presentation model of a desktop manipulator.
            m.rod('black',(.611,.101,.908),(.611,.101,.996),.088,n=16)
            points=[(.611,.101,.964),(.611,.101,1.132),(.421,.091,1.349),
                    (.179,-.024,1.273),(.179,-.024,1.155)]
            for i,(a,b) in enumerate(zip(points,points[1:])):
                m.rod('graphite',a,b,.05 if i<3 else .027,n=10)
                x,y,z=b
                m.rod('teal',(x,y-.056,z),(x,y+.056,z),.056 if i<3 else .029,n=12)
            for i,mat in enumerate(('blue','orange','maize','green')):
                detail(m,mat,.019+i*.149,-.243,.941,.066,.066,.066,i*21)
        seat(m,-.49,-.687,1,'graphite',True)
    else:
        for sign in (-1,1):
            detail(m,'steel',sign*.975,.398,1.332,.044,.044,.888)
        for j in range(2):
            detail(m,'trim',0,.307,1.485+.277*j,2.049,.262,.033)
        detail(m,'trim',.64,0,.409,.451,.666,.818)
        if m.lod < 2:
            for j,mat in enumerate(('blue','teal','graphite','blue','trim')):
                detail(m,mat,-.839+j*.407,.284,1.587,.292,.197,.171)
                detail(m,'white',-.839+j*.407,.182,1.592,.119,.009,.048)
            for i in range(4):
                detail(m,'graphite',.64,-.338,.181+.184*i,.298,.031,.016)
            detail(m,'steel',.402,.138,1.03,.387,.332,.284)
            detail(m,'black',.341,-.031,1.048,.163,.009,.123)


def tank(m):
    """Freestanding research tank shown at the north of the tour cutaway."""
    m.box('graphite',(0,0,.113),(3.548,4.94,.226))
    m.box('teal',(0,0,1.427),(3.328,4.731,2.402))
    for s in (-1,1):
        m.box('blue',(0,s*2.418,1.516),(3.55,.103,2.58))
        m.box('glass_clear',(s*1.719,0,1.516),(.102,4.732,2.58))
        for z in (.323,2.79):
            detail(m,'steel',0,s*2.426,z,3.582,.122,.135)
            detail(m,'steel',s*1.73,0,z,.122,4.86,.135)
        if m.lod<2:
            for i in range(-2,3):
                detail(m,'blue',s*1.772,i*1.166,1.541,.11,.077,2.484)
            for i in range(-2,3):
                detail(m,'steel',i*.851,s*2.488,1.541,.061,.073,2.484)


def treadmill(m):
    m.box('graphite',(0,0,.158),(1.782,3.119,.316))
    for side in (-1,1):
        detail(m,'black',side*.384,0,.329,.746,2.955,.026)
        detail(m,'aluminium',side*.854,0,.748,.041,.071,.904)
        detail(m,'black',side*.854,0,1.204,.058,1.937,.056)
        if not m.lod:
            for i in range(-8,9):
                detail(m,'maize',side*.823,.164*i,.32,.111,.048,.008,32*side)
    detail(m,'graphite',0,1.359,.804,.058,.062,1.005)
    detail(m,'dark',0,1.359,1.382,.476,.067,.288)
    detail(m,'screen',0,1.322,1.382,.439,.009,.25)


def build(k):
    """Place independently replaceable clusters on all four levels."""
    levels=(0,5.18,9.60,14.02)
    def put(name, floor, u, v, yaw=0):
        k.place(name, ((u-234.4)*.10923,(542-v)*.10923,levels[floor-1]),
                yaw=yaw,group=f'L{floor}/furniture')

    cafe(k.part('cafe_servery'))
    round_table(k.part('cafe_pair'),True)
    round_table(k.part('cafe_four'),False)
    study_table(k.part('project_table'),3,'white','graphite')
    study_table(k.part('seminar_table'),4,'oak','blue')
    faculty(k.part('faculty_desk'))
    commons(k.part('lounge_pair'))
    crescent(k.part('atrium_crescent'))
    collaboration(k.part('collaboration_bench'))
    bench(k.part('research_bench'))
    bench(k.part('teaching_bench'),True)
    treadmill(k.part('lab_treadmill'))
    tank(k.part('research_tank'))

    # First floor cafe, along the south glazing, clear of the stair and columns.
    put('cafe_servery',1,298,740,8)
    for i,(x,y,angle) in enumerate(((388,706,13),(419,699,15),(447,691,15),
            (471,684,17),(508,671,20),(537,660,20),(561,650,22),(588,639,24),
            (614,627,25),(641,614,26),(665,604,27),(691,591,30),(715,577,31))):
        put('cafe_pair' if i%3==0 else 'cafe_four',1,x,y,angle)
    for x,y in ((279,631),(308,608)):
        put('lounge_pair',1,x,y,37)
    for x,y in ((446,583),(446,627)):
        put('atrium_crescent',1,x,y,90)
    # Cluster locations follow classroom furniture centre lines.
    for x, rows in ((505,(450,479,505)),(553,(435,465,492,519)),
                    (585,(428,459,488,515)),(619,(471,)),(653,(424,471,522)),
                    (682,(424,471,522)),(710,(424,471,522)),(739,(424,471))):
        for y in rows:
            put('seminar_table',1,x,y,0 if x<610 else 90)
    for x in (551,581,611):
        put('project_table',1,x,336,90)
        put('project_table',1,x,362,90)
    for x,y,spin in ((470,325,0),(446,367,180),(476,346,-90),(694,269,90),
                     (747,251,0),(781,250,0),(806,285,-90),(773,344,-90),(792,364,180),
                     (475,304,180),(609,286,-90),(665,351,-90),(299,491,-90),
                     (299,525,-90),(216,504,63),(408,435,90),(473,504,-90)):
        put('research_bench',1,x,y,spin)
    put('research_tank',1,428,273)
    for x,y in ((234,484),(452,442),(452,496)):
        put('lab_treadmill',1,x,y)
    put('faculty_desk',1,694,351)
    # Upper offices use the registered column grid, including the 3rd sheet offset.
    for floor in (2,3):
        west_bays = (318,346) if floor==2 else (276,304,332,360)
        for x in west_bays + (416,444,472,500,528,555,583,611,639,667,695,723,751,779,807):
            put('faculty_desk',floor,x,248)
        for x in (582,610,636):
            put('faculty_desk',floor,x,322,180)
        for x in (246,277):
            for y in (316,371,425):
                put('project_table',floor,x,y,90)
        for x in (514,539,569,598):
            put('collaboration_bench',floor,x,363)
        put('lounge_pair',floor,636,363,90)
        for x,y,angle in ((449,350,90),(686,359,90),(864,432,0),(775,491,90)):
            put('seminar_table',floor,x,y,angle)
        for x in (433,512,595,680):
            for y in (427,481):
                put('project_table',floor,x,y,90)
        for x in (410,463,498,558,584,640,666,729):
            for y in (452,513):
                put('research_bench',floor,x,y,90 if x in (410,498,584,666) else -90)
        for y in (311,354):
            put('research_bench',floor,800,y,-90)
        for x,y,angle in ((226,479,-31),(263,481,-31),(277,526,-31),
                          (232,557,38),(263,575,38)):
            put('teaching_bench' if floor==2 else 'research_bench',floor,x,y,angle)
    # Ford office and research level.
    for x in (245,290,346,402,458):
        put('seminar_table',4,x,251,90 if x==245 else 0)
    for x in (511,544,577,610,643,676,709,750,782,808):
        put('faculty_desk',4,x,249)
    for x in (249,284):
        for y in (337,371,407,446):
            put('faculty_desk',4,x,y,90)
    for x in (755,779,805):
        for y in (303,342):
            put('faculty_desk',4,x,y)
    for x,y in ((247,308),(237,520),(262,517),(873,424),(900,424),(787,438)):
        put('lounge_pair',4,x,y)
    for x in (430,482,526,597,633,676,720):
        put('research_bench',4,x,515,90)
    for x in (431,460,512,545,596,629,670,721):
        put('research_bench',4,x,426,90)
