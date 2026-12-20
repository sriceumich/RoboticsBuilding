# Teaching and research spaces

The December 2026 model includes **33 configurable rooms**. Each has three starting arrangements. Change a single room, leave the rest of the floor in place, and return to the first preset whenever you want. In a classroom, a movable unit includes a table and its two chairs. In a lab, each cart, instrument station or robot listed in [the layout file](layouts.json) moves as one unit.

## Room 1140 · Biomechanics and prosthetics

[Neurobionics](https://neurobionics.robotics.umich.edu/contact/) lists 1140. The [rehabilitation tour](https://audio.robotics.umich.edu/130-rehab-lab.html) and [Locomotor Control Systems facilities photos](https://locolab.robotics.umich.edu/contact.html#facilities) informed the lab layout. The room includes a split-belt treadmill, a force-plate lane, a six-actuator Stewart platform, a ramp with a raised walkway and stairs, tracking cameras, an overhead support rail, a dynamometer station, prosthesis fixtures and controls. The fitting and signal carts move between **Gait analysis**, **Treadmill** and **Platform**. The instrument geometry is static. The kit does not simulate forces, gait measurements or actuator motion.

| [Treadmill and walking circuit](../views/rehab.png) | [Platform and force lane](../views/gait.png) | [Prosthesis cart](prosthesis.png) |
|---|---|---|
| ![Separate belts and ramp](../views/rehab.png) | ![Platform viewed toward the atrium](../views/gait.png) | ![Leg model with knee, ankle and foot](prosthesis.png) |

## Change a room

- **Unity and Unreal** — In Play, enter a configured room and press **L**. Use the [Unity Inspector](../Unity/README.md) or [Unreal room actors](../Unreal/README.md) to save starting layouts in a scene or map. The controls and assets are in both building variants.
- **Blender** — Open [Ford_Robotics.blend](../Ford_Robotics.blend). In the Text Editor, select the packed script [arrange.py](arrange.py) and click **Run Script**. In the 3D View press **N**, open **Rooms**, choose the room and click a layout. The panel works on the active scene and supports Undo. You can move individual objects and save a copy. Selecting a preset restores the positions of that room’s listed objects. Run the script again after reopening Blender to bring back the panel.
- **Assembly tools** — Use the same presets to build a new GLB and matching collision model. From the repository root, run the command below. Omit the modules option for the standard three-storey Fly Lab.

~~~sh
python3 -B rebuild.py --modules variants/roof_height.json \
  --layout "1060=Team pods" --layout 1140=Platform --layout "3300=Open course" \
  --out teaching.glb --collision-out teaching_collision.glb
~~~

For your own furniture arrangements, copy [layouts.json](layouts.json) to a new file and supply it with `--layouts`. Edit a named preset and select it using `--layout`. Each pose is `[x, y, z, yaw]` in metres and degrees, with Z up. Each row corresponds by position to one entry in `items`. Its `index` and `roof_index` select the same object in [the plan](../modules.json) and [roof-height](../variants/roof_height.json) recipes. Keep these assignments when editing positions. The room polygon and clear point stay in building coordinates. Check paths and clearances again after changing the furniture. For changes to the furniture inventory, edit [the source schedule](../room_layouts.py) and regenerate the kit and native packages.

## Room register

The room numbers follow the four AC sheets listed in [the source notes](../README.md). A published lab address shows an association with the room. Several groups can share a space. Equipment counts, layout options and movable pieces are interpretations. A **study** is a suggested use for a room where the plan label or activity is known and the current occupant is unconfirmed. Office space, storage and support closets are outside the preset list.

| Floor | Rooms | Evidence and modeled use |
|---|---|---|
| 1 | 1010 | [Fly Lab](https://audio.robotics.umich.edu/110-fly-lab.html) with a [driving course](../views/road_course.png), movable flight equipment, a [sliding wall to 1020](../facilities/README.md) and adjoining control office 1002. |
| 1 | 1020 | [McNeil Walking Robotics Lab](https://audio.robotics.umich.edu/120-walk-lab.html) and [ROAHM](https://www.roahmlab.com/labresearch). The [dual-carriage gantry](../views/mcneil.png), biped, quadrupeds and mobile arm remain in place while the whiteboard and carts move. |
| 1 | 1050, 1060 | The model follows [CAEN room search](https://caen.engin.umich.edu/classrooms/roomsearch/) with 70 and 128 seats. [Lecture recording availability](https://caen.engin.umich.edu/services/lecrecording/lecture-capture/availability/) lists 158 for 1060. These are modeled seat counts only. |
| 1 | 1140 | Neurobionics and rehabilitation. See the equipment and photos above. |
| 1 | 1141, 1150 | The [Wilson Center](https://teamprojects.engin.umich.edu/makerspace-facilities/) identifies electronics and student team spaces. 1141 has a pick-and-place and reflow bench. The team room opens into garage 1250. |
| 1 | 1180, 1180A | [Digital fabrication and machine shop](https://teamprojects.engin.umich.edu/makerspace-facilities/) with twin laser cutters, printer stations, a lathe, mill enclosures, worktables and rolling storage. |
| 1 | 1230, 1250 | Bay 1 includes the [research water tank](https://robotics.umich.edu/news/2025/new-robotics-research-water-tank/). The adjoining vehicle garage has a movable test area and two wall chargers. |
| 2 | 2010, 2020 | [AC-02 instructional labs and 32 seats per room](https://cc.engin.umich.edu/wp-content/uploads/sites/547/2022/06/Minutes-for-09.28.21-CC-Meeting-FINAL.pdf#page=52). Undergraduate and [ROB 550](https://audio.robotics.umich.edu/210-rob-550.html) study layouts show two-wheel robots, workstations and a camera bench. Course assignments can change. |
| 2 | 2100, 2284 | AC-02 research labs. Studies for imaging and prototyping. |
| 2 | 2140, 2150 | [ARM](https://arm.robotics.umich.edu/) and [MMint](https://www.mmintlab.com/) list these addresses. Manipulation cells, imaging and a mobile arm reflect [the tour](https://audio.robotics.umich.edu/230-manipulation.html). |
| 2 | 2160, 2170 | [Field robotics](https://audio.robotics.umich.edu/250-autonomous-vehicles.html) and [safe autonomy](https://audio.robotics.umich.edu/260-safe-autonomy.html) studies. Includes an underwater research sled, wheeled platform and observation rigs. |
| 3 | 3010, 3020, 3100 | [Robot team](https://audio.robotics.umich.edu/310-robot-teams.html) studies with aircraft and ground vehicles. The two open studio zones share a floor without a solid partition. |
| 3 | 3140, 3150, 3160 | [Manufacturing](https://audio.robotics.umich.edu/320-manufacturing.html), assembly and [computer vision](https://audio.robotics.umich.edu/330-computer-vision.html) studies. |
| 3 | 3170 | [Zoetic Robotics](https://www.zoeticrobotics.com/contact) lists this room. The mechanical insect and gripper are exhibit concepts inspired by [the lab’s research](https://www.zoeticrobotics.com/research). |
| 3 | 3284, 3290 | AC-03 research rooms with a connecting door. Sensor and mobile workstation studies. |
| 3 | 3300 | [ROAHM](https://www.roahmlab.com/labresearch) also lists this east bay. Presets cover mobile manipulation, vehicle studies and an open course. |
| 4 | 4150, 4160, 4170, 4170A | AC-04 identifies Mechanical Lab, Lab 2, Lab 3 and Optics Lab. These are illustrative engineering workspaces. Current Ford equipment and assignments are unverified. |

| [Manipulation](../views/manipulation.png) | [Underwater robotics](../views/underwater.png) | [Zoetic bench](../views/zoetic.png) |
|---|---|---|
| ![Paired robot arms](../views/manipulation.png) | ![Sled on a cradle](../views/underwater.png) | ![Soft gripper and insect model](../views/zoetic.png) |

The [layout checks](../checks/rooms.json) cover preset assignments, positions, clearance and the two building recipes. The saved Blender scenes can be checked with [check_room_blend.py](../check_room_blend.py).
