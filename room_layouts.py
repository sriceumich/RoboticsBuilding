"""Room inventory and reversible arrangements, in the registered AC-01 grid.
Movable parts keep their mesh and local collision hulls in all three layouts.
"""
from partitions import xy, Z, PX
import learning
import rehab


def rect(a,b,c,d):
    return [(a,b),(c,b),(c,d),(a,d)]


class Room:
    def __init__(self,k,number,title,polygon,safe,names=('Projects','Review','Open floor'),metric=False):
        self.k=k
        number=str(number)
        self.group='L'+number[0]+'/rooms/'+number+'/'
        self.z=Z[int(number[0])-1]
        self.point=(lambda x,y:(x,y)) if metric else xy
        self.data=dict(id=number,title=title,level=int(number[0]),floor=self.z,
            polygon=[list(map(lambda a:round(a,7),self.point(*p))) for p in polygon],
            safe=self.pose(*safe)[:3],items=[],layouts=[dict(name=n,poses=[]) for n in names])
        k.rooms.append(self.data)

    def pose(self,x,y,a=0):
        return [round(float(v),7) for v in (*self.point(x,y),self.z,a)]

    def fixed(self,name,x,y,a=0):
        self.k.place(name,(*self.point(x,y),self.z),a,self.group+'fixed')

    def move(self,name,*poses,index=None):
        assert len(poses)==3
        if index is None:
            index=len(self.k.placements)
            p=self.pose(*poses[0])
            self.k.place(name,p[:3],p[3],self.group+'movable')
        self.data['items'].append(dict(module=name,index=index))
        for variant,pos in zip(self.data['layouts'],poses):
            variant['poses'].append(self.pose(*pos))


