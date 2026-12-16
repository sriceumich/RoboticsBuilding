# Campus planting

The kit includes seven self-contained GLBs from the standard Anchor flora library. They use metres and a Y-up coordinate system. Place the origin on the soil surface so the root flares sit naturally below grade. The species and their distribution are illustrative.

| Plant | Mesh | Source detail | Triangles |
|---|---|---|---:|
| Norway spruce | [spruce.glb](spruce.glb) | LOD2 | 37,503 |
| Norway maple | [maple.glb](maple.glb) | LOD1 | 57,842 |
| Silver birch | [birch.glb](birch.glb) | LOD2 | 29,478 |
| Common boxwood | [boxwood.glb](boxwood.glb) | LOD2 | 17,676 |
| Common lilac | [lilac.glb](lilac.glb) | LOD2 | 8,204 |
| Tufted hair-grass, mature | [hairgrass.glb](hairgrass.glb) | LOD2 | 1,269 |
| Tufted hair-grass, ripe | [ripe.glb](ripe.glb) | LOD2 | 1,278 |

The [source record](sources.json) lists the Anchor asset IDs, generator credits, source and output hashes, and level of detail. The meshes retain the original UVs, leaf cutouts and material normal maps. Large opaque bark textures use smaller mip levels. The leaf materials are double-sided with a 0.4 alpha cutoff. The included models are static and need no external shader.

To regenerate these seven files from a local copy of the original standard library, run the following command from the project root. The script reads geometry from the named FBX levels and the matching materials and textures from each source GLB. The supplied files were built with Blender 5.2.4.

```sh
blender -b --factory-startup -t 1 --python-exit-code 1 -P prepare_plants.py -- /path/to/library/nature
```

Please see the [project license](../LICENSE) and [citation](../README.md#how-to-cite) for usage and credit.

The command uses one worker for repeatable tangent calculation. The packaged files were generated with parallel workers. When comparing regenerated assets, allow a tolerance of 0.000005 in the bark tangent vectors. Vertex positions, normals, UVs, indices and embedded images matched exactly in repeated exports. The hashes in [sources.json](sources.json) identify the particular files included in that export.

The source grass meshes taper some blades to a point. The exporter removes zero-area triangles at those tips so the authoring and runtime tools agree on the mesh counts.
