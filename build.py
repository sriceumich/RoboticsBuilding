"""Build the FRB engine release. Run with Python, numpy and shapely >= 2.1."""
import argparse
import json
from hashlib import sha256
from geometry import GLB,ROOT,dump,frame
from fabric import assemble,xy,slab,Z

ID='ford_robotics'
TITLE='University of Michigan • Ford Motor Company Robotics Building'
FRAME='glTF metres Y up, +Z front, room polygons XZ, walk targets XYZ in room order'
ENTRY=(*xy(196.5,722),0)
LEVELS=['LOD0.glb','LOD1.glb','LOD2.glb']

def draw(k,path,placements=None):
    gl=GLB()
    placed=k.placements if placements is None else placements
    used={p['module'] for p in placed}
    meshes={name:gl.mesh(name,m.faces) for name,m in k.parts.items() if name in used}
    for i,row in enumerate(placed):
        key=row['module']
        gl.node(f"FRB_{i:04d}_{key}",meshes[key],row['xyz'],row['rz'],module=key,group=row['group'])
    gl.node('Entrance',None,ENTRY)
    gl.save(path)
    return sum(k.parts[p['module']].count for p in placed)

def pieces(k,out):
    lib={}
    for name,m in k.parts.items():
        file='pieces/'+name+'.glb'
        g=GLB()
        g.node(name,g.mesh(name,m.faces))
        g.save(out/file)
        lib[name]=dict(file=file,kind='architecture',finish='realistic',parts=sum(map(len,m.faces.values())),
                       triangles=m.count,hulls=len(m.hulls),sha256=sha256((out/file).read_bytes()).hexdigest())
    return lib
def collision(k,out):
    g=GLB()
    meshes={name:[g.mesh('UCX_'+name+'_%03d'%idx,{'wall_proxy':[h]},True)
                  for idx,h in enumerate(m.hulls)] for name,m in k.parts.items()}
    for idx,p in enumerate(k.placements):
        for j,mi in enumerate(meshes[p['module']]):
            g.node('UCX_%04d_%03d'%(idx,j),mi,p['xyz'],p['rz'],piece=idx,hull=j,module=p['module'])
    g.save(out/'collision.glb')
    return len(g.doc['nodes'])

def routes():
    # Sample public circulation and each upper landing. These are simulation probes.
    names=['entrance_lobby','forum','ground_gallery','level_2_bridge','level_3_bridge','level_4_bridge']
    coords=[(225,707,1),(311,631,1),(390,583,1),(390,587,2),(390,587,3),(390,587,4)]
    for area,x,y,i in [('eigen_cafe',328,717,1),('walk_lab',261,552,1),
                       ('eigen_market',328,728.5,1),('window_counter',437.53,709.92,1),
                       ('robot_garden',158.14,413.28,1),('mars_yard',1007.08,365.58,1),
                       ('east_vestibule',737,551,1),('fly_lab',173.23,611.48,1), ('fly_office',150.53,641.64,1), ('teaching_lab',506,534.9,1),
                       ('team_studio',526,366,1), ('research_hall',593,388,1),
                       ('east_gallery',711,555,2), ('west_instruction',283,592,2),
                       ('collaboration',534,379,3), ('lab_gallery',736,556,3),
                       ('ford_gallery',616,556,4), ('ford_lounge',273,430,4), ('mabel',507,597,1),
                       ('classroom_1060',590,534.9,1),('neurobionics',468.31,417.03,1),
                       ('electronics',504,366,1),('digital_fabrication',750,365,1),
                       ('robotics_studio',303,555,2),('arm_lab',444,410,2),
                       ('field_robotics',611,410,2),('zoetic',695,410,3),
                       ('roahm',836,412,3),('mechanical_lab',427,532,4)]:
        names.append(area)
        coords.append((x,y,i))
    def point(x,y,i):return frame([*xy(x,y),Z[i-1]])
    walk=dict(start=point(206,714,1),targets=[point(*p) for p in coords],target_rooms=names)
    rooms=[]
    for name,(x,y,i) in zip(names,coords):
        pol=[xy(x+dx,y+dy) for dx,dy in [(-9,-9),(9,-9),(9,9),(-9,9)]]
        rooms.append(dict(id=name,storey=i-1,floor_y=Z[i-1],polygon=[[a,-b] for a,b in pol],holes=[]))
    return dict(rooms=rooms,walk=walk)

