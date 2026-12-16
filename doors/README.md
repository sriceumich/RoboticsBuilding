# Walk Lab 1020 and the four floor plans

From the atrium, follow the glass wall past the rover graphic to **1020**. In Unity or Unreal, press Play and approach either side of the doors. Step through the room to reach **1100**, then continue to the cross passage. A separate pair leads outside to the Robot Garden.

| [1020 from the atrium](../views/walk_doors.png) | [Through 1100 toward the passage](../views/storage_doors.png) |
|---|---|
| ![Glazed double doors with aluminum frames and a room sign](../views/walk_doors.png) | ![Open paired leaves, control desks and storage cases](../views/storage_doors.png) |

## Drawing review

The review used U-M’s 2021 composite plans and the supplied photographs. The drawings establish the space and the opening. The model estimates the dimensions, swing hardware, signs and finishes. The operating logic is for simulation. Actual doors may be operated differently.

| Drawing | Changes in this edition |
|---|---|
| [AC-01](../views/level_1.png) | Added the atrium door leaves at the modeled opening, both pairs linking control and robot storage 1100 to the lab and passage, and the outward pair on the curved garden wall. Added shelving and workstations in 1100. Corrected office 1160 to enter from the corridor. Added open doors at the Fly Lab, control room, Rehab Robotics and teaching spaces. |
| [AC-02](../views/level_2.png) | Enclosed conference room 2171. Restored the two flights and middle landing rising from collaboration space 2247. Added glazing around the stair, door leaves in office and laboratory rows and roller shades. |
| [AC-03](../views/level_3.png) | Opened the slab at 3245 for the upper landing and stairwell, with guards at the exposed edges. Enclosed room 3171 and followed the window shading notes on the office and lab elevations. |
| [AC-04](../views/level_4.png) | Continued the opening above the stair and removed the doorway into the void. Separated and furnished 4284, 4288, 4320 and 4330. Removed the cross-wall that divided labs 4150 and 4160 along a grid line. |

The plans do not locate each graphic or specify where a shade should be left. The [Rosie print](../views/robot_glass.png) follows the supplied glass photograph. The Spot and MABEL profiles come from the kit meshes. Their arrangement on the atrium wall and the five room labels are illustrative. The artwork uses physical shapes and embedded lettering outlines. The original photographs stay out of the distribution.

The [shades](../views/blinds.png) are separate modules in each floor’s **blinds** group. There are 379 powered-style assemblies, 129 manual assemblies and 30 dual assemblies. The powered type has an enclosed cassette. Manual types include a pull loop at close range. These are fixed poses. Change the drop choices in [glazing.py](../glazing.py) and rebuild for different daylight conditions.

## Reusing the doors

The [schedule](doors.json) gives each pair's center and each leaf's bottom hinge in metres. The kit uses Z up. The absolute open and closed angles are degrees around Z. Each leaf extends along local positive X. Use the zero-based **index** into [placements](../modules.json) or **roof_index** for the [roof-height layout](../variants/roof_height.json). Keep the leaf and its collision hull together. Rebuild the schedule if you reorder the placements.

| Pair | Passage | Clear between open collision hulls |
|---|---|---:|
| walk_atrium | Atrium to 1020 | 1.724 m |
| walk_storage | 1020 to 1100 | 1.724 m |
| walk_passage | 1100 to 11C2 | 1.724 m |
| walk_garden | 1020 to Robot Garden | 1.658 m |

The [Unity](../Unity/README.md) and [Unreal](../Unreal/README.md) scenes operate these four pairs automatically. They start open, close when clear and reopen on approach. The base model, Blender and glTF hold them open. The building also includes 89 fixed open interior leaves. Other framed passages remain open, including stair approaches. The model has no claim to be an exhaustive as-built door or hardware schedule.

## Repeating the checks

Run these in the project root with the [kit dependencies](../README.md#sculta-and-authoring).

```sh
python3 -B check_doors.py
python3 -B check_rooms.py
python3 -B check_walk.py
python3 -B check_details.py
```

[Door checks](../checks/doors.json) sweep each pair by one degree at a time against the collision geometry and furniture in every preset. They check a 0.32 m radius passage through the open pair, separation while moving and the center joint when closed. The [commons stair checks](../commons.py) compare the tread surfaces, soffits, slab openings and landing elevations. The [room tests](../checks/rooms.json) exercise all three layout sets. These checks describe the virtual building.
