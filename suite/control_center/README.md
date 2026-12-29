# Aurora Control Center — developer preview

MIT · Aurora contributors. Independent source prototype for the existing Suite.
Uses the same legacy Decky frontend contract as the current Orbit preview;
actual compatibility with installed Decky and Steam versions must be tested.
Not included in the production installer, no live activation, no privileged flags.

## Entry points
- Decky: compact dashboard, all modules, shortcut planning.
- Dedicated hardware menu: planned controller-first expanded overlay, sharing a
  single settings/service contract with Decky (not a second power controller).
  A larger Decky modal is now available when the legacy modal API is present;
  the hardware-triggered independent overlay remains planned.
- ROG Ally: suggest Armoury Crate, with configurable press, hold, double press.
  Xbox Ally models instead suggest the Library button. Preserve the user's existing shortcut; test conflicts with OpenGamepadUI and
  Steam before any binding. Keep a native-menu fallback and restore action.
- Other devices: explicit capture of a supported button, chord or keyboard
  shortcut, plus Decky-only option. Never assume vendor button names or grab
  input events globally. No live button capture is implemented in this preview.

The prototype reads DMI family hints, a single system battery's state of charge,
and system RAM usage estimate (used RAM percentage). Missing metrics
are unavailable, never fabricated. AMD CPU/GPU temperature readings are shown only for unambiguous hwmon sensors. FPS remains unavailable.
No telemetry, system writes, raw device input access or power operations are included. The optional home companion uses an asynchronous task within the existing Decky plugin to check the local Steam UI; no additional daemon is installed. A shortcut plan is a session-only unverified selection.

## Roadmap and acceptance criteria
- Preserve existing Accelerator, Orbit and Glass; retain standalone install choices,
  original pink/purple palette, hotfixes and safe activation flow. Add Control Center
  as optional after live validation, then module-specific install/disable/rollback.
- Shared provider layer: detect Steam, OpenGamepadUI/PowerStation, HHD, other Decky
  controllers and existing profiles. Do not run two TDP/fan writers. Unknown
  capabilities stay stock; require explicit consent and isolated tests.
- Pulse: frame-time-aware adaptive TDP within verified device limits; AC/battery
  profiles, hysteresis and fallback. Frost: firmware-safe curve bounds and failback.
- Battery: verified charge limits, runtime estimates and target battery life.
- Doctor: local actionable diagnostics, explain proposed changes, reversible repair,
  explicit preview/consent before any data sharing. Benchmark: repeatable local A/B
  runs, FPS/1% lows/frame times, temperature and power; do not accept unequal work.
- Vision: Gamescope/Proton-compatible scaling and optional frame generation only
  with per-game checks, latency disclosure and anti-cheat compatibility guardrails.
- Dynamic Island: lightweight volume/charge/Bluetooth/notification surfaces;
  no permanent overlay when idle, optional animation/reduced motion.
- Boot: separate reversible theme, no bootloader changes by default.
- Optional AI: local recommendations first, separate explicit network integration
  and consent if ever enabled. No autonomous system changes.
- Appearance: natural native gamepad focus order, translucent rounded cards,
  subtle transitions, legible type, display-aware sizing, no obstructive top-right
  bubble. Test 720p and 1080p, keyboard, touch, controller, reduced motion.
- Add a dedicated menu adapter only after supported input backend selection,
  shortcut collision checks, non-destructive installation and rollback tests.
  Preserve native Quick Access, game controls, suspend/resume, and button mapping.
  Protect existing private custom controls and never bundle private integration.
- Verify controller navigation and live overlay layering on ROG Ally Z1 and a device
  without the Armoury Crate button. No stable release until tested.

Run unit tests from the suite directory: python3 -m unittest test_control_center -v.
For development only: install the plugin source separately in a disposable Decky
environment through the version's supported local plugin workflow. Do not
overwrite any existing plugin. No production archive has been changed.

