"""Run with Blender after reopening the packed showcase to verify the saved assembly."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import bpy
import json

root=Path(__file__).resolve().parent
recipe=json.loads((root/'modules.json').read_bytes())
objs=[o for o in bpy.data.objects if o.type=='MESH' and o.get('module')]
images=[im for im in bpy.data.images if im.source=='FILE']
cameras=sorted(o.name for o in bpy.data.objects if o.type=='CAMERA')
instances=Counter((o['module'],o['group']) for o in objs)
assert instances==Counter((p['module'],p['group']) for p in recipe['placements'])
assert len(set(o.data for o in objs))==len(recipe['library'])
assert all(len(o.data.polygons)==recipe['library'][o['module']]['triangles'] for o in objs)
assert images and all(im.packed_file and im.packed_file.size for im in images)
sky,=[im for im in images if im.name.endswith('.hdr')]
assert sha256(sky.packed_file.data).digest()==sha256((root/'textures'/sky.name).read_bytes()).digest()
assert set(cameras)=={p.stem for p in (root/'views').glob('*.png')}
report=dict(version=bpy.app.version_string,pieces=len(objs),shared_meshes=len(recipe['library']),
            triangles=sum(len(o.data.polygons) for o in objs),packed_images=sorted(im.name for im in images),
            cameras=cameras,passed=True)
(root/'checks/blender.json').write_text(json.dumps(report,indent=2)+'\n')
print('Saved assembly matches the recipe. Packed image and camera checks passed.')
