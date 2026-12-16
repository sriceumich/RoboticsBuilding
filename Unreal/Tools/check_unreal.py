"""Open the saved level and cross-check native data against the staged GLB recipe."""
from pathlib import Path
import json

import unreal as ue

data = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_intermediate_dir())) / 'FRB'
stage = json.loads((data / 'stage.json').read_bytes())
root = '/Game/FRB'
editor = (ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
          or ue.StaticMeshEditorSubsystem.get_default_object())
world = ue.EditorLoadingAndSavingUtils.load_map(root+'/Building')
assert world is not None
all_actors = ue.GameplayStatics.get_all_actors_of_class(world,ue.Actor)
by_label = {a.get_actor_label():a for a in all_actors}
assert len([a for a in all_actors if isinstance(a,ue.StaticMeshActor)]) == len(stage['placements'])
for key in ['South','Entrance','Atrium','South approach','Southwest sunlight','Sky fill']:
    assert key in by_label, key

for key in ['Walking Lab','Robot treadmill','Fly Lab','Flight bench','Eigen Cafe','Robot Garden','Mars Yard',
            'Cafe store','Hayward approach','East doors','Forum']:
    assert isinstance(by_label[key],ue.CameraActor)
for key in ['Walking Lab front','Walking Lab rear','Fly Lab','Eigen counter','Eigen shop']:
    lamp = by_label[key+' fill'].get_component_by_class(ue.PointLightComponent)
    assert lamp.get_editor_property('intensity') > 0 and lamp.get_editor_property('use_temperature')

materials = {}
textures = set()
for key,row in stage['materials'].items():
    mat = ue.load_asset(root+'/Materials/M_'+key)
    assert isinstance(mat,ue.Material)
    materials[key] = mat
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

building = []
for i,p in enumerate(stage['placements']):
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

result = dict(engine=ue.SystemLibrary.get_engine_version().split('-')[0],
              map=root+'/Building', module_recipe_sha256=stage['sha256'],
              source_sha256=stage.get('source_sha256',{}),
              building_placements=len(building), building_meshes=len(set(building)),
              collision_hulls=sum(hulls[k] for k in building),
              building_triangles_by_lod=[sum(triangles[k][i] for k in building) for i in range(3)],
              site_placements=len(stage['placements'])-len(building),
              site_meshes=len(meshes)-len(set(building)), materials=len(materials),
              textures=len(textures), cameras=sum(isinstance(a,ue.CameraActor) for a in all_actors),
              passed=True)
(data/'check.json').write_text(json.dumps(result,indent=2)+'\n')
ue.log('FRB_VERIFIED '+str(result))