## Decky runtime hotfix (alpha.3)
Steam's legacy Decky context exposes React as SP_REACT. The frontend resolves
that object before falling back to global React. Verified live on the Xbox Ally:
the panel loads, battery/RAM/temperature readings render, module navigation and
shortcut planning work, and the expanded modal opens inside the viewport.
Actual physical controller navigation and hardware binding are unverified.
No power settings are changed.

## Integrated Home Control Center (alpha.4)

If Orbit is active, Down from a native Recent Games card opens the expanded
ring without leaving the Home page. The existing artwork remains fully visible; the expanded ring has no dimming veil. Locally rendered cover art animates from each original
card's position to the ring; Up reverses the animation. The native slots
remain in place and only their paint is hidden while the overlay is active.
Repeated Down is consumed rather than passing to hidden zero-size Steam
controls. Left/Right selects the center actions, A confirms, and Up/Back
returns to games. Wheel and pointer fallbacks are supported. Reduced motion
disables the cover and center animations.

The optional backend uses only the existing loopback Steam UI debugging
endpoint with a strict target allowlist. It does not enable debug ports or
transmit data externally. Four local sensor readings are refreshed while
the center is expanded. No game artwork is packaged, only already-loaded
cover sources are reused at runtime. No power optimization or hardware
button binding is performed.

The second live preview verified 11 covers, zero center overlaps, viewport
bounds, entry and exit animations, synthetic controller Down/Up events,
and the original 11 native slots after exit. The final glass revision was verified
with a transparent full-screen background, no cover overlaps, and an opacity
handoff into the original wheel with unchanged Home scroll position. Actual physical controller
navigation and persistent activation after reinstall are still unverified.

## Interactive Home module settings (alpha.5)

The Modules page uses selectable buttons in a three-column D-pad grid. A opens
a module, B returns to the previous page; Left/Right or A cycles a setting.
Up at the top of a page returns to its parent, and Up from Overview returns
to Home. Controls also accept pointer or keyboard input. An exit input guard
consumes repeated vertical navigation during the return animation. The cover
clones settle into native positions before an atomic paint handoff; the original
Steam focus is left untouched.

Local Steam Web UI preferences apply to the expanded cover size, motion,
glass tint and blur, visible sensors, live sensor updates, battery and
temperature highlighting, metric text, and the Home hint. Doctor performs an
in-page dashboard check. Accelerator, Benchmark, Boot and AI have honest
status pages, not fabricated hardware or service controls. Fan, TDP, charge
limit, benchmark execution and external AI integrations are not connected.
No device settings, boot files or game files are modified by these preferences.
Preferences persist in local Steam Web UI storage if available.

Verified on the Xbox Ally with synthetic Steam navigation events: A to open
Modules, Right to Glass, A to open, Down to Blur, Right and Left to change and
restore it, B twice, Up to close, repeated Up consumed, and Down to reopen.
Physical controller and perceived flicker still require user confirmation.

## Alpha 6 — interactive user service

Appearance combines Orbit, Glass, visual accessibility, the shortcut hint, and
Dynamic Island Steam toast previews. The user service polls only the existing
loopback Steam debugging endpoint; it does not start a debug server, expose a
network listener, store notifications, or send them externally. Toast previews
are ephemeral (5.5 seconds), opt-out in Appearance, and limited to visible text
from the notification toast window. A synthetic toast test is not proof that
every real Steam notification type works.

On a supported Linux gaming-user account with Node providing WebSocket, unpack
this ZIP and run `bash AuroraControlCenter/install-user-bridge.sh` as that user,
never root. The optional user service starts with the user's session. It
uses only fixed user-level actions. To remove it, run
`systemctl --user disable --now aurora-home-control.service` and remove the
user-installed service file and dedicated directory after confirming paths.
The Decky plugin remains a read-only fallback; no root hardware writes.

