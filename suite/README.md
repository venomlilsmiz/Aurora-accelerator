# Aurora Suite — experimental source preview

Three independent components, designed to work together but optional individually.

| Component | Purpose | Requirements |
| --- | --- | --- |
| Aurora Orbit | Circular recent-game home, centered avatar, native library entry, downloads preview, read-only shader status | Native Steam Gaming Mode, Decky Loader with its existing local Steam UI endpoint |
| Aurora Glass | Pink/purple glass surfaces and focus glow, native layout and original artwork | Decky CSS Loader; Orbit is optional |
| Aurora Accelerator | Experimental per-game shader replay tuning and isolated learning | Supported native Linux Steam build, single AMD RADV GPU; see Accelerator development documentation |

**Experimental preview.** Steam's private navigation and CSS selectors can change. Syntax and packaging checks do not prove live UI compatibility. Use a disposable or separately backed-up installation first. No Steam binaries, shader caches, game art, account credentials, private remote-control configuration, startup videos or third-party plugins are included. The UI components never install or enable Accelerator. All original cover and hero assets remain Steam's own.

## Choose what to install

Download only the corresponding ZIP from the `packages` directory or the full suite archive. Extract to a scratch folder first. A native Bazzite/Decky layout normally uses the following paths; check your own environment.

- **Glass only:** copy the extracted `Aurora Glass` folder into your CSS Loader themes directory (typically `~/homebrew/themes/`). Enable it through CSS Loader. Disable it there to restore the original styling.
- **Orbit only:** use the Decky Loader developer/local-plugin installation workflow supported by your version, or ask your system administrator to place the extracted `AuroraOrbit` folder in the configured plugin directory (typically `~/homebrew/plugins/`). Reload Decky using its documented mechanism. Orbit has its own layout styling and bundled download components. Its panel provides Enable Orbit and Restore native layout. Remove the plugin through Decky or restore a verified backup if the client UI changes. No debug ports are enabled by this project; the existing loopback Steam UI endpoint must already be available.
- **Accelerator only:** extract its folder; read `ADAPTIVE-DEVELOPMENT.md` before attempting any installation. Run `python3 adaptive_engine.py status` for read-only detection. Installation/restore require Steam fully closed, explicit opt-in and an exact supported compiler binary; existing wrappers are refused. This preview is not recommended on essential installs.
- **Suite:** extract once, then follow any combination of the component instructions. Nothing runs automatically when extracted.

Do not overwrite an existing component without first backing it up. No system-level files need to be modified by Orbit or Glass. This preview is not an official Decky/CSS Loader store listing.

## Testing and privacy

The original private control bridge has been removed from the public UI. Orbit's shader status is read-only; enable/disable/restore Accelerator using its documented CLI instead. No telemetry or external network requests are included; Orbit uses an existing loopback Steam debugging endpoint and requires a trusted local Decky environment. Animated avatars and original game art are rendered by Steam. CSS Loader theme changes are separate from Orbit.

License: MIT, Aurora contributors.
