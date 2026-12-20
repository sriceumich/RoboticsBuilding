# Robotics Building for Unreal Engine

Open [RoboticsBuilding.uproject](RoboticsBuilding.uproject) in Unreal Engine 5.5. The default map is [Building](Content/FRB/Building.umap). For Unreal 5.8, open a copy and associate the copy with 5.8. Keep the original for 5.5 users. This is a native content project with no runtime code or external asset dependencies.

[Usage and attribution](../LICENSE)

## Open the glass wall between 1020 and 1010

Press **Play** and walk within 3 m of the opening from either lab. When the prompt appears, tap **F** to slide the four glass panels into pairs at either end. A full traverse takes three seconds. Tap **F** again to close the wall or reverse travel. Holding the key triggers one change.

The wall starts closed. A pawn or physics body in a panel's path reverses a closing wall. If the panels cannot open safely, they pause and resume when the track clears. The collision moves with the glass, and Recast updates the path between rooms. The nearby prompt is for the local visitor. An autonomous agent needs its own control to request a crossing.

In the Outliner, pilot **FRB / Cameras / Sliding glass wall**. Select **Glass wall - 1020 and 1010** in **FRB / Doors / L1**. Use **Open Partition** and **Close Partition** in Details to compare both positions from the same angle. The four movable actors are under **FRB / L1 / partition**. The frame stays in place. **BP_FRBPartition** stores the end positions and travel time.

## Explore the research equipment

- **Quanser course** looks down on the 4.8 × 2.8 m driving surface in Fly Lab 1010. Select `fly_driving_course` under **FRB / L1 / fly_lab** to move or hide the whole mat. The street design and placement are estimates. The original floor supports vehicle wheels continuously beneath the markings.
- **McNeil rig** shows the 10 m gantry, two parked carriages and motion capture equipment in 1020. Look under **FRB / L1 / walk_lab** for the separate components.
- **Electronics workshop** faces the soldering stations and extraction hoods. Search for `control_soldering` under **FRB / L1 / storage**.
- **MARSH tank** frames the open tank and its three viewing windows in **Bay 1** of Garage 1230. Select `research_tank` under **FRB / L1 / furniture**.

For the fabrication equipment, search for `smt_bench` in **1141**, `maker_lasers` in **1180** and `maker_lathe` in **1180A**. The garage chargers, receiving shelves and copiers are separate modules called `ev_charger`, `receiving_shelf` and `mail_copier`.

The gantry, workshop and tank are static models. The door and glass wall controls work in both maps without extra setup.

## Walk through the glazed doors

Press **Play** and approach a Walk Lab entrance from either side. The paired glass leaves open automatically. Use **W A S D** to walk through. The four pairs serve the atrium, the Robot Garden and the two connections between 1020, 1100 and 11C2.

The editor starts with the four hinged pairs open to match the source layout. Unoccupied pairs close when the session starts. A pawn within 2.25 m opens a pair in 0.85 seconds. The leaves stay open while the pawn is within 2.65 m. After the approach clears, the controller waits 1.3 seconds before closing. The hinges keep their positions, and collision follows each leaf.

- To inspect a pair in the editor, open **FRB / Doors / L1** in the Outliner. Select **Walk Lab - walk_atrium** and click **Close Doors** or **Open Doors** in Details. The other controllers are **walk_storage**, **walk_passage** and **walk_garden**.
- Each **BP_FRBDoor** binds two movable meshes in **FRB / L1 / swing**. The 89 other glazed leaves under **open_doors** stay in their open positions.
- Recast updates the tiles around a moving pair. A closed pair blocks a direct navigation route. For a custom agent, use Pawn collision, approach from the same floor and query the route again after opening. The supplied visitor needs no setup.

### Cameras and window details

In **FRB / Cameras**, pilot **Walk Lab doors** to look through the atrium opening. Choose **Close Doors** on **Walk Lab - walk_atrium** to inspect the paired leaves. **Storage doors** looks toward room 1100. Return the pair to its open pose before saving if you want to preserve the original arrangement.

