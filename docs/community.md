# A quick way to catch missing references in Unity exports

Have you ever shared a Unity editor tool only to discover it still expects a scene from your own project?

I built Package Lens to spot that problem before sending a package. It reads a classic `.unitypackage` locally and flags external GUIDs, hard-coded C# asset paths and files outside the folder you meant to share.

**Try it in under a minute.** Download the [source archive](https://github.com/oneonu/package-lens/archive/refs/heads/main.zip), extract it and open `interface.html` in your browser. The offline demo uses a synthetic export. For your own files, run `python gui.py` with Python 3.10 or later.

1. Open **Review**. The loader expects a scene that is missing from the export.
2. Switch to **All assets**. The scratch notes are present even though they are outside the intended folder.
3. Choose **Export JSON** to see a portable report.

A warning is a prompt for investigation. Some GUIDs belong to installed packages, and a script might generate the path it references. Test in a clean Unity project before shipping.

[Source and setup](https://github.com/oneonu/package-lens) · [Report a false positive](https://github.com/oneonu/package-lens/issues)

Which warning would you want explained better? A tiny synthetic example helps reproduce problems without exposing your assets.
