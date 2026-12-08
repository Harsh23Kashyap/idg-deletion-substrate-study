# Gap

## Demonstrated

Integrated Decision Gradients (arXiv 2305.20052v2, AAAI 2024) weights each path gradient of Integrated Gradients by the slope of the target logit along the straight path, and places its 50 samples where the logit rises fastest. Table 1 reports that IDG beats IG, LIG, GIG and AGI on 12 of 12 model and metric cells (3 torchvision models, 4 metrics), each cell a mean over 5000 correctly classified ImageNet 2012 validation images. For ResNet101 the RISE deletion AUC is 0.181 for IG and 0.108 for IDG. Assumptions: one baseline (0 in normalised space, the mean colour), 50 steps, saliency taken as the absolute channel sum, and a deletion test whose substrate (the value a deleted pixel takes) is also 0 in normalised space. No spread, confidence interval or per-image result is reported.

## Reproducible here

- Code: the authors' repository (BSD 3-Clause, commit 2c53059) has the IDG function and the deletion test; both run on a CPU with pip packages.
- Model: the same torchvision ResNet101 IMAGENET1K_V2 weights.
- Data: the ImageNet validation set needs an account, so the Imagenette 320 px validation split (10 ImageNet classes, original ILSVRC2012 validation file names) stands in for it.
- Scale: about 80 s of CPU per image for IG and IDG with one deletion curve each, so tens of images fit, not 5000.

## Weakness

The deletion test replaces removed pixels with the same value as the attribution baseline. IDG's weights are largest where the logit rises fastest, which (if the logit saturates early) is close to the baseline image. Its gradients are then taken near the mean-colour image, which is the image the zero-substrate deletion test drives toward. The paper never varies the deletion substrate, so it cannot say whether IDG ranks pixels better in general or ranks them better for this one perturbation. A second, smaller weakness: Table 1 gives means only, so the size of the gap relative to its per-image spread is unknown.

## Prior work

- The RISE paper (Petsiuk et al., BMVC 2018, arXiv 1806.07421) defines deletion with a zero substrate and insertion with a blur substrate; the IDG paper uses that split.
- The paper itself varies N and M (appendix ablation, 10 images) and the step count, not the substrate.
- Not searched at quick depth: later work that tests attribution rankings across deletion substrates. The closest idea met in the reading is the IDG paper's own use of a blurred start for insertion, which shows the authors treat the two substrates as different tests but never cross them.

## Outcomes

- Useful: the IDG minus IG advantage under a blur deletion substrate is measured with a 95% interval narrow enough to say whether it shrinks relative to the zero substrate.
- Tie: the change in advantage between substrates sits inside the equivalence margin set in PROTOCOL.md; the advantage is then substrate independent on this data.
- Failure: the baseline ordering (IDG below IG on zero-substrate deletion) does not appear on the development slice, or the interval is too wide to tell shrinkage from a tie.
