# Robotics Building for Unreal Engine

Open [RoboticsBuilding.uproject](RoboticsBuilding.uproject) in Unreal Engine 5.5. The default map is [Building](Content/FRB/Building.umap). For Unreal 5.8, open a copy and associate the copy with 5.8. Keep the original for 5.5 users. This is a native content project with no runtime code or external asset dependencies.

[Usage and attribution](../LICENSE)

## Ride the elevators

Open either map and press **Play**. The first-person visitor starts on Level 1 facing the south elevator. The north car starts on Level 2. The four Blueprints in **Content / FRB / Runtime** are editable in the Blueprint Editor. The maps need no extra modules or input setup.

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
| [Building](Content/FRB/Building.umap) | 1,665 | 218 | 7,645 | 2,923,660 | 402,436 | 189,168 |
| [RoofHeight](Content/FRB/RoofHeight.umap) | 1,661 | 217 | 7,645 | 2,876,288 | 401,780 | 189,076 |

## Explore and reuse

- The research water tank is in **Bay 1** on the first floor (Garage 1230). Search the Outliner for `research_tank` to select it.
- Each map has 21 cameras. Other views include **Walking Lab**, **Robot treadmill**, **Mars Yard**, **South**, **Entrance**, **Hayward approach**, **East doors**, **Forum** and **Atrium**.
- Hide the roof and upper floors in the Outliner to expose lower levels. The counts above exclude **FRB / Site**. Its 1,062 optional actors share 17 meshes and add 3,295,159 triangles of scenery. Seven spruces around the Robot Garden reach 1.85 or 2.45 m. Across the rear drive, 13 maples and 11 birches reach 6.4 and 5.4 m respectively. The south frontage and Mars Yard remain open. Tree locations are approximate. Hide that folder for a lighter viewport. Site collision is disabled. Both research courses include collision under **FRB / L1 / outdoors**.
- Use the Static Mesh Editor's LOD selector for a single module. For a whole-scene comparison, run `r.ForceLOD 0`, `r.ForceLOD 1` or `r.ForceLOD 2` in the console. Restore automatic selection with `r.ForceLOD -1`.
- Under **Content / FRB / Materials**, create a material instance to adjust tint, roughness, metallic response and available texture maps. Normal maps have the green channel flipped for Unreal. NormalScale controls the tangent-space X and Y strengths. Use **Asset Actions → Migrate** on the map or selected assets to bring them and their dependencies into another project.
- Both maps use dynamic lighting. The robots are static. Leaf and grass materials use double-sided alpha masks with a 0.4 cutoff.

## Regenerate after editing the kit

The included native assets can be used on their own. To rebuild from the [default recipe](../modules.json) and the [roof-height variant](../variants/roof_height.json) in the full repository, run the following from this directory with Blender 5.2 and Unreal Engine 5.5.4. Set `UE_CMD` to the full path of your UnrealEditor-Cmd executable. The importer copies your saved Blueprint assets into a fresh scratch project so existing map edits stay intact.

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

The [ride checks](Checks/Rides.json) use a separate test project and the saved map assets. They simulate keyboard input and check the landing and car doors on each frame. The south route goes from Level 1 to 4 and back to 2. The driver then moves the visitor to the north lobby on Level 1, calls the car from Level 2 and rides to 3 and back to 2. It checks navigation at all eight lobbies and inside the shafts.

To repeat the ride tests on Linux with a source-built editor and its C++ toolchain, run `python3 Tools/test_rides.py "$UE_CMD"` once for each engine version. The [driver source](Tools/PlayTest/FRBRun.cpp) is compiled in a temporary project. It is separate from both playable maps.

Each editor reopens both maps and checks actor transforms, camera positions, viewing directions, fields of view, shared meshes, local bounds, all three building LODs, materials, textures and convex collision counts. In each map, vertical traces check all seven garden treads, three points on the scored ramp, the field hurdle and four positions on the Fly Lab floor and ceiling. The hurdle’s metal cap sits 7 mm above the collision surface. Each measurement tests both the collision hulls and the triangle mesh. The exhibit checks trace the top of the MABEL case and the heights of the café register counter, pastry case and pickup ledge. Both collision and visual traces reach the floor in the staff passage beside the counter. The café checks verify the orientation of the retail cases and appliance counter, the floor beneath each camera and the first half of each sightline. The editor also traces the centre of every study counter section, checks that the chairs face the glass and confirms that the detailed appliance and window counter meshes keep their imported normals. The reports record coordinates in Unreal centimetres. These tests use the null renderer. GPU lighting and standalone game builds remain untested.

Both [Unreal 5.5.4](Checks/UE5.5.4.json) and [Unreal 5.8.0](Checks/UE5.8.0.json) passed on Linux. The 5.8 check used the locally installed CARLA engine build with a separate project copy. The assets do not require CARLA.
