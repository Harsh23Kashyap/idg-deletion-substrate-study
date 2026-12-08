# Baseline fidelity

Written 2026-12-02 before the baseline ran. The Verdict section is filled after the run.

## Reported

Table 1 of arXiv 2305.20052v2 (AAAI 2024), RISE deletion AUC (lower is better) on torchvision ResNet101 IMAGENET1K_V2, 5000 correctly classified ImageNet 2012 validation images (5 per class), 50 steps, black baseline: IG 0.181, IDG 0.108. Difference IG minus IDG: 0.073. No spread or confidence interval is reported. The authors release code but no per-image attributions, scores or checkpoints for this table (the repository's `IDG/test_results/` holds only two ablation CSVs), so this is a small rerun, not a released-output replay.

## Ours

- Data: Imagenette 320 px validation split (10 ImageNet classes, files keep their ILSVRC2012 validation names), not the full ImageNet validation set. Development slice: the first correctly classified RGB image per class in sorted file order, 10 images.
- Model: the same torchvision ResNet101 IMAGENET1K_V2 weights, converted from the released pickle to safetensors with every tensor checked equal.
- Preprocessing as in the authors' script: Resize to 224 x 224 (aspect ratio not kept), ImageNet normalisation.
- IG: captum 0.9.0 `IntegratedGradients`, 50 steps, baseline 0 (authors used captum 0.7.0 with the same call). IDG: the authors' `saliencyMethods.IDG`, copied unchanged, N = M = 50, baseline 0.
- The baseline is 0 in normalised space, which is the ImageNet mean colour, not black pixels. The authors' code does the same; their text says "black".
- Deletion: 224 pixels removed per step over 224 steps, replaced by 0 in normalised space (same substrate as the authors' script), softmax score of the top class, trapezoid AUC.
- CPU (Apple silicon), float32, not the authors' A40 GPUs.

## Tolerance

Stated before running. The baseline passes if all three hold:
1. Ordering: mean deletion AUC of IDG is below that of IG over the 10 images.
2. IDG has the lower deletion AUC on at least 7 of the 10 images.
3. Each method's mean is within 0.08 of the reported value (IG in 0.101 to 0.261, IDG in 0.028 to 0.188). The band is wide because the images are a 10-class subset, not 5000 images over 1000 classes.

If 1 or 2 fails, the design is changed before the seal. If only 3 fails, the ordering is still usable and the absolute shift is recorded as a data difference.

## Verdict

Within tolerance (actual local execution, 2026-12-02, 10 images, 895 s wall time through `prt heavy`; receipt `results/logs/baseline-receipt.json.gz`, per-image rows `results/baseline/per_image.jsonl`, summary `results/baseline/summary.json`).

1. Ordering: mean deletion AUC IG 0.144, IDG 0.110 (reported 0.181 and 0.108). Pass.
2. IDG lower on 7 of 10 images. Pass, at the floor.
3. Both means inside the 0.08 band. Pass.

The mean paired difference is 0.034 (reported 0.073) with per-image SD 0.100 and a 95% bootstrap interval of -0.031 to 0.087 over 10 images, so the ordering holds in the mean but this slice alone cannot exclude no difference. One image (n02102040, IG 0.105 vs IDG 0.309) favours IG by a wide margin. The mechanism premise holds on all 10 images: the median share of the straight-path logit rise reached by alpha 0.2 is 1.00 (range 0.97 to 1.18), so the logit saturates early.
