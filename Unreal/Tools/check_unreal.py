"""Open the saved level and cross-check native data against the staged GLB recipe."""
from pathlib import Path
import json
from math import cos, radians, sin

import unreal as ue

data = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_intermediate_dir())) / 'FRB'
stage = json.loads((data / 'stage.json').read_bytes())
root = '/Game/FRB'
editor = (ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
          or ue.StaticMeshEditorSubsystem.get_default_object())

materials = {}
textures = set()
for key,row in stage['materials'].items():
    mat = ue.load_asset(root+'/Materials/M_'+key)
    assert isinstance(mat,ue.Material)
    materials[key] = mat
    if row.get('double_sided'):
        assert mat.get_editor_property('two_sided'), key
    if 'cutoff' in row:
        assert mat.get_editor_property('blend_mode') == ue.BlendMode.BLEND_MASKED, key
        assert abs(mat.get_editor_property('opacity_mask_clip_value')-row['cutoff']) < .001, key
        assert 'color' in row, key
    for kind in ('color','normal','orm'):
        if kind not in row: continue
        path = Path(row[kind]).stem
        tex = ue.load_asset(root+'/Textures/'+path)
        assert isinstance(tex,ue.Texture2D)
        assert tex.get_editor_property('srgb') == (kind == 'color')
        if kind == 'normal':
            assert tex.get_editor_property('flip_green_channel')
        textures.add(path)

meshes = {}
hulls = {}
triangles = {}
for name,rows in stage['modules'].items():
    obj = ue.load_asset(root+'/Meshes/SM_'+name)
    assert isinstance(obj,ue.StaticMesh), name
    meshes[name] = obj
    if name in ('eigen_coffee_station','eigen_window_worktop'):
        # Preserve the authored normals around the bevels on white cabinetry.
        options = editor.get_lod_build_settings(obj,0)
        assert not options.get_editor_property('recompute_normals'), name
    assert obj.get_num_lods() == len(rows), name
    bb = obj.get_bounding_box()
    points = [(x,-y,z) for x,y,z in rows[0]['bounds']]
    for axis,coords in zip('xyz',zip(*points)):
        assert abs(getattr(bb.min,axis)-min(coords)) < .1, (name,bb.min)
        assert abs(getattr(bb.max,axis)-max(coords)) < .1, (name,bb.max)
    hulls[name] = editor.get_convex_collision_count(obj)
    assert hulls[name] == rows[0]['hulls'], (name,hulls[name],rows[0]['hulls'])
    triangles[name] = []
    for lod,row in enumerate(rows):
        tri = obj.get_num_triangles(lod)
        assert tri == row['triangles'], (name, lod, tri, row['triangles'])
        triangles[name].append(tri)
        sections = []
        for i in range(obj.get_num_sections(lod)):
            idx = editor.get_lod_material_slot(obj,lod,i)
            assert idx >= 0
            key = str(obj.static_materials[idx].material_slot_name)
            assert obj.get_material(idx) == materials[key], (name,lod,i,key)
            sections.append(key)
        assert sorted(sections) == sorted(row['materials']), (name,lod,sections,row['materials'])


def trace(world, start, end, detailed):
    # 5.8 gives visibility its own name, while 5.5 numbers the trace channels.
    visibility = (ue.TraceTypeQuery.ECC_VISIBILITY if hasattr(ue.TraceTypeQuery, 'ECC_VISIBILITY')
                  else ue.TraceTypeQuery.TRACE_TYPE_QUERY1)
    return ue.SystemLibrary.line_trace_single(
        world, ue.Vector(*start), ue.Vector(*end), visibility, detailed,
        [], ue.DrawDebugTrace.NONE, True)


def trace_z(world, x, y, z, detailed=False):
    hit = trace(world,(x,y,200),(x,y,z),detailed)
    assert hit, (x,y,z,'No surface')
    return hit.to_tuple()[5].z  # ImpactPoint


