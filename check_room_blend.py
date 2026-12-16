"""Run with Blender on a fresh copy of Ford_Robotics.blend. Never saves changes."""
from pathlib import Path
import json
from math import radians
import bpy
from mathutils import Matrix, Vector

root=Path(__file__).resolve().parent
for filename in ('layouts.json','arrange.py'):
    assert bpy.data.texts[filename].as_string()==(root/'rooms'/filename).read_text()
script=bpy.data.texts['arrange.py'].as_string()
for _ in range(2):
    exec(compile(script,'arrange.py','exec'),{'__name__':'__main__'})
rooms=json.loads(bpy.data.texts['layouts.json'].as_string())['rooms']
count=0
for scene in bpy.data.scenes:
    bpy.context.window.scene=scene
    items={(o['room_id'],o['room_slot']):o for o in scene.objects if 'room_id' in o}
    assert len(items)==sum(len(room['items']) for room in rooms)
    for r in rooms:
        scene.frb_room=r['id']
        for i in (1,2,0):
            assert bpy.ops.frb.arrange(layout_index=i)=={'FINISHED'}
            bpy.context.view_layer.update()
            for j,(x,y,z,a) in enumerate(r['layouts'][i]['poses']):
                obj=items[r['id'],j]
                target=Matrix.Translation((x,y,z))@Matrix.Rotation(radians(a),4,'Z')
                assert max(abs(n) for row in obj.matrix_world-target for n in row)<.00002
                count+=1
print(f'Checked {count} transforms across {len(bpy.data.scenes)} scenes')
