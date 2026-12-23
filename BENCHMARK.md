# Initial benchmark

## Device and procedure

- ASUS ROG Ally, AMD Ryzen Z2 A (8 logical CPUs), running Bazzite.
- Deadlock's installed Steam Vulkan shader pipeline databases; original Steam-supplied 64-bit Fossilize replay binary (see README fingerprint).
- Sampled graphics pipeline index range 350000–354000; compute and ray tracing range 0–0. The database may refer to dependencies beyond that range.
- Copy-on-write copies of the input databases, separate cold Mesa cache, replay cache and whitelist directories for each run; original production shader cache not written by the benchmark.
- Same command options and workload sample, changing worker counts and timeout. AMD RADV ICD explicitly selected, in-memory cache disabled for the experiment; 175-second per-run safety cutoff. Runs were sequential (baseline, eight workers, longer timeout).
- Fossilize's final progress counters and crash reports were parsed; the benchmark exit status alone was not considered sufficient.

## Interpretation

The original prototype's tuned run reported 5,365 graphics pipelines compiled versus 2,737 at baseline, with 51.12 versus 50.16 seconds elapsed. The longer timeout alone reported 5,255. Both tuned runs reported zero clean/dirty crashes; the baseline reported twelve clean worker crashes and zero dirty crashes. This suggests the longer per-worker deadline was an important factor in this workload. It is not a measurement of end-to-end game-launch time, in-game FPS, or a guarantee that compilation on every machine is faster.

All three runs returned exit code 0, but the reported totals vary between profiles. Compiled plus skipped did not reach the baseline's reported total. That makes the counters evidence of differing work completed, not identical-workload completion timing. More randomized, repeatable cold and warm tests with consistent denominators and memory/thermal measurements are needed.

No personal filesystem paths, executable files, logs, proprietary pipeline databases or generated cache contents are included. The JSON file contains only numeric aggregate results from the original device. This is measured evidence for the original prototype; the portable alpha has not yet undergone a production Steam integration test.

## Suggested tester report

- Hardware, operating system/version, GPU driver and Steam client version
- Compiler SHA-256 (not the binary)
- Stock and tuned elapsed time, shader progress/crash counters if available
- Whether warm-cache launch improved; power/temperature or memory pressure
- Install, disable, restore and Steam-update outcomes
- Redact personal paths and account details from every attachment.