def measure_cafe(world, placements, actors):
    # Check the floor and the first half of each sightline. The second
    # half may intersect the display case or seating in the foreground.
    checks = []
    for label,pos,aim,_ in stage['cameras']:
        if label not in ('Eigen Cafe','Cafe store','Eigen market','Window study counter'):
            continue
        x,y,_ = pos
        hull,mesh = trace_z(world,x,y,-100),trace_z(world,x,y,-100,True)
        assert max(abs(hull),abs(mesh)) < .1, (label,hull,mesh)
        halfway = [(a+b)/2 for a,b in zip(pos,aim)]
        for detailed in (False,True):
            hit = trace(world,pos,halfway,detailed)
            assert not hit or not hit.to_tuple()[0], (label,detailed,hit)
        checks.append(dict(camera=label,x=x,y=y,floor=round(hull,2),mesh_floor=round(mesh,2)))
    assert len(checks) == 4

    # The counters face opposite aisles. Local +Y in the plan becomes -Y
    # in Unreal. Read the saved actor transforms to test customer access.
    for module,camera,count in [('eigen_merchandiser','Eigen market',2),
                                ('eigen_coffee_station','Cafe store',1)]:
        eye = actors[camera].get_actor_location()
        facing = []
        for i,p in enumerate(placements):
            if p['module'] != module:
                continue
            fixture = actors[f'FRB_{i:04}_{module}']
            center = fixture.get_actor_location()
            yaw = radians(fixture.get_actor_rotation().yaw)
            distance = (eye.x-center.x)*sin(yaw) - (eye.y-center.y)*cos(yaw)
            assert distance > 0, (module,camera,distance)
            facing.append(round(distance,2))
        assert len(facing) == count, (module,len(facing))
        row = next(t for t in checks if t['camera']==camera)
        row.update(fixtures=module, front_offsets=facing)
    return checks


def measure_exhibits(world, placements):
    rows = {p['module']:p for p in placements}
    case = rows['mabel_vitrine']
    biped = rows['mabel_biped']
    assert case['xyz']==biped['xyz'] and case['rz']==biped['rz']
    x,y,z = case['xyz']
    top = []
    for detailed in (False,True):
        hit = trace(world,(100*x,-100*y,100*z+270),(100*x,-100*y,100*z+200),detailed)
        assert hit, ('MABEL',detailed)
        top.append(round(hit.to_tuple()[5].z-100*z,2))
    assert max(abs(v-219.2) for v in top)<.1, top
    counter = rows['cafe_servery']
    x,y,z = counter['xyz']
    angle = radians(counter['rz'])
    samples = []
    for u,expected in ((82.8,90.4),(228.8,129.55),(372.6,104.2)):
        # Local Y is -206.5 cm. Reflect plan Y after rotation.
        a = x*100+u*cos(angle)+206.5*sin(angle)
        b = -y*100-u*sin(angle)+206.5*cos(angle)
        height = trace_z(world,a,b,-100,True)-100*z
        assert abs(height-expected) < .1, (u,height,expected)
        samples.append(round(height,2))
    # Confirm the staff passage east of the pickup counter is open.
    a = x*100 + 548*cos(angle) + 173*sin(angle)
    b = -y*100 - 548*sin(angle) + 173*cos(angle)
    aisle = [round(trace_z(world,a,b,-100,detailed)-100*z,2) for detailed in (False,True)]
    assert max(abs(h) for h in aisle) < .1, aisle
    return dict(vitrine_hull=top[0], vitrine_mesh=top[1], servery_mesh=samples,
                staff_passage_hull=aisle[0], staff_passage_mesh=aisle[1])


def check_trees(placements):
    trees = {}
    for kind, count, height in [('maple',13,640), ('birch',11,540),
                                ('spruce',4,245), ('spruce_small',3,185)]:
        key = 'Site_'+kind
        group = [p for p in placements if p['module']==key]
        top = meshes[key].get_bounding_box().max.z
        assert len(group)==count and abs(top-height)<.1, (kind,len(group),top)
        if kind in ('maple','birch'):
            assert all(p['xyz'][1]>46 for p in group), kind
        else:
            assert all(p['xyz'][0]<0 for p in group), kind
        trees[kind] = dict(instances=len(group),crown_top_cm=round(top,2))
    return trees


def measure_windows(world, placements, actors):
    # Sample each worktop through its midpoint, clear of the study sets.
    tops, chairs, samples = [], [], []
    for i,p in enumerate(placements):
        name = p['module']
        if name == 'eigen_window_worktop':
            top = actors[f'FRB_{i:04}_{name}']
            loc = top.get_actor_location()
            yaw = radians(top.get_actor_rotation().yaw)
            x,y = loc.x+53.4*sin(yaw), loc.y-53.4*cos(yaw)
            hull,mesh = trace_z(world,x,y,-100),trace_z(world,x,y,-100,True)
            assert max(abs(hull-75.9),abs(mesh-75.9)) < .1, (i,hull,mesh)
            tops.append(loc)
            samples.append(round(hull,2))
        if name == 'eigen_window_chair':
            chairs.append(actors[f'FRB_{i:04}_{name}'])
    assert tops and len(chairs) == 2*len(tops)
    for seat in chairs:
        loc = seat.get_actor_location()
        yaw = radians(seat.get_actor_rotation().yaw)
        # Each seat faces local +Y in Unreal, toward the glazing.
        rim = min(tops,key=lambda t:(loc.x-t.x)**2+(loc.y-t.y)**2)
        assert (loc.x-rim.x)*sin(yaw) + (rim.y-loc.y)*cos(yaw) > 0
    return dict(worktops=len(tops), seats_facing_glass=len(chairs),
                height_range=[min(samples),max(samples)])


