using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using FordRobotics;
using Object = UnityEngine.Object;

// Editor-only builder. The packaged Inspector and runtime behaviours need no importer.
public static class ExportFord
{
    const string Root = "Assets/FordRobotics";
    static string Stage => Environment.GetEnvironmentVariable("FORD_STAGE");
    static string Input(string filename) => Path.Combine(Stage, filename);
    static readonly Dictionary<string, Material> Materials = new();
    static readonly Dictionary<string, Texture2D> Textures = new();
    static readonly Dictionary<string, GameObject> Groups = new();
    static readonly Dictionary<string, GameObject> Parts = new();

#pragma warning disable 0649  // JsonUtility fills these tables.
    [Serializable] class StreamRef { public int offset, count, stride; }
    [Serializable] class Primitive { public StreamRef positions, normals, uv, tangents, indices; public string material; public bool twoSided; }
    [Serializable] class Model { public string name; public Primitive[] prims; }
    [Serializable] class Placement { public string name, group; public int mesh; public float[] xyz, quat; }
    [Serializable] class Source { public string file; public Model[] meshes; public Placement[] nodes; }
    [Serializable] class Hulls { public int[] parts; }
    [Serializable] class Finish
    {
        public string name, albedo, normal, orm, ao;
        public float[] tint, emission;
        public bool transparent, cutout;
        public float metal, roughness, scale, strength, cutoff;
    }
    [Serializable] class Zone
    {
        public string number, title;
        public Vector3 safe;
        public Vector2[] polygon;
        public int[] plan, roof;
        public FordRoomLayouts.Layout[] layouts;
    }
    [Serializable] class SwingLeaf { public int plan, roof; public float closedYaw; }
    [Serializable] class SwingPair
    {
        public string label;
        public float width;
        public Vector3 center;
        public SwingLeaf[] leaves;
    }
    [Serializable] class DoorSettings
    {
        public float openRadius, holdRadius, travelSeconds, holdSeconds;
        public SwingPair[] pairs;
    }
    [Serializable] class GlassPanel { public int plan, roof; public Vector3 closed, open; }
    [Serializable] class Partition
    {
        public Vector3 center;
        public float radius, travelSeconds, width, height, yaw;
        public GlassPanel[] panels;
    }
    [Serializable] class Package { public Partition partition; public DoorSettings doors; public Zone[] rooms; public Source[] scenes; public Finish[] materials; public Hulls[] hulls; public Placement[] roof; }
#pragma warning restore 0649

    static Texture2D Raw(string path)
    {
        var image = new Texture2D(2, 2, TextureFormat.RGBA32, false, true);
        if (!image.LoadImage(File.ReadAllBytes(Input(path)))) throw new InvalidDataException(path);
        return image;
    }

