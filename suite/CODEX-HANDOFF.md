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