- **Robot glass** frames the graphics on the lab glazing. **FRB / L1 / graphics** contains 8 removable pieces, including robot illustrations and room labels.
- **Window blinds** looks toward the shade assemblies. The **blinds** folders on levels 1 through 4 contain 538 fixed shades. Their heights illustrate different positions. The shades and graphics have no blocking collision.
- **Tracked robot** shows the crawler in the garage. **RC pair** shows the two small research vehicles in the Walk Lab.
- **Commons stair** shows the two flights and middle landing connecting levels 2 and 3. Find the stair under **FRB / L2 / stairs** and the upper guard under **FRB / L3 / rails**.

## Change a classroom or lab layout

Press **Play** in either map and click the game viewport. Walk with **W A S D** and look around with the mouse. Inside a room listed below, the display shows its number, name and active layout. Tap **L** to change that room. For example, in **1050** each press takes you from **Lecture** to **Team pods**, then **Two studios**, then back to **Lecture**.

The visitor moves to a clear spot in the same room before the furniture moves. Collision follows the furniture, and Recast updates the affected navigation tiles. Other rooms keep their selections. Holding **L** advances once. The key does nothing outside these rooms. Play changes last until the session ends.

To compare presets in the editor, pilot **Room 1050 view** in the Outliner under **FRB / Cameras**. Select the room controller under **FRB / Layouts / L1**, then click **Next Layout** or **Reset Layout** in Details. Each of the 33 rooms has its own camera and controller. Save a copy of the map to keep a different starting arrangement.

Classroom **1060** retains 128 seats in 64 two-seat units in each preset. For a wider shot of the entire class, pilot **Classroom 1050** or **Classroom 1060**. Other close views include **Rehabilitation**, **Gait platform**, **Instruction**, **Electronics**, **Fabrication**, **ROAHM**, **Manipulation**, **Underwater**, **Zoetic** and **Insect scale**.

The seven Blueprints in **Content / FRB / Runtime** are editable in the Blueprint Editor. **BP_FRBRoom** references 245 movable actors across the building. The maps store the presets, boundaries and controls. No data import or input setup is required.

| Level | Room | Use | Presets in order |
|---|---|---|---|
| 1 | 1010 | Fly Lab | Flight demo → Staging → Clear centre |
| 1 | 1020 | McNeil Walk Lab / ROAHM | Gait study → Team review → Open lane |
| 1 | 1050 | Classroom | Lecture → Team pods → Two studios |
| 1 | 1060 | Classroom | Lecture → Team pods → Two studios |
| 1 | 1140 | Neurobionics / rehabilitation | Gait analysis → Treadmill → Platform |
| 1 | 1141 | Electronics lab | Projects → Review → Open floor |
| 1 | 1150 | Student team space | Projects → Review → Open floor |
| 1 | 1180 | Digital fabrication | Projects → Review → Open floor |
| 1 | 1180A | Machine shop | Projects → Review → Open floor |
| 1 | 1230 | Bay 1 / water tank | Monitoring → Field prep → Open access |
| 1 | 1250 | Vehicle garage | Vehicle studies → Demo → Open bay |
| 2 | 2010 | Undergraduate studio | Instruction → Partners → Lab practical |
| 2 | 2020 | ROB 550 teaching lab | Instruction → Partners → Lab practical |
| 2 | 2100 | Research studio | Projects → Review → Open floor |
| 2 | 2140 | ARM / manipulation | Research → Bench demo → Clear lane |
| 2 | 2150 | MMint and perception | Research → Bench demo → Clear lane |
| 2 | 2160 | Field robotics | Research → Bench demo → Clear lane |
| 2 | 2170 | Safe autonomy | Research → Bench demo → Clear lane |
| 2 | 2284 | Research and prototyping | Projects → Review → Open floor |
| 3 | 3010 | Robot teams | Projects → Review → Open floor |
| 3 | 3020 | Aerial systems | Projects → Review → Open floor |
| 3 | 3100 | Multi-robot systems | Projects → Review → Open floor |
| 3 | 3140 | Robotic manufacturing | Research → Bench demo → Clear lane |
| 3 | 3150 | Automation and assembly | Research → Bench demo → Clear lane |
| 3 | 3160 | Computer vision | Research → Bench demo → Clear lane |
| 3 | 3170 | Zoetic Robotics | Research → Bench demo → Clear lane |
| 3 | 3284 | Sensors | Projects → Review → Open floor |
| 3 | 3290 | Robotics research | Projects → Review → Open floor |
| 3 | 3300 | ROAHM Lab | Mobile manipulation → Vehicle studies → Open course |
| 4 | 4150 | Mechanical lab | Engineering → Collaboration → Open bay |
| 4 | 4160 | Lab 2 | Projects → Review → Open floor |
| 4 | 4170 | Lab 3 | Projects → Review → Open floor |
| 4 | 4170A | Optics lab | Imaging → Alignment → Storage |

