#if UNITY_EDITOR
using System;
using System.IO;
using UnityEditor;
using UnityEngine;
using Process = System.Diagnostics.Process;
using ProcessStartInfo = System.Diagnostics.ProcessStartInfo;

namespace PackageLens
{
    internal static class PackageLensLauncher
    {
        private const string Key = "PackageLens.GUI.Path";

        [MenuItem("Tools/Package Lens/Select installation")]
        private static void Configure()
        {
            var path = EditorUtility.OpenFilePanel("Select Package Lens gui.py", "", "py");
            if (string.IsNullOrEmpty(path)) return;
            if (!Valid(path))
            {
                EditorUtility.DisplayDialog("Package Lens", "Select gui.py in the extracted Package Lens directory.", "OK");
                return;
            }
            if (EditorUtility.DisplayDialog("Trust this installation?",
                "Opening Package Lens runs Python code from this folder. Only use a trusted copy.\n\n" + path,
                "Use this installation", "Cancel"))
                EditorPrefs.SetString(Key, path);
        }

        private static bool Valid(string path)
        {
            return File.Exists(path) && Path.GetFileName(path) == "gui.py"
                && File.Exists(Path.Combine(Path.GetDirectoryName(path), "package_lens.py"));
        }

        [MenuItem("Tools/Package Lens/Open reviewer")]
        private static void Open()
        {
            var path = EditorPrefs.GetString(Key, "");
            if (!Valid(path))
            {
                Configure();
                path = EditorPrefs.GetString(Key, "");
                if (!Valid(path)) return;
            }
            try
            {
                var info = new ProcessStartInfo
                {
                    FileName = Application.platform == RuntimePlatform.WindowsEditor ? "python" : "python3",
                    Arguments = "gui.py --editor",
                    WorkingDirectory = Path.GetDirectoryName(path),
                    UseShellExecute = false,
                    RedirectStandardOutput = true,
                    CreateNoWindow = true
                };
                var process = Process.Start(info);
                running = process;
                var url = process.StandardOutput.ReadLineAsync();
                EditorApplication.CallbackFunction poll = null;
                double deadline = EditorApplication.timeSinceStartup + 15;
                poll = () =>
                {
                    if (running != process) { EditorApplication.update -= poll; return; }
                    if (!url.IsCompleted && EditorApplication.timeSinceStartup < deadline) return;
                    EditorApplication.update -= poll;
                    starting = false;
                    Uri address;
                    if (url.Status == System.Threading.Tasks.TaskStatus.RanToCompletion
                        && Uri.TryCreate(url.Result, UriKind.Absolute, out address)
                        && address.Scheme == "http" && address.Host == "127.0.0.1")
                    {
                        Application.OpenURL(address.AbsoluteUri);
                        Debug.Log("Package Lens started. Use Tools / Package Lens / Stop reviewer to close it.");
                    }
                    else
                    {
                        if (!process.HasExited) process.Kill();
                        process.Dispose();
                        running = null;
                        Debug.LogError("Package Lens could not start. Try running gui.py from a terminal.");
                    }
                };
                starting = true;
                EditorApplication.update += poll;
            }
            catch (Exception ex)
            {
                Debug.LogError("Check that Python 3.10+ is on PATH. " + ex.Message);
            }
        }

        private static Process running;
        private static bool starting;

        static PackageLensLauncher()
        {
            AssemblyReloadEvents.beforeAssemblyReload += Stop;
            EditorApplication.quitting += Stop;
        }

        [MenuItem("Tools/Package Lens/Open reviewer", true)]
        private static bool CanOpen() => !starting && (running == null || running.HasExited);

        [MenuItem("Tools/Package Lens/Stop reviewer")]
        private static void Stop()
        {
            if (running == null) return;
            if (!running.HasExited) running.Kill();
            running.Dispose();
            running = null;
            starting = false;
        }
    }
}
#endif
