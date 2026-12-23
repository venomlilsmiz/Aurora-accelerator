# Aurora Suite — experimental source preview

Three independent components, designed to work together but optional individually.

| Component | Purpose | Requirements |
| --- | --- | --- |
| Aurora Orbit | Circular recent-game home, centered avatar, native library entry, downloads preview, read-only shader status | Native Steam Gaming Mode, Decky Loader with its existing local Steam UI endpoint |
| Aurora Glass | Pink/purple glass surfaces and focus glow, native layout and original artwork | Decky CSS Loader; Orbit is optional |
| Aurora Accelerator | Optional Steam background shader worker-count setting; isolated interface check | Validated native Linux Steam build; see WORKER-ONLY.md |

**Experimental preview.** Steam's private navigation and CSS selectors can change. Syntax and packaging checks do not prove live UI compatibility. Use a disposable or separately backed-up installation first. No Steam binaries, shader caches, game art, account credentials, private remote-control configuration, startup videos or third-party plugins are included. The UI components never install or enable Accelerator. All original cover and hero assets remain Steam's own.

## Choose what to install

Download only the corresponding ZIP from the `packages` directory or the full suite archive. Extract to a scratch folder first. A native Bazzite/Decky layout normally uses the following paths; check your own environment.

- **Glass only:** copy the extracted `Aurora Glass` folder into your CSS Loader themes directory (typically `~/homebrew/themes/`). Enable it through CSS Loader. Disable it there to restore the original styling.
- **Orbit only:** use the Decky Loader developer/local-plugin installation workflow supported by your version, or ask your system administrator to place the extracted `AuroraOrbit` folder in the configured plugin directory (typically `~/homebrew/plugins/`). Reload Decky using its documented mechanism. Orbit has its own layout styling and bundled download components. Its panel provides Enable Orbit and Restore native layout. Remove the plugin through Decky or restore a verified backup if the client UI changes. No debug ports are enabled by this project; the existing loopback Steam UI endpoint must already be available.
- **Accelerator only:** extract its folder, read `WORKER-ONLY.md`, and run `python3 worker_control.py status`. Fully exit Steam before explicitly enabling or disabling the background worker setting. Existing custom settings and unknown compiler builds are protected. Nothing replaces a Steam executable.
- **Suite:** extract once, then follow any combination of the component instructions. Nothing runs automatically when extracted.

Do not overwrite an existing component without first backing it up. No system-level files need to be modified by Orbit or Glass. This preview is not an official Decky/CSS Loader store listing.

## Testing and privacy

The original private control bridge has been removed from the public UI. Orbit's shader status is read-only; enable/disable/restore Accelerator using its documented CLI instead. No telemetry or external network requests are included; Orbit uses an existing loopback Steam debugging endpoint and requires a trusted local Decky environment. Animated avatars and original game art are rendered by Steam. CSS Loader theme changes are separate from Orbit.

License: MIT, Aurora contributors.

## Suite Manager development rehearsal

Run `python3 suite/manager.py` from a repository checkout with Python/Tkinter.
The independent component controls can install, update, or remove packages in a
new private local **rehearsal** workspace only. Nothing is copied into Steam,
Decky, or CSS Loader; packages are not executed. The original pink/purple palette
is retained. Existing and interrupted generations are kept as backups.

CLI example (from the repository root):

```sh
workspace=$(python3 suite/workspace.py --workspace /tmp create)
python3 suite/workspace.py --workspace "$workspace" install Orbit Glass
python3 suite/workspace.py --workspace "$workspace" status
python3 suite/workspace.py --workspace "$workspace" remove Glass
```

The manager verifies package members and the accompanying checksum manifest.
This detects accidental corruption, not a maliciously replaced publisher
manifest. Only the isolated registry is changed; a rehearsal removal deactivates
the selected generation and intentionally retains its files. Live activation,
verified hardware testing, diagnostics sharing, and automated recovery are not
enabled. Run `python3 -m unittest discover -s suite -p 'test*.py' -v` for tests.

### Portable preview
Build a deterministic runnable manager preview from a checkout:
```sh
python3 suite/build_manager.py /tmp/aurora-manager-preview.zip
```
Extract it, then run `bash "Aurora Manager/launch-manager.sh"` (Python 3 and
Tkinter required). The launcher opens a graphical **rehearsal**, not a released
installer. It creates a private fake home with the native target directory layout,
validates component receipts, refuses existing unmanaged files, and keeps backup
folders after updates or removals. Interrupted operations require manual review.
The local diagnostics preview does not send data anywhere.

For an optional compiler-interface check, enable experimental planning and
press **Run isolated compiler check** in the manager, or run
`python3 suite/compiler_probe.py --experimental`. It requires bubblewrap on
Linux, executes a copy with `--help` inside an isolated sandbox, and reports
only whether the relevant options were detected. A passing check does not
validate performance, change Steam settings, or upload any data.

### Explicit live file placement (development preview)

The manager can now place selected packages in real user directories after an
explicit confirmation. The Accelerator payload contains the standalone worker-only controller and safe tools; the
managed Glass theme has a separate name; Orbit refuses an existing unmanaged
target or a non-writable plugin directory. Updates/removals preserve backups
outside loader-scanned folders and refuse edited or uncertain ownership.
Activation is a separate supported-loader action; installing package files never changes a Steam binary or tuning setting. The optional worker action is separate and requires confirmation and a fully exited Steam client. Existing custom installations are not automatically migrated.

Developer-only local worker comparison:
`python3 suite/worker_benchmark.py /path/to/steamapps/shadercache/APPID/fozpipelinesv6/steam_pipeline_cache.foz --confirm`.
This copies input data locally, compares repeated runs at equal deadlines, and
rejects inconsistent or invalid work. It requires the known stock native AMD
RADV compiler and an idle system. It neither uploads data nor tunes live Steam.

The distributable ZIPs and portable manager exclude legacy executable wrappers, adaptive training services, and private remote-control integrations. Historical experimental sources in the repository are developer-only, not instructions for this preview.


### Guided installation and activation

Select the components and confirm the installation. Accelerator's tools are
placed in the managed user folder. Orbit and Glass are prepared in a separate
private loader-packages folder, even when Decky is not installed. They are
**not active yet**. The completion screen and the Advanced settings menu
provide the activation guide, the prepared package folder, and official links.

- Install [Decky Loader](https://github.com/SteamDeckHomebrew/decky-loader) in
  Desktop Mode if it is not already installed. Use its supported local plugin
  installation workflow for the prepared Orbit ZIP, then enable Orbit.
- Install [CSS Loader](https://docs.deckthemes.com/CSSLoader/Install/) via
  Decky's store for Glass. Copy the prepared Aurora Glass Managed folder into
  the CSS Loader theme directory (usually ~/homebrew/themes), refresh, and
  enable it. Never overwrite an existing custom theme/plugin.
- Accelerator requires neither Decky nor CSS Loader. The completion screen
  offers optional 8-worker activation. Fully quit Steam before confirming;
  existing directives and unvalidated compiler builds are refused. Skip the
  option if you prefer stock settings, then restart Steam manually as needed.

No third-party loader is installed or activated automatically. Prepared folders
are kept under ~/.local/share/aurora-suite-manager/loader-packages-* and have
local activation instructions. They can be reopened through the previous
activation guide in Advanced settings.
