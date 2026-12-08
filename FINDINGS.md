# Findings

Paper: Integrated Decision Gradients (IDG), arXiv 2305.20052v2, AAAI 2024. Code: the authors' repository at commit 2c53059 (BSD 3-Clause). Question: does IDG's lower RISE deletion AUC than Integrated Gradients (IG) depend on what the deleted pixels are replaced with?

## Primary result

Label: separately implemented local validation (sealed run, then an independent validator recomputed every number from the per-image rows).

On 70 of 70 sealed cohort images (Imagenette validation, 10 classes, 7 images each, ResNet101 IMAGENET1K_V2), IDG's advantage is smaller when deleted pixels are replaced by a blurred copy than when they are replaced by 0 in normalised space (the baseline colour).

- Per image, D = deletion AUC of IG minus deletion AUC of IDG (lower AUC is better, so positive D favours IDG).
- Primary endpoint: mean of D_zero minus D_blur = 0.060, 95% bootstrap interval 0.023 to 0.100 (10,000 resamples, seed 0).
- The lower bound is above 0, which is the sealed rule for H1. The interval does not lie inside the 0.03 equivalence margin, so H0 is rejected.
- 22 of 70 images are discordant (IDG wins under one substrate and loses under the other), above the floor of 5.

## The control beside it

The control is IG with the same model, images, baseline, 50 steps and both substrates.

| Substrate | Mean AUC IG | Mean AUC IDG | Mean D (95% interval) | IDG lower |
|---|---|---|---|---|
| Zero (baseline colour) | 0.219 | 0.114 | 0.105 (0.075 to 0.136) | 58 of 70 |
| Blur (11 x 11, sigma 5) | 0.471 | 0.426 | 0.044 (0.016 to 0.073) | 48 of 70 |

IDG still beats IG under blur on average (interval above 0), but by less than half the zero-substrate margin. Under the zero substrate the ordering matches the paper's Table 1 (IG 0.181, IDG 0.108 on 5000 ImageNet images).

Mechanism check: on 70 of 70 images the straight-path logit had reached at least 80% of its rise by alpha 0.2. This is consistent with the stated mechanism (IDG weights gradients near the baseline, where the logit saturates), but it does not show that this mechanism causes the shrink.

## Baseline fidelity

Label: actual local execution, 10 development images (rank 0 of each class), zero substrate. IG 0.144, IDG 0.110 (reported 0.181 and 0.108); IDG lower on 7 of 10; mean difference 0.034, 95% interval -0.031 to 0.087. Within the tolerance stated before the run. These 10 images are not part of the 70-image cohort.

## What failed

- The first sealed run (run-1) stopped with its session after 8 of 70 images. It was kept unchanged and the full run was repeated into a new directory under AMENDMENT-1.md. The 8 run-1 rows match run-2 exactly (max difference 0.0, tolerance 1e-4).
- The cost estimate was wrong: the protocol said about 140 s per image (2.7 h); the full run took 5.2 h for 70 images, about 4.4 min per image.

## Checks on the result

- Validator (validate/validate_extension.py, numpy and stdlib only, no package code): recomputed the primary endpoint, all three intervals and every count from the per-image rows; all match. It rejected 6 of 6 deliberate corruptions of the rows.
- Clean rerun, partial (label: clean rerun, scope 2 of 70 images): images 9 and 70 of run-2 were recomputed in the same locked environment with empty caches; 10 of 10 compared fields matched, max difference 0.0.

## Limits

- One model (ResNet101), one data source (10 Imagenette classes, 70 images), one baseline (0 in normalised space, which is the ImageNet mean colour, not black), 50 steps, two substrates, CPU float32. Nothing here speaks to the paper's other models, metrics or the full ImageNet validation set.
- The interval on the primary endpoint is wide (0.023 to 0.100), so the size of the shrink is not pinned down; only its sign is.
- Blur deletion gives much higher AUCs for both methods (about 0.43 to 0.47 against 0.11 to 0.22), so part of the smaller absolute D may come from a compressed score range rather than from baseline matching. The sealed endpoint is an absolute difference, and no relative measure was registered.
- This is a difference in test setup, not a contradiction of the paper: the paper's zero-substrate ordering held here.

## Unrun

- Full clean rerun of all 70 images (about 5.2 h): `cd <workspace>/toolkit && PYTHONDONTWRITEBYTECODE=1 python3 -m prt heavy -- ./environment/.venv/bin/python -B ./rerun/rerun_subset.py results/rerun-2 $(seq 0 69)`
- A run on other hardware or on the full ImageNet validation set.
- Novelty search for prior work that crosses deletion substrate and attribution method (not searched at quick depth).
