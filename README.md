# Aurora Suite — development preview

Aurora is an independent MIT-licensed Linux Gaming Mode customization project.
The public preview contains four independent pieces: Aurora Manager, Orbit,
Glass and Accelerator. See [suite/README.md](suite/README.md) for the current
installation instructions, and [worker-only control](suite/WORKER-ONLY.md)
for Accelerator. [Download the portable manager preview](suite/downloads/Aurora-Manager-1.0.0-alpha.2.zip), extract it and run the included launch-manager.sh using Bash. Build the portable manager using
`python3 suite/build_manager.py /tmp/aurora-manager-preview.zip`.

**The current distribution never installs or replaces Steam executables.**
Accelerator changes only the optional background shader worker setting with
explicit confirmation after Steam has fully exited. Unknown builds preserve
stock settings. Existing custom installations are not automatically adopted.
No remote-control integrations, credentials, or private device customization
are included in the public packages.

The original `accelerator.py`, `adaptive_engine.py`, wrapper and adaptive
training service files remain historical developer research. Do not run their
installation commands as part of this preview. See git history for historical
results and limitations. The current preview does not promise faster game
launches or higher frame rates; testing is ongoing.

License: MIT, Aurora contributors. Not affiliated with Valve, ASUS, Bazzite
or Decky. Steam and game assets remain their respective owners' property.
