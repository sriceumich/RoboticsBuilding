using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.AI;
using UnityEngine.Rendering;
using FordRobotics;
using NavBuilder = UnityEngine.AI.NavMeshBuilder;

// Runs only in the empty consumer project. No source meshes or builder files are present.
public static class CheckFord
{
    const string Root = "Assets/FordRobotics";
    static string Input(string filename) => Path.Combine(Environment.GetEnvironmentVariable("FORD_STAGE"),filename);
    static void Require(bool test, string msg)
    {
        if (!test) throw new InvalidDataException(msg);
    }

#pragma warning disable 0649
    [Serializable] class Target { public string name; public float[] xyz; }
    [Serializable] class Placement { public string name, group, module; public float[] xyz, quat; }
    [Serializable] class Cutout { public string name; public float cutoff; }
    [Serializable] class Expected
    {
        public int[] triangles;
        public int slidingPanels, doorPairs, roomCount, layoutCount, movablePieces;
        public int instances, pieces, colliders, hulls, materials, albedos, normalMaps, metallicSmoothnessMaps;
        public float[] start;
        public Target[] targets;
        public Placement[] layout;
        public int sitePlacements, siteTriangles;
        public Cutout[] cutouts;
    }
#pragma warning restore 0649
    [Serializable] class Report
    {
        public string unity = Application.unityVersion;
        public string scene;
        public bool passed;
        public float flightCeilingMetres, mabelCaseDistanceMetres;
        public int slidingPanels, doorPairs, roomCount, layoutCount, movablePieces;
        public int cameras;
        public int[] drivingCourseTriangles = new int[3];
        public int sitePlacements, siteTriangles, cutoutMaterials;
        public int pieces, instances, colliders, hulls, materials, albedos, normalMaps, metallicSmoothnessMaps;
        public int[] triangles = new int[3];
        public List<string> walked = new();
    }

    static Vector3 Point(float[] xyz) => new Vector3(-xyz[0],xyz[1],xyz[2]);

    static void Navigate(GameObject building, Expected e, Report r)
    {
        var settings = NavMesh.GetSettingsByID(0);
        settings.agentRadius = .25f;
        settings.agentHeight = 1.7f;
        settings.agentClimb = .35f;
        settings.agentSlope = 45;
        settings.minRegionArea = .5f;
        settings.overrideVoxelSize = true;
        settings.voxelSize = .06f;
        var shapes = new List<NavMeshBuildSource>();
        NavBuilder.CollectSources(building.transform,~0,NavMeshCollectGeometry.PhysicsColliders,0,
                                  new List<NavMeshBuildMarkup>(),shapes);
        Debug.Log("FRB physics bake inputs " + shapes.Count);
        Require(shapes.Count == r.colliders,"Missing navigation sources");
        // Derive the bake region from the collidable assembly, including both outdoor courses.
        var bounds = new Bounds(Point(e.start),Vector3.zero);
        foreach (var collider in building.GetComponentsInChildren<Collider>())
            bounds.Encapsulate(collider.bounds);
        bounds.Expand(new Vector3(8,4,8));
        var nav = NavBuilder.BuildNavMeshData(settings,shapes,bounds,Vector3.zero,Quaternion.identity);
        Require(nav,"No navigation mesh");
        var handle = NavMesh.AddNavMeshData(nav);
        try
        {
            Require(NavMesh.SamplePosition(Point(e.start),out var start,.9f,NavMesh.AllAreas),"Missing entrance path");
            foreach (var target in e.targets)
            {
                var path = new NavMeshPath();
                if (NavMesh.SamplePosition(Point(target.xyz),out var end,.9f,NavMesh.AllAreas)
                    && NavMesh.CalculatePath(start.position,end.position,NavMesh.AllAreas,path)
                    && path.status == NavMeshPathStatus.PathComplete)
                    r.walked.Add(target.name);
                else Debug.Log("FRB missing route to " + target.name + " at " + Point(target.xyz));
            }
            Debug.Log("FRB complete routes " + r.walked.Count + " of " + e.targets.Length);
        }
        finally { handle.Remove(); }
    }

