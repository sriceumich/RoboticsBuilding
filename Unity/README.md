# Ford Robotics Building in Unity

Sean Rice · University of Michigan · [Usage and license](../LICENSE) · [How to cite](../README.md#how-to-cite)

Import [FordRobotics.unitypackage](FordRobotics.unitypackage) into a **Built-In Render Pipeline** project using **Assets → Import Package → Custom Package**. Select the entire package and open one of the scenes in `Assets/FordRobotics/`.

If you use the kit in your work, please credit Sean Rice, University of Michigan. The [license](../LICENSE) includes additional permission for University of Michigan use. After import, you’ll find the suggested credit in `ATTRIBUTION.txt`, the full terms in `LICENSE.txt` and the citation in `CITATION.txt`. The `Textures` folder includes the [source credits](../textures/SOURCES.md) as `SOURCES.txt` alongside the font and material notices.

| Scene | Building prefab | Fly Lab | Opening camera |
|---|---|---|---|
| `Showcase.unity` | `FordRobotics.prefab` | Three storeys with 13.78 m from the ground floor to the slab under office 4020 | South |
| `RoofHeight.unity` | `FordRoboticsRoofHeight.prefab` | Four storeys with 18.20 m from the ground floor to the underside of the roof | Flight Shaft |

Both scenes include the glass-fronted control office (1002) beside the Fly Lab (1010). Expand `L1/control_1002` in the Hierarchy to edit the desks, equipment rack and overhead services. The two scenes share the same library of parts. Use one scene or building prefab at a time so that the two layouts and their colliders don’t overlap.

To switch views, disable the active camera component and enable a camera from the table. Leave the camera GameObjects enabled.

| Area | Cameras |
|---|---|
| Hayward Street | South, Front, Portal, East Doors |
| Atrium | Atrium, Forum, Window Study Counter |
| Eigen Café | Eigen, Eigen Market, Coffee Station |
| Walk Lab | Walk Lab, Treadmill |
| Fly Lab | Fly Lab, Fly Office, Flight Shaft |
| Outdoor testing | West Facade, Robot Garden, Mars Yard |

| [Inside the market](eigen_market.png) | [Self-service counter](coffee_station.png) |
|---|---|
| ![Coolers and checkout](eigen_market.png) | ![Brewers and microwaves on the atrium side](coffee_station.png) |

![Chairs facing the windows along the continuous study counter](window_study_counter.png)

In the Hierarchy, expand `L1/eigen` to edit the market and coffee station. Expand `L1/eigen_windows` for the 20 worktop sections, 40 chairs and six removable study sets along the glass. The white worktop sits 0.759 m above the floor.

![Robot Garden and the west side of the building in Unity](west_facade.png)

Choose **West Facade** for the view along the curved wall. Set the Game view to 40:21 to match the image above. Choose **Robot Garden** to inspect the course from ground level.

| [Fly Lab](fly_lab.png) | [Fly Lab office](fly_office.png) |
|---|---|
| ![Inside the flight room](fly_lab.png) | ![Control office](fly_office.png) |
| [Three-storey shaft](flight_shaft.png) | [Roof-height shaft](roof_height.png) |
| ![View up toward the fourth-floor slab](flight_shaft.png) | ![View up to the roof deck from the same camera](roof_height.png) |

The research water tank is in **Bay 1** on the first floor (Garage 1230). Search the Hierarchy for `research_tank` to select it.

## Reuse the kit

- Place your chosen building prefab at the origin. Place `HaywardSite.prefab` at the same transform for landscaping. One Unity unit represents one metre. The glTF coordinates map to Unity as `(-x, y, z)`.
- Expand the building hierarchy by storey and trade. Each placement links to a reusable prefab in `Pieces/`. Edit one prefab to update all matching placements, or override a single instance. The standalone landscape modules are under `Landscape/`.
- Each building piece has a three-level `LODGroup`. Use `LODGroup.ForceLOD(0)` for a close-up, `ForceLOD(2)` for the coarsest mesh and `ForceLOD(-1)` to restore automatic switching.
- The two outdoor test areas, the café and the lab equipment stay in the building prefab. The laboratory robots and treadmill are static models.
- Static `MeshCollider` shapes combine the source hull faces per piece, independently of visual LOD. Use the `Entrance` transform as a spawn reference. Lift cars and shafts are geometry. Supply your own movement and lift controls.
- The package uses Unity meshes, textures and Standard materials, with no runtime scripts or glTF importer dependency. Standard uses metallic in red and smoothness in alpha. URP and HDRP projects require material conversion.

These counts include both outdoor courses and exclude the optional landscape prefab.

| Layout | Placements | LOD0 triangles | LOD1 triangles | LOD2 triangles | Mesh colliders |
|---|---:|---:|---:|---:|---:|
| Showcase | 1,766 | 2,804,564 | 408,848 | 189,924 | 1,424 |
| Roof height | 1,762 | 2,757,192 | 408,192 | 189,832 | 1,420 |

## Rebuild and verify

Use Python 3.10+ and a licensed Unity 6000.6.10f1 editor with a graphics device. From the repository root run the following command with your editor path.

```sh
python3 Unity/Source/build_unity.py --editor "/path/to/Unity"
```

Use `--output /path/to/results` to keep a separate build. The builder reads the five root GLBs, the alternate placements in `variants/roof_height.json` and the navigation targets in `engine_check.json`. It creates an isolated producer project, exports the package, imports it into a second empty project and reopens both scenes before testing. New exports get fresh Unity asset GUIDs. For a scene with existing overrides, keep the original package or migrate in a separate project.

For a smaller download, add `--compact` with 7-Zip installed. The builder recompresses the outer gzip stream and checks that the uncompressed archive is identical before opening it in Unity.

[Verification results](verification.json) cover both scenes. The checks compare prefab links, world transforms, mesh detail levels and material bindings. They also compare every imported notice byte for byte with its source file. Physics rays at Unity X = 7.5 m and Z = 8 m measure the distance from the floor to the first overhead collider. Both scenes passed all 24 navigation routes, including the market, window counter and separate destinations for 1002 and 1010. The temporary NavMesh bake uses a 0.25 m agent radius, 1.7 m height, 0.35 m climb and 0.06 m voxel size. Bake your own navigation data for your project’s agents.

[South elevation](showcase.png) · [Atrium](atrium.png) · [Entrance](portal.png) · [Eigen Café](eigen.png) · [Walk Lab](walk_lab.png) · [Robot Garden](robot_garden.png)
