// Editor helper included only in the standalone project. Leave existing scenes alone.
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine.SceneManagement;

namespace FordRobotics.Editor
{
    static class OpenShowcase
    {
        [InitializeOnLoadMethod]
        static void OnLoad()
        {
            EditorApplication.delayCall += () =>
            {
                const string key = "FordRobotics.CheckedStartupScene";
                if (SessionState.GetBool(key, false)) return;
                SessionState.SetBool(key, true);
                var active = SceneManager.GetActiveScene();
                if (EditorApplication.isPlayingOrWillChangePlaymode || SceneManager.sceneCount != 1 ||
                    !string.IsNullOrEmpty(active.path) || active.isDirty) return;
                EditorSceneManager.OpenScene("Assets/FordRobotics/Showcase.unity");
            };
        }
    }
}
