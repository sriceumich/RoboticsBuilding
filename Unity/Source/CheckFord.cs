using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.AI;
using UnityEngine.Rendering;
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
    [Serializable] class Expected
    {
        public int[] triangles;
        public int instances, pieces, colliders, hulls, materials, albedos, normalMaps, metallicSmoothnessMaps;
        public float[] start;
        public Target[] targets;
    }
#pragma warning restore 0649
    [Serializable] class Report
    {
        public string unity = Application.unityVersion;
        public string scene = Root + "/Showcase.unity";
        public bool passed;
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

    static void Render(Camera camera, string path)
    {
        Require(camera, "Camera missing");
        QualitySettings.shadows = ShadowQuality.All;
        QualitySettings.shadowDistance = 280;
        QualitySettings.shadowCascades = 4;
        QualitySettings.shadowResolution = ShadowResolution.VeryHigh;
        QualitySettings.anisotropicFiltering = AnisotropicFiltering.ForceEnable;
        var old = RenderTexture.active;
        var frame = RenderTexture.GetTemporary(1920,1080,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Default,4);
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

    public static void Run()
    {
        Require(AssetDatabase.IsValidFolder(Root),"The .unitypackage was not imported");
        var report = new Report();
        var e = JsonUtility.FromJson<Expected>(File.ReadAllText(Input("expected.json")));
        var scene = EditorSceneManager.OpenScene(report.scene);
        Require(scene.IsValid() && scene.isLoaded,"Scene import failed");
        var b = GameObject.Find("FordRobotics");
        Require(b && b.transform.Find("Entrance") && GameObject.Find("HaywardSite"),"Assembly missing");
        Require(PrefabUtility.GetPrefabInstanceStatus(b)==PrefabInstanceStatus.Connected,"Disconnected building");
        report.pieces = AssetDatabase.FindAssets("t:Prefab",new[]{Root+"/Pieces"}).Length;
        Require(report.pieces == e.pieces,"Module count changed");
        var mats = new HashSet<Material>();
        foreach (var group in b.GetComponentsInChildren<LODGroup>(true))
        {
            ++report.instances;
            var source = PrefabUtility.GetPrefabAssetPathOfNearestInstanceRoot(group.gameObject);
            Require(source.StartsWith(Root+"/Pieces/"),"Disconnected piece " + group.name);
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
                    report.triangles[i] += (int)(mesh.GetIndexCount(j) / 3);
            }
        }
        Require(report.instances == e.instances && report.triangles.SequenceEqual(e.triangles),"Incomplete LOD geometry");
        foreach (var renderer in GameObject.Find("HaywardSite").GetComponentsInChildren<MeshRenderer>())
            foreach (var mat in renderer.sharedMaterials) mats.Add(mat);
        foreach (var mat in mats)
        {
            Require(mat && mat.shader && mat.shader.name == "Standard" && mat.shader.isSupported,"Missing material or unsupported shader");
            ++report.materials;
            if (mat.mainTexture) ++report.albedos;
            if (mat.GetTexture("_BumpMap")) ++report.normalMaps;
            if (mat.GetTexture("_MetallicGlossMap")) ++report.metallicSmoothnessMaps;
        }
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
        Debug.Log("FRB imported " + report.pieces + " modules and " + report.instances + " placements");
        Render(Camera.main,Input("showcase.png"));
        Render(GameObject.Find("Atrium").GetComponent<Camera>(),Input("atrium.png"));
        Render(GameObject.Find("Portal").GetComponent<Camera>(),Input("portal.png"));
        foreach (var name in new[] {"Eigen", "Walk Lab", "Fly Lab", "Treadmill", "Robot Garden", "Mars Yard", "Front", "East Doors", "Coolers", "Forum"})
        {
            var view = GameObject.Find(name).GetComponent<Camera>();
            Require(view && !view.enabled, "Missing alternate camera " + name);
            if (name == "Eigen" || name == "Walk Lab" || name == "Robot Garden")
                Render(view,Input(name.ToLowerInvariant().Replace(" ","_")+".png"));
        }
        Navigate(b,e,report);
        Require(report.walked.Count == e.targets.Length,"Some destinations unreachable");
        report.passed = true;
        File.WriteAllText(Input("verification.json"), JsonUtility.ToJson(report,true));
        Debug.Log("FRB clean import passed");
    }
}
