# Robotics Building for Unreal Engine

Open [RoboticsBuilding.uproject](RoboticsBuilding.uproject) in Unreal Engine 5.5. The default map is [Building](Content/FRB/Building.umap). For Unreal 5.8, open a copy and associate the copy with 5.8. Keep the original for 5.5 users. This is a native content project with no runtime code or external asset dependencies.

[Usage and attribution](../LICENSE)

## Eigen Café

Open **FRB / Cameras** in the Outliner of either map and pilot a camera to explore the first-floor café.

- **Eigen Cafe** looks toward the service counter from the atrium.
- **Eigen market** shows the two stocked cases facing the interior aisle.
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
| [Building](Content/FRB/Building.umap) | 1,766 | 212 | 7,620 | 2,804,564 | 408,848 | 189,924 |
| [RoofHeight](Content/FRB/RoofHeight.umap) | 1,762 | 211 | 7,620 | 2,757,192 | 408,192 | 189,832 |

## Explore and reuse

- The research water tank is in **Bay 1** on the first floor (Garage 1230). Search the Outliner for `research_tank` to select it.
- Each map has 19 cameras. Other views include **Walking Lab**, **Robot treadmill**, **Mars Yard**, **South**, **Entrance**, **Hayward approach**, **East doors**, **Forum** and **Atrium**. Play starts above the south approach with Unreal's default flying pawn.
- Hide the roof and upper floors in the Outliner to expose lower levels. The counts above exclude **FRB / Site**. Its 368 optional actors share 17 meshes and add 1,015,378 triangles of scenery. Hide that folder for a lighter viewport. Site collision is disabled. Both research courses include collision under **FRB / L1 / outdoors**.
- Use the Static Mesh Editor's LOD selector for a single module. For a whole-scene comparison, run `r.ForceLOD 0`, `r.ForceLOD 1` or `r.ForceLOD 2` in the console. Restore automatic selection with `r.ForceLOD -1`.
- Under **Content / FRB / Materials**, create a material instance to adjust tint, roughness, metallic response and available texture maps. Normal maps have the green channel flipped for Unreal. NormalScale controls the tangent-space X and Y strengths. Use **Asset Actions → Migrate** on the map or selected assets to bring them and their dependencies into another project.
- Both maps use dynamic lighting. The lift assemblies and robots are static models.

## Regenerate after editing the kit

The included native assets can be used on their own. To rebuild from the [default recipe](../modules.json) and the [roof-height variant](../variants/roof_height.json) in the full repository, run the following from this directory with Blender 5.2 and Unreal Engine 5.5.4. Set `UE_CMD` to the full path of your UnrealEditor-Cmd executable. The importer uses a fresh scratch project so existing map edits stay intact.

```bash
set -e
scratch=$(mktemp -d)
mkdir "$scratch/Content"
cp RoboticsBuilding.uproject "$scratch/"
cp -R Config "$scratch/"
sed -i 's|/Game/FRB/Building|/Engine/Maps/Entry|g' "$scratch/Config/DefaultEngine.ini"
blender -b --factory-startup --python-exit-code 1 -P Tools/prepare_unreal.py -- "$scratch"
for task in build_unreal check_unreal; do
  "$UE_CMD" "$scratch/RoboticsBuilding.uproject" -RenderOffscreen -nullrhi -unattended \
    -nop4 -NoSound -NoSplash -noraytracing -nosourcecontrol -NoLiveCoding \
    "-ExecutePythonScript=$PWD/Tools/$task.py"
done
cat "$scratch/Intermediate/FRB/check.json"
```

Check the report before copying the resulting `Content/FRB` into a new project with this directory's configuration. The staging FBXs are temporary. The conversion preserves module pivots and UVs, converts metres to centimetres, reflects the Y axis and negates yaw. Each placement label includes its zero-based index in the corresponding recipe.

## Verification

Each editor reopens both maps and checks actor transforms, camera positions, viewing directions, fields of view, shared meshes, local bounds, all three building LODs, materials, textures and convex collision counts. In each map, vertical traces check all seven garden treads, three points on the scored ramp, the field hurdle and four positions on the Fly Lab floor and ceiling. The hurdle’s metal cap sits 7 mm above the collision surface. Each measurement tests both the collision hulls and the triangle mesh. The café checks verify the orientation of the retail cases and appliance counter, the floor beneath each camera and the first half of each sightline. The editor also traces the centre of every study counter section, checks that the chairs face the glass and confirms that the detailed appliance and window counter meshes keep their imported normals. The reports record coordinates in Unreal centimetres. These tests use the null renderer. GPU lighting and standalone game builds remain untested.

Both [Unreal 5.5.4](Checks/UE5.5.4.json) and [Unreal 5.8.0](Checks/UE5.8.0.json) passed on Linux. The 5.8 check used the locally installed CARLA engine build with a separate project copy. The assets do not require CARLA.