def release(out):
    out.mkdir(exist_ok=True,parents=True)
    k=assemble(0)
    print('Built',len(k.placements),'instances of',len(k.parts),'pieces',flush=True)
    lib=pieces(k,out)
    modules=dict(frame='Z up, metres, -Y front, Rz in degrees',library=lib,entrance=frame(ENTRY),placements=k.placements)
    dump(out/'modules.json',modules)
    tris=[]
    for i,file in enumerate(LEVELS):
        scene=k if not i else assemble(i)
        assert scene.placements==k.placements,'inconsistent LOD assembly'
        tris.append(draw(scene,out/file))
    print('LOD triangles',tris,flush=True)
    assert tris[0]>tris[1]>tris[2]
    n=collision(k,out)
    # The same meshes and collision library serve both layouts.
    from flight_room import roof_placements
    from rebuild import visual,collision as proxies
    variant=out/'variants'
    variant.mkdir(exist_ok=True)
    alt=dict(modules,placements=roof_placements(k.placements))
    dump(variant/'roof_height.json',alt)
    from room_layouts import schedule
    (out/'rooms').mkdir(exist_ok=True)
    config=schedule(k,alt['placements'])
    dump(out/'rooms/layouts.json',config)
    import doors
    dump(out/'doors/doors.json',doors.schedule(k,alt['placements']))
    import lab_partition
    dump(out/'doors/partition.json',lab_partition.schedule(k,alt['placements']))
    print('Rooms',len(k.rooms),'movable',sum(len(r['items']) for r in k.rooms))
    payload,stats=visual(alt,alt['placements'],out)
    (variant/'roof_height.glb').write_bytes(payload)
    payload,nh=proxies(alt,alt['placements'],out)
    (variant/'roof_height_collision.glb').write_bytes(payload)
    print('Roof option',stats,'hulls',nh,flush=True)
    paths=[row['file'] for row in lib.values()]
    nav=routes()
    check=dict(id=ID,finish='realistic',glb=LEVELS[0],lod1=LEVELS[1],lod2=LEVELS[2],
               collision='collision.glb',placement='placement.json',modules_file='modules.json',
               modules=paths,doors=[],fx=[],**nav)
    dump(out/'engine_check.json',dict(version=1,frame=FRAME,plans=[check]))
    bounds=k.bounds()
    def loop(r):return [[round(x,5),round(-y,5)] for x,y in list(r.coords)[:-1]]
    floors=[]
    for i,z in enumerate(Z[:-1],1):
        s=slab(i)
        floors.append(dict(id='L'+str(i),floor_y=z,polygon=loop(s.exterior),holes=[loop(h) for h in s.interiors],area_m2=round(s.area,3)))
    dump(out/'placement.json',dict(id=ID,name=TITLE,storeys=4,frame=FRAME,entrance=frame(ENTRY),
         bounds_z_up=bounds,lods=LEVELS,triangles=tris,levels=floors,walk_probes=nav['walk'],collision_hulls=n,
         modules='modules.json',collision='collision.glb',walk_regions=nav['rooms']))
    desc=dict(id=ID,title=TITLE,name=TITLE,folder='.',modules='modules.json',finish='realistic',lods=LEVELS,
              placements=len(k.placements),unique_assets=len(lib),triangles=tris,storeys=4,size_m=bounds['size'],
              navigation='placement.json',collision='collision.glb')
    for filename in ('catalogue.json','realistic_catalogue.json'):
        dump(out/filename,dict(version=1,plans=[desc],library=lib,units='metres'))
    item=dict(asset_id='KIT_UM_FORD_ROBOTICS',plan_id=ID,category='buildings/education/robotics',
              family='university',style='modern_campus',building_type='research_building',region='michigan',
              roles=['research','teaching'],tags=['interior','kit_assembled','realistic','robotics'],ok=True,
              display_name=TITLE,front='street',path='.',files=dict(glb=LEVELS[0],glb_low=LEVELS[1],glb_lod2=LEVELS[2]),
              bounds=bounds,tris=tris,storeys=4,sockets=['Entrance'],socket_points=dict(Entrance=list(ENTRY)),
              finish='realistic',collision='convex',ucx='collision.glb',placement='placement.json',modules='modules.json')
    dump(out/'meta.json',dict(item,sockets=[dict(name='Entrance',location=list(ENTRY))]))
    dump(out/'library_entries.json',dict(version=1,assets=[item]))
    print('Hull count',n,'total floor area',sum(r['area_m2'] for r in floors),flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out',type=type(ROOT),default=ROOT)
    release(ap.parse_args().out.resolve())
