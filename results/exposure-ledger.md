# Exposure ledger

Every look at data before the seal. The evaluation cohort must not be looked at before the seal.

| Date | Images | Selection rule | What was computed | Purpose |
|---|---|---|---|---|
| 2026-12-02 | 10 (Imagenette val, 1 per class) | rank 0: first correctly classified RGB file per class in sorted order | IG and IDG attributions, zero-substrate deletion AUC, early-rise share | Baseline fidelity and discriminating-power check |
| 2026-12-02 | every file up to rank 0 per class (count not logged) | images before and at rank 0 in sorted order | R101 top-1 prediction only, to find rank 0 | Selection of the development slice |

Not looked at before the seal: blur-substrate deletion on any image; any attribution or deletion score for ranks 1 to 7 (the evaluation cohort).

After the seal:

| Date | Images | Selection rule | What was computed | Purpose |
|---|---|---|---|---|
| 2026-12-02 | 8 of 70 cohort images (ranks 1 to 7 of n01440764, rank 1 of the next class) | sealed cohort rule, in runner order | all sealed per-image measures, written by the sealed runner to results/run-1 before the process stopped | Sealed run-1, incomplete; see AMENDMENT-1.md |
| 2026-12-05 | 70 cohort images | sealed cohort rule | sealed runner into results/run-2 | Sealed rerun under AMENDMENT-1.md |

On 2026-12-05 the run-1 rows were counted and the first 2 rows were printed while checking the crash; no analysis choice changed.
| 2026-12-05 | 2 of 70 cohort images (run-2 rows 9 and 70) | fixed indices chosen before rerun, one early and one last class | all sealed per-image measures, recomputed into results/rerun-1 | Clean partial rerun check; no analysis choice changed |
