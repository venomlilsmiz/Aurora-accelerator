# Aurora Suite Manager

Development specification; not a released installer.

## Interface
Reuse the existing Glass pink/purple palette and focus styling. One launcher offers Accelerator, Orbit and Glass as independently selectable components. Show installed versions, prerequisites, install/update/remove actions, progress and recovery. No persistent manager process required.

## Installation contract
Detect native Steam, Decky and CSS Loader independently. Never install an unselected component. Resolve configured paths rather than assuming defaults. Stage and validate package contents, reject unsafe paths and symlinks, verify release integrity, and preserve existing files. Record component-specific ownership and backups. On failure restore only the affected component. Never silently overwrite user files. Updates and removals must preserve other components and user settings. Do not enable Accelerator merely by installing Orbit or Glass.

## Accelerator compatibility
Distinguish verified, unverified and failed capabilities. Unknown hardware or compiler versions offer safe mode (original Steam behavior) or experimental mode (isolated tests, explicit opt-in). Enable only individually passing optimizations; retain original compiler and rollback. Hashes may verify integrity but must not be the sole compatibility criterion. Do not bypass existing compiler guards until replacement checks and recovery have been tested.

## Diagnostics
Default off. Preview an allowlisted report of hardware model, driver/compiler versions, benchmark summaries and sanitized errors. Exclude usernames, paths containing personal data, credentials, personal files and shader caches. Declining sharing never blocks experimental mode. No automatic upload until a destination and consent flow are approved.

## Release gates
Test all seven nonempty component combinations, missing prerequisites, repeat installs, independent updates/removals, interrupted installs, rollback, unknown hardware and compiler versions, and diagnostics opt-out. Verify actual Steam Gaming Mode UI on supported hardware before promoting from preview. Preserve MIT notices for all components.

License: MIT, Aurora contributors.
