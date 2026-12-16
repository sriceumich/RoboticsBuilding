"""Ford Robotics Building partition schedule.

Traced from the composite plans AC-01 through AC-04. Coordinates use the
1250-wide AC-01 drawing frame with grid 1 at 234.4. Grid spacing is 30 ft.
Runs express finished centre lines with simplified wall build-ups. Portal
locations are measured along each run. Heights, finishes and glazing divisions
are estimates. Doors have a clear opening for traversal.
"""
from math import atan2, ceil, degrees, hypot

PX = .10923
Z = (0., 5.18, 9.6, 14.02, 18.44)
SLAB = .24
SINGLE, PAIR = 10.2, 18.4


def xy(x, y):
    return ((x - 234.4) * PX, (542 - y) * PX)


def frame(kit, level, position, yaw, width, glass=False):
    """Independent door set. The lintel stays solid at all levels of detail."""
    h = round(Z[level] - Z[level-1] - SLAB, 3)
    name = f'portal_{round(width*1000)}_{round(h*1000)}'
    if glass: name += '_transom'
    if name not in kit.parts:
        m = kit.part(name)
        clear = 2.22
        top = (3.08 if level == 1 else 2.8) if glass else clear
        m.box('wall', (0, 0, (h+top)/2), (width, .146, h-top))
        if glass:
            m.box('glass_clear',(0,0,(clear+top)/2),(width,.022,top-clear))
            m.box('aluminium',(0,0,top-.024),(width,.12,.048),solid=False)
            for s in (-1,1):
                m.box('aluminium',(s*(width-.054)/2,0,(clear+top)/2),
                      (.054,.135,top-clear),solid=False)
            if width>1.8:
                m.box('aluminium',(0,0,(clear+top)/2),(.044,.11,top-clear),solid=False)
        for side in (-1, 1):
            x = side * (width/2 - .0275)
            m.box('aluminium', (x, 0, clear/2), (.055, .179, clear))
            if m.lod == 0:
                m.box('dark', (x-side*.031, .012, clear/2), (.009, .022, clear), solid=False)
        m.box('aluminium', (0, 0, clear-.028), (width-.109, .18, .056), solid=False)
        if m.lod < 2:
            # The header plaque and projecting casings are separate from the opening.
            for side in (-1, 1):
                m.box('trim', (side*(width/2+.016), 0, clear/2),
                      (.036, .176, clear), solid=False)
            if m.lod == 0 and not glass:
                m.box('blue', (0, -.085, 2.36), (.174, .036, .15), solid=False)
                m.box('maize', (-.062, -.105, 2.36), (.018, .009, .121), solid=False)
                for j in range(2):
                    m.box('white', (.02, -.105, 2.385-j*.034),
                          (.074-j*.017, .01, .009), solid=False)
    kit.place(name, position, yaw=yaw, group=f'L{level}/portals')


