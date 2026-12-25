# Shader cache audit (development)

Read-only analysis of recent Steam shader/content logs:
`python3 suite/shader_cache_audit.py 1422450`.
Use the Steam app ID for any installed game, or specify its Steam root with
`--steam PATH`. The tool reads at most 8 MiB per log, outputs JSON, does not
start, stop or interact with Steam, and never writes to the shader cache.

Use this before proposing optimization:
- Deduplicate queue messages by bucket and manifest. A repeated queue message
  alone does not show a redundant download.
- Identify completed bucket commits to new versions versus repeated commits
  of the same version. A changed manifest can legitimately require revalidation.
- Inspect planned new/reused bytes in shader transfer events, separately from
  game updates, and distinguish completed, superseded and interrupted replays.
- FOZ underflow messages are adjacent evidence only; they are not a definitive
  corruption diagnosis and must not trigger deletion.
- Compare warm driver cache size, effective cache configuration, driver build,
  game build, and replay duration in a controlled test after active work ends.
  If new manifests are the trigger, cache preservation alone cannot prevent
  Steam's full replay. Do not spoof manifest completion, bypass driver
  compatibility checks, modify Steam binaries or suppress necessary shaders.

The audit has no live UI integration or automatic optimization. Future work
should benchmark a safe cache-reuse improvement with unchanged driver/game
versions and no active compile before exposing an opt-in control.
