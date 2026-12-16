"""Run with Blender after reopening the packed showcase to verify the saved assembly."""
from pathlib import Path
from hashlib import sha256
from collections import defaultdict
from math import radians
from mathutils import Matrix
import bpy
import json

root=Path(__file__).resolve().parent
recipe=json.loads((root/'modules.json').read_bytes())
def verify_scene(name,recipe):
    scene=bpy.data.scenes[name]
    bpy.context.window.scene=scene
    bpy.context.view_layer.update()
    objs=[o for o in scene.objects if o.type=='MESH' and o.get('module')]
    expected=defaultdict(list)
    for p in recipe['placements']:
        matrix=Matrix.Translation(p['xyz']) @ Matrix.Rotation(radians(p['rz']),4,'Z')
        expected[p['module'],p['group']].append(matrix)
    meshes={}
    assert len(objs)==len(recipe['placements'])
    for obj in objs:
        module=obj['module']
        assert meshes.setdefault(module,obj.data)==obj.data
        assert len(obj.data.polygons)==recipe['library'][module]['triangles']
        candidates=expected[module,obj['group']]
        for index,mat in enumerate(candidates):
            diff=mat-obj.matrix_world
            if max(abs(n) for row in diff for n in row)<.00002:
                candidates.pop(index)
                break
        else:raise AssertionError((obj.name,module,obj.matrix_world))
    assert not any(expected.values())
    return meshes,dict(pieces=len(objs),shared_meshes=len(meshes),
                       triangles=sum(len(o.data.polygons) for o in objs))

primary,summary=verify_scene('Plan',recipe)
alternate,roof=verify_scene('Roof height',json.loads((root/'variants/roof_height.json').read_bytes()))
assert len(primary)==len(recipe['library'])
assert all(primary[key]==mesh for key,mesh in alternate.items())
images=[im for im in bpy.data.images if im.source=='FILE']
cameras=sorted(o.name for o in bpy.data.objects if o.type=='CAMERA')
assert images and all(im.packed_file and im.packed_file.size for im in images)
sky,=[im for im in images if im.name.endswith('.hdr')]
assert sha256(sky.packed_file.data).digest()==sha256((root/'textures'/sky.name).read_bytes()).digest()
assert set(cameras)=={p.stem for p in (root/'views').glob('*.png')}
notices=['LICENSE','CITATION.cff','textures/SOURCES.md',
         'textures/Sky.txt','textures/DejaVu.txt','textures/Metal024.txt','textures/Plaster007.txt']
for filename in notices:
    text=bpy.data.texts[Path(filename).name]
    assert not text.filepath and text.as_string()==(root/filename).read_text(encoding='utf-8'),filename
assert all(scene['Credit']=='Sean Rice, University of Michigan' for scene in bpy.data.scenes)
report=dict(notices=notices,version=bpy.app.version_string,**summary,roof_height=roof,
            packed_images=sorted(im.name for im in images),
            cameras=cameras,passed=True)
(root/'checks/blender.json').write_text(json.dumps(report,indent=2)+'\n')
print('Saved assembly matches the recipe. Packed image and camera checks passed.')
