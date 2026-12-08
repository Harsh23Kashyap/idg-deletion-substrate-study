# Claims

Every sentence and number intended for the site or the email, with its evidence label and source. C6 is retired; the paper's reported values sit in C7.

## C1

On 70 of 70 sealed cohort images, IDG's deletion advantage over IG is smaller when deleted pixels are blurred than when they are set to the baseline colour: mean paired change 0.060, 95% bootstrap interval 0.023 to 0.100.

- Label: separately implemented local validation
- Evidence: results/run-2/summary.json#/primary_mean_delta, results/run-2/summary.json#/primary_ci95, results/run-2/summary.json#/n, results/extension-validation.json#/passed
- Display values: 70, 0.060, 95, 0.023, 0.100

## C2

Under the zero substrate, mean deletion AUC is 0.219 for IG and 0.114 for IDG; IDG is lower on 58 of 70 images, and the mean advantage is 0.105 (95% interval 0.075 to 0.136).

- Label: separately implemented local validation
- Evidence: results/run-2/summary.json#/means/zero_IG, results/run-2/summary.json#/means/zero_IDG, results/run-2/summary.json#/idg_lower_zero, results/run-2/summary.json#/mean_D_zero, results/run-2/summary.json#/ci95_D_zero
- Display values: 0.219, 0.114, 58, 70, 0.105, 95, 0.075, 0.136

## C3

Under the blur substrate, mean deletion AUC is 0.471 for IG and 0.426 for IDG; IDG is lower on 48 of 70 images, and the mean advantage is 0.044 (95% interval 0.016 to 0.073).

- Label: separately implemented local validation
- Evidence: results/run-2/summary.json#/means/blur_IG, results/run-2/summary.json#/means/blur_IDG, results/run-2/summary.json#/idg_lower_blur, results/run-2/summary.json#/mean_D_blur, results/run-2/summary.json#/ci95_D_blur
- Display values: 0.471, 0.426, 48, 70, 0.044, 95, 0.016, 0.073

## C4

22 of 70 images are discordant: IDG wins under one substrate and loses under the other.

- Label: separately implemented local validation
- Evidence: results/run-2/summary.json#/discordant_zero_vs_blur
- Display values: 22, 70

## C5

On 70 of 70 images the logit reached at least 80% of its rise by alpha 0.2, consistent with early saturation, which does not by itself show the cause of the shrink.

- Label: separately implemented local validation
- Evidence: results/run-2/summary.json#/mechanism_share_rise_ge_0.8
- Display values: 70, 80, 0.2

## C7

On 10 development images, IG scored 0.144 and IDG 0.110 (the paper's Table 1 reports 0.181 and 0.108 on 5000 ImageNet images), with IDG lower on 7 of 10, within the tolerance stated before the run.

- Label: actual local execution
- Evidence: results/baseline/summary.json#/mean_IG, results/baseline/summary.json#/mean_IDG, results/baseline/summary.json#/idg_lower_count, BASELINE_FIDELITY.md, SOURCES.md
- Display values: 10, 0.144, 0.110, 0.181, 0.108, 5000, 7

## C8

An independent validator recomputed every endpoint and count from the per-image rows and rejected 6 of 6 deliberate corruptions.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/passed, results/extension-validation.json#/corruption_tests
- Display values: 6

## C9

A clean rerun of 2 of 70 images in the locked environment matched on 10 of 10 fields, max difference 0.0; the full 70-image rerun is unrun.

- Label: clean rerun
- Evidence: results/rerun.json#/max_abs_diff, results/rerun.json#/matched
- Display values: 2, 70, 10, 0.0

## C10

The first sealed run stopped after 8 of 70 images; its rows match the full rerun exactly.

- Label: actual local execution
- Evidence: AMENDMENT-1.md, results/run-1/per_image.jsonl
- Display values: 8, 70

## C11

Scope: one model (ResNet101), 10 Imagenette classes, baseline 0 in normalised space, 50 steps, two substrates, CPU float32.

- Label: locally frozen
- Evidence: PROTOCOL.md, results/freeze.json
- Display values: 101, 10, 0, 50
