# Aurora Accelerator 2.0 Adaptive Engine — development branch

**Experimental source, not a stable release.** The 0.1.0 alpha on main remains unchanged. The live original installation on the test Ally has not been replaced.

## Implemented

- Native Steam replay recognition by AppID from the shader-cache path, with ambiguous mixed-app or malformed master-protocol invocations rejected. No Deadlock-only AppID restriction in the recognition code.
- Hardware fingerprint: CPU, schedulable logical CPUs, system RAM, PCI GPU/driver, kernel, Vulkan ICD metadata and RADV library digest. Profile key is also tied to the exact allowlisted Steam replay binary, original requested workers/deadline, input database identity and engine version.
- Conservative hardware-derived candidates: at most 16 workers, reserve one CPU thread, and estimate RAM headroom. These are *proposed* settings until measured. Profile selection modifies only the already-present worker and timeout arguments. Unknown, rejected and expired profiles forward unchanged.
- Opt-in automatic learning: an unknown eligible Steam replay queues one local request without stopping, benchmarking, or delaying the production workload beyond the small detection overhead. Queued tests are serviced later, when Steam and games have closed, via a user timer. If no timer is installed, `train-queued` is manual.
- One bounded training request per timer invocation. Two repeated baseline and candidate runs, reversed order on the second pass; fresh private copied inputs, separate cache, memory/temperature/battery safety checks and a per-run deadline. Only the separately created test process group can be stopped. No production cache deletion, no game-file modification.
- Candidate acceptance requires consistent reported total, no candidate worker crashes, no cached counter contamination, complete candidate coverage, two repeats, and either a repeatable speed improvement or substantially more reported completed work in comparable time for a failing baseline. Inconsistent denominators, invalid runs and source changes reject the profile. Benchmark outcomes are local only.
- Read-only process monitor: reports CPU-active, paused, new/exited and inactive states, never claims CPU use proves useful progress. It does not kill or attach to a production worker. It cannot see private driver compilation internals or prove a hang.
- Atomic per-user installer/restore with exact binary allowlist, separately retained original, no global Steam worker setting changes, no automatic migration of the existing 0.1/prototype wrapper. Refuses Steam/game activity and unknown binaries; Steam updates left intact.

## Smoke test / safety

Run `python3 -m unittest discover -s tests -v` and `python3 adaptive_engine.py status`. The latter is read-only. Monitor an AppID with `python3 adaptive_engine.py monitor --appid 1422450`. All automated tests use temporary paths and fixture executables.

**Do not install this development build yet on a working daily system.** It is not a Decky plugin and it has not been validated as a live production Steam wrapper. The current prototype and stable branch are deliberately preserved. GPU auto-training is restricted to a single AMD GPU using system RADV and the exact known Steam ELF; other vendors, multi-GPU, Flatpak, Windows, and different compiler versions remain unsupported. Native Steam paths only. Universal game recognition does not mean universal game optimization.

For developer testing only, on a disposable or separately backed-up native Steam install with all Steam/game processes fully exited, `python3 adaptive_engine.py install --confirm-preview --auto-train` installs the opt-in preview. It will refuse an existing alternate wrapper. Without the flag, no auto-training request is queued. The optional systemd user service and timer in `systemd/` are examples; copy both to the user's systemd user directory, reload the user manager and explicitly enable the timer only if you want unattended benchmarking. The timer will defer while Steam/game processes are active. It is not enabled by staging this code. `python3 adaptive_engine.py disable` disables optimization/queuing; `python3 adaptive_engine.py restore` restores the verified original when safe. Disable the user timer separately when no longer needed.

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