class Wing:
    """An editable subassembly. Place shared assemblies using the same name."""
    def __init__(self, kit, level, label, x, y):
        self.kit = kit
        self.level = level
        self.dot_band = label == 'fly_lab_ground'
        self.h = round(Z[level]-Z[level-1]-SLAB, 3)
        self.ox, self.oy = xy(x, y)
        self.z = Z[level-1]
        name = 'partitions_' + label
        self.module = kit.part(name) if name not in kit.parts else None
        kit.place(name, (self.ox, self.oy, self.z), yaw=0, group=f'L{level}/partitions')

    def hwall(self, y, x1, x2, *doors, glass=False):
        assert x2 > x1
        self.run((x1, y), (x2, y), *[(x-x1, w) for x,w in portals(doors)], glass=glass)

    def vwall(self, x, y1, y2, *doors, glass=False):
        assert y2 > y1
        self.run((x, y1), (x, y2), *[(y-y1, w) for y,w in portals(doors)], glass=glass)

    def run(self, p, q, *doors, glass=False):
        x, y = xy(*p)
        u, v = xy(*q)
        length = hypot(u-x, v-y)
        dx, dy = (u-x)/length, (v-y)/length
        yaw = degrees(atan2(dy, dx))

        def point(d):
            return x+dx*d, y+dy*d

        def panel(d, width):
            if width < .001 or self.module is None:
                return
            a, b = point(d + width/2)
            self.panel(a-self.ox, b-self.oy, dx, dy, yaw, width, glass)

        d = 0.
        for center, gap in portals(doors):
            ctr, w = center*PX, gap*PX
            assert d <= ctr-w/2 and ctr+w/2 <= length, (p,q,center,gap)
            panel(d, ctr-w/2-d)
            frame(self.kit, self.level, (*point(ctr), self.z), yaw, w, glass)
            d = ctr+w/2
        panel(d, length-d)

    def panel(self, x, y, dx, dy, yaw, w, glass):
        h = self.h
        m = self.module

        def box(material, at, z, width, depth, height, solid=False):
            m.box(material, (x+dx*at, y+dy*at, z),
                  (width, depth, height), yaw=yaw, solid=solid)

        if not glass or w < .42:
            box('wall', 0, h/2, w, .15, h, True)
            if m.lod == 0 and w > .22:
                box('trim', 0, .054, w-.002, .162, .108)
            return
        # Clear viewing walls with opaque bulkheads and a continuous metal shoe.
        sill = .16
        top = 3.08 if self.level == 1 else 2.80
        box('wall', 0, (h+top)/2, w, .15, h-top, True)
        box('aluminium', 0, sill/2, w, .124, sill, True)
        box('glass_clear', 0, (top+sill)/2, w, .022, top-sill, True)
        if m.lod == 2:
            return
        count = ceil(w/1.60)
        for i in range(count+1):
            at = (w-.042)*(i/count-.5)
            box('aluminium', at, (top+sill)/2, .042, .103, top-sill)
        box('aluminium', 0, top-.024, w, .118, .048)
        if m.lod == 0:
            box('aluminium', 0, 2.22, w, .086, .039)
            box('trim', 0, .16, w, .139, .016)
            if self.dot_band:
                # White circular glass markings visible in the U-M fly lab tour.
                dots = max(2, round(w/.195))
                for j in range(dots):
                    at = w*((j+.5)/dots-.5)
                    a, b = x+dx*at, y+dy*at
                    m.rod('white',(a-.013*dy,b+.013*dx,1.13),
                          (a+.013*dy,b-.013*dx,1.13),.027,n=12,solid=False)
            else:
                for z in (1.04,1.09):
                    box('white', 0, z, w-.01, .025, .009)


def portals(doors):
    return [d if isinstance(d, tuple) else (d, SINGLE) for d in doors]


def center_core(kit, i):
    """Repeated central washrooms, elevator enclosure and adjacent support rooms."""
    w = Wing(kit, i, 'core_ground' if i == 1 else 'core_upper', 316, 399)
    H,V = w.hwall,w.vwall
    H(399, 316, 377)
    H(442, 316, 377)
    H(489, 316, 377)
    H(542, 316, 348)
    V(316, 399, 542, 531)
    V(377, 399, 542, 405.5, 480.5, 496)
    H(414, 360, 377)
    H(472, 360, 377)
    H(513, 348, 377)
    V(348, 489, 542)
    # Short return to the cross corridor. Both sides of the lift remain open.
    H(529, 377, 400, (388.5, PAIR))