    public static void Render(Camera camera, string path)
    {
        Require(camera, "Camera missing");
        QualitySettings.shadows = ShadowQuality.All;
        QualitySettings.shadowDistance = 280;
        QualitySettings.shadowCascades = 4;
        QualitySettings.shadowResolution = ShadowResolution.VeryHigh;
        QualitySettings.anisotropicFiltering = AnisotropicFiltering.ForceEnable;
        var old = RenderTexture.active;
        // Frame the café as in the model cameras, the west wall at 40:21 and both shafts identically.
        var (width, height) = camera.name switch
        {
            "Walk Entry" => (1920, 1222),
            "Robot Glass" => (1920, 1208),
            "Blinds" => (1920, 1280),
            "Tracks" => (1920, 1306),
            "RC Pair" => (1920, 1074),
            "Storage Doors" => (1920, 1186),
            "Commons Stair" => (1920, 1352),
            "Glass Partition" => (1920, 1110),
            "Marsh" => (1920, 1288),
            "McNeil" => (1920, 1298),
            "Workshop" => (1920, 1208),
            "Road Course" => (1920, 1382),
            "MABEL" => (1740, 1200),
            "Robots" => (2100, 1200),
            "Flight Shaft" => (1440, 1440),
            "West Facade" => (1920, 1008),
            "Coffee Station" => (1968, 1200),
            "Eigen Market" => (1980, 1200),
            "Window Study Counter" => (2100, 1200),
            _ => (1920, 1080)
        };
        var frame = RenderTexture.GetTemporary(width, height,
                                               24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Default,4);
        try
        {
            camera.targetTexture = frame;
            camera.Render();
            RenderTexture.active = frame;
            var image = new Texture2D(frame.width,frame.height,TextureFormat.RGB24,false);
            image.ReadPixels(new Rect(0,0,frame.width,frame.height),0,0);
            image.Apply();
            File.WriteAllBytes(path,image.EncodeToPNG());
            UnityEngine.Object.DestroyImmediate(image);
        }
        finally
        {
            camera.targetTexture = null;
            RenderTexture.active = old;
            RenderTexture.ReleaseTemporary(frame);
        }
    }

    static float FlightClearance(float expected)
    {
        // Plan (-7.5, -8) in metres. Measure the first physical obstruction, including any leftover slabs.
        var origin = new Vector3(7.5f,1.5f,8f);
        Require(Physics.Raycast(origin, Vector3.down, out var floor, 2f), "Missing Fly Lab floor");
        Require(Mathf.Abs(floor.point.y) < .01f, "Fly Lab floor is raised");
        Require(Physics.Raycast(origin, Vector3.up, out var hit, 22f), "Missing Fly Lab roof");
        var ceiling = hit.point.y - floor.point.y;
        Require(Mathf.Abs(ceiling - expected) < .01f,
                $"Unexpected Fly Lab ceiling at {ceiling} m on {hit.collider.name}");
        return ceiling;
    }

