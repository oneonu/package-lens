# Package Lens for Unity

[![Tests](https://github.com/oneonu/package-lens/actions/workflows/test.yml/badge.svg)](https://github.com/oneonu/package-lens/actions/workflows/test.yml) · [MIT license](LICENSE) · Python 3.10+ · [Community walkthrough](docs/community.md)

**Catch missing references and unintended files before you share a Unity export.** Inspect classic `.unitypackage` archives locally, without importing them into a project or executing scripts inside the archive.

[Download ZIP](https://github.com/oneonu/package-lens/archive/refs/heads/main.zip) · [Report an issue](https://github.com/oneonu/package-lens/issues) · [Command line](#command-line)

![Package Lens showing an external scene path, a GUID reference and an unexpected file](docs/review.png)

## Try it in a minute

Extract the ZIP and open **interface.html** directly in a browser. This offline demo shows a real report from a synthetic four-asset export. Switch between **Review** and **All assets**, then export the JSON. No Python or Unity required for this tour.

## Review your own package

Open a terminal in the extracted directory and run the appropriate command. The reviewer uses the Python standard library.

| Platform | Command |
| --- | --- |
| Windows | `py -3 gui.py` |
| macOS or Linux | `python3 gui.py` |

1. Open the local link printed in the terminal if the browser did not open automatically.
2. Enter an optional folder such as `Assets/Kit`, then choose a trusted export up to 128 MiB. Use **Scan again** after a folder change.
3. Review findings and export JSON if needed. Stop the local server with Ctrl+C.

The browser sends the archive only to your local Python process on 127.0.0.1. The scanner uses a temporary copy and removes it after the scan. Reports may contain private paths. For multiple roots or larger exports use the CLI.

## Optional Unity Editor launcher

Experimental, pending testing in Unity. Keep the extracted tool outside your project. Copy only [PackageLensLauncher.cs](Unity/Editor/PackageLensLauncher.cs) to `Assets/Editor/`. The editor must find Python 3.10+ as `python` on Windows or `python3` elsewhere.

Choose **Tools → Package Lens → Open reviewer** and select the trusted copy of `gui.py` on first launch. This opens the browser interface. Use **Stop reviewer** to end the session or **Select installation** to change the path. The launcher stops the session on assembly reload or editor exit.

## Command line

From this directory, run the following commands. The first writes a synthetic test archive to the current directory. Use py instead of python on Windows if needed.

    python -c "from test_package_lens import demo; open('demo.unitypackage','xb').write(demo())"
    python package_lens.py demo.unitypackage --root Assets/Kit

Expected output (exit 1 for review)

    + Assets/Kit/Tool.cs
    ! external-path Assets/Kit/Tool.cs -> 'Assets/Private/Level.unity'
    1 assets, 1 items to review

Here the scene is absent. Make the tool accept a scene chosen at runtime, or provide a redistributable example. Avoid adding private content to silence the warning.

### Scan a file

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

Development proceeds in intervals as Codex usage limits reset. Updates may be irregular. Current priorities include Unity Editor validation and feedback on false positives.

## Contributing

Run python -m unittest -v. For bug reports include the Python and Unity versions, expected result and a minimal synthetic example. Never attach a private export or raw client paths. Fixes should include a regression test. First useful contribution opportunities include handling assembly definition references and distinguishing generated destinations from required inputs.