def north_offices(kit, i):
    """Office rows on 30 ft structural bays and double-size conference suites."""
    def bay(x, width, hand, y=274.5):
        name = f'north_{round(width*100)}_{hand}'
        w = Wing(kit, i, name, x, y)
        w.vwall(x, 232, y)
        door = x + (6.9 if hand=='left' else width-6.9)
        w.hwall(y, x, x+width, door, glass=True)
    if i == 4:
        for j in range(4):
            bay(262.3+55.8*j, 55.8, 'left' if j%2 else 'right', 272)
        Wing(kit,i,'executive_return',485.5,272).vwall(485.5,232,272)
        return
    if i == 2:
        bay(262,42.1,'left')
        bay(304.1,27.9,'left')
        bay(332,27.9,'right')
        stop = 359.9
    else:
        for j in range(4):
            bay(262.3+27.9*j,27.9,'left' if j%2 else 'right')
        stop = 373.9
    Wing(kit,i,'north_print_room',stop,274.5).vwall(stop,232,274.5)
    bay(400.7,29.,'right')
    for j in range(14):
        # The first row's entry location alternates either side of the party wall.
        bay(429.7+27.9*j,27.9,'left' if j%2 == 0 else 'right')


def lab_core(kit, i):
    """North research support suite, risers, service rooms and connecting hall."""
    w = Wing(kit,i,'north_services' if i==2 else f'north_services_{i}',320,317)
    H,V = w.hwall,w.vwall
    H(319,320,374)
    V(320,319,382)
    V(350,319,382)
    H(382,320,350,(334.5,23.5))
    V(374,319,355)
    V(399,315 if i==1 else 316,376,340,359)
    V(430,315 if i==1 else 316,376)
    if i > 1:
        H(316,399,468)
    H(347,399,430)
    H(376,399,430)
    if i == 1:
        return
    H(334,430,468)
    V(468,316,334)
    H(316,666,739)
    H(336,666,706)
    V(666,316,336)
    V(706,316,376)
    V(739,316,376,340,359)
    H(347,706,739)
    H(376,706,739)
    H(290,229.4,262)
    V(262,274.5 if i < 4 else 272,290,284)
    H(295,320,374,341)
    V(320,295,319)
    V(347,295,319)
    V(374,295,319,307)
    H(314,320,347)
    V(400,295,316)
    H(295,400,468,424,439,461)
    V(431,295,316)
    V(468,295,316)
    H(295,568,706,575,602,629,656)
    for x in (568,597,624,651):
        V(x,295,336)
    H(336,568,651)
    V(706,295,316)
    if i in (2,3):
        # Enclose 2171 and 3171 at the east end of the commons.
        V(666,336,376)
        H(376,666,706,699,glass=True)
        H(295,262,320)
        V(262,290,295)
        V(295,295,400,336,370)
        H(328,295,320,311)
        H(346,229.7,295)
        H(400,220.1,295)
        V(468,334,376)
        H(376,430,468,437,glass=True)
        # AC-02 / AC-03 stair between collaborative spaces 2247 and 3245.
        H(295,468,568,561 if i==2 else 475,glass=True)
        H(334,468,568,*([475,561] if i==2 else [475]),glass=True)
        V(739,295,316)
        H(295,706,739,712,glass=True)
        H(295,759,822)
        V(759,295,401,(321,PAIR),387)
        if i==2:
            H(374,759,822,766,815)
            V(791,374,401)
        else:
            # AC-03 shows two adjoining research labs instead of the
            # second floor's two small support rooms below 2284.
            H(348,759,822,790)
    else:
        # 4288 and 4284 open towards the north office.
        V(759,369,401)
        V(791,369,401)
        H(369,759,822,765.5,815.5,glass=True)
    H(401,759,822)


def ground_service(kit):
    w = Wing(kit,1,'ground_support',290,320)
    H,V = w.hwall,w.vwall
    # Loading, receiving and service areas.
    H(209,214.4,288,236,276)
    V(245,209,261,224)
    V(288,204,261)
    H(204,288,319.5)
    H(261,245,344,311,337)
    V(320,230.7,261)
    V(344,232,261)
    H(284,252,344,281,(305,PAIR),331)
    H(311,252,289)
    V(252,284,311)
    V(289,284,376)
    V(320,284,319)
    V(344,284,319)
    H(376,226,320,237,268)
    H(399,220.3,316,(305,PAIR))
    V(258,376,399,(387.5,PAIR))
    H(433,210,316,(305,PAIR),glass=True)


