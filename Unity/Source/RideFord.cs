// Editor-only integration check. Run from a clean import without -quit. No test code ships in the package.
using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.AI;
using FordRobotics;
using Bank = FordRobotics.FordLiftSystem.Bank;
using Phase = FordRobotics.FordLiftSystem.Phase;

public static class RideFord
{
    const string Key = "FordRobotics.TestRide";
    static readonly string[] Scenes = { "Showcase", "RoofHeight" };
    static int SceneIndex => SessionState.GetInt(Key, -1);
    static IEnumerator<int> steps;
    static int tick;
    static FordWalk player;
    [Serializable] class Report
    {
        public string scene;
        public int occupiedTrips, emptyCalls, reopened, walkingExits, openPaths, closedChecks, movingSamples;
        public float maxHeightError;
        public bool passed;
    }
    static Report report;

    [InitializeOnLoadMethod]
    static void Initialize() => EditorApplication.playModeStateChanged += Changed;

    static void Check(bool valid, string detail)
    {
        if (!valid) throw new InvalidDataException(detail);
    }

    static void Capture(string name, bool faceDoors = false)
    {
        var eye = Camera.main;
        var before = eye.transform.localRotation;
        if (faceDoors) eye.transform.localRotation = Quaternion.Euler(7, 162, 0);
        try { CheckFord.Render(eye,Path.Combine(Environment.GetEnvironmentVariable("FORD_STAGE"), name + ".png")); }
        finally { eye.transform.localRotation = before; }
    }

    public static void Run() => EditorApplication.delayCall += () => Begin(0);

    static void Begin(int index)
    {
        SessionState.SetInt(Key, index);
        EditorSceneManager.OpenScene("Assets/FordRobotics/" + Scenes[index] + ".unity");
        EditorApplication.EnterPlaymode();
    }

    static void Changed(PlayModeStateChange change)
    {
        int index = SceneIndex;
        if (index < 0) return;
        if (change == PlayModeStateChange.EnteredPlayMode)
        {
            Debug.Log("FRB playing " + Scenes[index]);
            Time.captureDeltaTime = .15f;
            tick = -1;
            steps = Exercise().GetEnumerator();
            EditorApplication.update += Step;
        }
        if (change == PlayModeStateChange.EnteredEditMode)
        {
            if (index == 0) EditorApplication.delayCall += () => Begin(1);
            else
            {
                SessionState.EraseInt(Key);
                Debug.Log("FRB rides passed");
                EditorApplication.Exit(0);
            }
        }
    }

    static void Step()
    {
        if (tick == Time.frameCount) return;
        tick = Time.frameCount;
        try
        {
            if (steps.MoveNext()) return;
            EditorApplication.update -= Step;
            Time.captureDeltaTime = 0;
            EditorApplication.ExitPlaymode();
        }
        catch (Exception e)
        {
            Debug.LogException(e);
            SessionState.EraseInt(Key);
            EditorApplication.update -= Step;
            EditorApplication.Exit(1);
        }
    }

    static void CheckLanding(Bank bank, int floor, bool open)
    {
        var t = bank.landings[floor-1];
        float distance = open ? .62f : 0;
        Check(Mathf.Abs(t.InverseTransformPoint(bank.left[floor-1].position).x - distance) < .001f
            && Mathf.Abs(t.InverseTransformPoint(bank.right[floor-1].position).x + distance) < .001f,
            bank.label + " landing leaves misaligned on " + floor);
        // Cast off the centre seam in both directions across the door pair.
        foreach (int side in new[]{-1, 1})
        {
            bool blocked = Physics.Raycast(t.TransformPoint(side*.32f,1.2f,.52f), -t.forward, out var hit, .85f);
            Check(blocked != open, bank.label + " landing collision on " + floor + " hit " + hit.transform);
        }
        bool reachable = NavMesh.SamplePosition(t.TransformPoint(0,0,-1.2f),out var end,.25f, NavMesh.AllAreas);
        Check(open == reachable, bank.label + " car walking surface disagrees on " + floor + " expected " + open);
        if (open)
        {
            Check(NavMesh.SamplePosition(bank.Lobby(floor),out var start,.36f,NavMesh.AllAreas),"No landing navmesh");
            var route = new NavMeshPath();
            Check(NavMesh.CalculatePath(start.position,end.position,NavMesh.AllAreas,route) &&
                route.status == NavMeshPathStatus.PathComplete, bank.label + " cannot navigate into cabin on " + floor);
            ++report.openPaths;
        }
        else ++report.closedChecks;
    }

