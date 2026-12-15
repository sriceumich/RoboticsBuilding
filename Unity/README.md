# Ford Robotics Building in Unity

Import [FordRobotics.unitypackage](FordRobotics.unitypackage) into a **Built-In Render Pipeline** project using **Assets → Import Package → Custom Package**. Select the entire package and open `Assets/FordRobotics/Showcase.unity`. The scene contains a daylight setup and three camera positions. Disable **South** and enable **Atrium** or **Portal** to switch views.

![South elevation in Unity](showcase.png)

## Reuse the kit

- Place `FordRobotics.prefab` at the origin. Place `HaywardSite.prefab` at the same transform for landscaping. One Unity unit represents one metre. The glTF coordinates map to Unity as `(-x, y, z)`.
- Expand the building hierarchy by storey and trade. Each placement links to a reusable prefab in `Pieces/`. Edit one prefab to update all matching placements, or override a single instance. The standalone landscape modules are under `Landscape/`.
- Each building piece has a three-level `LODGroup`. Use `LODGroup.ForceLOD(0)` for a close-up, `ForceLOD(2)` for the coarsest mesh and `ForceLOD(-1)` to restore automatic switching. The full assembly has 2,251,192, 309,556 and 156,236 triangles at those three levels, excluding the site.
- Static `MeshCollider` shapes combine the source hull faces per piece, independently of visual LOD. Use the `Entrance` transform as a spawn reference. Lift cars and shafts are geometry. Supply your own movement and lift controls.
- The package uses Unity meshes, textures and Standard materials, with no runtime scripts or glTF importer dependency. Standard uses metallic in red and smoothness in alpha. URP and HDRP projects require material conversion.

## Rebuild and verify

Use Python 3.10+ and a licensed Unity 6000.6.10f1 editor with a graphics device. From the repository root run the following command with your editor path.

```sh
python3 Unity/Source/build_unity.py --editor "/path/to/Unity"
```

Use `--output /path/to/results` to keep a separate build. The builder reads the five root GLBs and the navigation targets in `engine_check.json`. It creates an isolated producer project, exports the package, imports it into a second empty project and reopens the consumer before testing. New exports get fresh Unity asset GUIDs. For a scene with existing overrides, keep the original package or migrate in a separate project.

[Verification results](verification.json) include file hashes, prefab and LOD checks, material bindings and complete paths from the entrance to the 16 test destinations. The test bakes a temporary NavMesh from the building colliders using a 0.25 m agent radius, 1.7 m height, 0.35 m climb and 0.06 m voxel size. A project can bake its own navigation data for its actual agents.

[Interior camera](atrium.png) · [Entrance camera](portal.png)
