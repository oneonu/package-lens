# Package Lens for Unity

A read-only preflight check for classic .unitypackage exports. Catch an editor tool that still points at a private scene, or an accidental asset outside your intended directory, before sharing the archive. Python 3.10+ and the standard library are enough. No Unity install, extraction, network requests or execution of packaged scripts.

## Try it in a minute

From this directory, run the following commands. The first writes a synthetic test archive to the current directory. Use py instead of python on Windows if needed.

    python -c "from test_package_lens import demo; open('demo.unitypackage','xb').write(demo())"
    python package_lens.py demo.unitypackage --root Assets/Kit

Expected output (exit 1 for review)

    + Assets/Kit/Tool.cs
    ! external-path Assets/Kit/Tool.cs -> 'Assets/Private/Level.unity'
    1 assets, 1 items to review

Here the scene is absent. Make the tool accept a scene chosen at runtime, or provide a redistributable example. Avoid adding private content to silence the warning.

## Review an export

    python package_lens.py MyTool.unitypackage --root Assets/MyTool --root Assets/Shared --json

Omit the roots to inspect the full inventory without enforcing a directory policy. Roots are case-sensitive. Exit 0 means no findings, 1 means review the findings, 2 means invalid input or unsupported format. JSON reports contain assets and findings. Keep them private if filenames are sensitive.

| Finding | What to check |
| --- | --- |
| outside-root | Is the exported file or folder intentional? |
| external-guid | A text GUID reference has no matching packaged asset. Check built-in resources and external packages before adding anything. |
| external-path | A quoted Assets path with an extension in C# is absent. Generated destinations and comments can also trigger this. |
| unscanned | Inspect binary data and assets over 8 MiB separately. |

This is a heuristic for trusted local exports. It cannot certify safe distribution, detect every secret, check licenses, resolve dynamic paths or prove a project compiles. It skips preview contents, treats case-only reference differences as matches and expects standard lowercase GUID directories and Assets paths. Other layouts may fail. Scan budget is 50,000 entries and 1 GiB of declared member data. Always test importing into an empty compatible project.

## Development status

Development is temporarily paused while we wait for our Codex usage limits to reset. We resume work as capacity becomes available, so updates may be irregular.

## Contributing

Run python -m unittest -v. For bug reports include the Python and Unity versions, expected result and a minimal synthetic example. Never attach a private export or raw client paths. Fixes should include a regression test. First useful contribution opportunities include handling assembly definition references and distinguishing generated destinations from required inputs.
