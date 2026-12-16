"""Blender Text Editor → Run Script. Use the Rooms tab in the 3D View sidebar.
Only changes the active scene. All data lives inside Ford_Robotics.blend.
"""
import bpy
import json
from math import radians

ROOMS = {r["id"]:r for r in json.loads(bpy.data.texts["layouts.json"].as_string())["rooms"]}
OPTIONS = [(key, key+"   "+r["title"], "") for key,r in ROOMS.items()]


def apply_room(scene, number, index):
    room = ROOMS[number]
    poses = room["layouts"][index]["poses"]
    parts = {o["room_slot"]:o for o in scene.objects if o.get("room_id")==number}
    if sorted(parts)!=list(range(len(poses))) or any(
        parts[i].get("module")!=p["module"] for i,p in enumerate(room["items"])):
        raise ValueError("The furniture in this room has changed. Restore the original parts first.")
    for i,(x,y,z,angle) in enumerate(poses):
        obj=parts[i]
        obj.location=(x,y,z)
        obj.rotation_mode="XYZ"
        obj.rotation_euler=(0,0,radians(angle))


class FRB_OT_arrange(bpy.types.Operator):
    bl_idname = "frb.arrange"
    bl_label = "Arrange room"
    bl_options = {'REGISTER','UNDO'}
    layout_index: bpy.props.IntProperty(default=0,min=0,max=2)

    def execute(self,context):
        try:
            apply_room(context.scene,context.scene.frb_room,self.layout_index)
        except ValueError as exc:
            self.report({'ERROR'}, str(exc))
            return {'CANCELLED'}
        return {'FINISHED'}


class FRB_PT_rooms(bpy.types.Panel):
    bl_label = "Room layouts"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Rooms"

    def draw(self,context):
        self.layout.prop(context.scene,"frb_room",text="")
        for i,preset in enumerate(ROOMS[context.scene.frb_room]["layouts"]):
            self.layout.operator("frb.arrange",text=preset["name"]).layout_index=i


if __name__ == "__main__":
    for cls in (FRB_OT_arrange,FRB_PT_rooms):
        previous = getattr(bpy.types,cls.__name__,None)
        if previous:
            bpy.utils.unregister_class(previous)
        bpy.utils.register_class(cls)
    bpy.types.Scene.frb_room=bpy.props.EnumProperty(name="Room", items=OPTIONS, default="1060")