def measure_garden(world, placements):
    parts = {p['module']:p for p in placements if p['module'].startswith('garden_')}

    def sample(name, u, v, height, trim=0):
        # Transform from centimetres in the local plan to the map frame.
        item = parts[name]
        angle = radians(item['rz'])
        tx,ty,tz = item['xyz']
        x = 100*tx + u*cos(angle) - v*sin(angle)
        y = -100*ty - u*sin(angle) - v*cos(angle)
        target = 100*tz + height
        hull, mesh = trace_z(world,x,y,-100), trace_z(world,x,y,-100,True)
        assert max(abs(hull-target),abs(mesh-target-trim)) < .1, (name,hull,mesh,target)
        return dict(module=name, x=round(x,2), y=round(y,2),
                    hull=round(hull,2), mesh=round(mesh,2))

    # One probe on the walking surface between each pair of curved nosings.
    steps = [sample(f'garden_tread_{j+1:02}',199.-35.7*j,-9.,16.+13.1*j) for j in range(7)]
    # Stay clear of the score lines and the overlap with the upper treads.
    ramp = [sample('garden_scored_ramp',-250.,-1200.+932.*t,4.7+89.5*t/.75)
            for t in (.08,.34,.68)]
    # The top cap on the crossbar adds seven millimetres of visual trim.
    hurdle = sample('garden_field_hurdle',0.,0.,156.55,.7)
    return dict(treads=steps, ramp=ramp, hurdle=hurdle)


def measure_shaft(world, top_cm):
    # Test simple and complex collision after mesh compilation. The flight volume
    # must be continuous through the upper slabs, with a real floor and ceiling.
    points = [(-750,800),(-650,800),(-750,700),(-650,700)]
    hits = []
    for x,y in points:
        floor, ceiling = trace_z(world,x,y,-100), trace_z(world,x,y,1960)
        assert abs(floor) < .1 and abs(ceiling-top_cm) < .1, (x,y,floor,ceiling,top_cm)
        mesh_floor, mesh_top = trace_z(world,x,y,-100,True), trace_z(world,x,y,1960,True)
        assert abs(mesh_floor-floor) < .1 and abs(mesh_top-ceiling) < .1, (x,y,mesh_floor,mesh_top)
        hits.append(dict(x=x, y=y, floor=round(floor,2), ceiling=round(ceiling,2),
                         mesh_floor=round(mesh_floor,2), mesh_ceiling=round(mesh_top,2)))
    return hits


