# Aurora Accelerator

> **Adaptive Engine development branch:** see [ADAPTIVE-DEVELOPMENT.md](ADAPTIVE-DEVELOPMENT.md) for the experimental 2.0 work, including idle-Steam training (development revision 3). The original release instructions below describe 0.1.0 only.

**A reversible shader replay tuning experiment for Linux gaming handhelds.**

`0.1.0-alpha.1` · MIT · Independent community project

Aurora Accelerator helps Steam's existing Fossilize replay finish more shader compilation work rather than lowering game graphics quality or turning off shader pre-caching. It was developed on a Bazzite-powered ROG Ally while investigating repeated Deadlock shader processing.

> **Experimental technical preview, not a general compatibility release.** The original implementation was benchmarked on one device. This portable CLI has passed simulated installation, rollback and argument-forwarding tests; it has not yet been end-to-end tested against live Steam. Testers should be comfortable restoring a Steam client and report results. Do not use it on an unsupported build or your only essential gaming installation.

## Results on the original prototype

| Profile | Workers | Per-worker deadline | Elapsed | Reported compiled pipelines | Reported clean worker crashes |
|---|---:|---:|---:|---:|---:|
| Baseline | 6 | 10 s | 50.16 s | 2,737 | 12 |
| Longer timeout | 6 | 60 s | 55.52 s | 5,255 | 0 |
| Longer timeout + 8 workers | 8 | 60 s | 51.12 s | 5,365 | 0 |

The tuned run reported **96.0% more compiled graphics pipelines** (which corresponds to about 92% more reported compiled pipelines per second) in roughly the same elapsed duration. The reported totals differed, and this is one sampled workload, not evidence that all games will launch twice as fast. See [BENCHMARK.md](BENCHMARK.md) and [benchmark-results.json](benchmark-results.json).

## What it changes

- For a narrowly matched Steam-managed Deadlock (app ID 1422450) Vulkan replay, the wrapper changes the stock per-worker timeout from 10 to 60 seconds.
- The optional eight-worker setting adjusts Steam's **global background shader processing** configuration. It is not required for using the timeout wrapper and may increase CPU and memory use.
- Other games, nonmatching invocations and disabled mode are forwarded unchanged.
- Keeps the original Steam executable locally, verifies its SHA-256 fingerprint, and supports restoration. Never ships a Steam binary or proprietary shader cache.
- No daemon, root access, network calls, telemetry, overclocking, graphics reductions or game-file modifications.
- After Steam updates its binary, the wrapper may no longer be active. The controller never automatically patches a new Steam version.

## Supported configuration

- Native Linux Steam with `~/.local/share/Steam/ubuntu12_64/fossilize_replay`.
- Python 3.10+ and Bash on Linux; an ordinary user account (never sudo).
- One exact Steam-distributed ELF compiler fingerprint is allowlisted, based on the original benchmark: `5c5ec667c526bda3ec4cebd4c9db3a0559f7d10620f18174d51a1aa0db561805`.
- Deadlock only for v0.1.0-alpha.1. Eight available logical CPU threads required if opting into eight-worker tuning.
- Flatpak Steam, Windows, alternate installation layouts, other Steam builds and other games are **not supported** by this preview.
- The original Aurora Orbit installation must be restored first; this tool will not overwrite an existing wrapper.

The exact hash restriction may prevent the majority of current users from installing. That's intentional until more build versions can be tested.

## Test locally before installing

Download or clone this repository into a normal user folder. From that folder:

```sh
python3 -m unittest discover -s tests -v
python3 accelerator.py status
```

Fully quit Steam, including any background shader jobs, before using any command that changes files. In Gaming Mode, switch to Desktop Mode and exit Steam from its tray/menu. Keep this repository folder for rollback. Do not run when Steam is actively installing an update.

### Install timeout optimization (opt in)

```sh
python3 accelerator.py install
```

Alternatively, to explicitly opt in to both the timeout optimization and the **global** eight-worker setting:
```sh
python3 accelerator.py install --eight-workers
```

Restart Steam manually. Launch Deadlock normally with shader pre-caching enabled. Monitor performance and temperatures. No changes will be made if the known binary check fails. Do not bypass it. If the exact Steam binary is unsupported, remain on stock and report the hash/version without sharing account information.

### Disable, re-enable or restore

First exit Steam completely again.

```sh
python3 accelerator.py disable
python3 accelerator.py enable
python3 accelerator.py restore
```

These are alternatives: disable leaves the forwarding shim installed; enable reactivates it; restore removes it and puts back the verified original where the shim is still installed. If the Steam binary or configuration was independently changed, the tool will not overwrite those changes. It keeps recovery data and reports a warning for manual review. Restart Steam manually when finished.

The local recovery state lives under `~/.local/share/aurora-accelerator-preview/`. An interrupted install may require running `restore`. If the original backup fails verification, do not delete or overwrite it blindly; use Steam's client repair/update mechanism or seek help. If the config changed, review only the `unShaderBackgroundProcessingThreads` setting. Do not publicly attach state files, full logs, or shader databases; these can contain private filesystem paths and proprietary data.

## Roadmap

- Real-world install, disable, update and restoration testing for additional Steam versions.
- Repeated cold-cache A/B tests and warm-cache game-launch measurements.
- More AMD and other supported Linux GPU configurations; opt-in per-game profiles.
- A separate Decky plugin with live progress, status, and control. The original private prototype has Gaming Mode integration; this public CLI does **not** install that UI.

## Credits and disclosure

Aurora Accelerator contributors. Released under MIT for the original project code. Steam, Deadlock and Fossilize belong to their respective owners; no affiliation with Valve, Bazzite, ASUS or Decky.

The technique builds on existing Steam/Fossilize functionality and previously documented timeout and worker-count tuning:
- [Fossilize #318 — timeout comparison](https://github.com/ValveSoftware/Fossilize/issues/318)
- [Fossilize #256 — compilation delays and background threads](https://github.com/ValveSoftware/Fossilize/issues/256)

This is a community experiment, not a new shader compiler or a claim of being the first optimization of this kind.