## Ride the elevators

Open either map and press **Play**. The first-person visitor starts on Level 1 facing the south elevator. The north car starts on Level 2.

1. Click the game viewport to capture the mouse. Use the mouse to look around and **W A S D** to walk.
2. When the car is on another floor, stand in front of the doors and press **E**. Wait for the car to stop and the doors to open.
3. Step fully inside. Press **1**, **2**, **3** or **4** on the number row. The doors close before travel. Step clear of the threshold if they reopen.
4. Wait for the doors to open, then back out with **S** or turn around and walk out.

Each **FRB / Elevators** controller drives a moving car, two car door leaves and four pairs of landing doors. Collision follows the meshes. The visitor rides on the car floor. The controls serve a single local player and accept one trip at a time.

### Navigation for simulations

Both maps build a Recast navigation mesh at runtime. Two **FRB / Navigation** exclusion volumes keep the shafts out of automatic floor routes even when a car is docked. For a walking agent, end the approach 135 cm in front of the landing. Wait for navigation generation to finish before querying paths. The following positions are Unreal centimetres relative to the original map origin.

| Bank | Approach X | Approach Y | Floor Z for levels 1 through 4 |
|---|---:|---:|---|
| South | 1382.85 | 135.00 | 0, 518, 960, 1402 |
| North | 1393.77 | -1907.60 | 0, 518, 960, 1402 |

Automatic cross-floor travel needs a separate agent controller to call the elevator, board, select a floor and resume navigation after exiting. To reuse these controls in another project, migrate the map and **Runtime** folder together, select **BP_FRBVisit** as the game mode and enable dynamic Recast generation.

## MABEL and the Walk Lab