def check_elevators(world, actors):
    for asset in ('BP_FRBPartition','BP_FRBDoor','BP_FRBRoom','BP_FRBVisitor','BP_FRBVisit','BP_FRBGuide','BP_FRBLift'):
        assert ue.EditorAssetLibrary.load_blueprint_class(root+'/Runtime/'+asset), asset
    bounds = actors['Building navigation']
    assert isinstance(bounds,ue.NavMeshBoundsVolume)
    assert bounds.get_actor_bounds(False)[1].x > 7500.
    results = {}
    for bank,start in [('South',1),('North',2)]:
        controller = actors[bank+' lift']
        origin = controller.get_actor_location()
        zone = actors[bank+' shaft exclusion']
        assert isinstance(zone,ue.NavModifierVolume)
        assert 'NavArea_Null' in zone.get_editor_property('area_class').get_name()
        center,extent = zone.get_actor_bounds(False)
        assert abs(center.x-origin.x) < .1 and center.y+extent.y > origin.y
        assert center.z-extent.z < 0. and center.z+extent.z > 1820.
        car = controller.get_editor_property('Car')
        height = car.get_actor_location().z
        assert abs(height-controller.get_editor_property('Height')) < .01
        assert abs(height-controller.get_editor_property('Destination')) < .01
        moving = [car]
        for side,direction in [('Left',-1),('Right',1)]:
            for leaf,z,amount in [('Cab'+side,height,62.)]+[
                (side+str(i),level,62. if i==start else 0.)
                for i,level in enumerate((0.,518.,960.,1402.),1)]:
                door = controller.get_editor_property(leaf)
                loc = door.get_actor_location()
                assert abs(loc.x-origin.x-direction*amount) < .05, (bank,leaf)
                assert abs(loc.y-origin.y) < .05 and abs(loc.z-z) < .05, (bank,leaf)
                moving.append(door)
        assert len({a.get_actor_label() for a in moving}) == 11
        for part in moving:
            mesh = part.static_mesh_component
            assert mesh.get_editor_property('mobility') == ue.ComponentMobility.MOVABLE
            assert mesh.get_collision_enabled() != ue.CollisionEnabled.NO_COLLISION
        # Test the doorway on both sides of the join. At rest only the
        # landing with a car should leave the passage clear.
        for i,z in enumerate((0.,518.,960.,1402.),1):
            for x in (origin.x-25.,origin.x+25.):
                for detailed in (False,True):
                    hit = trace(world,(x,origin.y+40.,z+115.),(x,origin.y-40.,z+115.),detailed)
                    assert bool(hit and hit.to_tuple()[0]) == (i != start), (bank,i,x,detailed)
        results[bank] = dict(start_floor=start, moving_parts=len(moving),
                             landing_pairs=4, cabin_pairs=1, doorway_checks=16, shaft_nav_area="Null")
    return results


def check_walk_details(world, placements, actors):
    """Check the two stair flights, fixed open doors and removable dressing."""
    static_leaves = blinds = graphics = 0
    for i,p in enumerate(placements):
        folder = p['group'].rsplit('/',1)[-1]
        if folder not in ('blinds','graphics','open_doors'):
            continue
        name = p['module']
        actor = actors[f'FRB_{i:04}_{name}']
        assert actor.static_mesh_component.mobility == ue.ComponentMobility.STATIC
        if folder == 'open_doors':
            assert hulls[name]>0
            static_leaves += 1
        else:
            assert hulls[name]==0
            blinds += int(folder=='blinds')
            graphics += int(folder=='graphics')
    steps = []
    for x,y,expected in stage['commons_treads_cm']:
        heights = []
        for detail in (False,True):
            hit = trace(world,(x,y,expected+33),(x,y,expected-15),detail)
            assert hit and hit.to_tuple()[0], (x,y,expected,detail)
            top = hit.to_tuple()[5].z
            assert abs(top-expected)<.2, (x,y,expected,top,detail)
            heights.append(round(top,2))
        steps.append(heights)
    assert len(steps)==23
    assert max(abs((a[0]-b[0])-442./24.) for a,b in zip(steps,steps[1:]))<.06
    assert static_leaves and blinds and graphics
    return dict(fixed_open=static_leaves,shades=blinds,graphics=graphics,
                stair_tops_cm=steps)


def check_doors(world, path, actors):
    """Exercise both Details actions and trace each leaf across the threshold."""
    index = 'roof_index' if path.endswith('RoofHeight') else 'index'
    schedule = stage['doors']
    report = {}
    claimed = set()
    for pair in schedule['doors']:
        key = pair['id']
        ctrl = actors['Walk Lab - '+key]
        assert str(ctrl.get_folder_path()) == 'FRB/Doors/L'+str(pair['level'])
        read = ctrl.get_editor_property
        assert read('DoorID') == key and key not in report
        for label,value in [('TriggerRadius',100*schedule['open_radius']),
                            ('ReleaseRadius',100*schedule['hold_radius']),
                            ('HoldTime',schedule['hold_seconds']),('TravelRate',1./schedule['travel_seconds'])]:
            assert abs(read(label)-value) < .0001, (key,label)
        x,y,z = pair['center']
        center = ctrl.get_actor_location()
        assert max(abs(center.x-100*x),abs(center.y+100*y),abs(center.z-100*z-90)) < .05
        leaves = []
        for side,leaf in zip(('Left','Right'),pair['leaves']):
            i = leaf[index]
            actor = read(side+'Leaf')
            assert i not in claimed and actor == actors[f"FRB_{i:04}_{leaf['module']}"]
            claimed.add(i)
            component = actor.static_mesh_component
            assert component.mobility == ue.ComponentMobility.MOVABLE
            assert component.get_collision_enabled() == ue.CollisionEnabled.QUERY_AND_PHYSICS
            assert hulls[leaf['module']] > 0
            leaves.append((leaf,actor))
        assert len(leaves)==2
        theta = radians(pair['yaw'])
        nx,ny = -sin(theta),-cos(theta)
        for state in ['closed','open']:
            ctrl.call_method('CloseDoors' if state=='closed' else 'OpenDoors')
            assert read('Progress') == int(state=='open')
            for leaf,actor in leaves:
                hx,hy,hz = leaf['xyz']
                loc = actor.get_actor_location()
                assert max(abs(loc.x-100*hx),abs(loc.y+100*hy),abs(loc.z-100*hz)) < .05
                assert abs((actor.get_actor_rotation().yaw+leaf[state]+180)%360-180) < .001
                px,py = center.x+.43*(loc.x-center.x), center.y+.43*(loc.y-center.y)
                a = px-45*nx,py-45*ny,center.z
                b = px+45*nx,py+45*ny,center.z
                hit = trace(world,a,b,False)
                assert bool(hit and hit.to_tuple()[0]) == (state=='closed'), (key,state,leaf['module'])
        report[key] = dict(leaves=[leaf['module'] for leaf,actor in leaves],
                           hinge_positions_fixed=True,closed_blocks=True,open_clear=True)
    return dict(sha256=stage['door_sha256'],pairs=report,leaves=len(claimed))