def classrooms(k):
    for number,nx,ny,x0,x1,y0 in [(1050,5,7,486,569,399),(1060,8,8,569,760,406)]:
        center=(x0+x1)/2
        r=Room(k,number,'Classroom',rect(x0,y0,x1,542),(506 if nx==5 else 590,534.9),
               ('Lecture','Team pods','Two studios'))
        r.data['seats']=2*nx*ny
        r.fixed('lecture_compact' if nx==5 else 'lecture_wall',center,y0+1.8)
        for j in range(ny):
            for i in range(nx):
                a=i-(nx-1)/2
                # 1.34 x 1.10 m desk and chair pairs. Move complete sets,
                # including each chair's collision, without respawning them.
                sx=13.2 if nx==5 else 19.
                dx=a*sx+(0 if nx==5 else (-5 if i<4 else 5))
                y=426+j*(15.6 if nx==5 else 13.45)
                row=(center+dx,y,0)
                x=center+a*(13.6 if nx==5 else 17)+(0 if nx==5 else (-8 if i<4 else 8))
                pods=(x,428+(j//2)*(30 if nx==5 else 27.4)+10.98*(j%2),180 if j%2==0 and j+1<ny else 0)
                if nx==5:
                    studios=(center+a*14.1,427+j*14.9,90 if i<2 else -90)
                else:
                    studios=(center+a*19+(9 if i>=4 else -9),428+j*13.5,90 if i%4<2 else -90)
                r.move('class_pair',row,pods,studios)


def instruction(k):
    # The oblique partition on AC-02 has a doorway near its west end.
    # Worktables in 2010 use a local frame parallel to that partition.
    from math import radians,cos,sin
    c,s=cos(radians(27.71)),sin(radians(27.71))
    def west(x,y,a):
        return (179+c*x-s*y,502+s*x+c*y,a-27.71)
    for n in (2010,2020):
        if n==2010:
            poly=[(179,502),(318,575),(318,578),(229,648),(157,542)]
            safe=(283,592)
        else:
            poly=[(201,458),(295,458),(295,542),(318,542),(318,575),(179,502)]
            safe=(303,555)
        r=Room(k,n,('Undergraduate studio' if n==2010 else 'ROB 550 teaching lab'),
               poly,safe,('Instruction','Partners','Lab practical'))
        r.data['seats']=32
        if n==2010:
            for j in range(4):
                for i in range(4):
                    x=59+13.5*i
                    r.move('lab_pair',west(x,11+13*j,0),
                           west(x+(i//2)*5-3,10+(j//2)*27+11*(j%2),180 if j%2==0 else 0),
                           west(56+i*15,9+j*13,90 if i<2 else -90))
        else:
            # Shorter rows where the envelope converges.
            for j,(left,count) in enumerate(((211,6),(213,6),(239,4))):
                for i in range(count):
                    r.move('lab_pair',(left+i*13.35,467+j*14,0),
                           (left+i*13.4,467+j*12.1,180 if j==0 else 0),
                           (left+i*13.65,467+j*14,90 if i<count/2 else -90))
            r.fixed('teaching_bench',281,519,-90)


def first_floor(k):
    # Preserve the original Fly Lab and Walk Lab kit groups and robot poses.
    import flight_room as f
    def existing(name,n=0):
        return [i for i,p in enumerate(k.placements) if p['module']==name][n]
    def local(a,b,yaw=0):
        x,y,z=f.local(a,b)
        return (x,y,yaw+f.ANGLE)
    r=Room(k,1010,'Fly Lab',[local(x,y)[:2] for x,y in ((0,-3.6),(5.32,-3.6),(5.32,6.84),(0,5.91))],
           local(2,.02)[:2],('Flight demo','Staging','Clear centre'),True)
    r.move('fly_demonstrator',local(2.66,2.77,-16),local(1.19,4.01,90),local(4.43,4.26,0),
           index=existing('fly_demonstrator'))
    i=next(i for i,p in enumerate(k.placements) if p['group']=='L1/fly_lab' and p['module']=='walk_tool_cart')
    r.move('walk_tool_cart',local(4.69,3.16,-90),local(1.,2.06,90),local(4.68,2.43,-90),index=i)
    r=Room(k,1020,'McNeil Walk Lab / ROAHM',[(210,433),(316,433),(316,578),(236,639),(158,542)],
           (261,552),('Gait study','Team review','Open lane'))
    r.move('walk_marker_board',(218,514,9),(251,571,180),(296,554,-90),index=existing('walk_marker_board'))
    r.move('walk_tool_cart',(205,477,64),(236,565,20),(290,570,0),index=existing('walk_tool_cart'))
    r.move('walk_tool_cart',(277,448,0),(272,568,0),(275,566,0),index=existing('walk_tool_cart',1))
    rehab.build(k)
    r=Room(k,1140,'Neurobionics / rehabilitation',[xy(*p) for p in rect(399,399,486,542)],
           (25.55,13.65),('Gait analysis','Treadmill','Platform'),True)
    r.move('rehab_signal_cart',(25.5,8.5,90),(25.5,5.4,90),(25.5,11.5,90),index=existing('rehab_signal_cart'))
    r.move('rehab_fitting_cart',(19.35,2.05,0),(19.35,7.42,-90),(19.35,11.6,-90),index=existing('rehab_fitting_cart'))
    r=Room(k,1141,'Electronics lab',rect(430,315,515,376),(504,366))
    for x,name in ((444,'maker_hood'),(467,'maker_electronics'),(490,'maker_electronics')):
        r.fixed(name,x,323)
    r.move('lab_pair',(444,348,90),(445,342,0),(441,354,90))
    r.move('lab_pair',(461,348,90),(445,354,0),(457,368,180))
    r.move('lab_pair',(478,348,90),(463,342,0),(474,368,180))
    r.move('walk_tool_cart',(487,365),(482,350,90),(506,342,90))
    r=Room(k,1150,'Student team space',[(515,315),(625,315),(625,232),(681,232),(681,376),(515,376)],(526,366))
    r.fixed('maker_electronics',531,323)
    r.fixed('maker_electronics',672,274,-90)
    r.fixed('research_bench',672,298,-90)
    for i in range(4):
        for j in range(2):
            r.move('project_table',(555+i*28,329+j*33),(554+i*25,333+j*23),
                   (551+i*29,328+j*36,90))
    r.move('research_rover',(650,276,-15),(652,312,45),(664,345,90))
    r.move('walk_marker_board',(661,344,90),(666,349,90),(647,251))
    r=Room(k,'1180A','Machine shop',[(681,232),(822,232),(822,319),(706,319),(706,293),(681,293)],(699,246))
    for x in (727,759,791):r.fixed('maker_mill',x,243)
    for y in (268,293):r.fixed('research_bench',814,y,-90)
    for i in range(3):
        r.move('maker_electronics',(722+i*31,275,90),(727+i*27,268),(720+i*33,305,180))
    r.move('walk_tool_cart',(694,279),(770,288),(705,271))
    r=Room(k,1180,'Digital fabrication',rect(739,319,822,376),(750,365))
    for x in (770,794):r.fixed('maker_printers',x,327)
    r.fixed('maker_mill',813,353,-90)
    r.move('research_bench',(771,346,90),(773,368,180),(761,350,90))
    r.move('walk_tool_cart',(790,361),(790,350,90),(799,366))
    r=Room(k,1230,'Bay 1 / water tank',rect(399,232,456,315),(410,301),('Monitoring','Field prep','Open access'))
    r.move('walk_tool_cart',(412,241),(446,241),(430,240))
    r.move('vision_rig',(437,241,180),(423,306),(407,248,90))
    r=Room(k,1250,'Vehicle garage',rect(456,232,625,315),(526,305),('Vehicle studies','Demo','Open bay'))
    for x in (478,506,583,609):r.fixed('research_bench',x,241)
    for i,name in enumerate(('research_rover','vision_rig','walk_tool_cart','field_submersible')):
        r.move(name,(487+i*35,275,15*i),(537+i*21,267,90),(488+i*39,256,0))


def main_bays(k):
    # Audio tour stops follow the glazed research gallery. A tour stop
    # identifies an activity. See the register for room-number confidence.
    for level,programs in [
        (2,[('ARM / manipulation', 'manipulation_cell','walk_mobile_arm'),
            ('MMint and perception','vision_rig','walk_mobile_arm'),
            ('Field robotics','field_submersible','research_rover'),
            ('Safe autonomy','research_rover','vision_rig')]),
        (3,[('Robotic manufacturing','maker_mill','manipulation_cell'),
            ('Automation and assembly','manipulation_cell','maker_printers'),
            ('Computer vision','vision_rig','walk_marker_board'),
            ('Zoetic Robotics','maker_softbot','vision_rig')])]:
        for j,(title,main,second) in enumerate(programs):
            a,b=(399,457,569,653,739)[j:j+2]
            door=(444,527,611,695)[j]
            r=Room(k,level*1000+140+10*j,title,rect(a,399,b,542),(door,410),
                   ('Research','Bench demo','Clear lane'))
            for y in (434,468,503):
                r.fixed('research_bench',b-6,y,-90)
            for y in (433,498):
                r.fixed(('maker_printers' if y==433 else 'maker_hood') if level==3 and j==3 else ('maker_electronics' if j==0 else 'research_bench'),a+6,y,90)
            if b-a>60:
                r.fixed('faculty_desk',a+7,465,90)
                r.fixed('faculty_desk',a+24,411,0)
                r.move('project_table',(a+29,443,90),(a+29,518),(a+29,469,90))
                r.move('walk_tool_cart',(b-23,424),(a+22,440,90),(b-21,518,90))
            x=(a+b)/2
            r.move(main,(x,471),(x,441,180),(a+19,437,90))
            r.move(second,(x,497,0),(x,468,180),(a+19,496,90))
            r.move('walk_marker_board',(x,521,180),(x,422),(b-17,472,-90))


def smaller_bays(k):
    for n,title,robot in [(2100,'Research studio','vision_rig'),(3100,'Multi-robot systems','fly_demonstrator')]:
        r=Room(k,n,title,[(221,400),(295,400),(295,458),(202,458)],(284,433))
        for x in (237,264):r.fixed('research_bench',x,407)
        r.move('project_table',(238,434),(249,439),(229,444))
        r.move(robot,(266,431),(226,424),(263,447,90))
        r.move('walk_tool_cart',(270,449),(272,422),(281,410,90))
    # AC-03 labels the two parts of an open studio separately.
    r=Room(k,3020,'Aerial systems',[(201,458),(295,458),(295,542),(318,542),(318,575),(179,502)],(305,554))
    for x in (217,246,273):r.fixed('research_bench',x,465)
    r.move('project_table',(227,491),(236,501),(209,488))
    r.move('fly_demonstrator',(257,495),(213,493),(273,485))
    r.move('vision_rig',(280,512,90),(257,486),(286,512,90))
    r.move('walk_tool_cart',(260,522),(276,519),(229,483))
    r=Room(k,3010,'Robot teams',[(179,502),(318,575),(318,578),(229,648),(157,542)],(276,590))
    r.fixed('research_bench',239,618,51)
    r.move('project_table',(232,566,-28),(246,565,-28),(246,581,51))
    for i in range(3):
        r.move('research_rover',(196+24*i,532+9*i,25),(202+26*i,542+22*i,52),(191+15*i,546+19*i,52))
    r.move('fly_demonstrator',(245,600),(219,573),(271,564,-28))
    for n,y0,y1,name in ((2284,295,374,'Research and prototyping'),(3284,295,348,'Sensors'),
                         (3290,348,401,'Robotics research')):
        r=Room(k,n,name,rect(759,y0,822,y1),(770,387 if n==3290 else 321))
        r.fixed('research_bench',815,y0+15,-90)
        r.fixed('maker_electronics',779,y0+7)
        if n==2284:r.fixed('maker_printers',809,362,180)
        r.move('lab_pair',(789,y0+28,90),(784,y0+24),(803,y0+41,180))
        r.move('vision_rig',(807,y0+36),(796,y0+25,90),(784,y0+33,90))
        r.move('walk_tool_cart',(795,y0+43),(799,y0+42),(805,y0+24))
    r=Room(k,3300,'ROAHM Lab',[(825,401),(986,401),(911,477),(825,550)],(836,412),
           ('Mobile manipulation','Vehicle studies','Open course'))
    for x in (861,886,911,936):
        r.fixed('research_bench' if x<910 else 'maker_electronics',x,407)
    for y in (444,472,500):
        r.fixed('faculty_desk',833,y,90)
    r.move('manipulation_cell',(862,432),(850,447,90),(863,420))
    r.move('walk_mobile_arm',(863,445,20),(863,456,40),(850,440,90))
    r.move('walk_yellow',(872,462,23),(849,480),(844,498,90))
    r.move('research_rover',(898,438,42),(878,431,0),(928,423,90))
    r.move('vision_rig',(912,452,45),(896,448,45),(900,420))
    r.move('walk_marker_board',(851,491,180),(922,436,45),(845,470,90))
    r.move('walk_tool_cart',(885,428),(914,429),(900,462,45))


def ford(k):
    r=Room(k,4150,'Mechanical lab',[(399,399),(486,399),(486,336),(568,336),(568,399),
           (569,399),(569,542),(399,542)],(427,532),('Engineering','Collaboration','Open bay'))
    for x in (433,461,502,532):r.fixed('research_bench',x,517,90)
    for x in (508,541):r.fixed('maker_mill',x,352)
    for i in range(4):
        r.move('project_table',(424+38*i,432),(426+29*i,465),(421+37*i,417))
    r.move('manipulation_cell',(522,466),(538,423),(414,463,90))
    r.move('research_rover',(466,465),(504,390),(555,446))
    r.move('vision_rig',(501,389),(535,388),(506,365))
    r=Room(k,4160,'Lab 2',rect(569,399,653,542),(641,409))
    for x in (584,615):r.fixed('research_bench',x,410)
    r.fixed('research_bench',646,457,-90)
    r.move('project_table',(594,438),(611,428),(586,463))
    r.move('vision_rig',(623,458),(588,459),(630,431))
    r.move('lab_pair',(618,516),(586,504),(639,515,-90))
    r=Room(k,'4170A','Optics lab',rect(653,399,689,454),(679,413),('Imaging','Alignment','Storage'))
    r.fixed('research_bench',660,420,90)
    r.move('vision_rig',(674,435),(667,445),(678,445))
    r=Room(k,4170,'Lab 3',[(689,399),(739,399),(739,542),(653,542),(653,454),(689,454)],(727,437))
    r.fixed('research_bench',714,409)
    for x in (669,695,721):r.fixed('research_bench',x,518,90)
    r.move('project_table',(683,476),(717,469),(667,477))
    r.move('research_rover',(715,479),(701,431),(726,496))
    r.move('walk_tool_cart',(700,441),(671,473),(726,454))


def build(k):
    import maker
    k.rooms=[]
    maker.build(k)
    learning.build(k)
    classrooms(k)
    instruction(k)
    first_floor(k)
    main_bays(k)
    smaller_bays(k)
    ford(k)
    services(k)
    k.rooms.sort(key=lambda r:r['id'])


def schedule(k,roof):
    """Resolve counterpart indices by identity, including after the roof's omissions."""
    by_id={id(p):i for i,p in enumerate(roof)}
    for r in k.rooms:
        for item,pose in zip(r['items'],r['layouts'][0]['poses'],strict=True):
            base=k.placements[item['index']]
            assert base['module']==item['module'] and pose==[*base['xyz'],base['rz']], (r['id'],base,pose)
            item['roof_index']=by_id[id(base)]
    return dict(version=1,rooms=k.rooms)


def services(k):
    learning.overhead(k.part('ceiling_teaching'),4.94)
    learning.overhead(k.part('ceiling_studio'),4.18)
    learning.displays(k.part('teaching_displays'))
    for level,room,xs,ys in [
        (1,1050,[505,528,551],[426,470,514]),
        (1,1060,[588,618,648,678,708,738],[433,474,515]),
        (1,1141,[451,480,504],[346]),(1,1180,[756,784,806],[347]),
        (1,1150,[534,564,594,624,654],[346]),
        (2,2020,[222,252,278],[483]),
        (2,2010,[224,252],[555]),
        (3,3300,[850,882,914],[433]),
        (3,3300,[850],[478])]:
        for x in xs:
            for y in ys:
                k.place('ceiling_teaching' if level==1 else 'ceiling_studio',
                        (*xy(x,y),Z[level-1]),group=f'L{level}/rooms/{room}/ceiling')
    for level in (2,3):
        for j,x in enumerate([428,487,538,610,697]):
            for y in (429,471,513):
                room=level*1000+140+10*max(0,j-1)
                k.place('ceiling_studio',(*xy(x,y),Z[level-1]),group=f'L{level}/rooms/{room}/ceiling')
    for x,y,a,n in [(757.3,456,-90,1060),(571.7,468,90,1060),(566.3,465,-90,1050)]:
        k.place('teaching_displays',(*xy(x,y),0),a,f'L1/rooms/{n}/fixed')