In either map, open **FRB / Cameras** in the Outliner and pilot **MABEL** for a close view of the running biped in the ground-floor atrium, east of the forum staircase. The case is a proposed exhibit. The replica is based on [photos and dimensions from the Michigan research team](https://grizzle.robotics.umich.edu/files/CSM_MABEL_2011.pdf#page=43).

Find `mabel_biped` and `mabel_vitrine` in **FRB / L1 / exhibits**. Select both actors to reposition the exhibit. Their pivots coincide and the case supplies collision for the pair.

Pilot **Walk Lab robots** for a closer look at the quadrupeds and mobile manipulator. **Robot treadmill** shows the lab's legged test platform. The aircraft is visible from **Flight bench** in the Fly Lab.

## Eigen Café

Open **FRB / Cameras** in the Outliner of either map and pilot a camera to explore the first-floor café.

- **Eigen Cafe** looks toward the pickup counter, curved pastry case, menu boards and registers from the atrium. Search the Outliner for `cafe_servery` to select the counter.
- **Eigen market** shows two stocked cases opposite the snack shelves inside the 24/7 kiosk.
- **Cafe store** shows the two microwaves, coffee brewers and condiment station on the atrium side of the market.
- **Window study counter** looks along the long white counter with seats facing the glass.

Find the display cases under **FRB / L1 / eigen** by searching for `eigen_merchandiser`. The appliance counter is a separate `eigen_coffee_station` module. **FRB / L1 / eigen_windows** contains 20 counter sections, 40 chairs and six removable study sets. The counters stand 75.9 cm above the floor.

## Robot Garden

Pilot **Robot Garden elevation** under **FRB / Cameras** in the Outliner to see the course against the curved façade. The camera uses a 24.48 mm equivalent lens and a 1.905 aspect ratio. Switch to **Robot Garden** for a closer look at ground level.

- Search the Outliner for `garden_tread`, `garden_scored_ramp`, `garden_sand_hummocks` or `garden_field_hurdle` to select individual obstacles.
- Both maps use the same daylight for all cameras. To match the sun direction in the elevation preview, set **Southwest sunlight** to pitch -28.5° and yaw 13.0° in a copy of the map.

## Fly Lab

Both maps include the first-floor Fly Lab (1010) and its control office (1002). The office desks, cart, rack and services are grouped under **FRB / L1 / control_1002**. To look through the glass from the office, pilot **Fly Lab office** under **FRB / Cameras** in the Outliner. Switch to **Fly Lab** for the inner room, **Flight bench** for the quadrotor or **Flight shaft** to look up through the upper floors.

- **Building** opens by default. The flight space extends through the first three floors to the underside of Office 4020 at 13.78 m.
- **RoofHeight** is an alternate simulation layout. Open **Content / FRB / RoofHeight** in the Content Browser for a continuous flight space to the roof deck at 18.20 m. This map omits the office directly over the shaft, continues the enclosure to the fourth floor and raises the lights.

The maps share the same static meshes, materials and textures. Load one map at a time. Editing a shared mesh affects both maps.

| Map | Building placements | Meshes used | Collision hulls | LOD0 triangles | LOD1 triangles | LOD2 triangles |
|---|---:|---:|---:|---:|---:|---:|
| [Building](Content/FRB/Building.umap) | 2,770 | 338 | 8,477 | 4,817,392 | 834,522 | 423,328 |
| [RoofHeight](Content/FRB/RoofHeight.umap) | 2,768 | 337 | 8,477 | 4,771,084 | 834,930 | 423,452 |

## Explore and reuse

- Each map has 78 cameras. Other views include **Walking Lab**, **Robot treadmill**, **Mars Yard**, **South**, **Entrance**, **Hayward approach**, **East doors**, **Forum** and **Atrium**.
- Hide the roof and upper floors in the Outliner to expose lower levels. The counts above exclude **FRB / Site**. Its 1,062 optional actors share 17 meshes and add 3,295,159 triangles of scenery. Seven spruces around the Robot Garden reach 1.85 or 2.45 m. Across the rear drive, 13 maples and 11 birches reach 6.4 and 5.4 m respectively. The south frontage and Mars Yard remain open. Tree locations are approximate. Hide that folder for a lighter viewport. Site collision is disabled. Both research courses include collision under **FRB / L1 / outdoors**.
- Use the Static Mesh Editor's LOD selector for a single module. For a whole-scene comparison, run `r.ForceLOD 0`, `r.ForceLOD 1` or `r.ForceLOD 2` in the console. Restore automatic selection with `r.ForceLOD -1`.
- Under **Content / FRB / Materials**, create a material instance to adjust tint, roughness, metallic response and available texture maps. Normal maps have the green channel flipped for Unreal. NormalScale controls the tangent-space X and Y strengths. Use **Asset Actions → Migrate** on the map or selected assets to bring them and their dependencies into another project.
- Both maps use dynamic lighting. The robot models have no animated joints. Leaf and grass materials use double-sided alpha masks with a 0.4 cutoff.

## Regenerate after editing the kit

The included native assets can be used on their own. To rebuild from the [default recipe](../modules.json), the [roof-height variant](../variants/roof_height.json), the [room presets](../rooms/layouts.json), the [door schedule](../doors/doors.json) and the [sliding panel positions](../doors/partition.json) in the full repository, run the following from this directory with Blender 5.2 and Unreal Engine 5.5.4. Set `UE_CMD` to the full path of your UnrealEditor-Cmd executable. The importer copies your saved Blueprint assets into a fresh scratch project so existing map edits stay intact.

```bash
set -e
scratch=$(mktemp -d)
mkdir "$scratch/Content"
cp RoboticsBuilding.uproject "$scratch/"
cp -R Config "$scratch/"
sed -i 's|/Game/FRB/Building|/Engine/Maps/Entry|g' "$scratch/Config/DefaultEngine.ini"
blender -b --factory-startup --python-exit-code 1 -P Tools/prepare_unreal.py -- "$scratch"
for task in build_unreal add_navigation check_unreal; do
  "$UE_CMD" "$scratch/RoboticsBuilding.uproject" -RenderOffscreen -nullrhi -unattended \
    -nop4 -NoSound -NoSplash -noraytracing -nosourcecontrol -NoLiveCoding \
    "-ExecutePythonScript=$PWD/Tools/$task.py"
done
cat "$scratch/Intermediate/FRB/check.json"
```

Check the report before copying the resulting `Content/FRB` into a new project with this directory's configuration. The staging FBXs are temporary. The conversion preserves module pivots and UVs, converts metres to centimetres, reflects the Y axis and negates yaw. Each placement label includes its zero-based index in the corresponding recipe.

## Verification

The [partition checks](Checks/Partition.json) press **F** from outside and inside the interaction area, hold it, test a manual reversal and walk through to close the wall from the other side. A visitor in the opening tests automatic reversal. A temporary physics body in one parking track tests pause and resume. Each test checks the four panel positions during travel, collision and the route through the opening.

Both editors test the panel controls and compare all eight end positions with the source schedule. They check the road dimensions, three mesh levels and material assignments. Fifty traces per map check the flat driving surface across curves, center lines and crossings. The editor also measures carriage spacing, checks the parked hook alignment and tests the fixed glass at each upper gallery door. The standard map has four of these guarded openings and the roof-height map has six.

The [door checks](Checks/Doors.json) drive the visitor through each pair in both directions. The test measures every hinge during movement, traces collision on both leaves, checks the short navigation route across each threshold and verifies that a pair stays open while occupied and closes after departure. The two atrium passes start 2.75 m from the doors and proceed without stopping. The editor separately tests both Details actions. It compares the collision surface and visible geometry of all 22 treads and the middle landing on the Commons stair.

The [layout checks](Checks/Layouts.json) exercise the **L** key in every room on each map. The driver checks the room caption, active preset, visitor position, navigation at the clear spot and all movable actor transforms. It holds the key to detect repeated switches, tries a switch outside the rooms and confirms that only the selected room changes. Each editor also cycles and resets every room through the Details panel actions and verifies that furniture in the other rooms and the building stay in place. In 1060, three vertical traces check that desk surfaces and collision move together and reveal clear floor at the previous locations. In 1140, collision traces check the taper on the platform and the floor immediately beyond the walkway handrail.

The [ride checks](Checks/Rides.json) use a separate test project and the saved map assets. They simulate keyboard input and check the landing and car doors on each frame. The south route goes from Level 1 to 4 and back to 2. The driver then moves the visitor to the north lobby on Level 1, calls the car from Level 2 and rides to 3 and back to 2. It checks navigation at all eight lobbies and inside the shafts. The visitor then climbs the Commons stair from level 2 to 3, turns and walks back down.

To repeat the partition, door, ride and room tests on Linux with a source-built editor and its C++ toolchain, run `python3 Tools/test_rides.py "$UE_CMD"` once for each engine version. The [driver source](Tools/PlayTest/FRBRun.cpp) is compiled in a temporary project. It is separate from both playable maps.

Each editor reopens both maps and checks actor transforms, camera positions, viewing directions, fields of view, shared meshes, local bounds, all three building LODs, materials, textures and convex collision counts. In each map, vertical traces check all seven garden treads, three points on the scored ramp, the field hurdle and four positions on the Fly Lab floor and ceiling. The hurdle’s metal cap sits 7 mm above the collision surface. Each measurement tests both the collision hulls and the triangle mesh. The exhibit checks trace the top of the MABEL case and the heights of the café register counter, pastry case and pickup ledge. Both collision and visual traces reach the floor in the staff passage beside the counter. The café checks verify the orientation of the retail cases and appliance counter, the floor beneath each camera and the first half of each sightline. The editor also traces the centre of every study counter section, checks that the chairs face the glass and confirms that the detailed appliance and window counter meshes keep their imported normals. The reports record coordinates in Unreal centimetres. These tests use the null renderer. GPU lighting and standalone game builds remain untested.

Both [Unreal 5.5.4](Checks/UE5.5.4.json) and [Unreal 5.8.0](Checks/UE5.8.0.json) passed on Linux. The 5.8 check used the locally installed CARLA engine build with a separate project copy. The 5.8 editor logged a Recast tile capacity mismatch when opening the 5.5 maps and automatically rebuilt the navigation mesh. The game tests checked the resulting routes. The assets do not require CARLA.