def check_lab_equipment(world, path, placements, actors):
    """Measure the gantry span, carriage spacing and fixed guards at the shaft."""
    def instances(name, count):
        matches = [actors[f'FRB_{i:04}_{name}'] for i,p in enumerate(placements) if p['module']==name]
        assert len(matches)==count, (name,len(matches))
        return matches

    runway, = instances('walk_runway',1)
    left,right = sorted((a.get_actor_location() for a in instances('walk_carriage',2)),key=lambda v:v.y)
    hook, = instances('walk_hook',1)
    assert max(abs(getattr(left-hook.get_actor_location(),axis)) for axis in "xyz")<.02
    bounds = runway.static_mesh_component.static_mesh.get_bounding_box()
    span = bounds.max.y - bounds.min.y
    assert abs(span-1000)<.1
    center = runway.get_actor_location()
    assert 0 < right.y-left.y < span and max(abs(c.x-center.x) for c in (left,right))<.02
    assert max(abs(c.y-center.y) for c in (left,right))<span/2
    instances('walk_mocap',1)
    instances('research_tank',1)
    instances('control_soldering',1)
    service = dict(mail_copier=2,receiving_shelf=1,ev_charger=2,smt_bench=1,
                   maker_lathe=1,maker_lasers=1)
    for name,count in service.items():
        instances(name,count)
        assert hulls[name]>0
    expected = [518.,518.,960.,960.]
    if path.endswith('RoofHeight'):
        expected.extend([1402.,1402.])
    guards = []
    for door in instances('fly_gallery_leaf',len(expected)):
        pos = door.get_actor_location()
        yaw = radians(door.get_actor_rotation().yaw)
        a = pos.x-40*sin(yaw), pos.y+40*cos(yaw), pos.z+120
        b = pos.x+40*sin(yaw), pos.y-40*cos(yaw), pos.z+120
        hit = trace(world,a,b,False)
        assert hit and hit.to_tuple()[0], door.get_actor_label()
        guards.append(round(pos.z,1))
    assert sorted(guards)==expected
    return dict(runway_cm=round(span,2),carriages=2,separation_cm=round(right.y-left.y,2),
                parked_hook_aligned=True,closed_gallery_guards_cm=sorted(guards),
                service_equipment=service,
                tank_triangles=triangles['research_tank'],workshop_triangles=triangles['control_soldering'])


