# Amendment 1: rerun of the sealed extension in results/run-2

Date: 2026-12-05. PROTOCOL.md and every sealed file are unchanged; `prt check-seal` reports no problems.

## What happened to run-1

- The sealed runner `scripts/run_protocol.py` was launched on 2026-12-02 into `results/run-1` through `scripts/launch_extension.py`.
- The session that started it ended at about 09:59 on 2026-12-02. The runner process stopped with it; no process was running on 2026-12-05.
- Kept as written: `results/run-1/per_image.jsonl` and `results/run-1/progress.jsonl`, 8 of 70 cohort images (ranks 1 to 7 of class n01440764 and rank 1 of the next class). `results/logs/run-1.log` is empty. No `summary.json` and no receipt exist for run-1, because the launcher writes the receipt only when the call returns.
- Measured pace in run-1: 8 images in about 26 minutes, about 195 s per image, so a full run is about 3.8 hours rather than the 2.7 hours in the protocol's cost estimate.

## Change

Only the run directory changes. The rerun goes to `results/run-2` with the same sealed runner, inputs and command line, as the protocol's failure handling section says. Run-1 is not resumed or merged: its 8 rows are reported only as a check on run-2 (same machine and versions, so per-image AUCs must agree within 1e-4 under the rerun tolerance).

## Exposure

The 8 run-1 rows are cohort scores produced by the sealed runner after the seal. They were not used to change any analysis choice. This is recorded in `results/exposure-ledger.md`.