    static IEnumerable<int> Trip(Bank bank, int floor, bool aboard)
    {
        Check(player.Operate(aboard ? floor : 0), "Rejected request " + bank.label + " to " + floor);
        int frames = 0;
        bool moving = false;
        while (!bank.Ready)
        {
            Check(++frames < 250, "Car failed to arrive");
            yield return 0;
            if (bank.State == Phase.Moving)
            {
                if (!moving)
                {
                    for (int i=1;i<=4;++i) CheckLanding(bank,i,false);
                    if (SceneIndex == 0 && aboard && report.occupiedTrips == 0) Capture("elevator_ride",true);
                    moving = true;
                }
                foreach (int side in new[]{-1, 1})
                    Check(Physics.Raycast(bank.car.TransformPoint(side*.32f,1.2f,-.65f),bank.car.forward,
                        out var hit,.55f) && hit.transform == (side < 0 ? bank.cabRight : bank.cabLeft),
                        bank.label + " car door collider absent");
                if (aboard)
                {
                    float error = Mathf.Abs(player.transform.position.y - bank.car.position.y);
                    report.maxHeightError = Mathf.Max(report.maxHeightError, error);
                    Check(error < .055f, "Lost rider in " + bank.label + " by " + error + " metres");
                    ++report.movingSamples;
                }
            }
        }
        Check(moving && bank.Floor == floor, "Unexpected stop " + bank.label);
        CheckLanding(bank,floor,true);
        if (aboard) ++report.occupiedTrips;
        else ++report.emptyCalls;
        Debug.Log("FRB landed " + bank.label + " " + floor + " rider " + aboard);
    }

    static IEnumerable<int> Exercise()
    {
        yield return 0;
        yield return 0;
        player = UnityEngine.Object.FindAnyObjectByType<FordWalk>();
        Check(player && player.Body && Camera.main && Camera.main.transform.parent == player.transform,"No active walk camera");
        report = new Report { scene = Scenes[SceneIndex] };
        if (SceneIndex == 0) Capture("south_lobby");
        foreach (var bank in player.lifts.banks)
        {
            if (bank != player.lifts.banks[0]) player.GoToLobby(1, 1);
            yield return 0;
            Check(bank.AtLanding(player.transform.position) == 1, "Spawn missed lobby");
            if (bank.Floor != 1)
            {
                CheckLanding(bank,1,false);
                foreach (int step in Trip(bank,1,false)) yield return step;
            }
            else CheckLanding(bank,1,true);
            // Stand across the sill while another floor calls. The leaves must re-open.
            for (int i=0;i<15;++i) player.Walk(Vector2.up,.04f);
            yield return 0;
            Check(Mathf.Abs(bank.car.InverseTransformPoint(player.transform.position).z) < .14f,
                  "Blocked approach " + bank.label + " at " + player.transform.position);
            Check(bank.Request(3), "Obstruction test request rejected");
            for (int i=0;i<6 && !bank.Ready;++i) yield return 0;
            Check(bank.Ready && bank.Floor == 1, "Door did not reopen");
            ++report.reopened;
            int[] stops = bank == player.lifts.banks[0] ? new[] {2,3,4,1} : new[] {4,3,2,1};
            foreach (int floor in stops)
            {
                for (int i=0; i<35 && bank.car.InverseTransformPoint(player.transform.position).z > -1.25f; ++i)
                    player.Walk(Vector2.up,.04f);
                yield return 0;
                Check(bank.Inside(player.transform.position), "Cannot board " + bank.label);
                foreach (int step in Trip(bank, floor, true)) yield return step;
                for (int i=0;i<27;++i) player.Walk(Vector2.down,.04f);
                yield return 0;
                Check(bank.AtLanding(player.transform.position)==floor && !bank.Inside(player.transform.position),
                      "Cannot walk out on " + bank.label + " " + floor + " " + player.transform.position);
                ++report.walkingExits;
            }
        }
        report.passed = true;
        File.WriteAllText(Path.Combine(Environment.GetEnvironmentVariable("FORD_STAGE"),report.scene+".rides.json"),
            JsonUtility.ToJson(report,true));
    }
}