def ground_labs(kit):
    w = Wing(kit,1,'ground_garages',399,232)
    H,V = w.hwall,w.vwall
    V(399,232,316,(304,PAIR))
    V(456,232,315,303)
    V(625,232,315,243)
    H(315,399,625,444,(526,PAIR))
    V(515,315,376)
    V(681,232,376,(246,PAIR),334)
    H(293,681,706)
    V(706,293,376,306)
    H(319,706,822,(750,PAIR),glass=True)
    V(739,319,376,340,359)
    H(339,681,706)
    H(347,706,739)
    H(376,706,739)
    H(376,430,706,(504,PAIR),(526,PAIR),700,glass=True)
    H(376,739,822,(750,PAIR))
    w = Wing(kit,1,'ground_teaching',399,399)
    H,V = w.hwall,w.vwall
    H(399,399,647,(472,PAIR),(499,PAIR),(613,PAIR),glass=True)
    H(406,647,788,782,glass=True)
    V(647,399,406)
    V(399,399,542,460)
    V(486,399,542)
    V(569,399,542)
    V(760,406,542,531)
    H(542,399,760,(506,21.5),(590,21.5),glass=True)
    H(429,760,788,776)
    V(788,406,453,416)
    H(453,760,822,806)
    V(790,453,521)
    H(521,790,822,(806.5,23.5))
    # The glass frontage of the test hall aligns to the oblique grid.
    w.run((318,542),(318,578),(18,PAIR),glass=True)
    w.run((318,578),(236,641),glass=True)
    w.run((236,641),(231,631),glass=True)
    # Inner service closet along the southwest lobby.
    w.run((216,758),(233,745))
    w.run((233,745),(233,724))
    w.run((233,724),(262,722))
    V(262,722,765.7,749)


def research(kit, i):
    """Middle two levels share the lab grid and the glazed corridor frontage."""
    w = Wing(kit,i,'research_bays',399,399)
    H,V = w.hwall,w.vwall
    H(399,399,739,(444,PAIR),(527,PAIR),(611,PAIR),(695,PAIR),glass=True)
    V(399,399,542)
    V(457,399,542)
    V(569,399,542)
    V(653,399,542)
    V(739,399,542)
    H(542,399,739,427,510,594,677,glass=True)
    V(295,400,458,433)
    H(458,200.9,295)
    w = Wing(kit,i,'student_area' if i==2 else 'student_area_upper',318,578)
    if i == 2:
        w.run((179,502),(318,575),40)
    w.run((318,542),(318,578),13,glass=True)
    w.run((318,578),(229,648),44,glass=True)


def executive_floor(kit):
    w = Wing(kit,4,'upper_suites',399,399)
    H,V = w.hwall,w.vwall
    # Project rooms and the central laboratory suite.
    H(295,486,568,glass=True)
    V(486,295,335)
    H(335,486,568,glass=True)
    V(568,336,399,358)
    V(621,336,399,390)
    H(379,568,621,612,glass=True)
    H(376,666,706,674,690)
    V(682,336,376)
    V(666,336,376)
    H(399,568,739,(641,PAIR),700,glass=True)
    H(399,399,416)
    V(399,399,542)
    V(569,399,542)
    V(653,399,542)
    V(739,399,542,437,535)
    H(542,399,739,427,594,glass=True)
    V(689,399,454,413)
    H(454,653,689)
    V(318,542,578,(558,PAIR))
    w.run((309,448),(316,448))
    w.run((280,530),(309,448),30,55)
    w.run((280,530),(318,542))
    H(491,294,316)
    # Fourth-floor conference rooms around the angled west stair.
    w.run((318,578),(219.06,654.03),103,glass=True)
    w.run((201.09,631.84),(212,620))
    w.run((212,620),(265,550),10,34,67)
    for p,q in [((209,623.2),(226,649.4)),((223,605),(246,635)),((242,581),(268,617)),
                ((265,550),(297,594))]:
        w.run(p,q)
    w.run((158,707),(190,735))
    H(735,190,234,(203,PAIR),glass=True)


