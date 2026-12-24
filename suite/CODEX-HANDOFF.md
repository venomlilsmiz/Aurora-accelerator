# Codex handoff — Aurora Suite Manager

Branch: suite-manager-dev (based on aurora-suite-preview). Do not merge to main or modify live Steam until validated.

## User requirements
One-click launcher with independent selection, installation, updates and removal of Accelerator, Orbit and Glass. MIT for all three, credited to Aurora contributors. Preserve original pink/purple styling (#230920, #ffeffb, #d7a8cc, #fa6ac1, #ee9bfc, #4e1c45). No unnecessary background process. Consult user on major decisions only. Unknown hardware/compiler: safe mode preserves Steam defaults; optional experimental mode uses isolated tests and enables passing optimizations individually. Optional diagnostics with preview and consent; no usernames, credentials, personal files or shader caches. Opt-out must not block experimental mode.

## Work committed
- suite/MANAGER-DESIGN.md: design requirements.
- suite/manager.py: Tkinter selection and read-only preflight preview.
- suite/preflight.py: preliminary directory/source checks, not compatibility proof.
- suite/staging.py: temporary staging and exclusive file copies.
- suite/transaction.py: workspace-only new-file transactions, hash and device/inode tracking, journal integration, rollback.
- suite/ownership.py: atomic component ownership JSON records.
- suite/journal.py: durable event records and basic interrupted-state inspection.
- suite/recovery.py: read-only assessment; never deletes ambiguous files.
- suite/test_manager_safety.py: seven tests written, NOT executed.
Latest implementation commit: ecece1ef735515242621b38da77f396163a942b7.

## Next actions
1. Fetch branch and run python3 -m unittest discover -s suite -p test_manager_safety.py -v; run existing suite tests and compile checks. Inspect manager.py for undefined names and validate source paths against actual package manifests.
2. Audit transaction correctness: exclusive creation, symlink/TOCTOU risks, inode reuse, directory fsync, journal state validation, single-writer locking, ownership record validation, crash windows and rollback conflict handling. Never infer ownership solely from identical bytes or inode. Keep ambiguous recovery manual. Add fault-injection tests.
3. Integrate actual package adapters using existing package.py and component manifests. Implement isolated install/update/remove with backups, durable ownership and recovery; validate in temporary directories before live use.
4. Implement capability-based compiler/hardware detection and safe/experimental flow; replace exact compiler guard only after isolated validation. Preserve existing Steam defaults on unsupported systems.
5. Wire actual actions into launcher, preserve palette, test independent component combinations, package one-click launcher and standalone components. Verify on Bazzite/ROG Ally with user approval before modifying live environment.

No live installation was changed. No new release archive was built. All new modules are untested; do not present them as production-ready.

## Continuation milestone — isolated lifecycle rehearsal

Validated the original 54 tests (11 suite and 43 engine). Added a private,
single-writer workspace, validated journal transitions and ownership records,
pinned in-process rollback identities, and conservative uncertain-commit handling.
Added package adapters using the existing standalone ZIPs and checksum list.
The manager now offers install/update/remove **rehearsals**, not live actions.
The active registry is published atomically; prior generations and interrupted
staging files are kept for review, not automatically deleted. The package
checksum is an integrity check relative to the supplied manifest, not publisher
authentication. The workspace is not a security boundary against a malicious
same-user process.

Read-only capability hints distinguish ambiguous Steam layouts and unknown
compiler formats; safe mode preserves defaults, and diagnostics opt-out does not
block the experimental rehearsal plan. No experimental compiler execution or
live worker tuning has been implemented in the manager. The existing legacy
compiler guards remain in place.

Validation: 21 suite tests + 43 accelerator/adaptive tests passed; Python compile
checks and existing archive/hash/JS checks passed. All seven selection
combinations, repeat installs, independent updates/removals, corrupted archives,
modified files, writer contention, uncertain commit, and failed registry publish
were exercised in temporary directories. The Tk GUI itself has not been tested
on a handheld/display. No release or live Steam modification was made.

Next: review the private-workspace threat model and durability/fault matrix;
design target-specific live adapters with verified ownership and explicit
activation; build safe worker-only capability validation without replacing Steam
executables; implement opt-in isolated compiler testing and preview-only
diagnostics; validate via a separately approved Bazzite session. Do not merge
to main or release until live validation is complete.

## Continuation milestone — target-layout rehearsal and portable launcher

Added a target-specific rehearsal that creates a **new private fake home**
with the expected Aurora Accelerator, Decky plugin and CSS Loader theme folders.
It stages exact package members, refuses unmanaged targets (including empty
competing folders), checks separate ownership receipts, and uses Linux atomic
no-replace directory publication. Each component has a durable pending intent.
Updates/removals retain the previous directory as a backup; interruptions block
further operations for manual review. No real home can be adopted by the public
rehearsal constructor; no component code or Steam executable is run. These
primitives still need validation against real Decky permissions, component
activation/reload and the real target filesystem before a live adapter is exposed.

The Tk manager now runs this target-layout rehearsal and offers a local
allowlisted diagnostic preview and experimental planning toggle. Diagnostics
remain local regardless of the opt-in flag. No experimental performance test
or live optimization is enabled. Added a portable shell launcher and
reproducible manager ZIP builder (the ZIP is a preview, not a release).
The extracted preview passed imports, package preflights and fake-home
installation of all three components.

Validation: 30 suite tests plus 43 engine tests (73 total), Python compile,
archive reproducibility, syntax and checksum checks. Real GUI/display and live
Bazzite installation are still unverified. No real Steam, Decky or CSS Loader
installation was changed, no public release was published, and main is untouched.

## Bazzite validation milestone

The portable preview was built and extracted on a real Bazzite system. All 73 automated tests passed there, the launcher dependency check passed, and a Tk GUI smoke test using a virtual display exercised install/remove of all three components and the local diagnostic preview. A final read-only comparison confirmed that existing installed UI files, the Steam worker configuration and the original compiler were unchanged. No live package activation, compiler performance benchmark or on-screen Gaming Mode UI test was performed. Live replacement remains gated because an existing customized installation must not be overwritten. Only aggregate test outcomes are recorded here; no diagnostic payload or user-specific paths are included.

## Side-by-side Glass live validation

A distinct, disabled Glass validation theme was installed into the real CSS Loader theme directory using atomic no-replace publication and package verification. The original customized Glass and Orbit directories and stock Steam compiler were unchanged. In the live Steam UI engine, the validation styles parsed and attached temporarily in Big Picture, Quick Access and Main Menu; each test restored the original adopted styles before returning. Persistent CSS Loader activation/discovery was not verified: the loader uses an embedded Python environment and the system interpreter lacked its aiohttp dependency. The validation theme remains disabled. Do not replace the existing customized Orbit plugin; a separate activation/rollback plan is needed. Aggregate outcomes only; no private paths or diagnostic payloads.

## Isolated compiler capability check

The stock compiler on Bazzite successfully ran a copied binary's `--help`
in a bubblewrap sandbox with no mounted Steam home, shader caches, network,
or GPU devices. Both worker-count and timeout options were detected. This is
an interface check only, not proof of GPU/compiler compatibility, speedup, or
permission to modify a Steam executable.

Added `suite/compiler_probe.py` and a separate, explicit experimental-mode
button in the portable manager. The probe defaults off, copies only a regular
ELF executable, runs with bounded output/time and no unsandboxed fallback,
returns allowlisted capability booleans, and never tunes live Steam. The
portable package includes the probe. Five new tests cover opt-in, sandbox
failure, unsupported formats, symlinks and privacy. All 35 suite and 43 engine
tests passed in the development environment (78 total). No compiler replacement
or persistent experimental activation was performed.

## Compiler-probe Bazzite verification

All 78 tests passed on Bazzite after fetching the new branch. The packaged launcher built and extracted successfully; a virtual-display GUI check exercised both the safe-mode gate and the explicit experimental button. The packaged sandbox probe detected the two options and correctly reported performance unverified. The installed stock compiler remained unchanged and the existing worker setting remained active. No live activation or diagnostics upload occurred.

## Live file placement and worker benchmark milestone

The explicit live-file action now independently places Accelerator safe tools,
a distinct managed Glass theme, and Orbit only when its actual target is absent
and user-writable. It refuses existing unmanaged installations, stages outside
loader-scanned directories, uses atomic no-replace publication, retains backups
outside loader folders, and blocks retry after an interrupted publication.
Accelerator's live payload excludes the legacy wrapper and does not alter Steam
configuration. Activation remains separate through the supported loader;
modified/activated targets with extra files need manual review. Added a scrollable
manager layout for smaller screens and portable launcher packaging.

Two local shader comparisons were performed on Bazzite using copied pipeline
inputs and the original compiler, with the existing idle, temperature, battery,
memory and timeout guards. One sample compiled no pipelines. The other compiled
nonzero graphics work with zero crashes, but six versus eight workers had unequal
reported denominators and almost identical timings; no winner was accepted.
Source and compiler integrity were verified after both comparisons. Added a
manual developer benchmark CLI and regression coverage rejecting no-work,
non-finite timing and over-counted evidence. No new tuning is automatically
enabled and no raw shader data is uploaded. 40 suite and 44 engine tests passed
in the development environment. Live loader activation remains a separate test
on a clean/unmanaged device rather than overwriting a customized plugin.

## Live manager Bazzite verification

All 84 automated tests passed on the target Bazzite handheld after fetching the
implementation commit. The reproducible portable launcher was built and extracted,
its dependency check passed, and a virtual-display GUI test exercised the actual
live installation action. An unmanaged, privileged Orbit target correctly blocked
the combined selection before publication; deselecting Orbit allowed verified
placement of the safe Accelerator tools and a separate managed Glass theme.
The manager fit within 640 by 660 pixels in the test. Original customized Orbit
and Glass files and the Steam stock compiler passed integrity comparisons. The
existing worker-only setting remained enabled at eight workers with no repair
needed, and no production replay was active during verification. The existing
Commander control and plugin loader services were active. Persistent Glass
activation and updated Orbit activation remain unverified; do not replace or
restart the existing customized plugin automatically. No reboot or new tuning
was performed. No user-specific diagnostics are included.

## Customized installation migration review

Real Gaming Mode verification found the existing Commander indicator green,
with the dropdown opening within the 1044x587 viewport, accurately displaying
Connected and a Disconnect action. The dropdown was closed without invoking
that action. Existing custom Glass CSS and Orbit components differ substantially
from the public distributable; a direct replacement would discard device-specific
functionality. Added a read-only manager migration review of existing Glass and
Orbit, reporting changed, extra, missing, and unsafe file counts without reading
extra file contents, adopting ownership, or uploading data. 86 automated tests
passed in development. The installed device disconnected before additional live
checks; no migration or persistent activation was performed.

## Follow-up live verification and migration

The device reconnected. All 86 automated tests passed on Bazzite, and the
new manager migration-review preview was built, dependency-checked, and
installed side-by-side. Its application-menu shortcut was updated with the
prior shortcut retained as a backup. The original customized Glass theme was
kept active and its original home CSS was preserved byte-for-byte as a prefix;
only the packaged static focus-visible glow rule was appended after a verified
backup. The loader applied the new rule in the real Gaming Mode document;
Orbit and the live Commander status remained active. The standalone managed
Glass theme was not enabled because it lacks the local custom additions.

The real Commander dropdown opened and closed, and the green connected state
was verified. An offscreen clone of the actual control confirmed green, pulsing
yellow, and red computed colors without disconnecting the remote session.
Actual connecting/disconnected transitions and controller-input tests remain
unverified. The Orbit migration candidate preserves the customized frontend
and existing local integration, adds backend URL checks and serialized cleanup,
and passed syntax and mock lock/failure tests. It remains staged outside the
loader directories; the privileged installed plugin was not replaced or reloaded.

Four additional copied-input shader samples were attempted: two yielded no
compiled work; one four-run comparison had equal denominators (711 compiled,
289 skipped each) with mean 1.776 s at six workers versus 1.676 s at eight,
insufficient for the predeclared repeatability threshold. Another sample had
unequal denominators and clean crashes, so it was rejected. All sources and
stock compiler remained unchanged. Existing worker-only mode remains active;
no new performance setting or reboot was applied. Only aggregate results are
recorded; device-specific code, credentials and data remain local.

## Public worker-only packaging and privacy gate

The user explicitly excludes Desktop Commander/status dropdown and any private
remote-control integration from public Aurora releases. Existing device-local
controls remain untouched. The public Accelerator 2.1 preview now ships a
config-only worker controller, isolated probe, and safe tools; the prior
wrapper-containing Accelerator and suite ZIPs were removed from the development
branch distribution directory. Legacy historical research sources are not
bundled. The manager offers explicit status/enable/disable controls separately
from package placement. Existing worker directives are not adopted; native
Steam must be fully closed before any write and unknown compilers remain stock.
The local private receipt records exact prior config bytes and refuses external
edits. No compiler executable is written. Public archive checks reject private
control names/device paths and wrapper or training files. 95 tests passed in
the development environment; actual live clean-device worker activation remains
unverified. Do not merge to main or publish a stable release before validation.

## Public worker-only Bazzite verification

All 95 tests passed on the handheld after fetching the worker-only package
commit. The portable manager was built, dependency-checked, and installed in
a separate versioned launcher. Its desktop shortcut was updated with a backup.
The managed Accelerator tools were updated, standalone package status ran,
and the GUI on a virtual 1280x720 display correctly reported the preexisting
worker directive as unmanaged and refused enable/disable while Steam was
running. The original Steam compiler and config were byte-for-byte unchanged.
The manager ZIP has been published on the development branch with a separate
SHA-256 checksum; nested archive privacy scans passed. The local and Bazzite
builds have identical per-member bytes (ZIP compression differs). Clean-device
live worker activation and public Orbit activation are still unverified. Do not
replace the customized Orbit or private connection setup automatically. No reboot
or stable release was performed.

## Polished installer interface

The manager now uses rounded pink/purple component cards, a single prominent
install action, a dedicated review/confirmation screen, an indeterminate
animated progress indicator driven by a background installation worker,
and an explicit completion or review-required screen. Advanced controls,
including rehearsal, migration review, diagnostics, compiler probe and worker
settings, remain available in a separate window. Existing installer safety
boundaries and package formats are unchanged. Fixed generator selection across
all eight combinations. 96 automated tests passed locally. On Bazzite, a
fake-home GUI simulation installed all three component file sets, captured the
four screens, and verified independent selection and compact 480x500 layout.
The progress capture used a temporary simulation gate, not a production delay.
No Steam/Gaming Mode files or private controls were changed. Public Manager
1.0.0-alpha.3 ZIP replaces the previous manager preview.

## Guided post-install activation

Default Install now prepares verified Orbit ZIP and separate named Glass theme
folder outside all loader-scanned directories, even on a clean home without
Decky. It places Accelerator tools independently. Existing custom plugins are
never overwritten. Completion distinguishes prepared files from activation,
links official Decky and CSS Loader instructions, opens the exported packages,
and offers explicit optional eight-worker enablement without visiting Advanced.
Steam must fully exit before a change, existing worker directives remain
protected, and an unknown compiler remains stock. No automatic loader install,
privilege escalation, automatic Steam shutdown, or executable change occurs.
A local activation note and previous guide are available after closing the
installer. Existing managed-file update/remove operations remain separate.
99 automated tests passed locally. Manager preview alpha.4 replaces alpha.3.

## Orbit header backplate hotfix

Reported bug: an empty elongated pink pill at the upper right of the Orbit home.
Live computed styles identified the older Glass header ::before rule winning
against the bubble-hiding rule when a second stylesheet was present. Scope the
higher-specificity suppression to the active Orbit marker and header ID, set
content:none, opacity:0 and pointer-events:none for idle and focused states.
The fix is included in both public Glass and Orbit (1.1.0-alpha.2); Orbit runtime
version 5 forces reload of the revised script. Other pages and Glass-only mode
are not targeted. Live verification confirmed the backplate no longer generates
content in idle or focused states, the nine header children remain unchanged,
Orbit and existing device-local controls stay active. The customized active
Glass file was backed up and patched; because its loader did not refresh
immediately, a matching live-session CSS rule was applied as well. Persistent
loader refresh after restart remains to be verified; no reboot was performed.
100 local automated tests passed, including a package regression check.
No private remote-control code is included in the public archives.

## Orbit left-edge divider hotfix

Live Steam inspection identified a native empty Recent Games separator
(`raCwrRi6010-`) with a two-pixel gradient exposed by the Orbit wheel.
Hide only its background inside the active Orbit marker and virtualized
list item. Preserve the element, geometry, focus and scrolling. The live
custom Glass stylesheet was backed up and patched; a session rule verified
the gradient changed to none with unchanged bounds and all twelve native
list children retained. No other themes, Steam binaries, button settings
or private controls were modified. Persistent reload remains to be checked.
