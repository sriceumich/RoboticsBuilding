# Surface and lighting sources

The scans and environment below retain their [CC0 terms](https://creativecommons.org/publicdomain/zero/1.0/). See the [Poly Haven license](https://polyhaven.com/license) and [ambientCG license](https://docs.ambientcg.com/license/). The model uses a selected architectural finish palette. These scans are representative of the intended materials. They were not sampled from the building.

| Material | Source | Use in the kit |
|---|---|---|
| Terrazzo | [Terrazzo Tiles](https://polyhaven.com/a/terrazzo_tiles) by Amal Kumar | Interior floor and atrium stair treads, lightened and desaturated |
| Oak | [Oak Veneer 01](https://polyhaven.com/a/oak_veneer_01) by Jenelle van Heerden | Joinery, desks, café chair legs and cab wall panels |
| Upholstery | [Poly Wool Herringbone](https://polyhaven.com/a/poly_wool_herringbone) by Rico Cilliers and colormass | Cushions and office chairs with material-specific tints |
| Wall finish | [White Plaster 02](https://polyhaven.com/a/white_plaster_02) by Rob Tuytel | Warm interior white with reduced contrast |
| Stone | [Granite Tile](https://polyhaven.com/a/granite_tile) by Charlotte Baglioni | Elevator floors |
| Metal | [Metal024](https://ambientcg.com/a/Metal024) by ambientCG, Lennart Demes | Neutralized for metal trim and cladding with reduced roughness variation |
| Mineral finish | [Plaster007](https://ambientcg.com/a/Plaster007) by ambientCG, Lennart Demes | Tinted base color for the podium, paving and context |
| Environment | [Kloofendal 48d Partly Cloudy Pure Sky](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky) by Greg Zaal and Jarod Guest | Packed HDR daylight in the Blender project. [Source and checksums](Sky.txt) |

The supplied JPEGs are the engine inputs. A name without a suffix denotes sRGB base color. The suffix `_n` denotes a tangent-space OpenGL normal. The `_mr` images use green for roughness and a white blue channel so that the glTF metallic factor controls metalness. Import both data maps as linear. The kit uses 1,024 px maps and a 2,048 px terrazzo base. Source scans were resampled for distribution. The UV repeats and normal strengths are adjustable in [geometry.py](../geometry.py).

The lobby display contains extruded letter outlines from DejaVu Sans Bold. See the [font notice](DejaVu.txt). The original kit's [license](../LICENSE) applies separately. No third-party furniture models are required.