def east_core(kit, i):
    w = Wing(kit,i,'east_return' if i in (2,3) else 'east_return_top',759,423)
    H,V = w.hwall,w.vwall
    H(423,759,825,770,glass=True)
    H(453,759,825)
    V(825,423,522)
    V(759,423,522,464,512)
    H(522,759,825,(806.5,23.5))
    V(790,453,522)
    V(825,401,423,(412,PAIR))
    if i == 4:
        H(488,759,790)  # 4320 / 4330
        H(436,825,856,841,glass=True)
        V(856,436,480)


def build(kit):
    for i in range(1,5):
        center_core(kit,i)
        corridor_ceilings(kit,i)
        lab_core(kit,i)
        if i > 1:
            north_offices(kit,i)
            east_core(kit,i)
        if i in (2,3):
            research(kit,i)
    ground_labs(kit)
    ground_service(kit)
    executive_floor(kit)


def corridor_ceilings(k, level):
    """Modular dropped soffits. Each row ends at a partition or changes direction."""
    def bay(label, begin, end, width, repeats, continuous=False):
        start, stop = xy(*begin), xy(*end)
        dx,dy = stop[0]-start[0], stop[1]-start[1]
        length = hypot(dx,dy) / repeats
        depth = width*PX
        yaw = degrees(atan2(dy,dx))
        h = (3.31 if level==1 else 2.94) if continuous else (3.12 if level==1 else 2.86)
        drop = round(Z[level]-Z[level-1]-SLAB-h,3)
        key = 'soffit_' + label + ('_g' if level==1 else '_u')
        if key not in k.parts:
            m = k.part(key)
            def b(mat,x,y,z,w,d,h):
                m.box(mat,(x,y,z),(w,d,h),solid=False)
            # The visible board returns to the slab along each long edge.
            # A shallow reveal distinguishes the acoustic panels at close range.
            b('white',0,0,.039,length,depth,.078)
            for side in (-1,1):
                b('wall',0,side*(depth/2-.042),.078+(drop-.078)/2,
                  length,.084,drop-.078)
            if continuous:
                # Recessed strips on the long edge of the atrium gallery.
                for side in (-1,1):
                    y=side*(depth/2-.37)
                    if m.lod==0:
                        b('aluminium',0,y,-.019,length,.108,.038)
                    b('light',0,y,-.043,length,.077,.015)
            else:
                if m.lod==0:
                    for side in (-1,1):
                        b('trim',0,side*depth*.26,-.003,length,.012,.006)
                    for i in range(5):
                        b('trim',(i-2.5)*length/5,0,-.004,.012,depth,.007)
                if m.lod<2:
                    b('aluminium',0,0,-.015,1.219,.617,.030)
                b('light',0,0,-.033,1.171,.565,.01)
        for j in range(repeats):
            t=(j+.5)/repeats
            k.place(key,(start[0]+t*dx,start[1]+t*dy,Z[level-1]+h),
                    yaw=yaw,group=f'L{level}/ceiling')

    # Surveyed corridor clearances. Ceilings are independent of the slab modules.
    bay('gallery',(400,555),(739,555),25.8,12,True)
    bay('west_link',(388,319),(388,542),20.2,8)
    bay('east_link',(749.5,319),(749.5,521),18.8,7)
    if level < 4:
        bay('teaching',(399,387.5),(739,387.5),21.2,12)
    if level in (2,3):
        bay('office',(263,284.75),(758,284.75),18.8,18)
    elif level == 4:
        bay('executive',(263,283.5),(485,283.5),21.4,8)
