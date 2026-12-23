# Aurora Accelerator 2.0 Adaptive Engine — development branch

**Experimental source, not a stable release.** The 0.1.0 alpha on main remains unchanged. The live original installation on the test Ally has not been replaced.

## Development revision 2: idle-Steam training

Queued learning can now run while the native Steam UI is open, provided no recognized game, Proton/Wine launch or other shader replay is active. The original replay keeps priority: the benchmark is cancelled, its scratch process group is cleaned up and the request remains queued if production activity appears. Steam itself is never suspended. Detection is process-based and best-effort; not all games, downloads or non-Steam GPU workloads can be recognized. Use `train-queued --require-steam-closed` for the previous stricter guard. Installation and restoration still require Steam to exit. The timer remains opt-in and is not installed by staging.

Benchmarks wait for CPU cooldown (80°C start threshold when a sensor is available, 90°C abort), sample memory headroom and stop only their own process group. A canceled run never produces a winning profile.

## Implemented

- Native Steam replay recognition by AppID from the shader-cache path, with ambiguous mixed-app or malformed master-protocol invocations rejected. No Deadlock-only AppID restriction in the recognition code.
- Hardware fingerprint: CPU, schedulable logical CPUs, system RAM, PCI GPU/driver, kernel, Vulkan ICD metadata and RADV library digest. Profile key is also tied to the exact allowlisted Steam replay binary, original requested workers/deadline, input database identity and engine version.
- Conservative hardware-derived candidates: at most 16 workers, reserve one CPU thread, and estimate RAM headroom. These are *proposed* settings until measured. Profile selection modifies only the already-present worker and timeout arguments. Unknown, rejected and invalidated profiles forward unchanged.
- Opt-in automatic learning: an unknown eligible Steam replay queues one local request without stopping, benchmarking, or delaying the production workload beyond the small detection overhead. Queued tests are serviced later, when Steam is idle and no recognized game or replay is running, via a user timer. If no timer is installed, `train-queued` is manual.
- One bounded training request per timer invocation. Two repeated baseline and candidate runs, reversed order on the second pass; fresh private copied inputs, separate cache, memory/temperature/battery safety checks and a per-run deadline. Only the separately created test process group can be stopped. No production cache deletion, no game-file modification.
- Candidate acceptance requires consistent reported total, no candidate worker crashes, no cached counter contamination, complete candidate coverage, two repeats, and either a repeatable speed improvement or substantially more reported completed work in comparable time for a failing baseline. Inconsistent denominators, invalid runs and source changes reject the profile. Benchmark outcomes are local only.
- Read-only process monitor: reports CPU-active, paused, new/exited and inactive states, never claims CPU use proves useful progress. It does not kill or attach to a production worker. It cannot see private driver compilation internals or prove a hang.
- Atomic per-user installer/restore with exact binary allowlist, separately retained original, no global Steam worker setting changes, no automatic migration of the existing 0.1/prototype wrapper. Refuses Steam/game activity and unknown binaries; Steam updates left intact.

## Smoke test / safety

Run `python3 -m unittest discover -s tests -v` and `python3 adaptive_engine.py status`. The latter is read-only. Monitor an AppID with `python3 adaptive_engine.py monitor --appid 1422450`. All automated tests use temporary paths and fixture executables.

**Do not install this development build yet on a working daily system.** It is not a Decky plugin and it has not been validated as a live production Steam wrapper. The current prototype and stable branch are deliberately preserved. GPU auto-training is restricted to a single AMD GPU using system RADV and the exact known Steam ELF; other vendors, multi-GPU, Flatpak, Windows, and different compiler versions remain unsupported. Native Steam paths only. Universal game recognition does not mean universal game optimization.

For developer testing only, on a disposable or separately backed-up native Steam install with all Steam/game processes fully exited, `python3 adaptive_engine.py install --confirm-preview --auto-train` installs the opt-in preview. It will refuse an existing alternate wrapper. Without the flag, no auto-training request is queued. The optional systemd user service and timer in `systemd/` are examples; copy both to the user's systemd user directory, reload the user manager and explicitly enable the timer only if you want unattended benchmarking. The timer will defer while recognized game/replay processes are active, and abort its own test if they appear. The optional strict mode also requires Steam to exit. It is not enabled by staging this code. `python3 adaptive_engine.py disable` disables optimization/queuing; `python3 adaptive_engine.py restore` restores the verified original when safe. Disable the user timer separately when no longer needed.