    static void CheckScene(bool taller)
    {
        var suffix = taller ? "_roof" : "";
        var report = new Report { scene = Root + (taller ? "/RoofHeight.unity" : "/Showcase.unity") };
        var e = JsonUtility.FromJson<Expected>(File.ReadAllText(Input("expected"+suffix+".json")));
        var scene = EditorSceneManager.OpenScene(report.scene);
        Require(scene.IsValid() && scene.isLoaded,"Scene import failed");
        var b = GameObject.Find(taller ? "FordRoboticsRoofHeight" : "FordRobotics");
        Require(!GameObject.Find(taller ? "FordRobotics" : "FordRoboticsRoofHeight"), "Overlapping layouts");
        Require(b && b.transform.Find("Entrance") && GameObject.Find("HaywardSite"),"Assembly missing");
        Require(PrefabUtility.GetPrefabInstanceStatus(b)==PrefabInstanceStatus.Connected,"Disconnected building");
        var rooms = b.GetComponent<FordRoomLayouts>();
        Require(rooms && GameObject.Find("Walk and Ride").GetComponent<FordWalk>().layouts == rooms,
                "Player has no room controller");
        var inspector = Editor.CreateEditor(rooms);
        Require(inspector.GetType().Name == "FordRoomLayoutsEditor", "Room inspector missing");
        UnityEngine.Object.DestroyImmediate(inspector);
        var assigned = new HashSet<Transform>();
        foreach (var room in rooms.rooms)
        {
            Require(room.selected == 0 && rooms.At(b.transform.TransformPoint(room.safe)) == room,
                    "Bad room anchor " + room.number);
            foreach (var item in room.pieces)
                Require(item && item.IsChildOf(b.transform) && assigned.Add(item), "Orphaned or shared room furniture");
            foreach (var preset in room.layouts)
            {
                Require(preset.poses.Length == room.pieces.Length, "Incomplete preset in " + room.number);
                ++report.layoutCount;
            }
            ++report.roomCount;
        }
        report.movablePieces = assigned.Count;
        Require(report.roomCount == e.roomCount && report.layoutCount == e.layoutCount &&
                report.movablePieces == e.movablePieces, "Room presets lost during import");
        var wall = b.GetComponent<FordSlidingPartition>();
        Require(wall && GameObject.Find("Walk and Ride").GetComponent<FordWalk>().partition == wall,
                "Player cannot operate partition");
        foreach (var panel in wall.panels)
        {
            var t = panel.pivot;
            Require(t && assigned.Add(t) && t.IsChildOf(b.transform) && t.GetComponent<MeshCollider>().enabled &&
                    t.GetComponent<Rigidbody>().isKinematic && Vector3.Distance(t.position,panel.closed) < .001f &&
                    Mathf.Abs(Vector3.Dot(panel.open - panel.closed,wall.Normal)) < .001f,
                    "Missing or misaligned glass panel");
            ++report.slidingPanels;
        }
        Require(report.slidingPanels == e.slidingPanels, "Partition panel count");
        var doors = b.GetComponent<FordSwingDoors>();
        Require(doors && doors.pairs.Length == e.doorPairs, "Missing swing door assemblies");
        foreach (var pair in doors.pairs)
        {
            Require(pair.leaves.Length == 2, "Missing leaf " + pair.label);
            foreach (var leaf in pair.leaves)
            {
                var hinge = leaf.hinge;
                Require(hinge && hinge.IsChildOf(b.transform) && assigned.Add(hinge) &&
                        hinge.GetComponent<Rigidbody>().isKinematic && hinge.GetComponent<MeshCollider>().enabled,
                        "Invalid swing door hinge " + pair.label);
                Require(Mathf.Abs(Quaternion.Angle(leaf.ClosedRotation,hinge.localRotation)-90) < .01f,
                        "Incorrect swing angle " + pair.label);
            }
            ++report.doorPairs;
        }
        report.pieces = AssetDatabase.FindAssets("t:Prefab",new[]{Root+"/Pieces"}).Length;
        Require(report.pieces == e.pieces,"Module count changed");
        var mats = new HashSet<Material>();
        var layout = e.layout.ToDictionary(x => x.name);
        foreach (var group in b.GetComponentsInChildren<LODGroup>(true))
        {
            ++report.instances;
            var source = PrefabUtility.GetPrefabAssetPathOfNearestInstanceRoot(group.gameObject);
            var placement = layout[group.name];
            layout.Remove(group.name);
            Require(source == Root+"/Pieces/"+placement.module+".prefab","Disconnected piece " + group.name);
            Require(group.transform.parent == b.transform.Find(placement.group), "Incorrect group " + group.name);
            var q = placement.quat;
            var rotation = new Quaternion(q[0], -q[1], -q[2], q[3]);
            Require(Vector3.Distance(group.transform.position, Point(placement.xyz)) < .0002f
                && Mathf.Abs(Quaternion.Dot(rotation, group.transform.rotation)) > .999999f
                && group.transform.lossyScale == Vector3.one, "Wrong world transform " + group.name);
            bool course = placement.module == "fly_driving_course";
            if (course)
                Require(placement.group == "L1/fly_lab" && !group.GetComponentInChildren<Collider>(true),
                        "Driving course needs the unobstructed Fly Lab slab");
            var levels = group.GetLODs();
            Require(levels.Length == 3,"Wrong LOD count");
            for (int i = 0; i < levels.Length; ++i)
            {
                var renderer = levels[i].renderers.Single();
                var mesh = renderer.GetComponent<MeshFilter>().sharedMesh;
                Require(mesh && mesh.HasVertexAttribute(VertexAttribute.Tangent) && mesh.HasVertexAttribute(VertexAttribute.TexCoord0),"Missing mesh stream");
                Require(renderer.sharedMaterials.Length == mesh.subMeshCount,"Material count mismatch");
                foreach (var mat in renderer.sharedMaterials) mats.Add(mat);
                for (int j = 0; j < mesh.subMeshCount; ++j)
                {
                    int count = (int)(mesh.GetIndexCount(j) / 3);
                    report.triangles[i] += count;
                    if (course) report.drivingCourseTriangles[i] += count;
                }
                if (course)
                    Require(Mathf.Abs(mesh.bounds.size.x - 4.8f) < .01f &&
                            Mathf.Abs(mesh.bounds.size.z - 2.8f) < .01f,
                            "Driving course footprint changed at LOD " + i);
            }
        }
        Require(report.drivingCourseTriangles.All(n => n > 0), "Missing Quanser driving course");
        Require(report.instances == e.instances && report.triangles.SequenceEqual(e.triangles),"Incomplete LOD geometry");
        var cutouts = e.cutouts.ToDictionary(c => c.name);
        foreach (var renderer in GameObject.Find("HaywardSite").GetComponentsInChildren<MeshRenderer>())
        {
            var mesh = renderer.GetComponent<MeshFilter>().sharedMesh;
            ++report.sitePlacements;
            for (int j = 0; j < mesh.subMeshCount; ++j)
                report.siteTriangles += (int)(mesh.GetIndexCount(j) / 3);
            foreach (var mat in renderer.sharedMaterials) mats.Add(mat);
        }
        Require(report.sitePlacements == e.sitePlacements && report.siteTriangles == e.siteTriangles,
                "Site placement or double-sided face count changed");
        foreach (var mat in mats)
        {
            Require(mat && mat.shader && mat.shader.name == "Standard" && mat.shader.isSupported,"Missing material or unsupported shader");
            ++report.materials;
            if (mat.mainTexture) ++report.albedos;
            if (mat.GetTexture("_BumpMap")) ++report.normalMaps;
            if (mat.GetTexture("_MetallicGlossMap")) ++report.metallicSmoothnessMaps;
            if (cutouts.TryGetValue(mat.name,out var mask))
            {
                var ti = AssetImporter.GetAtPath(AssetDatabase.GetAssetPath(mat.mainTexture)) as TextureImporter;
                Require(ti && ti.alphaIsTransparency
                     && UnityEngine.Experimental.Rendering.GraphicsFormatUtility.HasAlphaChannel(mat.mainTexture.graphicsFormat)
                     && mat.IsKeywordEnabled("_ALPHATEST_ON") && mat.renderQueue == (int)RenderQueue.AlphaTest
                     && Mathf.Abs(mask.cutoff - mat.GetFloat("_Cutoff")) < .001f, "Missing foliage alpha mask " + mat.name);
                ++report.cutoutMaterials;
            }
        }
        Require(report.cutoutMaterials == e.cutouts.Length,"Missing cutout material");
        Require(report.albedos == e.albedos && report.normalMaps == e.normalMaps
                && report.metallicSmoothnessMaps == e.metallicSmoothnessMaps && report.materials == e.materials,
                "Material or texture binding count changed");
        foreach (var collider in b.GetComponentsInChildren<MeshCollider>(true))
        {
            Require(collider.enabled && collider.sharedMesh && collider.sharedMesh.vertexCount > 0,"Empty collider");
            ++report.colliders;
        }
        Require(report.colliders == e.colliders,"Collider count changed");
        report.hulls = e.hulls;
        Physics.SyncTransforms();
        report.flightCeilingMetres = FlightClearance(taller ? 18.20f : 13.78f);
        Debug.Log("FRB imported " + report.pieces + " modules and " + report.instances + " placements");
        var primary = taller ? "Flight Shaft" : "South";
        Require(Camera.main && Camera.main.name == primary,"Wrong opening camera");
        Render(Camera.main, Input(taller ? "roof_height.png" : "showcase.png"));
        foreach (var name in new[] {"South", "Atrium", "Portal", "Eigen", "Eigen Market", "Window Study Counter",
                                    "MABEL", "Robots", "Room 1060", "Walk Entry", "Glass Partition", "Walk Lab", "Fly Lab", "Fly Office",
                                    "Robot Glass", "Blinds", "Tracks", "RC Pair", "Storage Doors", "Commons Stair",
                                    "Marsh", "McNeil", "Workshop", "Road Course",
                                    "Flight Shaft", "Treadmill", "Robot Garden", "West Facade", "Mars Yard", "Front",
                                    "East Doors", "Coffee Station", "Forum"})
        {
            var view = GameObject.Find(name).GetComponent<Camera>();
            Require(view && view.enabled == (name == primary), "Camera not configured " + name);
            if (name == "MABEL")
            {
                // The approach must be clear up to the case. The biped is removable.
                Require(Physics.Raycast(view.transform.position, view.transform.forward, out var hit, 4f)
                        && hit.collider.name.EndsWith("_mabel_vitrine", StringComparison.Ordinal),
                        "MABEL camera is obstructed or its display case has no collider");
                report.mabelCaseDistanceMetres = hit.distance;
            }
            ++report.cameras;
            if (!taller && (name == "Atrium" || name == "Portal" || name == "Eigen" || name == "Eigen Market"
                || name == "Marsh" || name == "McNeil" || name == "Workshop" || name == "Road Course"
                || name == "MABEL" || name == "Robots" || name == "Robot Glass" || name == "Blinds"
                || name == "Tracks" || name == "RC Pair" || name == "Storage Doors" || name == "Commons Stair"
                || name == "Window Study Counter" || name == "Coffee Station" || name == "Walk Lab" || name == "Robot Garden"
                || name == "West Facade" || name == "Fly Lab" || name == "Fly Office" || name == "Flight Shaft"))
                Render(view,Input(name.ToLowerInvariant().Replace(" ","_")+".png"));
        }
        Navigate(b,e,report);
        Require(report.walked.Count == e.targets.Length,"Some destinations unreachable");
        report.passed = true;
        File.WriteAllText(Input("verification"+suffix+".json"), JsonUtility.ToJson(report,true));
    }

    public static void Run()
    {
        Require(AssetDatabase.IsValidFolder(Root),"The .unitypackage was not imported");
        var notices = Input("notices");
        foreach (var file in Directory.EnumerateFiles(notices, "*.txt", SearchOption.AllDirectories))
        {
            var path = Root + "/" + Path.GetRelativePath(notices, file).Replace('\\', '/');
            var notice = AssetDatabase.LoadAssetAtPath<TextAsset>(path);
            Require(notice && notice.bytes.SequenceEqual(File.ReadAllBytes(file)), "Missing or altered notice " + path);
        }
        CheckScene(false);
        CheckScene(true);
        Debug.Log("FRB clean import passed");
    }
}