def check_course(world, placements, actors):
    """Check the modular road surface and wheel contact across both lane markings."""
    name = 'fly_driving_course'
    matches = [(i,p) for i,p in enumerate(placements) if p['module']==name]
    assert len(matches)==1
    i,p = matches[0]
    assert p['group']=='L1/fly_lab'
    actor = actors[f'FRB_{i:04}_{name}']
    comp = actor.static_mesh_component
    assert comp.get_collision_enabled()==ue.CollisionEnabled.NO_COLLISION and not hulls[name]
    bb = comp.static_mesh.get_bounding_box()
    span = bb.max-bb.min
    assert abs(span.x-480.)<.1 and abs(span.y-280.)<.1, span
    assert 0.<span.z<1. and len(triangles[name])==3
    required = {'white','maize','green','black'}
    for lod in stage['modules'][name]:
        assert required.issubset(lod['materials']), lod['materials']
    # Probe the slab through the crossings, curves, median and side margins.
    origin = actor.get_actor_location()
    yaw = radians(actor.get_actor_rotation().yaw)
    heights = []
    for u in (-224.,-59.5,0.,59.5,224.):
        for v in (-109.,-92.5,0.,92.5,109.):
            x = origin.x + u*cos(yaw)-v*sin(yaw)
            y = origin.y + u*sin(yaw)+v*cos(yaw)
            for detailed in (False,True):
                hit = trace(world,(x,y,4.),(x,y,-4.),detailed)
                assert hit and hit.to_tuple()[0], (u,v,detailed)
                z = hit.to_tuple()[5].z
                assert abs(z)<.1, (u,v,detailed,z)
                heights.append(z)
    return dict(module=name,placement=i,dimensions_cm=[round(span.x,2),round(span.y,2)],
                triangles_by_lod=triangles[name],nonblocking=True,slab_probes=len(heights),
                max_floor_error_cm=round(max(map(abs,heights)),3))


def check_partition(world, path, actors):
    """Verify both editor actions and the clear opening across all four panels."""
    i_key = 'roof_index' if path.endswith('RoofHeight') else 'index'
    spec = stage['partition']
    ctrl = actors['Glass wall - 1020 and 1010']
    read = ctrl.get_editor_property
    assert read('Count')==len(spec['panels'])==4
    assert abs(read('TravelRate')*spec['travel_seconds']-1)<.00001
    assert abs(read('Radius')-100*spec['radius'])<.001
    assert str(ctrl.get_folder_path())=='FRB/Doors/L1'
    assert abs((read('Orientation').yaw+spec['yaw']+180)%360-180)<.001
    origin = ctrl.get_actor_location()
    x,y,z = spec['center']
    assert max(abs(origin.x-100*x),abs(origin.y+100*y),abs(origin.z-100*z-90)) < .05
    nx,ny = sin(radians(spec['yaw'])),cos(radians(spec['yaw']))
    panes = list(read('Panels'))
    assert len(panes)==4
    for state in ('open','closed'):
        ctrl.call_method('OpenPartition' if state=='open' else 'ClosePartition')
        assert read('Progress') == int(state=='open')
        for panel,actor in zip(spec['panels'],panes):
            assert actor == actors[f"FRB_{panel[i_key]:04}_{panel['module']}"]
            comp = actor.static_mesh_component
            assert comp.mobility==ue.ComponentMobility.MOVABLE
            assert comp.get_collision_enabled()==ue.CollisionEnabled.QUERY_AND_PHYSICS
            assert hulls[panel['module']]>0
            x,y,z = panel[state]
            loc = actor.get_actor_location()
            assert max(abs(loc.x-100*x),abs(loc.y+100*y),abs(loc.z-100*z)) < .05
            assert abs((actor.get_actor_rotation().yaw+spec['yaw']+180)%360-180)<.001
            x,y,z = panel['closed']
            a = 100*x-35*nx,-100*y-35*ny,100*z+90
            b = 100*x+35*nx,-100*y+35*ny,100*z+90
            hit = trace(world,a,b,False)
            assert bool(hit and hit.to_tuple()[0]) == (state=='closed'), (state,panel)
    return dict(sha256=stage['partition_sha256'],id=spec['id'],panels=len(panes),
                closed_blocks=True,open_clear=True,editor_restores_closed=True)


