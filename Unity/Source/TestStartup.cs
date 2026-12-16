using UnityEditor;
using UnityEngine;
using UnityEngine.SceneManagement;

public static class TestStartup
{
    public static void Run() {
        int ticks=0;
        EditorApplication.update += () => {
            if(EditorApplication.isUpdating || EditorApplication.isCompiling || ++ticks<8) return;
            var active = SceneManager.GetActiveScene();
            if (active.name=="Showcase" && active.isLoaded && EditorBuildSettings.scenes.Length==2) {
                Debug.Log("FIRST_LAUNCH_OK "+active.name+" "+active.rootCount+" scene roots");
                EditorApplication.Exit(0);
            } else if(ticks>500) {
                Debug.LogError("FIRST_LAUNCH_FAIL "+active.name+" "+EditorBuildSettings.scenes.Length);
                EditorApplication.Exit(1);
            }
        };
    }
}
