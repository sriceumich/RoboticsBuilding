# Ford Robotics Building in Unity

Import [FordRobotics.unitypackage](FordRobotics.unitypackage) into a **Built-In Render Pipeline** project using **Assets → Import Package → Custom Package**. Select the entire package and open `Assets/FordRobotics/Showcase.unity`. The scene opens in daylight at **South**. To switch views, disable the active camera component and enable a camera from the table. Leave the camera GameObjects enabled.

| Area | Cameras |
|---|---|
| Hayward Street | South, Front, Portal, East Doors |
| Atrium and retail | Atrium, Forum, Eigen, Coolers |
| First-floor labs | Walk Lab, Treadmill, Fly Lab |
| Outdoor testing | Robot Garden, Mars Yard |

![South elevation in Unity](showcase.png)

The research water tank is in **Bay 1** on the first floor (Garage 1230). Search the Hierarchy for `research_tank` to select it.

## Reuse the kit

- Place `FordRobotics.prefab` at the origin. Place `HaywardSite.prefab` at the same transform for landscaping. One Unity unit represents one metre. The glTF coordinates map to Unity as `(-x, y, z)`.
- Expand the building hierarchy by storey and trade. Each placement links to a reusable prefab in `Pieces/`. Edit one prefab to update all matching placements, or override a single instance. The standalone landscape modules are under `Landscape/`.
- Each building piece has a three-level `LODGroup`. Use `LODGroup.ForceLOD(0)` for a close-up, `ForceLOD(2)` for the coarsest mesh and `ForceLOD(-1)` to restore automatic switching. The full assembly has 2,511,600, 369,486 and 177,184 triangles at those three levels, including the two test courses and excluding the optional landscape prefab.
- The two outdoor test areas, the café and the lab equipment stay in the building prefab. The laboratory robots and treadmill are static models.
- Static `MeshCollider` shapes combine the source hull faces per piece, independently of visual LOD. Use the `Entrance` transform as a spawn reference. Lift cars and shafts are geometry. Supply your own movement and lift controls.
- The package uses Unity meshes, textures and Standard materials, with no runtime scripts or glTF importer dependency. Standard uses metallic in red and smoothness in alpha. URP and HDRP projects require material conversion.

## Rebuild and verify

Use Python 3.10+ and a licensed Unity 6000.6.10f1 editor with a graphics device. From the repository root run the following command with your editor path.

```sh
python3 Unity/Source/build_unity.py --editor "/path/to/Unity"
```

Use `--output /path/to/results` to keep a separate build. The builder reads the five root GLBs and the navigation targets in `engine_check.json`. It creates an isolated producer project, exports the package, imports it into a second empty project and reopens the consumer before testing. New exports get fresh Unity asset GUIDs. For a scene with existing overrides, keep the original package or migrate in a separate project.

[Verification results](verification.json) include file hashes, prefab and LOD checks, material bindings and complete paths from the entrance to the 21 test destinations. The test bakes a temporary NavMesh from the full extent of the building and test-course colliders using a 0.25 m agent radius, 1.7 m height, 0.35 m climb and 0.06 m voxel size. A project can bake its own navigation data for its actual agents.

[Atrium](atrium.png) · [Entrance](portal.png) · [Eigen Café](eigen.png) · [Walk Lab](walk_lab.png) · [Robot Garden](robot_garden.png)