def check_rooms(world, path, actors):
    """Exercise native Details panel controls without saving the test world."""
    index = 'roof_index' if path.endswith('RoofHeight') else 'index'
    # Actors outside the active room must keep their original transform,
    # including architectural elements, the lifts and the other rooms.
    def pose(a):
        p = a.get_actor_location()
        r = a.get_actor_rotation()
        return p.x,p.y,p.z,r.pitch,r.yaw,r.roll
    initial = {a:pose(a) for a in actors.values() if isinstance(a,ue.StaticMeshActor)}
    results, claimed = {}, set()
    for room in stage['rooms']:
        number = room['id']
        assert 'Room '+number+' view' in actors
        if number not in ('1010','1020'):
            panel = actors['Room '+number+' panel 1'].get_component_by_class(ue.RectLightComponent)
            assert panel.get_editor_property('intensity') > 0
        controller = actors['Room '+number+' - '+room['title']]
        get = controller.get_editor_property
        assert get('RoomNumber') == number and number not in results
        assert str(controller.get_folder_path()) == 'FRB/Layouts/L'+str(room['level'])
        assert get('LayoutCount') == len(room['layouts'])
        assert get('ItemCount') == len(room['items'])
        assert get('EdgeCount') == len(get('Boundary')) >= 2
        assert len(get('Destinations')) == len(room['items'])*len(room['layouts'])
        safe = get('StandPoint')
        x,y,z = room['safe']
        assert max(abs(safe.x-100*x),abs(safe.y+100*y),abs(safe.z-100*z-92)) < .05
        props = list(get('Furnishings'))
        assert len(props) == len(room['items'])
        for obj, item in zip(props,room['items']):
            i = item[index]
            assert i not in claimed and actors[f"FRB_{i:04}_{item['module']}"] == obj
            claimed.add(i)
            component = obj.static_mesh_component
            assert component.mobility == ue.ComponentMobility.MOVABLE
        names = []
        allowed = set(props)
        probe_heights = []
        for i in [*range(len(room['layouts'])),0]:
            if i:
                controller.call_method('NextLayout')
            elif names:
                controller.call_method('ResetLayout')
            assert int(get('ActiveIndex')) == i
            for obj,original in initial.items():
                if obj not in allowed:
                    now = pose(obj)
                    # A reset round-trips an Euler angle through a quaternion.
                    assert max(abs(a-b) for a,b in zip(now[:3],original[:3])) < .01, (number,i,obj,original,now)
                    assert max(abs((a-b+180)%360-180) for a,b in zip(now[3:],original[3:])) < .001, (number,i,obj,original,now)
            if number == '1060':
                # Each point lies on one desk top in a different preset
                # and in open floor in both alternatives. Test collision
                # and rendered triangles to catch any stale duplicate.
                heights = []
                for slot,(px,py) in enumerate([(4805.366,-425.582),(5198.594,-606.642),(5562.669,-161.999)]):
                    pair = [trace_z(world,px,py,-50,detailed) for detailed in (False,True)]
                    target = 75.3 if i==slot else 0.
                    assert max(abs(z-target) for z in pair)<.15, (number,i,slot,pair)
                    heights.append([round(z,2) for z in pair])
                probe_heights.append(heights)
            layout = room['layouts'][i]
            label = get('Labels')[i]
            assert label.startswith(number) and label.endswith(layout['name'])
            names.append(layout['name'])
            for obj,(x,y,z,yaw) in zip(props,layout['poses']):
                point = obj.get_actor_location()
                turn = obj.get_actor_rotation()
                assert max(abs(point.x-100*x),abs(point.y+100*y),abs(point.z-100*z)) < .05, (number,i,obj)
                assert abs((turn.yaw+yaw+180)%360-180) < .001, (number,i,obj)
        results[number] = dict(presets=names[:-1],items=len(props),restored=names[-1])
        if probe_heights:
            results[number]['desk_floor_probes_cm'] = probe_heights
    if '1140' in results:
        # Check that the revised tilt platform hull tapers toward its deck
        # and that the inclined walkway rail ends flush with the upright.
        plinth = trace_z(world,2485.5,-1148.,-50.)
        rail = trace_z(world,2162.,-1116.,-50.)
        beyond = trace_z(world,2162.,-1131.,-50.)
        assert abs(plinth-45.7)<1. and 95.<rail<110. and abs(beyond)<.2, (plinth,rail,beyond)
        results['1140']['proxy_probes_cm'] = [round(z,2) for z in (plinth,rail,beyond)]
    return dict(sha256=stage['room_sha256'],rooms=results,placements=len(claimed),isolated=True)