    static Texture2D Texture(string source, string kind, Finish f)
    {
        if (string.IsNullOrEmpty(source)) return null;
        string key = kind + "_" + Path.GetFileNameWithoutExtension(source);
        if (kind == "Mask") key += "_" + f.metal.ToString("0.####", System.Globalization.CultureInfo.InvariantCulture)
                                + "_" + f.roughness.ToString("0.####", System.Globalization.CultureInfo.InvariantCulture);
        if (Textures.TryGetValue(key, out var existing)) return existing;
        string path = Root + "/Textures/" + key + (kind == "Mask" ? ".png" : Path.GetExtension(source));
        if (kind == "Mask")
        {
            // Standard reads metallic from R, occlusion from G and smoothness from A.
            var raw = Raw(source);
            var img = new Texture2D(raw.width, raw.height, TextureFormat.RGBA32, false, true);
            var px = raw.GetPixels32();
            Object.DestroyImmediate(raw);
            for (int i = 0; i < px.Length; ++i)
            {
                var p = px[i];
                px[i] = new Color32((byte)Mathf.RoundToInt(p.b * f.metal), p.r, 0,
                                    (byte)Mathf.RoundToInt(255 - p.g * f.roughness));
            }
            img.SetPixels32(px);
            img.Apply();
            File.WriteAllBytes(path, img.EncodeToPNG());
            Object.DestroyImmediate(img);
        }
        else File.Copy(Input(source), path, true);
        AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceSynchronousImport);
        var ti = (TextureImporter)AssetImporter.GetAtPath(path);
        ti.textureType = kind == "Normal" ? TextureImporterType.NormalMap : TextureImporterType.Default;
        ti.alphaIsTransparency = f.cutout && kind == "Color";
        ti.sRGBTexture = kind == "Color";
        ti.maxTextureSize = 4096;
        ti.wrapMode = TextureWrapMode.Repeat;
        ti.filterMode = FilterMode.Trilinear;
        ti.anisoLevel = 8;
        ti.mipmapEnabled = true;
        ti.textureCompression = TextureImporterCompression.CompressedHQ;
        ti.SaveAndReimport();
        var tex = AssetDatabase.LoadAssetAtPath<Texture2D>(path);
        if (!tex) throw new Exception("Missing texture " + path);
        return Textures[key] = tex;
    }

    static void FinishAsset(Finish f)
    {
        var shader = Shader.Find("Standard");
        if (!shader) throw new Exception("Standard is missing");
        var color = new Color(f.tint[0], f.tint[1], f.tint[2], f.tint[3]).gamma;
        var mat = new Material(shader) { name = f.name, color = color, enableInstancing = true };
        mat.SetFloat("_Metallic", f.metal);
        mat.SetFloat("_Glossiness", 1 - f.roughness);
        if (f.cutout)
        {
            mat.SetFloat("_Mode", 1);
            mat.SetFloat("_Cutoff", f.cutoff);
            mat.SetOverrideTag("RenderType", "TransparentCutout");
            mat.EnableKeyword("_ALPHATEST_ON");
            mat.renderQueue = (int)RenderQueue.AlphaTest;
        }
        if (f.transparent)
        {
            mat.SetFloat("_Mode", 3);
            mat.SetOverrideTag("RenderType", "Transparent");
            mat.SetInt("_SrcBlend", (int)BlendMode.One);
            mat.SetInt("_DstBlend", (int)BlendMode.OneMinusSrcAlpha);
            mat.SetInt("_ZWrite", 0);
            mat.EnableKeyword("_ALPHAPREMULTIPLY_ON");
            mat.renderQueue = (int)RenderQueue.Transparent;
        }
        if (f.emission.Any(v => v > 0))
        {
            mat.EnableKeyword("_EMISSION");
            mat.SetColor("_EmissionColor", new Color(f.emission[0], f.emission[1], f.emission[2]).gamma);
            mat.globalIlluminationFlags = MaterialGlobalIlluminationFlags.BakedEmissive;
        }
        mat.mainTexture = Texture(f.albedo, "Color", f);
        if (!string.IsNullOrEmpty(f.normal))
        {
            mat.SetTexture("_BumpMap", Texture(f.normal, "Normal", f));
            mat.SetFloat("_BumpScale", f.scale);
            mat.EnableKeyword("_NORMALMAP");
        }
        var mask = Texture(f.orm, "Mask", f);
        if (mask)
        {
            mat.SetTexture("_MetallicGlossMap", mask);
            mat.SetFloat("_GlossMapScale", 1);
            mat.EnableKeyword("_METALLICGLOSSMAP");
        }
        if (!string.IsNullOrEmpty(f.ao))
        {
            var occlusion = f.orm == f.ao ? mask : Texture(f.ao, "Mask", f);
            mat.SetTexture("_OcclusionMap", occlusion);
            mat.SetFloat("_OcclusionStrength", f.strength);
        }
        AssetDatabase.CreateAsset(mat, Root + "/Materials/" + f.name + ".mat");
        Materials.Add(f.name, mat);
    }

    static BinaryReader Open(Source scene) => new BinaryReader(File.OpenRead(Input(scene.file)));
    static Vector3 Vector(BinaryReader b) => new Vector3(-b.ReadSingle(), b.ReadSingle(), b.ReadSingle());

    static Mesh MeshAsset(string key, BinaryReader b, Primitive[] prims, bool physics = false)
    {
        var count = prims.Sum(p => p.positions.count);
        var vertices = new Vector3[count];
        var normals = physics ? null : new Vector3[count];
        var tangents = physics ? null : new Vector4[count];
        var uv = physics ? null : new Vector2[count];
        var subsets = new List<int[]>();
        bool recalculate = false;
        int at = 0;
        foreach (var p in prims)
        {
            b.BaseStream.Position = p.positions.offset;
            for (int j = 0; j < p.positions.count; ++j) vertices[at+j] = Vector(b);
            if (!physics)
            {
                if (p.normals.count != p.positions.count || p.uv.count != p.positions.count)
                    throw new Exception(key + " has incomplete normals or UVs");
                b.BaseStream.Position = p.normals.offset;
                for (int j = 0; j < p.normals.count; ++j) normals[at+j] = Vector(b);
                b.BaseStream.Position = p.uv.offset;
                for (int j = 0; j < p.uv.count; ++j) uv[at+j] = new Vector2(b.ReadSingle(), 1 - b.ReadSingle());
                if (p.tangents.count != p.positions.count) recalculate = true;
                else
                {
                    b.BaseStream.Position = p.tangents.offset;
                    for (int j = 0; j < p.tangents.count; ++j)
                        tangents[at+j] = new Vector4(-b.ReadSingle(), b.ReadSingle(), b.ReadSingle(), b.ReadSingle());
                }
            }
            b.BaseStream.Position = p.indices.offset;
            var indices = new int[p.indices.count];
            for (int j = 0; j < indices.Length; ++j)
                indices[j] = at + (p.indices.stride == 4 ? b.ReadInt32() : b.ReadUInt16());
            for (int j = 0; j < indices.Length; j += 3)
                (indices[j+1],indices[j+2]) = (indices[j+2],indices[j+1]);
            // Standard culls back faces. Keep foliage visible from either side, including shadow passes.
            if (p.twoSided) indices = indices.Concat(indices.Reverse()).ToArray();
            subsets.Add(indices);
            at += p.positions.count;
        }
        var mesh = new Mesh {name = key, indexFormat = count > 65534 ? IndexFormat.UInt32 : IndexFormat.UInt16};
        mesh.vertices = vertices;
        if (physics) mesh.triangles = subsets.SelectMany(x => x).ToArray();
        else
        {
            mesh.normals = normals;
            mesh.uv = uv;
            mesh.subMeshCount = subsets.Count;
            for (int i = 0; i < subsets.Count; ++i) mesh.SetTriangles(subsets[i], i, false);
            if (recalculate) mesh.RecalculateTangents();
            else mesh.tangents = tangents;
        }
        mesh.RecalculateBounds();
        string dir = physics ? "/Collision/" : "/Meshes/";
        AssetDatabase.CreateAsset(mesh, Root + dir + key + ".asset");
        return mesh;
    }

    static Renderer AddRenderer(GameObject obj, Mesh mesh, Model model)
    {
        obj.AddComponent<MeshFilter>().sharedMesh = mesh;
        var rend = obj.AddComponent<MeshRenderer>();
        rend.sharedMaterials = model.prims.Select(p => Materials[p.material]).ToArray();
        return rend;
    }

    static GameObject Save(GameObject instance, string path)
    {
        var saved = PrefabUtility.SaveAsPrefabAsset(instance, Root + "/" + path + ".prefab", out bool ok);
        Object.DestroyImmediate(instance);
        if (!ok || saved == null) throw new Exception("Couldn't save " + path);
        return saved;
    }

    static void Pieces(Package data)
    {
        var readers = data.scenes.Select(Open).ToArray();
        try
        {
            for (int i = 0; i < data.scenes[0].meshes.Length; ++i)
            {
                string key = data.scenes[0].meshes[i].name;
                var obj = new GameObject(key);
                var lod = obj.AddComponent<LODGroup>();
                var levels = new LOD[3];
                float[] thresholds = { .034f, .011f, .00001f };
                for (int l = 0; l < 3; ++l)
                {
                    var part = data.scenes[l].meshes[i];
                    var child = new GameObject("LOD" + l);
                    child.transform.SetParent(obj.transform, false);
                    var mesh = MeshAsset(key + "_LOD" + l, readers[l], part.prims);
                    levels[l] = new LOD(thresholds[l], new[]{ AddRenderer(child, mesh, part) });
                }
                lod.SetLODs(levels);
                lod.RecalculateBounds();
                var proxies = data.hulls[i].parts;
                if (proxies.Length > 0)
                {
                    // One static collision mesh per reusable piece, including all original hull faces.
                    var tris = proxies.SelectMany(j => data.scenes[3].meshes[j].prims).ToArray();
                    var collider = obj.AddComponent<MeshCollider>();
                    collider.sharedMesh = MeshAsset(key + "_hulls", readers[3], tris, true);
                }
                Parts[key] = Save(obj, "Pieces/" + key);
            }
            foreach (var part in data.scenes[4].meshes)
            {
                var obj = new GameObject(part.name);
                var mesh = MeshAsset("Site_" + part.name, readers[4], part.prims);
                AddRenderer(obj, mesh, part);
                if (part.name == "Hayward_plaza") obj.AddComponent<MeshCollider>().sharedMesh = mesh;
                Parts["plot/" + part.name] = Save(obj, "Landscape/" + part.name);
            }
        }
        finally { foreach (var stream in readers) stream.Dispose(); }
    }

    static GameObject Assemble(Source src, bool site, Placement[] alternate = null, Zone[] rooms = null, DoorSettings doors = null, Partition partition = null)
    {
        Groups.Clear();
        var root = new GameObject(site ? "HaywardSite" : alternate == null ? "FordRobotics" : "FordRoboticsRoofHeight");
        var objects = new List<Transform>();
        foreach (var row in alternate ?? src.nodes)
        {
            var parent = root;
            string pathname = "";
            foreach (string label in row.group.Split(new[]{'/'}, StringSplitOptions.RemoveEmptyEntries))
            {
                pathname += "/" + label;
                if (!Groups.TryGetValue(pathname, out var group))
                {
                    group = new GameObject(label);
                    group.transform.SetParent(parent.transform, false);
                    Groups[pathname] = group;
                }
                parent = group;
            }
            GameObject clone;
            if (row.mesh < 0)
            {
                clone = new GameObject(row.name);
                clone.transform.SetParent(parent.transform, false);
            }
            else
            {
                string key = (site ? "plot/" : "") + src.meshes[row.mesh].name;
                clone = (GameObject)PrefabUtility.InstantiatePrefab(Parts[key],parent.transform);
                clone.name = row.name;
            }
            objects.Add(clone.transform);
            clone.transform.localPosition = new Vector3(-row.xyz[0], row.xyz[1], row.xyz[2]);
            clone.transform.localRotation = new Quaternion(row.quat[0], -row.quat[1], -row.quat[2], row.quat[3]);
            if (row.mesh >= 0)
            {
                PrefabUtility.RecordPrefabInstancePropertyModifications(clone);
                PrefabUtility.RecordPrefabInstancePropertyModifications(clone.transform);
            }
        }
        if (!site)
        {
            WireLifts(root);
            WireSwingDoors(root, doors, objects, alternate != null);
            WirePartition(root, partition, objects, alternate != null);
            root.AddComponent<FordRoomLayouts>().rooms = rooms.Select(r => new FordRoomLayouts.Room
            {
                number = r.number, title = r.title, polygon = r.polygon, safe = r.safe, layouts = r.layouts,
                pieces = (alternate == null ? r.plan : r.roof).Select(i => objects[i]).ToArray()
            }).ToArray();
        }
        return Save(root, root.name);
    }

    static void WirePartition(GameObject root, Partition settings, List<Transform> objects, bool taller)
    {
        var wall = root.AddComponent<FordSlidingPartition>();
        wall.center = settings.center;
        wall.yaw = settings.yaw;
        wall.width = settings.width;
        wall.height = settings.height;
        wall.radius = settings.radius;
        wall.travelSeconds = settings.travelSeconds;
        wall.panels = settings.panels.Select(p =>
        {
            var pivot = objects[taller ? p.roof : p.plan];
            var body = pivot.gameObject.AddComponent<Rigidbody>();
            body.isKinematic = true;
            body.useGravity = false;
            return new FordSlidingPartition.Panel { pivot = pivot, closed = p.closed, open = p.open };
        }).ToArray();
    }

    static void WireSwingDoors(GameObject root, DoorSettings settings, List<Transform> objects, bool taller)
    {
        var controller = root.AddComponent<FordSwingDoors>();
        controller.openRadius = settings.openRadius;
        controller.holdRadius = settings.holdRadius;
        controller.holdSeconds = settings.holdSeconds;
        controller.travelSeconds = settings.travelSeconds;
        FordSwingDoors.Leaf Leaf(SwingLeaf row)
        {
            var pivot = objects[taller ? row.roof : row.plan];
            var body = pivot.gameObject.AddComponent<Rigidbody>();
            body.isKinematic = true;
            body.useGravity = false;
            return new FordSwingDoors.Leaf { hinge = pivot, closedYaw = row.closedYaw };
        }
        controller.pairs = settings.pairs.Select(p => new FordSwingDoors.Pair {
            label = p.label, width = p.width, center = p.center,
            leaves = p.leaves.Select(Leaf).ToArray()
        }).ToArray();
    }

    static void WireLifts(GameObject root)
    {
        var parts = root.GetComponentsInChildren<LODGroup>().Select(p => p.transform).ToArray();
        Transform Piece(string module) => parts.Single(t => t.name.EndsWith("_" + module, StringComparison.Ordinal));
        Transform Door(Transform floor, string module) => parts.Single(t =>
            t.name.EndsWith("_" + module, StringComparison.Ordinal) && Vector3.Distance(floor.position,t.position) < .7f);
        FordLiftSystem.Bank Setup(string label, float depth)
        {
            string prefix = "lift_" + label.ToLowerInvariant();
            var car = Piece(prefix + "_car");
            var floors = Enumerable.Range(1,4).Select(i => Piece(prefix + "_landing_" + i)).ToArray();
            var bank = new FordLiftSystem.Bank {
                label = label, car = car, landings = floors, depth = depth,
                initialFloor = 1 + Array.FindIndex(floors, f => Vector3.Distance(car.position,f.position) < .05f),
                left = floors.Select(f => Door(f,"lift_door_left")).ToArray(),
                right = floors.Select(f => Door(f,"lift_door_right")).ToArray(),
                cabLeft = Door(car,"lift_cab_door_left"), cabRight = Door(car,"lift_cab_door_right")
            };
            foreach (var t in bank.left.Concat(bank.right).Concat(new[] {car, bank.cabLeft, bank.cabRight}))
            {
                var body = t.gameObject.AddComponent<Rigidbody>();
                body.isKinematic = true;
                body.useGravity = false;
            }
            LightRoom(label + " elevator", car.TransformPoint(0, 2.45f, -depth * .5f), 3.4f, .64f).SetParent(car,true);
            return bank;
        }
        root.AddComponent<FordLiftSystem>().banks = new[]{Setup("South",2.78f),Setup("North",3.54f)};
    }

    static void CameraView(string name, Vector3 position, Vector3 target, float fov, bool main)
    {
        var camera = new GameObject(name).AddComponent<Camera>();
        camera.transform.position = position;
        camera.transform.LookAt(target);
        camera.fieldOfView = fov;
        camera.nearClipPlane = main ? .3f : .05f;
        camera.farClipPlane = 1000;
        camera.enabled = main;
        camera.allowHDR = true;
        if (main) camera.tag = "MainCamera";
    }

    static Transform LightRoom(string room, Vector3 centre, float radius, float intensity)
    {
        var light = new GameObject(room + " Fill").AddComponent<Light>();
        light.transform.position = centre;
        light.type = LightType.Point;
        light.color = new Color(1f,.948f,.873f);
        light.intensity = intensity;
        light.range = radius;
        light.shadows = LightShadows.None;
        return light.transform;
    }

    static void Showcase(Package data)
    {
        var building = Assemble(data.scenes[0],false,rooms:data.rooms,doors:data.doors,partition:data.partition);
        var site = Assemble(data.scenes[4],true);
        var taller = Assemble(data.scenes[0],false,data.roof,data.rooms,data.doors,data.partition);
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
        var baseline = (GameObject)PrefabUtility.InstantiatePrefab(building);
        var walker = new GameObject("Walk and Ride");
        var controller = walker.AddComponent<CharacterController>();
        controller.height = 1.74f;
        controller.radius = .245f;
        controller.center = Vector3.up * .87f;
        controller.skinWidth = .016f;
        controller.minMoveDistance = 0;
        controller.stepOffset = .30f;
        var player = walker.AddComponent<FordWalk>();
        void Connect(GameObject buildingObject)
        {
            player.lifts = buildingObject.GetComponent<FordLiftSystem>();
            player.layouts = buildingObject.GetComponent<FordRoomLayouts>();
            player.partition = buildingObject.GetComponent<FordSlidingPartition>();
            player.entrance = buildingObject.transform.Find("Entrance");
            player.transform.position = player.lifts.banks[0].Lobby(1);
        }
        Connect(baseline);
        PrefabUtility.InstantiatePrefab(site);
        var sun = new GameObject("Afternoon").AddComponent<Light>();
        sun.type = LightType.Directional;
        sun.shadows = LightShadows.Soft;
        sun.intensity = 1.28f;
        sun.color = new Color(1f,.945f,.865f);
        sun.transform.rotation = Quaternion.LookRotation(new Vector3(-.59f,-.85f,-.79f));
        RenderSettings.sun = sun;
        RenderSettings.ambientMode = AmbientMode.Trilight;
        RenderSettings.ambientSkyColor = new Color(.86f,.92f,1);
        RenderSettings.ambientEquatorColor = new Color(.68f,.71f,.75f);
        RenderSettings.ambientGroundColor = new Color(.58f,.56f,.53f);
        var sky = new Material(Shader.Find("Skybox/Procedural"));
        sky.SetFloat("_AtmosphereThickness",.78f);
        sky.SetColor("_GroundColor",new Color(.55f,.57f,.61f));
        AssetDatabase.CreateAsset(sky,Root+"/Materials/Daylight.mat");
        RenderSettings.skybox = sky;
        RenderSettings.reflectionIntensity = .76f;
        CameraView("South",new Vector3(-94,61,131),new Vector3(-30,6,-6),30,true);
        CameraView("Atrium",new Vector3(-1.56f,1.6f,18.34f),new Vector3(-16.74f,4.35f,10.02f),55,false);
        CameraView("Portal",new Vector3(-108,4.3f,50),new Vector3(-47,8.3f,2),39,false);
        CameraView("Eigen",new Vector3(-8.36f,1.61f,12.92f),new Vector3(-8.11f,1.61f,19.78f),53,false);
        CameraView("Coffee Station",new Vector3(-16.48f,1.57f,16.03f),new Vector3(-12.2f,1.64f,19.57f),45.773f,false);
        CameraView("Eigen Market",new Vector3(-9.53f,1.46f,18.32f),new Vector3(-11.41f,1.21f,20.83f),61.05406f,false);
        CameraView("Window Study Counter",new Vector3(-26.68f,1.49f,17.1f),new Vector3(-19.27f,1.07f,20.34f),44.72733f,false);
        CameraView("MABEL",new Vector3(-31.04f,1.4f,4.54f),new Vector3(-28,1.083f,6),49.38312f,false);
        CameraView("Robots",new Vector3(-1.04f,1.02f,1.22f),new Vector3(-1,.56f,-1.27f),56.85810f,false);
        CameraView("Room 1060",new Vector3(-37.91f,3.1f,-1.35f),new Vector3(-47.6f,1.08f,-8.2f),48.21061f,false);
        var entry = data.doors.pairs.Single(p => p.label == "walk_atrium").center;
        CameraView("Walk Entry",new Vector3(-12.97f,1.53f,3.34f),new Vector3(-9.13f,1.34f,1.94f),43.142108f,false);
        CameraView("Robot Glass",new Vector3(-6.07f,1.42f,8.66f),new Vector3(-5.22f,1.25f,6.94f),29.499500f,false);
        CameraView("Blinds",new Vector3(-25.39f,6.7f,-30.99f),new Vector3(-25.91f,6.8f,-33.92f),51.282012f,false);
        CameraView("Tracks",new Vector3(-31.65f,1.62f,-25.13f),new Vector3(-29.12f,0.77f,-26.87f),45.782624f,false);
        CameraView("RC Pair",new Vector3(2.234f,0.775f,1.197f),new Vector3(2.556f,0.138f,-0.218f),24.192589f,false);
        CameraView("Storage Doors",new Vector3(-8.03f,1.6f,-8.26f),new Vector3(-7.15f,1.33f,-12.71f),47.924978f,false);
        CameraView("Commons Stair",new Vector3(-34.57f,6.68f,-26.31f),new Vector3(-30.4f,7.41f,-23.55f),67.419332f,false);
        CameraView("Glass Partition",new Vector3(7.934f,1.44f,7.6f),new Vector3(4.413f,1.51f,4.861f),57.411267f,false);
        CameraView("Marsh",new Vector3(-18.37f,3.12f,-25.28f),new Vector3(-21.07f,1.22f,-29.56f),64.897848f,false);
        CameraView("McNeil",new Vector3(-3.85f,1.36f,-1.32f),new Vector3(-0.13f,2.55f,-6.4f),62.608247f,false);
        CameraView("Workshop",new Vector3(-0.46f,1.58f,-12.91f),new Vector3(1.4f,1.204f,-13.6f),47.057932f,false);
        CameraView("Road Course",new Vector3(4.359f,4.71f,9.504f),new Vector3(5.026f,0.001f,8.68f),49.639870f,false);
        CameraView("Walk Lab",new Vector3(-4.56f,1.21f,1.84f),new Vector3(-.58f,.93f,-3.2f),51,false);
        CameraView("Fly Lab",new Vector3(3.46f,1.54f,8.71f),new Vector3(9.7f,1.41f,6.63f),59,false);
        CameraView("Fly Office",new Vector3(10.14f,1.57f,14f),new Vector3(11.03f,1.32f,7.56f),54,false);
        CameraView("Flight Shaft",new Vector3(5f,1.56f,8.08f),new Vector3(8.42f,9.6f,7.87f),96,false);
        CameraView("Treadmill",new Vector3(2.4f,1.47f,-4),new Vector3(.06f,.85f,-6.54f),38,false);
        CameraView("Robot Garden",new Vector3(6,1.7f,-10.9f),new Vector3(12.95f,.67f,-12.50f),58,false);
        // 24.48 mm on a 36 mm sensor, cropped to the campus photo's 40:21 aspect.
        CameraView("West Facade",new Vector3(15.01f,11.65f,-47.96f),new Vector3(3.76f,4.07f,-12),42.21611f,false);
        CameraView("Mars Yard",new Vector3(-109,2.6f,-12),new Vector3(-89.5f,1.68f,-24.5f),37,false);
        CameraView("Front",new Vector3(16,1.73f,31),new Vector3(2,3.76f,19),45,false);
        CameraView("East Doors",new Vector3(-81,1.75f,10),new Vector3(-60,3.89f,-1.48f),42,false);
        CameraView("Forum",new Vector3(-33.3f,1.57f,8.42f),new Vector3(-14.6f,5.68f,10.87f),48,false);
        // Broad downlights cover the rows in 1050 and 1060.
        foreach (float x in new[] {-29.8f, -34.15f, -40.5f, -47.0f, -53.5f})
            foreach (float z in new[] {-4.05f, -10.34f})
            {
                var fixture = LightRoom("Classroom",new Vector3(x,4.32f,z),8.8f,.75f);
                var lamp = fixture.GetComponent<Light>();
                lamp.type = LightType.Spot;
                fixture.rotation = Quaternion.Euler(90,0,0);
                lamp.spotAngle = 116;
                lamp.innerSpotAngle = 64;
            }
        LightRoom("MABEL",new Vector3(-28.36f,2.114f,6),2.9f,.68f);
        LightRoom("Eigen",new Vector3(-6.06f,2.73f,21.04f),5.1f,.56f);
        LightRoom("Kiosk",new Vector3(-10.34f,2.72f,19.84f),4.1f,.67f);
        LightRoom("Coffee Station",new Vector3(-13.46f,2.26f,19.97f),3.4f,.53f);
        LightRoom("Robot Glass",new Vector3(-5.92f,3.12f,8.19f),4.25f,.57f);
        LightRoom("Storage",new Vector3(-7.16f,3.15f,-10.24f),5.05f,.61f);
        LightRoom("Tracks",new Vector3(-29.52f,3.64f,-25.73f),6.25f,.72f);
        LightRoom("Commons Stair",new Vector3(-31.22f,9.63f,-22.36f),6.3f,.68f);
        LightRoom("Walk Entry",entry + new Vector3(-1.75f,2.68f,-.35f),4.85f,.68f);
        LightRoom("Robot test area",new Vector3(-1.12f,3.21f,.33f),5.2f,.57f);
        LightRoom("Walk Lab",new Vector3(-.53f,3.4f,-3.82f),7.6f,.6f);
        LightRoom("Fly Lab",new Vector3(8.6f,4.5f,8.12f),8.8f,.63f);
        LightRoom("Fly Office",new Vector3(11.4f,2.55f,12.72f),5.9f,.57f);
        LightRoom("Flight Shaft",new Vector3(8.22f,10.9f,8.65f),9.2f,.54f);
        if (!EditorSceneManager.SaveScene(scene, Root + "/Showcase.unity")) throw new Exception("Scene save failed");

        // Separate scenes keep inactive collision, NavMesh sources and lighting out of each other's layout.
        Object.DestroyImmediate(baseline);
        Connect((GameObject)PrefabUtility.InstantiatePrefab(taller));
        LightRoom("Upper Flight",new Vector3(8.22f,16.03f,8.65f),7.1f,.46f);
        var south = Camera.main;
        south.tag = "Untagged";
        south.enabled = false;
        var shaft = GameObject.Find("Flight Shaft").GetComponent<Camera>();
        shaft.tag = "MainCamera";
        shaft.enabled = true;
        if (!EditorSceneManager.SaveScene(scene, Root + "/RoofHeight.unity")) throw new Exception("Alternate save failed");
    }

    public static void Run()
    {
        if (AssetDatabase.IsValidFolder(Root + "/Meshes")) throw new InvalidOperationException("Use a fresh scratch project");
        var data = JsonUtility.FromJson<Package>(File.ReadAllText(Input("table.json")));
        EditorSettings.serializationMode = SerializationMode.ForceBinary;
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
        foreach (string dir in new[]{"Meshes", "Collision", "Materials", "Textures", "Pieces", "Landscape"})
            Directory.CreateDirectory(Root + "/" + dir);
        var notices = Input("notices");
        foreach (var file in Directory.EnumerateFiles(notices, "*.txt", SearchOption.AllDirectories))
            File.Copy(file, Path.Combine(Root, Path.GetRelativePath(notices, file)));
        AssetDatabase.Refresh();
        foreach (var finish in data.materials) FinishAsset(finish);
        Debug.Log("FRB materials " + Materials.Count);
        Pieces(data);
        Debug.Log("FRB modules " + Parts.Count);
        Showcase(data);
        AssetDatabase.SaveAssets();
        var options = new UnityEditor.AssetPackage.ExportPackageParameters(
            Root, Input("FordRobotics.unitypackage"), "", ExportPackageOptions.Recurse);
        UnityEditor.AssetPackage.Package.Export(options);
        Debug.Log("FRB package exported");
    }
}
