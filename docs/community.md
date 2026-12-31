# Two warnings, one absent target. Can you share the problem without sharing the game?

A prefab and a material both point to the same GUID. Your client owns the files. Even the filenames give away the project. How do you show another developer what the scanner sees?

Package Lens groups matching references in a Unity export. Select one group and it builds a pair of disposable scanner examples using only the reference type and the number of referring assets.

| What changes | Before | After |
| --- | --- | --- |
| Synthetic sources | 2 | 2 |
| Placeholder target | Absent | Present |
| Package Lens warnings | 2 | 0 |

## Try it with the built-in example

1. [Download the project](https://github.com/oneonu/package-lens/archive/refs/heads/main.zip), extract it and run `python gui.py` with Python 3.10+.
2. Click **Try example**. The first group connects `Lamp.prefab` and `Glow.mat` to the same external GUID.
3. Choose **Verify & download pair**. The local scanner checks both synthetic archives before returning the ZIP.
4. Extract the ZIP. Choose each archive in Package Lens with the allowed folder blank. Compare the warnings. Keep these fixtures out of Unity.

The second group models a C# path to an absent scene. Select it to see a single warning drop to zero. The scratch file outside the allowed folder is unrelated and stays out of both examples.

The ZIP reveals the reference type and count. The original paths and GUIDs remain in the local UI and full JSON report. Share only the synthetic ZIP after review.

This isolates one scanner behavior. It cannot reproduce a runtime bug or decide whether the actual target belongs in the export.

[Source and setup](https://github.com/oneonu/package-lens) · [Report a false positive](https://github.com/oneonu/package-lens/issues)