def check_map(path, placements, top_cm):
    world = ue.EditorLoadingAndSavingUtils.load_map(path)
    assert world is not None
    all_actors = ue.GameplayStatics.get_all_actors_of_class(world,ue.Actor)
    by_label = {a.get_actor_label():a for a in all_actors}
    assert len([a for a in all_actors if isinstance(a,ue.StaticMeshActor)]) == len(placements)
    for key in ['South','Entrance','Atrium','South lift lobby','Southwest sunlight','Sky fill']:
        assert key in by_label, key

    cameras = [a for a in all_actors if isinstance(a,ue.CameraActor)]
    assert len(cameras) == len(stage['cameras']) == len({r[0] for r in stage['cameras']})
    for label in ('MABEL','Walk Lab robots','Robot Garden elevation','Eigen Cafe','Cafe store','Eigen market','Window study counter'):
        assert label in by_label, label
    for key,pos,aim,fov in stage['cameras']:
        cam = by_label[key]
        assert isinstance(cam,ue.CameraActor) and str(cam.get_folder_path()) == 'FRB/Cameras', key
        location = cam.get_actor_location()
        assert max(abs(getattr(location,k)-v) for k,v in zip('xyz',pos)) < .05, key
        expected = ue.MathLibrary.find_look_at_rotation(ue.Vector(*pos),ue.Vector(*aim))
        actual = cam.get_actor_rotation()
        assert max(abs((getattr(actual,k)-getattr(expected,k)+180)%360-180)
                   for k in ('pitch','yaw','roll')) < .001, key
        component = cam.get_component_by_class(ue.CameraComponent)
        assert abs(component.get_editor_property('field_of_view')-fov) < .001, key
        if key in stage['camera_aspects']:
            assert component.get_editor_property('constrain_aspect_ratio'), key
            ratio = component.get_editor_property('aspect_ratio')
            assert abs(ratio-stage['camera_aspects'][key]) < .00001, key
    for key in ['Walking Lab front','Walking Lab rear','Fly Lab','Fly Lab office','Flight shaft',
                'MABEL','Eigen counter','Eigen shop','Eigen appliances']:
        lamp = by_label[key+' fill'].get_component_by_class(ue.PointLightComponent)
        assert lamp.get_editor_property('intensity') > 0 and lamp.get_editor_property('use_temperature')

    building = []
    for i,p in enumerate(placements):
        name = p['module']
        label = f'FRB_{i:04}_{name}'
        a = by_label[label]
        comp = a.static_mesh_component
        assert comp.static_mesh == meshes[name], label
        assert str(a.get_folder_path()) == 'FRB/'+p['group'], label
        t = a.get_actor_location()
        x,y,z = p['xyz']
        assert max(abs(t.x-100*x),abs(t.y+100*y),abs(t.z-100*z)) < .05, (label,t,p)
        r = a.get_actor_rotation()
        assert max(abs((r.yaw+p['rz']+180)%360-180),abs(r.pitch),abs(r.roll)) < .001, (label,r,p)
        if p['group'] != 'Site':
            building.append(name)
            if hulls[name]:
                assert comp.get_collision_enabled() != ue.CollisionEnabled.NO_COLLISION, name

    return dict(map=path, elevators=check_elevators(world,by_label),
                masked_materials=sum('cutoff' in r for r in stage['materials'].values()),
                double_sided_materials=sum(bool(r.get('double_sided')) for r in stage['materials'].values()),
                site_triangles=sum(triangles[p['module']][0] for p in placements if p['group']=='Site'),
                flight_shaft_cm=measure_shaft(world,top_cm),
                robot_garden_cm=measure_garden(world,placements),
                trees=check_trees(placements),
                layouts=check_rooms(world,path,by_label),
                lab_equipment=check_lab_equipment(world,path,placements,by_label),
                driving_course=check_course(world,placements,by_label),
                partition=check_partition(world,path,by_label),
                doors=check_doors(world,path,by_label),
                walk_details=check_walk_details(world,placements,by_label),
                exhibits_cm=measure_exhibits(world,placements),
                eigen_cafe_cm=measure_cafe(world,placements,by_label),
                study_counter_cm=measure_windows(world,placements,by_label),
                building_placements=len(building), building_meshes=len(set(building)),
                collision_hulls=sum(hulls[k] for k in building),
                building_triangles_by_lod=[sum(triangles[k][i] for k in building) for i in range(3)],
                site_placements=len(placements)-len(building),
                site_meshes=len({p['module'] for p in placements if p['group']=='Site'}),
                materials=len(materials),
                textures=len(textures), cameras=len(cameras),
                passed=True)


result = check_map(root+'/Building', stage['placements'], 1378.)
result.update(engine=ue.SystemLibrary.get_engine_version().split('-')[0],
              module_recipe_sha256=stage['sha256'], source_sha256=stage['source_sha256'])
roof = check_map(root+'/RoofHeight', stage['roof_placements'], 1820.)
roof['module_recipe_sha256'] = stage['roof_sha256']
result['roof_height'] = roof
(data/'check.json').write_text(json.dumps(result,indent=2)+'\n')
ue.log('FRB_VERIFIED '+str(result))
