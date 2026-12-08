# SELECTION

Speed-first scout (2 Dec): at most 2 candidates; the first that passes the feasibility gate is taken. Authorship was checked against the professor's own publication list (https://sumitkumarjha.com/publications) and the paper's author block.

## Candidate 1: Integrated Decision Gradients: Compute Your Attributions Where the Model Makes Its Decision

- Venue and year: AAAI 2024 (vol. 38, no. 6, pp. 5289-5297); extended version arXiv 2305.20052v2
- Authors: Chase Walker (UCF), Sumit Jha (FIU at the time, now UF), Kenny Chen (Lockheed Martin), Rickard Ewetz (UCF). Professor is author 2 of 4; listed as **S.K. Jha** on his own publication list (entry 141).
- Open access: https://arxiv.org/abs/2305.20052v2 (PDF and LaTeX source bundle downloaded)
- Code: https://github.com/chasewalker26/Integrated-Decision-Gradients at commit 2c530596948cb58140a9bb40c64f479de0568e15; LICENSE file read: BSD 3-Clause, Copyright (c) 2023, Chase Walker
- Model weights: torchvision ResNet101 IMAGENET1K_V2 (pip, torchvision BSD 3-Clause code)
- Data: the paper uses the ImageNet 2012 validation set, which needs a registered account, so it is not used here. Public substitute: Imagenette 320 px (fast.ai, https://github.com/fastai/imagenette, LICENSE file Apache 2.0; 341,663,724 bytes; images are a 10-class ImageNet subset, so ImageNet terms of use also apply). Download goes to the shared cache.

Feasibility gate:
- Authorship: pass (author block and the professor's own list)
- Access: pass (arXiv PDF and source)
- Artifact: pass (pip-installable PyTorch code, captum, scipy; no compile step)
- Data: pass with substitution (Imagenette instead of ImageNet val; the repository's `correctly_classified_R101.txt` index file does not map to Imagenette names, so a small loader is needed)
- Compute fit: pass at reduced scale. Primary experiment: IG vs IDG (50 steps, black baseline) on ResNet101, scored by the RISE deletion AUC. Per image and method this is about 150 forward passes plus 50 backward passes for the attribution and 225 forward passes for deletion. Conservative CPU estimate: 30 to 45 s per image-method pair, so 10 images x 2 methods is about 10 to 15 minutes per run.
- Scale: the paper's own ablation (Appendix, Figure AS_ablation) reports IDG deletion scores averaged over 10 images, so 10 images is a scale the authors used. Table 1 reports R101 deletion IG 0.181 vs IDG 0.108 over 5000 images; a gap of 0.073 is large enough to check at 10 to 20 images, though with wide uncertainty.
- Result: PASS

Substance scores: scientific value 22/30, centrality 18/25 (attribution and interpretability is a stated research interest on his UF profile), headroom 14/20 (deletion substrate choice, AUC metric sensitivity, other baselines), scale invariance 11/15, application and fit 8/10. Total 73/100.

## Candidate 2: Adversarial Pixel and Patch Detection using Attribution Analysis

- Venue and year: MILCOM 2023
- Authors: C. Walker, D. Simon, S.K. Jha, R. Ewetz (professor author 3 of 4, from his publication list entry 110)
- Not assessed: candidate 1 passed the gate first. Code, data and license unchecked.

## Chosen

Winner: Candidate 1, Integrated Decision Gradients (AAAI 2024, arXiv 2305.20052v2). It passed the gate with pip code under BSD 3-Clause, a public substitute dataset and a primary experiment sized to about 15 minutes on a CPU. It is central to his interpretability line (several later attribution papers by the same group appear on his list, for example entries 162, 163, 167 and 177).
