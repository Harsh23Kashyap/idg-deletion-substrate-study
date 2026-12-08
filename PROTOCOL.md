# Protocol: does IDG's deletion advantage depend on the deletion substrate?

## Status at registration

UNRUN; locally frozen on 2026-12-02 by `prt seal`. Before the seal only the development slice (rank 0 of each class, 10 images) was scored, and only with the zero substrate (see `results/exposure-ledger.md`). No blur-substrate score and no score for the evaluation cohort exists.

## Question

Integrated Decision Gradients (arXiv 2305.20052v2) beats Integrated Gradients on RISE deletion when deleted pixels take the same value as the attribution baseline (0 in normalised space). Does that advantage stay the same when deleted pixels are replaced by a blurred copy of the image instead?

## Hypothesis

H1: the per-image advantage D = AUC_IG minus AUC_IDG is smaller under the blur substrate than under the zero substrate, because IDG concentrates its weight on gradients near the mean-colour baseline (the logit saturates early on the path) and those gradients rank pixels for mean-colour replacement in particular.
H0: the paired change in D between substrates lies inside the equivalence margin of 0.03.

## Data

Imagenette 320 px validation split (archive sha256 569b4497...e158c), 10 ImageNet classes with original ILSVRC2012 validation file names. Model: torchvision ResNet101 IMAGENET1K_V2, safetensors sha256 d1842bf3...0cb7d. Details in FEASIBILITY.md.

## Evaluation cohort

Fixed rule: within each class, walk files in sorted name order, skip non-RGB images and images ResNet101 misclassifies, and number the rest from 0. Rank 0 is the development slice (already used). The evaluation cohort is ranks 1 to 7 in each of the 10 classes, 70 images. Size from `results/discriminating-power.json`: the development SD of D (0.100) needs 67 images for 80% power on the paper's ordering (two-sided alpha 0.05) and 62 images for a 95% half-width of 0.025 on the primary endpoint if its SD is no larger; 70 is the smallest multiple of 10 that clears both.

## Methods

- IG: captum 0.9.0 `IntegratedGradients`, 50 steps (Gauss-Legendre, captum default as in the authors' script), baseline 0, target = true class.
- IDG: the authors' `saliencyMethods.IDG`, N = M = 50, baseline 0.
- Saliency map: absolute value of the channel sum.
- Deletion: 224 pixels per step over 224 steps in decreasing saliency order; softmax score of the top class; trapezoid AUC. Zero substrate: 0 in normalised space. Blur substrate: Gaussian kernel 11 x 11, sigma 5, as in the authors' insertion test.
- Mechanism check: per image, the share of the straight-path logit rise reached by alpha 0.2 (50 uniform steps). The mechanism is taken as present if at least 80% of cohort images have a share of 0.8 or more.
- Runner: `scripts/run_protocol.py`, which checks the seal and refuses to write into an existing run directory.

## Control

IG with the same baseline, step count, model, images and both substrates. It is the method IDG modifies, so it is the equally informed control: the only difference is IDG's slope weighting and adaptive sampling.

## Primary endpoint

Mean over the 70 images of delta = D_zero minus D_blur, with a 95% percentile bootstrap interval (10,000 resamples, seed 0). Numerical target for H1: interval lower bound above 0. H0: interval inside -0.03 to 0.03.

## Analysis plan

- Independent unit: the image. Each image gives one paired delta; no clustering beyond class, and every class contributes 7 images, so classes are balanced.
- Minimum detectable effect: with SD 0.100 (development proxy), n = 70 gives a 95% half-width of about 0.023, so a delta of about 0.033 is detectable at 80% power.
- Discordant-pair floor: the count of images where IDG wins under one substrate and loses under the other is reported; if fewer than 5 of 70 images are discordant and the interval is inconclusive, the result is reported as inconclusive, not as H0.
- Equivalence margin for a tie: 0.03 on delta.
- Inconclusive: any interval that is neither above 0 nor inside the margin.
- Seeds: bootstrap seeds 0 (primary), 1 and 2 (secondary intervals). Attributions and deletion are deterministic given the inputs.

## Secondary measures

- D_zero with its interval: does the paper's ordering hold on 70 images (reported 0.073 on 5000 ImageNet images)?
- D_blur with its interval, and the count of images where IDG is lower under each substrate.
- Mean deletion AUC for each method and substrate.
- Mechanism share (images with early-rise share of 0.8 or more).

## Costs

About 140 s of CPU per image (IG 8.8 s, IDG 15.1 s, 4 deletion curves at about 29 s each, measured on the development slice), so about 2.7 hours for 70 images on an Apple M4 Pro, run through `prt heavy`. Under 1 MB of results.

## Rerun tolerance

A rerun on the same machine and versions must give the same per-image AUCs to within 1e-4 and the same verdict. On different hardware, per-image AUCs within 0.005 and the same verdict.

## Failure handling

A crash keeps the partial `per_image.jsonl` and `progress.jsonl`; the rerun goes to a new directory (`results/run-2`) with an `AMENDMENT-1.md` saying why. Images where an attribution sums to 0 are recorded and excluded, with the count reported. If fewer than 60 images complete, the result is reported as underpowered.

## Validation scope

One model (ResNet101), one data source (10 Imagenette classes), one baseline (0), 50 steps, two substrates, CPU float32. The result says nothing about the other models, metrics or methods in the paper's Table 1, and nothing about the full ImageNet validation set.

## Unrun

- The sealed evaluation itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_protocol.py`
- Novelty search for later work crossing substrate and method (not searched at quick depth).
- Candidates 2, 4 (beyond the secondary measures) and 5 in IDEAS.md.