## Actual hardware sample, 2026-12-23

On the original Bazzite ROG Ally (AMD Ryzen Z2 A, 8 logical CPUs, AMD GPU), the staged code detected the machine and verified the original executable. A manually initiated, isolated four-run graphics replay smoke test used a copy of Cities: Skylines (AppID 255710)'s shader database. Steam was open but no game/replay was active; this was separately guarded and did not exercise unattended training. The source file hash was unchanged after the sample. The original Deadlock cache and active installation were not modified.

| Profile | Wall time | Compiled | Total | Skipped | Clean worker crashes |
| --- | ---: | ---: | ---: | ---: | ---: |
| 6 workers / 10s | 1.556s | 796 | 1166 | 370 | 0 |
| 7 workers / 60s | 1.546s | 804 | 1174 | 370 | 0 |
| 7 workers / 60s | 1.549s | 804 | 1174 | 370 | 0 |
| 6 workers / 10s | 1.544s | 796 | 1166 | 370 | 0 |

No profile passed: totals differ and measured durations were nearly identical. The engine rejected the candidate, so this is evidence that the rejection gate works, not a speedup or a compatibility certification. The sample used the initial staging revision; timing resolution and hardware identity were tightened afterward. No real game profile has been auto-enabled. This is a small graphics sample, not proof of full graphics/compute/ray-tracing optimization.

## Next validations before deployment

- Integration tests on a disposable Steam install, including actual wrapper execution under Steam runtime, update/disable/restore, timer races and game launch while queued training runs.
- Additional graphics, compute and ray-tracing coverage, larger randomized samples, repeat warm-cache and full-job measurements, more hardware/driver fingerprints.
- Optional Decky interface using read-only status and controls; user-visible profile decisions, queue status, and conservative diagnostics. No new Decky integration is shipped in this branch.


## Ratchet & Clank: Rift Apart isolated sample (2026-12-23)

A manual test of the previous staging revision used copies of one existing shader database on the same Bazzite Ally; the original file hash was unchanged. Range: 3,000 graphics and 1,000 compute pipeline indices. Five complete runs reported 2,997 compiled graphics, 3 skipped; 926 compiled compute, 74 skipped; zero clean/dirty crashes. Six-worker baseline 75.477 s; seven workers/60 s 71.970 and 69.969 s; eight workers/60 s 67.149 and 66.557 s. The final six-worker baseline was interrupted after 25.237 s by the 90°C safety limit. No validated profile or full-game speedup claim: only one complete baseline and the test was manually guarded. Eight workers were outside the current conservative automatic candidate budget. Cooldown safeguards were added after this test.

### Revision 2 idle-Steam smoke tests

All 40 local fixture tests passed (22 adaptive tests also passed on the Ally). With Steam open, the strict guard reported busy while the new training guard reported idle. A synthetic game process using a SteamAppId environment variable appeared during a fixture replay; the benchmark stopped in 0.542 seconds, leaving the simulated game and Steam running. A real isolated Cities: Skylines graphics sample then completed in 3.619 seconds (1,883 compiled, 1,943 reported total, 60 skipped, zero crashes), source hash unchanged and Steam still open. These are guard/isolation smoke tests, not a performance comparison or proof that every game or download is detected. The opt-in timer and wrapper remain uninstalled on the test device.

## Revision 3: architecture-aware worker candidates

Hardware detection now reads the process's allowed CPU topology (SMT sibling groups, CPU vendor/family/model, kernel-reported capacity or Intel core type when present, and shared L2/L3 cache layout). It uses physical core count or reported high-capacity core count to propose a core-first candidate, compared with a conservative logical-thread candidate. It does not pin threads, change CPU frequency, assume a processor's performance from its marketing name or claim universal support. Missing/inconsistent topology falls back to the existing conservative candidate rules. The new topology is included in the profile fingerprint.

43 local fixture tests passed (25 adaptive tests on the Ally). Actual detection on the AMD Ryzen Z2 A reported four physical cores, eight schedulable logical threads, four shared SMT pairs, 512 KiB L2 per core and 4 MiB shared L3. Proposed candidates for a six-worker/10-second baseline: four workers/30 seconds and seven workers/60 seconds. These are hypotheses, not validated performance profiles. No live wrapper or timer was installed.
