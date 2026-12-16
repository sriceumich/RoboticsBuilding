# Robotics Building for Unreal Engine

Open [RoboticsBuilding.uproject](RoboticsBuilding.uproject) in Unreal Engine 5.5. The default map is [Building](Content/FRB/Building.umap). For Unreal 5.8, open a copy and associate the copy with 5.8. Keep the original for 5.5 users. This is a native content project with no runtime code or external asset dependencies.

## Explore and reuse

- The research water tank is in **Bay 1** on the first floor (Garage 1230). Search the Outliner for `research_tank` to select it.
- In the Outliner, pilot any of the 14 views under **FRB / Cameras**. Choose **Walking Lab**, **Robot treadmill**, **Fly Lab** or **Flight bench** for the two research volumes. Choose **Robot Garden** and **Mars Yard** for the two outdoor courses, or **Eigen Cafe** and **Cafe store** for the shop. The remaining cameras are **South**, **Entrance**, **Hayward approach**, **East doors**, **Forum** and **Atrium**. Play starts above the south approach with Unreal's default flying pawn.
- The building has 1,665 placed actors sharing 185 static meshes. Hide the roof and upper floors in the Outliner to expose lower levels. **FRB / Site** holds 339 optional landscape and plaza actors. Site collision is disabled. Both research courses are separate from that collection. Their collision is included in **FRB / L1 / outdoors**.
- Use the Static Mesh Editor's LOD selector for a single module. For a whole-scene comparison, run `r.ForceLOD 0`, `r.ForceLOD 1` or `r.ForceLOD 2` in the console. Restore automatic selection with `r.ForceLOD -1`. The building uses 2,511,600 / 369,486 / 177,184 triangles respectively. Native simple collision uses the kit's 7,143 placed convex hulls.
- Under **Content / FRB / Materials**, create a material instance to adjust tint, roughness, metallic response and available texture maps. Normal maps have the green channel flipped for Unreal. NormalScale controls the tangent-space X and Y strengths. Use **Asset Actions → Migrate** on the map or selected assets to bring them and their dependencies into another project.
- The two lift assemblies are static architectural models. The robots are static displays. The map includes dynamic lighting and 14 reference cameras. It does not simulate lift travel.

## Regenerate after editing the kit

The included native assets can be used on their own. To rebuild from [the recipe](../modules.json), run the following from this directory with Blender 5.2 and Unreal Engine 5.5.4. Set `UE_CMD` to the full path of your UnrealEditor-Cmd executable. The importer uses a fresh scratch project so existing map edits stay intact.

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

Check the report before copying the resulting `Content/FRB` into a new project with this directory's configuration. The staging FBXs are temporary. The conversion preserves module pivots and UVs, converts metres to centimetres, reflects the Y axis and negates yaw. Every placement label includes the zero-based recipe index.

## Verification

The checks reopen the map in separate headless editor sessions and test actor transforms, shared mesh references, local bounds, all three building LODs, material slots, texture settings and convex collision counts. They use the editor's null renderer. They do not test rendered lighting or a standalone game build.

Both [Unreal 5.5.4](Checks/UE5.5.4.json) and [Unreal 5.8.0](Checks/UE5.8.0.json) passed on Linux. The 5.8 check used the locally installed CARLA engine build with a separate project copy. The assets do not require CARLA.