Accelerator recognizes the existing worker-only legacy user backend and uses
its explicit enable/disable commands, refuses active shader jobs, and reports
config/runtime acknowledgement separately. The newer offline worker-only
installer stays read-only while Steam runs. Eight workers are not universally
faster, and arbitrary worker counts or per-game overrides are not offered.
Lighting is shown only on a validated Ally four-packed-RGB ring sysfs interface,
with preset colors and brightness and driver readback. Other LED devices need
an adapter. No fan curve, charge-limit, TDP or boot writes are included.
Doctor reports prior local shader benchmark results when present; it does not
run a new benchmark. Boot shows readable BLS entries and firmware status; GRUB
configuration requires administrator permission and validation on the specific
device. AI Advisor is explicitly a local rule-based sensor recommendation tool,
not a model-based assistant; no prompts or telemetry are uploaded.
Health checks resolve to sensor status, partial availability, or a timeout.

Tested on a ROG Xbox Ally: four live sensors, enabled eight-worker status,
same-value 50% LED brightness confirmed by driver, boot entries and advisor
rendered, and a synthetic Steam toast delivered to the island. Real Steam
notifications, physical colors, and changes to the Accelerator worker count
remain to be verified by the user.

## Alpha 7 — floating bubbles and Gaming Sleep

The integrated Home center no longer has a single glass plate. It uses four
independent circular metric bubbles, a floating heading, rounded module and
setting pills with restrained highlights, and a transparent surrounding area.
Glass blur is capped at 24 px and there are no continuous decorative
animations; the existing entry/exit movements are retained.

Gaming Sleep defaults to On in Appearance. The unprivileged bridge checks local
same-user process metadata for positive Steam game IDs (ignoring known Steam
and shader helpers). A detected game session closes/hides only Aurora's Home
overlay and stops the bridge's Steam toast polling and sensor subprocesses.
It does not stop Steam, disable native Steam notifications, change the
Accelerator setting, alter game processes, or disable the separate Orbit/Glass
theme. It checks for game exit about every 3.5 seconds and resumes the home
bridge automatically. Game detection is heuristic; games launched outside
Steam or without its ID environment may not be detected. No process environment
contents are stored or transmitted. Disable Gaming Sleep in Appearance before
launching a game if Aurora needs to remain available. Regular sensor polling
while the center is open is reduced to about 4.5–6 seconds, with immediate
next-loop handling for explicit refresh and controls.

The existing user service installation script includes the gaming detection
module. Existing Decky packages can be updated independently. This is not a
measured FPS or battery-life guarantee.

## Alpha 8 — focus indicator and contrast

Steam's native focus outline is rendered as a separate sibling of its hidden
carousel card. The Home companion suppresses the observed focus-marker class
only while the Aurora center is expanded, restoring the native indicator at
the handoff without moving focus. The selector is tied to the observed Steam
UI classes; future Steam updates may require adapting it. Individual bubbles
use higher-opacity violet/rose glass, larger white labels and dark selected
text on pale pink/violet. The overall center remains transparent, with no
large background plate. No shader compiler settings are changed.

## Alpha 9 — continuous native Orbit transition

The Home companion now moves the actual Steam carousel slots and their native
visual transforms into the expanded ring. No game-cover clone or replacement
Library tile is created. Opening sets explicit translated destinations and
rotated scaled card targets; returning removes the expanded target while
keeping the same native elements, focus, and normal Orbit properties. The
animation finishes before restoring the separate Steam focus outline.
Library has the same translucent violet glass, four-tile symbol and text
at both sizes. Game artwork defaults to a subtle glass treatment (91% image
opacity), with a Solid option under Appearance. Ordinary Home carousel
navigation uses a matching eased 340ms movement. Reduced motion is respected.

Live verification on Xbox Ally: 11 native slots expanded, zero duplicate
cover nodes, zero overlap with individual dashboard controls, same Library
background and symbol, same native focus, zero rounded-pixel position drift
after return, no scroll jump, and live sensor status recovered. Actual
perceived smoothness and physical controller interaction still require
the user's confirmation.

## Control Center bubble polish (development branch)

The home overlay now gives its metric, module and action bubbles a brief staggered entrance when it opens or changes views. Focus has a clearer rose glow, and the metric bubbles have stronger light and contrast over game artwork. This is a one-shot animation; routine sensor refreshes do not restart it. The existing Animation Off preference and system reduced-motion setting suppress the new motion. Frontend and local bridge both use version 9. Live controller and 720p checks are still required before the next packaged preview.
