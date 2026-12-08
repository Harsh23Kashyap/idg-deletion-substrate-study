# Ideas

## Candidates

1. Substrate swap: score IG and IDG with deletion toward a blurred copy of the image instead of toward the mean colour, and test whether IDG's advantage shrinks. Cheap: the same attributions, one more deletion curve per image.
2. Baseline swap: compute both attributions from a blurred-image baseline and score them with both substrates (a 2 x 2 of baseline and substrate). Tests the same alignment idea from the other side; doubles the attribution cost.
3. Saturation dependence: per image, relate the IDG advantage to how early the logit saturates along the path (share of the logit rise reached by alpha 0.2). IDG's premise predicts a larger advantage on images that saturate earlier.
4. Spread report: per-image paired differences and bootstrap intervals for the Table 1 deletion cell, which the paper gives as a mean only.
5. Step budget: IG with 300 uniform steps against IDG with 50 adaptive steps on deletion, checking the paper's claim that adaptive sampling at 50 steps matches many uniform steps.

## Novelty check

Not searched (quick depth). The closest paper already met in the reading is RISE (Petsiuk et al., BMVC 2018, arXiv 1806.07421), which introduced the zero-substrate deletion and blur-substrate insertion tests but did not compare path attribution methods across substrates. The IDG paper keeps the two substrates in separate metrics. Whether a later paper crosses substrate and method for IDG is unknown here and is recorded as unrun.

## Chosen hypothesis

Candidate 1, with candidate 3's saturation share as the mechanism check.

Mechanism: on these images the target logit reaches most of its rise early on the straight path from the mean-colour baseline, so IDG's slope weights concentrate its gradients near the baseline. Those gradients rank pixels by how much replacing them with the mean colour changes the score, which is exactly what zero-substrate deletion measures.

Prediction H1: the per-image advantage D = AUC_IG minus AUC_IDG is smaller under the blur substrate than under the zero substrate (the paired change D_zero minus D_blur is positive).

Competing outcome H0: the change is inside the equivalence margin, so the advantage does not depend on the substrate. The two are told apart by the sign and width of the 95% interval on the paired change, as set in PROTOCOL.md.
